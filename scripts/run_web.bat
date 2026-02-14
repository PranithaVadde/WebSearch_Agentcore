@echo off
REM SimpleChatbot Web GUI Runner for Windows
REM This script activates the virtual environment, installs dependencies, and launches the Flask web application

echo SimpleChatbot Web GUI Runner
echo ============================

REM Note: Using AWS CLI credentials from ~/.aws/credentials
REM If you need to use specific credentials, edit scripts/set_aws_credentials.bat
REM call "%~dp0set_aws_credentials.bat"

REM Navigate to project root
cd /d "%~dp0\.."

REM Create virtual environment if it doesn't exist
if not exist "venv_new" (
    echo Creating virtual environment...
    py -m venv venv_new
)

REM Activate virtual environment
echo Activating virtual environment...
call venv_new\Scripts\activate.bat

REM Upgrade pip
echo Upgrading pip...
py -m pip install --upgrade pip >nul 2>&1

REM Install dependencies
echo Installing dependencies...
pip install -e . >nul 2>&1

REM Run Flask web application
echo.
echo Starting SimpleChatbot Web GUI...
echo Opening browser at http://localhost:5000
echo Press Ctrl+C to stop the server
echo.

REM Open browser after a short delay
start "" http://localhost:5000

REM Start Flask app
py -m simplechatbot.web.app

REM Deactivate virtual environment
call venv_new\Scripts\deactivate.bat
