# Brewline Chatbot — one-command quickstart (Windows / PowerShell)
# Usage:  .\quickstart.ps1

$ErrorActionPreference = "Stop"

Write-Host ""
Write-Host "Chatbot Service - Quickstart" -ForegroundColor Cyan
Write-Host "============================="

$envPath = "backend\.env"
if (-not (Test-Path $envPath)) {
    Write-Host "No backend\.env found. Let's create one." -ForegroundColor Yellow
    $key = Read-Host "Paste your Anthropic API key (starts with sk-ant-)"
    if ([string]::IsNullOrWhiteSpace($key)) {
        Write-Host "API key is required. Aborting." -ForegroundColor Red
        exit 1
    }
    @"
DATABASE_URL=postgresql+psycopg://chatbot:chatbot@localhost:5433/chatbot
ANTHROPIC_API_KEY=$key
ANTHROPIC_MODEL=claude-haiku-4-5-20251001
MAX_DOC_CHARS=50000
HISTORY_TURNS=20
"@ | Set-Content -Path $envPath -Encoding utf8
    Write-Host "Wrote $envPath" -ForegroundColor Green
} else {
    Write-Host "Using existing $envPath" -ForegroundColor Green
}

Write-Host ""
Write-Host "Starting Postgres + backend..." -ForegroundColor Cyan
docker compose up --build -d
if ($LASTEXITCODE -ne 0) {
    Write-Host "docker compose failed. Is Docker running?" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "Up and running." -ForegroundColor Green
Write-Host ""
Write-Host "  Admin (upload docs):  http://localhost:8000/admin"
Write-Host "  Health check:         http://localhost:8000/health"
Write-Host ""
Write-Host "Stop with:  docker compose down"
