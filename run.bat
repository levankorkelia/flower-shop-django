@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo Starting the site at http://127.0.0.1:8000/
echo Press Ctrl+C in this window to stop it.
start "" http://127.0.0.1:8000/
venv\Scripts\python.exe manage.py runserver
pause
