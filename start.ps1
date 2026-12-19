# Sada (صدى) One-Click Stage Launcher for Windows PowerShell
# Starts FastAPI backend (port 8000) and Vite React frontend (port 5173), then opens the browser.

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$VenvPy = Join-Path $Root ".venv\Scripts\python.exe"

if (-not (Test-Path $VenvPy)) {
    Write-Host "Virtual environment not found. Running setup.ps1 first..." -ForegroundColor Yellow
    & (Join-Path $Root "setup.ps1")
}

Write-Host "Starting Sada Backend (FastAPI on http://127.0.0.1:8000)..." -ForegroundColor Cyan
$BackendCmd = "Set-Location '$Root\backend'; & '$VenvPy' -m uvicorn main:app --reload --host 127.0.0.1 --port 8000"
Start-Process powershell -ArgumentList "-NoExit", "-Command", $BackendCmd

Write-Host "Starting Sada Frontend (Vite on http://localhost:5173)..." -ForegroundColor Cyan
$FrontendCmd = "Set-Location '$Root\frontend'; npm run dev"
Start-Process powershell -ArgumentList "-NoExit", "-Command", $FrontendCmd

Write-Host "Waiting for dev servers to warm up..." -ForegroundColor Yellow
Start-Sleep -Seconds 3

Write-Host "Opening Sada Demo in browser: http://localhost:5173" -ForegroundColor Green
Start-Process "http://localhost:5173"

Write-Host ""
Write-Host "STAGE SHORTCUTS:" -ForegroundColor Cyan
Write-Host "  Ctrl+Shift+D  -> Instant toggle between LIVE API and DEMO MODE (Offline Backup)"
Write-Host "  Key 1         -> Play Before (Robotic) audio"
Write-Host "  Key 2         -> Play After (Restored) audio"
Write-Host "  Key 3         -> Play Judge Greeting audio"
