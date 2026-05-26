# Windows batch file to run both services

@echo off
echo Stock Dashboard - Starting Services
echo ====================================
echo Backend: http://localhost:8000
echo Frontend: http://localhost:3000
echo API Docs: http://localhost:8000/docs
echo ====================================

cd /d "%~dp0"

echo Starting FastAPI backend...
start cmd /k "cd backend && python -m venv venv && call venv\Scripts\activate && pip install -r requirements.txt && python -m uvicorn main:app --reload --port 8000"

timeout /t 3 /nobreak

echo Starting React frontend...
start cmd /k "cd frontend && npm install && npm run dev"

echo Services started! Press Ctrl+C in each window to stop.
pause
