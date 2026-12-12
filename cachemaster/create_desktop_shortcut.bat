@echo off
chcp 65001 >nul
cd /d "%~dp0"

set "TARGET=%~dp0dist\CacheMaster Pro.exe"
if exist "%TARGET%" goto :make
set "TARGET=%~dp0dist\CacheMasterPro.exe"
if exist "%TARGET%" goto :make
set "TARGET=%~dp0تشغيل البرنامج.bat"
if exist "%TARGET%" goto :make

echo [ERROR] لم يتم العثور على البرنامج — شغّل build_exe.bat أولًا.
pause
exit /b 1

:make
set "VBS=%TEMP%\cachemaster_shortcut.vbs"
> "%VBS%" echo Set ws = CreateObject("WScript.Shell")
>> "%VBS%" echo desktop = ws.SpecialFolders("Desktop")
>> "%VBS%" echo Set s = ws.CreateShortcut(desktop ^& "\CacheMaster Pro.lnk")
>> "%VBS%" echo s.TargetPath = "%TARGET%"
>> "%VBS%" echo s.WorkingDirectory = "%~dp0dist"
>> "%VBS%" echo s.IconLocation = "%~dp0icon.ico"
>> "%VBS%" echo s.Description = "CacheMaster Pro — Cache Cleaner"
>> "%VBS%" echo s.Save

cscript //nologo "%VBS%"
del "%VBS%" >nul 2>&1

echo.
echo ============================================
echo   ✔ تم إنشاء أيقونة "CacheMaster Pro"
echo     على سطح المكتب بنجاح
echo ============================================
pause
