#!/bin/bash
# HCLTech Knowledge Navigator - Linux/Mac Startup Script

echo "========================================"
echo "HCLTech Knowledge Navigator"
echo "Starting Backend API Server"
echo "========================================"
echo ""

# Check if virtual environment exists
if [ ! -d "backend/venv" ]; then
    echo "Creating virtual environment..."
    cd backend
    python3 -m venv venv
    cd ..
fi

# Activate virtual environment
echo "Activating virtual environment..."
source backend/venv/bin/activate

# Install dependencies
echo ""
echo "Checking dependencies..."
pip install -q -r backend/requirements.txt

# Check for .env file
if [ ! -f "backend/.env" ]; then
    echo ""
    echo "WARNING: .env file not found!"
    echo "Please copy .env.example to .env and configure your Azure credentials."
    echo ""
    exit 1
fi

# Start the server
echo ""
echo "========================================"
echo "Starting API Server..."
echo "========================================"
echo ""
echo "API Documentation: http://localhost:8000/docs"
echo "Health Check: http://localhost:8000/api/health"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

cd backend
python -m app.main
