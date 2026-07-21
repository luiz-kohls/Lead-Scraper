#!/usr/bin/env bash
# =========================================================================
# Lead Scraper - script de configuracao e execucao da interface
#
# O script:
#   1. cria um ambiente virtual (venv) se ainda nao existir
#   2. instala os pacotes do requirements.txt
#   3. instala o navegador do Playwright (Chromium)
#   4. cria o .env a partir do .env_example, se faltar
#   5. executa app_gui.py
# =========================================================================

set -e

cd "$(dirname "$0")"

if command -v python3 >/dev/null 2>&1; then
  PYTHON=python3
elif command -v python >/dev/null 2>&1; then
  PYTHON=python
else
  echo "ERRO: Python nao encontrado. Instale o Python 3 e tente novamente."
  exit 1
fi

if [ -d "venv/Scripts" ]; then
  VENV_BIN="venv/Scripts"
else
  VENV_BIN="venv/bin"
fi

if [ ! -d "venv" ]; then
  echo ">> Criando ambiente virtual (venv)..."
  "$PYTHON" -m venv venv
  if [ -d "venv/Scripts" ]; then VENV_BIN="venv/Scripts"; else VENV_BIN="venv/bin"; fi
else
  echo ">> Ambiente virtual ja existe."
fi

echo ">> Atualizando o pip..."
"$VENV_BIN/python" -m pip install --upgrade pip

echo ">> Instalando pacotes do requirements.txt..."
"$VENV_BIN/python" -m pip install -r requirements.txt

echo ">> Instalando o navegador do Playwright (Chromium)..."
"$VENV_BIN/python" -m playwright install chromium

if [ ! -f ".env" ]; then
  echo ">> Criando .env a partir do .env_example..."
  cp .env_example .env
fi

echo ">> Executando app_gui.py..."
"$VENV_BIN/python" app_gui.py
