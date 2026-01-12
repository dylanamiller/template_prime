#!/bin/bash

# Frontend development server startup script

set -e

echo "⚛️  Starting React development server..."

# Check if node_modules exists
if [ ! -d "node_modules" ]; then
    echo "❌ Dependencies not installed. Please run setup.sh first."
    exit 1
fi

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "❌ .env file not found. Please copy .env.example to .env and configure it."
    exit 1
fi

# Start the development server
echo "🚀 Starting server at http://localhost:5173"
echo "🔗 Make sure the backend is running at http://localhost:8000"
echo ""
npm run dev