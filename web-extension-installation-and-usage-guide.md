# Apollo Automation Web Extension
## Installation and Usage Guide

### Overview
This document provides instructions for installing and using the Apollo Automation web extension, which converts the Python-based automation tool into a browser extension for Chrome and Edge.

### Installation Instructions

1. **Download the Extension Files**
   - The extension files are located in the `web-extension` folder of your project
   - No additional installation is required as all files are already in place

2. **Load the Extension in Chrome/Edge**
   a. Open your Chrome or Edge browser
   b. Navigate to `chrome://extensions` (for Chrome) or `edge://extensions` (for Edge)
   c. Enable "Developer mode" by toggling the switch in the top right corner
   d. Click the "Load unpacked" button
   e. Select the `web-extension` folder from your project directory
   f. The extension should now appear in your extensions list

3. **Verify Installation**
   - Look for the Apollo Automation icon in your browser toolbar
   - Click the icon to open the popup interface

### Usage Instructions

#### Position Learning Mode
1. Navigate to Apollo.io and go to the page where you want to automate actions
2. Click the Apollo Automation extension icon in your browser toolbar
3. Click the "Start Position Learning" button in the popup
4. A learning overlay will appear with instructions
5. Click on the elements you want to automate in the order you want them clicked
6. Press the ESC key when you've finished selecting positions
7. The learned positions will be displayed in the popup

#### Running Automation
1. With positions already learned, click the "Start Automation" button
2. The extension will begin executing clicks at the learned positions
3. You'll see a visual mouse cursor moving and clicking at each position
4. The automation includes human-like delays between actions
5. Click "Stop" at any time to halt the automation

#### Managing Positions
- View learned positions: They are displayed in the popup under "Learned Positions"
- Clear all positions: Click the "Clear All Positions" button to reset

### Features

#### Human-like Clicking Algorithm
The extension implements sophisticated human-like mouse movements:
- Curved movement paths using bezier curves
- Variable timing with realistic delays
- Micro-pauses and jitter for natural behavior
- Visual mouse cursor that shows the automation in progress

#### Position Learning
Instead of image recognition, the extension uses direct position learning:
- Users click on elements to teach positions
- Positions are stored and reused for automation
- No image files or templates needed

#### Cross-browser Support
- Works on both Chrome and Edge browsers
- Uses modern Manifest V3 extension APIs

### Technical Details

#### Extension Structure
```
web-extension/
├── manifest.json          # Extension configuration
├── README.md              # Basic documentation
├── popup/                 # User interface
│   ├── popup.html         # Popup structure
│   ├── popup.css          # Popup styling
│   └── popup.js           # Popup functionality
├── background/
│   └── background.js      # Background script
├── content/
│   └── content.js         # Content script with automation logic
└── icons/                 # Extension icons (placeholder)
```

#### Key Components
1. **Popup UI**: Provides user controls and status display
2. **Background Script**: Manages extension state and storage
3. **Content Script**: Implements the core automation functionality
4. **Storage API**: Persists learned positions between sessions

### Troubleshooting

#### Common Issues
1. **Extension not appearing in toolbar**
   - Check that Developer mode is enabled
   - Verify the extension is loaded
   - Try refreshing the extensions page

2. **Position learning not working**
   - Ensure you're on the correct Apollo.io page
   - Check browser console for errors (F12)
   - Try reloading the extension

3. **Automation not executing**
   - Verify positions have been learned
   - Check that the "Start Automation" button is enabled
   - Look for errors in browser console

#### Getting Help
If you encounter issues:
1. Check the browser console for error messages
2. Verify all extension files are present
3. Try reloading the extension in the extensions page
4. Restart your browser if problems persist

### Privacy and Security
- The extension only runs on Apollo.io domains
- No data is collected or transmitted
- All position data is stored locally in your browser
- The extension has minimal permissions for security

### Development and Customization
To modify the extension:
1. Edit the relevant files in the `web-extension` folder
2. Reload the extension in `chrome://extensions`
3. Test your changes on Apollo.io

### Support
For issues with the extension, please check:
1. That you're using a recent version of Chrome or Edge
2. That all files in the `web-extension` folder are present
3. The browser console for specific error messages

### Changelog
- v1.0: Initial release with position learning and human-like automation

### Credits
This extension is based on the Apollo Automation tool originally developed as a Python application with computer vision capabilities.