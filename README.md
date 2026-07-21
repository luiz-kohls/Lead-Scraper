# Lead Scraper

Este programa pega uma lista de empresas que você exporta do **Apollo** e, para
cada uma, procura na internet quem são os **sócios (os decisores)** daquela
empresa. No final, ele entrega uma planilha pronta (`decisores.csv`) com o nome
da empresa, o nome dos sócios, o site e a cidade — tudo organizado para você
importar no seu CRM ou abrir no Excel/Google Sheets.

Em resumo: **você dá uma lista de empresas, ele devolve a mesma lista com os donos/sócios de cada uma.**

> Você **não precisa saber programar** para usar. É só seguir o passo a passo
> abaixo na ordem.

---

## O que você vai fazer (visão geral)

1. Instalar o **Python** (uma única vez no computador).
2. Exportar a lista de empresas do **Apollo** e salvar como `apollo.csv` na pasta do projeto.
3. Rodar pelo terminal (**modo antigo**) ou abrir a interface grafica (**modo novo**).
4. Pegar o resultado no arquivo `decisores.csv`.

Cada passo está explicado em detalhes a seguir.

---

## Passo 1 — Instalar o Python

O programa precisa do **Python 3** instalado no computador. Você só faz isso uma vez.

- **Windows:** baixe em <https://www.python.org/downloads/windows/>, abra o
  instalador e, **importante**, marque a caixinha **"Add Python to PATH"** na
  primeira tela antes de clicar em *Install*.
- **macOS (Mac):** baixe em <https://www.python.org/downloads/macos/> e instale
  normalmente (abrir o `.pkg` e ir clicando em *Continuar*).

Para conferir se deu certo, abra o terminal e digite:

```bash
python3 --version
```

Se aparecer algo como `Python 3.12.0`, está tudo certo.

> **Como abrir o terminal?**
> - **Windows:** aperte a tecla `Windows`, digite **Prompt de Comando** e
>   tecle Enter. (No Passo 3 você vai usar o `run.bat` com duplo clique, então
>   nem vai precisar digitar comandos — esse teste aqui é só para confirmar
>   que o Python foi instalado corretamente.)
> - **Mac:** aperte `Cmd + Espaço`, digite **Terminal** e tecle Enter.

---

## Passo 2 — Exportar a lista do Apollo

1. No aplicativo/site do **Apollo**, selecione as empresas que você quer e use a
   opção de **exportar** a lista (export to CSV).
2. O Apollo vai baixar um arquivo `.csv` (geralmente com um nome comprido).
3. **Renomeie esse arquivo para exatamente `apollo.csv`** e coloque-o **dentro
   da pasta deste projeto** (a mesma pasta onde está este README).

> ⚠️ O nome precisa ser **`apollo.csv`**, tudo minúsculo. Se o nome estiver
> diferente, o programa não vai encontrar a lista e vai avisar você.

> 💡 Já existe um `apollo.csv` de exemplo na pasta. Basta substituí-lo pelo seu.

---

## Passo 3 — Rodar o programa

A forma de rodar depende do sistema operacional do seu computador. Use **uma
das duas seções abaixo** — a que combina com o seu computador — e ignore a
outra.

### Interface grafica (recomendado)

Agora o projeto tambem possui uma tela em **CustomTkinter** com:

- seletor para o **arquivo de input**;
- seletor para o **arquivo de template**;
- seletor para o **arquivo de output**;
- exibicao do caminho/nome de cada arquivo selecionado;
- botao para executar o pipeline completo com progresso por etapa.

Os 3 caminhos sao carregados automaticamente do `.env` ao abrir a interface,
mas podem ser alterados pelos seletores antes da execucao.

#### Windows

Use **duplo clique** em `run_gui.bat`.

#### Mac e Linux

No terminal, rode:

```bash
./run_gui.sh
```

> Se preferir o fluxo anterior por terminal, continue usando `run.bat` (Windows)
> ou `run.sh` (Mac/Linux).

### 🪟 Windows

Basta dar **duplo clique** no arquivo **`run.bat`**, que está na pasta do
projeto.

Uma janela preta (o terminal do Windows) vai abrir e mostrar o programa
trabalhando. Na primeira vez ele demora alguns minutos, porque está instalando
tudo o que é necessário; nas próximas vezes é bem mais rápido.

> ⚠️ Se aparecer um aviso azul do Windows dizendo **"O Windows protegeu o
> computador"** (SmartScreen), clique em **"Mais informações"** e depois em
> **"Executar assim mesmo"**. Isso acontece porque o arquivo não tem uma
> "assinatura digital" paga, mas o script é seguro — ele só instala o
> programa e o executa.

Quando o programa terminar, a janela vai mostrar a mensagem de conclusão e
esperar você apertar uma tecla antes de fechar — assim dá tempo de ler o que
aconteceu.

> 💡 **Não use** o arquivo `run.sh` no Windows. Esse é só para Mac e Linux,
> conforme explicado na seção seguinte.

### 🍎🐧 Mac e Linux

1. Abra o terminal **dentro da pasta do projeto**:
   - **Mac:** no Finder, clique com o botão direito na pasta do projeto e
     escolha **"Novo Terminal na Pasta"**.
   - **Linux:** abra o gerenciador de arquivos, clique com o botão direito na
     pasta do projeto e escolha a opção equivalente a **"Abrir terminal
     aqui"** (o nome varia um pouco entre as distribuições).
2. Rode o comando:

   ```bash
   ./run.sh
   ```

Pronto. Esse comando faz **tudo automaticamente**: prepara o ambiente, instala
o que for necessário (na primeira vez demora alguns minutos) e executa o
programa. Você vai ver uma barrinha de progresso enquanto ele trabalha.

> 💡 **Não use** o arquivo `run.bat` no Mac/Linux. Esse é só para Windows,
> conforme explicado na seção anterior.

---

## Passo 4 — Pegar o resultado

Quando terminar, vai aparecer no terminal uma mensagem como:

```
decisores.csv salvo com 42 linha(s).
```

O arquivo **`decisores.csv`** estará na pasta do projeto. É só abrir no Excel ou
no Google Sheets. Ele tem:

- **Nome Empresa** — o nome da empresa.
- **Decisor** — o nome do sócio encontrado.
- **Sites** — o site da empresa.
- **Cidade/UF** — a cidade da empresa.

As outras colunas (Telefone, Email, Status, etc.) ficam **em branco de
propósito**, prontas para você preencher do seu jeito.

> Se uma empresa tiver vários sócios, ela aparece em **várias linhas** (uma por
> sócio). Se nenhum sócio for encontrado, a empresa ainda aparece, mas com a
> coluna *Decisor* vazia.

---

## Perguntas comuns

**Apareceu um erro dizendo que o arquivo não foi encontrado. O que faço?**
Provavelmente o `apollo.csv` não está com esse nome exato ou não está na pasta
certa. O programa avisa qual arquivo está faltando — confira o nome e o local
(veja o Passo 2).

**Por que está demorando?**
Para cada empresa o programa faz uma busca na internet e espera alguns segundos
de propósito, para não ser bloqueado pelo Google. Listas grandes naturalmente
demoram mais. É só deixar rodando.

**Não achou os sócios de algumas empresas. Por quê?**
Nem toda empresa tem uma página pública com os sócios, ou o nome/cidade pode não
bater exatamente. Nesses casos a empresa entra na planilha com o campo *Decisor*
vazio.

**Posso usar minha própria lista, com outro nome de arquivo?**
Pode. Veja a seção *Configuração avançada* abaixo.

---

## Configuração avançada (opcional)

> Esta parte é **opcional** e voltada para quem quer ajustar detalhes. Se você só
> quer rodar o programa, pode ignorar.

As opções ficam num arquivo de texto chamado `.env` (que o `run.bat` no
Windows, ou o `run.sh` no Mac/Linux, cria sozinho a partir do modelo
[`.env_example`](.env_example)). As principais:

| Opção | Padrão | O que faz |
| --- | --- | --- |
| `INPUT_CSV` | `apollo.csv` | Nome do arquivo de entrada (sua lista de empresas). |
| `OUTPUT_CSV` | `decisores.csv` | Nome do arquivo de resultado. |
| `LINKS_POR_EMPRESA` | `3` | Quantos resultados do Google testar por empresa. |
| `GOOGLE_DELAY_MS` | `2000` | Pausa (em milissegundos) entre buscas, para evitar bloqueio. |
| `HEADLESS` | `true` | Coloque `false` para **ver** o navegador trabalhando (útil para entender o que está acontecendo). |

Os demais parâmetros estão explicados com comentários dentro do
[`.env_example`](.env_example).

Se o Google começar a pedir CAPTCHA ou bloquear as buscas, tente **aumentar** o
`GOOGLE_DELAY_MS` (por exemplo, para `4000`) ou rodar com `HEADLESS=false`.

---

## Como funciona por dentro (para curiosos)

O fluxo, no arquivo [`main.py`](main.py), tem 3 etapas:

1. **Busca no Google** — para cada empresa, pesquisa `"<nome da empresa> cnpj econodata"` e guarda os primeiros links.
2. **Extração no Econodata** — abre cada link e extrai os sócios. Só aceita o resultado quando: o nome da empresa confere, a cidade aparece no endereço da sede, e a página realmente lista sócios.
3. **Geração da planilha** — monta o `decisores.csv` seguindo as colunas do modelo `template.csv`.

Na interface, essas etapas sao executadas pelo botao principal e o progresso
de cada fase e mostrado usando a classe `ProgressBarScreen`.

---

## Gerar executavel no Windows (.exe)

Se voce quiser distribuir a interface sem precisar abrir Python manualmente,
voce pode gerar um executavel com **PyInstaller**.

### 1) Preparar ambiente

No terminal, dentro da pasta do projeto:

```powershell
python -m venv venv
venv\Scripts\python.exe -m pip install --upgrade pip
venv\Scripts\python.exe -m pip install -r requirements.txt
venv\Scripts\python.exe -m playwright install chromium
venv\Scripts\python.exe -m pip install pyinstaller
```

### 2) Gerar o executavel da interface

```powershell
venv\Scripts\pyinstaller.exe --noconfirm --clean --windowed --name LeadScraperUI app_gui.py
```

### 3) Onde fica o .exe

O executavel sera criado em:

- `dist/LeadScraperUI/LeadScraperUI.exe`

### 4) Arquivos que precisam acompanhar o .exe

Para o app funcionar fora da maquina de desenvolvimento, mantenha na mesma
estrutura (ao lado do executavel, ou em pasta conhecida pelo app):

- `.env` (ou pelo menos os caminhos padrao que voce quer usar);
- `template.csv`;
- o CSV de input (ex.: `apollo.csv`).

> Observacao: o Playwright precisa do navegador Chromium instalado para o mesmo
> ambiente onde o app sera executado.

### Arquivos do projeto

| Arquivo | Para que serve |
| --- | --- |
| [`main.py`](main.py) | O programa em si. |
| [`app_gui.py`](app_gui.py) | Interface grafica em CustomTkinter com seletores e botao de execucao. |
| [`ProgressBarScreen.py`](ProgressBarScreen.py) | Janela de barra de progresso por etapa. |
| [`run.bat`](run.bat) | O comando que instala tudo e executa **no Windows** (dê duplo clique). |
| [`run.sh`](run.sh) | O comando que instala tudo e executa **no Mac/Linux**. |
| [`run_gui.bat`](run_gui.bat) | Script para abrir a interface grafica no Windows. |
| [`run_gui.sh`](run_gui.sh) | Script para abrir a interface grafica no Mac/Linux. |
| [`requirements.txt`](requirements.txt) | Lista de componentes que o programa precisa. |
| [`.env_example`](.env_example) | Modelo das configurações. |
| `apollo.csv` | **Entrada** — sua lista de empresas (você fornece). |
| `template.csv` | Modelo com as colunas da planilha final. |
| `decisores.csv` | **Saída** — o resultado gerado pelo programa. |
