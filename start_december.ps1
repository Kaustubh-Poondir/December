$ErrorActionPreference = "Stop"

Set-Location $PSScriptRoot

Write-Host ""
Write-Host "D E C E M B E R" -ForegroundColor Cyan
Write-Host "Genesis Startup Protocol"
Write-Host ""

# Verify Python environment

$python = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"

if (-not (Test-Path $python)) {
    Write-Host "Virtual environment not found." -ForegroundColor Red
    exit 1
}

Write-Host "[OK] Python environment" -ForegroundColor Green

# Verify Ollama installation

if (-not (Get-Command ollama -ErrorAction SilentlyContinue)) {
    Write-Host "Ollama is not installed or unavailable." -ForegroundColor Red
    exit 1
}

Write-Host "[OK] Ollama installation" -ForegroundColor Green

# Check Ollama server

try {
    $null = Invoke-RestMethod `
        -Uri "http://127.0.0.1:11434/api/tags" `
        -TimeoutSec 5
}
catch {
    Write-Host "Starting Ollama server..." -ForegroundColor Yellow

    $env:OLLAMA_MODELS = Join-Path $PSScriptRoot "models\ollama"

    Start-Process `
        -FilePath "ollama" `
        -ArgumentList "serve" `
        -WindowStyle Minimized

    $ready = $false

    for ($i = 0; $i -lt 30; $i++) {
        Start-Sleep -Seconds 1

        try {
            $null = Invoke-RestMethod `
                -Uri "http://127.0.0.1:11434/api/tags" `
                -TimeoutSec 2

            $ready = $true
            break
        }
        catch {
            # Wait for server initialisation
        }
    }

    if (-not $ready) {
        Write-Host "Ollama server unavailable." -ForegroundColor Red
        exit 1
    }
}

Write-Host "[OK] Ollama server" -ForegroundColor Green

# Verify December model

$models = Invoke-RestMethod `
    -Uri "http://127.0.0.1:11434/api/tags"

if ($models.models.name -notcontains "december:genesis") {
    Write-Host "December model not found." -ForegroundColor Red
    Write-Host "Check the Ollama model directory."
    exit 1
}

Write-Host "[OK] December model" -ForegroundColor Green

# Launch December

Write-Host ""
Write-Host "Initialisation complete." -ForegroundColor Cyan
Write-Host "Launching December..."
Write-Host ""

& $python main.py

exit $LASTEXITCODE