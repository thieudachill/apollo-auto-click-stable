# Apollo Automation Extension

A browser extension that automates Apollo.io tasks with human-like clicking behavior.

## Features

- **Position Learning**: Click on elements to teach the extension where to automate
- **Human-like Automation**: Curved mouse movements with realistic timing
- **Visual Mouse Cursor**: See the virtual mouse as it moves and clicks
- **Easy Controls**: Start/stop automation with a single click

## Installation

1. Download or clone this repository
2. Open Chrome or Edge browser
3. Navigate to `chrome://extensions` (Chrome) or `edge://extensions` (Edge)
4. Enable "Developer mode" in the top right corner
5. Click "Load unpacked" and select the `web-extension` folder

## Usage

1. Navigate to Apollo.io and open the extension popup
2. Click "Start Position Learning"
3. Click on the elements you want to automate in order
4. Press ESC when finished learning
5. Click "Start Automation" to begin the automated process

## How It Works

The extension uses a sophisticated human-like clicking algorithm that:
- Moves the mouse in curved paths using bezier curves
- Adds realistic delays between actions
- Includes micro-pauses and jitter for natural behavior
- Visualizes the mouse cursor during automation

## Files

- `manifest.json` - Extension configuration
- `popup/` - User interface files
- `background/` - Background script for extension management
- `content/` - Content script that runs on Apollo.io
- `icons/` - Extension icons (to be added)

## Development

To modify the extension:

1. Make changes to the relevant files
2. Reload the extension in `chrome://extensions`
3. Test the changes on Apollo.io

## Privacy

This extension only runs on Apollo.io and does not collect or transmit any personal data.