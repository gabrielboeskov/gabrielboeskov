#!/bin/bash
# Shell script to run both services

echo "Stock Dashboard - Starting Services"
echo "===================================="
echo "Backend: http://localhost:8000"
echo "Frontend: http://localhost:3000"
echo "API Docs: http://localhost:8000/docs"
echo "===================================="

cd "$(dirname "$0")"

# Start backend in background
echo "Starting FastAPI backend..."
cd backend
python -m venv venv 2>/dev/null || true
source venv/bin/activate 2>/dev/null || source venv/Scripts/activate
pip install -q -r requirements.txt
python -m uvicorn main:app --reload --port 8000 &
BACKEND_PID=$!

# Wait a bit for backend to start
sleep 3

# Start frontend
echo "Starting React frontend..."
cd ../frontend
npm install -q 2>/dev/null || true
npm run dev &
FRONTEND_PID=$!

# Handle cleanup
trap "kill $BACKEND_PID $FRONTEND_PID" EXIT

echo "Services started!"
echo "Press Ctrl+C to stop"

wait
