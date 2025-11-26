"""
Authentication module for MHXY Bot.

Handles game login, session management, and authentication-related tasks
using the screen control toolkit for automation.
"""

import time
import subprocess
import os
from typing import Optional, Tuple, TYPE_CHECKING
from pathlib import Path

from .logger import get_logger
from .config import settings

logger = get_logger(__name__)

# Check if we're in a headless environment
HEADLESS_MODE = os.environ.get('DISPLAY') is None and os.name != 'nt'

# Conditional imports for type checking
if TYPE_CHECKING or not HEADLESS_MODE:
    from screen_control import ScreenController, TemplateLoader
    from screen_control.wait import wait_for_image, wait_for_image_to_disappear
    from screen_control.exceptions import TimeoutError, ImageNotFoundError


class LoginResult:
    """Result of a login attempt."""
    
    def __init__(self, success: bool, message: str = "", attempt_count: int = 0):
        self.success = success
        self.message = message
        self.attempt_count = attempt_count
        self.timestamp = time.time()


class AuthManager:
    """Manages authentication and login operations using screen automation."""
    
    def __init__(self):
        self.is_authenticated = False
        self.username = settings.USERNAME
        self.password = settings.PASSWORD
        
        # Initialize screen control components only if not in headless mode
        if HEADLESS_MODE:
            logger.warning("Running in headless mode - screen automation disabled")
            self.controller = None
            self.template_loader = None
            self.username_field = None
            self.password_field = None
            self.login_button = None
            self.main_hud = None
            self.character_select = None
            self.error_dialog = None
            self.captcha_dialog = None
        else:
            # Import here to avoid import issues in headless mode
            from screen_control import ScreenController, TemplateLoader
            self.controller = ScreenController()
            self.template_loader = TemplateLoader(str(settings.TEMPLATES_DIR))
            # Load login templates
            self._load_templates()
        
        logger.info("AuthManager initialized")
    
    def _load_templates(self):
        """Load required template images for login process."""
        if HEADLESS_MODE:
            return
            
        try:
            # Import here to avoid import issues in headless mode
            from screen_control import TemplateLoader
            
            # Login screen elements
            self.username_field = self.template_loader.load("login/username_field.png")
            self.password_field = self.template_loader.load("login/password_field.png")
            self.login_button = self.template_loader.load("login/login_button.png")
            
            # Success indicators
            self.main_hud = self.template_loader.load("game/main_hud.png")
            self.character_select = self.template_loader.load("login/character_select.png")
            
            # Error states
            self.error_dialog = self.template_loader.load("login/error_dialog.png")
            self.captcha_dialog = self.template_loader.load("login/captcha_dialog.png")
            
            logger.info("Login templates loaded successfully")
            
        except Exception as e:
            logger.warning(f"Failed to load some templates: {e}")
            # Set templates to None for graceful degradation
            self.username_field = None
            self.password_field = None
            self.login_button = None
            self.main_hud = None
            self.character_select = None
            self.error_dialog = None
            self.captcha_dialog = None
    
    def launch_game(self) -> bool:
        """
        Launch the game based on configuration.
        
        Returns:
            True if launch successful, False otherwise
        """
        try:
            if settings.GAME_TYPE == "web":
                return self._launch_web_game()
            elif settings.GAME_TYPE == "client":
                return self._launch_client_game()
            else:
                logger.error(f"Unsupported game type: {settings.GAME_TYPE}")
                return False
                
        except Exception as e:
            logger.error(f"Failed to launch game: {e}")
            return False
    
    def _launch_web_game(self) -> bool:
        """Launch web-based game."""
        if not settings.GAME_URL:
            logger.error("GAME_URL not configured for web game")
            return False
        
        logger.info(f"Launching web game at: {settings.GAME_URL}")
        
        try:
            # Open browser with game URL
            import webbrowser
            webbrowser.open(settings.GAME_URL)
            
            # Wait for page to load
            time.sleep(settings.SCREENSHOT_DELAY * 3)
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to launch web game: {e}")
            return False
    
    def _launch_client_game(self) -> bool:
        """Launch client-based game."""
        if not settings.GAME_EXECUTABLE:
            logger.error("GAME_EXECUTABLE not configured for client game")
            return False
        
        executable_path = Path(settings.GAME_EXECUTABLE)
        if not executable_path.exists():
            logger.error(f"Game executable not found: {executable_path}")
            return False
        
        logger.info(f"Launching client game: {executable_path}")
        
        try:
            # Launch game executable
            subprocess.Popen([str(executable_path)])
            
            # Wait for game to start
            time.sleep(settings.SCREENSHOT_DELAY * 5)
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to launch client game: {e}")
            return False
    
    def focus_game_window(self) -> bool:
        """
        Find and focus the game window.
        
        Returns:
            True if successful, False otherwise
        """
        try:
            logger.info(f"Looking for game window: {settings.GAME_WINDOW_TITLE}")
            
            # Try to find and activate window
            import pygetwindow as gw
            
            windows = gw.getWindowsWithTitle(settings.GAME_WINDOW_TITLE)
            if not windows:
                logger.warning(f"Game window '{settings.GAME_WINDOW_TITLE}' not found")
                return False
            
            game_window = windows[0]
            
            # Restore if minimized
            if game_window.isMinimized:
                game_window.restore()
            
            # Activate window
            game_window.activate()
            
            # Wait for window to focus
            time.sleep(settings.ACTION_DELAY)
            
            logger.info("Game window focused successfully")
            return True
            
        except ImportError:
            logger.warning("pygetwindow not available, trying alternative method")
            return self._focus_window_alternative()
            
        except Exception as e:
            logger.error(f"Failed to focus game window: {e}")
            return False
    
    def _focus_window_alternative(self) -> bool:
        """Alternative method to focus window using system commands."""
        try:
            import platform
            
            system = platform.system().lower()
            
            if system == "windows":
                # Use Windows-specific approach
                import ctypes
                import win32gui
                
                hwnd = win32gui.FindWindow(None, settings.GAME_WINDOW_TITLE)
                if hwnd:
                    win32gui.ShowWindow(hwnd, 5)  # SW_SHOW
                    win32gui.SetForegroundWindow(hwnd)
                    return True
                    
            elif system == "darwin":  # macOS
                # Use AppleScript to focus window
                script = f'''
                tell application "System Events"
                    set frontmost of first process whose name contains "{settings.GAME_WINDOW_TITLE}" to true
                end tell
                '''
                subprocess.run(["osascript", "-e", script], check=True)
                return True
                
            elif system == "linux":
                # Use wmctrl on Linux
                subprocess.run(["wmctrl", "-a", settings.GAME_WINDOW_TITLE], check=True)
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"Alternative window focus failed: {e}")
            return False
    
    def detect_login_state(self) -> str:
        """
        Detect current login state by scanning for known screen elements.
        
        Returns:
            Current state: "login_screen", "character_select", "in_game", "error", "unknown"
        """
        if HEADLESS_MODE:
            return "unknown"
            
        try:
            # Import here to avoid import issues in headless mode
            from screen_control.wait import wait_for_image
            from screen_control.exceptions import TimeoutError
            
            # Check for error dialogs first
            if self.error_dialog:
                try:
                    wait_for_image(self.error_dialog, timeout=2)
                    return "error"
                except TimeoutError:
                    pass
            
            # Check for captcha
            if self.captcha_dialog:
                try:
                    wait_for_image(self.captcha_dialog, timeout=2)
                    return "captcha"
                except TimeoutError:
                    pass
            
            # Check for main HUD (in-game)
            if self.main_hud:
                try:
                    wait_for_image(self.main_hud, timeout=2)
                    return "in_game"
                except TimeoutError:
                    pass
            
            # Check for character select
            if self.character_select:
                try:
                    wait_for_image(self.character_select, timeout=2)
                    return "character_select"
                except TimeoutError:
                    pass
            
            # Check for login screen elements
            if self.username_field and self.password_field:
                try:
                    wait_for_image(self.username_field, timeout=2)
                    return "login_screen"
                except TimeoutError:
                    pass
            
            return "unknown"
            
        except Exception as e:
            logger.error(f"Error detecting login state: {e}")
            return "unknown"
    
    def input_credentials(self) -> bool:
        """
        Input username and password into login fields.
        
        Returns:
            True if successful, False otherwise
        """
        try:
            logger.info("Inputting credentials")
            
            # Find and click username field
            if self.username_field:
                result = self.controller.click_template(
                    self.username_field, 
                    confidence=settings.CONFIDENCE_THRESHOLD
                )
                if not result:
                    logger.error("Username field not found")
                    return False
                
                # Clear field and type username
                self.controller.hotkey('ctrl', 'a')
                time.sleep(0.1)
                self.controller.type_text(self.username)
                time.sleep(settings.ACTION_DELAY)
            
            # Find and click password field
            if self.password_field:
                result = self.controller.click_template(
                    self.password_field,
                    confidence=settings.CONFIDENCE_THRESHOLD
                )
                if not result:
                    logger.error("Password field not found")
                    return False
                
                # Clear field and type password
                self.controller.hotkey('ctrl', 'a')
                time.sleep(0.1)
                self.controller.type_text(self.password)
                time.sleep(settings.ACTION_DELAY)
            
            logger.info("Credentials input successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to input credentials: {e}")
            return False
    
    def click_login_button(self) -> bool:
        """
        Click the login button to submit credentials.
        
        Returns:
            True if successful, False otherwise
        """
        try:
            logger.info("Clicking login button")
            
            if not self.login_button:
                logger.error("Login button template not loaded")
                return False
            
            result = self.controller.click_template(
                self.login_button,
                confidence=settings.CONFIDENCE_THRESHOLD
            )
            
            if result:
                logger.info("Login button clicked successfully")
                return True
            else:
                logger.error("Login button not found")
                return False
                
        except Exception as e:
            logger.error(f"Failed to click login button: {e}")
            return False
    
    def verify_login_success(self) -> bool:
        """
        Verify that login was successful by checking for game HUD.
        
        Returns:
            True if login successful, False otherwise
        """
        if HEADLESS_MODE:
            return False
            
        try:
            logger.info("Verifying login success")
            
            # Import here to avoid import issues in headless mode
            from screen_control.wait import wait_for_image, wait_for_image_to_disappear
            from screen_control.exceptions import TimeoutError
            
            # Wait for main HUD to appear
            if self.main_hud:
                result = wait_for_image(
                    self.main_hud,
                    timeout=settings.LOGIN_TIMEOUT
                )
                
                if result:
                    logger.info("Login verification successful - main HUD detected")
                    return True
                else:
                    logger.warning("Login verification failed - main HUD not detected")
                    return False
            else:
                # Fallback: wait for login screen to disappear
                if self.username_field:
                    try:
                        wait_for_image_to_disappear(
                            self.username_field,
                            timeout=settings.LOGIN_TIMEOUT
                        )
                        logger.info("Login screen disappeared, assuming success")
                        return True
                    except TimeoutError:
                        logger.warning("Login screen still visible")
                        return False
                
                return False
                
        except Exception as e:
            logger.error(f"Error verifying login: {e}")
            return False
    
    def login(self) -> LoginResult:
        """
        Perform complete login operation with retry logic.
        
        Returns:
            LoginResult with success status and details
        """
        if HEADLESS_MODE:
            return LoginResult(
                success=False,
                message="Cannot perform login in headless mode - no display available"
            )
        
        if not self.username or not self.password:
            return LoginResult(
                success=False,
                message="Username or password not configured"
            )
        
        logger.info("Starting login process")
        
        for attempt in range(1, settings.MAX_RETRIES + 1):
            logger.info(f"Login attempt {attempt}/{settings.MAX_RETRIES}")
            
            try:
                # Launch game if not already running
                if attempt == 1:
                    if not self.launch_game():
                        return LoginResult(
                            success=False,
                            message="Failed to launch game",
                            attempt_count=attempt
                        )
                
                # Focus game window
                if not self.focus_game_window():
                    logger.warning("Could not focus game window, continuing anyway")
                
                # Detect current state
                state = self.detect_login_state()
                logger.info(f"Current login state: {state}")
                
                # Handle different states
                if state == "in_game":
                    logger.info("Already logged in")
                    self.is_authenticated = True
                    return LoginResult(
                        success=True,
                        message="Already logged in",
                        attempt_count=attempt
                    )
                
                elif state == "error":
                    logger.error("Error dialog detected, cannot proceed")
                    return LoginResult(
                        success=False,
                        message="Error dialog detected",
                        attempt_count=attempt
                    )
                
                elif state == "captcha":
                    logger.error("Captcha detected, manual intervention required")
                    return LoginResult(
                        success=False,
                        message="Captcha detected - manual intervention required",
                        attempt_count=attempt
                    )
                
                elif state == "character_select":
                    logger.info("Character select screen detected, selecting character")
                    # TODO: Implement character selection logic
                    # For now, assume first character
                    self.controller.click_at(settings.SCREEN_WIDTH // 2, settings.SCREEN_HEIGHT // 2)
                    time.sleep(settings.ACTION_DELAY)
                
                # Perform login steps if on login screen
                if state in ["login_screen", "character_select", "unknown"]:
                    if not self.input_credentials():
                        logger.error("Failed to input credentials")
                        if attempt < settings.MAX_RETRIES:
                            time.sleep(settings.RETRY_DELAY)
                            continue
                        return LoginResult(
                            success=False,
                            message="Failed to input credentials",
                            attempt_count=attempt
                        )
                    
                    if not self.click_login_button():
                        logger.error("Failed to click login button")
                        if attempt < settings.MAX_RETRIES:
                            time.sleep(settings.RETRY_DELAY)
                            continue
                        return LoginResult(
                            success=False,
                            message="Failed to click login button",
                            attempt_count=attempt
                        )
                
                # Verify login success
                if self.verify_login_success():
                    self.is_authenticated = True
                    return LoginResult(
                        success=True,
                        message="Login successful",
                        attempt_count=attempt
                    )
                
                # If we get here, login failed
                logger.warning(f"Login attempt {attempt} failed")
                if attempt < settings.MAX_RETRIES:
                    time.sleep(settings.RETRY_DELAY)
                
            except Exception as e:
                logger.error(f"Error during login attempt {attempt}: {e}")
                if attempt < settings.MAX_RETRIES:
                    time.sleep(settings.RETRY_DELAY)
        
        # All attempts failed
        return LoginResult(
            success=False,
            message=f"Login failed after {settings.MAX_RETRIES} attempts",
            attempt_count=settings.MAX_RETRIES
        )
    
    def logout(self) -> bool:
        """
        Perform logout operation.
        
        Returns:
            True if logout successful, False otherwise
        """
        logger.info("Logout operation started")
        logger.warning("Logout implementation pending")
        return False
    
    def check_session(self) -> bool:
        """
        Check if current session is still valid.
        
        Returns:
            True if session is valid, False otherwise
        """
        logger.debug("Checking session validity")
        
        # Detect current state
        state = self.detect_login_state()
        
        if state == "in_game":
            return self.is_authenticated
        else:
            self.is_authenticated = False
            return False
    
    def refresh_session(self) -> bool:
        """
        Refresh the current session.
        
        Returns:
            True if refresh successful, False otherwise
        """
        logger.info("Refreshing session")
        logger.warning("Session refresh implementation pending")
        return False


# Global auth manager instance
auth_manager = AuthManager()


def login() -> LoginResult:
    """
    Convenience function to perform login.
    
    Returns:
        LoginResult with success status and details
    """
    return auth_manager.login()


def logout() -> bool:
    """
    Convenience function to perform logout.
    
    Returns:
        True if logout successful, False otherwise
    """
    return auth_manager.logout()


def check_session() -> bool:
    """
    Convenience function to check session validity.
    
    Returns:
        True if session is valid, False otherwise
    """
    return auth_manager.check_session()