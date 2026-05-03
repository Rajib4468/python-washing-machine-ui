#Requires -RunAsAdministrator

param(
    [switch]$Uninstall
)

$AppName = "Ramsons Machine Controller HMI"
$InstallDir = "$env:ProgramFiles\Ramsons HMI"
$SourceDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$DistDir = Join-Path $SourceDir "dist"

function Install-Application {
    Write-Host "Installing $AppName..." -ForegroundColor Green

    # Create installation directory
    if (!(Test-Path $InstallDir)) {
        New-Item -ItemType Directory -Path $InstallDir -Force | Out-Null
    }

    # Copy files
    Write-Host "Copying application files..."
    Copy-Item "$DistDir\*" $InstallDir -Force

    # Create desktop shortcut
    Write-Host "Creating desktop shortcut..."
    $WshShell = New-Object -comObject WScript.Shell
    $Shortcut = $WshShell.CreateShortcut("$env:USERPROFILE\Desktop\Ramsons HMI.lnk")
    $Shortcut.TargetPath = "$InstallDir\hmi_gui.exe"
    $Shortcut.WorkingDirectory = $InstallDir
    $Shortcut.IconLocation = "$InstallDir\hmi_gui.exe,0"
    $Shortcut.Description = "Ramsons Machine Controller HMI"
    $Shortcut.Save()

    # Create start menu entry
    Write-Host "Creating Start Menu entry..."
    $StartMenuDir = "$env:APPDATA\Microsoft\Windows\Start Menu\Programs\Ramsons"
    if (!(Test-Path $StartMenuDir)) {
        New-Item -ItemType Directory -Path $StartMenuDir -Force | Out-Null
    }

    $Shortcut = $WshShell.CreateShortcut("$StartMenuDir\Ramsons HMI.lnk")
    $Shortcut.TargetPath = "$InstallDir\hmi_gui.exe"
    $Shortcut.WorkingDirectory = $InstallDir
    $Shortcut.IconLocation = "$InstallDir\hmi_gui.exe,0"
    $Shortcut.Description = "Ramsons Machine Controller HMI"
    $Shortcut.Save()

    Write-Host "Installation completed successfully!" -ForegroundColor Green
    Write-Host ""
    Write-Host "You can now run $AppName from:"
    Write-Host "- Desktop shortcut"
    Write-Host "- Start Menu > Ramsons > Ramsons HMI"
    Write-Host ""
}

function Uninstall-Application {
    Write-Host "Uninstalling $AppName..." -ForegroundColor Yellow

    # Remove desktop shortcut
    $DesktopShortcut = "$env:USERPROFILE\Desktop\Ramsons HMI.lnk"
    if (Test-Path $DesktopShortcut) {
        Remove-Item $DesktopShortcut -Force
        Write-Host "Removed desktop shortcut"
    }

    # Remove start menu entry
    $StartMenuDir = "$env:APPDATA\Microsoft\Windows\Start Menu\Programs\Ramsons"
    if (Test-Path $StartMenuDir) {
        Remove-Item $StartMenuDir -Recurse -Force
        Write-Host "Removed Start Menu entries"
    }

    # Remove installation directory
    if (Test-Path $InstallDir) {
        Remove-Item $InstallDir -Recurse -Force
        Write-Host "Removed application files"
    }

    Write-Host "Uninstallation completed successfully!" -ForegroundColor Green
}

if ($Uninstall) {
    Uninstall-Application
} else {
    Install-Application
}