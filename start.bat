@echo off
echo.
echo ========================================
echo AI Resume Analysis Engine - Startup
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    pause
    exit /b 1
)

REM Start Backend
echo Starting Backend API...
start cmd /k "cd backend && python main.py"

REM Wait for backend to start
timeout /t 3 /nobreak

REM Start Frontend
echo Starting Frontend UI...
start cmd /k "streamlit run frontend/app.py"

echo.
echo ========================================
echo Services started!
echo.
echo Backend API: http://localhost:8000
echo Frontend UI: http://localhost:8501
echo.
echo Press Ctrl+C in each window to stop services
echo ========================================
echo.

pause
