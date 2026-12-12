@echo off
cd /d "%~dp0"
python cache_cleaner.py
if errorlevel 1 pause
