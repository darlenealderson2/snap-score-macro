@echo off
title Snap Score Macro - Install
echo Installing dependencies...
echo.
pip install pyautogui keyboard
echo.
if %errorlevel% neq 0 (
    echo Failed to install. Make sure Python is installed and added to PATH.
    echo Download Python: https://www.python.org/downloads/
    pause
    exit /b 1
)
echo Done. Double-click start.bat to launch Snap Score Macro.
pause