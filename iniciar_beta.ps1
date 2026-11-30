$ErrorActionPreference = "Stop"

$Raiz = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $Raiz

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "  ProjetoProfessor - Sala de Aula Beta    " -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan

$PythonVenv = Join-Path $Raiz ".venv\Scripts\python.exe"
if (-not (Test-Path $PythonVenv)) {
    Write-Host "[1/3] Criando ambiente virtual Python (.venv)..." -ForegroundColor Yellow
    python -m venv (Join-Path $Raiz ".venv")
    & $PythonVenv -m pip install --upgrade pip
    & $PythonVenv -m pip install -r (Join-Path $Raiz "requirements.txt")
}

$FrontendDir = Join-Path $Raiz "VisualDoProfessor"
$NodeModules = Join-Path $FrontendDir "node_modules"
if (-not (Test-Path $NodeModules)) {
    Write-Host "[2/3] Instalando dependencias do VisualDoProfessor..." -ForegroundColor Yellow
    Push-Location $FrontendDir
    npm install
    Pop-Location
}

Write-Host "[3/3] Iniciando Backend (FastAPI) e Frontend (Vite)..." -ForegroundColor Green
Write-Host "  -> Interface do Professor: http://localhost:5173" -ForegroundColor Green
Write-Host "  -> Documentacao da API:    http://127.0.0.1:8000/docs" -ForegroundColor DarkGray

$KiwixDir = Join-Path $Raiz "Biblioteca\dados\kiwix"
$KiwixExe = Join-Path $KiwixDir "kiwix-serve.exe"
$ArquivosZim = @(Get-ChildItem -Path $KiwixDir -Filter "*.zim" -ErrorAction SilentlyContinue)
$KiwixProc = $null

if ((Test-Path $KiwixExe) -and ($ArquivosZim.Count -gt 0)) {
    $CaminhosZim = $ArquivosZim | ForEach-Object { $_.FullName }
    $ArgsKiwix = @("--port=8888") + $CaminhosZim
    $KiwixProc = Start-Process -FilePath $KiwixExe -ArgumentList $ArgsKiwix -WorkingDirectory $KiwixDir -PassThru
    Write-Host "  -> Kiwix Offline ativo:    http://127.0.0.1:8888 ($($ArquivosZim.Count) arquivo(s) .zim)" -ForegroundColor Cyan
} elseif (Test-Path $KiwixExe) {
    Write-Host "  -> kiwix-serve.exe instalado em Biblioteca\dados\kiwix (adicione um .zim para ativar offline)" -ForegroundColor DarkCyan
}

Write-Host "  Pressione Ctrl+C para encerrar ou feche as janelas abertas." -ForegroundColor DarkGray

$BackendProc = Start-Process -FilePath $PythonVenv `
    -ArgumentList "-m", "uvicorn", "Cerebro.api:app", "--host", "127.0.0.1", "--port", "8000", "--reload" `
    -WorkingDirectory $Raiz `
    -PassThru

try {
    Push-Location $FrontendDir
    npm run dev
} finally {
    Pop-Location
    if ($BackendProc -and -not $BackendProc.HasExited) {
        Stop-Process -Id $BackendProc.Id -Force -ErrorAction SilentlyContinue
    }
    if ($KiwixProc -and -not $KiwixProc.HasExited) {
        Stop-Process -Id $KiwixProc.Id -Force -ErrorAction SilentlyContinue
    }
}

