@echo off
chcp 65001 >nul
title CacheMaster Pro - EXE Builder
cd /d "%~dp0"

echo ============================================
echo   CacheMaster Pro — building the EXE...
echo   بناء ملف التنفيذ — قد يستغرق 2-5 دقائق
echo ============================================
echo.

python -c "import PyInstaller" 2>nul || python -m pip install pyinstaller
python -c "import customtkinter" 2>nul || python -m pip install customtkinter

python -c "import sys; sys.exit(0 if sys.version_info[:2] <= (3,13) else 1)" && (
  echo [OK] Python version supported.
) || (
  echo [WARNING] Python 3.14+ detected — PyInstaller may fail on it.
  echo [WARNING] If the build crashes, install Python 3.12 from python.org
  echo [WARNING] and run this script with: py -3.12 -m pip install pyinstaller
  echo.
)

python -m PyInstaller --onefile --noconsole --clean ^
  --name "CacheMaster Pro" ^
  --icon "icon.ico" ^
  --add-data "icon.ico;." ^
  --collect-all customtkinter ^
  --collect-all darkdetect ^
  --hidden-import darkdetect ^
  --hidden-import packaging ^
  cache_cleaner.py

if errorlevel 1 (
  echo.
  echo [ERROR] Build failed — تأكد أن Python مثبت ومضاف إلى PATH
  pause
  exit /b 1
)

echo.
echo ============================================
echo   DONE! ✔  الملف جاهز:
echo   %~dp0dist\CacheMaster Pro.exe
echo ============================================
echo.

if exist "%~dp0create_desktop_shortcut.bat" call "%~dp0create_desktop_shortcut.bat"

start "" explorer "%~dp0dist"
