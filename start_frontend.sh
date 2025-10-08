#!/bin/bash
# Start frontend dev server

echo "Starting Learn From The Best - Frontend"
echo "========================================"

# Check if node_modules exists
if [ ! -d "frontend/node_modules" ]; then
    echo "Error: node_modules not found. Run 'cd frontend && npm install' first."
    exit 1
fi

# Start frontend
echo "Starting Next.js dev server on http://localhost:3000"
echo "Press Ctrl+C to stop"
echo ""

cd frontend
npm run dev
