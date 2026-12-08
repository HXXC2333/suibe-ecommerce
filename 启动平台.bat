@echo off
rem One-click launcher: starts the Flask app and opens http://localhost:5000
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0start.ps1"
echo.
pause
