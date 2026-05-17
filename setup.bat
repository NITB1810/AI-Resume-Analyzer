@echo off
setlocal enabledelayedexpansion

echo.
echo ========================================
echo AI Resume Analysis Engine - Setup
echo ========================================
echo.

REM Get the project directory
set PROJECT_DIR=%~dp0
cd /d "%PROJECT_DIR%"

echo [1/5] Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://www.python.org
    pause
    exit /b 1
)
echo OK - Python found

echo.
echo [2/5] Creating virtual environment...
if exist venv (
    echo Virtual environment already exists
) else (
    python -m venv venv
    if errorlevel 1 (
        echo ERROR: Failed to create virtual environment
        pause
        exit /b 1
    )
    echo OK - Virtual environment created
)

echo.
echo [3/5] Activating virtual environment...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo ERROR: Failed to activate virtual environment
    pause
    exit /b 1
)
echo OK - Virtual environment activated

echo.
echo [4/5] Installing dependencies...
pip install -r requirements.txt --quiet
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    echo Trying alternative installation...
    pip install fastapi uvicorn streamlit mysql-connector-python groq pydantic python-dotenv httpx uvloop
    if errorlevel 1 (
        echo ERROR: Failed to install packages
        pause
        exit /b 1
    )
)
echo OK - Dependencies installed

echo.
echo [5/5] Checking configuration...
if not exist .env (
    echo WARNING: .env file not found
    echo Creating .env from template...
    copy .env.example .env >nul
    echo Please edit .env and add your Groq API key!
    echo.
    echo Opening .env for editing...
    timeout /t 2 /nobreak
    notepad .env
)

echo.
echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo Next steps:
echo 1. Make sure .env has your Groq API key
echo 2. Ensure MySQL is running
echo 3. Run: start_services.bat
echo.
pause
