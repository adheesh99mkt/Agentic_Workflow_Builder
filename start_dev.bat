@echo off
echo Starting AI Platform Development Environment...

REM Start Backend
start "Backend API" cmd /k "cd backend && python main.py"

REM Start Frontend
start "Frontend App" cmd /k "cd frontend && npm run dev"

REM Start Simple Client
start "Simple Client Server" cmd /k "python -m http.server 8081"

echo All services started in separate windows.
echo Frontend: http://localhost:5173 (or 3000)
echo API Docs: http://localhost:8000/docs
echo Simple Client: http://localhost:8081/simple_client.html
pause
