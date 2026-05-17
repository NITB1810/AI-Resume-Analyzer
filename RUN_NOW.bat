@echo off
setlocal enabledelayedexpansion

echo.
echo ========================================
echo AI Resume Analysis Engine - STARTUP
echo ========================================
echo.

REM Get the project directory
set PROJECT_DIR=%~dp0
cd /d "%PROJECT_DIR%"

REM Activate virtual environment
call venv\Scripts\activate.bat

echo.
echo Checking configuration...
if not exist .env (
    echo ERROR: .env file not found!
    echo Please create .env file with your Groq API key
    echo.
    echo Copy .env.example to .env and edit it
    pause
    exit /b 1
)

echo Configuration found
echo.

echo Starting Backend (FastAPI)...
start "Resume Analysis Backend" cmd /k "cd /d "%PROJECT_DIR%backend" && uvicorn main:app --host 0.0.0.0 --port 8000 --reload"

echo Waiting for backend to start...
timeout /t 3 /nobreak

echo.
echo Starting Frontend (Streamlit)...
cd /d "%PROJECT_DIR%"
streamlit run frontend/app.py

pause