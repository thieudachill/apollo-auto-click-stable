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
      z-index: 100;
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