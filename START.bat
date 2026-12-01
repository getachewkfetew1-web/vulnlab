@echo off
cd /d "%~dp0"
echo VulnLab - local practice site (only on this computer)
set PY=
python --version >nul 2>&1 && set PY=python
if "%PY%"=="" py --version >nul 2>&1 && set PY=py
if "%PY%"=="" (
  echo Python was not found. Install it from python.org and tick "Add Python to PATH".
  echo Then CLOSE this window and double-click START again.
  pause
  exit /b
)
%PY% -m pip install flask
start "" cmd /c "timeout /t 4 >nul & start http://127.0.0.1:5000"
%PY% app.py
pause
