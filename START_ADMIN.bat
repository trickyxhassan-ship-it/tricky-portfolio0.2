@echo off
title Tricky Artist Admin Panel

echo.
echo  ===============================================
echo    TRICKY ARTIST — Admin Panel Launcher
echo  ===============================================
echo.

:: Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo  [ERROR] Python is not installed!
    echo.
    echo  Please download Python from: https://python.org/downloads
    echo  IMPORTANT: Tick "Add Python to PATH" during installation!
    echo.
    pause
    exit /b
)

echo  [1/2] Installing required packages...
pip install flask pillow --quiet --exists-action i

echo  [2/2] Starting the server...
echo.
echo  Open your browser and go to:
echo    http://localhost:5000/admin
echo.
echo  Username: admin
echo  Password: tricky2025
echo.
echo  Press CTRL+C (or close this window) to stop the server.
echo  ===============================================
echo.

python app.py
pause
