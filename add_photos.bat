@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo Adding bouquet photos...
venv\Scripts\python.exe manage.py seed_demo
pause
