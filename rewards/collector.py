"""Reward collection functionality."""

import time
from typing import List, Optional, Dict, Tuple
from dataclasses import dataclass
from loguru import logger

from core.template import TemplateMatcher
from core.input import InputController
from core.logger import get_logger
from rewards.detector import RewardDetector, RewardInfo


@dataclass
class CollectionResult:
    """Result of a reward collection attempt."""
    success: bool
    reward_type: str
    error_message: Optional[str] = None
    screenshot_path: Optional[str] = None
    collection_time: float = 0.0


class RewardCollector:
    """Handles the collection of detected rewards."""
    
    def __init__(self, template_matcher: TemplateMatcher, screenshot_dir: str = "screenshots"):
        self.template_matcher = template_matcher
        self.input_controller = InputController()
        self.logger = get_logger()
        self.screenshot_dir = screenshot_dir
        self.detector = RewardDetector(template_matcher)
        
        # Collection strategies for different reward types
        self.collection_strategies = {
            "completion_dialog": self._collect_completion_reward,
            "daily_reward": self._collect_daily_reward,
            "achievement_reward": self._collect_achievement_reward,
            "level_up_reward": self._collect_level_up_reward,
            "gift_reward": self._collect_gift_reward
        }
        
        # Common button templates
        self.common_buttons = {
            "claim": ["claim_button.png", "claim_reward_button.png", "collect_button.png"],
            "close": ["close_button.png", "x_button.png", "cancel_button.png"],
            "continue": ["continue_button.png", "next_button.png", "ok_button.png"],
            "skip": ["skip_button.png", "later_button.png"]
        }
    
    def collect_reward(self, reward_info: RewardInfo) -> CollectionResult:
        """
        Collect a single reward.
        
        Args:
            reward_info: Information about the reward to collect
            
        Returns:
            Collection result
        """
        start_time = time.time()
        reward_type = reward_info.reward_type
        
        try:
            logger.log_reward_detected(reward_type, reward_info.position)
            
            # Get collection strategy for this reward type
            strategy = self.collection_strategies.get(reward_type, self._collect_generic_reward)
            
            # Execute collection strategy
            success = strategy(reward_info)
            
            collection_time = time.time() - start_time
            
            if success:
                logger.log_reward_collected(reward_type)
                return CollectionResult(
                    success=True,
                    reward_type=reward_type,
                    collection_time=collection_time
                )
            else:
                error_msg = f"Collection strategy failed for {reward_type}"
                logger.log_reward_collection_failed(reward_type, error_msg)
                return CollectionResult(
                    success=False,
                    reward_type=reward_type,
                    error_message=error_msg,
                    collection_time=collection_time
                )
                
        except Exception as e:
            collection_time = time.time() - start_time
            error_msg = f"Exception during collection: {str(e)}"
            logger.log_reward_collection_failed(reward_type, error_msg)
            
            # Take screenshot for debugging
            screenshot_path = self._take_error_screenshot(reward_type)
            
            return CollectionResult(
                success=False,
                reward_type=reward_type,
                error_message=error_msg,
                screenshot_path=screenshot_path,
                collection_time=collection_time
            )
    
    def collect_all_rewards(self, timeout: float = 60.0) -> List[CollectionResult]:
        """
        Collect all available rewards.
        
        Args:
            timeout: Maximum time to spend collecting rewards
            
        Returns:
            List of collection results
        """
        results = []
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            # Detect available rewards
            rewards = self.detector.detect_rewards()
            
            if not rewards:
                logger.info("No more rewards detected")
                break
            
            # Collect each detected reward
            for reward in rewards:
                result = self.collect_reward(reward)
                results.append(result)
                
                # Wait a moment between collections
                time.sleep(1.0)
            
            # Wait for potential new rewards to appear
            time.sleep(2.0)
        
        return results
    
    def _collect_completion_reward(self, reward_info: RewardInfo) -> bool:
        """Collect completion dialog rewards."""
        # Click on the completion dialog first to ensure focus
        self.input_controller.click(*reward_info.position)
        time.sleep(0.5)
        
        # Look for claim button
        claim_position = self._find_button(self.common_buttons["claim"])
        if claim_position:
            self.input_controller.click(*claim_position)
            time.sleep(1.0)
            
            # Look for close button or wait for dialog to disappear
            close_position = self._find_button(self.common_buttons["close"])
            if close_position:
                self.input_controller.click(*close_position)
                time.sleep(0.5)
            
            return True
        
        return False
    
    def _collect_daily_reward(self, reward_info: RewardInfo) -> bool:
        """Collect daily rewards."""
        # Click on daily reward dialog
        self.input_controller.click(*reward_info.position)
        time.sleep(0.5)
        
        # Look for claim daily button
        claim_position = self._find_button(["claim_daily_button.png"])
        if claim_position:
            self.input_controller.click(*claim_position)
            time.sleep(1.0)
            
            # Wait for reward animation and close any remaining dialogs
            self._close_remaining_dialogs()
            return True
        
        return False
    
    def _collect_achievement_reward(self, reward_info: RewardInfo) -> bool:
        """Collect achievement rewards."""
        self.input_controller.click(*reward_info.position)
        time.sleep(0.5)
        
        # Look for claim achievement button
        claim_position = self._find_button(["claim_achievement_button.png"])
        if claim_position:
            self.input_controller.click(*claim_position)
            time.sleep(1.0)
            
            self._close_remaining_dialogs()
            return True
        
        return False
    
    def _collect_level_up_reward(self, reward_info: RewardInfo) -> bool:
        """Collect level up rewards."""
        self.input_controller.click(*reward_info.position)
        time.sleep(0.5)
        
        # Look for continue or OK button
        continue_position = self._find_button(self.common_buttons["continue"])
        if continue_position:
            self.input_controller.click(*continue_position)
            time.sleep(1.0)
            return True
        
        return False
    
    def _collect_gift_reward(self, reward_info: RewardInfo) -> bool:
        """Collect gift rewards."""
        self.input_controller.click(*reward_info.position)
        time.sleep(0.5)
        
        # Look for open gift or claim gift button
        gift_buttons = ["open_gift_button.png", "claim_gift_button.png"]
        gift_position = self._find_button(gift_buttons)
        
        if gift_position:
            self.input_controller.click(*gift_position)
            time.sleep(1.0)
            
            # Sometimes there's a second confirmation
            confirm_position = self._find_button(self.common_buttons["claim"])
            if confirm_position:
                self.input_controller.click(*confirm_position)
                time.sleep(0.5)
            
            self._close_remaining_dialogs()
            return True
        
        return False
    
    def _collect_generic_reward(self, reward_info: RewardInfo) -> bool:
        """Generic collection strategy for unknown reward types."""
        # Click on the reward
        self.input_controller.click(*reward_info.position)
        time.sleep(0.5)
        
        # Try common claim buttons
        claim_position = self._find_button(self.common_buttons["claim"])
        if claim_position:
            self.input_controller.click(*claim_position)
            time.sleep(1.0)
        
        # Try to close any remaining dialogs
        self._close_remaining_dialogs()
        return True
    
    def _find_button(self, button_templates: List[str]) -> Optional[Tuple[int, int]]:
        """Find a button from a list of possible templates."""
        for template in button_templates:
            position = self.template_matcher.find_template(template)
            if position:
                return position
        return None
    
    def _close_remaining_dialogs(self) -> None:
        """Close any remaining dialogs using common close buttons."""
        for _ in range(3):  # Try up to 3 times
            close_position = self._find_button(self.common_buttons["close"])
            if close_position:
                self.input_controller.click(*close_position)
                time.sleep(0.5)
            else:
                break
    
    def _take_error_screenshot(self, reward_type: str) -> str:
        """Take a screenshot when an error occurs."""
        import datetime
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"error_{reward_type}_{timestamp}.png"
        
        screenshot_path = self.input_controller.take_screenshot(filename)
        return screenshot_path
    
    def get_collection_summary(self, results: List[CollectionResult]) -> Dict:
        """Get a summary of collection results."""
        total = len(results)
        successful = sum(1 for r in results if r.success)
        failed = total - successful
        
        reward_types = {}
        for result in results:
            reward_type = result.reward_type
            if reward_type not in reward_types:
                reward_types[reward_type] = {"total": 0, "successful": 0}
            reward_types[reward_type]["total"] += 1
            if result.success:
                reward_types[reward_type]["successful"] += 1
        
        total_time = sum(r.collection_time for r in results)
        
        return {
            "total_rewards": total,
            "successful_collections": successful,
            "failed_collections": failed,
            "success_rate": (successful / total * 100) if total > 0 else 0,
            "reward_types": reward_types,
            "total_collection_time": total_time,
            "average_collection_time": (total_time / total) if total > 0 else 0
        }