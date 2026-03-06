# Human Click Multi-Step Automator

This script allows you to define multiple clicking steps and then automate them with human-like mouse movements.

## Features

- Define multiple clicking positions in sequence
- Human-like curved mouse movements with timing variations
- Configurable parameters for clicking behavior
- Safety features including emergency stop (Ctrl+C) and cancel file
- Position validation to ensure clicks are within screen bounds

## Requirements

- Python 3.x
- PyAutoGUI library

## Installation

1. Install the required Python library:
   ```
   pip install pyautogui
   ```

2. Download or copy the `human_click.py` script to your computer

## Usage

1. Run the script:
   ```
   python human_click.py
   ```

2. Follow the prompts to:
   - Configure the clicking behavior (optional, defaults will be used if skipped)
   - Define the number of clicking steps
   - Teach each clicking position by moving your mouse and pressing Enter
   - Specify how many times the sequence should repeat

3. Switch to your target application within 5 seconds

4. Watch the automation execute your defined clicking sequence

## Configuration Options

During startup, you can configure:
- Position variance: Randomness in click positions (pixels)
- Delay between actions: Minimum and maximum delays between clicks
- Super slow actions: Duration of occasional longer pauses

## Safety Features

- Emergency stop: Press Ctrl+C at any time to stop the automation
- Cancel file: Create a file named `cancel.txt` in the same directory to stop the automation
- Position validation: Warns if a click position may be outside screen bounds
- Confirmation prompts: Asks for confirmation for large numbers of steps or cycles

## How It Works

1. **Position Learning**: For each step, you move your mouse to the desired clicking position and press Enter
2. **Human-like Movement**: The script uses curved paths and variable timing to mimic human mouse movements
3. **Automation**: The script repeats your defined sequence for the specified number of cycles

## Example Use Cases

- Automating repetitive clicking tasks in games
- Filling out forms with consistent data entry points
- Testing UI elements that require clicking in a specific sequence
- Automating workflows in applications with predictable click patterns

## Technical Details

The script implements a "Total Delay Between Actions" (TDBA) system that creates realistic timing variations between clicks. It also uses curved movement paths to simulate natural hand movements rather than straight lines.

## Limitations

- The script requires the target application to be visible and accessible
- Screen resolution changes during execution may affect accuracy
- Some applications may have anti-automation measures that detect scripted clicking