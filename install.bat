@echo off
echo =========================================
echo   Tour Recommender - Windows Installer
echo =========================================

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed. Please install Python 3.10 or higher.
    pause
    exit /b 1
)

echo Python found.

REM Create virtual environment if it doesn't exist
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip

REM Install requirements
echo Installing dependencies...
pip install -r requirements.txt

REM Create data directory
echo Setting up data directories...
if not exist "data" mkdir data
if not exist "static\images" mkdir static\images

REM Initialize database
echo Initializing database...
python -c "from app import init_db; init_db()"

echo.
echo =========================================
echo   Installation Complete!
echo =========================================
echo.
echo To start the application, run:
echo   venv\Scripts\activate.bat
echo   python app.py
echo.
echo Then open your browser and go to:
echo   http://127.0.0.1:5000
echo.
pause
