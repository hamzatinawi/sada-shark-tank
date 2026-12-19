# Sada (صدى) One-Click Setup Script for Windows PowerShell
# Creates .venv, installs Python & Node packages, generates brand assets, backup audio, deck, and cue cards.

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $Root

Write-Host "=== Sada (صدى) Project Setup ===" -ForegroundColor Cyan

# 1. Create Python virtual environment if missing
if (-not (Test-Path ".venv\Scripts\python.exe")) {
    Write-Host "[1/5] Creating Python virtual environment (.venv)..." -ForegroundColor Yellow
    python -m venv .venv
} else {
    Write-Host "[1/5] Python virtual environment (.venv) already exists." -ForegroundColor Green
}

$VenvPy = Join-Path $Root ".venv\Scripts\python.exe"

# 2. Install Python dependencies
Write-Host "[2/5] Installing Python backend and generator packages..." -ForegroundColor Yellow
& $VenvPy -m pip install --upgrade pip
& $VenvPy -m pip install -r backend\requirements.txt -r scripts\requirements.txt

# 3. Install Frontend dependencies
Write-Host "[3/5] Installing Frontend npm packages..." -ForegroundColor Yellow
Push-Location (Join-Path $Root "frontend")
npm install
Pop-Location

# 4. Generate visual assets, starter backup audio, PowerPoint deck, and printable cue cards
Write-Host "[4/5] Generating visual assets, backup audio, deck, and cue cards..." -ForegroundColor Yellow
& $VenvPy scripts\generate_assets.py
& $VenvPy scripts\generate_backup_audio.py
& $VenvPy scripts\build_deck.py
& $VenvPy scripts\generate_cue_cards.py

# 5. Copy .env.example if .env does not exist yet
if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
    Write-Host "[5/5] Created starter .env from .env.example (optional: add ElevenLabs key for Live API mode)." -ForegroundColor Green
} else {
    Write-Host "[5/5] .env already exists." -ForegroundColor Green
}

Write-Host ""
Write-Host "Setup complete! Run .\start.ps1 to launch the Sada live demo." -ForegroundColor Cyan
