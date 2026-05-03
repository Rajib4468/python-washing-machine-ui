@echo off
echo Uninstalling Ramsons Machine Controller HMI...
echo.

REM Remove desktop shortcut
echo Removing desktop shortcut...
if exist "%USERPROFILE%\Desktop\Ramsons HMI.lnk" del "%USERPROFILE%\Desktop\Ramsons HMI.lnk"

REM Remove start menu entry
echo Removing Start Menu entry...
if exist "%APPDATA%\Microsoft\Windows\Start Menu\Programs\Ramsons" rmdir /s /q "%APPDATA%\Microsoft\Windows\Start Menu\Programs\Ramsons"

REM Remove installation directory
echo Removing application files...
if exist "C:\Program Files\Ramsons HMI" rmdir /s /q "C:\Program Files\Ramsons HMI"

echo.
echo Uninstallation completed successfully!
echo.
pause