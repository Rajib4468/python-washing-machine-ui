# Ramsons Machine Controller HMI

A modern Tkinter-based Human-Machine Interface for controlling Ramsons industrial washing machines.

## Features

- **Modern Dark Theme UI**: Clean, professional interface with dark theme
- **Real-time Status Monitoring**: Live display of temperature, water level, door status, home position, and VFD fault status
- **Recipe Management**: Load and manage washing recipes
- **Manual Control**: Direct control of machine operations
- **Data Logging**: Automatic logging of machine operations and faults
- **WebSocket Communication**: Real-time communication with ESP8266 hardware
- **Mock Mode**: Test functionality without hardware

## Installation

### Option 1: Automated Installation (Recommended)

1. Run `install.bat` as Administrator
2. The installer will:
   - Copy files to `C:\Program Files\Ramsons HMI`
   - Create desktop shortcut
   - Create Start Menu entry

### Option 2: Manual Installation

1. Copy all files from the `dist` folder to your desired location
2. Create shortcuts to `hmi_gui.exe` as needed

## Usage

1. Launch the application from the desktop shortcut or Start Menu
2. The application will start in mock mode by default
3. Configure recipes, settings, and connect to hardware as needed

## Configuration Files

- `config.json`: Application configuration (water multiplier, temperature offset, VFD scale)
- `recipes.json`: Washing recipes and parameters
- `datalog.json`: Operation logs and fault history

## System Requirements

- Windows 10/11
- No additional dependencies (all included in executable)

## Uninstallation

Run `uninstall.bat` as Administrator to remove the application completely.

## Development

This application was built with:
- Python 3.11
- Tkinter with ttk styling
- WebSocket communication
- PyInstaller for packaging

## License

[Add your license information here]