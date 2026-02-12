@echo off
echo ========================================
echo AI Resume Parser Agent - Quick Start
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH
    echo Please install Python 3.10+ from https://www.python.org/
    pause
    exit /b 1
)

echo [1/5] Checking Python installation...
python --version
echo.

REM Check if virtual environment exists
if not exist "venv" (
    echo [2/5] Creating virtual environment...
    python -m venv venv
    echo Virtual environment created!
) else (
    echo [2/5] Virtual environment already exists. Skipping...
)
echo.

REM Activate virtual environment
echo [3/5] Activating virtual environment...
call venv\Scripts\activate.bat
echo.

REM Install dependencies
echo [4/5] Installing dependencies...
echo This may take a few minutes...
pip install --upgrade pip
pip install -r requirements.txt
echo Dependencies installed!
echo.

REM Check for .env file
if not exist ".env" (
    echo [5/5] Creating .env file from template...
    copy .env.example .env
    echo.
    echo ========================================
    echo IMPORTANT: Configure your .env file!
    echo ========================================
    echo.
    echo Please edit .env and add:
    echo   1. Your OpenAI API key
    echo   2. A secure Flask secret key
    echo.
    echo Then download credentials.json from Google Cloud Console
    echo and place it in the project root directory.
    echo.
    echo See SETUP_GUIDE.md for detailed instructions.
    echo.
) else (
    echo [5/5] .env file already exists
    echo.
)

REM Check for credentials.json
if not exist "credentials.json" (
    echo ========================================
    echo WARNING: credentials.json not found!
    echo ========================================
    echo.
    echo Please download OAuth credentials from Google Cloud Console
    echo and save as credentials.json in the project root.
    echo.
    echo See SETUP_GUIDE.md for instructions.
    echo.
)

echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo Next steps:
echo   1. Edit .env with your API keys
echo   2. Add credentials.json from Google Cloud
echo   3. Run: python app.py
echo   4. Open: http://localhost:5000
echo.
echo For detailed setup instructions, see SETUP_GUIDE.md
echo.

pause
