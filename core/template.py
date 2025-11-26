"""Template matching utilities for UI element detection."""

import cv2
import numpy as np
import pyautogui
from pathlib import Path
from typing import Optional, Tuple, List
from loguru import logger


class TemplateMatcher:
    """Handles template matching for UI element detection."""
    
    def __init__(self, template_dir: str = "templates", confidence: float = 0.8):
        self.template_dir = Path(template_dir)
        self.confidence = confidence
        self.screen_width, self.screen_height = pyautogui.size()
        
    def find_template(self, template_name: str, region: Optional[Tuple[int, int, int, int]] = None) -> Optional[Tuple[int, int]]:
        """
        Find a template on the screen.
        
        Args:
            template_name: Name of the template file
            region: Optional region to search in (x, y, width, height)
            
        Returns:
            Center coordinates of the template or None if not found
        """
        template_path = self.template_dir / template_name
        if not template_path.exists():
            logger.warning(f"Template not found: {template_path}")
            return None
            
        try:
            # Load template
            template = cv2.imread(str(template_path))
            if template is None:
                logger.error(f"Failed to load template: {template_path}")
                return None
                
            template_gray = cv2.cvtColor(template, cv2.COLOR_BGR2GRAY)
            template_h, template_w = template_gray.shape
            
            # Capture screen
            if region:
                x, y, w, h = region
                screenshot = pyautogui.screenshot(region=(x, y, w, h))
            else:
                screenshot = pyautogui.screenshot()
                
            screenshot_gray = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2GRAY)
            
            # Template matching
            result = cv2.matchTemplate(screenshot_gray, template_gray, cv2.TM_CCOEFF_NORMED)
            min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
            
            if max_val >= self.confidence:
                # Calculate center of the template
                if region:
                    center_x = region[0] + max_loc[0] + template_w // 2
                    center_y = region[1] + max_loc[1] + template_h // 2
                else:
                    center_x = max_loc[0] + template_w // 2
                    center_y = max_loc[1] + template_h // 2
                    
                logger.debug(f"Found template '{template_name}' at ({center_x}, {center_y}) with confidence {max_val:.3f}")
                return (center_x, center_y)
            else:
                logger.debug(f"Template '{template_name}' not found (max confidence: {max_val:.3f})")
                return None
                
        except Exception as e:
            logger.error(f"Error finding template '{template_name}': {e}")
            return None
    
    def find_all_templates(self, template_name: str, region: Optional[Tuple[int, int, int, int]] = None) -> List[Tuple[int, int]]:
        """
        Find all instances of a template on the screen.
        
        Args:
            template_name: Name of the template file
            region: Optional region to search in (x, y, width, height)
            
        Returns:
            List of center coordinates for all found instances
        """
        template_path = self.template_dir / template_name
        if not template_path.exists():
            logger.warning(f"Template not found: {template_path}")
            return []
            
        try:
            # Load template
            template = cv2.imread(str(template_path))
            if template is None:
                logger.error(f"Failed to load template: {template_path}")
                return []
                
            template_gray = cv2.cvtColor(template, cv2.COLOR_BGR2GRAY)
            template_h, template_w = template_gray.shape
            
            # Capture screen
            if region:
                x, y, w, h = region
                screenshot = pyautogui.screenshot(region=(x, y, w, h))
            else:
                screenshot = pyautogui.screenshot()
                
            screenshot_gray = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2GRAY)
            
            # Template matching
            result = cv2.matchTemplate(screenshot_gray, template_gray, cv2.TM_CCOEFF_NORMED)
            locations = np.where(result >= self.confidence)
            
            centers = []
            for pt in zip(*locations[::-1]):  # Switch x and y
                if region:
                    center_x = region[0] + pt[0] + template_w // 2
                    center_y = region[1] + pt[1] + template_h // 2
                else:
                    center_x = pt[0] + template_w // 2
                    center_y = pt[1] + template_h // 2
                    
                centers.append((center_x, center_y))
            
            logger.debug(f"Found {len(centers)} instances of template '{template_name}'")
            return centers
            
        except Exception as e:
            logger.error(f"Error finding templates '{template_name}': {e}")
            return []
    
    def wait_for_template(self, template_name: str, timeout: float = 10.0, check_interval: float = 0.5) -> Optional[Tuple[int, int]]:
        """
        Wait for a template to appear on the screen.
        
        Args:
            template_name: Name of the template file
            timeout: Maximum time to wait in seconds
            check_interval: Time between checks in seconds
            
        Returns:
            Center coordinates of the template or None if timeout
        """
        import time
        
        start_time = time.time()
        while time.time() - start_time < timeout:
            position = self.find_template(template_name)
            if position:
                return position
            time.sleep(check_interval)
            
        logger.warning(f"Template '{template_name}' not found within timeout of {timeout}s")
        return None
    
    def is_template_visible(self, template_name: str, region: Optional[Tuple[int, int, int, int]] = None) -> bool:
        """
        Check if a template is currently visible on the screen.
        
        Args:
            template_name: Name of the template file
            region: Optional region to search in
            
        Returns:
            True if template is visible, False otherwise
        """
        return self.find_template(template_name, region) is not None