"""
Complete workflow example demonstrating a real-world automation scenario.

This example shows how to automate a multi-step process with error handling,
retries, and various wait conditions.
"""

import time
from screen_control import (
    ScreenController,
    TemplateLoader,
    Region,
    wait_for_image,
    wait_for_image_to_disappear,
    wait_until_stable,
    ScreenControlConfig,
    TimeoutError,
    ImageNotFoundError,
)
from screen_control.wait import retry_on_failure


class ApplicationAutomator:
    """
    Example automator for a fictional application.
    
    Demonstrates best practices for building robust automation workflows.
    """
    
    def __init__(self, templates_dir="templates"):
        """Initialize the automator."""
        # Configure with reasonable defaults
        self.config = ScreenControlConfig(
            click_delay=0.3,
            type_delay=0.05,
            move_duration=0.2,
            default_timeout=10.0,
            fail_safe=True
        )
        
        self.controller = ScreenController(config=self.config)
        self.loader = TemplateLoader(templates_dir)
        
        # Define screen regions for efficient searching
        self.regions = {
            'header': Region(x=0, y=0, width=1920, height=100),
            'sidebar': Region(x=0, y=100, width=250, height=880),
            'content': Region(x=250, y=100, width=1670, height=880),
            'footer': Region(x=0, y=980, width=1920, height=100),
        }
    
    def launch_application(self):
        """Launch the application and wait for it to be ready."""
        print("Launching application...")
        
        # Click on application icon (could be on desktop or taskbar)
        try:
            app_icon = self.loader.load("icons/app_icon.png")
            self.controller.click_template(app_icon, confidence=0.9)
        except ImageNotFoundError:
            print("Application icon not found on screen")
            raise
        
        # Wait for main window to appear and stabilize
        print("Waiting for application to load...")
        try:
            main_window = self.loader.load("windows/main_window.png")
            wait_until_stable(
                main_window,
                stable_duration=1.0,
                timeout=30,
                position_tolerance=5
            )
            print("Application ready!")
        except TimeoutError:
            print("Application failed to load within timeout")
            raise
    
    def login(self, username, password):
        """
        Perform login operation.
        
        Args:
            username: Username to enter
            password: Password to enter
        """
        print(f"Logging in as {username}...")
        
        # Wait for login dialog
        login_dialog = self.loader.load("dialogs/login.png")
        wait_for_image(login_dialog, timeout=10)
        
        # Enter username
        username_field = self.loader.load("fields/username.png")
        self.controller.click_template(username_field)
        self.controller.type_text(username)
        
        # Tab to password field
        self.controller.press_key("tab")
        self.controller.type_text(password)
        
        # Click login button
        login_button = self.loader.load("buttons/login.png")
        self.controller.click_template(login_button)
        
        # Wait for login dialog to disappear
        print("Waiting for login to complete...")
        wait_for_image_to_disappear(login_dialog, timeout=15)
        
        # Verify we're logged in
        try:
            user_menu = self.loader.load("menu/user_menu.png")
            wait_for_image(user_menu, timeout=5)
            print("Login successful!")
        except TimeoutError:
            print("Login may have failed - user menu not found")
            raise
    
    def navigate_to_section(self, section_name):
        """
        Navigate to a specific section using the sidebar.
        
        Args:
            section_name: Name of the section (e.g., 'dashboard', 'settings')
        """
        print(f"Navigating to {section_name}...")
        
        # Find and click the section button in sidebar
        section_button = self.loader.load(f"sidebar/{section_name}.png")
        
        try:
            result = self.controller.click_template(
                section_button,
                region=self.regions['sidebar'],
                confidence=0.85
            )
            print(f"Clicked {section_name} at {result.center}")
        except ImageNotFoundError:
            print(f"Section button '{section_name}' not found in sidebar")
            raise
        
        # Wait for section to load
        time.sleep(0.5)
    
    def fill_form(self, form_data):
        """
        Fill out a form with given data.
        
        Args:
            form_data: Dictionary mapping field names to values
        """
        print("Filling form...")
        
        for field_name, value in form_data.items():
            print(f"  Setting {field_name} = {value}")
            
            try:
                # Find and click the field
                field_template = self.loader.load(f"fields/{field_name}.png")
                self.controller.click_template(
                    field_template,
                    region=self.regions['content']
                )
                
                # Clear existing content
                self.controller.hotkey("ctrl", "a")
                
                # Enter new value
                self.controller.type_text(str(value))
                
                # Brief pause between fields
                time.sleep(0.2)
            
            except ImageNotFoundError:
                print(f"  Warning: Field '{field_name}' not found, skipping")
    
    def submit_form(self):
        """Submit the current form and wait for confirmation."""
        print("Submitting form...")
        
        # Click submit button
        submit_button = self.loader.load("buttons/submit.png")
        self.controller.click_template(
            submit_button,
            region=self.regions['content']
        )
        
        # Wait for loading indicator to appear
        loading = self.loader.load("icons/loading.png")
        try:
            wait_for_image(loading, timeout=2)
            print("Processing...")
            
            # Wait for loading to disappear
            wait_for_image_to_disappear(loading, timeout=30)
        except TimeoutError:
            # Loading might have been too quick to catch
            pass
        
        # Wait for confirmation message
        print("Waiting for confirmation...")
        confirmation = self.loader.load("messages/success.png")
        wait_for_image(confirmation, timeout=10)
        print("Form submitted successfully!")
    
    def export_data(self, format="csv"):
        """
        Export data in specified format.
        
        Args:
            format: Export format ('csv', 'pdf', 'excel')
        """
        print(f"Exporting data as {format}...")
        
        # Click export button
        export_button = self.loader.load("buttons/export.png")
        self.controller.click_template(export_button)
        
        # Wait for export dialog
        export_dialog = self.loader.load("dialogs/export.png")
        wait_for_image(export_dialog, timeout=5)
        
        # Select format
        format_option = self.loader.load(f"options/{format}.png")
        self.controller.click_template(format_option)
        
        # Confirm export
        confirm_button = self.loader.load("buttons/ok.png")
        self.controller.click_template(confirm_button)
        
        # Wait for export to complete
        wait_for_image_to_disappear(export_dialog, timeout=30)
        print("Export completed!")
    
    def search(self, query):
        """
        Perform a search operation.
        
        Args:
            query: Search query string
            
        Returns:
            Number of results found (if detectable)
        """
        print(f"Searching for '{query}'...")
        
        # Find and click search box
        search_box = self.loader.load("fields/search.png")
        self.controller.click_template(
            search_box,
            region=self.regions['header']
        )
        
        # Clear and enter search query
        self.controller.hotkey("ctrl", "a")
        self.controller.type_text(query)
        self.controller.press_key("enter")
        
        # Wait for results to load
        print("Waiting for search results...")
        results_container = self.loader.load("containers/results.png")
        wait_until_stable(
            results_container,
            stable_duration=1.0,
            timeout=15
        )
        
        print("Search completed!")
    
    def logout(self):
        """Logout from the application."""
        print("Logging out...")
        
        # Click user menu
        user_menu = self.loader.load("menu/user_menu.png")
        self.controller.click_template(user_menu, region=self.regions['header'])
        
        # Click logout option
        logout_option = self.loader.load("menu/logout.png")
        self.controller.click_template(logout_option)
        
        # Confirm logout if needed
        try:
            confirm_button = self.loader.load("buttons/confirm_logout.png")
            wait_for_image(confirm_button, timeout=2)
            self.controller.click_template(confirm_button)
        except TimeoutError:
            # No confirmation needed
            pass
        
        print("Logged out successfully!")


def main():
    """Main workflow example."""
    # Initialize automator
    automator = ApplicationAutomator()
    
    try:
        # Launch and login
        automator.launch_application()
        automator.login("user@example.com", "password123")
        
        # Navigate to data entry section
        automator.navigate_to_section("data_entry")
        
        # Fill and submit a form
        form_data = {
            "name": "John Doe",
            "email": "john@example.com",
            "phone": "555-1234",
            "address": "123 Main St"
        }
        automator.fill_form(form_data)
        automator.submit_form()
        
        # Navigate to reports section
        automator.navigate_to_section("reports")
        
        # Search for something
        automator.search("quarterly results")
        
        # Export data
        automator.export_data(format="csv")
        
        # Logout
        automator.logout()
        
        print("\n✓ Workflow completed successfully!")
    
    except Exception as e:
        print(f"\n✗ Workflow failed: {e}")
        raise


if __name__ == "__main__":
    # Note: This example requires appropriate template images to be present
    # in the templates/ directory. It serves as a blueprint for building
    # real automation workflows.
    
    print("Complete Workflow Example")
    print("=" * 50)
    print("\nThis example demonstrates a complete automation workflow.")
    print("To run it, you need to:")
    print("1. Capture template images for your target application")
    print("2. Organize them in the templates/ directory")
    print("3. Update the template names in the code to match your images")
    print("\nUncomment the line below to run the workflow:")
    
    # main()
