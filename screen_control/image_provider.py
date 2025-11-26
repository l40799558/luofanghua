"""
Abstract image provider for dependency injection and testability.
"""

from abc import ABC, abstractmethod
from typing import Optional
import numpy as np
from screen_control.region import Region


class ImageProvider(ABC):
    """
    Abstract base class for providing screen images.
    
    This allows for dependency injection and makes the code unit-testable
    by allowing mock image providers in tests.
    """
    
    @abstractmethod
    def capture(self, region: Optional[Region] = None) -> np.ndarray:
        """
        Capture a screenshot as a numpy array.
        
        Args:
            region: Optional region to capture. If None, captures full screen.
            
        Returns:
            Screenshot as numpy array in BGR format (OpenCV format)
        """
        pass
    
    @abstractmethod
    def get_screen_size(self) -> tuple[int, int]:
        """
        Get the screen dimensions.
        
        Returns:
            Tuple of (width, height)
        """
        pass


class LiveImageProvider(ImageProvider):
    """
    Image provider that captures live screenshots using PyAutoGUI.
    """
    
    def __init__(self):
        """Initialize the live image provider."""
        import pyautogui
        self._pyautogui = pyautogui
    
    def capture(self, region: Optional[Region] = None) -> np.ndarray:
        """
        Capture a screenshot as a numpy array.
        
        Args:
            region: Optional region to capture. If None, captures full screen.
            
        Returns:
            Screenshot as numpy array in BGR format (OpenCV format)
        """
        import cv2
        import numpy as np
        
        if region:
            screenshot = self._pyautogui.screenshot(
                region=(region.x, region.y, region.width, region.height)
            )
        else:
            screenshot = self._pyautogui.screenshot()
        
        # Convert PIL Image to numpy array in BGR format (OpenCV format)
        img_array = np.array(screenshot)
        img_bgr = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
        return img_bgr
    
    def get_screen_size(self) -> tuple[int, int]:
        """
        Get the screen dimensions.
        
        Returns:
            Tuple of (width, height)
        """
        return self._pyautogui.size()


class MockImageProvider(ImageProvider):
    """
    Mock image provider for testing purposes.
    
    Allows setting predefined images to be returned by capture().
    """
    
    def __init__(self, image: Optional[np.ndarray] = None, screen_size: tuple[int, int] = (1920, 1080)):
        """
        Initialize the mock image provider.
        
        Args:
            image: Predefined image to return. If None, returns a blank image.
            screen_size: Screen dimensions to report
        """
        self._image = image
        self._screen_size = screen_size
    
    def set_image(self, image: np.ndarray) -> None:
        """
        Set the image to be returned by capture().
        
        Args:
            image: Image to return
        """
        self._image = image
    
    def capture(self, region: Optional[Region] = None) -> np.ndarray:
        """
        Return the predefined image or a blank image.
        
        Args:
            region: Optional region (used to crop the image if provided)
            
        Returns:
            Screenshot as numpy array in BGR format
        """
        import numpy as np
        
        if self._image is None:
            # Return blank image
            if region:
                return np.zeros((region.height, region.width, 3), dtype=np.uint8)
            else:
                return np.zeros((self._screen_size[1], self._screen_size[0], 3), dtype=np.uint8)
        
        if region:
            # Crop image to region
            return self._image[region.y:region.y + region.height,
                             region.x:region.x + region.width]
        
        return self._image.copy()
    
    def get_screen_size(self) -> tuple[int, int]:
        """
        Get the screen dimensions.
        
        Returns:
            Tuple of (width, height)
        """
        return self._screen_size
