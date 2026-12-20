@echo off
title RYDER-CALLIX
cd /d %~dp0

echo Stopping old servers if running...
powershell -NoProfile -Command "Get-NetTCPConnection -LocalPort 8000,5173 -ErrorAction SilentlyContinue | Select-Object -ExpandProperty OwningProcess -Unique | ForEach-Object { if ($_ -is [int]) { Stop-Process -Id $_ -Force -ErrorAction SilentlyContinue } }" >nul 2>&1
timeout /t 2 /nobreak >nul

echo Starting RYDER-CALLIX backend...
start "RC-Backend" cmd /k "cd /d %~dp0backend && python -m uvicorn app.main:app --host 127.0.0.1 --port 8000"

echo Starting RYDER-CALLIX frontend...
start "RC-Frontend" cmd /k "cd /d %~dp0frontend && npm run dev -- --host 127.0.0.1 --port 5173 --bypass-lock"

echo Waiting for backend to be ready...
:waitloop
powershell -NoProfile -Command "try { (Invoke-WebRequest -Uri http://127.0.0.1:8000/api/health -UseBasicParsing -TimeoutSec 2).StatusCode } catch { exit 1 }" >nul 2>&1
if errorlevel 1 (
    timeout /t 2 /nobreak >nul
    goto waitloop
)

echo Opening browser...
start "" "http://localhost:5173"

echo Done. Keep the two server windows open.