"""Reward detection using template matching."""

import time
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
from loguru import logger

from core.template import TemplateMatcher
from core.input import InputController


@dataclass
class RewardInfo:
    """Information about a detected reward."""
    reward_type: str
    position: Tuple[int, int]
    template_name: str
    confidence: float = 0.0


class RewardDetector:
    """Detects various types of rewards using template matching."""
    
    def __init__(self, template_matcher: TemplateMatcher):
        self.template_matcher = template_matcher
        self.input_controller = InputController()
        
        # Define reward templates and their properties
        self.reward_templates = {
            "completion_dialog": {
                "template": "completion_dialog.png",
                "follow_up_templates": ["claim_button.png", "close_button.png"],
                "description": "Task completion dialog"
            },
            "daily_reward": {
                "template": "daily_reward_dialog.png",
                "follow_up_templates": ["claim_daily_button.png"],
                "description": "Daily reward dialog"
            },
            "achievement_reward": {
                "template": "achievement_unlocked.png",
                "follow_up_templates": ["claim_achievement_button.png"],
                "description": "Achievement unlocked dialog"
            },
            "level_up_reward": {
                "template": "level_up_dialog.png",
                "follow_up_templates": ["continue_button.png", "ok_button.png"],
                "description": "Level up dialog"
            },
            "gift_reward": {
                "template": "gift_box_dialog.png",
                "follow_up_templates": ["open_gift_button.png", "claim_gift_button.png"],
                "description": "Gift box dialog"
            }
        }
    
    def detect_rewards(self) -> List[RewardInfo]:
        """
        Scan for all available rewards on the screen.
        
        Returns:
            List of detected rewards
        """
        detected_rewards = []
        
        for reward_type, config in self.reward_templates.items():
            position = self.template_matcher.find_template(config["template"])
            if position:
                reward_info = RewardInfo(
                    reward_type=reward_type,
                    position=position,
                    template_name=config["template"]
                )
                detected_rewards.append(reward_info)
                logger.info(f"Detected {config['description']} at {position}")
        
        return detected_rewards
    
    def wait_for_rewards(self, timeout: float = 30.0, check_interval: float = 1.0) -> List[RewardInfo]:
        """
        Wait for rewards to appear on the screen.
        
        Args:
            timeout: Maximum time to wait
            check_interval: Time between checks
            
        Returns:
            List of detected rewards
        """
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            rewards = self.detect_rewards()
            if rewards:
                return rewards
            time.sleep(check_interval)
        
        logger.info("No rewards detected within timeout period")
        return []
    
    def is_reward_present(self, reward_type: str) -> bool:
        """
        Check if a specific reward type is present.
        
        Args:
            reward_type: Type of reward to check
            
        Returns:
            True if reward is present, False otherwise
        """
        if reward_type not in self.reward_templates:
            logger.warning(f"Unknown reward type: {reward_type}")
            return False
        
        template_name = self.reward_templates[reward_type]["template"]
        return self.template_matcher.is_template_visible(template_name)
    
    def get_reward_position(self, reward_type: str) -> Optional[Tuple[int, int]]:
        """
        Get the position of a specific reward type.
        
        Args:
            reward_type: Type of reward to locate
            
        Returns:
            Position of the reward or None if not found
        """
        if reward_type not in self.reward_templates:
            logger.warning(f"Unknown reward type: {reward_type}")
            return None
        
        template_name = self.reward_templates[reward_type]["template"]
        return self.template_matcher.find_template(template_name)
    
    def detect_follow_up_actions(self, reward_type: str) -> List[Tuple[int, int]]:
        """
        Detect follow-up actions for a specific reward type.
        
        Args:
            reward_type: Type of reward
            
        Returns:
            List of positions for follow-up actions
        """
        if reward_type not in self.reward_templates:
            logger.warning(f"Unknown reward type: {reward_type}")
            return []
        
        follow_up_templates = self.reward_templates[reward_type]["follow_up_templates"]
        action_positions = []
        
        for template in follow_up_templates:
            position = self.template_matcher.find_template(template)
            if position:
                action_positions.append(position)
        
        return action_positions
    
    def scan_screen_changes(self, duration: float = 2.0) -> bool:
        """
        Scan for screen changes that might indicate reward popups.
        
        Args:
            duration: Duration to monitor for changes
            
        Returns:
            True if significant changes detected
        """
        import cv2
        import numpy as np
        
        # Take initial screenshot
        initial_screen = cv2.cvtColor(np.array(self.input_controller.take_screenshot()), cv2.COLOR_RGB2GRAY)
        time.sleep(duration)
        
        # Take second screenshot
        final_screen = cv2.cvtColor(np.array(self.input_controller.take_screenshot()), cv2.COLOR_RGB2GRAY)
        
        # Calculate difference
        difference = cv2.absdiff(initial_screen, final_screen)
        mean_diff = difference.mean()
        
        # If difference is significant, rewards might have appeared
        threshold = 10.0  # Adjust based on testing
        has_changes = mean_diff > threshold
        
        if has_changes:
            logger.debug(f"Screen changes detected (mean difference: {mean_diff:.2f})")
        
        return has_changes