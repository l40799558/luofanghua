"""
Navigation Engine Module

Main engine that coordinates all components for task execution with image recognition,
pathing, state detection, and action hooks.
"""

import time
import pyautogui
from typing import Dict, List, Any, Optional, Tuple
from .image_recognition import ImageRecognition
from .state_detector import StateDetector
from .task_parser import TaskParser
from .action_hooks import ActionHooks
from .error_recovery import ErrorRecovery, RecoveryStrategy
from .logger import TaskLogger
import logging


class NavigationEngine:
    """Main navigation engine for task execution."""
    
    def __init__(self, config: Dict[str, Any] = None):
        """
        Initialize navigation engine.
        
        Args:
            config: Configuration dictionary
        """
        self.config = config or {}
        self.logger = TaskLogger(
            log_level=self.config.get("log_level", logging.INFO),
            log_file=self.config.get("log_file"),
            enable_console=self.config.get("enable_console", True)
        )
        
        # Initialize components
        self.image_recognition = ImageRecognition(
            confidence_threshold=self.config.get("confidence_threshold", 0.8)
        )
        self.state_detector = StateDetector(self.image_recognition)
        self.task_parser = TaskParser()
        self.action_hooks = ActionHooks(self.image_recognition, self.state_detector)
        self.error_recovery = ErrorRecovery()
        
        # Engine state
        self.current_task: Optional[Dict[str, Any]] = None
        self.current_step_index: int = 0
        self.execution_stats: Dict[str, Any] = {
            "tasks_completed": 0,
            "tasks_failed": 0,
            "steps_completed": 0,
            "steps_failed": 0,
            "total_execution_time": 0.0
        }
        
        self.logger.logger.info("Navigation Engine initialized")
    
    def load_task(self, task_path: str) -> Dict[str, Any]:
        """
        Load and validate a task from file.
        
        Args:
            task_path: Path to task descriptor file
            
        Returns:
            Validated task descriptor
        """
        try:
            task_data = self.task_parser.parse_file(task_path)
            
            # Validate template paths if base path provided
            base_path = self.config.get("template_base_path")
            if base_path:
                missing_templates = self.task_parser.validate_template_paths(task_data, base_path)
                if missing_templates:
                    self.logger.logger.warning(f"Missing template files: {missing_templates}")
            
            self.logger.logger.info(f"Task loaded successfully: {task_data['name']}")
            return task_data
            
        except Exception as e:
            self.logger.logger.error(f"Failed to load task: {e}")
            raise
    
    def execute_task(self, task_data: Dict[str, Any]) -> bool:
        """
        Execute a complete task.
        
        Args:
            task_data: Task descriptor dictionary
            
        Returns:
            True if task completed successfully, False otherwise
        """
        start_time = time.time()
        
        try:
            self.current_task = task_data
            self.current_step_index = 0
            
            self.logger.start_task(task_data["name"], task_data)
            
            # Check if task is enabled
            if not task_data.get("enabled", True):
                self.logger.logger.warning(f"Task '{task_data['name']}' is disabled, skipping")
                self.logger.end_task(False, "Task is disabled")
                return False
            
            # Execute all steps
            for i, step in enumerate(task_data["steps"]):
                self.current_step_index = i
                
                if not step.get("enabled", True):
                    self.logger.logger.info(f"Step {i} '{step.get('name', 'unnamed')}' is disabled, skipping")
                    continue
                
                success = self.execute_step(step, i)
                if not success:
                    self.logger.end_step(False, "Step execution failed")
                    self.logger.end_task(False, f"Failed at step {i}")
                    self.execution_stats["tasks_failed"] += 1
                    return False
            
            # Task completed successfully
            execution_time = time.time() - start_time
            self.execution_stats["tasks_completed"] += 1
            self.execution_stats["total_execution_time"] += execution_time
            
            self.logger.end_task(True, f"Task completed in {execution_time:.2f}s")
            return True
            
        except Exception as e:
            self.logger.log_error(e, {"task": task_data.get("name")})
            self.logger.end_task(False, str(e))
            self.execution_stats["tasks_failed"] += 1
            return False
    
    def execute_step(self, step: Dict[str, Any], step_index: int) -> bool:
        """
        Execute a single step.
        
        Args:
            step: Step descriptor
            step_index: Step index
            
        Returns:
            True if step completed successfully, False otherwise
        """
        step_name = step.get("name", f"step_{step_index}")
        step_type = step["type"]
        
        self.logger.start_step(step_name, step)
        
        # Set up error recovery for this step
        self.error_recovery.set_retry_config(
            step_name, 
            step.get("retry_count", 3),
            step.get("retry_delays")
        )
        
        # Execute step with retry logic
        current_retry = 0
        max_retries = step.get("retry_count", 3)
        
        while current_retry <= max_retries:
            try:
                success = self._execute_step_type(step, step_index)
                
                if success:
                    self.execution_stats["steps_completed"] += 1
                    self.logger.end_step(True)
                    return True
                elif current_retry < max_retries:
                    # Handle retry
                    retry_delay = self.error_recovery.get_retry_delay(step_name, current_retry)
                    self.logger.log_retry(step_name, current_retry + 1, max_retries, retry_delay)
                    time.sleep(retry_delay)
                    current_retry += 1
                else:
                    # Max retries reached
                    self.execution_stats["steps_failed"] += 1
                    self.logger.end_step(False, "Max retries exceeded")
                    return False
                    
            except Exception as e:
                # Handle error with recovery
                recovery_result = self.error_recovery.handle_error(
                    e, step_name, 
                    {"current_retry": current_retry, "step": step}
                )
                
                if recovery_result["should_retry"] and current_retry < max_retries:
                    retry_delay = recovery_result["retry_delay"]
                    self.logger.log_retry(step_name, current_retry + 1, max_retries, retry_delay)
                    time.sleep(retry_delay)
                    current_retry += 1
                elif recovery_result["should_skip"]:
                    self.logger.logger.info(f"Skipping step '{step_name}' due to error recovery")
                    self.logger.end_step(True, "Step skipped")
                    return True
                elif recovery_result["should_abort"]:
                    self.logger.logger.error(f"Aborting task due to error in step '{step_name}'")
                    self.execution_stats["steps_failed"] += 1
                    self.logger.end_step(False, "Task aborted")
                    return False
                elif recovery_result["alternative_actions"]:
                    # Try alternative actions
                    for action in recovery_result["alternative_actions"]:
                        if self.error_recovery.execute_recovery_action(action, {"step": step}):
                            break
                    current_retry += 1
                else:
                    # No recovery option available
                    self.execution_stats["steps_failed"] += 1
                    self.logger.end_step(False, str(e))
                    return False
    
    def _execute_step_type(self, step: Dict[str, Any], step_index: int) -> bool:
        """
        Execute step based on its type.
        
        Args:
            step: Step descriptor
            step_index: Step index
            
        Returns:
            True if step executed successfully, False otherwise
        """
        step_type = step["type"]
        
        if step_type == "navigate":
            return self._execute_navigate_step(step)
        elif step_type == "click":
            return self._execute_click_step(step)
        elif step_type == "wait":
            return self._execute_wait_step(step)
        elif step_type == "action":
            return self._execute_action_step(step)
        elif step_type == "teleport":
            return self._execute_teleport_step(step)
        elif step_type == "delay":
            return self._execute_delay_step(step)
        else:
            self.logger.logger.error(f"Unknown step type: {step_type}")
            return False
    
    def _execute_navigate_step(self, step: Dict[str, Any]) -> bool:
        """Execute navigation step."""
        target = step["target"]
        method = step.get("method", "auto")
        confirm_arrival = step.get("confirm_arrival", True)
        arrival_timeout = step.get("arrival_timeout", 15.0)
        
        self.logger.log_navigation("navigate", target, False, f"method: {method}")
        
        try:
            if method == "template_click":
                # Navigate by clicking on template
                template_path = step.get("template")
                if template_path:
                    success = self.image_recognition.click_template(template_path)
                    if not success:
                        return False
                    time.sleep(step.get("wait_after", 1.0))
            
            elif method == "minimap":
                # Navigate using minimap
                minimap_template = step.get("minimap_template")
                if minimap_template:
                    success = self.image_recognition.click_template(
                        minimap_template, 
                        region=step.get("minimap_region")
                    )
                    if not success:
                        return False
                    time.sleep(step.get("wait_after", 1.0))
            
            elif method == "auto":
                # Automatic navigation (game-specific)
                # This would need to be customized based on the game
                # For now, try to find and click the target
                template_path = step.get("template")
                if template_path:
                    success = self.image_recognition.click_template(template_path)
                    if not success:
                        return False
                    time.sleep(step.get("wait_after", 1.0))
            
            # Confirm arrival if required
            if confirm_arrival:
                location_name = target
                if self.state_detector.wait_for_location(location_name, arrival_timeout):
                    self.logger.log_navigation("navigate", target, True, "Arrival confirmed")
                    return True
                else:
                    self.logger.log_navigation("navigate", target, False, "Arrival timeout")
                    return False
            
            self.logger.log_navigation("navigate", target, True)
            return True
            
        except Exception as e:
            self.logger.log_navigation("navigate", target, False, str(e))
            raise
    
    def _execute_click_step(self, step: Dict[str, Any]) -> bool:
        """Execute click step."""
        template_path = step["template"]
        button = step.get("button", "left")
        clicks = step.get("clicks", 1)
        offset = tuple(step.get("offset", [0, 0]))
        region = step.get("region")
        
        self.logger.log_action("click", {"template": template_path, "button": button}, False)
        
        try:
            success = self.image_recognition.click_template(
                template_path, button, clicks, offset, region
            )
            
            wait_after = step.get("wait_after", 0.5)
            if wait_after > 0:
                time.sleep(wait_after)
            
            self.logger.log_action("click", {"template": template_path}, success)
            return success
            
        except Exception as e:
            self.logger.log_action("click", {"template": template_path}, False, str(e))
            raise
    
    def _execute_wait_step(self, step: Dict[str, Any]) -> bool:
        """Execute wait step."""
        condition = step["condition"]
        timeout = step.get("timeout", 10.0)
        check_interval = step.get("check_interval", 0.5)
        
        self.logger.log_action("wait", {"condition": condition, "timeout": timeout}, False)
        
        try:
            if condition.get("type") == "state":
                state_name = condition["name"]
                success = self.state_detector.wait_for_state(state_name, timeout, check_interval)
            elif condition.get("type") == "location":
                location_name = condition["name"]
                success = self.state_detector.wait_for_location(location_name, timeout, check_interval)
            elif condition.get("type") == "template":
                template_path = condition["template"]
                result = self.image_recognition.wait_for_template(template_path, timeout, check_interval)
                success = result is not None
            else:
                # Simple delay
                time.sleep(timeout)
                success = True
            
            self.logger.log_action("wait", {"condition": condition}, success)
            return success
            
        except Exception as e:
            self.logger.log_action("wait", {"condition": condition}, False, str(e))
            raise
    
    def _execute_action_step(self, step: Dict[str, Any]) -> bool:
        """Execute action step."""
        action_name = step["name"]
        parameters = step.get("parameters", {})
        
        self.logger.log_action("action", {"name": action_name, "parameters": parameters}, False)
        
        try:
            success = self.action_hooks.execute_hook(action_name, parameters)
            
            wait_after = step.get("wait_after", 0.5)
            if wait_after > 0:
                time.sleep(wait_after)
            
            self.logger.log_action("action", {"name": action_name}, success)
            return success
            
        except Exception as e:
            self.logger.log_action("action", {"name": action_name}, False, str(e))
            raise
    
    def _execute_teleport_step(self, step: Dict[str, Any]) -> bool:
        """Execute teleport step."""
        destination = step["destination"]
        method = step.get("method", "menu")
        
        self.logger.log_navigation("teleport", destination, False, f"method: {method}")
        
        try:
            if method == "menu":
                # Open teleport menu
                teleport_key = step.get("teleport_key", 't')
                pyautogui.press(teleport_key)
                time.sleep(1.0)
                
                # Click destination
                template_path = step.get("template")
                if template_path:
                    success = self.image_recognition.click_template(template_path)
                    if not success:
                        return False
                    
                    # Confirm teleport
                    confirm_template = step.get("confirm_template")
                    if confirm_template:
                        success = self.image_recognition.click_template(confirm_template)
                        if not success:
                            return False
            
            elif method == "skill":
                # Use teleport skill
                skill_key = step.get("skill_key", 'b')
                pyautogui.press(skill_key)
                time.sleep(0.5)
            
            # Wait for teleport to complete
            wait_time = step.get("wait_time", 3.0)
            time.sleep(wait_time)
            
            # Confirm arrival if location templates are provided
            location_templates = step.get("location_templates")
            if location_templates:
                self.state_detector.register_location_templates(destination, location_templates)
                success = self.state_detector.wait_for_location(destination, 10.0)
                if not success:
                    self.logger.log_navigation("teleport", destination, False, "Arrival not confirmed")
                    return False
            
            self.logger.log_navigation("teleport", destination, True)
            return True
            
        except Exception as e:
            self.logger.log_navigation("teleport", destination, False, str(e))
            raise
    
    def _execute_delay_step(self, step: Dict[str, Any]) -> bool:
        """Execute delay step."""
        duration = step["duration"]
        self.logger.log_action("delay", {"duration": duration}, False)
        
        try:
            time.sleep(duration)
            self.logger.log_action("delay", {"duration": duration}, True)
            return True
        except Exception as e:
            self.logger.log_action("delay", {"duration": duration}, False, str(e))
            raise
    
    def register_state_templates(self, state_name: str, template_paths: List[str]):
        """Register state templates."""
        self.state_detector.register_state_templates(state_name, template_paths)
    
    def register_location_templates(self, location_name: str, template_paths: List[str]):
        """Register location templates."""
        self.state_detector.register_location_templates(location_name, template_paths)
    
    def register_action_hook(self, hook_name: str, hook_function):
        """Register custom action hook."""
        self.action_hooks.register_hook(hook_name, hook_function)
    
    def get_execution_stats(self) -> Dict[str, Any]:
        """Get execution statistics."""
        return self.execution_stats.copy()
    
    def reset_stats(self):
        """Reset execution statistics."""
        self.execution_stats = {
            "tasks_completed": 0,
            "tasks_failed": 0,
            "steps_completed": 0,
            "steps_failed": 0,
            "total_execution_time": 0.0
        }