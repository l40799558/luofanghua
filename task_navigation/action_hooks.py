"""
Action Hooks Module

Provides hooks for task-specific actions like interactions, battles, and resource gathering.
"""

import time
import pyautogui
from typing import Dict, List, Any, Callable, Optional
from .image_recognition import ImageRecognition
from .state_detector import StateDetector
import logging


class ActionHooks:
    """Manages task-specific action hooks."""
    
    def __init__(self, image_recognition: ImageRecognition, state_detector: StateDetector):
        """
        Initialize action hooks.
        
        Args:
            image_recognition: ImageRecognition instance
            state_detector: StateDetector instance
        """
        self.image_recognition = image_recognition
        self.state_detector = state_detector
        self.logger = logging.getLogger(__name__)
        self.hooks: Dict[str, Callable] = {}
        self.action_templates: Dict[str, List[str]] = {}
        
        # Register built-in hooks
        self._register_builtin_hooks()
    
    def _register_builtin_hooks(self):
        """Register built-in action hooks."""
        self.register_hook("dialog_interact", self._dialog_interact)
        self.register_hook("start_battle", self._start_battle)
        self.register_hook("gather_resource", self._gather_resource)
        self.register_hook("use_skill", self._use_skill)
        self.register_hook("open_inventory", self._open_inventory)
        self.register_hook("close_dialog", self._close_dialog)
        self.register_hook("accept_quest", self._accept_quest)
        self.register_hook("turn_in_quest", self._turn_in_quest)
    
    def register_hook(self, hook_name: str, hook_function: Callable):
        """
        Register a custom action hook.
        
        Args:
            hook_name: Name of the hook
            hook_function: Function to execute for this hook
        """
        self.hooks[hook_name] = hook_function
        self.logger.info(f"Registered action hook: {hook_name}")
    
    def register_action_templates(self, action_name: str, template_paths: List[str]):
        """
        Register template images for a specific action.
        
        Args:
            action_name: Name of the action
            template_paths: List of template image paths
        """
        self.action_templates[action_name] = template_paths
        self.logger.info(f"Registered {len(template_paths)} templates for action '{action_name}'")
    
    def execute_hook(self, hook_name: str, parameters: Dict[str, Any] = None) -> bool:
        """
        Execute a registered action hook.
        
        Args:
            hook_name: Name of the hook to execute
            parameters: Parameters to pass to the hook function
            
        Returns:
            True if hook executed successfully, False otherwise
        """
        if hook_name not in self.hooks:
            self.logger.error(f"Hook not found: {hook_name}")
            return False
        
        try:
            parameters = parameters or {}
            result = self.hooks[hook_name](**parameters)
            self.logger.info(f"Hook '{hook_name}' executed successfully")
            return result
        except Exception as e:
            self.logger.error(f"Hook '{hook_name}' execution failed: {e}")
            return False
    
    def _dialog_interact(self, dialog_option: Optional[str] = None, 
                        wait_time: float = 1.0) -> bool:
        """
        Handle dialog interactions.
        
        Args:
            dialog_option: Template path for dialog option to click
            wait_time: Time to wait after interaction
            
        Returns:
            True if successful, False otherwise
        """
        try:
            if dialog_option:
                success = self.image_recognition.click_template(dialog_option)
                if success:
                    time.sleep(wait_time)
                    return True
                return False
            else:
                # Default dialog interaction - press space or click continue
                pyautogui.press('space')
                time.sleep(wait_time)
                return True
        except Exception as e:
            self.logger.error(f"Dialog interaction failed: {e}")
            return False
    
    def _start_battle(self, target_template: Optional[str] = None,
                     auto_battle: bool = True) -> bool:
        """
        Start or engage in battle.
        
        Args:
            target_template: Template path for target to attack
            auto_battle: Whether to enable auto-battle mode
            
        Returns:
            True if battle started successfully, False otherwise
        """
        try:
            if target_template:
                # Click on target
                success = self.image_recognition.click_template(target_template)
                if not success:
                    return False
                
                time.sleep(0.5)
            
            # Attack key (commonly '1' or space)
            pyautogui.press('1')
            time.sleep(0.5)
            
            if auto_battle:
                # Enable auto-battle if available
                pyautogui.press('z')  # Common auto-battle key
            
            return True
        except Exception as e:
            self.logger.error(f"Battle start failed: {e}")
            return False
    
    def _gather_resource(self, resource_template: str, 
                        gather_time: float = 3.0) -> bool:
        """
        Gather resources from nodes.
        
        Args:
            resource_template: Template path for resource node
            gather_time: Time to wait for gathering to complete
            
        Returns:
            True if gathering started successfully, False otherwise
        """
        try:
            # Click on resource node
            success = self.image_recognition.click_template(resource_template)
            if not success:
                return False
            
            # Wait for gathering to complete
            time.sleep(gather_time)
            
            return True
        except Exception as e:
            self.logger.error(f"Resource gathering failed: {e}")
            return False
    
    def _use_skill(self, skill_key: str = '1', 
                  target_template: Optional[str] = None) -> bool:
        """
        Use a skill or ability.
        
        Args:
            skill_key: Keyboard key for the skill
            target_template: Optional target template to click first
            
        Returns:
            True if skill used successfully, False otherwise
        """
        try:
            if target_template:
                success = self.image_recognition.click_template(target_template)
                if not success:
                    return False
                time.sleep(0.3)
            
            pyautogui.press(skill_key)
            time.sleep(0.5)
            
            return True
        except Exception as e:
            self.logger.error(f"Skill use failed: {e}")
            return False
    
    def _open_inventory(self, inventory_key: str = 'i') -> bool:
        """
        Open inventory interface.
        
        Args:
            inventory_key: Keyboard key to open inventory
            
        Returns:
            True if inventory opened, False otherwise
        """
        try:
            pyautogui.press(inventory_key)
            time.sleep(1.0)
            
            # Check if inventory is open (you might want to add state detection here)
            return True
        except Exception as e:
            self.logger.error(f"Failed to open inventory: {e}")
            return False
    
    def _close_dialog(self, close_key: str = 'escape') -> bool:
        """
        Close current dialog or interface.
        
        Args:
            close_key: Keyboard key to close dialog
            
        Returns:
            True if dialog closed, False otherwise
        """
        try:
            pyautogui.press(close_key)
            time.sleep(0.5)
            return True
        except Exception as e:
            self.logger.error(f"Failed to close dialog: {e}")
            return False
    
    def _accept_quest(self, accept_template: Optional[str] = None) -> bool:
        """
        Accept a quest.
        
        Args:
            accept_template: Template path for accept button
            
        Returns:
            True if quest accepted, False otherwise
        """
        try:
            if accept_template:
                success = self.image_recognition.click_template(accept_template)
                if success:
                    time.sleep(1.0)
                    return True
            else:
                # Default quest accept - press F or click accept
                pyautogui.press('f')
                time.sleep(1.0)
                return True
        except Exception as e:
            self.logger.error(f"Quest accept failed: {e}")
            return False
    
    def _turn_in_quest(self, turn_in_template: Optional[str] = None) -> bool:
        """
        Turn in a completed quest.
        
        Args:
            turn_in_template: Template path for turn-in button
            
        Returns:
            True if quest turned in, False otherwise
        """
        try:
            if turn_in_template:
                success = self.image_recognition.click_template(turn_in_template)
                if success:
                    time.sleep(1.0)
                    return True
            else:
                # Default quest turn-in - press F or click turn-in
                pyautogui.press('f')
                time.sleep(1.0)
                return True
        except Exception as e:
            self.logger.error(f"Quest turn-in failed: {e}")
            return False
    
    def chain_actions(self, actions: List[Dict[str, Any]]) -> bool:
        """
        Execute a chain of actions.
        
        Args:
            actions: List of action dictionaries with 'hook' and 'parameters'
            
        Returns:
            True if all actions executed successfully, False otherwise
        """
        for i, action in enumerate(actions):
            hook_name = action.get("hook")
            parameters = action.get("parameters", {})
            
            if not hook_name:
                self.logger.error(f"Action {i} missing 'hook' field")
                return False
            
            success = self.execute_hook(hook_name, parameters)
            if not success:
                self.logger.error(f"Action {i} '{hook_name}' failed")
                return False
            
            # Wait between actions if specified
            wait_time = action.get("wait_after", 0.5)
            if wait_time > 0:
                time.sleep(wait_time)
        
        return True
    
    def wait_for_action_complete(self, action_name: str,
                                 timeout: float = 10.0,
                                 check_interval: float = 0.5) -> bool:
        """
        Wait for an action to complete based on state detection.
        
        Args:
            action_name: Name of the action
            timeout: Maximum wait time
            check_interval: Time between checks
            
        Returns:
            True if action completed, False if timeout
        """
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            # Check if action-specific state is no longer active
            # This would need to be customized based on your game
            # For now, just wait the specified time
            time.sleep(check_interval)
        
        return True