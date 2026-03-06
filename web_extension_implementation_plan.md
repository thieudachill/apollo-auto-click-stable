# Web Extension Implementation Plan

## Overview
This document provides a detailed implementation plan for converting the Apollo automation tool into a Chrome/Edge web extension that maintains the click and navigation flow with a full human clicking algorithm.

## Project Structure
```
apollo-web-extension/
├── manifest.json
├── popup/
│   ├── popup.html
│   ├── popup.css
│   └── popup.js
├── background/
│   └── background.js
├── content/
│   └── content.js
├── icons/
│   ├── icon16.png
│   ├── icon48.png
│   └── icon128.png
└── README.md
```

## 1. Extension Manifest (manifest.json)

```json
{
  "manifest_version": 3,
  "name": "Apollo Automation Extension",
  "version": "1.0",
  "description": "Automates Apollo.io tasks with human-like clicking behavior",
  "icons": {
    "16": "icons/icon16.png",
    "48": "icons/icon48.png",
    "128": "icons/icon128.png"
  },
  "action": {
    "default_popup": "popup/popup.html",
    "default_icon": "icons/icon16.png"
  },
  "background": {
    "service_worker": "background/background.js"
  },
  "content_scripts": [
    {
      "matches": ["https://www.apollo.io/*"],
      "js": ["content/content.js"],
      "run_at": "document_idle"
    }
  ],
  "permissions": [
    "activeTab",
    "storage",
    "scripting"
  ],
  "host_permissions": [
    "https://www.apollo.io/*"
  ]
}
```

## 2. Popup UI (popup/popup.html)

```html
<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <link rel="stylesheet" href="popup.css">
</head>
<body>
  <div class="container">
    <h1>Apollo Automation</h1>
    
    <div class="status">
      <div id="status">Ready</div>
    </div>
    
    <div class="controls">
      <button id="startLearning">Start Position Learning</button>
      <button id="startAutomation">Start Automation</button>
      <button id="stop">Stop</button>
    </div>
    
    <div class="positions">
      <h3>Learned Positions:</h3>
      <ul id="positionsList"></ul>
    </div>
    
    <div class="actions">
      <button id="clearPositions">Clear All Positions</button>
    </div>
  </div>
  
  <script src="popup.js"></script>
</body>
</html>
```

## 3. Popup Styles (popup/popup.css)

```css
body {
  width: 300px;
  padding: 10px;
  font-family: Arial, sans-serif;
}

.container {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

h1 {
  font-size: 16px;
  margin: 0;
  text-align: center;
}

.status {
  padding: 8px;
  background-color: #f0f0f0;
  border-radius: 4px;
  text-align: center;
}

.controls {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

button {
  padding: 8px 12px;
  border: none;
  border-radius: 4px;
  background-color: #007bff;
  color: white;
  cursor: pointer;
  font-size: 14px;
}

button:hover {
  background-color: #0056b3;
}

button:disabled {
  background-color: #cccccc;
  cursor: not-allowed;
}

.positions {
  max-height: 150px;
 overflow-y: auto;
}

.positions ul {
  padding-left: 20px;
  margin: 5px 0;
}

.positions li {
  font-size: 12px;
  margin-bottom: 3px;
}

.actions {
  margin-top: 10px;
  padding-top: 10px;
  border-top: 1px solid #eee;
}
```

## 4. Popup Script (popup/popup.js)

```javascript
document.addEventListener('DOMContentLoaded', function() {
  const startLearningBtn = document.getElementById('startLearning');
  const startAutomationBtn = document.getElementById('startAutomation');
  const stopBtn = document.getElementById('stop');
  const clearPositionsBtn = document.getElementById('clearPositions');
  const statusEl = document.getElementById('status');
  const positionsListEl = document.getElementById('positionsList');

  // Update UI with current status
  function updateUI() {
    chrome.storage.local.get(['isRunning', 'positions'], function(result) {
      const isRunning = result.isRunning || false;
      const positions = result.positions || [];
      
      // Update status
      statusEl.textContent = isRunning ? 'Running...' : 'Ready';
      
      // Update button states
      startLearningBtn.disabled = isRunning;
      startAutomationBtn.disabled = isRunning || positions.length === 0;
      stopBtn.disabled = !isRunning;
      
      // Update positions list
      positionsListEl.innerHTML = '';
      positions.forEach((pos, index) => {
        const li = document.createElement('li');
        li.textContent = `Position ${index + 1}: (${pos.x}, ${pos.y})`;
        positionsListEl.appendChild(li);
      });
    });
  }

  // Start position learning
  startLearningBtn.addEventListener('click', function() {
    chrome.tabs.query({active: true, currentWindow: true}, function(tabs) {
      chrome.scripting.executeScript({
        target: {tabId: tabs[0].id},
        function: startPositionLearning
      });
    });
  });

  // Start automation
  startAutomationBtn.addEventListener('click', function() {
    chrome.tabs.query({active: true, currentWindow: true}, function(tabs) {
      chrome.scripting.executeScript({
        target: {tabId: tabs[0].id},
        function: startAutomation
      });
    });
    chrome.storage.local.set({isRunning: true});
    updateUI();
  });

  // Stop automation
  stopBtn.addEventListener('click', function() {
    chrome.tabs.query({active: true, currentWindow: true}, function(tabs) {
      chrome.scripting.executeScript({
        target: {tabId: tabs[0].id},
        function: stopAutomation
      });
    });
    chrome.storage.local.set({isRunning: false});
    updateUI();
  });

  // Clear all positions
  clearPositionsBtn.addEventListener('click', function() {
    chrome.storage.local.set({positions: []}, updateUI);
  });

  // Functions to be executed in content script
  function startPositionLearning() {
    window.postMessage({type: 'START_LEARNING'}, '*');
  }

  function startAutomation() {
    window.postMessage({type: 'START_AUTOMATION'}, '*');
  }

  function stopAutomation() {
    window.postMessage({type: 'STOP_AUTOMATION'}, '*');
  }

  // Listen for storage changes
  chrome.storage.onChanged.addListener(function(changes, namespace) {
    if (namespace === 'local' && (changes.isRunning || changes.positions)) {
      updateUI();
    }
  });

  // Initial UI update
  updateUI();
});
```

## 5. Background Script (background/background.js)

```javascript
// Listen for messages from popup
chrome.runtime.onMessage.addListener(function(request, sender, sendResponse) {
  if (request.action === 'getPositionCount') {
    chrome.storage.local.get(['positions'], function(result) {
      const count = (result.positions || []).length;
      sendResponse({count: count});
    });
    return true; // Keep message channel open for async response
  }
});

// Initialize storage
chrome.runtime.onInstalled.addListener(function() {
  chrome.storage.local.set({
    positions: [],
    isRunning: false
  });
});
```

## 6. Content Script (content/content.js)

```javascript
// ==UserScript==
// @name         Apollo Automation Extension
// @namespace    http://tampermonkey.net/
// @version      1.0
// @description  Automates Apollo.io tasks with human-like clicking behavior
// @match        https://www.apollo.io/*
// @grant        none
// ==/UserScript==

(function () {
  'use strict';

  // Core timeouts (functional waits)
  const WAIT_TIMEOUT_MS = 8000;
  const WAIT_POLL_MS = 150;

  // Human-like delay ranges
  const SHORT_MIN = 1300; // 1.3s
  const SHORT_MAX = 2900; // 2.9s
  const LONG_MIN = 3100;  // 3.1s
  const LONG_MAX = 4700;  // 4.7s

  // Long pause cadence (after N actions; N randomized each time)
  const LONG_PAUSE_EVERY_MIN = 7;
  const LONG_PAUSE_EVERY_MAX = 10;

  // Random utils
  const randInt = (min, max) => Math.floor(Math.random() * (max - min + 1)) + min;
  const randMs = (min, max) => randInt(min, max);
  const wait = (ms) => new Promise(r => setTimeout(r, ms));

  // Human delay manager
  let actionsSinceLongPause = 0;
  let nextLongPauseAt = randInt(LONG_PAUSE_EVERY_MIN, LONG_PAUSE_EVERY_MAX);

  async function humanDelay(afterAction = true) {
    const short = randMs(SHORT_MIN, SHORT_MAX);
    await wait(short);
    if (afterAction) {
      actionsSinceLongPause += 1;
      if (actionsSinceLongPause >= nextLongPauseAt) {
        const long = randMs(LONG_MIN, LONG_MAX);
        await wait(long);
        actionsSinceLongPause = 0;
        nextLongPauseAt = randInt(LONG_PAUSE_EVERY_MIN, LONG_PAUSE_EVERY_MAX);
      }
    }
  }

  // Visual mouse
  let vMouse;
  let vMousePos = { x: 50, y: 50 };

  function ensureVirtualMouse() {
    if (vMouse) return vMouse;
    vMouse = document.createElement('div');
    vMouse.id = '__apollo_virtual_mouse';
    Object.assign(vMouse.style, {
      position: 'fixed',
      left: vMousePos.x + 'px',
      top: vMousePos.y + 'px',
      width: '14px',
      height: '22px',
      pointerEvents: 'none',
      zIndex: 2147483647,
      transition: 'transform 0.05s linear',
    });
    vMouse.innerHTML = `
      <svg width="14" height="22" viewBox="0 0 14 22" xmlns="http://www.w3.org/2000/svg">
        <path d="M1 1 L1 21 L6.5 15 L12 21 L12 1 Z" fill="rgba(0,0,0,0.85)" stroke="white" stroke-width="0.7"/>
        <circle cx="6" cy="10" r="1" fill="white" opacity="0.9"/>
      </svg>
    `;
    document.documentElement.appendChild(vMouse);
    window.addEventListener('scroll', () => {
      vMouse.style.left = vMousePos.x + 'px';
      vMouse.style.top = vMousePos.y + 'px';
    }, { passive: true });
    return vMouse;
  }

  async function moveMouseTo(x, y) {
    ensureVirtualMouse();

    const startX = vMousePos.x;
    const startY = vMousePos.y;
    const targetX = x;
    const targetY = y;

    const distance = Math.hypot(targetX - startX, targetY - startY);
    const duration = Math.min(550, Math.max(180, distance * 0.8)); // ms
    const midX = (startX + targetX) / 2 + randInt(-20, 20);
    const midY = (startY + targetY) / 2 + randInt(-20, 20);

    const lerp = (a, b, t) => a + (b - a) * t;
    const bezier = (p0, p1, p2, t) => {
      const x = lerp(lerp(p0.x, p1.x, t), lerp(p1.x, p2.x, t), t);
      const y = lerp(lerp(p0.y, p1.y, t), lerp(p1.y, p2.y, t), t);
      return { x, y };
    };

    const p0 = { x: startX, y: startY };
    const p1 = { x: midX, y: midY };
    const p2 = { x: targetX, y: targetY };

    const startTime = performance.now();
    await new Promise(resolve => {
      function step() {
        const now = performance.now();
        const t = Math.min(1, (now - startTime) / duration);
        const ease = t < 0.5 ? 2 * t * t : -1 + (4 - 2 * t) * t; // ease in-out
        const pos = bezier(p0, p1, p2, ease);
        vMousePos = pos;
        vMouse.style.left = pos.x + 'px';
        vMouse.style.top = pos.y + 'px';
        if (t < 1) requestAnimationFrame(step);
        else resolve();
      }
      requestAnimationFrame(step);
    });

    const jitter = randInt(0, 1);
    if (jitter) {
      const jx = targetX + randInt(-2, 2);
      const jy = targetY + randInt(-2, 2);
      vMousePos = { x: jx, y: jy };
      vMouse.style.left = jx + 'px';
      vMouse.style.top = jy + 'px';
      await wait(randInt(20, 60));
    }
  }

  async function clickAt(x, y) {
    await moveMouseTo(x, y);
    
    // Create and dispatch mouse events
    const eventInit = { 
      bubbles: true, 
      cancelable: true, 
      view: window, 
      clientX: x, 
      clientY: y 
    };
    
    // Dispatch mouse events in proper sequence
    document.dispatchEvent(new MouseEvent('mouseover', eventInit));
    document.dispatchEvent(new MouseEvent('mousemove', eventInit));
    document.dispatchEvent(new MouseEvent('mousedown', eventInit));
    
    // Try to click the element at this position
    const element = document.elementFromPoint(x, y);
    if (element) {
      element.click();
    }
    
    document.dispatchEvent(new MouseEvent('mouseup', eventInit));
    await wait(50);
  }

  // Position learning mode
  let isLearning = false;
  let learnedPositions = [];

  function startLearningMode() {
    if (isLearning) return;
    
    isLearning = true;
    learnedPositions = [];
    
    // Show instructions
    const instructions = document.createElement('div');
    instructions.id = 'apollo-learning-instructions';
    instructions.style.cssText = `
      position: fixed;
      top: 20px;
      left: 50%;
      transform: translateX(-50%);
      background: rgba(0, 0, 0, 0.8);
      color: white;
      padding: 15px;
      border-radius: 5px;
      z-index: 10000;
      font-family: Arial, sans-serif;
      text-align: center;
      max-width: 80%;
    `;
    instructions.innerHTML = `
      <h3>Apollo Position Learning Mode</h3>
      <p>Click on the elements you want to automate in order.</p>
      <p>Press ESC to finish learning.</p>
      <div>Positions recorded: <span id="position-count">0</span></div>
    `;
    document.body.appendChild(instructions);
    
    // Add click listener to capture positions
    document.addEventListener('click', capturePosition, true);
    
    // Add escape key listener to finish learning
    document.addEventListener('keydown', finishLearning);
    
    // Update storage
    chrome.storage.local.set({isLearning: true});
  }

  function capturePosition(event) {
    if (!isLearning) return;
    
    // Prevent default action
    event.preventDefault();
    event.stopPropagation();
    
    // Record position
    const position = {
      x: event.clientX,
      y: event.clientY
    };
    
    learnedPositions.push(position);
    
    // Update UI
    const countEl = document.getElementById('position-count');
    if (countEl) {
      countEl.textContent = learnedPositions.length;
    }
    
    // Store in chrome storage
    chrome.storage.local.set({positions: learnedPositions});
  }

  function finishLearning(event) {
    if (event.key === 'Escape') {
      isLearning = false;
      
      // Remove event listeners
      document.removeEventListener('click', capturePosition, true);
      document.removeEventListener('keydown', finishLearning);
      
      // Remove instructions
      const instructions = document.getElementById('apollo-learning-instructions');
      if (instructions) {
        instructions.remove();
      }
      
      // Update storage
      chrome.storage.local.set({
        isLearning: false,
        positions: learnedPositions
      });
      
      console.log('Learning finished. Positions:', learnedPositions);
    }
  }

  // Automation execution
  let isAutomating = false;
  let automationInterval;

  async function executeAutomation() {
    if (isAutomating) return;
    
    isAutomating = true;
    
    // Get positions from storage
    chrome.storage.local.get(['positions'], async function(result) {
      const positions = result.positions || [];
      
      if (positions.length === 0) {
        console.log('No positions to automate');
        isAutomating = false;
        return;
      }
      
      // Execute positions in sequence
      for (let i = 0; i < positions.length; i++) {
        if (!isAutomating) break; // Stop if automation was cancelled
        
        const position = positions[i];
        console.log(`Executing position ${i + 1}:`, position);
        
        try {
          await clickAt(position.x, position.y);
          await humanDelay(true);
        } catch (error) {
          console.error(`Error clicking position ${i + 1}:`, error);
        }
      }
      
      isAutomating = false;
      chrome.storage.local.set({isRunning: false});
      console.log('Automation completed');
    });
  }

  function stopAutomation() {
    isAutomating = false;
    if (automationInterval) {
      clearInterval(automationInterval);
    }
    chrome.storage.local.set({isRunning: false});
    console.log('Automation stopped');
  }

  // Message handling from popup
  window.addEventListener('message', function(event) {
    if (event.source !== window) return;
    
    if (event.data.type === 'START_LEARNING') {
      startLearningMode();
    } else if (event.data.type === 'START_AUTOMATION') {
      executeAutomation();
    } else if (event.data.type === 'STOP_AUTOMATION') {
      stopAutomation();
    }
  });

  // Initialize
  chrome.storage.local.get(['positions'], function(result) {
    learnedPositions = result.positions || [];
  });

  console.log('Apollo Automation Extension loaded');
})();
```

## 7. Implementation Steps

### Step 1: Set up the project structure
1. Create the directory structure as shown above
2. Add the manifest.json file
3. Create the popup, background, and content script files
4. Add placeholder icons (can be generated later)

### Step 2: Implement the manifest
1. Define extension metadata
2. Set up permissions for activeTab, storage, and scripting
3. Configure content script to run on Apollo.io

### Step 3: Create the popup UI
1. Implement the HTML structure for user controls
2. Add CSS styling for a clean interface
3. Write JavaScript to handle user interactions

### Step 4: Develop the background script
1. Set up message passing between popup and content script
2. Initialize storage for positions and state

### Step 5: Implement the content script
1. Add visual mouse cursor functionality
2. Implement human-like movement algorithms
3. Create position learning mode
4. Implement automation execution

### Step 6: Test the extension
1. Load the extension in Chrome/Edge developer mode
2. Test position learning functionality
3. Verify automation execution
4. Check visual mouse cursor behavior

### Step 7: Package for distribution
1. Create a ZIP file of the extension
2. Prepare for Chrome Web Store submission
3. Test on multiple systems

## 8. Key Features Implemented

1. **Position Learning Mechanism**
   - User-guided position identification
   - Storage of coordinates for repeated use
   - No image recognition required

2. **Human Clicking Algorithm**
   - Curved mouse movement paths using bezier curves
   - Variable timing for natural behavior
   - Jitter and micro-pauses for realism

3. **Visual Mouse Cursor**
   - SVG-based cursor visualization
   - Smooth animations following bezier curves
   - Real-time position tracking

4. **Automation Flow**
   - Sequential execution of learned positions
   - Configurable delays and timing
   - Start/stop controls via popup UI

## 9. Testing Plan

1. **Unit Testing**
   - Test position storage and retrieval
   - Verify human delay calculations
   - Check mouse movement algorithms

2. **Integration Testing**
   - Test popup to content script communication
   - Verify position learning workflow
   - Check automation execution

3. **User Acceptance Testing**
   - Test on Apollo.io website
   - Verify visual mouse cursor behavior
   - Confirm automation accuracy

## 10. Deployment

1. **Chrome Web Store**
   - Create developer account
   - Package extension
   - Submit for review

2. **Edge Add-ons**
   - Convert for Edge compatibility
   - Submit to Microsoft Store

3. **Documentation**
   - Create user guide
   - Provide installation instructions
   - Document troubleshooting steps