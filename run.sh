#!/usr/bin/env bash
# =========================================================================
# Robozinho 3 - script de configuracao e execucao
#
# Funciona em qualquer sistema operacional:
#   - macOS / Linux:  ./run.sh
#   - Windows:        use o Git Bash ou o WSL e rode  ./run.sh
#
# O script:
#   1. cria um ambiente virtual (venv) se ainda nao existir
#   2. instala os pacotes do requirements.txt
#   3. instala o navegador do Playwright (Chromium)
#   4. cria o .env a partir do .env_example, se faltar
#   5. executa o main.py
# =========================================================================

set -e  # para na primeira falha

# Vai para a pasta do script, independente de onde foi chamado.
cd "$(dirname "$0")"

# ---- Escolhe o interpretador Python disponivel ----
if command -v python3 >/dev/null 2>&1; then
  PYTHON=python3
elif command -v python >/dev/null 2>&1; then
  PYTHON=python
else
  echo "ERRO: Python nao encontrado. Instale o Python 3 e tente novamente."
  exit 1
fi

# ---- Descobre o caminho dos executaveis dentro do venv ----
# No Windows (Git Bash) os binarios ficam em venv/Scripts; nos demais em venv/bin.
if [ -d "venv/Scripts" ]; then
  VENV_BIN="venv/Scripts"
else
  VENV_BIN="venv/bin"
fi

# ---- 1. Cria o ambiente virtual ----
if [ ! -d "venv" ]; then
  echo ">> Criando ambiente virtual (venv)..."
  "$PYTHON" -m venv venv
  # Recalcula o caminho dos binarios apos a criacao.
  if [ -d "venv/Scripts" ]; then VENV_BIN="venv/Scripts"; else VENV_BIN="venv/bin"; fi
else
  echo ">> Ambiente virtual ja existe."
fi

# ---- 2. Instala as dependencias ----
echo ">> Atualizando o pip..."
"$VENV_BIN/python" -m pip install --upgrade pip

echo ">> Instalando pacotes do requirements.txt..."
"$VENV_BIN/python" -m pip install -r requirements.txt

# ---- 3. Instala o navegador do Playwright ----
echo ">> Instalando o navegador do Playwright (Chromium)..."
"$VENV_BIN/python" -m playwright install chromium

# ---- 4. Garante que o .env existe ----
if [ ! -f ".env" ]; then
  echo ">> Criando .env a partir do .env_example..."
  cp .env_example .env
fi

# ---- 5. Executa o programa ----
echo ">> Executando main.py..."
"$VENV_BIN/python" main.py
