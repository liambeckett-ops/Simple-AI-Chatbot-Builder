@echo off
echo Starting AI Chatbot Builder...
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    echo Please install Python 3.8 or higher
    pause
    exit /b 1
)

REM Check if we're in the right directory
if not exist "backend\main.py" (
    echo Error: Please run this script from the AI Chatbot Builder root directory
    pause
    exit /b 1
)

REM Install dependencies if needed
if not exist "backend\__pycache__" (
    echo Installing dependencies...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo Error: Failed to install dependencies
        pause
        exit /b 1
    )
)

REM Check for .env file
if not exist ".env" (
    echo.
    echo Warning: No .env file found!
    echo Please create a .env file with your API keys:
    echo OPENAI_API_KEY=your_openai_api_key_here
    echo OPENWEATHER_API_KEY=your_weather_api_key_here
    echo.
    echo The application will still run, but AI features may not work without API keys.
    pause
)

REM Start the application
echo.
echo Starting server on http://localhost:8080
echo Press Ctrl+C to stop the server
echo.

cd backend
python main.py

pause
