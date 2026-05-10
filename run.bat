@echo off
setlocal enabledelayedexpansion

REM ---- Doctor checks ----
where python >nul 2>nul
if %ERRORLEVEL% neq 0 (
    echo Error: python is not installed. Please install Python 3.10+ first.
    pause
    exit /b 1
)

if not exist requirements.txt (
    echo Error: requirements.txt not found. Please ensure you are in the project root.
    pause
    exit /b 1
)

REM ---- Virtual environment ----
if not exist env (
    echo Creating virtual environment...
    python -m venv env
)

call env\Scripts\activate

echo Updating pip and installing dependencies...
python -m pip install --quiet --upgrade pip
python -m pip install --quiet -r requirements.txt

:: ---- Auto-formatting Setup ----
echo Checking developer tools...
call pip install --quiet pre-commit
call pre-commit install > nul

REM ---- Port check & fallback ----
set PORT=8000

:check_port
netstat -ano | findstr ":%PORT% " >nul 2>nul
if %ERRORLEVEL% equ 0 goto port_in_use
goto launch

:port_in_use
echo.
echo   WARNING: Port %PORT% is already in use.
echo.
echo     1) Kill the existing process and restart
echo     2) Use a different port (auto)
echo     3) Abort
echo.
set /p choice="  Choose [1-3]: "

if "%choice%"=="1" goto kill_port
if "%choice%"=="2" goto find_port
exit /b 1

:kill_port
for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":%PORT% "') do (
    set PID=%%a
)
echo  Killing PID !PID!...
taskkill /PID !PID! /F >nul 2>nul
timeout /t 1 /nobreak >nul
goto launch

:find_port
set /a PORT=PORT+1
netstat -ano | findstr ":%PORT% " >nul 2>nul
if %ERRORLEVEL% equ 0 goto find_port
echo  Using port %PORT% instead.

:launch
cls
echo ============================================
echo          Starting Server...
echo ============================================
echo.
echo   Local site:    http://127.0.0.1:%PORT%
echo   API docs:      http://127.0.0.1:%PORT%/docs
echo.
echo ============================================
echo.

uvicorn app.main:app --reload --port %PORT%

pause
