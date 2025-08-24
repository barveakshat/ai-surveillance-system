@echo off
title AI Surveillance System - Honeywell Campus Connect Hackathon

echo.
echo ========================================
echo    AI SURVEILLANCE SYSTEM
echo    Honeywell Campus Connect Hackathon
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8 or higher
    pause
    exit /b 1
)

REM Check if virtual environment exists
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo ERROR: Failed to create virtual environment
        pause
        exit /b 1
    )
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install requirements if needed
if not exist "venv\Lib\site-packages\opencv_python" (
    echo Installing requirements...
    pip install -r backend\requirements.txt
    if errorlevel 1 (
        echo ERROR: Failed to install requirements
        pause
        exit /b 1
    )
)

REM Run the startup script
echo.
echo Starting AI Surveillance System...
python run_system.py

pause
