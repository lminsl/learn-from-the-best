#!/bin/bash
# Start both backend and frontend for Learn From The Best

set -e  # Exit on error

echo "========================================"
echo "Learn From The Best - Starting All Services"
echo "========================================"
echo ""

# Cleanup function to kill both processes
cleanup() {
    echo ""
    echo "Shutting down services..."
    if [ ! -z "$BACKEND_PID" ]; then
        kill $BACKEND_PID 2>/dev/null || true
    fi
    if [ ! -z "$FRONTEND_PID" ]; then
        kill $FRONTEND_PID 2>/dev/null || true
    fi
    echo "All services stopped."
    exit 0
}

# Set up trap to catch Ctrl+C
trap cleanup SIGINT SIGTERM

# Check prerequisites
echo "Checking prerequisites..."

# Check virtual environment
if [ ! -d "venv" ]; then
    echo "❌ Error: Virtual environment not found."
    echo "Run: python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt"
    exit 1
fi

# Check node_modules
if [ ! -d "frontend/node_modules" ]; then
    echo "❌ Error: Frontend dependencies not installed."
    echo "Run: cd frontend && npm install"
    exit 1
fi

# Check PostgreSQL
if ! pg_isready -h localhost -p 5432 > /dev/null 2>&1; then
    echo "❌ Error: PostgreSQL not running."
    echo "Start with: brew services start postgresql@15"
    exit 1
fi

# Check Ollama
if ! curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo "❌ Error: Ollama not running."
    echo "Start with: brew services start ollama"
    exit 1
fi

echo "✅ All prerequisites running"
echo ""

# Start backend
echo "Starting backend on http://localhost:8000..."
source venv/bin/activate
cd backend
uvicorn app.main:app --reload --port 8000 > ../backend.log 2>&1 &
BACKEND_PID=$!
cd ..
sleep 3  # Give backend time to start

# Check if backend started successfully
if ! kill -0 $BACKEND_PID 2>/dev/null; then
    echo "❌ Error: Backend failed to start. Check backend.log for details."
    tail -20 backend.log
    exit 1
fi

# Test backend
if curl -s http://localhost:8000/api/figures > /dev/null 2>&1; then
    echo "✅ Backend started successfully (PID: $BACKEND_PID)"
else
    echo "⚠️  Backend started but API not responding yet (may need a moment)"
fi
echo ""

# Start frontend
echo "Starting frontend on http://localhost:3000..."
cd frontend
npm run dev > ../frontend.log 2>&1 &
FRONTEND_PID=$!
cd ..
sleep 5  # Give frontend time to start

# Check if frontend started successfully
if ! kill -0 $FRONTEND_PID 2>/dev/null; then
    echo "❌ Error: Frontend failed to start. Check frontend.log for details."
    tail -20 frontend.log
    cleanup
    exit 1
fi

echo "✅ Frontend started successfully (PID: $FRONTEND_PID)"
echo ""
echo "========================================"
echo "🚀 All services running!"
echo "========================================"
echo ""
echo "Open in browser: http://localhost:3000"
echo ""
echo "Logs:"
echo "  Backend:  tail -f backend.log"
echo "  Frontend: tail -f frontend.log"
echo ""
echo "Press Ctrl+C to stop all services"
echo ""

# Keep script running and show logs
tail -f backend.log frontend.log &
TAIL_PID=$!

# Wait for user to press Ctrl+C
wait $TAIL_PID 2>/dev/null || true
