"""Input handling utilities for mouse and keyboard automation."""

import pyautogui
import random
import time
from typing import Tuple, Optional
from loguru import logger


class InputController:
    """Handles mouse and keyboard input with human-like behavior."""
    
    def __init__(self, min_delay: float = 0.5, max_delay: float = 2.0):
        self.min_delay = min_delay
        self.max_delay = max_delay
        pyautogui.FAILSAFE = True  # Move mouse to corner to abort
        
    def _random_delay(self) -> None:
        """Add a random delay to simulate human behavior."""
        delay = random.uniform(self.min_delay, self.max_delay)
        time.sleep(delay)
    
    def move_to(self, x: int, y: int, duration: Optional[float] = None) -> None:
        """
        Move mouse to specified coordinates with human-like movement.
        
        Args:
            x: Target x coordinate
            y: Target y coordinate
            duration: Movement duration in seconds (random if None)
        """
        if duration is None:
            duration = random.uniform(0.3, 1.0)
            
        try:
            pyautogui.moveTo(x, y, duration=duration, tween=pyautogui.easeInOutQuad)
            logger.debug(f"Moved mouse to ({x}, {y})")
        except Exception as e:
            logger.error(f"Error moving mouse to ({x}, {y}): {e}")
    
    def click(self, x: int, y: int, button: str = "left", clicks: int = 1) -> None:
        """
        Click at specified coordinates.
        
        Args:
            x: X coordinate
            y: Y coordinate
            button: Mouse button ('left', 'right', 'middle')
            clicks: Number of clicks
        """
        try:
            self.move_to(x, y)
            self._random_delay()
            pyautogui.click(button=button, clicks=clicks)
            logger.debug(f"Clicked {button} button {clicks} time(s) at ({x}, {y})")
        except Exception as e:
            logger.error(f"Error clicking at ({x}, {y}): {e}")
    
    def double_click(self, x: int, y: int) -> None:
        """Double click at specified coordinates."""
        self.click(x, y, clicks=2)
    
    def right_click(self, x: int, y: int) -> None:
        """Right click at specified coordinates."""
        self.click(x, y, button="right")
    
    def drag(self, start_x: int, start_y: int, end_x: int, end_y: int, duration: Optional[float] = None) -> None:
        """
        Drag from start to end coordinates.
        
        Args:
            start_x: Starting x coordinate
            start_y: Starting y coordinate
            end_x: Ending x coordinate
            end_y: Ending y coordinate
            duration: Drag duration in seconds (random if None)
        """
        if duration is None:
            duration = random.uniform(0.5, 1.5)
            
        try:
            self.move_to(start_x, start_y)
            self._random_delay()
            pyautogui.dragTo(end_x, end_y, duration=duration, button="left")
            logger.debug(f"Dragged from ({start_x}, {start_y}) to ({end_x}, {end_y})")
        except Exception as e:
            logger.error(f"Error dragging from ({start_x}, {start_y}) to ({end_x}, {end_y}): {e}")
    
    def scroll(self, x: int, y: int, clicks: int, direction: str = "down") -> None:
        """
        Scroll at specified coordinates.
        
        Args:
            x: X coordinate
            y: Y coordinate
            clicks: Number of scroll clicks
            direction: Scroll direction ('up' or 'down')
        """
        try:
            self.move_to(x, y)
            self._random_delay()
            
            scroll_amount = -clicks if direction == "up" else clicks
            pyautogui.scroll(scroll_amount)
            logger.debug(f"Scrolled {direction} {clicks} clicks at ({x}, {y})")
        except Exception as e:
            logger.error(f"Error scrolling at ({x}, {y}): {e}")
    
    def type_text(self, text: str, interval: Optional[float] = None) -> None:
        """
        Type text with human-like timing.
        
        Args:
            text: Text to type
            interval: Time between keystrokes (random if None)
        """
        if interval is None:
            interval = random.uniform(0.05, 0.15)
            
        try:
            pyautogui.typewrite(text, interval=interval)
            logger.debug(f"Typed text: '{text}'")
        except Exception as e:
            logger.error(f"Error typing text '{text}': {e}")
    
    def press_key(self, key: str) -> None:
        """
        Press a single key.
        
        Args:
            key: Key to press (e.g., 'enter', 'escape', 'space')
        """
        try:
            pyautogui.press(key)
            logger.debug(f"Pressed key: '{key}'")
        except Exception as e:
            logger.error(f"Error pressing key '{key}': {e}")
    
    def hotkey(self, *keys: str) -> None:
        """
        Press a combination of keys (hotkey).
        
        Args:
            *keys: Keys to press simultaneously (e.g., 'ctrl', 'c')
        """
        try:
            pyautogui.hotkey(*keys)
            logger.debug(f"Pressed hotkey: {'+'.join(keys)}")
        except Exception as e:
            logger.error(f"Error pressing hotkey {'+'.join(keys)}: {e}")
    
    def take_screenshot(self, filename: Optional[str] = None) -> str:
        """
        Take a screenshot.
        
        Args:
            filename: Optional filename for the screenshot
            
        Returns:
            Path to the saved screenshot
        """
        try:
            if filename is None:
                import datetime
                timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"screenshot_{timestamp}.png"
                
            screenshot_path = pyautogui.screenshot(filename)
            logger.info(f"Screenshot saved: {screenshot_path}")
            return str(screenshot_path)
        except Exception as e:
            logger.error(f"Error taking screenshot: {e}")
            return ""