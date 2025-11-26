"""
Image Recognition Module

Provides image matching, template detection, and screen capture functionality
for navigation and interaction automation.
"""

import cv2
import numpy as np
import pyautogui
import time
from typing import Tuple, Optional, List, Dict, Any
from PIL import Image
import logging


class ImageRecognition:
    """Handles image recognition for navigation and interaction."""
    
    def __init__(self, confidence_threshold: float = 0.8):
        """
        Initialize image recognition system.
        
        Args:
            confidence_threshold: Minimum confidence for template matching (0.0-1.0)
        """
        self.confidence_threshold = confidence_threshold
        self.screen_width, self.screen_height = pyautogui.size()
        self.logger = logging.getLogger(__name__)
        
    def capture_screen(self, region: Optional[Tuple[int, int, int, int]] = None) -> np.ndarray:
        """
        Capture screen or specific region.
        
        Args:
            region: (x, y, width, height) tuple for partial capture
            
        Returns:
            numpy array of the captured image
        """
        try:
            if region:
                screenshot = pyautogui.screenshot(region=region)
            else:
                screenshot = pyautogui.screenshot()
            
            return cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
        except Exception as e:
            self.logger.error(f"Failed to capture screen: {e}")
            raise
    
    def find_template(self, template_path: str, 
                     region: Optional[Tuple[int, int, int, int]] = None,
                     method: str = "TM_CCOEFF_NORMED") -> Optional[Tuple[int, int, float]]:
        """
        Find template image on screen.
        
        Args:
            template_path: Path to template image file
            region: Search region (x, y, width, height)
            method: OpenCV template matching method
            
        Returns:
            (x, y, confidence) tuple if found, None otherwise
        """
        try:
            # Load template
            template = cv2.imread(template_path)
            if template is None:
                self.logger.error(f"Could not load template: {template_path}")
                return None
            
            # Capture screen
            screen = self.capture_screen(region)
            
            # Get OpenCV method
            cv_method = getattr(cv2, method, cv2.TM_CCOEFF_NORMED)
            
            # Template matching
            result = cv2.matchTemplate(screen, template, cv_method)
            min_val, max_val, min_loc, max_loc = result.shape
            
            # For TM_SQDIFF and TM_SQDIFF_NORMED, lower values are better
            if method in ["TM_SQDIFF", "TM_SQDIFF_NORMED"]:
                confidence = 1.0 - min_val
                if confidence >= self.confidence_threshold:
                    return min_loc, confidence
            else:
                confidence = max_val
                if confidence >= self.confidence_threshold:
                    return max_loc, confidence
            
            return None
            
        except Exception as e:
            self.logger.error(f"Template matching failed: {e}")
            return None
    
    def find_all_templates(self, template_path: str,
                          region: Optional[Tuple[int, int, int, int]] = None,
                          method: str = "TM_CCOEFF_NORMED") -> List[Tuple[int, int, float]]:
        """
        Find all instances of template on screen.
        
        Args:
            template_path: Path to template image file
            region: Search region (x, y, width, height)
            method: OpenCV template matching method
            
        Returns:
            List of (x, y, confidence) tuples
        """
        try:
            template = cv2.imread(template_path)
            if template is None:
                self.logger.error(f"Could not load template: {template_path}")
                return []
            
            screen = self.capture_screen(region)
            cv_method = getattr(cv2, method, cv2.TM_CCOEFF_NORMED)
            
            result = cv2.matchTemplate(screen, template, cv_method)
            
            # Find all locations above threshold
            locations = np.where(result >= self.confidence_threshold)
            matches = []
            
            template_h, template_w = template.shape[:2]
            
            for pt in zip(*locations[::-1]):  # Switch x and y
                confidence = result[pt[1], pt[0]]
                matches.append((pt[0], pt[1], float(confidence)))
            
            # Filter overlapping matches
            return self._filter_overlapping_matches(matches, template_w, template_h)
            
        except Exception as e:
            self.logger.error(f"Multiple template matching failed: {e}")
            return []
    
    def _filter_overlapping_matches(self, matches: List[Tuple[int, int, float]], 
                                   template_w: int, template_h: int,
                                   overlap_threshold: float = 0.3) -> List[Tuple[int, int, float]]:
        """Filter out overlapping template matches."""
        if not matches:
            return []
        
        # Sort by confidence (highest first)
        matches.sort(key=lambda x: x[2], reverse=True)
        
        filtered = []
        for match in matches:
            x, y, conf = match
            
            # Check if this match overlaps with any already accepted match
            overlap = False
            for fx, fy, _ in filtered:
                # Calculate overlap percentage
                x_overlap = max(0, min(x + template_w, fx + template_w) - max(x, fx))
                y_overlap = max(0, min(y + template_h, fy + template_h) - max(y, fy))
                
                overlap_area = x_overlap * y_overlap
                template_area = template_w * template_h
                
                if overlap_area / template_area > overlap_threshold:
                    overlap = True
                    break
            
            if not overlap:
                filtered.append(match)
        
        return filtered
    
    def wait_for_template(self, template_path: str, 
                         timeout: float = 10.0,
                         check_interval: float = 0.5,
                         region: Optional[Tuple[int, int, int, int]] = None) -> Optional[Tuple[int, int, float]]:
        """
        Wait for template to appear on screen.
        
        Args:
            template_path: Path to template image
            timeout: Maximum wait time in seconds
            check_interval: Time between checks in seconds
            region: Search region
            
        Returns:
            (x, y, confidence) tuple if found, None otherwise
        """
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            result = self.find_template(template_path, region)
            if result:
                return result
            
            time.sleep(check_interval)
        
        return None
    
    def click_template(self, template_path: str,
                      button: str = "left",
                      clicks: int = 1,
                      offset: Tuple[int, int] = (0, 0),
                      region: Optional[Tuple[int, int, int, int]] = None) -> bool:
        """
        Find and click on template image.
        
        Args:
            template_path: Path to template image
            button: Mouse button to click
            clicks: Number of clicks
            offset: (x, y) offset from template center
            region: Search region
            
        Returns:
            True if click was successful, False otherwise
        """
        result = self.find_template(template_path, region)
        if result:
            x, y, conf = result
            
            # Get template dimensions for center calculation
            template = cv2.imread(template_path)
            if template is not None:
                h, w = template.shape[:2]
                center_x = x + w // 2 + offset[0]
                center_y = y + h // 2 + offset[1]
                
                try:
                    pyautogui.click(center_x, center_y, clicks=clicks, button=button)
                    self.logger.info(f"Clicked template {template_path} at ({center_x}, {center_y})")
                    return True
                except Exception as e:
                    self.logger.error(f"Failed to click template: {e}")
        
        return False
    
    def save_screenshot(self, filename: str, region: Optional[Tuple[int, int, int, int]] = None) -> bool:
        """
        Save screenshot to file.
        
        Args:
            filename: Output filename
            region: Capture region
            
        Returns:
            True if successful, False otherwise
        """
        try:
            screenshot = self.capture_screen(region)
            cv2.imwrite(filename, screenshot)
            self.logger.info(f"Screenshot saved to {filename}")
            return True
        except Exception as e:
            self.logger.error(f"Failed to save screenshot: {e}")
            return False