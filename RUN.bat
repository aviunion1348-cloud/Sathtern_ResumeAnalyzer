@echo off
REM ResumeLens one-click Windows launcher. Uses portable Python and auto-selects a local port.
setlocal EnableExtensions
cd /d "%~dp0"
title ResumeLens Launcher
where py >nul 2>nul
if %ERRORLEVEL% EQU 0 (set "PYTHON=py -3") else (
  where python >nul 2>nul
  if %ERRORLEVEL% EQU 0 (set "PYTHON=python") else (
    echo Python 3.9+ is missing. Get it from https://www.python.org/downloads/windows/
    echo Choose Add Python to PATH in the installer, then launch this file again.
    pause
    exit /b 1
  )
)
%PYTHON% -c "import sys; raise SystemExit(0 if sys.version_info >= (3, 9) else 1)"
if errorlevel 1 goto :versionfail
if not exist ".venv\Scripts\python.exe" (
  echo Creating local environment...
  %PYTHON% -m venv .venv
  if errorlevel 1 goto :venvfail
)
call ".venv\Scripts\activate.bat"
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
if errorlevel 1 (
  echo Retrying dependency installation once...
  python -m pip install -r requirements.txt
  if errorlevel 1 goto :pipfail
)
echo Starting ResumeLens. It will open a browser and print its fallback local address.
python run.py
goto :end
:versionfail
echo Python 3.9 or newer is required. Install it from https://www.python.org/downloads/windows/.
pause
goto :end
:venvfail
echo Could not create .venv. Check Python installation and this folder's write permissions.
pause
goto :end
:pipfail
echo pip could not finish. Check connectivity, proxy/VPN, or antivirus, then run this launcher again.
pause
:end
endlocal
