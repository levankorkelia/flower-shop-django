@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ================================================
echo   Flower Shop - first setup
echo ================================================

echo.
echo [1/6] Creating virtual environment (venv)...
if not exist venv (
    py -3.13 -m venv venv 2>nul || python -m venv venv
)
if not exist venv\Scripts\python.exe (
    echo ERROR: could not create venv. Is Python 3.13 installed?
    pause
    exit /b 1
)

echo.
echo [2/6] Installing libraries from requirements.txt...
venv\Scripts\python.exe -m pip install --upgrade pip
venv\Scripts\python.exe -m pip install -r requirements.txt || goto :error

echo.
echo [3/6] Connecting to MySQL and creating the database...
venv\Scripts\python.exe setup_db.py || goto :error

echo.
echo [4/6] Creating tables (migrate)...
venv\Scripts\python.exe manage.py migrate || goto :error

echo.
echo [5/6] Adding demo categories and bouquets...
venv\Scripts\python.exe manage.py seed_demo || goto :error

echo.
echo [6/6] Creating the admin user (superuser)...
venv\Scripts\python.exe manage.py createsuperuser

echo.
echo ================================================
echo   Setup finished. Now double-click run.bat
echo ================================================
pause
exit /b 0

:error
echo.
echo Something went wrong. Read the message above.
pause
exit /b 1
