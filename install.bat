@echo off
echo Installing Ramsons Machine Controller HMI...
echo.

REM Create installation directory
if not exist "C:\Program Files\Ramsons HMI" mkdir "C:\Program Files\Ramsons HMI"

REM Copy files from dist directory
echo Copying application files...
copy "dist\hmi_gui.exe" "C:\Program Files\Ramsons HMI\"
copy "dist\config.json" "C:\Program Files\Ramsons HMI\"
copy "dist\datalog.json" "C:\Program Files\Ramsons HMI\"
copy "dist\recipes.json" "C:\Program Files\Ramsons HMI\"

REM Create desktop shortcut
echo Creating desktop shortcut...
powershell "$WshShell = New-Object -comObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut('%USERPROFILE%\Desktop\Ramsons HMI.lnk'); $Shortcut.TargetPath = 'C:\Program Files\Ramsons HMI\hmi_gui.exe'; $Shortcut.WorkingDirectory = 'C:\Program Files\Ramsons HMI'; $Shortcut.IconLocation = 'C:\Program Files\Ramsons HMI\hmi_gui.exe,0'; $Shortcut.Save()"

REM Create start menu entry
echo Creating Start Menu entry...
if not exist "%APPDATA%\Microsoft\Windows\Start Menu\Programs\Ramsons" mkdir "%APPDATA%\Microsoft\Windows\Start Menu\Programs\Ramsons"
powershell "$WshShell = New-Object -comObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut('%APPDATA%\Microsoft\Windows\Start Menu\Programs\Ramsons\Ramsons HMI.lnk'); $Shortcut.TargetPath = 'C:\Program Files\Ramsons HMI\hmi_gui.exe'; $Shortcut.WorkingDirectory = 'C:\Program Files\Ramsons HMI'; $Shortcut.IconLocation = 'C:\Program Files\Ramsons HMI\hmi_gui.exe,0'; $Shortcut.Save()"

echo.
echo Installation completed successfully!
echo.
echo You can now run Ramsons Machine Controller HMI from:
echo - Desktop shortcut
echo - Start Menu ^> Ramsons ^> Ramsons HMI
echo.
pause