import pyautogui
import time
import sys
import random
import math
import os

# Configure pyautogui for safety
pyautogui.FAILSAFE = True  # Move mouse to top-left corner to stop
pyautogui.PAUSE = 0.01  # Minimal pause

# --- Configuration ---
# Default configuration values
DEFAULT_POSITION_VARIANCE = 3  # Pixels of randomness in click positions
DEFAULT_MIN_TDBA = 2.45  # Minimum Total Delay Between Actions (seconds)
DEFAULT_MAX_TDBA = 2.9  # Maximum Total Delay Between Actions (seconds)
DEFAULT_MOUSE_MOVE_TIME_MIN = 0.5  # Minimum mouse move time (seconds)
DEFAULT_MOUSE_MOVE_TIME_MAX = 1.5  # Maximum mouse move time (seconds)
DEFAULT_HUMAN_PAUSE_MIN = 1.0  # Minimum human pause time (seconds)
DEFAULT_HUMAN_PAUSE_MAX = 2.0  # Maximum human pause time (seconds)

# Current configuration (can be modified by user input)
POSITION_VARIANCE = DEFAULT_POSITION_VARIANCE
MIN_TDBA = DEFAULT_MIN_TDBA
MAX_TDBA = DEFAULT_MAX_TDBA
MOUSE_MOVE_TIME_MIN = DEFAULT_MOUSE_MOVE_TIME_MIN
MOUSE_MOVE_TIME_MAX = DEFAULT_MOUSE_MOVE_TIME_MAX
HUMAN_PAUSE_MIN = DEFAULT_HUMAN_PAUSE_MIN
HUMAN_PAUSE_MAX = DEFAULT_HUMAN_PAUSE_MAX

# Action counter
action_counter = 0

def load_configuration():
    """Load configuration from user input or use defaults."""
    global POSITION_VARIANCE, MIN_TDBA, MAX_TDBA, MOUSE_MOVE_TIME_MIN, MOUSE_MOVE_TIME_MAX, HUMAN_PAUSE_MIN, HUMAN_PAUSE_MAX
    
    print("Configuration Options:")
    print("======================")
    
    # Position variance
    while True:
        try:
            variance_input = input(f"Position variance in pixels (default {DEFAULT_POSITION_VARIANCE}): ").strip()
            if variance_input == "":
                POSITION_VARIANCE = DEFAULT_POSITION_VARIANCE
                break
            variance = int(variance_input)
            if variance >= 0:
                POSITION_VARIANCE = variance
                break
            else:
                print("Please enter a non-negative number.")
        except ValueError:
            print("Invalid input. Please enter a number.")
        except KeyboardInterrupt:
            print("\nOperation cancelled by user.")
            sys.exit(0)
    
    # Min TDBA
    while True:
        try:
            min_tdba_input = input(f"Minimum delay between actions in seconds (default {DEFAULT_MIN_TDBA}): ").strip()
            if min_tdba_input == "":
                MIN_TDBA = DEFAULT_MIN_TDBA
                break
            min_tdba = float(min_tdba_input)
            if min_tdba >= 0:
                MIN_TDBA = min_tdba
                break
            else:
                print("Please enter a non-negative number.")
        except ValueError:
            print("Invalid input. Please enter a number.")
        except KeyboardInterrupt:
            print("\nOperation cancelled by user.")
            sys.exit(0)
    
    # Max TDBA
    while True:
        try:
            max_tdba_input = input(f"Maximum delay between actions in seconds (default {DEFAULT_MAX_TDBA}): ").strip()
            if max_tdba_input == "":
                MAX_TDBA = DEFAULT_MAX_TDBA
                break
            max_tdba = float(max_tdba_input)
            if max_tdba >= MIN_TDBA:
                MAX_TDBA = max_tdba
                break
            else:
                print(f"Please enter a number greater than or equal to {MIN_TDBA}.")
        except ValueError:
            print("Invalid input. Please enter a number.")
        except KeyboardInterrupt:
            print("\nOperation cancelled by user.")
            sys.exit(0)
    
    # Mouse move time min
    while True:
        try:
            mouse_move_min_input = input(f"Minimum mouse move time in seconds (default {DEFAULT_MOUSE_MOVE_TIME_MIN}): ").strip()
            if mouse_move_min_input == "":
                MOUSE_MOVE_TIME_MIN = DEFAULT_MOUSE_MOVE_TIME_MIN
                break
            mouse_move_min = float(mouse_move_min_input)
            if mouse_move_min >= 0:
                MOUSE_MOVE_TIME_MIN = mouse_move_min
                break
            else:
                print("Please enter a non-negative number.")
        except ValueError:
            print("Invalid input. Please enter a number.")
        except KeyboardInterrupt:
            print("\nOperation cancelled by user.")
            sys.exit(0)
    
    # Mouse move time max
    while True:
        try:
            mouse_move_max_input = input(f"Maximum mouse move time in seconds (default {DEFAULT_MOUSE_MOVE_TIME_MAX}): ").strip()
            if mouse_move_max_input == "":
                MOUSE_MOVE_TIME_MAX = DEFAULT_MOUSE_MOVE_TIME_MAX
                break
            mouse_move_max = float(mouse_move_max_input)
            if mouse_move_max >= MOUSE_MOVE_TIME_MIN:
                MOUSE_MOVE_TIME_MAX = mouse_move_max
                break
            else:
                print(f"Please enter a number greater than or equal to {MOUSE_MOVE_TIME_MIN}.")
        except ValueError:
            print("Invalid input. Please enter a number.")
        except KeyboardInterrupt:
            print("\nOperation cancelled by user.")
            sys.exit(0)
    
    # Human pause min
    while True:
        try:
            human_pause_min_input = input(f"Minimum human pause time in seconds (default {DEFAULT_HUMAN_PAUSE_MIN}): ").strip()
            if human_pause_min_input == "":
                HUMAN_PAUSE_MIN = DEFAULT_HUMAN_PAUSE_MIN
                break
            human_pause_min = float(human_pause_min_input)
            if human_pause_min >= 0:
                HUMAN_PAUSE_MIN = human_pause_min
                break
            else:
                print("Please enter a non-negative number.")
        except ValueError:
            print("Invalid input. Please enter a number.")
        except KeyboardInterrupt:
            print("\nOperation cancelled by user.")
            sys.exit(0)
    
    # Human pause max
    while True:
        try:
            human_pause_max_input = input(f"Maximum human pause time in seconds (default {DEFAULT_HUMAN_PAUSE_MAX}): ").strip()
            if human_pause_max_input == "":
                HUMAN_PAUSE_MAX = DEFAULT_HUMAN_PAUSE_MAX
                break
            human_pause_max = float(human_pause_max_input)
            if human_pause_max >= HUMAN_PAUSE_MIN:
                HUMAN_PAUSE_MAX = human_pause_max
                break
            else:
                print(f"Please enter a number greater than or equal to {HUMAN_PAUSE_MIN}.")
        except ValueError:
            print("Invalid input. Please enter a number.")
        except KeyboardInterrupt:
            print("\nOperation cancelled by user.")
            sys.exit(0)
    
    print(f"\nConfiguration loaded:")
    print(f"  Position variance: {POSITION_VARIANCE} pixels")
    print(f"  Delay between actions: {MIN_TDBA}-{MAX_TDBA} seconds")
    print(f"  Mouse move time: {MOUSE_MOVE_TIME_MIN}-{MOUSE_MOVE_TIME_MAX} seconds")
    print(f"  Human pause time: {HUMAN_PAUSE_MIN}-{HUMAN_PAUSE_MAX} seconds")
    print("")

def human_move_to(x, y, duration=None):
    """Move mouse to position with realistic human ballistic movement based on research."""
    global action_counter, POSITION_VARIANCE, MIN_TDBA, MAX_TDBA, MOUSE_MOVE_TIME_MIN, MOUSE_MOVE_TIME_MAX, HUMAN_PAUSE_MIN, HUMAN_PAUSE_MAX
    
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
    
    # Normal TDBA system
    total_duration = random.uniform(MIN_TDBA, MAX_TDBA)
    
    # Mouse movement time
    mouse_duration = random.uniform(MOUSE_MOVE_TIME_MIN, MOUSE_MOVE_TIME_MAX)
    
    # More aggressive speed limits - much faster movement
    min_duration = distance / 1000  # Max 1000px/s speed limit
    max_duration = distance / 100   # Min 100px/s speed limit
    mouse_duration = max(min_duration, min(mouse_duration, max_duration))
    
    # Human pause time
    human_pause = random.uniform(HUMAN_PAUSE_MIN, HUMAN_PAUSE_MAX)
    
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
        actual_duration = time.time() - actual_move_start
        actual_speed = distance / actual_duration if actual_duration > 0 else 0
        print(f"  └─ ACTUAL: {actual_duration:.2f}s, {actual_speed:.0f}px/s - Curved human movement")
        
    except Exception as e:
        print(f"Curved movement error: {e}")
        # Fallback to direct movement
        pyautogui.moveTo(x, y, duration=mouse_duration * 0.5)  # Faster fallback
        actual_duration = time.time() - actual_move_start
        actual_speed = distance / actual_duration if actual_duration > 0 else 0
        print(f"  └─ ACTUAL: {actual_duration:.2f}s, {actual_speed:.0f}px/s - Fallback direct movement")
    
    finally:
        # Restore original pause setting
        pyautogui.PAUSE = original_pause
    
    # Normal human pause
    if human_pause > 0:
        print(f"  └─ Human pause: {human_pause:.1f}s")
        time.sleep(human_pause)
    
    # Report total action time
    total_actual_time = time.time() - movement_start_time
    print(f"  └─ TOTAL ACTION TIME: {total_actual_time:.2f}s (intended: {total_duration:.1f}s)")

def human_click(x, y, description):
    """Click with human-like behavior: movement, slight position randomness, and TDBA timing."""
    global POSITION_VARIANCE
    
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

def validate_position(x, y):
    """Validate that a position is within screen bounds."""
    try:
        screen_width, screen_height = pyautogui.size()
        return 0 <= x < screen_width and 0 <= y < screen_height
    except Exception:
        # If we can't get screen size, assume position is valid
        return True

def customize_step_timing(positions):
    """Allow user to customize timing for specific steps."""
    # Store customized timing for each step
    step_timing_customizations = {}
    
    while True:
        try:
            customize = input("\nDo you want to modify the timing for any specific steps? (y/n): ").strip().lower()
            if customize == 'n' or customize == '':
                break
            elif customize != 'y':
                print("Please enter 'y' for yes or 'n' for no.")
                continue
                
            # Show available steps
            print(f"\nAvailable steps (1-{len(positions)}):")
            for i, (x, y) in enumerate(positions, 1):
                print(f"  Step {i}: ({x}, {y})")
            
            # Get step number to customize
            step_num = 0
            while True:
                try:
                    step_input = input(f"\nEnter step number to customize (1-{len(positions)}): ").strip()
                    step_num = int(step_input)
                    if 1 <= step_num <= len(positions):
                        break
                    else:
                        print(f"Please enter a number between 1 and {len(positions)}.")
                except ValueError:
                    print("Invalid input. Please enter a number.")
                except KeyboardInterrupt:
                    print("\nOperation cancelled by user.")
                    sys.exit(0)
            
            # Get customized timing values using current globals as defaults
            print(f"\nCustomizing timing for Step {step_num}")
            print("Enter new values or press Enter to keep current defaults:")
            
            # Min TDBA
            min_tdba = MIN_TDBA
            while True:
                try:
                    min_tdba_input = input(f"Minimum delay between actions in seconds (default {MIN_TDBA}): ").strip()
                    if min_tdba_input == "":
                        break
                    min_tdba = float(min_tdba_input)
                    if min_tdba >= 0:
                        break
                    else:
                        print("Please enter a non-negative number.")
                except ValueError:
                    print("Invalid input. Please enter a number.")
                except KeyboardInterrupt:
                    print("\nOperation cancelled by user.")
                    sys.exit(0)
            
            # Max TDBA
            max_tdba = MAX_TDBA
            while True:
                try:
                    max_tdba_input = input(f"Maximum delay between actions in seconds (default {MAX_TDBA}): ").strip()
                    if max_tdba_input == "":
                        break
                    max_tdba = float(max_tdba_input)
                    if max_tdba >= min_tdba:
                        break
                    else:
                        print(f"Please enter a number greater than or equal to {min_tdba}.")
                except ValueError:
                    print("Invalid input. Please enter a number.")
                except KeyboardInterrupt:
                    print("\nOperation cancelled by user.")
                    sys.exit(0)
            
            # Mouse move time min
            mouse_move_min = MOUSE_MOVE_TIME_MIN
            while True:
                try:
                    mouse_move_min_input = input(f"Minimum mouse move time in seconds (default {MOUSE_MOVE_TIME_MIN}): ").strip()
                    if mouse_move_min_input == "":
                        break
                    mouse_move_min = float(mouse_move_min_input)
                    if mouse_move_min >= 0:
                        break
                    else:
                        print("Please enter a non-negative number.")
                except ValueError:
                    print("Invalid input. Please enter a number.")
                except KeyboardInterrupt:
                    print("\nOperation cancelled by user.")
                    sys.exit(0)
            
            # Mouse move time max
            mouse_move_max = MOUSE_MOVE_TIME_MAX
            while True:
                try:
                    mouse_move_max_input = input(f"Maximum mouse move time in seconds (default {MOUSE_MOVE_TIME_MAX}): ").strip()
                    if mouse_move_max_input == "":
                        break
                    mouse_move_max = float(mouse_move_max_input)
                    if mouse_move_max >= mouse_move_min:
                        break
                    else:
                        print(f"Please enter a number greater than or equal to {mouse_move_min}.")
                except ValueError:
                    print("Invalid input. Please enter a number.")
                except KeyboardInterrupt:
                    print("\nOperation cancelled by user.")
                    sys.exit(0)
            
            # Human pause min
            human_pause_min = HUMAN_PAUSE_MIN
            while True:
                try:
                    human_pause_min_input = input(f"Minimum human pause time in seconds (default {HUMAN_PAUSE_MIN}): ").strip()
                    if human_pause_min_input == "":
                        break
                    human_pause_min = float(human_pause_min_input)
                    if human_pause_min >= 0:
                        break
                    else:
                        print("Please enter a non-negative number.")
                except ValueError:
                    print("Invalid input. Please enter a number.")
                except KeyboardInterrupt:
                    print("\nOperation cancelled by user.")
                    sys.exit(0)
            
            # Human pause max
            human_pause_max = HUMAN_PAUSE_MAX
            while True:
                try:
                    human_pause_max_input = input(f"Maximum human pause time in seconds (default {HUMAN_PAUSE_MAX}): ").strip()
                    if human_pause_max_input == "":
                        break
                    human_pause_max = float(human_pause_max_input)
                    if human_pause_max >= human_pause_min:
                        break
                    else:
                        print(f"Please enter a number greater than or equal to {human_pause_min}.")
                except ValueError:
                    print("Invalid input. Please enter a number.")
                except KeyboardInterrupt:
                    print("\nOperation cancelled by user.")
                    sys.exit(0)
            
            # Store customization
            step_timing_customizations[step_num - 1] = {
                'MIN_TDBA': min_tdba,
                'MAX_TDBA': max_tdba,
                'MOUSE_MOVE_TIME_MIN': mouse_move_min,
                'MOUSE_MOVE_TIME_MAX': mouse_move_max,
                'HUMAN_PAUSE_MIN': human_pause_min,
                'HUMAN_PAUSE_MAX': human_pause_max
            }
            
            print(f"Timing customized for Step {step_num}")
            
        except KeyboardInterrupt:
            print("\nOperation cancelled by user.")
            sys.exit(0)
        except Exception as e:
            print(f"Error customizing step timing: {e}")
            continue
    
    return step_timing_customizations

def main():
    """Main function to get user input and run the multi-step clicking automation."""
    print("HUMAN CLICK MULTI-STEP AUTOMATOR")
    print("================================")
    print("This script allows you to define multiple clicking steps and then automate them.")
    print("Move your mouse to each position you want to click and press Enter.")
    print("Press Ctrl+C at any time to stop selecting points and start automation.")
    print("")
    
    # Load configuration
    load_configuration()
    
    # Check if required dependencies are available
    try:
        screen_width, screen_height = pyautogui.size()
        print(f"Screen resolution detected: {screen_width}x{screen_height}")
    except Exception as e:
        print(f"Error detecting screen resolution: {e}")
        print("Please ensure pyautogui is properly installed and accessible.")
        sys.exit(1)
    
    # Learn positions for each step
    positions = []
    print("\nYou will now define clicking positions.")
    print("For each position, move your mouse to the desired position and press Enter.")
    print("Press Ctrl+C when you're done selecting positions to start automation.")
    print("")
    
    step_counter = 1
    while True:
        print(f"--- Learning Position {step_counter} ---")
        try:
            input("Move your mouse to the clicking position and press Enter...")
            
            # Get current mouse position
            x, y = pyautogui.position()
            
            # Validate position
            if not validate_position(x, y):
                print(f"Warning: Position ({x}, {y}) may be outside screen bounds.")
                confirm = input("Do you want to continue with this position? (y/n): ").strip().lower()
                if confirm != 'y':
                    print("Skipping this position...")
                    continue
            
            positions.append((x, y))
            print(f"Position {step_counter} recorded: ({x}, {y})")
            step_counter += 1
            print("")
        except KeyboardInterrupt:
            print("\nFinished selecting positions.")
            break
        except Exception as e:
            print(f"Error learning position: {e}")
            print("Skipping this position...")
            continue
    
    # Check if we have any positions to work with
    if not positions:
        print("No valid positions recorded. Exiting...")
        sys.exit(1)
    
    # Allow user to customize timing for specific steps
    step_timing_customizations = customize_step_timing(positions)
    
    # Get number of cycles
    cycles = 0
    while True:
        try:
            cycles = int(input(f"\nHow many times should the sequence of {len(positions)} clicks repeat? "))
            if cycles > 0:
                if cycles > 1000:
                    confirm = input(f"Are you sure you want to repeat {cycles} times? (y/n): ").strip().lower()
                    if confirm != 'y':
                        continue
                break
            else:
                print("Please enter a number greater than 0.")
        except ValueError:
            print("Invalid input. Please enter a whole number.")
        except KeyboardInterrupt:
            print("\nOperation cancelled by user.")
            sys.exit(0)
        except Exception as e:
            print(f"Error reading input: {e}")
            sys.exit(1)
    
    print(f"\nReady to execute {len(positions)} steps for {cycles} cycle(s).")
    print("You have 5 seconds to switch to your target application.")
    print("--------------------------------")
    
    # Countdown
    try:
        for i in range(5, 0, -1):
            print(f"Starting in {i}...", end="\r")
            time.sleep(1)
        print("\nAutomation started...")
    except KeyboardInterrupt:
        print("\nOperation cancelled by user.")
        sys.exit(0)
    
    # Execute the automation cycle
    try:
        for cycle in range(cycles):
            print(f"\n--- Executing Cycle {cycle+1} of {cycles} ---")
            for i, (x, y) in enumerate(positions):
                # Check if user wants to cancel
                if os.path.exists("cancel.txt"):
                    print("Cancel file detected. Stopping automation...")
                    os.remove("cancel.txt")
                    sys.exit(0)
                
                print(f"Executing Step {i+1} of {len(positions)}")
                # Use customized timing if available for this step
                if i in step_timing_customizations:
                    # Store original values
                    orig_min_tdba = MIN_TDBA
                    orig_max_tdba = MAX_TDBA
                    orig_mouse_move_min = MOUSE_MOVE_TIME_MIN
                    orig_mouse_move_max = MOUSE_MOVE_TIME_MAX
                    orig_human_pause_min = HUMAN_PAUSE_MIN
                    orig_human_pause_max = HUMAN_PAUSE_MAX
                    
                    # Apply customized values
                    MIN_TDBA = step_timing_customizations[i]['MIN_TDBA']
                    MAX_TDBA = step_timing_customizations[i]['MAX_TDBA']
                    MOUSE_MOVE_TIME_MIN = step_timing_customizations[i]['MOUSE_MOVE_TIME_MIN']
                    MOUSE_MOVE_TIME_MAX = step_timing_customizations[i]['MOUSE_MOVE_TIME_MAX']
                    HUMAN_PAUSE_MIN = step_timing_customizations[i]['HUMAN_PAUSE_MIN']
                    HUMAN_PAUSE_MAX = step_timing_customizations[i]['HUMAN_PAUSE_MAX']
                    
                    human_click(x, y, f"Step {i+1} (Custom)")
                    
                    # Restore original values
                    MIN_TDBA = orig_min_tdba
                    MAX_TDBA = orig_max_tdba
                    MOUSE_MOVE_TIME_MIN = orig_mouse_move_min
                    MOUSE_MOVE_TIME_MAX = orig_mouse_move_max
                    HUMAN_PAUSE_MIN = orig_human_pause_min
                    HUMAN_PAUSE_MAX = orig_human_pause_max
                else:
                    human_click(x, y, f"Step {i+1}")
                # Add a small delay between steps
                time.sleep(random.uniform(0.5, 1.5))
    except KeyboardInterrupt:
        print("\nOperation cancelled by user.")
        sys.exit(0)
    except Exception as e:
        print(f"Error during automation: {e}")
        sys.exit(1)
    
    print("\n--------------------------------")
    print("Automation finished successfully!")
    print("--------------------------------")

if __name__ == "__main__":
    main()