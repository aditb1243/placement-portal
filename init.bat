@echo off
setlocal

echo Checking prerequisites...

python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Python not found. Install Python 3.10+ first.
    pause
    exit /b 1
)

node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Node.js not found. Install Node.js 18+ first.
    pause
    exit /b 1
)

docker info >nul 2>&1
if %errorlevel% neq 0 (
    echo Docker not running. Redis and MailHog won't be available.
) else (
    docker-compose pull >nul 2>&1
    echo Docker containers pulled.
)

echo Setting up backend...
if not exist "backend\venv" (
    pushd backend
    python -m venv venv
    call venv\Scripts\activate.bat >nul 2>&1
    pip install -q -r requirements.txt >nul 2>&1
    call deactivate >nul 2>&1
    popd
) else (
    pushd backend
    call venv\Scripts\activate.bat >nul 2>&1
    pip install -q -r requirements.txt >nul 2>&1
    call deactivate >nul 2>&1
    popd
)
echo Backend ready.

echo Setting up frontend...
pushd frontend
call npm install >nul 2>&1
popd
echo Frontend ready.

echo.
echo Setup done.
echo   Flask API:    http://localhost:5000
echo   Vue Frontend: http://localhost:8080
echo   MailHog UI:   http://localhost:8025
echo.
endlocal
