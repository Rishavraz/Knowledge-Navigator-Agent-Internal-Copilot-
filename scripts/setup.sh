#!/bin/bash

# HCLTech Knowledge Navigator - Setup Script

set -e

echo "🚀 Setting up HCLTech Knowledge Navigator"
echo "=========================================="

# Check if we're in the right directory
if [ ! -d "backend" ] || [ ! -d "frontend" ]; then
    echo "❌ Error: Please run this script from the project root directory"
    exit 1
fi

# Setup backend
echo "📦 Setting up backend..."
cd backend

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "🐍 Creating Python virtual environment..."
    python -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate  # Linux/Mac
# For Windows, use: venv\Scripts\activate

# Install dependencies
echo "📚 Installing Python dependencies..."
pip install -r requirements.txt

# Setup frontend
echo "🎨 Setting up frontend..."
cd ../frontend

if [ -f "package.json" ]; then
    echo "📦 Installing Node.js dependencies..."
    npm install
else
    echo "⚠️  Frontend package.json not found - skipping frontend setup"
fi

cd ..

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo "📝 Creating .env file from template..."
    cp .env.example .env
    echo "⚠️  Please edit .env file with your Azure credentials"
fi

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Edit .env file with your Azure credentials"
echo "2. Run tests: python backend/tests/test_navigator.py"
echo "3. Start backend: python backend/app/main.py"
echo "4. Start frontend: cd frontend && npm start"
echo ""
echo "Happy coding! 🎉"