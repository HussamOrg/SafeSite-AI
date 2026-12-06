@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo SafeSite Python environment is missing. See README.md.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" "scripts\start.py"
if errorlevel 1 pause
endlocal
