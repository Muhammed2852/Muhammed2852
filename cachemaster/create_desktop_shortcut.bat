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
>> "%VBS%" echo Set fso = CreateObject("Scripting.FileSystemObject")
>> "%VBS%" echo onedrive = ""
>> "%VBS%" echo ov = ws.ExpandEnvironmentStrings("%%OneDrive%%")
>> "%VBS%" echo If InStr(ov, "%%") = 0 Then onedrive = ov
>> "%VBS%" echo desktops = Array(ws.SpecialFolders("Desktop"), ws.ExpandEnvironmentStrings("%%USERPROFILE%%") ^& "\Desktop", onedrive ^& "\Desktop")
>> "%VBS%" echo made = 0
>> "%VBS%" echo For Each d In desktops
>> "%VBS%" echo   If Len(d) ^> 0 And fso.FolderExists(d) Then
>> "%VBS%" echo     lnk = d ^& "\CacheMaster Pro.lnk"
>> "%VBS%" echo     If fso.FileExists(lnk) Then fso.DeleteFile lnk, True
>> "%VBS%" echo     Set s = ws.CreateShortcut(lnk)
>> "%VBS%" echo     s.TargetPath = "%TARGET%"
>> "%VBS%" echo     s.WorkingDirectory = fso.GetParentFolderName("%TARGET%")
>> "%VBS%" echo     s.IconLocation = "%~dp0icon.ico"
>> "%VBS%" echo     s.Description = "CacheMaster Pro — Cache Cleaner"
>> "%VBS%" echo     s.Save
>> "%VBS%" echo     made = made + 1
>> "%VBS%" echo   End If
>> "%VBS%" echo Next
>> "%VBS%" echo WScript.Echo "created " ^& made ^& " shortcut(s)"
cscript //nologo "%VBS%"
del "%VBS%" >nul 2>&1

echo.
echo ============================================
echo   ✔ تم إنشاء أيقونة "CacheMaster Pro"
echo     على كل مواضع سطح المكتب لديك
echo ============================================
pause
