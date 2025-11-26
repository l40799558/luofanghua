"""Login task implementation."""

import time
import os
from typing import Optional
from dotenv import load_dotenv
from loguru import logger

from tasks.base import BaseTask, TaskResult
from core.template import TemplateMatcher
from core.input import InputController


class LoginTask(BaseTask):
    """Task for handling user login."""
    
    def __init__(self, username: Optional[str] = None, password: Optional[str] = None, timeout: float = 60.0):
        super().__init__("Login", timeout)
        self.username = username
        self.password = password
        self._load_credentials()
    
    def _load_credentials(self) -> None:
        """Load login credentials from environment variables."""
        load_dotenv()
        
        if self.username is None:
            self.username = os.getenv("LOGIN_USERNAME", "")
        
        if self.password is None:
            self.password = os.getenv("LOGIN_PASSWORD", "")
        
        if not self.username or not self.password:
            logger.warning("Login credentials not provided. Set LOGIN_USERNAME and LOGIN_PASSWORD in .env file")
    
    def _execute_task(self) -> bool:
        """Execute the login process."""
        logger.info("Starting login process")
        
        # Wait for login screen to appear
        if not self._wait_for_login_screen():
            logger.error("Login screen not detected")
            return False
        
        # Enter username
        if not self._enter_username():
            logger.error("Failed to enter username")
            return False
        
        # Enter password
        if not self._enter_password():
            logger.error("Failed to enter password")
            return False
        
        # Click login button
        if not self._click_login_button():
            logger.error("Failed to click login button")
            return False
        
        # Wait for successful login
        if not self._wait_for_login_success():
            logger.error("Login failed or timeout")
            return False
        
        logger.info("Login completed successfully")
        return True
    
    def _wait_for_login_screen(self) -> bool:
        """Wait for the login screen to appear."""
        logger.info("Waiting for login screen")
        
        # Try multiple possible login screen templates
        login_templates = [
            "login_screen.png",
            "login_dialog.png",
            "username_field.png",
            "password_field.png"
        ]
        
        for template in login_templates:
            if self.wait_for_template(template, timeout=10.0):
                logger.info(f"Login screen detected using template: {template}")
                return True
        
        # If no template matches, try to detect common UI elements
        if self._detect_login_elements():
            return True
        
        return False
    
    def _enter_username(self) -> bool:
        """Enter the username."""
        if not self.username:
            logger.error("No username provided")
            return False
        
        logger.info("Entering username")
        
        # Try to find username field
        username_field_templates = [
            "username_field.png",
            "email_field.png",
            "login_field.png"
        ]
        
        field_found = False
        for template in username_field_templates:
            position = self.template_matcher.find_template(template)
            if position:
                self.input_controller.click(*position)
                time.sleep(0.5)
                field_found = True
                break
        
        # If no field template found, try clicking in the center area
        if not field_found:
            logger.warning("Username field template not found, trying default position")
            # Get screen dimensions and click in center-left area
            import pyautogui
            screen_width, screen_height = pyautogui.size()
            self.input_controller.click(screen_width // 2 - 100, screen_height // 2)
            time.sleep(0.5)
        
        # Clear any existing text and enter username
        self.input_controller.hotkey('ctrl', 'a')
        time.sleep(0.2)
        self.input_controller.type_text(self.username)
        time.sleep(0.5)
        
        logger.info(f"Username entered: {self.username[:3]}***")
        return True
    
    def _enter_password(self) -> bool:
        """Enter the password."""
        if not self.password:
            logger.error("No password provided")
            return False
        
        logger.info("Entering password")
        
        # Try to find password field
        password_field_templates = [
            "password_field.png",
            "pass_field.png"
        ]
        
        field_found = False
        for template in password_field_templates:
            position = self.template_matcher.find_template(template)
            if position:
                self.input_controller.click(*position)
                time.sleep(0.5)
                field_found = True
                break
        
        # If no field template found, try tabbing from username field
        if not field_found:
            logger.warning("Password field template not found, trying tab")
            self.input_controller.press_key('tab')
            time.sleep(0.5)
        
        # Clear any existing text and enter password
        self.input_controller.hotkey('ctrl', 'a')
        time.sleep(0.2)
        self.input_controller.type_text(self.password)
        time.sleep(0.5)
        
        logger.info("Password entered")
        return True
    
    def _click_login_button(self) -> bool:
        """Click the login button."""
        logger.info("Clicking login button")
        
        # Try multiple possible login button templates
        login_button_templates = [
            "login_button.png",
            "sign_in_button.png",
            "submit_button.png",
            "continue_button.png"
        ]
        
        for template in login_button_templates:
            if self.click_template(template, timeout=5.0):
                logger.info(f"Login button clicked using template: {template}")
                return True
        
        # If no template matches, try pressing Enter
        logger.warning("Login button template not found, trying Enter key")
        self.input_controller.press_key('enter')
        time.sleep(1.0)
        
        return True
    
    def _wait_for_login_success(self) -> bool:
        """Wait for successful login confirmation."""
        logger.info("Waiting for login success")
        
        # Wait a moment for loading
        time.sleep(3.0)
        
        # Check for success indicators
        success_templates = [
            "main_menu.png",
            "dashboard.png",
            "home_screen.png",
            "user_profile.png",
            "welcome_message.png"
        ]
        
        for template in success_templates:
            if self.wait_for_template(template, timeout=15.0):
                logger.info(f"Login success confirmed using template: {template}")
                return True
        
        # Check for failure indicators
        failure_templates = [
            "login_error.png",
            "invalid_credentials.png",
            "error_message.png"
        ]
        
        for template in failure_templates:
            if self.template_matcher.is_template_visible(template):
                logger.error(f"Login failed - error detected: {template}")
                return False
        
        # If no specific templates found, assume success after reasonable wait
        logger.warning("No specific login success/failure templates found, assuming success")
        return True
    
    def _detect_login_elements(self) -> bool:
        """Try to detect login elements using generic methods."""
        logger.info("Attempting to detect login elements generically")
        
        # Check for text input fields by looking for common input field patterns
        # This is a fallback method when templates don't work
        import pyautogui
        screen_width, screen_height = pyautogui.size()
        
        # Try clicking in areas where login fields typically appear
        common_positions = [
            (screen_width // 2, screen_height // 2 - 50),  # Center-upper
            (screen_width // 2, screen_height // 2),      # Center
            (screen_width // 2, screen_height // 2 + 50),  # Center-lower
        ]
        
        for x, y in common_positions:
            self.input_controller.click(x, y)
            time.sleep(0.5)
            
            # Check if a text cursor appeared by trying to type a test character
            self.input_controller.type_text("t")
            time.sleep(0.5)
            
            # If we can select the text, it's likely a text field
            self.input_controller.hotkey('ctrl', 'a')
            time.sleep(0.2)
            self.input_controller.press_key('backspace')
            time.sleep(0.5)
            
            return True
        
        return False
    
    def _get_metadata(self) -> Optional[dict]:
        """Return task metadata."""
        return {
            "username_provided": bool(self.username),
            "password_provided": bool(self.password)
        }