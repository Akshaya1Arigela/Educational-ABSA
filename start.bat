@echo off
title EduConnect Launcher
cd /d "%~dp0"

echo ============================================
echo   EduConnect - starting servers...
echo ============================================

if not exist .venv (
  echo [1/4] Creating Python virtual environment...
  python -m venv .venv
) else (
  echo [1/4] Virtual environment found.
)

echo [2/4] Checking backend dependencies...
.venv\Scripts\python.exe -m pip install -r requirements.txt -q

if not exist frontend\node_modules (
  echo [3/4] Installing frontend dependencies (one-time, takes a few minutes)...
  pushd frontend
  call npm install
  popd
) else (
  echo [3/4] Frontend dependencies found.
)

echo [4/4] Opening servers in two windows...
start "EduConnect Backend - port 8000" cmd /k "cd /d "%~dp0" && .venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000 --app-dir backend"

timeout /t 4 /nobreak >nul

start "EduConnect Frontend - port 5173" cmd /k "cd /d "%~dp0frontend" && npm run dev"

timeout /t 6 /nobreak >nul
start http://localhost:5173

echo.
echo Done! Backend = http://localhost:8000  Frontend = http://localhost:5173
echo Close the two black windows (or press Ctrl+C in them) to stop the servers.
timeout /t 5 >nul
