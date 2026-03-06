# Web Extension Organization Plan

## Overview
This document outlines how to organize the web extension files in a separate folder while keeping the original project intact.

## Folder Structure
```
apollo auto click_Stable/
├── add_to_list_button.png
├── AI_FEATURES_README.md
├── apollo_ac.py
├── apply_button.png
├── architecture.md
├── checkbox.png
├── clear_selection_button.png
├── config_template.env
├── confirm_add_button.png
├── create_new_list.png
├── gemini_client.py
├── gemini_integration_tasks.md
├── list_name.png
├── mouse_speed_test.py
├── next_page_button.png
├── People - Apollo.html
├── requirements.txt
├── virtual mouse sample.js
├── web_extension_architecture.md
├── web_extension_implementation_plan.md
├── web-extension/              # New folder for web extension
│   ├── manifest.json
│   ├── popup/
│   │   ├── popup.html
│   │   ├── popup.css
│   │   └── popup.js
│   ├── background/
│   │   └── background.js
│   ├── content/
│   │   └── content.js
│   ├── icons/
│   │   ├── icon16.png
│   │   ├── icon48.png
│   │   └── icon128.png
│   └── README.md
└── README.md
```

## Implementation Steps

1. Create the `web-extension` directory
2. Create all necessary subdirectories (popup, background, content, icons)
3. Extract code from the implementation plan and create the actual files:
   - `web-extension/manifest.json` - Extension manifest
   - `web-extension/popup/popup.html` - Popup UI HTML
   - `web-extension/popup/popup.css` - Popup UI styling
   - `web-extension/popup/popup.js` - Popup UI functionality
   - `web-extension/background/background.js` - Background script
   - `web-extension/content/content.js` - Content script with human clicking algorithm
   - `web-extension/README.md` - Extension documentation

## File Contents Summary

### manifest.json
- Defines extension metadata, permissions, and entry points
- Specifies content script injection for Apollo.io
- Sets up popup UI

### Popup Files
- HTML structure for user controls
- CSS styling for clean interface
- JavaScript for handling user interactions

### Background Script
- Manages extension state
- Handles communication between popup and content script
- Initializes storage for positions

### Content Script
- Implements visual mouse cursor
- Contains human-like movement algorithms
- Handles position learning mode
- Executes automation sequences

### README.md
- Installation instructions
- Usage guide
- Troubleshooting tips

This organization keeps the original Python automation project intact while providing a separate, complete web extension implementation.