# Human Click Multi-Step Automator - Packaged Version

This directory contains the packaged version of the Human Click Multi-Step Automator application for Windows.

## Contents

- `dist/human_click.exe` - The standalone executable file
- `run_human_click.bat` - A batch file to run the application with a more user-friendly interface
- `requirements.txt` - List of dependencies used to build the application

## How to Use

1. Double-click on `run_human_click.bat` to start the application, or
2. Navigate to the `dist` folder and double-click on `human_click.exe`

## System Requirements

- Windows 7 or later (64-bit)
- No additional software installation required

## Features

- Define multiple clicking positions in sequence
- Human-like curved mouse movements with timing variations
- Configurable parameters for clicking behavior
- Safety features including emergency stop (Ctrl+C) and cancel file
- Position validation to ensure clicks are within screen bounds

## Safety Features

- Emergency stop: Press Ctrl+C at any time to stop the automation
- Cancel file: Create a file named `cancel.txt` in the same directory to stop the automation
- Position validation: Warns if a click position may be outside screen bounds
- Confirmation prompts: Asks for confirmation for large numbers of steps or cycles

## Building from Source

If you want to build the application from source code:

1. Install Python 3.x
2. Install the required dependencies:
   ```
   pip install pyautogui pyinstaller
   ```
3. Package the application:
   ```
   pyinstaller --onefile --windowed --icon=icon16.png human_click.py
   ```

## License

This software is provided as-is without any warranty. Use at your own risk.