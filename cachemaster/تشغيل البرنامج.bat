@echo off
chcp 65001 >nul
cd /d "%~dp0"
python -c "import customtkinter" 2>nul || python -m pip install customtkinter
python cache_cleaner.py
if errorlevel 1 pause
