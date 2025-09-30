@echo off
REM Batch script to run RAG backend with supabase conda environment

echo ========================================
echo   RAG Backend Startup Script
echo ========================================
echo.

REM Activate conda supabase environment
echo Activating conda supabase environment...
call conda activate supabase
if %errorlevel% neq 0 (
    echo Error: Failed to activate supabase environment
    echo Please make sure conda is installed and supabase environment exists
    pause
    exit /b 1
)

REM Navigate to backend directory
echo Changing to backend directory...
cd /d "%~dp0"
if not exist "app\main.py" (
    echo Error: app\main.py not found. Please run this script from the backend directory.
    pause
    exit /b 1
)

REM Show environment info
echo.
echo Environment: %CONDA_DEFAULT_ENV%
echo Python: 
python --version
echo.

REM Set PYTHONPATH to include current directory
set PYTHONPATH=%CD%;%PYTHONPATH%

REM Start the server
echo Starting RAG backend server...
echo Server will be available at: http://localhost:8000
echo API docs will be at: http://localhost:8000/docs
echo.
echo Press Ctrl+C to stop the server
echo.

uvicorn app.main:app --reload --port 8000 --host 0.0.0.0

echo.
echo Server stopped.
pause