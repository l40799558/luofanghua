"""
Error Recovery Module

Provides error handling, retry mechanisms, and recovery strategies for task execution.
"""

import time
import random
from typing import Dict, List, Any, Optional, Callable
from enum import Enum
import logging


class ErrorType(Enum):
    """Types of errors that can occur during task execution."""
    TEMPLATE_NOT_FOUND = "template_not_found"
    STATE_TIMEOUT = "state_timeout"
    CLICK_FAILED = "click_failed"
    NAVIGATION_FAILED = "navigation_failed"
    ACTION_FAILED = "action_failed"
    UNKNOWN_ERROR = "unknown_error"


class RecoveryStrategy(Enum):
    """Available recovery strategies."""
    RETRY = "retry"
    SKIP = "skip"
    ALTERNATIVE = "alternative"
    ABORT = "abort"


class ErrorRecovery:
    """Handles error recovery for task execution."""
    
    def __init__(self):
        """Initialize error recovery system."""
        self.logger = logging.getLogger(__name__)
        self.error_handlers: Dict[ErrorType, List[Callable]] = {}
        self.recovery_strategies: Dict[str, RecoveryStrategy] = {}
        self.max_retries: Dict[str, int] = {}
        self.retry_delays: Dict[str, List[float]] = {}
        
        # Register default error handlers
        self._register_default_handlers()
    
    def _register_default_handlers(self):
        """Register default error handlers."""
        self.register_error_handler(ErrorType.TEMPLATE_NOT_FOUND, [
            self._handle_template_not_found
        ])
        
        self.register_error_handler(ErrorType.STATE_TIMEOUT, [
            self._handle_state_timeout
        ])
        
        self.register_error_handler(ErrorType.CLICK_FAILED, [
            self._handle_click_failed
        ])
        
        self.register_error_handler(ErrorType.NAVIGATION_FAILED, [
            self._handle_navigation_failed
        ])
    
    def register_error_handler(self, error_type: ErrorType, 
                              handlers: List[Callable]):
        """
        Register error handlers for a specific error type.
        
        Args:
            error_type: Type of error
            handlers: List of handler functions
        """
        self.error_handlers[error_type] = handlers
        self.logger.info(f"Registered {len(handlers)} handlers for {error_type}")
    
    def set_recovery_strategy(self, step_name: str, strategy: RecoveryStrategy):
        """
        Set recovery strategy for a specific step.
        
        Args:
            step_name: Name of the step
            strategy: Recovery strategy to use
        """
        self.recovery_strategies[step_name] = strategy
        self.logger.info(f"Set recovery strategy for '{step_name}': {strategy}")
    
    def set_retry_config(self, step_name: str, max_retries: int, 
                        retry_delays: Optional[List[float]] = None):
        """
        Set retry configuration for a specific step.
        
        Args:
            step_name: Name of the step
            max_retries: Maximum number of retries
            retry_delays: List of delays between retries (seconds)
        """
        self.max_retries[step_name] = max_retries
        if retry_delays:
            self.retry_delays[step_name] = retry_delays
        else:
            # Default exponential backoff with jitter
            self.retry_delays[step_name] = [
                (2 ** i) + random.uniform(0, 0.5) for i in range(max_retries)
            ]
        
        self.logger.info(f"Set retry config for '{step_name}': {max_retries} retries")
    
    def handle_error(self, error: Exception, step_name: str, 
                    context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Handle an error that occurred during step execution.
        
        Args:
            error: The exception that occurred
            step_name: Name of the step where error occurred
            context: Additional context information
            
        Returns:
            Dictionary with recovery decision and actions
        """
        error_type = self._classify_error(error)
        context = context or {}
        
        self.logger.error(f"Error in step '{step_name}': {error} (type: {error_type})")
        
        # Get recovery strategy
        strategy = self.recovery_strategies.get(step_name, RecoveryStrategy.RETRY)
        
        # Get retry configuration
        current_retry = context.get("current_retry", 0)
        max_retries = self.max_retries.get(step_name, 3)
        
        recovery_result = {
            "error_type": error_type,
            "strategy": strategy,
            "should_retry": False,
            "should_skip": False,
            "should_abort": False,
            "retry_delay": 0.0,
            "alternative_actions": [],
            "message": ""
        }
        
        # Determine recovery action
        if strategy == RecoveryStrategy.RETRY and current_retry < max_retries:
            retry_delays = self.retry_delays.get(step_name, [1.0])
            retry_delay = retry_delays[min(current_retry, len(retry_delays) - 1)]
            
            recovery_result.update({
                "should_retry": True,
                "retry_delay": retry_delay,
                "message": f"Retrying step '{step_name}' (attempt {current_retry + 1}/{max_retries})"
            })
        
        elif strategy == RecoveryStrategy.SKIP:
            recovery_result.update({
                "should_skip": True,
                "message": f"Skipping step '{step_name}' due to error"
            })
        
        elif strategy == RecoveryStrategy.ABORT:
            recovery_result.update({
                "should_abort": True,
                "message": f"Aborting task due to error in step '{step_name}'"
            })
        
        elif strategy == RecoveryStrategy.ALTERNATIVE:
            alternative_actions = self._get_alternative_actions(error_type, step_name, context)
            recovery_result.update({
                "alternative_actions": alternative_actions,
                "message": f"Trying alternative actions for step '{step_name}'"
            })
        
        # Execute error handlers
        if error_type in self.error_handlers:
            for handler in self.error_handlers[error_type]:
                try:
                    handler_result = handler(error, step_name, context, recovery_result)
                    if handler_result:
                        recovery_result.update(handler_result)
                except Exception as e:
                    self.logger.error(f"Error handler failed: {e}")
        
        return recovery_result
    
    def _classify_error(self, error: Exception) -> ErrorType:
        """Classify error type based on exception."""
        error_message = str(error).lower()
        
        if "template" in error_message and ("not found" in error_message or "could not load" in error_message):
            return ErrorType.TEMPLATE_NOT_FOUND
        elif "timeout" in error_message or "timed out" in error_message:
            return ErrorType.STATE_TIMEOUT
        elif "click" in error_message and "failed" in error_message:
            return ErrorType.CLICK_FAILED
        elif "navigation" in error_message or "navigate" in error_message:
            return ErrorType.NAVIGATION_FAILED
        elif "action" in error_message:
            return ErrorType.ACTION_FAILED
        else:
            return ErrorType.UNKNOWN_ERROR
    
    def _handle_template_not_found(self, error: Exception, step_name: str,
                                  context: Dict[str, Any], recovery_result: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Handle template not found errors."""
        if recovery_result["strategy"] == RecoveryStrategy.ALTERNATIVE:
            # Try alternative templates if available
            alternative_templates = context.get("alternative_templates", [])
            if alternative_templates:
                return {
                    "alternative_actions": [
                        {"type": "try_template", "template": template}
                        for template in alternative_templates
                    ]
                }
        
        return None
    
    def _handle_state_timeout(self, error: Exception, step_name: str,
                            context: Dict[str, Any], recovery_result: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Handle state timeout errors."""
        # For timeouts, try refreshing the state or retrying with longer timeout
        if recovery_result["strategy"] == RecoveryStrategy.ALTERNATIVE:
            return {
                "alternative_actions": [
                    {"type": "refresh_state"},
                    {"type": "increase_timeout", "multiplier": 1.5}
                ]
            }
        
        return None
    
    def _handle_click_failed(self, error: Exception, step_name: str,
                           context: Dict[str, Any], recovery_result: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Handle click failures."""
        if recovery_result["strategy"] == RecoveryStrategy.ALTERNATIVE:
            return {
                "alternative_actions": [
                    {"type": "try_keyboard_shortcut"},
                    {"type": "move_mouse_and_retry"},
                    {"type": "click_with_offset", "offset": [10, 10]}
                ]
            }
        
        return None
    
    def _handle_navigation_failed(self, error: Exception, step_name: str,
                                context: Dict[str, Any], recovery_result: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Handle navigation failures."""
        if recovery_result["strategy"] == RecoveryStrategy.ALTERNATIVE:
            return {
                "alternative_actions": [
                    {"type": "try_teleport"},
                    {"type": "restart_navigation"},
                    {"type": "try_alternative_path"}
                ]
            }
        
        return None
    
    def _get_alternative_actions(self, error_type: ErrorType, step_name: str,
                                context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Get alternative actions for error recovery."""
        actions = []
        
        if error_type == ErrorType.TEMPLATE_NOT_FOUND:
            # Try alternative templates or regions
            alternative_templates = context.get("alternative_templates", [])
            for template in alternative_templates:
                actions.append({"type": "try_template", "template": template})
        
        elif error_type == ErrorType.STATE_TIMEOUT:
            # Try refreshing state or increasing timeout
            actions.append({"type": "refresh_state"})
            actions.append({"type": "increase_timeout", "multiplier": 1.5})
        
        elif error_type == ErrorType.CLICK_FAILED:
            # Try different click methods
            actions.append({"type": "try_keyboard_shortcut"})
            actions.append({"type": "move_mouse_and_retry"})
        
        return actions
    
    def execute_recovery_action(self, action: Dict[str, Any], 
                               context: Dict[str, Any] = None) -> bool:
        """
        Execute a recovery action.
        
        Args:
            action: Recovery action dictionary
            context: Execution context
            
        Returns:
            True if action executed successfully, False otherwise
        """
        action_type = action.get("type")
        
        try:
            if action_type == "try_template":
                # This would be handled by the calling code
                return True
            
            elif action_type == "refresh_state":
                # Move mouse slightly to refresh state
                import pyautogui
                pyautogui.moveRel(10, 10, duration=0.1)
                pyautogui.moveRel(-10, -10, duration=0.1)
                time.sleep(0.5)
                return True
            
            elif action_type == "increase_timeout":
                # This would be handled by the calling code
                return True
            
            elif action_type == "try_keyboard_shortcut":
                # Try keyboard shortcut instead of click
                import pyautogui
                pyautogui.press('space')  # Common interaction key
                time.sleep(0.5)
                return True
            
            elif action_type == "move_mouse_and_retry":
                # Move mouse to a different position and retry
                import pyautogui
                current_x, current_y = pyautogui.position()
                pyautogui.moveRel(50, 50, duration=0.2)
                time.sleep(0.2)
                pyautogui.moveTo(current_x, current_y, duration=0.2)
                return True
            
            else:
                self.logger.warning(f"Unknown recovery action type: {action_type}")
                return False
                
        except Exception as e:
            self.logger.error(f"Recovery action failed: {e}")
            return False
    
    def should_retry(self, step_name: str, current_retry: int) -> bool:
        """
        Check if a step should be retried.
        
        Args:
            step_name: Name of the step
            current_retry: Current retry attempt
            
        Returns:
            True if should retry, False otherwise
        """
        max_retries = self.max_retries.get(step_name, 3)
        return current_retry < max_retries
    
    def get_retry_delay(self, step_name: str, current_retry: int) -> float:
        """
        Get retry delay for a step.
        
        Args:
            step_name: Name of the step
            current_retry: Current retry attempt
            
        Returns:
            Delay in seconds
        """
        retry_delays = self.retry_delays.get(step_name, [1.0])
        return retry_delays[min(current_retry, len(retry_delays) - 1)]