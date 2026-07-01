@echo off
set PORT=8000
echo Checking for any process running on port %PORT%...

:: Find the PID of the process listening on port 8000 and kill it
for /f "tokens=5" %%a in ('netstat -aon ^| findstr /R /C:"LISTENING" ^| findstr ":%PORT%"') do (
    echo Found process with PID %%a using port %PORT%. Terminating safely...
    taskkill /F /PID %%a
    timeout /t 2 /nobreak >nul
)

echo.
echo No conflicting processes found on port %PORT%.
echo Starting Fake News Detection System...
echo.

uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
