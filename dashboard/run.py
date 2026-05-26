# Quick start script to run both backend and frontend

import subprocess
import os
import sys
import time

def run_backend():
    """Run FastAPI backend"""
    print("Starting FastAPI backend...")
    backend_path = os.path.join(os.path.dirname(__file__), 'backend')
    env = os.environ.copy()
    env['PYTHONUNBUFFERED'] = '1'
    
    subprocess.Popen(
        [sys.executable, '-m', 'uvicorn', 'main:app', '--reload', '--port', '8000'],
        cwd=backend_path,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )

def run_frontend():
    """Run React frontend"""
    print("Starting React frontend...")
    frontend_path = os.path.join(os.path.dirname(__file__), 'frontend')
    time.sleep(3)  # Wait for backend to start
    
    if sys.platform == 'win32':
        subprocess.Popen(['npm', 'run', 'dev'], cwd=frontend_path, shell=True)
    else:
        subprocess.Popen(['npm', 'run', 'dev'], cwd=frontend_path)

if __name__ == '__main__':
    print("Stock Dashboard - Starting Both Services")
    print("=" * 50)
    print("Backend will run on: http://localhost:8000")
    print("Frontend will run on: http://localhost:3000")
    print("API Docs: http://localhost:8000/docs")
    print("=" * 50)
    
    run_backend()
    run_frontend()
    
    print("\nBoth services are starting...")
    print("Press Ctrl+C to stop")
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nShutting down...")
        sys.exit(0)
