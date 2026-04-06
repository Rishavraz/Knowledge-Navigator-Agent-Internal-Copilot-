@echo off
REM HCLTech Knowledge Navigator - Windows Startup Script

echo ========================================
echo HCLTech Knowledge Navigator
echo Starting Backend API Server
echo ========================================
echo.

REM Check if virtual environment exists
if not exist "backend\venv" (
    echo Creating virtual environment...
    cd backend
    python -m venv venv
    cd ..
)

REM Activate virtual environment
echo Activating virtual environment...
call backend\venv\Scripts\activate.bat

REM Install dependencies
echo.
echo Checking dependencies...
pip install -q -r backend\requirements.txt

REM Check for .env file
if not exist "backend\.env" (
    echo.
    echo WARNING: .env file not found!
    echo Please copy .env.example to .env and configure your Azure credentials.
    echo.
    pause
    exit /b 1
)

REM Start the server
echo.
echo ========================================
echo Starting API Server...
echo ========================================
echo.
echo API Documentation: http://localhost:8000/docs
echo Health Check: http://localhost:8000/api/health
echo.
echo Press Ctrl+C to stop the server
echo.

cd backend
python -m app.main

pause
