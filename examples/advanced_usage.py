"""
Advanced usage examples for the screen control toolkit.
"""

import time
from screen_control import (
    ScreenController,
    TemplateLoader,
    Region,
    wait_for_image,
    wait_for_image_to_disappear,
    wait_until_stable,
    find_all_templates,
    MockImageProvider,
)
from screen_control.wait import retry_on_failure, wait_for_condition


def example_wait_for_disappear():
    """Example: Wait for an element to disappear."""
    loader = TemplateLoader("templates")
    loading_spinner = loader.load("icons/loading.png")
    
    print("Waiting for loading spinner to disappear...")
    try:
        wait_for_image_to_disappear(loading_spinner, timeout=30)
        print("Loading complete!")
    except Exception as e:
        print(f"Timeout: {e}")


def example_wait_stable():
    """Example: Wait for an element to stabilize (useful for animations)."""
    loader = TemplateLoader("templates")
    dialog = loader.load("dialogs/confirmation.png")
    
    print("Waiting for dialog to appear and stabilize...")
    try:
        result = wait_until_stable(
            dialog,
            stable_duration=1.0,  # Must be stable for 1 second
            timeout=10,
            position_tolerance=5  # Max 5 pixels movement
        )
        print(f"Dialog stable at: {result.center}")
    except Exception as e:
        print(f"Error: {e}")


def example_find_all():
    """Example: Find all occurrences of a template."""
    loader = TemplateLoader("templates")
    icon = loader.load("icons/item.png")
    
    # Find all occurrences
    matches = find_all_templates(
        icon,
        confidence=0.8,
        max_matches=10
    )
    
    print(f"Found {len(matches)} occurrences")
    for i, match in enumerate(matches):
        print(f"  {i + 1}. Position: {match.center}, Confidence: {match.confidence:.2f}")


def example_retry_logic():
    """Example: Using retry logic for unreliable operations."""
    controller = ScreenController()
    
    def click_flaky_button():
        """Simulate a flaky operation."""
        # This might fail sometimes
        controller.click_at(500, 300)
        # Verify success somehow...
        return True
    
    try:
        result = retry_on_failure(
            click_flaky_button,
            max_attempts=3,
            retry_delay=1.0
        )
        print("Operation succeeded!")
    except Exception as e:
        print(f"All attempts failed: {e}")


def example_custom_wait_condition():
    """Example: Wait for a custom condition."""
    controller = ScreenController()
    
    def mouse_in_corner():
        """Check if mouse is in top-left corner."""
        x, y = controller.get_mouse_position()
        return x < 100 and y < 100
    
    print("Move mouse to top-left corner...")
    try:
        wait_for_condition(
            mouse_in_corner,
            timeout=10,
            check_interval=0.5,
            error_message="Mouse did not reach corner"
        )
        print("Mouse in corner!")
    except Exception as e:
        print(f"Timeout: {e}")


def example_complex_workflow():
    """Example: Complex multi-step workflow."""
    controller = ScreenController()
    loader = TemplateLoader("templates")
    
    try:
        # Step 1: Wait for application to be ready
        print("Step 1: Waiting for application...")
        app_icon = loader.load("icons/app_ready.png")
        wait_for_image(app_icon, timeout=30)
        
        # Step 2: Click on menu button
        print("Step 2: Opening menu...")
        menu_button = loader.load("buttons/menu.png")
        controller.click_template(menu_button)
        
        # Step 3: Wait for menu to appear and stabilize
        print("Step 3: Waiting for menu...")
        menu_panel = loader.load("panels/menu.png")
        wait_until_stable(menu_panel, stable_duration=0.5)
        
        # Step 4: Click on settings option
        print("Step 4: Opening settings...")
        settings_option = loader.load("menu/settings.png")
        controller.click_template(settings_option)
        
        # Step 5: Wait for settings dialog
        print("Step 5: Waiting for settings dialog...")
        settings_dialog = loader.load("dialogs/settings.png")
        wait_for_image(settings_dialog, timeout=5)
        
        # Step 6: Interact with settings
        print("Step 6: Configuring settings...")
        controller.click_at(500, 400)
        controller.type_text("My Configuration")
        
        # Step 7: Save and close
        print("Step 7: Saving...")
        save_button = loader.load("buttons/save.png")
        controller.click_template(save_button)
        
        # Step 8: Wait for dialog to close
        print("Step 8: Waiting for dialog to close...")
        wait_for_image_to_disappear(settings_dialog, timeout=5)
        
        print("Workflow completed successfully!")
    
    except Exception as e:
        print(f"Workflow failed: {e}")


def example_region_workflow():
    """Example: Using regions for efficient searching."""
    controller = ScreenController()
    loader = TemplateLoader("templates")
    
    # Define regions of interest
    header_region = Region(x=0, y=0, width=1920, height=100)
    content_region = Region(x=0, y=100, width=1920, height=880)
    footer_region = Region(x=0, y=980, width=1920, height=100)
    
    # Search in specific regions
    try:
        # Look for title in header
        title = loader.load("text/title.png")
        title_match = find_template(title, region=header_region)
        print(f"Title found in header: {title_match.center}")
        
        # Look for content in main area
        content = loader.load("text/content.png")
        content_match = find_template(content, region=content_region)
        print(f"Content found: {content_match.center}")
        
        # Look for status in footer
        status = loader.load("text/status.png")
        status_match = find_template(status, region=footer_region)
        print(f"Status found in footer: {status_match.center}")
    
    except Exception as e:
        print(f"Error: {e}")


def example_testable_code():
    """Example: Writing testable code with dependency injection."""
    from screen_control.image_provider import MockImageProvider
    import numpy as np
    
    # Create a mock image for testing
    mock_image = np.zeros((1080, 1920, 3), dtype=np.uint8)
    mock_provider = MockImageProvider(mock_image)
    
    # Use mock provider for testing
    controller = ScreenController(image_provider=mock_provider)
    screenshot = controller.capture_screenshot()
    
    print(f"Mock screenshot shape: {screenshot.shape}")
    print("This approach allows unit testing without requiring a real screen!")


def example_template_organization():
    """Example: Organizing templates in subdirectories."""
    loader = TemplateLoader("templates")
    
    # List all available templates
    all_templates = loader.list_templates()
    print("All templates:")
    for template in all_templates:
        print(f"  - {template}")
    
    # List templates in specific subdirectory
    button_templates = loader.list_templates("buttons")
    print("\nButton templates:")
    for template in button_templates:
        print(f"  - {template}")
    
    # Preload commonly used templates
    common_templates = [
        "buttons/ok.png",
        "buttons/cancel.png",
        "icons/loading.png"
    ]
    loader.preload(common_templates)
    print("\nPreloaded common templates for faster access")


if __name__ == "__main__":
    print("Screen Control Toolkit - Advanced Usage Examples")
    print("=" * 50)
    
    # Uncomment the examples you want to run:
    # example_wait_for_disappear()
    # example_wait_stable()
    # example_find_all()
    # example_retry_logic()
    # example_custom_wait_condition()
    # example_complex_workflow()
    # example_region_workflow()
    # example_testable_code()
    # example_template_organization()
    
    print("\nExamples completed!")
