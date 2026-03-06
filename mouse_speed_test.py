import pyautogui
import time
import math

# Temporarily disable PyAutoGUI safety pause for testing
pyautogui.PAUSE = 0

def quick_speed_test():
    """Quick standalone test to diagnose mouse movement speed."""
    print("=== MOUSE SPEED DIAGNOSTIC ===")
    print("This will test if PyAutoGUI is moving the mouse at the speeds we request")
    
    # Get starting position
    start_x, start_y = pyautogui.position()
    print(f"Starting position: ({start_x}, {start_y})")
    
    # Test movement to a point 300 pixels away
    target_x = start_x + 300
    target_y = start_y + 100
    distance = math.sqrt(300**2 + 100**2)  # ~316 pixels
    
    print(f"\nTesting movement to ({target_x}, {target_y})")
    print(f"Distance: {distance:.0f} pixels")
    
    # Test different speeds
    test_cases = [
        (0.2, "Very Fast"),
        (0.5, "Fast"), 
        (1.0, "Medium"),
        (2.0, "Slow")
    ]
    
    for duration, description in test_cases:
        expected_speed = distance / duration
        print(f"\n--- {description} Test: {duration}s ({expected_speed:.0f}px/s) ---")
        
        # Move to target
        start_time = time.time()
        pyautogui.moveTo(target_x, target_y, duration=duration)
        actual_time = time.time() - start_time
        actual_speed = distance / actual_time
        
        print(f"Expected: {duration:.1f}s at {expected_speed:.0f}px/s")
        print(f"Actual:   {actual_time:.1f}s at {actual_speed:.0f}px/s")
        
        if abs(actual_time - duration) > 0.1:
            print("⚠️  WARNING: Significant timing difference detected!")
        else:
            print("✅ Timing looks good")
        
        # Move back to start
        time.sleep(0.3)
        pyautogui.moveTo(start_x, start_y, duration=0.2)
        time.sleep(0.3)
    
    print(f"\n=== TEST COMPLETE ===")
    print("If you see large timing differences, there may be:")
    print("1. System mouse acceleration interfering")
    print("2. Other software affecting mouse movement")
    print("3. PyAutoGUI version issues")
    print("4. Windows mouse settings interfering")

def system_info():
    """Display system information that might affect mouse movement."""
    print("\n=== SYSTEM INFO ===")
    try:
        version = getattr(pyautogui, '__version__', 'Unknown')
        print(f"PyAutoGUI Version: {version}")
    except:
        print("PyAutoGUI Version: Unknown")
    print(f"Screen Size: {pyautogui.size()}")
    print(f"Current PAUSE setting: {pyautogui.PAUSE}")
    print(f"FAILSAFE setting: {pyautogui.FAILSAFE}")

if __name__ == "__main__":
    print("STANDALONE MOUSE SPEED DIAGNOSTIC")
    print("==================================")
    
    system_info()
    
    print("\nThis test will move your mouse around to check timing.")
    print("Make sure your mouse is not over any important buttons!")
    input("\nPress Enter to start test...")
    
    quick_speed_test()
    
    print("\nIf the timing looks wrong, try:")
    print("1. Disable mouse acceleration in Windows")
    print("2. Close other automation software")
    print("3. Update PyAutoGUI: pip install --upgrade pyautogui")
    
    input("\nPress Enter to exit...") 