"""
Core screen control functionality: screenshots, clicks, drags, and text input.
"""

import time
from typing import Optional, Union, Tuple, List
import pyautogui
import numpy as np
from screen_control.region import Region
from screen_control.config import ScreenControlConfig, get_default_config
from screen_control.image_provider import ImageProvider, LiveImageProvider
from screen_control.template_matching import find_template, TemplateMatchResult


class ScreenController:
    """
    Main controller for screen automation operations.
    
    Provides a unified interface for screenshot capture, mouse control,
    keyboard input, and template-based interactions.
    """
    
    def __init__(
        self,
        config: Optional[ScreenControlConfig] = None,
        image_provider: Optional[ImageProvider] = None
    ):
        """
        Initialize the screen controller.
        
        Args:
            config: Configuration for screen control operations
            image_provider: Image provider for dependency injection
        """
        self.config = config or get_default_config()
        self.image_provider = image_provider or LiveImageProvider()
        
        # Configure PyAutoGUI
        pyautogui.FAILSAFE = self.config.fail_safe
        pyautogui.PAUSE = self.config.pause
    
    def capture_screenshot(self, region: Optional[Region] = None) -> np.ndarray:
        """
        Capture a screenshot.
        
        Args:
            region: Optional region to capture
            
        Returns:
            Screenshot as numpy array in BGR format
        """
        if self.config.screenshot_delay > 0:
            time.sleep(self.config.screenshot_delay)
        
        return self.image_provider.capture(region)
    
    def click_at(
        self,
        x: int,
        y: int,
        button: str = 'left',
        clicks: int = 1,
        delay: Optional[float] = None
    ) -> None:
        """
        Click at specific coordinates.
        
        Args:
            x: X-coordinate
            y: Y-coordinate
            button: Mouse button ('left', 'right', 'middle')
            clicks: Number of clicks
            delay: Delay after click (uses config default if None)
        """
        pyautogui.click(
            x=x,
            y=y,
            clicks=clicks,
            button=button,
            duration=self.config.move_duration
        )
        
        delay = delay if delay is not None else self.config.click_delay
        if delay > 0:
            time.sleep(delay)
    
    def click_template(
        self,
        template: Union[str, np.ndarray],
        confidence: float = 0.8,
        region: Optional[Region] = None,
        button: str = 'left',
        clicks: int = 1,
        offset: Tuple[int, int] = (0, 0)
    ) -> TemplateMatchResult:
        """
        Find and click on a template image.
        
        Args:
            template: Template image or path
            confidence: Confidence threshold
            region: Optional search region
            button: Mouse button
            clicks: Number of clicks
            offset: Offset from template center (x, y)
            
        Returns:
            TemplateMatchResult of the clicked image
        """
        match = find_template(
            template=template,
            confidence=confidence,
            region=region,
            image_provider=self.image_provider
        )
        
        center_x, center_y = match.center
        click_x = center_x + offset[0]
        click_y = center_y + offset[1]
        
        self.click_at(click_x, click_y, button=button, clicks=clicks)
        
        return match
    
    def double_click_at(self, x: int, y: int, delay: Optional[float] = None) -> None:
        """
        Double-click at specific coordinates.
        
        Args:
            x: X-coordinate
            y: Y-coordinate
            delay: Delay after click (uses config default if None)
        """
        self.click_at(x, y, clicks=2, delay=delay)
    
    def right_click_at(self, x: int, y: int, delay: Optional[float] = None) -> None:
        """
        Right-click at specific coordinates.
        
        Args:
            x: X-coordinate
            y: Y-coordinate
            delay: Delay after click (uses config default if None)
        """
        self.click_at(x, y, button='right', delay=delay)
    
    def drag_to(
        self,
        start_x: int,
        start_y: int,
        end_x: int,
        end_y: int,
        duration: Optional[float] = None,
        button: str = 'left'
    ) -> None:
        """
        Drag from start position to end position.
        
        Args:
            start_x: Starting X-coordinate
            start_y: Starting Y-coordinate
            end_x: Ending X-coordinate
            end_y: Ending Y-coordinate
            duration: Duration of the drag (uses config default if None)
            button: Mouse button to use for dragging
        """
        duration = duration if duration is not None else self.config.move_duration
        
        pyautogui.moveTo(start_x, start_y, duration=duration / 2)
        pyautogui.drag(
            end_x - start_x,
            end_y - start_y,
            duration=duration,
            button=button
        )
        
        if self.config.default_delay > 0:
            time.sleep(self.config.default_delay)
    
    def move_to(self, x: int, y: int, duration: Optional[float] = None) -> None:
        """
        Move mouse to specific coordinates.
        
        Args:
            x: X-coordinate
            y: Y-coordinate
            duration: Duration of the movement (uses config default if None)
        """
        duration = duration if duration is not None else self.config.move_duration
        pyautogui.moveTo(x, y, duration=duration)
    
    def get_mouse_position(self) -> Tuple[int, int]:
        """
        Get current mouse position.
        
        Returns:
            Tuple of (x, y) coordinates
        """
        return pyautogui.position()
    
    def type_text(
        self,
        text: str,
        interval: Optional[float] = None,
        delay: Optional[float] = None
    ) -> None:
        """
        Type text using keyboard.
        
        Args:
            text: Text to type
            interval: Interval between keystrokes (uses config default if None)
            delay: Delay after typing (uses config default if None)
        """
        interval = interval if interval is not None else self.config.type_delay
        pyautogui.write(text, interval=interval)
        
        delay = delay if delay is not None else self.config.default_delay
        if delay > 0:
            time.sleep(delay)
    
    def press_key(self, key: str, presses: int = 1, delay: Optional[float] = None) -> None:
        """
        Press a key one or more times.
        
        Args:
            key: Key name (e.g., 'enter', 'tab', 'escape')
            presses: Number of times to press the key
            delay: Delay after pressing (uses config default if None)
        """
        pyautogui.press(key, presses=presses)
        
        delay = delay if delay is not None else self.config.default_delay
        if delay > 0:
            time.sleep(delay)
    
    def hotkey(self, *keys: str, delay: Optional[float] = None) -> None:
        """
        Press a combination of keys (hotkey).
        
        Args:
            keys: Keys to press (e.g., 'ctrl', 'c')
            delay: Delay after pressing (uses config default if None)
        """
        pyautogui.hotkey(*keys)
        
        delay = delay if delay is not None else self.config.default_delay
        if delay > 0:
            time.sleep(delay)
    
    def scroll(self, clicks: int, x: Optional[int] = None, y: Optional[int] = None) -> None:
        """
        Scroll the mouse wheel.
        
        Args:
            clicks: Number of clicks to scroll (positive for up, negative for down)
            x: Optional X-coordinate to scroll at
            y: Optional Y-coordinate to scroll at
        """
        pyautogui.scroll(clicks, x=x, y=y)
        
        if self.config.default_delay > 0:
            time.sleep(self.config.default_delay)
    
    def get_screen_size(self) -> Tuple[int, int]:
        """
        Get screen dimensions.
        
        Returns:
            Tuple of (width, height)
        """
        return self.image_provider.get_screen_size()


# Convenience functions for direct use without instantiating ScreenController

def capture_screenshot(region: Optional[Region] = None) -> np.ndarray:
    """
    Capture a screenshot.
    
    Args:
        region: Optional region to capture
        
    Returns:
        Screenshot as numpy array in BGR format
    """
    controller = ScreenController()
    return controller.capture_screenshot(region)


def click_at(
    x: int,
    y: int,
    button: str = 'left',
    clicks: int = 1,
    delay: Optional[float] = None
) -> None:
    """
    Click at specific coordinates.
    
    Args:
        x: X-coordinate
        y: Y-coordinate
        button: Mouse button ('left', 'right', 'middle')
        clicks: Number of clicks
        delay: Delay after click
    """
    controller = ScreenController()
    controller.click_at(x, y, button=button, clicks=clicks, delay=delay)


def drag_to(
    start_x: int,
    start_y: int,
    end_x: int,
    end_y: int,
    duration: Optional[float] = None
) -> None:
    """
    Drag from start position to end position.
    
    Args:
        start_x: Starting X-coordinate
        start_y: Starting Y-coordinate
        end_x: Ending X-coordinate
        end_y: Ending Y-coordinate
        duration: Duration of the drag
    """
    controller = ScreenController()
    controller.drag_to(start_x, start_y, end_x, end_y, duration=duration)


def type_text(text: str, interval: Optional[float] = None) -> None:
    """
    Type text using keyboard.
    
    Args:
        text: Text to type
        interval: Interval between keystrokes
    """
    controller = ScreenController()
    controller.type_text(text, interval=interval)


def press_key(key: str, presses: int = 1) -> None:
    """
    Press a key one or more times.
    
    Args:
        key: Key name (e.g., 'enter', 'tab', 'escape')
        presses: Number of times to press the key
    """
    controller = ScreenController()
    controller.press_key(key, presses=presses)


def hotkey(*keys: str) -> None:
    """
    Press a combination of keys (hotkey).
    
    Args:
        keys: Keys to press (e.g., 'ctrl', 'c')
    """
    controller = ScreenController()
    controller.hotkey(*keys)
