@echo off
setlocal enabledelayedexpansion

echo.
echo ========================================
echo Starting AI Resume Analysis Engine
echo ========================================
echo.

REM Get the project directory
set PROJECT_DIR=%~dp0
cd /d "%PROJECT_DIR%"

REM Check if venv exists
if not exist venv (
    echo ERROR: Virtual environment not found
    echo Please run setup.bat first
    pause
    exit /b 1
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Check if .env exists
if not exist .env (
    echo ERROR: .env file not found
    echo Please run setup.bat first
    pause
    exit /b 1
)

echo.
echo Checking configuration...
for /f "tokens=2 delims==" %%A in ('findstr /R "GROQ_API_KEY" .env') do set GROQ_KEY=%%A
if "!GROQ_KEY!"=="" (
    echo ERROR: GROQ_API_KEY not set in .env
    echo Please edit .env and add your Groq API key
    pause
    exit /b 1
)

echo OK - Configuration found
echo.
echo Starting services...
echo.

REM Start backend in new window
echo [Backend] Starting FastAPI server...
start "Resume Analysis - Backend" cmd /k "cd /d "%PROJECT_DIR%backend" && python main.py"

REM Wait for backend to start
timeout /t 3 /nobreak

REM Start frontend
echo [Frontend] Starting Streamlit UI...
cd /d "%PROJECT_DIR%"
streamlit run frontend/app.py

pause
