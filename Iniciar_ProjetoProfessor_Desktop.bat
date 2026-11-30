@echo off
chcp 65001 >nul
title ProjetoProfessor — Sala de Aula Dinamica (Desktop Launcher)
cd /d "%~dp0"

echo ======================================================================
echo   PROJETOPROFESSOR — INICIANDO MODO APLICATIVO DESKTOP
echo   Disciplinas: ED1 (C) ^| RC1 (Redes TCP/IP) ^| MLP3 (C# e .NET)
echo ======================================================================

REM 1. Inicia o Backend FastAPI na porta 8000 se ainda nao estiver ativo
netstat -ano | findstr ":8000 " | findstr "LISTENING" >nul
if %errorlevel% neq 0 (
    echo [1/3] Iniciando Cérebro FastAPI na porta 8000...
    start "ProjetoProfessor - Backend FastAPI" /min "%~dp0.venv\Scripts\python.exe" -m uvicorn Cerebro.api:app --host 127.0.0.1 --port 8000
    timeout /t 2 /nobreak >nul
) else (
    echo [1/3] Backend FastAPI ja esta online na porta 8000.
)

REM 2. Inicia o Frontend Vite na porta 5173 se ainda nao estiver ativo
netstat -ano | findstr ":5173 " | findstr "LISTENING" >nul
if %errorlevel% neq 0 (
    echo [2/3] Iniciando interface VisualDoProfessor na porta 5173...
    start "ProjetoProfessor - Frontend Vite" /min cmd /c "cd /d "%~dp0VisualDoProfessor" && npm run dev -- --host 127.0.0.1 --port 5173"
    timeout /t 2 /nobreak >nul
) else (
    echo [2/3] Frontend VisualDoProfessor ja esta online na porta 5173.
)

REM 3. Abre em janela nativa dedicada (Modo App Desktop sem barra de endereco)
echo [3/3] Abrindo janela Desktop do ProjetoProfessor...
where msedge >nul 2>nul
if %errorlevel% equ 0 (
    start "" msedge --app=http://localhost:5173 --window-size=1440,900
    exit /b 0
)

where chrome >nul 2>nul
if %errorlevel% equ 0 (
    start "" chrome --app=http://localhost:5173 --window-size=1440,900
    exit /b 0
)

start "" "http://localhost:5173"
exit /b 0

