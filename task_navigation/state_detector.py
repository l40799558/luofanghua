"""
State Detection Module

Detects game states, confirms arrival at locations, and validates conditions
for task progression.
"""

import cv2
import numpy as np
import time
from typing import Dict, List, Optional, Tuple, Any, Callable
from .image_recognition import ImageRecognition
import logging


class StateDetector:
    """Detects and validates game states for task navigation."""
    
    def __init__(self, image_recognition: ImageRecognition):
        """
        Initialize state detector.
        
        Args:
            image_recognition: ImageRecognition instance for template matching
        """
        self.image_recognition = image_recognition
        self.logger = logging.getLogger(__name__)
        self.state_templates: Dict[str, List[str]] = {}
        self.location_templates: Dict[str, List[str]] = {}
        self.custom_detectors: Dict[str, Callable] = {}
    
    def register_state_templates(self, state_name: str, template_paths: List[str]):
        """
        Register template images for a specific state.
        
        Args:
            state_name: Name of the state (e.g., "in_combat", "in_menu")
            template_paths: List of template image paths
        """
        self.state_templates[state_name] = template_paths
        self.logger.info(f"Registered {len(template_paths)} templates for state '{state_name}'")
    
    def register_location_templates(self, location_name: str, template_paths: List[str]):
        """
        Register template images for a specific location.
        
        Args:
            location_name: Name of the location
            template_paths: List of template image paths
        """
        self.location_templates[location_name] = template_paths
        self.logger.info(f"Registered {len(template_paths)} templates for location '{location_name}'")
    
    def register_custom_detector(self, detector_name: str, detector_func: Callable):
        """
        Register a custom state detection function.
        
        Args:
            detector_name: Name of the detector
            detector_func: Function that returns True if state is detected
        """
        self.custom_detectors[detector_name] = detector_func
        self.logger.info(f"Registered custom detector '{detector_name}'")
    
    def is_state_active(self, state_name: str, 
                       region: Optional[Tuple[int, int, int, int]] = None,
                       min_confidence: float = 0.7) -> bool:
        """
        Check if a specific state is currently active.
        
        Args:
            state_name: Name of the state to check
            region: Search region
            min_confidence: Minimum confidence threshold
            
        Returns:
            True if state is detected, False otherwise
        """
        if state_name in self.custom_detectors:
            try:
                return self.custom_detectors[state_name]()
            except Exception as e:
                self.logger.error(f"Custom detector '{state_name}' failed: {e}")
                return False
        
        if state_name not in self.state_templates:
            self.logger.warning(f"No templates registered for state '{state_name}'")
            return False
        
        # Check all registered templates
        for template_path in self.state_templates[state_name]:
            result = self.image_recognition.find_template(template_path, region)
            if result and result[2] >= min_confidence:
                self.logger.debug(f"State '{state_name}' detected with template {template_path}")
                return True
        
        return False
    
    def is_at_location(self, location_name: str,
                      region: Optional[Tuple[int, int, int, int]] = None,
                      min_confidence: float = 0.7,
                      required_matches: int = 1) -> bool:
        """
        Check if currently at a specific location.
        
        Args:
            location_name: Name of the location to check
            region: Search region
            min_confidence: Minimum confidence threshold
            required_matches: Minimum number of templates that must match
            
        Returns:
            True if location is detected, False otherwise
        """
        if location_name not in self.location_templates:
            self.logger.warning(f"No templates registered for location '{location_name}'")
            return False
        
        matches = 0
        for template_path in self.location_templates[location_name]:
            result = self.image_recognition.find_template(template_path, region)
            if result and result[2] >= min_confidence:
                matches += 1
                self.logger.debug(f"Location '{location_name}' template match: {template_path}")
        
        return matches >= required_matches
    
    def wait_for_state(self, state_name: str,
                      timeout: float = 10.0,
                      check_interval: float = 0.5,
                      region: Optional[Tuple[int, int, int, int]] = None) -> bool:
        """
        Wait for a specific state to become active.
        
        Args:
            state_name: State to wait for
            timeout: Maximum wait time in seconds
            check_interval: Time between checks in seconds
            region: Search region
            
        Returns:
            True if state became active, False if timeout
        """
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            if self.is_state_active(state_name, region):
                self.logger.info(f"State '{state_name}' became active")
                return True
            
            time.sleep(check_interval)
        
        self.logger.warning(f"Timeout waiting for state '{state_name}'")
        return False
    
    def wait_for_location(self, location_name: str,
                         timeout: float = 10.0,
                         check_interval: float = 0.5,
                         region: Optional[Tuple[int, int, int, int]] = None) -> bool:
        """
        Wait to arrive at a specific location.
        
        Args:
            location_name: Location to wait for
            timeout: Maximum wait time in seconds
            check_interval: Time between checks in seconds
            region: Search region
            
        Returns:
            True if location reached, False if timeout
        """
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            if self.is_at_location(location_name, region):
                self.logger.info(f"Arrived at location '{location_name}'")
                return True
            
            time.sleep(check_interval)
        
        self.logger.warning(f"Timeout waiting for location '{location_name}'")
        return False
    
    def detect_current_states(self, region: Optional[Tuple[int, int, int, int]] = None) -> List[str]:
        """
        Detect all currently active states.
        
        Args:
            region: Search region
            
        Returns:
            List of active state names
        """
        active_states = []
        
        # Check registered template states
        for state_name in self.state_templates:
            if self.is_state_active(state_name, region):
                active_states.append(state_name)
        
        # Check custom detectors
        for detector_name in self.custom_detectors:
            try:
                if self.custom_detectors[detector_name]():
                    active_states.append(detector_name)
            except Exception as e:
                self.logger.error(f"Custom detector '{detector_name}' failed: {e}")
        
        return active_states
    
    def get_location_confidence(self, location_name: str,
                              region: Optional[Tuple[int, int, int, int]] = None) -> float:
        """
        Get confidence level for being at a specific location.
        
        Args:
            location_name: Location to check
            region: Search region
            
        Returns:
            Confidence score (0.0-1.0)
        """
        if location_name not in self.location_templates:
            return 0.0
        
        confidences = []
        for template_path in self.location_templates[location_name]:
            result = self.image_recognition.find_template(template_path, region)
            if result:
                confidences.append(result[2])
        
        if not confidences:
            return 0.0
        
        # Return average confidence
        return sum(confidences) / len(confidences)
    
    def validate_conditions(self, conditions: Dict[str, Any],
                           region: Optional[Tuple[int, int, int, int]] = None) -> Dict[str, bool]:
        """
        Validate multiple conditions.
        
        Args:
            conditions: Dictionary of condition name to condition definition
            region: Search region
            
        Returns:
            Dictionary of condition name to validation result
        """
        results = {}
        
        for condition_name, condition_def in conditions.items():
            try:
                if condition_def.get("type") == "state":
                    state_name = condition_def["name"]
                    results[condition_name] = self.is_state_active(
                        state_name, region, condition_def.get("min_confidence", 0.7)
                    )
                
                elif condition_def.get("type") == "location":
                    location_name = condition_def["name"]
                    results[condition_name] = self.is_at_location(
                        location_name, region, 
                        condition_def.get("min_confidence", 0.7),
                        condition_def.get("required_matches", 1)
                    )
                
                elif condition_def.get("type") == "custom":
                    detector_name = condition_def["detector"]
                    if detector_name in self.custom_detectors:
                        results[condition_name] = self.custom_detectors[detector_name]()
                    else:
                        results[condition_name] = False
                
                else:
                    self.logger.warning(f"Unknown condition type: {condition_def.get('type')}")
                    results[condition_name] = False
                    
            except Exception as e:
                self.logger.error(f"Failed to validate condition '{condition_name}': {e}")
                results[condition_name] = False
        
        return results