import pyautogui
import time
import sys
import os
import random
import math
from dotenv import load_dotenv
from gemini_client import analyze_image_with_gemini, test_gemini_client
from PIL import Image
import io
from collections import deque
import json

# Load environment variables from .env file
load_dotenv()

# Try to import Gemini API (optional, will be checked later)
GEMINI_AVAILABLE = False
try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    print("⚠️  Warning: google-generativeai not installed. Gemini features disabled.")
except Exception as e:
    print(f"⚠️  Warning: Error importing Gemini API: {e}")

# --- Configuration ---
# No configuration needed. The script is now fully interactive.

# --- Advanced Configuration ---
CONFIDENCE_LEVEL = 0.8
WAIT_TIMEOUT = 10

# --- Human-like Behavior Configuration ---
POSITION_VARIANCE = 3  # Pixels of randomness in click positions 

# --- TDBA System Configuration ---
MIN_TDBA = 0.4  # Minimum Total Delay Between Actions (seconds) - much faster
MAX_TDBA = 2.0  # Maximum Total Delay Between Actions (seconds) - reduced from 3.2
SUPER_SLOW_MIN = 4.0  # Minimum super slow action duration - reduced from 7.0
SUPER_SLOW_MAX = 7.0  # Maximum super slow action duration - reduced from 10.0
SUPER_SLOW_FREQUENCY = random.randint(7, 10)  # Every 7-10 actions

# Action counter for super slow actions
action_counter = 0
next_super_slow_action = random.randint(7, 10)
recent_actions = deque(maxlen=5)  # Log the last 5 actions for context

# --- Gemini AI Configuration ---
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', 'AIzaSyDp5TFy2a53z22NKMPFWUpQmvVIMky5Tyk')
GEMINI_MODEL = os.getenv('GEMINI_MODEL', 'gemini-1.5-flash')  # Best free model
GEMINI_ENABLED = os.getenv('GEMINI_ENABLED', 'true').lower() == 'true'  # Enabled by default
GEMINI_DAILY_BUDGET = float(os.getenv('GEMINI_DAILY_BUDGET', '2.0'))  # Conservative for free tier
MAX_GEMINI_CALLS_PER_SESSION = int(os.getenv('MAX_GEMINI_CALLS_PER_SESSION', '15'))

# Gemini usage tracking
gemini_calls_today = 0
gemini_cost_today = 0.0
gemini_session_calls = 0
gemini_session_start_time = time.time()

# Gemini Advanced Configuration
GEMINI_TEMPERATURE = 0.1  # Low temperature for consistent, focused responses
GEMINI_MAX_OUTPUT_TOKENS = 2048  # Reasonable limit for responses
GEMINI_SAFETY_SETTINGS = [
    {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
    {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
    {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
    {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
]

# Cost estimation (approximate USD per request)
GEMINI_COST_PER_REQUEST = 0.02  # Conservative estimate for gemini-1.5-flash

# Cache and performance settings
GEMINI_CACHE_ENABLED = os.getenv('GEMINI_CACHE_ENABLED', 'true').lower() == 'true'
GEMINI_CACHE_DURATION = int(os.getenv('GEMINI_CACHE_DURATION', '300'))  # 5 minutes
SAVE_DEBUG_SCREENSHOTS = os.getenv('SAVE_DEBUG_SCREENSHOTS', 'false').lower() == 'true'
LOG_GEMINI_CALLS = os.getenv('LOG_GEMINI_CALLS', 'false').lower() == 'true'

# Get the directory where this script is located
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

# --- Image Filenames (with full paths) ---
CHECKBOX_IMAGE = os.path.join(SCRIPT_DIR, 'checkbox.png')
APPLY_BUTTON_IMAGE = os.path.join(SCRIPT_DIR, 'apply_button.png')
ADD_TO_LIST_BUTTON_IMAGE = os.path.join(SCRIPT_DIR, 'add_to_list_button.png')
CREATE_NEW_LIST_IMAGE = os.path.join(SCRIPT_DIR, 'create_new_list.png')
NEXT_PAGE_BUTTON_IMAGE = os.path.join(SCRIPT_DIR, 'next_page_button.png')

# Configure pyautogui for safety
pyautogui.FAILSAFE = True  # Move mouse to top-left corner to stop
pyautogui.PAUSE = 0.01  # Minimal pause - was causing slowdown at 0.05

def check_gemini_config():
    """Check if Gemini AI is properly configured and available."""
    if not GEMINI_AVAILABLE:
        return False, "Gemini AI package not installed. Run: pip install google-generativeai"
    
    if not GEMINI_ENABLED:
        return False, "Gemini AI is disabled in configuration"
    
    if not GEMINI_API_KEY or GEMINI_API_KEY == 'your_gemini_api_key_here':
        return False, "Gemini API key not configured. Please set GEMINI_API_KEY in .env file"
    
    if gemini_calls_today >= MAX_GEMINI_CALLS_PER_SESSION:
        return False, f"Maximum Gemini calls per session reached ({MAX_GEMINI_CALLS_PER_SESSION})"
    
    if gemini_cost_today >= GEMINI_DAILY_BUDGET:
        return False, f"Daily Gemini budget exceeded (${GEMINI_DAILY_BUDGET:.2f})"
    
    return True, "Gemini AI is ready"

class GeminiCostManager:
    """Manages Gemini API costs and usage limits."""
    
    def __init__(self):
        global gemini_calls_today, gemini_cost_today, gemini_session_calls
        self.daily_budget = GEMINI_DAILY_BUDGET
        self.session_limit = MAX_GEMINI_CALLS_PER_SESSION
        self.cost_per_call = GEMINI_COST_PER_REQUEST
        
    def can_make_call(self):
        """Check if we can make another API call within budget and limits."""
        global gemini_calls_today, gemini_cost_today, gemini_session_calls
        
        # Check session limit
        if gemini_session_calls >= self.session_limit:
            return False, f"Session limit reached ({self.session_limit} calls)"
        
        # Check daily budget
        if gemini_cost_today >= self.daily_budget:
            return False, f"Daily budget exceeded (${self.daily_budget:.2f})"
        
        # Check if next call would exceed budget
        if (gemini_cost_today + self.cost_per_call) > self.daily_budget:
            return False, f"Next call would exceed daily budget"
        
        return True, "OK to proceed"
    
    def record_call(self, actual_cost=None):
        """Record a successful API call and its cost."""
        global gemini_calls_today, gemini_cost_today, gemini_session_calls
        
        cost = actual_cost or self.cost_per_call
        gemini_calls_today += 1
        gemini_session_calls += 1
        gemini_cost_today += cost
        
        if LOG_GEMINI_CALLS:
            print(f"📊 Gemini call recorded: ${cost:.3f} (Session: {gemini_session_calls}, Today: ${gemini_cost_today:.2f})")
    
    def get_usage_stats(self):
        """Get current usage statistics."""
        global gemini_calls_today, gemini_cost_today, gemini_session_calls
        
        session_time = time.time() - gemini_session_start_time
        return {
            'session_calls': gemini_session_calls,
            'session_limit': self.session_limit,
            'daily_calls': gemini_calls_today, 
            'daily_cost': gemini_cost_today,
            'daily_budget': self.daily_budget,
            'session_time_minutes': session_time / 60,
            'budget_remaining': max(0, self.daily_budget - gemini_cost_today),
            'calls_remaining': max(0, self.session_limit - gemini_session_calls)
        }
    
    def reset_session(self):
        """Reset session counters (called when script restarts)."""
        global gemini_session_calls, gemini_session_start_time
        gemini_session_calls = 0
        gemini_session_start_time = time.time()

# Initialize cost manager
cost_manager = GeminiCostManager()

def show_gemini_config():
    """Display current Gemini configuration for debugging."""
    print("\n🤖 GEMINI AI CONFIGURATION")
    print("=" * 30)
    print(f"Available: {GEMINI_AVAILABLE}")
    print(f"Enabled: {GEMINI_ENABLED}")
    print(f"Model: {GEMINI_MODEL}")
    print(f"API Key: {'***' + GEMINI_API_KEY[-4:] if GEMINI_API_KEY else 'Not set'}")
    print(f"Daily Budget: ${GEMINI_DAILY_BUDGET:.2f}")
    print(f"Max Calls/Session: {MAX_GEMINI_CALLS_PER_SESSION}")
    print(f"Calls Today: {gemini_calls_today}")
    print(f"Cost Today: ${gemini_cost_today:.2f}")
    print(f"Cache Enabled: {GEMINI_CACHE_ENABLED}")
    
    is_ready, status = check_gemini_config()
    print(f"Status: {'✅' if is_ready else '❌'} {status}")
    print("=" * 30)

def show_usage_stats():
    """Display detailed usage statistics."""
    stats = cost_manager.get_usage_stats()
    
    print("\n📊 GEMINI USAGE STATISTICS")
    print("=" * 35)
    print(f"Session Calls: {stats['session_calls']}/{stats['session_limit']}")
    print(f"Daily Cost: ${stats['daily_cost']:.2f}/${stats['daily_budget']:.2f}")
    print(f"Budget Remaining: ${stats['budget_remaining']:.2f}")
    print(f"Calls Remaining: {stats['calls_remaining']}")
    print(f"Session Time: {stats['session_time_minutes']:.1f} minutes")
    
    # Progress bars
    session_pct = (stats['session_calls'] / stats['session_limit']) * 100
    budget_pct = (stats['daily_cost'] / stats['daily_budget']) * 100
    
    print(f"Session Usage: {session_pct:.1f}% {'🟥' if session_pct > 80 else '🟨' if session_pct > 60 else '🟩'}")
    print(f"Budget Usage: {budget_pct:.1f}% {'🟥' if budget_pct > 80 else '🟨' if budget_pct > 60 else '🟩'}")
    print("=" * 35)

def test_mouse_speed():
    """Test function to check actual mouse movement speed vs PyAutoGUI capabilities."""
    print("\n=== MOUSE SPEED TEST ===")
    current_x, current_y = pyautogui.position()
    test_target_x = current_x + 200
    test_target_y = current_y + 100
    distance = math.sqrt(200**2 + 100**2)  # ~223 pixels
    
    # Test different durations
    test_durations = [0.1, 0.3, 0.5, 1.0]
    
    for duration in test_durations:
        print(f"\nTesting {duration}s movement over {distance:.0f}px:")
        intended_speed = distance / duration
        print(f"  Intended speed: {intended_speed:.0f}px/s")
        
        start_time = time.time()
        pyautogui.moveTo(test_target_x, test_target_y, duration=duration)
        actual_time = time.time() - start_time
        actual_speed = distance / actual_time
        
        print(f"  Actual: {actual_time:.2f}s, {actual_speed:.0f}px/s")
        
        # Move back for next test
        time.sleep(0.2)
        pyautogui.moveTo(current_x, current_y, duration=0.1)
        time.sleep(0.2)
    
    print("=== TEST COMPLETE ===\n")

def monitor_movement_speed(start_time, distance, description):
    """Monitor and report actual movement speed vs intended speed."""
    actual_duration = time.time() - start_time
    actual_speed = distance / actual_duration if actual_duration > 0 else 0
    print(f"  └─ ACTUAL: {actual_duration:.2f}s, {actual_speed:.0f}px/s - {description}")

def log_action(action_description: str):
    """Logs an action to the recent_actions deque."""
    print(f"ACTION: {action_description}")
    recent_actions.append(f"{time.strftime('%H:%M:%S')} - {action_description}")

def human_move_to(x, y, duration=None):
    """Move mouse to position with realistic human ballistic movement based on research."""
    global action_counter, next_super_slow_action
    
    action_counter += 1
    movement_start_time = time.time()
    
    # Get current mouse position
    current_x, current_y = pyautogui.position()
    
    # Calculate distance for realistic movement planning
    distance = math.sqrt((x - current_x)**2 + (y - current_y)**2)
    
    # Skip movement if already at target (within 3 pixels)
    if distance < 3:
        print(f"Already at target position (distance: {distance:.1f}px)")
        return
    
    # Determine if this should be a super slow action
    is_super_slow = action_counter >= next_super_slow_action
    
    if is_super_slow:
        # Reset counter and set next super slow action
        action_counter = 0
        next_super_slow_action = random.randint(7, 10)
        
        # Super slow movement (4-7 seconds total) - just longer pause, no wandering
        total_duration = random.uniform(SUPER_SLOW_MIN, SUPER_SLOW_MAX)
        mouse_duration = random.uniform(0.3, 0.8)  # Fast mouse movement
        human_pause = total_duration - mouse_duration  # Rest is normal pause
        
        print(f">>> SUPER SLOW ACTION: Total {total_duration:.1f}s (Move: {mouse_duration:.1f}s + Pause: {human_pause:.1f}s)")
        intended_speed = distance / mouse_duration
        print(f"  ├─ INTENDED: {mouse_duration:.2f}s, {intended_speed:.0f}px/s, {distance:.0f}px")
    else:
        # Normal TDBA system (0.4-2.0 seconds total) - much faster
        total_duration = random.uniform(MIN_TDBA, MAX_TDBA)
        
        # Split total duration - MUCH more time for mouse movement, less for pause
        # Mouse movement now 60-90% of total time (was 30-70%)
        mouse_portion = random.uniform(0.6, 0.9)  # Much higher portion for mouse
        mouse_duration = total_duration * mouse_portion
        
        # More aggressive speed limits - much faster movement
        min_duration = distance / 1000  # Max 1000px/s speed limit (was 500)
        max_duration = distance / 100   # Min 100px/s speed limit (was 50)
        mouse_duration = max(min_duration, min(mouse_duration, max_duration))
        
        human_pause = total_duration - mouse_duration
        
        intended_speed = distance / mouse_duration
        print(f"TDBA: {total_duration:.1f}s (Move: {mouse_duration:.1f}s + Pause: {human_pause:.1f}s)")
        print(f"  ├─ INTENDED: {mouse_duration:.2f}s, {intended_speed:.0f}px/s, {distance:.0f}px")
    
    # CURVED MOVEMENT IMPLEMENTATION
    actual_move_start = time.time()
    
    # Temporarily disable PyAutoGUI pause for smooth movement
    original_pause = pyautogui.PAUSE
    pyautogui.PAUSE = 0
    
    try:
        # Calculate steps for smooth curved movement
        steps = max(int(distance / 10), 8)  # Good balance of smoothness and speed
        step_duration = mouse_duration / steps
        
        # Create curved path parameters
        curve_intensity = random.uniform(0.1, 0.3)  # Subtle curve (10-30% of distance)
        curve_direction = random.choice([-1, 1])  # Curve left or right
        curve_peak = random.uniform(0.3, 0.7)  # Where the curve peaks (30-70% along path)
        
        for i in range(steps):
            progress = i / steps
            
            if i == steps - 1:
                # Final step: ensure exact target positioning
                intermediate_x = x
                intermediate_y = y
            else:
                # Base linear interpolation (straight line)
                base_x = current_x + (x - current_x) * progress
                base_y = current_y + (y - current_y) * progress
                
                # Add subtle curve using sine function
                # Create a curve that peaks at curve_peak and fades to 0 at ends
                if progress <= curve_peak:
                    curve_factor = math.sin((progress / curve_peak) * math.pi / 2)
                else:
                    curve_factor = math.sin(((1 - progress) / (1 - curve_peak)) * math.pi / 2)
                
                # Calculate perpendicular offset for curve
                # Get perpendicular direction to the main movement vector
                movement_angle = math.atan2(y - current_y, x - current_x)
                perpendicular_angle = movement_angle + math.pi / 2
                
                # Apply curve offset
                curve_offset = curve_intensity * distance * curve_factor * curve_direction
                offset_x = curve_offset * math.cos(perpendicular_angle)
                offset_y = curve_offset * math.sin(perpendicular_angle)
                
                # Final position with curve
                intermediate_x = base_x + offset_x
                intermediate_y = base_y + offset_y
                
                # Add tiny natural variance (motor control noise)
                intermediate_x += random.uniform(-1, 1)
                intermediate_y += random.uniform(-1, 1)
            
            # Move to intermediate position
            pyautogui.moveTo(intermediate_x, intermediate_y, duration=step_duration)
            
            # Micro-pause for natural movement
            time.sleep(random.uniform(0.001, 0.003))
        
        # Monitor actual movement performance
        monitor_movement_speed(actual_move_start, distance, "Curved human movement")
        
    except Exception as e:
        print(f"Curved movement error: {e}")
        # Fallback to direct movement
        pyautogui.moveTo(x, y, duration=mouse_duration * 0.5)  # Faster fallback
        monitor_movement_speed(actual_move_start, distance, "Fallback direct movement")
    
    finally:
        # Restore original pause setting
        pyautogui.PAUSE = original_pause
    
    # Normal human pause for both regular and super slow actions
    if human_pause > 0:
        if is_super_slow:
            print(f"  └─ Super slow pause: {human_pause:.1f}s")
        else:
            print(f"  └─ Human pause: {human_pause:.1f}s")
        time.sleep(human_pause)
    
    # Report total action time
    total_actual_time = time.time() - movement_start_time
    print(f"  └─ TOTAL ACTION TIME: {total_actual_time:.2f}s (intended: {total_duration:.1f}s)")

def human_click(x, y, description):
    """Click with human-like behavior: movement, slight position randomness, and TDBA timing."""
    # Add slight randomness to click position
    click_x = x + random.uniform(-POSITION_VARIANCE, POSITION_VARIANCE)
    click_y = y + random.uniform(-POSITION_VARIANCE, POSITION_VARIANCE)
    
    print(f"Moving to click: '{description}'...")
    
    # Move to position with realistic human movement (includes TDBA timing)
    human_move_to(click_x, click_y)
    
    # Small pause before clicking (natural reaction time)
    time.sleep(random.uniform(0.05, 0.15))
    
    # Click with slight randomness in click duration
    pyautogui.click(duration=random.uniform(0.05, 0.15))
    
    print(f"Clicked: '{description}'.")
    
    # Note: No additional delay needed - TDBA system handles all timing

def capture_failure_context(description, image_file, search_region=None):
    """Capture a screenshot and relevant context for Gemini analysis."""
    print("📸 Capturing failure context...")
    
    # Take a screenshot
    screenshot = pyautogui.screenshot()
    
    # Get screen dimensions for context
    screen_width, screen_height = pyautogui.size()
    
    # Get current mouse position for reference
    mouse_x, mouse_y = pyautogui.position()
    
    # Save screenshot for debugging if enabled
    if SAVE_DEBUG_SCREENSHOTS:
        if not os.path.exists('debug_screenshots'):
            os.makedirs('debug_screenshots')
        timestamp = time.strftime("%Y%m%d-%H%M%S")
        filename = f"debug_screenshots/failure_{timestamp}_{description.replace(' ', '_')}.png"
        screenshot.save(filename)
        print(f"💾 Debug screenshot saved to: {filename}")
        
    context = {
        'screenshot': screenshot,
        'target_element': description,
        'expected_image_path': image_file,
        'search_region': search_region,
        'screen_dimensions': {'width': screen_width, 'height': screen_height},
        'mouse_position': {'x': mouse_x, 'y': mouse_y},
        'timestamp': time.time(),
        'recent_actions': list(recent_actions) # Add recent actions to context
    }
    return context

def capture_proactive_context(description="general analysis"):
    """Capture a screenshot for proactive AI analysis (not just failures)."""
    print("📸 Capturing proactive screenshot for AI analysis...")
    
    # Take a screenshot
    screenshot = pyautogui.screenshot()
    
    # Get screen dimensions for context
    screen_width, screen_height = pyautogui.size()
    
    # Get current mouse position for reference
    mouse_x, mouse_y = pyautogui.position()
    
    # Save screenshot for debugging if enabled
    if SAVE_DEBUG_SCREENSHOTS:
        if not os.path.exists('debug_screenshots'):
            os.makedirs('debug_screenshots')
        timestamp = time.strftime("%Y%m%d-%H%M%S")
        filename = f"debug_screenshots/proactive_{timestamp}_{description.replace(' ', '_')}.png"
        screenshot.save(filename)
        print(f"💾 Debug screenshot saved to: {filename}")
        
    context = {
        'screenshot': screenshot,
        'analysis_type': 'proactive',
        'target_element': description,
        'screen_dimensions': {'width': screen_width, 'height': screen_height},
        'mouse_position': {'x': mouse_x, 'y': mouse_y},
        'timestamp': time.time(),
        'recent_actions': list(recent_actions)
    }
    return context

def create_gemini_prompt(failure_context):
    """Creates a structured JSON prompt for Gemini, asking for a direct action plan."""
    
    target_element = failure_context['target_element']
    image_path = os.path.basename(failure_context['expected_image_path']) if failure_context.get('expected_image_path') else 'N/A'
    search_region = failure_context['search_region']
    recent_actions = "\\n".join(f"- {action}" for action in failure_context['recent_actions'])
    screen_dims = failure_context.get('screen_dimensions', {})
    mouse_pos = failure_context.get('mouse_position', {})
    analysis_type = failure_context.get('analysis_type', 'failure')

    prompt = f"""
You are an expert computer vision assistant for a Python automation script that interacts with Apollo (LinkedIn sales tool). Your task is to analyze this screenshot and provide precise click coordinates or actions.

**CONTEXT:**
- Analysis Type: {analysis_type}
- Target Element: "{target_element}"
- Expected Image File: {image_path}
- Screen Dimensions: {screen_dims.get('width', 'unknown')}x{screen_dims.get('height', 'unknown')} pixels
- Current Mouse Position: ({mouse_pos.get('x', 'unknown')}, {mouse_pos.get('y', 'unknown')})
- Search Region: {search_region if search_region else "Full screen"}

**VISUAL ANALYSIS INSTRUCTIONS:**
1. **Carefully examine the entire screenshot** - look for buttons, checkboxes, links, form fields, and interactive elements
2. **Look for the target element** or similar/alternative elements that could serve the same purpose
3. **Pay attention to UI states** - loading indicators, disabled elements, popups, modals, or overlays
4. **Identify scroll indicators** - if content might be off-screen or if scrolling could reveal the target
5. **Check for error messages** or notification banners that might indicate what went wrong
6. **Look for navigation elements** that might help reach the target

**COORDINATE DETECTION RULES:**
- Provide precise pixel coordinates (integers only)
- Click coordinates should target the CENTER of clickable elements
- For buttons: aim for the center of the button area
- For checkboxes: aim for the center of the checkbox itself
- For text links: aim for the center of the text
- Verify coordinates are within screen bounds (0 to {screen_dims.get('width', 1920)}, 0 to {screen_dims.get('height', 1080)})

**Available Actions:**
- `move_and_click`: Click at specific coordinates. **Requires `x` and `y` integer parameters.**
- `scroll`: Scroll up/down. **Requires `direction` parameter ('up' or 'down').**
- `wait`: Pause for loading. **Requires `duration_seconds` float parameter.**
- `ask_human`: Request human intervention when unclear.

**OUTPUT FORMAT (JSON only):**
{{
    "visual_analysis": {{
        "target_found": true/false,
        "target_location": {{"x": integer, "y": integer}} or null,
        "alternative_elements": [
            {{"element_type": "button/link/checkbox", "location": {{"x": integer, "y": integer}}, "description": "what it is"}}
        ],
        "ui_state": "loading/ready/error/modal_open/page_changed",
        "confidence_score": 0.0-1.0,
        "visual_notes": "Description of what you see in the screenshot"
    }},
    "problem_analysis": {{
        "most_likely_issue": "Element not found/page loading/wrong page/popup blocking/element changed",
        "secondary_issues": ["other possible issues"],
        "error_indicators": "Any error messages or visual clues you observe"
    }},
    "solution_plan": [
        {{
            "action": "move_and_click/scroll/wait/ask_human",
            "parameters": {{ "x": integer, "y": integer }} or {{ "direction": "up/down" }} or {{ "duration_seconds": float }},
            "reason": "Why this action will solve the problem",
            "confidence": 0.0-1.0
        }}
    ]
}}

**Recent Actions Context:**
{recent_actions}

**CRITICAL NOTES:**
- If you see the target element, provide exact coordinates for `move_and_click`
- If you see a similar/alternative element that could work, suggest it
- If the page appears to be loading, suggest `wait`
- If content might be off-screen, suggest `scroll`
- If you see popups/modals blocking content, provide coordinates to close them
- If completely unsure or the issue seems complex, use `ask_human`
- ALWAYS provide integer coordinates within the screen bounds
"""
    return prompt.strip()

def create_proactive_analysis_prompt(context):
    """Creates a prompt for proactive screenshot analysis to find clickable elements."""
    target_element = context['target_element']
    recent_actions = "\\n".join(f"- {action}" for action in context['recent_actions'])
    screen_dims = context.get('screen_dimensions', {})
    mouse_pos = context.get('mouse_position', {})

    prompt = f"""
You are an expert computer vision assistant analyzing a screenshot of Apollo (LinkedIn sales tool) to identify clickable elements and suggest next actions.

**CONTEXT:**
- Current Analysis: {target_element}
- Screen Dimensions: {screen_dims.get('width', 'unknown')}x{screen_dims.get('height', 'unknown')} pixels
- Current Mouse Position: ({mouse_pos.get('x', 'unknown')}, {mouse_pos.get('y', 'unknown')})

**ANALYSIS TASK:**
1. **Identify ALL interactive elements** in the screenshot (buttons, links, checkboxes, dropdowns, etc.)
2. **Assess the current page state** and what actions are available
3. **Suggest the most logical next action** based on typical Apollo automation workflows
4. **Provide precise coordinates** for recommended clicks

**WORKFLOWS TO CONSIDER:**
- Selecting contacts (checkboxes)
- Adding to lists (buttons/dropdowns)  
- Navigation (pagination, tabs)
- Form interactions (input fields, dropdowns)
- Modal/popup handling

**OUTPUT FORMAT (JSON only):**
{{
    "page_analysis": {{
        "page_type": "contact_list/profile_page/modal/loading/other",
        "interactive_elements": [
            {{
                "type": "button/checkbox/link/dropdown/input",
                "location": {{"x": integer, "y": integer}},
                "description": "Clear description of the element",
                "suggested_action": "what clicking it would do",
                "priority": 1-5
            }}
        ],
        "page_state": "ready/loading/error/requires_input",
        "workflow_stage": "contact_selection/list_creation/pagination/other"
    }},
    "recommendations": [
        {{
            "action": "move_and_click/scroll/wait",
            "parameters": {{ "x": integer, "y": integer }} or {{ "direction": "up/down" }} or {{ "duration_seconds": float }},
            "reason": "Why this is the best next action",
            "priority": 1-5,
            "confidence": 0.0-1.0
        }}
    ]
}}

**Recent Actions Context:**
{recent_actions}

**IMPORTANT:**
- Focus on the most logical next steps in a typical Apollo automation workflow
- Prioritize actions that advance the automation (selecting contacts, adding to lists, pagination)
- Provide exact integer coordinates for all clickable elements
- Consider the workflow context from recent actions
"""
    return prompt.strip()

def parse_gemini_response(response_text: str) -> dict:
    """
    Parses the JSON response from Gemini, with error handling.

    Args:
        response_text: The raw text response from the Gemini API.

    Returns:
        A dictionary containing the parsed JSON, or an error dictionary.
    """
    try:
        # The response might be wrapped in markdown JSON block, so we need to extract it.
        # Find the start and end of the JSON block
        json_start = response_text.find('{')
        json_end = response_text.rfind('}') + 1
        
        if json_start == -1 or json_end == 0:
            return {"error": "No JSON object found in the response."}
            
        json_string = response_text[json_start:json_end]
        
        # Parse the extracted string
        parsed_json = json.loads(json_string)
        
        # Validate the parsed response structure
        validation_result = validate_gemini_response(parsed_json)
        if not validation_result['valid']:
            return {"error": f"Invalid response structure: {validation_result['reason']}"}
        
        return parsed_json

    except json.JSONDecodeError as e:
        error_message = f"Failed to decode JSON from Gemini response: {e}"
        print(f"❌ {error_message}")
        print(f"Raw Response was: {response_text}")
        return {"error": error_message}
    except Exception as e:
        error_message = f"An unexpected error occurred during JSON parsing: {e}"
        print(f"❌ {error_message}")
        return {"error": error_message}

def validate_gemini_response(response: dict) -> dict:
    """
    Validates the structure and content of a Gemini response.
    
    Args:
        response: The parsed JSON response from Gemini
        
    Returns:
        A dictionary with 'valid' boolean and 'reason' string
    """
    try:
        # Check for required top-level keys
        if 'solution_plan' not in response:
            return {'valid': False, 'reason': 'Missing solution_plan'}
        
        # Validate solution plan
        solution_plan = response['solution_plan']
        if not isinstance(solution_plan, list):
            return {'valid': False, 'reason': 'solution_plan must be a list'}
        
        # Validate each action in the plan
        for i, action in enumerate(solution_plan):
            if not isinstance(action, dict):
                return {'valid': False, 'reason': f'Action {i} is not a dictionary'}
            
            if 'action' not in action:
                return {'valid': False, 'reason': f'Action {i} missing action field'}
            
            action_type = action['action']
            params = action.get('parameters', {})
            
            # Validate coordinates for move_and_click actions
            if action_type == 'move_and_click':
                coord_validation = validate_coordinates(params)
                if not coord_validation['valid']:
                    return {'valid': False, 'reason': f'Action {i}: {coord_validation["reason"]}'}
        
        # Check for enhanced response structure (visual_analysis, etc.)
        if 'visual_analysis' in response:
            visual = response['visual_analysis']
            if 'target_location' in visual and visual['target_location']:
                coord_validation = validate_coordinates(visual['target_location'])
                if not coord_validation['valid']:
                    return {'valid': False, 'reason': f'Invalid target_location: {coord_validation["reason"]}'}
        
        return {'valid': True, 'reason': 'Response structure is valid'}
        
    except Exception as e:
        return {'valid': False, 'reason': f'Validation error: {str(e)}'}

def validate_coordinates(coords: dict) -> dict:
    """
    Validates that coordinates are valid integers within screen bounds.
    
    Args:
        coords: Dictionary with 'x' and 'y' keys
        
    Returns:
        A dictionary with 'valid' boolean and 'reason' string
    """
    try:
        if not isinstance(coords, dict):
            return {'valid': False, 'reason': 'Coordinates must be a dictionary'}
        
        if 'x' not in coords or 'y' not in coords:
            return {'valid': False, 'reason': 'Missing x or y coordinate'}
        
        x, y = coords['x'], coords['y']
        
        # Check if coordinates are numbers
        if not isinstance(x, (int, float)) or not isinstance(y, (int, float)):
            return {'valid': False, 'reason': 'Coordinates must be numbers'}
        
        # Convert to integers
        x, y = int(x), int(y)
        
        # Get screen dimensions
        screen_width, screen_height = pyautogui.size()
        
        # Check bounds
        if x < 0 or x >= screen_width:
            return {'valid': False, 'reason': f'X coordinate {x} out of screen bounds (0-{screen_width-1})'}
        
        if y < 0 or y >= screen_height:
            return {'valid': False, 'reason': f'Y coordinate {y} out of screen bounds (0-{screen_height-1})'}
        
        return {'valid': True, 'reason': 'Coordinates are valid', 'x': x, 'y': y}
        
    except Exception as e:
        return {'valid': False, 'reason': f'Coordinate validation error: {str(e)}'}

def extract_best_click_coordinates(response: dict) -> dict:
    """
    Extracts the best click coordinates from a Gemini response.
    
    Args:
        response: Parsed Gemini response
        
    Returns:
        Dictionary with 'found', 'x', 'y', 'confidence', and 'source' keys
    """
    try:
        # First, check if visual_analysis has a direct target location
        if 'visual_analysis' in response:
            visual = response['visual_analysis']
            if visual.get('target_found') and visual.get('target_location'):
                coord_validation = validate_coordinates(visual['target_location'])
                if coord_validation['valid']:
                    return {
                        'found': True,
                        'x': coord_validation['x'],
                        'y': coord_validation['y'],
                        'confidence': visual.get('confidence_score', 0.8),
                        'source': 'target_location'
                    }
            
            # Check alternative elements
            alternatives = visual.get('alternative_elements', [])
            if alternatives:
                # Find the highest priority alternative
                best_alt = max(alternatives, key=lambda x: x.get('priority', 0))
                if 'location' in best_alt:
                    coord_validation = validate_coordinates(best_alt['location'])
                    if coord_validation['valid']:
                        return {
                            'found': True,
                            'x': coord_validation['x'],
                            'y': coord_validation['y'],
                            'confidence': 0.6,  # Lower confidence for alternatives
                            'source': f'alternative_{best_alt.get("element_type", "element")}'
                        }
        
        # Check solution plan for move_and_click actions
        solution_plan = response.get('solution_plan', [])
        for action in solution_plan:
            if action.get('action') == 'move_and_click':
                params = action.get('parameters', {})
                coord_validation = validate_coordinates(params)
                if coord_validation['valid']:
                    return {
                        'found': True,
                        'x': coord_validation['x'],
                        'y': coord_validation['y'],
                        'confidence': action.get('confidence', 0.7),
                        'source': 'solution_plan'
                    }
        
        return {'found': False, 'reason': 'No valid click coordinates found in response'}
        
    except Exception as e:
        return {'found': False, 'reason': f'Error extracting coordinates: {str(e)}'}

def analyze_screenshot_with_ai(context, prompt_type='failure'):
    """
    Analyzes a screenshot using Gemini AI with enhanced error handling and validation.
    
    Args:
        context: Screenshot context from capture_failure_context or capture_proactive_context
        prompt_type: 'failure' or 'proactive' to determine prompt style
        
    Returns:
        Dictionary with analysis results and success status
    """
    # Check if Gemini is available and within limits
    can_call, status = cost_manager.can_make_call()
    if not (GEMINI_ENABLED and can_call):
        return {'success': False, 'reason': f'Gemini unavailable: {status}'}
    
    try:
        # Create appropriate prompt
        if prompt_type == 'proactive':
            prompt = create_proactive_analysis_prompt(context)
        else:
            prompt = create_gemini_prompt(context)
        
        print(f"🤖 Analyzing screenshot with Gemini ({prompt_type} analysis)...")
        
        # Make the API call
        analysis_text, api_success = analyze_image_with_gemini(
            prompt, 
            context['screenshot'],
            GEMINI_API_KEY
        )
        
        if not api_success:
            return {'success': False, 'reason': f'Gemini API call failed: {analysis_text}'}
        
        # Record the successful call
        cost_manager.record_call()
        
        # Parse and validate the response
        parsed_response = parse_gemini_response(analysis_text)
        
        if "error" in parsed_response:
            return {'success': False, 'reason': f'Response parsing failed: {parsed_response["error"]}'}
        
        # Extract click coordinates if available
        click_coords = extract_best_click_coordinates(parsed_response)
        
        return {
            'success': True,
            'analysis': parsed_response,
            'click_coordinates': click_coords,
            'raw_response': analysis_text
        }
        
    except Exception as e:
        return {'success': False, 'reason': f'Screenshot analysis error: {str(e)}'}

def smart_click_with_ai(target_description, fallback_image_file=None):
    """
    Attempts to find and click a target element using AI screenshot analysis.
    
    Args:
        target_description: Description of what to click
        fallback_image_file: Optional image file for traditional image recognition fallback
        
    Returns:
        Boolean indicating success, or calls human help on failure
    """
    print(f"🤖 Using AI to find and click: '{target_description}'")
    
    # Capture screenshot for analysis
    context = capture_proactive_context(target_description)
    
    # Analyze with AI
    result = analyze_screenshot_with_ai(context, prompt_type='proactive')
    
    if not result['success']:
        print(f"❌ AI analysis failed: {result['reason']}")
        if fallback_image_file:
            print("🔄 Falling back to traditional image recognition...")
            return wait_for_image_and_handle_failure(fallback_image_file, target_description)
        else:
            return ask_human_help(target_description, "No image file provided")
    
    # Extract coordinates and attempt click
    click_coords = result['click_coordinates']
    
    if click_coords['found']:
        print(f"🎯 AI found click target at ({click_coords['x']}, {click_coords['y']}) "
              f"(confidence: {click_coords['confidence']:.1%}, source: {click_coords['source']})")
        
        log_action(f"AI-guided click on '{target_description}' at ({click_coords['x']}, {click_coords['y']})")
        human_click(click_coords['x'], click_coords['y'], f"AI-found {target_description}")
        return create_fake_location()  # Return success indicator
    
    else:
        print(f"❌ AI could not find click coordinates: {click_coords.get('reason', 'Unknown reason')}")
        if fallback_image_file:
            print("🔄 Falling back to traditional image recognition...")
            return wait_for_image_and_handle_failure(fallback_image_file, target_description)
        else:
            return ask_human_help(target_description, "No image file provided")

def safe_scroll(direction: str, amount: int = 500):
    """
    Scrolls the window safely up or down.

    Args:
        direction: 'up' or 'down'.
        amount: The number of pixels to scroll.
    """
    scroll_amount = 0
    if direction.lower() == 'down':
        # PyAutoGUI uses a negative value for scrolling down
        scroll_amount = -amount
        log_action(f"Scrolling down by {amount} pixels.")
    elif direction.lower() == 'up':
        scroll_amount = amount
        log_action(f"Scrolling up by {amount} pixels.")
    else:
        print(f"⚠️  Invalid scroll direction: {direction}")
        return

    try:
        pyautogui.scroll(scroll_amount)
        # Add a small pause for the scroll to render
        time.sleep(1.5)
    except Exception as e:
        print(f"❌ Error during scrolling: {e}")

def execute_solution_plan(plan: list) -> str:
    """
    Executes a step-by-step plan from Gemini.

    Args:
        plan: A list of action dictionaries.

    Returns:
        A status string: 'plan_success', 'plan_failed', 'ask_human', 're-check'.
    """
    if not plan:
        print("🤖 Gemini provided an empty solution plan.")
        return 'plan_failed'
        
    for i, step in enumerate(plan):
        action = step.get('action')
        params = step.get('parameters', {})
        reason = step.get('reason', 'No reason provided.')
        confidence = step.get('confidence', 0.0)
        
        print(f"🤖 AI Plan Step {i+1}/{len(plan)}: {action.replace('_', ' ').title()}")
        print(f"   Reason: {reason}")
        print(f"   Confidence: {confidence:.1%}")
        
        if action == 'move_and_click':
            # Validate coordinates using our new validation function
            coord_validation = validate_coordinates(params)
            if coord_validation['valid']:
                x, y = coord_validation['x'], coord_validation['y']
                log_action(f"Executing AI command: Click at ({x}, {y}) - {reason}")
                human_click(x, y, f"AI action: {reason}")
                return 'plan_success' # This is a terminal action
            else:
                print(f"❌ AI plan error: Invalid coordinates - {coord_validation['reason']}")
                return 'plan_failed'

        elif action == 'scroll':
            direction = params.get('direction')
            if direction in ['up', 'down']:
                amount = params.get('amount', 500)  # Allow custom scroll amounts
                safe_scroll(direction, amount)
            else:
                print(f"❌ AI plan error: Invalid scroll direction '{direction}'.")
                return 'plan_failed'
                
        elif action == 'wait':
            duration = params.get('duration_seconds', 2.0)
            log_action(f"Executing AI command: Wait for {duration}s - {reason}")
            time.sleep(duration)
            
        elif action == 'ask_human':
            return 'ask_human'
            
        else:
            print(f"⚠️  Unknown action in plan: '{action}'. Aborting plan.")
            return 'plan_failed'
            
    # If the plan completes and didn't have a terminal action, we need to re-check
    return 're-check'

def enhanced_human_help(description, image_file, analysis):
    """
    Provides a more detailed human help prompt, enhanced with Gemini's analysis.
    Offers actionable choices based on the AI's recommendations.
    """
    print(f"\n--- 🤖 AI-Assisted Human Intervention ---")
    
    # --- Display Enhanced Analysis ---
    if 'visual_analysis' in analysis:
        visual = analysis['visual_analysis']
        print(f"\n🔎 AI Visual Analysis for '{description}':")
        print(f"   - Target Found: {'✅ Yes' if visual.get('target_found') else '❌ No'}")
        print(f"   - UI State: {visual.get('ui_state', 'Unknown')}")
        print(f"   - Confidence: {visual.get('confidence_score', 0.0):.1%}")
        print(f"   - Notes: {visual.get('visual_notes', 'No notes provided')}")
        
        # Show alternative elements if found
        alternatives = visual.get('alternative_elements', [])
        if alternatives:
            print(f"\n🎯 AI Found {len(alternatives)} Alternative Elements:")
            for i, alt in enumerate(alternatives[:3], 1):  # Show top 3
                location = alt.get('location', {})
                print(f"   {i}. {alt.get('description', 'Unknown')} at ({location.get('x', '?')}, {location.get('y', '?')})")
    
    # Show problem analysis if available
    if 'problem_analysis' in analysis:
        problem = analysis['problem_analysis']
        print(f"\n🔍 AI Problem Diagnosis:")
        print(f"   - Issue: {problem.get('most_likely_issue', 'Unknown')}")
        if problem.get('error_indicators'):
            print(f"   - Error Signs: {problem['error_indicators']}")

    # --- Present Actionable Choices ---
    options = {}
    
    print("\n📋 Choose Your Action:")
    
    # Option 1: Use AI's best click coordinates
    click_coords = extract_best_click_coordinates(analysis)
    if click_coords['found']:
        options['a'] = (f"Click AI suggestion: ({click_coords['x']}, {click_coords['y']}) "
                       f"[{click_coords['confidence']:.1%} confidence]", 'ai_click')
        print(f"   [A] - {options['a'][0]}")

    # Option 2: Execute AI's solution plan
    solution_plan = analysis.get('solution_plan', [])
    if solution_plan and any(action.get('action') != 'ask_human' for action in solution_plan):
        options['p'] = ("Execute AI's suggested plan", 'execute_plan')
        print(f"   [P] - {options['p'][0]}")

    # Standard Options
    options['m'] = ("Handle it Manually (I'll click it myself)", 'manual')
    options['s'] = ("Take a new screenshot and re-analyze", 'reanalyze')
    options['q'] = ("Quit the script", 'quit')
    print(f"   [M] - {options['m'][0]}")
    print(f"   [S] - {options['s'][0]}")
    print(f"   [Q] - {options['q'][0]}")
    
    # --- Get User Input and Execute ---
    while True:
        choice = input(f"\n>>> Your choice ({', '.join(options.keys())}): ").strip().lower()

        if choice in options:
            action_to_take = options[choice][1]
            
            if action_to_take == 'quit':
                print("User requested to quit. Exiting...")
                sys.exit(0)
            
            elif action_to_take == 'manual':
                input("Press Enter after you have manually handled the action...")
                print("✅ Continuing automation.")
                return create_fake_location()
            
            elif action_to_take == 'reanalyze':
                print("🔄 Taking new screenshot and re-analyzing...")
                context = capture_proactive_context(description)
                result = analyze_screenshot_with_ai(context, prompt_type='failure')
                if result['success']:
                    return enhanced_human_help(description, image_file, result['analysis'])
                else:
                    print(f"❌ Re-analysis failed: {result['reason']}")
                    continue
            
            elif action_to_take == 'ai_click':
                print(f"🤖 Executing AI click suggestion...")
                log_action(f"Human-approved AI click on '{description}' at ({click_coords['x']}, {click_coords['y']})")
                human_click(click_coords['x'], click_coords['y'], f"AI-suggested {description}")
                return create_fake_location()
            
            elif action_to_take == 'execute_plan':
                print(f"🤖 Executing AI solution plan...")
                plan_result = execute_solution_plan(solution_plan)
                
                if plan_result == "plan_success":
                    return create_fake_location()
                elif plan_result == "ask_human":
                    continue  # Loop back to this menu
                else:
                    print("AI plan execution failed. Please handle manually.")
                    input("Press Enter after you have manually handled the action...")
                    return create_fake_location()
        else:
            print("Invalid choice. Please select from the available options.")

def test_ai_screenshot_analysis():
    """Test function to validate AI screenshot analysis capabilities."""
    print("\n=== 🤖 AI SCREENSHOT ANALYSIS TEST ===")
    
    # Check Gemini availability
    can_call, status = cost_manager.can_make_call()
    if not (GEMINI_ENABLED and can_call):
        print(f"❌ Cannot test AI: {status}")
        return
    
    print("📸 Taking a test screenshot...")
    context = capture_proactive_context("test analysis")
    
    print("🤖 Analyzing screenshot with AI...")
    result = analyze_screenshot_with_ai(context, prompt_type='proactive')
    
    if result['success']:
        analysis = result['analysis']
        click_coords = result['click_coordinates']
        
        print("✅ AI Analysis Successful!")
        
        # Display page analysis if available
        if 'page_analysis' in analysis:
            page_info = analysis['page_analysis']
            print(f"\n📄 Page Analysis:")
            print(f"   - Type: {page_info.get('page_type', 'Unknown')}")
            print(f"   - State: {page_info.get('page_state', 'Unknown')}")
            print(f"   - Workflow Stage: {page_info.get('workflow_stage', 'Unknown')}")
            
            elements = page_info.get('interactive_elements', [])
            print(f"   - Found {len(elements)} interactive elements")
            
            # Show top 3 elements
            for i, element in enumerate(elements[:3], 1):
                loc = element.get('location', {})
                print(f"     {i}. {element.get('description', 'Unknown')} at ({loc.get('x', '?')}, {loc.get('y', '?')})")
        
        # Display click coordinates
        if click_coords['found']:
            print(f"\n🎯 Best Click Target:")
            print(f"   - Coordinates: ({click_coords['x']}, {click_coords['y']})")
            print(f"   - Confidence: {click_coords['confidence']:.1%}")
            print(f"   - Source: {click_coords['source']}")
        else:
            print(f"\n❌ No click target found: {click_coords.get('reason', 'Unknown')}")
        
        # Ask if user wants to test the click
        if click_coords['found']:
            test_click = input(f"\n>>> Test the AI-suggested click? (y/n): ").strip().lower()
            if test_click == 'y':
                print("🤖 Testing AI click...")
                human_click(click_coords['x'], click_coords['y'], "AI test click")
                print("✅ Test click completed!")
    else:
        print(f"❌ AI Analysis Failed: {result['reason']}")
    
    print("=== TEST COMPLETE ===\n")

def demo_ai_integration():
    """Demonstrates how to integrate AI screenshot analysis with existing automation."""
    print("\n=== 🤖 AI INTEGRATION DEMO ===")
    print("This demonstrates three ways to use AI in your automation:")
    print("1. Proactive AI analysis (before attempting traditional recognition)")
    print("2. AI fallback (after traditional recognition fails)")
    print("3. AI-first approach (skip traditional recognition entirely)")
    
    # Check Gemini availability
    can_call, status = cost_manager.can_make_call()
    if not (GEMINI_ENABLED and can_call):
        print(f"❌ Cannot demo AI: {status}")
        return
    
    while True:
        print("\n--- AI Integration Demo Options ---")
        print("1. 🔍 Proactive Analysis (analyze screenshot first)")
        print("2. 🔄 Hybrid Approach (traditional + AI fallback)")
        print("3. 🤖 AI-First Approach (AI-only element detection)")
        print("4. ⚙️ Test custom element search")
        print("5. Back to main menu")
        
        demo_choice = input(">>> Choose demo (1-5): ").strip()
        
        if demo_choice == "1":
            print("\n🔍 PROACTIVE ANALYSIS DEMO")
            print("Taking a screenshot and analyzing it before attempting any clicks...")
            
            context = capture_proactive_context("proactive demo")
            result = analyze_screenshot_with_ai(context, prompt_type='proactive')
            
            if result['success']:
                analysis = result['analysis']
                click_coords = result['click_coordinates']
                
                print("✅ Proactive analysis completed!")
                
                if 'page_analysis' in analysis:
                    page_info = analysis['page_analysis']
                    print(f"\n📄 Page State: {page_info.get('page_state', 'Unknown')}")
                    print(f"📄 Workflow Stage: {page_info.get('workflow_stage', 'Unknown')}")
                    
                    elements = page_info.get('interactive_elements', [])
                    print(f"🎯 Found {len(elements)} interactive elements")
                    
                    # Show all elements
                    for i, element in enumerate(elements, 1):
                        loc = element.get('location', {})
                        priority = element.get('priority', 0)
                        print(f"   {i}. {element.get('description', 'Unknown')} "
                              f"at ({loc.get('x', '?')}, {loc.get('y', '?')}) "
                              f"[Priority: {priority}]")
                
                if click_coords['found']:
                    print(f"\n🎯 Best action: Click at ({click_coords['x']}, {click_coords['y']}) "
                          f"({click_coords['confidence']:.1%} confidence)")
                    
                    test_click = input("Test this click? (y/n): ").strip().lower()
                    if test_click == 'y':
                        human_click(click_coords['x'], click_coords['y'], "Proactive AI demo click")
                        print("✅ Proactive click completed!")
            else:
                print(f"❌ Proactive analysis failed: {result['reason']}")
        
        elif demo_choice == "2":
            print("\n🔄 HYBRID APPROACH DEMO")
            element_desc = input("Enter element to search for: ").strip()
            if not element_desc:
                element_desc = "checkbox"
            
            print(f"Attempting hybrid approach for: {element_desc}")
            
            # Try to find a corresponding image file (simplified)
            possible_images = [
                f"{element_desc.lower().replace(' ', '_')}.png",
                "checkbox.png",  # fallback
            ]
            
            image_file = None
            for img in possible_images:
                if os.path.exists(img):
                    image_file = img
                    break
            
            if image_file:
                print(f"📸 First trying traditional recognition with {image_file}...")
                location = None
                try:
                    location = pyautogui.locateOnScreen(image_file, confidence=CONFIDENCE_LEVEL, grayscale=True)
                except:
                    pass
                
                if location:
                    print("✅ Traditional recognition succeeded!")
                    print(f"Found {element_desc} at traditional location")
                    center = pyautogui.center(location)
                    print(f"Would click at: ({center.x}, {center.y})")
                else:
                    print("❌ Traditional recognition failed. Trying AI fallback...")
                    
                    # Use AI as fallback
                    location = smart_click_with_ai(element_desc, image_file)
                    if location:
                        print("✅ AI fallback succeeded!")
            else:
                print("No image file found, using AI-only approach...")
                location = smart_click_with_ai(element_desc)
        
        elif demo_choice == "3":
            print("\n🤖 AI-FIRST APPROACH DEMO")
            element_desc = input("Enter element to find and click: ").strip()
            if not element_desc:
                element_desc = "button"
            
            print(f"Using AI-first approach for: {element_desc}")
            location = smart_click_with_ai(element_desc)
            
            if location:
                print("✅ AI-first approach completed!")
            else:
                print("❌ AI-first approach was unsuccessful")
        
        elif demo_choice == "4":
            print("\n⚙️ CUSTOM ELEMENT SEARCH DEMO")
            custom_desc = input("Describe what you want to find (e.g., 'red button', 'dropdown menu'): ").strip()
            
            if custom_desc:
                print(f"🔍 Searching for: {custom_desc}")
                context = capture_proactive_context(custom_desc)
                result = analyze_screenshot_with_ai(context, prompt_type='proactive')
                
                if result['success']:
                    click_coords = result['click_coordinates']
                    if click_coords['found']:
                        print(f"🎯 Found {custom_desc} at ({click_coords['x']}, {click_coords['y']})")
                        print(f"Confidence: {click_coords['confidence']:.1%}")
                        print(f"Source: {click_coords['source']}")
                        
                        test_click = input("Test this click? (y/n): ").strip().lower()
                        if test_click == 'y':
                            human_click(click_coords['x'], click_coords['y'], f"Custom search: {custom_desc}")
                    else:
                        print(f"❌ Could not find {custom_desc}")
                        print(f"Reason: {click_coords.get('reason', 'Unknown')}")
                else:
                    print(f"❌ Analysis failed: {result['reason']}")
        
        elif demo_choice == "5":
            break
        else:
            print("Invalid choice. Please choose 1-5.")
    
    print("=== AI INTEGRATION DEMO COMPLETE ===\n")

def wait_for_image(image_file, description, search_region=None, retry_count=0):
    """Waits for an image, and uses Gemini to generate and execute a solution plan on failure."""
    if retry_count == 0:
        print(f"Waiting for '{description}'...")
    else:
        print(f"RETRY: Waiting for '{description}' (attempt {retry_count + 1})...")
    
    start_time = time.time()
    
    while time.time() - start_time < WAIT_TIMEOUT:
        try:
            location = pyautogui.locateOnScreen(image_file, confidence=CONFIDENCE_LEVEL, region=search_region, grayscale=True)
            if location:
                if retry_count > 0:
                    print(f"✅ SUCCESS on retry: Found '{description}'.")
                else:
                    print(f"Found '{description}'.")
                return location
        except FileNotFoundError:
             print(f"FATAL ERROR: The image file '{image_file}' does not exist.")
             print("Please ensure it is in the same folder as the script.")
             sys.exit(1)
        except Exception:
            pass
        # Add slight randomness to wait time to appear more human
        time.sleep(random.uniform(0.3, 0.8))

    # Timeout occurred
    if retry_count == 0:
        print(f"⚠️  TIMEOUT: Cannot find '{description}' after {WAIT_TIMEOUT} seconds.")
        print(f"🔄 RETRYING once more...")
        time.sleep(1)  # Brief pause before retry
        return wait_for_image(image_file, description, search_region, retry_count=1)
    else:
        # Second timeout - ask for human help
        print(f"❌ SECOND TIMEOUT: Still cannot find '{description}' after retry.")
        
        # Check if we should call Gemini
        can_call, status = cost_manager.can_make_call()
        if GEMINI_ENABLED and can_call:
            print("🤖 Calling Gemini AI for assistance...")
            
            # Capture context for analysis
            failure_context = capture_failure_context(description, image_file, search_region)
            
            # Create a structured prompt
            prompt = create_gemini_prompt(failure_context)
            
            analysis_text, success = analyze_image_with_gemini(
                prompt, 
                failure_context['screenshot'],
                GEMINI_API_KEY # Pass the key directly
            )
            
            if success:
                cost_manager.record_call()
                
                parsed_analysis = parse_gemini_response(analysis_text)
                
                if "error" in parsed_analysis:
                    print(f"❌ Error parsing Gemini response: {parsed_analysis['error']}")
                    return ask_human_help(description, image_file)
                    
                solution_plan = parsed_analysis.get('solution_plan')
                
                # Linter Fix: Ensure solution_plan is a list before executing
                if isinstance(solution_plan, list):
                    plan_result = execute_solution_plan(solution_plan)
                else:
                    print("❌ AI did not provide a valid solution plan.")
                    plan_result = 'plan_failed' # Treat as a failed plan
                
                if plan_result == 'plan_success':
                    return create_fake_location()
                elif plan_result == 're-check':
                    return 're-check'
                elif plan_result == 'ask_human':
                    return enhanced_human_help(description, image_file, parsed_analysis)
                else: # This now correctly handles 'plan_failed'
                    print("🤖 AI solution plan failed to execute. Falling back to human help.")
                    return ask_human_help(description, image_file)
            
            else: # Gemini call itself failed
                print("🤖 Gemini call failed. Falling back to standard human help.")
                return ask_human_help(description, image_file)
                
        else: # Gemini disabled or out of budget
            return ask_human_help(description, image_file)

def ask_human_help(description, image_file):
    """Ask human to manually perform the action when automation fails."""
    print(f"\n🆘 HUMAN INTERVENTION NEEDED")
    print(f"════════════════════════════")
    print(f"The script cannot find: '{description}'")
    print(f"Expected image: {os.path.basename(image_file)}")
    print(f"\n📋 PLEASE DO THE FOLLOWING:")
    print(f"1. Manually look for and click on: '{description}'")
    print(f"2. If the element doesn't exist, check if the page loaded correctly")
    print(f"3. If you need to refresh/navigate, do so now")
    print(f"4. When ready, press Enter to continue automation")
    print(f"5. OR type 'quit' to exit the script")
    
    while True:
        user_input = input(f"\n>>> Press Enter when you've handled '{description}' (or 'quit'): ").strip().lower()
        
        if user_input == 'quit':
            print("User requested to quit. Exiting...")
            sys.exit(0)
        elif user_input == '':
            print(f"✅ Continuing automation. Assuming '{description}' was handled manually.")
            # Return a fake location to continue the script
            return create_fake_location()
        else:
            print("Please press Enter to continue or type 'quit' to exit.")

def create_fake_location():
    """Create a fake location object when human handles the action manually."""
    # Create a simple object that mimics pyautogui location
    class FakeLocation:
        def __init__(self):
            # Get current mouse position as the "found" location
            current_pos = pyautogui.position()
            self.left = current_pos.x - 10
            self.top = current_pos.y - 10
            self.width = 20
            self.height = 20
    
    return FakeLocation()

def click_location(location, description):
    """Clicks the center of a given location box with human-like behavior."""
    log_action(f"Attempting to click on '{description}'")
    
    # Check if this is a fake location (human intervention)
    if hasattr(location, '__class__') and location.__class__.__name__ == 'FakeLocation':
        print(f"Skipping click for '{description}' - handled manually by human.")
        return
    
    center_point = safe_get_center(location, description)
    human_click(center_point.x, center_point.y, description)

def safe_get_center(location, description):
    """Safely get center point, handling both real locations and fake locations."""
    # Check if this is a fake location (human intervention)
    if hasattr(location, '__class__') and location.__class__.__name__ == 'FakeLocation':
        print(f"Using human-handled position for '{description}'")
        # Return the current mouse position as the center
        current_pos = pyautogui.position()
        return current_pos
    
    try:
        return pyautogui.center(location)
    except Exception as e:
        print(f"Error getting center point for '{description}': {e}")
        # Fallback to current mouse position
        return pyautogui.position()

def wait_for_image_and_handle_failure(image_file, description, search_region=None):
    """
    A wrapper for wait_for_image that handles the 're-check' logic internally.
    This function will always return a location object (real or fake).
    """
    retry_count = 0
    max_retries = 3 # Allow up to 3 AI-driven retries (e.g., scroll, wait)

    while retry_count < max_retries:
        location = wait_for_image(image_file, description, search_region, retry_count)
        
        if location == "re-check":
            print(f"🔎 AI suggested a re-check. Attempting again... ({retry_count + 1}/{max_retries})")
            retry_count += 1
            # Add a small delay before re-checking to allow state to change
            time.sleep(1.0) 
            continue
        else:
            # This will be a location object (real or fake), so we can return it
            return location
            
    print(f"❌ Max retries reached for '{description}'. Falling back to manual intervention.")
    return ask_human_help(description, image_file)

def run_automation_cycle(page_number, list_click_position, next_page_region=None):
    """
    Runs one full cycle, using the new wait_for_image_and_handle_failure wrapper.
    """
    print(f"\n--- Processing Page {page_number} ---")
    
    checkbox_loc = wait_for_image_and_handle_failure(CHECKBOX_IMAGE, "Main checkbox")
    if not checkbox_loc: sys.exit(0) # Exit if user quit
    click_location(checkbox_loc, "Main checkbox")
    
    apply_loc = wait_for_image_and_handle_failure(APPLY_BUTTON_IMAGE, "Apply button")
    if not apply_loc: sys.exit(0)
    click_location(apply_loc, "Apply button")
    
    add_list_button_loc = wait_for_image_and_handle_failure(ADD_TO_LIST_BUTTON_IMAGE, "Initial 'Add to list' button")
    if not add_list_button_loc: sys.exit(0)
    click_location(add_list_button_loc, "Initial 'Add to list' button")

    # --- "LEARN AND REPEAT" LOGIC ---
    if list_click_position is None:
        log_action("Pausing for user to select list for the first time.")
        # This is the first run. Learn the position.
        print("\n>>> ACTION REQUIRED:")
        print("1. Go to your browser and CLICK on your target list name")
        print("2. After clicking the list, come back here and press Enter")
        print("3. The script will remember this list for all future pages")
        input("Press Enter AFTER you have clicked on your list...")
        
        # Give a moment for the click to register, then capture position
        print("Learning the list position...")
        time.sleep(1)
        
        # Wait a moment and then get the current mouse position
        print("Move your mouse over the list you just clicked and wait 3 seconds...")
        time.sleep(3)
        list_click_position = pyautogui.position()
        print(f"Position learned: {list_click_position}")
        print("This position will be used for all future pages.")
        
        # Add a small delay to ensure the list selection is processed
        time.sleep(random.uniform(1.5, 2.5))
    else:
        print(f"Automatically clicking learned list position: {list_click_position}")
        log_action("Clicking learned list position")
        human_click(list_click_position.x, list_click_position.y, "Learned list position")
        # Additional pause to ensure list selection is processed
        time.sleep(random.uniform(1.5, 2.5))
    
    # Define search area after the list has been selected
    search_area = (add_list_button_loc.left - 150, add_list_button_loc.top, 500, 600)
    
    # Use the reliable anchor to find the confirm button's position
    anchor_loc = wait_for_image_and_handle_failure(CREATE_NEW_LIST_IMAGE, "Anchor button (Create new list)", search_region=search_area)
    if not anchor_loc: sys.exit(0)
    
    anchor_center = safe_get_center(anchor_loc, "Anchor button center")
    confirm_button_y = anchor_center.y
    confirm_button_x = anchor_center.x + 100
    
    human_click(confirm_button_x, confirm_button_y, "Confirm Add to list")
    
    
    print("Pausing for list addition to complete...")
    time.sleep(random.uniform(3.5, 5.0))

    # Click next page button as the last step
    if next_page_region is None:
        # First time - search in the bottom portion of the screen
        screen_width, screen_height = pyautogui.size()
        bottom_region = (0, int(screen_height * 0.7), screen_width, int(screen_height * 0.3))
        print("Searching for next page button in the bottom portion of the screen...")
        next_page_loc = wait_for_image_and_handle_failure(NEXT_PAGE_BUTTON_IMAGE, "Next page button (bottom of page)", search_region=bottom_region)
        
        # Learn the region around the found button for future use
        padding = 50
        if next_page_loc: # Linter fix: ensure location is not None
            next_page_region = (
                max(0, next_page_loc.left - padding),
                max(0, next_page_loc.top - padding),
                min(screen_width, next_page_loc.width + 2 * padding),
                min(screen_height, next_page_loc.height + 2 * padding)
            )
            print(f"Next page button region learned: {next_page_region}")
    else:
        # Use the learned region from previous pages
        print("Using learned region to find next page button...")
        next_page_loc = wait_for_image_and_handle_failure(NEXT_PAGE_BUTTON_IMAGE, "Next page button (learned region)", search_region=next_page_region)
    
    if next_page_loc: # Linter fix: ensure location is not None before click
        click_location(next_page_loc, "Next page button")
    
    print(f"--- Finished Page {page_number} ---")
    
    # Return both learned positions so they can be used in the next loop
    return list_click_position, next_page_region
def run_gemini_api_test():
    """Runs a simple, direct test of the Gemini API call."""
    print("\n--- 🤖 Running Direct Gemini API Test ---")
    is_ready, status = check_gemini_config()
    if not is_ready:
        print(f"❌ Cannot run test: {status}")
        return

    print("📸 Taking a screenshot for analysis...")
    screenshot = pyautogui.screenshot()
    
    prompt = "This is a test prompt. Describe the attached image in one sentence."
    
    analysis_text, success = analyze_image_with_gemini(
        prompt, 
        screenshot,
        GEMINI_API_KEY
    )
    
    print("\n--- Test Result ---")
    if success:
        print("✅ Gemini API call was successful!")
        print(f"Response: {analysis_text}")
        cost_manager.record_call()
        show_usage_stats()
    else:
        print("❌ Gemini API call failed.")
        print(f"Reason: {analysis_text}")
    print("---------------------\n")

def restore_file_names():
    """Ensure all image files have their correct names."""
    
    files_to_check = {
        "apply_button_disabled.png": "apply_button.png",
        "create_new_list_disabled.png": "create_new_list.png"
    }
    
    for disabled_name, correct_name in files_to_check.items():
        if os.path.exists(disabled_name):
            try:
                os.rename(disabled_name, correct_name)
                print(f"✅ Restored '{correct_name}'")
            except Exception as e:
                print(f"❌ Failed to restore '{correct_name}': {e}")

def main():
    """Main function to get user input and run the main loop."""
    global GEMINI_ENABLED
    
    print("APOLLO 'LEARN AND REPEAT' AUTOMATOR v2.1")
    print("===========================================")
    print("🆕 NEW FEATURES:")
    print("  • Ultra-fast TDBA timing: 0.4-2.0 seconds")
    print("  • Smart retry system with human fallback")
    print("  • Randomized Clear/Next page action order")
    print("  • Real-time movement speed monitoring")
    print("  • Automatic error recovery")
    print("  • 🤖 AI-powered screenshot analysis")
    print("  • 📸 Enhanced visual failure detection")
    print("  • 🎯 Intelligent click coordinate detection")
    print("===========================================")
    
    # Main menu loop
    while True:
        # Show Gemini status in the menu
        gemini_status = "✅ Enabled" if GEMINI_ENABLED else "❌ Disabled"
        print("\n--- MAIN MENU ---")
        print("1. Run automation")
        print("2. Test mouse speed")
        print(f"3. Toggle Gemini AI ({gemini_status})")
        print("4. Test basic Gemini API")
        print("5. 🤖 Test AI screenshot analysis")
        print("6. 🧪 AI Integration Demo")
        print("7. 📊 Show Gemini usage stats")
        print("8. Exit")

        choice = input(">>> Choose option: ").strip()

        if choice == "1":
            break # Exit menu and start automation
        elif choice == "2":
            print("\n>>> MOUSE SPEED DIAGNOSTIC TEST")
            print("This will move your mouse to test actual vs intended speeds.")
            print("Make sure your mouse is on the screen and not over important buttons.")
            input("Press Enter when ready...")
            test_mouse_speed()
            continue
        elif choice == "3":
            GEMINI_ENABLED = not GEMINI_ENABLED
            print(f"🤖 Gemini AI has been {'ENABLED' if GEMINI_ENABLED else 'DISABLED'} for this session.")
            # Show the updated config status
            show_gemini_config()
            if check_gemini_config()[0]:
                print("✅ Gemini configuration appears correct.")
                print("The AI will be triggered automatically if the script fails.")
            continue
        elif choice == "4":
            run_gemini_api_test()
            continue
        elif choice == "5":
            print("\n>>> AI SCREENSHOT ANALYSIS TEST")
            print("This will take a screenshot and analyze it with enhanced AI visual recognition.")
            print("Make sure your browser is open to a page you want to analyze.")
            input("Press Enter when ready...")
            test_ai_screenshot_analysis()
            continue
        elif choice == "6":
            print("\n>>> AI INTEGRATION DEMO")
            print("This demonstrates various ways to integrate AI with your automation.")
            print("Make sure your browser is open to test different scenarios.")
            input("Press Enter when ready...")
            demo_ai_integration()
            continue
        elif choice == "7":
            show_usage_stats()
            continue
        elif choice == "8":
            sys.exit(0)
        else:
            print("Invalid option. Please choose 1-8.")
    
    while True:
        try:
            pages_to_process_str = input(">>> How many pages would you like to process? ")
            pages_to_process = int(pages_to_process_str)
            if pages_to_process > 0:
                break
            else:
                print("Please enter a number greater than 0.")
        except ValueError:
            print("Invalid input. Please enter a whole number.")

    print(f"\nThis script will process {pages_to_process} pages.")
    print("On the first page, you will be asked to manually select the list.")
    print("The script will then automate all subsequent pages.")
    print("\n🤖 AI ENHANCEMENT: If the script fails to find elements, AI will:")
    print("   • Analyze screenshots to understand what went wrong")
    print("   • Provide precise click coordinates for alternative elements")
    print("   • Suggest recovery actions (scroll, wait, etc.)")
    print("   • Offer enhanced human assistance with visual context")
    print("\nMONITORING: Mouse movement speed will be displayed in real-time")
    print("If movement seems slow, check the ACTUAL vs INTENDED speeds in console.")
    print("\nYou have 5 seconds to switch to your browser with Apollo open.")
    print("--------------------------------")
    
    for i in range(5, 0, -1):
        print(f"Starting in {i}...", end="\r")
        time.sleep(1)
    print("\nAutomation started...")

    # Initialize learned positions as None. They will be learned on the first loop.
    learned_position = None
    learned_next_page_region = None
    for i in range(1, pages_to_process + 1):
        learned_position, learned_next_page_region = run_automation_cycle(i, learned_position, learned_next_page_region)
        # Random delay between pages
        if i < pages_to_process:  # Don't delay after the last page
            time.sleep(random.uniform(2.0, 4.5))

    print("\n--------------------------------")
    print("🤖 Automation finished successfully with AI assistance!")
    print("--------------------------------")

if __name__ == "__main__":
    restore_file_names()
    main()