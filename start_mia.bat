@echo off
title MIA - Local AI Companion
cd /d "%~dp0"
if not exist venv (
    echo Creating virtual environment...
    python -m venv venv
)
call venv\Scripts\activate.bat
pip install -r requirements.txt
python chat.py
echo.
echo MIA has stopped. Press any key to close this window.
pause >nul
