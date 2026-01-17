@echo off
REM Quick start script for Windows

echo ========================================
echo RAG Pipeline Optimizer - Quick Start
echo ========================================
echo.

REM Check if venv exists
if not exist "venv\" (
    echo Virtual environment not found. Please run setup.bat first.
    echo.
    pause
    exit /b 1
)

REM Check if .env exists
if not exist ".env" (
    echo .env file not found. Please run setup.bat first.
    echo.
    pause
    exit /b 1
)

echo Starting backend server...
start cmd /k "cd /d %CD% && venv\Scripts\activate && uvicorn backend.main:app --reload --port 8000"

REM Wait a moment for backend to start
timeout /t 3 /nobreak > nul

echo Starting frontend...
start cmd /k "cd /d %CD% && venv\Scripts\activate && streamlit run frontend/app.py"

echo.
echo ========================================
echo Both servers are starting...
echo ========================================
echo.
echo Backend: http://localhost:8000
echo Frontend: http://localhost:8501
echo.
echo Press any key to stop all servers...
pause > nul

REM Kill processes (optional cleanup)
echo Shutting down...
