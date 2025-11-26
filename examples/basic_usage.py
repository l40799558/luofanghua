"""
Basic usage examples for the screen control toolkit.
"""

from screen_control import (
    ScreenController,
    TemplateLoader,
    Region,
    wait_for_image,
    find_template,
    ScreenControlConfig,
)


def example_screenshot():
    """Example: Capture screenshots."""
    controller = ScreenController()
    
    # Capture full screen
    screenshot = controller.capture_screenshot()
    print(f"Captured screenshot: {screenshot.shape}")
    
    # Capture specific region
    region = Region(x=100, y=100, width=800, height=600)
    region_screenshot = controller.capture_screenshot(region)
    print(f"Captured region: {region_screenshot.shape}")


def example_mouse_control():
    """Example: Mouse control operations."""
    controller = ScreenController()
    
    # Click at coordinates
    controller.click_at(500, 300)
    
    # Double-click
    controller.double_click_at(500, 300)
    
    # Right-click
    controller.right_click_at(500, 300)
    
    # Drag operation
    controller.drag_to(100, 100, 500, 500)
    
    # Get current mouse position
    x, y = controller.get_mouse_position()
    print(f"Mouse position: ({x}, {y})")


def example_keyboard_control():
    """Example: Keyboard input operations."""
    controller = ScreenController()
    
    # Type text
    controller.type_text("Hello, World!")
    
    # Press specific keys
    controller.press_key("enter")
    controller.press_key("tab", presses=3)
    
    # Use hotkeys
    controller.hotkey("ctrl", "c")  # Copy
    controller.hotkey("ctrl", "v")  # Paste
    controller.hotkey("ctrl", "alt", "delete")


def example_template_matching():
    """Example: Template matching."""
    # Initialize template loader
    loader = TemplateLoader("templates")
    
    # Load a template
    button_template = loader.load("buttons/ok.png")
    
    # Find template on screen
    try:
        result = find_template(button_template, confidence=0.8)
        print(f"Found template at: {result.center}")
        print(f"Confidence: {result.confidence:.2f}")
        
        # Click on the found template
        controller = ScreenController()
        controller.click_at(*result.center)
    
    except Exception as e:
        print(f"Template not found: {e}")


def example_wait_operations():
    """Example: Wait for images to appear."""
    loader = TemplateLoader("templates")
    
    # Wait for an image to appear
    try:
        button = loader.load("buttons/submit.png")
        result = wait_for_image(button, timeout=10, confidence=0.8)
        print(f"Button appeared at: {result.center}")
        
        # Click it
        controller = ScreenController()
        controller.click_at(*result.center)
    
    except Exception as e:
        print(f"Timeout waiting for image: {e}")


def example_region_search():
    """Example: Search within specific regions."""
    loader = TemplateLoader("templates")
    button = loader.load("buttons/ok.png")
    
    # Define search region (e.g., bottom-right quadrant)
    region = Region(x=960, y=540, width=960, height=540)
    
    # Search only within this region
    try:
        result = find_template(button, confidence=0.8, region=region)
        print(f"Found in region at: {result.center}")
    except Exception as e:
        print(f"Not found in region: {e}")


def example_custom_config():
    """Example: Using custom configuration."""
    # Create custom config with faster operations
    config = ScreenControlConfig(
        click_delay=0.05,
        type_delay=0.02,
        move_duration=0.1,
        default_timeout=5.0,
        fail_safe=True
    )
    
    # Use controller with custom config
    controller = ScreenController(config=config)
    controller.click_at(500, 300)
    controller.type_text("Fast typing!")


def example_template_click():
    """Example: Find and click a template in one operation."""
    controller = ScreenController()
    loader = TemplateLoader("templates")
    
    # Load template
    ok_button = loader.load("buttons/ok.png")
    
    # Find and click in one operation
    try:
        result = controller.click_template(
            ok_button,
            confidence=0.8,
            offset=(0, 0)  # Click at center
        )
        print(f"Clicked button at: {result.center}")
    except Exception as e:
        print(f"Could not find/click button: {e}")


def example_scroll():
    """Example: Scrolling operations."""
    controller = ScreenController()
    
    # Scroll up
    controller.scroll(5)
    
    # Scroll down
    controller.scroll(-5)
    
    # Scroll at specific location
    controller.scroll(3, x=500, y=500)


if __name__ == "__main__":
    print("Screen Control Toolkit - Basic Usage Examples")
    print("=" * 50)
    
    # Uncomment the examples you want to run:
    # example_screenshot()
    # example_mouse_control()
    # example_keyboard_control()
    # example_template_matching()
    # example_wait_operations()
    # example_region_search()
    # example_custom_config()
    # example_template_click()
    # example_scroll()
    
    print("\nExamples completed!")
