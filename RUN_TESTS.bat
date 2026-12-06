@echo off
setlocal
cd /d "%~dp0"
".venv\Scripts\python.exe" -m unittest discover -s backend\tests -v
set "TEST_RESULT=%ERRORLEVEL%"
echo.
echo Backend test exit code: %TEST_RESULT%
echo Frontend build and optional browser tests: see docs\TEST_REPORT.md.
pause
exit /b %TEST_RESULT%
