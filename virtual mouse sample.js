// ==UserScript==
// @name         Sales Nav: Auto Save to First List (Looper) + Random Delays + Visual Mouse
// @namespace    http://tampermonkey.net/
// @version      1.3
// @description  Checkbox -> Save to list -> First list -> Next, repeat with human-like delays and a visible mouse cursor
// @match        https://www.linkedin.com/sales/search/*
// @match        https://www.linkedin.com/sales/lists/*
// @match        https://www.linkedin.com/sales/search/people*
// @run-at       document-idle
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

  // Wait for selector(s)
  function waitForSelector(selectors, { timeout = WAIT_TIMEOUT_MS, poll = WAIT_POLL_MS } = {}) {
    if (!Array.isArray(selectors)) selectors = [selectors];
    const start = performance.now();
    return new Promise((resolve, reject) => {
      const check = () => {
        for (const sel of selectors) {
          const el = typeof sel === 'function' ? sel() : document.querySelector(sel);
          if (el) return resolve(el);
        }
        if (performance.now() - start >= timeout) {
          return reject(new Error('Timeout waiting for selectors: ' + selectors));
        }
        setTimeout(check, poll);
      };
      check();
    });
  }

  // Visual mouse
  let vMouse;
  let vMousePos = { x: 50, y: 50 };

  function ensureVirtualMouse() {
    if (vMouse) return vMouse;
    vMouse = document.createElement('div');
    vMouse.id = '__tm_virtual_mouse';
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

  async function moveMouseTo(el) {
    ensureVirtualMouse();
    if (!el || !el.getBoundingClientRect) return;

    el.scrollIntoView({ block: 'center', inline: 'center', behavior: 'instant' });
    await wait(50);

    const rect = el.getBoundingClientRect();
    if (rect.width === 0 || rect.height === 0) return;

    const targetX = Math.round(rect.left + rect.width / 2);
    const targetY = Math.round(rect.top + rect.height / 2);
    const startX = vMousePos.x;
    const startY = vMousePos.y;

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

  async function clickEl(el) {
    if (!el) throw new Error('Element not found to click');
    await moveMouseTo(el);
    try { el.focus({ preventScroll: true }); } catch {}
    const rect = el.getBoundingClientRect();
    const clientX = Math.round(rect.left + rect.width / 2);
    const clientY = Math.round(rect.top + rect.height / 2);
    const eventInit = { bubbles: true, cancelable: true, view: window, clientX, clientY };
    el.dispatchEvent(new MouseEvent('mouseover', eventInit));
    el.dispatchEvent(new MouseEvent('mousemove', eventInit));
    el.dispatchEvent(new MouseEvent('mousedown', eventInit));
    el.click();
    el.dispatchEvent(new MouseEvent('mouseup', eventInit));
    await wait(50);
  }

  // Step 1: multi-select checkbox
  async function stepCheckbox() {
    const selectors = [
      '#multi-selector-checkbox-ember41',
      'input[type="checkbox"][id^="multi-selector-checkbox-"]',
      'label[for^="multi-selector-checkbox-"]',
      '[data-test-checkbox="multi-selector"] input[type="checkbox"]',
      () => {
        const toolbar = document.querySelector('[data-test-results-toolbar], .results-context-header, #search-results-container');
        if (!toolbar) return null;
        return toolbar.querySelector('input[type="checkbox"]') || toolbar.querySelector('label[for^="multi-selector-checkbox-"]');
      }
    ];
    const el = await waitForSelector(selectors);
    await humanDelay(false);
    const labelFor = el.getAttribute && el.getAttribute('for');
    if (labelFor) {
      await clickEl(el);
    } else if (el.tagName === 'INPUT' && el.type === 'checkbox') {
      const lab = document.querySelector(`label[for="${el.id}"]`);
      await clickEl(lab || el);
    } else {
      await clickEl(el);
    }
    await humanDelay(true);
  }

  // Step 2: open Save to list menu
  async function stepOpenSaveMenu() {
    const selectors = [
      '#hue-menu-trigger-ember43',
      '[id^="hue-menu-trigger-"]',
      '[data-test="save-to-list-trigger"]',
      'button[aria-haspopup="menu"][aria-label*="Save"]',
      () => Array.from(document.querySelectorAll('button, [role="button"]'))
        .find(b => /save to list/i.test(b.textContent.trim()))
    ];
    const btn = await waitForSelector(selectors);
    await humanDelay(false);
    await clickEl(btn);
    await humanDelay(true);
  }

  // Step 3: choose first list
  async function stepChooseFirstList() {
    const menuSelectors = [
      '#hue-menu-ember43',
      '[id^="hue-menu-"]',
      '[role="menu"]',
      '.artdeco-dropdown__content',
    ];
    const menu = await waitForSelector(menuSelectors);
    await humanDelay(false);
    const items = Array.from(menu.querySelectorAll('[role="menuitem"], .artdeco-dropdown__item, li button, li a, button, a'))
      .filter(n => {
        const r = n.getBoundingClientRect();
        return r.width > 0 && r.height > 0;
      });
    const item = items[0];
    if (!item) throw new Error('No list items found in save menu');
    await clickEl(item);
    await humanDelay(true);
  }

  // Step 4: click Next
  async function stepClickNext() {
    const selectors = [
      '#ember2007',
      'button[id^="ember"][data-control-name*="next"]',
      'a[id^="ember"][data-control-name*="next"]',
      'button[aria-label*="Next"], a[aria-label*="Next"]',
      () => Array.from(document.querySelectorAll('button, a'))
        .find(b => /^(next|continue)$/i.test(b.textContent.trim()))
    ];
    const nextBtn = await waitForSelector(selectors);
    await humanDelay(false);
    await clickEl(nextBtn);
    await humanDelay(true);
  }

  async function runOnce() {
    await stepCheckbox();
    await stepOpenSaveMenu();
    await stepChooseFirstList();
    await stepClickNext();
  }

  // Loop control
  let running = false;
  async function runLoop() {
    if (running) return;
    running = true;
    console.log('[TM] SalesNav auto-saver (visual mouse) started');
    while (true) {
      try {
        await runOnce();
      } catch (e) {
        console.warn('[TM] Cycle error:', e.message || e);
        await humanDelay(true);
      }
    }
  }

  // Manual commands
  window.__tmSalesNavAutoSaveStart = runLoop;
  window.__tmSalesNavAutoSaveOnce = runOnce;

  // Auto-start after a small random delay
  setTimeout(() => runLoop(), randMs(800, 1600));

})();
