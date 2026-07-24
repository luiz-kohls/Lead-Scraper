import os
import re
import sys
import unicodedata
import urllib.parse

import pandas as pd
from dotenv import load_dotenv
from playwright.sync_api import sync_playwright
from tqdm import tqdm

# Carrega as variaveis definidas no arquivo .env (se existir).
load_dotenv()


def _env_bool(nome, padrao=False):
    """Le uma variavel de ambiente como booleano (true/1/yes/sim)."""
    valor = os.getenv(nome)
    if valor is None:
        return padrao
    return valor.strip().lower() in ("1", "true", "yes", "sifm", "y", "s")


# ---- Arquivos ----
INPUT_CSV = os.getenv("INPUT_CSV", "apollo.csv")
TEMPLATE_CSV = os.getenv("TEMPLATE_CSV", "template.csv")
OUTPUT_CSV = os.getenv("OUTPUT_CSV", "decisores.csv")

# ---- Colunas do CSV de entrada ----
COL_NOME = os.getenv("COL_NOME", "Company Name")
COL_CIDADE = os.getenv("COL_CIDADE", "Company City")
COL_WEBSITE = os.getenv("COL_WEBSITE", "Website")

# Seletores da pagina da econodata.
# Classe estavel do nome de cada socio (so socios, nao funcionarios).
SOCIO_NOME_SELECTOR = os.getenv("SOCIO_NOME_SELECTOR", "span.detalhe-empresa-socios-nome-socio")
EMPRESA_NOME_SELECTOR = os.getenv("EMPRESA_NOME_SELECTOR", "#detalhe-empresa-header-h1")
# Texto que rotula a linha de endereco da sede.
ENDERECO_LABEL = os.getenv("ENDERECO_LABEL", "Endereço (sede)")

# Fracao minima de tokens significativos do CSV que devem estar no nome do site.
LIMIAR_NOME = float(os.getenv("LIMIAR_NOME", "0.90"))

# ---- Busca no Google ----
SEARCH_QUERY_SUFFIX = os.getenv("SEARCH_QUERY_SUFFIX", "cnpj econodata")
LINKS_POR_EMPRESA = int(os.getenv("LINKS_POR_EMPRESA", "3"))
GOOGLE_DELAY_MS = int(os.getenv("GOOGLE_DELAY_MS", "2000"))

# ---- Navegador (Playwright) ----
HEADLESS = _env_bool("HEADLESS", True)
USER_AGENT = os.getenv(
    "USER_AGENT",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
)
LOCALE = os.getenv("LOCALE", "pt-BR")
ACCEPT_LANGUAGE = os.getenv("ACCEPT_LANGUAGE", "pt-BR,pt;q=0.9,en;q=0.8")

# ---- Timeouts (ms) ----
PAGE_TIMEOUT_MS = int(os.getenv("PAGE_TIMEOUT_MS", "60000"))
SEARCH_RESULTS_TIMEOUT_MS = int(os.getenv("SEARCH_RESULTS_TIMEOUT_MS", "15000"))
SOCIO_TIMEOUT_MS = int(os.getenv("SOCIO_TIMEOUT_MS", "20000"))

# empresas_dict = { 'empresa': [link1, link2, link3] }
empresas_dict = {}
# cidades_dict = { 'empresa': 'cidade do csv' }  -> usado para comparar com o site
cidades_dict = {}

def normalizar(texto):
    """Tira acentos e deixa minusculo, para comparar sem depender da formatacao."""
    sem_acento = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode("ascii")
    return sem_acento.lower()


def tokens_significativos(nome):
    """Quebra o nome em palavras normalizadas, descartando as stopwords."""
    palavras = re.findall(r"[a-z0-9]+", normalizar(nome))
    sig = [p for p in palavras]
    # Se sobrou nada (nome todo generico), volta para as palavras cruas.
    return sig or palavras


def nomes_batem(nome_csv, nome_site, limiar=LIMIAR_NOME):
    """True se ao menos `limiar` dos tokens do nome do CSV estao no nome do site."""
    csv_tokens = tokens_significativos(nome_csv)
    site_tokens = set(tokens_significativos(nome_site))
    if not csv_tokens:
        return False
    presentes = sum(1 for t in csv_tokens if t in site_tokens)
    return (presentes / len(csv_tokens)) >= limiar


def buscar_google(page, termo, n=LINKS_POR_EMPRESA):
    """Pesquisa `termo` no Google e devolve os primeiros `n` links organicos."""
    q = urllib.parse.quote_plus(termo)
    page.goto(f"https://www.google.com/search?q={q}&hl=pt-BR", wait_until="domcontentloaded", timeout=PAGE_TIMEOUT_MS)

    # Aceita a tela de consentimento, se aparecer
    for texto in ["Aceitar tudo", "Accept all", "Concordo"]:
        botao = page.get_by_role("button", name=texto)
        if botao.count() > 0:
            botao.first.click()
            page.wait_for_timeout(1000)
            break

    # Resultados organicos: ancoras que contem um <h3>
    page.wait_for_selector("a:has(h3)", timeout=SEARCH_RESULTS_TIMEOUT_MS)
    ancoras = page.locator("a:has(h3)")
    links = []
    for i in range(ancoras.count()):
        href = ancoras.nth(i).get_attribute("href")
        if href and href.startswith("http"):
            links.append(href)
        if len(links) >= n:
            break
    return links


def extrair_socios_e_cidade(page, link, target_name, target_city):
    """Abre `link`, extrai os socios e confere nome da empresa + cidade.

    Retorna a lista de socios SOMENTE quando o nome da empresa bate, a cidade
    bate E ha socios. Caso contrario (nome diferente, cidade nao encontrada,
    sem socios ou erro) retorna None, sinalizando que o chamador deve pular
    para o proximo link.
    """
    try:
        page.goto(link, wait_until="domcontentloaded", timeout=PAGE_TIMEOUT_MS)

        # Espera o primeiro nome de socio aparecer. Em paginas que nao
        # sao da econodata esse seletor nunca existe -> da timeout -> pula o link.
        page.locator(SOCIO_NOME_SELECTOR).first.wait_for(state="visible", timeout=SOCIO_TIMEOUT_MS)
    except Exception:
        return None

    # Pega todos os nomes de socio pela classe estavel
    nomes = page.locator(SOCIO_NOME_SELECTOR)
    socios = []
    for i in range(nomes.count()):
        texto = nomes.nth(i).text_content()
        if texto and texto.strip():
            socios.append(texto.strip())

    if not socios:
        return None

    # Confere se o nome da empresa no site (h1) bate com o nome do CSV.
    nome_loc = page.locator(EMPRESA_NOME_SELECTOR)
    if nome_loc.count() == 0:
        return None
    nome_site = (nome_loc.first.text_content() or "").strip()
    if not nomes_batem(target_name, nome_site):
        return None

    # Pega a linha "Endereço (sede): ..." e verifica se target_city aparece nela
    endereco_loc = page.get_by_text(ENDERECO_LABEL, exact=False)
    if endereco_loc.count() == 0:
        return None
    endereco = (endereco_loc.first.text_content() or "").strip()

    # \b = limite de palavra, para nao casar "Uberaba" dentro de "Uberabamirim"
    padrao = r"\b" + re.escape(normalizar(target_city)) + r"\b"
    if not re.search(padrao, normalizar(endereco)):
        return None

    return socios


def verificar_arquivos():
    """Confere se os arquivos definidos nas variaveis de ambiente existem.

    INPUT_CSV e TEMPLATE_CSV precisam ser arquivos que ja existem (sao lidos).
    OUTPUT_CSV ainda nao existe (e gerado), entao verificamos so se a pasta
    onde ele sera salvo existe. Se algo estiver errado, mostra uma mensagem
    explicando qual variavel/arquivo ajustar e encerra o programa.
    """
    erros = []

    # Arquivos de entrada: precisam existir como arquivo.
    for nome_var, caminho in (("INPUT_CSV", INPUT_CSV), ("TEMPLATE_CSV", TEMPLATE_CSV)):
        if not os.path.isfile(caminho):
            erros.append(
                f"  - {nome_var}: o arquivo '{caminho}' nao foi encontrado.\n"
                f"    Coloque o arquivo nesse caminho ou ajuste a variavel {nome_var} "
                f"no .env para o caminho correto."
            )

    # Arquivo de saida: o arquivo nao existe ainda, mas a pasta de destino precisa existir.
    pasta_saida = os.path.dirname(os.path.abspath(OUTPUT_CSV))
    if not os.path.isdir(pasta_saida):
        erros.append(
            f"  - OUTPUT_CSV: a pasta de destino '{pasta_saida}' nao existe.\n"
            f"    Crie a pasta ou ajuste a variavel OUTPUT_CSV no .env para um caminho valido."
        )

    if erros:
        print("ERRO: nao foi possivel iniciar porque ha problemas com os arquivos:\n")
        print("\n".join(erros))
        print("\nCorrija os caminhos e rode novamente.")
        sys.exit(1)


def main():
    verificar_arquivos()

    dataframe = pd.read_csv(INPUT_CSV)
    empresas = dataframe[[COL_NOME, COL_CIDADE, COL_WEBSITE]]

    # sites_dict = { 'empresa': 'website do csv' } -> levado para a planilha final
    sites_dict = {}

    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=HEADLESS,
            args=["--disable-blink-features=AutomationControlled"],
        )
        ctx = browser.new_context(
            user_agent=USER_AGENT,
            locale=LOCALE,
            extra_http_headers={"Accept-Language": ACCEPT_LANGUAGE},
        )
        ctx.add_init_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        page = ctx.new_page()

        # ETAPA 1: busca no Google e preenche empresas_dict / cidades_dict
        linhas_empresas = list(empresas.iterrows())
        barra_busca = tqdm(linhas_empresas, desc="Etapa 1/2 - Buscando links", unit="empresa")
        for _, linha in barra_busca:
            nome = str(linha[COL_NOME])
            cidade = str(linha[COL_CIDADE])
            site = str(linha[COL_WEBSITE])
            sites_dict[nome] = site
            termo = f"{nome} {SEARCH_QUERY_SUFFIX}"
            barra_busca.set_postfix_str(nome[:40])
            try:
                links = buscar_google(page, termo)
                empresas_dict[nome] = links
                cidades_dict[nome] = cidade
            except Exception:
                empresas_dict[nome] = []
                cidades_dict[nome] = cidade
            page.wait_for_timeout(GOOGLE_DELAY_MS)  # pausa para nao ser bloqueado pelo Google

        # ETAPA 2: para cada empresa, percorre os links ate achar um completo
        # Cada socio vira uma linha; os demais campos sao repetidos da empresa.
        # Empresas sem socio valido tambem entram, com o campo 'Decisor' vazio.
        linhas_saida = []
        barra_extracao = tqdm(empresas_dict.items(), desc="Etapa 2/2 - Extraindo socios", unit="empresa")
        for nome, links in barra_extracao:
            cidade = cidades_dict[nome]
            barra_extracao.set_postfix_str(nome[:40])

            socios_encontrados = None
            for link in links:
                socios = extrair_socios_e_cidade(page, link, nome, cidade)
                if socios:
                    socios_encontrados = socios
                    break  # link completo: extrai e vai para a proxima empresa

            if socios_encontrados:
                for socio in socios_encontrados:
                    linhas_saida.append({
                        'Nome Empresa': nome,
                        'Decisor': socio,
                        'Sites': sites_dict.get(nome, ''),
                        'Cidade/UF': cidade,
                    })
            else:
                # Nenhum socio valido: mantem a empresa no CSV com Decisor vazio.
                linhas_saida.append({
                    'Nome Empresa': nome,
                    'Decisor': '',
                    'Sites': sites_dict.get(nome, ''),
                    'Cidade/UF': cidade,
                })

        browser.close()

    # ETAPA 3: monta o decisores.csv replicando as colunas do template,
    # com todos os campos vazios exceto os mapeados do Apollo.
    colunas = list(pd.read_csv(TEMPLATE_CSV, nrows=0).columns)
    saida = pd.DataFrame(linhas_saida).reindex(columns=colunas)
    saida.to_csv(OUTPUT_CSV, sep=";", index=False)
    print(f"\n{OUTPUT_CSV} salvo com {len(saida)} linha(s).")


if __name__ == "__main__":
    main()
