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