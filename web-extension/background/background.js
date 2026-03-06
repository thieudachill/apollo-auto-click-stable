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