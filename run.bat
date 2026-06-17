@echo off
REM =========================================================================
REM Robozinho 3 - script de configuracao e execucao (Windows)
REM
REM Basta dar duplo clique neste arquivo, ou rodar no Prompt de Comando:
REM   run.bat
REM
REM O script:
REM   1. cria um ambiente virtual (venv) se ainda nao existir
REM   2. instala os pacotes do requirements.txt
REM   3. instala o navegador do Playwright (Chromium)
REM   4. cria o .env a partir do .env_example, se faltar
REM   5. executa o main.py
REM =========================================================================

setlocal enabledelayedexpansion

REM ---- Vai para a pasta onde este script esta, independente de onde foi chamado ----
cd /d "%~dp0"

REM ---- Escolhe o interpretador Python disponivel ----
where python >nul 2>nul
if %errorlevel%==0 (
    set "PYTHON=python"
) else (
    where py >nul 2>nul
    if %errorlevel%==0 (
        set "PYTHON=py"
    ) else (
        echo ERRO: Python nao encontrado. Instale o Python 3 em https://www.python.org/downloads/windows/
        echo IMPORTANTE: marque a caixinha "Add Python to PATH" durante a instalacao.
        pause
        exit /b 1
    )
)

REM ---- 1. Cria o ambiente virtual ----
if not exist "venv" (
    echo ^>^> Criando ambiente virtual ^(venv^)...
    %PYTHON% -m venv venv
    if errorlevel 1 (
        echo ERRO: falha ao criar o ambiente virtual.
        pause
        exit /b 1
    )
) else (
    echo ^>^> Ambiente virtual ja existe.
)

set "VENV_BIN=venv\Scripts"

REM ---- 2. Instala as dependencias ----
echo ^>^> Atualizando o pip...
"%VENV_BIN%\python.exe" -m pip install --upgrade pip
if errorlevel 1 (
    echo ERRO: falha ao atualizar o pip.
    pause
    exit /b 1
)

echo ^>^> Instalando pacotes do requirements.txt...
"%VENV_BIN%\python.exe" -m pip install -r requirements.txt
if errorlevel 1 (
    echo ERRO: falha ao instalar as dependencias.
    pause
    exit /b 1
)

REM ---- 3. Instala o navegador do Playwright ----
echo ^>^> Instalando o navegador do Playwright ^(Chromium^)...
"%VENV_BIN%\python.exe" -m playwright install chromium
if errorlevel 1 (
    echo ERRO: falha ao instalar o Chromium do Playwright.
    pause
    exit /b 1
)

REM ---- 4. Garante que o .env existe ----
if not exist ".env" (
    echo ^>^> Criando .env a partir do .env_example...
    copy /y ".env_example" ".env" >nul
)

REM ---- 5. Executa o programa ----
echo ^>^> Executando main.py...
"%VENV_BIN%\python.exe" main.py

echo.
echo ^>^> Concluido.
pause
