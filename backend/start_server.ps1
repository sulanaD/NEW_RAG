# PowerShell script to run RAG backend with supabase conda environment
param(
    [switch]$Help
)

if ($Help) {
    Write-Host "RAG Backend Startup Script" -ForegroundColor Green
    Write-Host "Usage: .\start_server.ps1" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "This script will:"
    Write-Host "1. Activate the conda supabase environment"
    Write-Host "2. Set up the Python path correctly"
    Write-Host "3. Start the uvicorn server"
    Write-Host ""
    Write-Host "Make sure you have:"
    Write-Host "- Conda installed and in PATH"
    Write-Host "- 'supabase' conda environment created"
    Write-Host "- All dependencies installed in the supabase environment"
    exit 0
}

Write-Host "========================================" -ForegroundColor Green
Write-Host "   RAG Backend Startup Script" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""

# Get the script directory (should be backend folder)
$BackendDir = Split-Path -Parent $MyInvocation.MyCommand.Path

# Change to backend directory
Set-Location $BackendDir
Write-Host "Backend directory: $BackendDir" -ForegroundColor Cyan

# Check if we have the main app file
if (-not (Test-Path "app\main.py")) {
    Write-Host "Error: app\main.py not found!" -ForegroundColor Red
    Write-Host "Please make sure you're running this from the backend directory" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

# Initialize conda for PowerShell if not already done
$CondaPath = (Get-Command conda -ErrorAction SilentlyContinue).Source
if (-not $CondaPath) {
    Write-Host "Error: conda not found in PATH!" -ForegroundColor Red
    Write-Host "Please install conda and add it to your PATH" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host "Found conda at: $CondaPath" -ForegroundColor Green

# Set environment variables to ensure conda works in subprocess
$env:CONDA_DEFAULT_ENV = "supabase"
$env:PYTHONPATH = "$BackendDir;$env:PYTHONPATH"

Write-Host "Setting PYTHONPATH to: $env:PYTHONPATH" -ForegroundColor Cyan
Write-Host ""

try {
    # Use conda run to execute in the supabase environment
    Write-Host "Starting server with conda run..." -ForegroundColor Yellow
    Write-Host "Environment: supabase" -ForegroundColor Green
    Write-Host "Server URL: http://localhost:8000" -ForegroundColor Green
    Write-Host "API Docs: http://localhost:8000/docs" -ForegroundColor Green
    Write-Host ""
    Write-Host "Press Ctrl+C to stop the server" -ForegroundColor Yellow
    Write-Host ""
    
    # Use conda run to ensure the environment is properly activated
    & conda run -n supabase uvicorn app.main:app --reload --port 8000 --host 0.0.0.0
    
} catch {
    Write-Host ""
    Write-Host "Error starting server: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host ""
    Write-Host "Troubleshooting steps:" -ForegroundColor Yellow
    Write-Host "1. Make sure 'supabase' conda environment exists: conda env list" -ForegroundColor White
    Write-Host "2. Install dependencies: conda activate supabase && pip install -r requirements.txt" -ForegroundColor White
    Write-Host "3. Check if uvicorn is installed: conda activate supabase && uvicorn --version" -ForegroundColor White
}

Write-Host ""
Write-Host "Server stopped." -ForegroundColor Yellow
Read-Host "Press Enter to exit"