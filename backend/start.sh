#!/bin/bash

# Backend development server startup script

set -e

echo "🐍 Starting FastAPI development server..."

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found. Please run setup.sh first."
    exit 1
fi

# Activate virtual environment
if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "win32" ]]; then
    source venv/Scripts/activate
else
    source venv/bin/activate
fi

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "❌ .env file not found. Please copy .env.example to .env and configure it."
    exit 1
fi

# Create development data if database doesn't exist
if [ ! -f "app.db" ]; then
    echo "📊 Creating development data..."
    python create_dev_data.py
fi

# Start the server
echo "🚀 Starting server at http://localhost:8000"
echo "📚 API documentation available at http://localhost:8000/docs"
echo "👤 Dev credentials: dev@example.com / devpassword123"
echo ""
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000