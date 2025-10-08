#!/bin/bash
# Start backend API server

echo "Starting Learn From The Best - Backend API"
echo "=========================================="

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Error: Virtual environment not found. Run setup first."
    exit 1
fi

# Activate virtual environment
source venv/bin/activate

# Check if Ollama is running
if ! curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo "Warning: Ollama doesn't seem to be running"
    echo "Start it with: brew services start ollama"
    exit 1
fi

# Check if PostgreSQL is running
if ! pg_isready -h localhost -p 5432 > /dev/null 2>&1; then
    echo "Warning: PostgreSQL doesn't seem to be running"
    echo "Start it with: brew services start postgresql@15"
    exit 1
fi

# Start backend
echo "Starting FastAPI server on http://localhost:8000"
echo "Press Ctrl+C to stop"
echo ""

cd backend
uvicorn app.main:app --reload --port 8000
