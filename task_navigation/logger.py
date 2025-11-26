"""
Logger Module

Provides logging functionality for task navigation with different log levels
and output destinations.
"""

import logging
import sys
from pathlib import Path
from typing import Optional, Dict, Any
from datetime import datetime
import json


class TaskLogger:
    """Enhanced logger for task navigation with structured logging."""
    
    def __init__(self, name: str = "task_navigation", 
                 log_level: int = logging.INFO,
                 log_file: Optional[str] = None,
                 enable_console: bool = True):
        """
        Initialize task logger.
        
        Args:
            name: Logger name
            log_level: Logging level
            log_file: Optional log file path
            enable_console: Whether to enable console output
        """
        self.logger = logging.getLogger(name)
        self.logger.setLevel(log_level)
        
        # Clear existing handlers
        self.logger.handlers.clear()
        
        # Create formatters
        console_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        
        file_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s'
        )
        
        # Console handler
        if enable_console:
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setLevel(log_level)
            console_handler.setFormatter(console_formatter)
            self.logger.addHandler(console_handler)
        
        # File handler
        if log_file:
            log_path = Path(log_file)
            log_path.parent.mkdir(parents=True, exist_ok=True)
            
            file_handler = logging.FileHandler(log_file, encoding='utf-8')
            file_handler.setLevel(log_level)
            file_handler.setFormatter(file_formatter)
            self.logger.addHandler(file_handler)
        
        # Task execution tracking
        self.current_task: Optional[str] = None
        self.current_step: Optional[str] = None
        self.task_start_time: Optional[datetime] = None
        self.step_start_time: Optional[datetime] = None
        self.task_log: Dict[str, Any] = {}
    
    def start_task(self, task_name: str, task_data: Dict[str, Any] = None):
        """
        Start logging a new task.
        
        Args:
            task_name: Name of the task
            task_data: Task descriptor data
        """
        self.current_task = task_name
        self.task_start_time = datetime.now()
        self.task_log = {
            "task_name": task_name,
            "task_data": task_data or {},
            "start_time": self.task_start_time.isoformat(),
            "steps": [],
            "errors": [],
            "status": "running"
        }
        
        self.logger.info(f"Starting task: {task_name}")
        if task_data:
            self.logger.debug(f"Task data: {json.dumps(task_data, indent=2)}")
    
    def end_task(self, success: bool = True, message: str = ""):
        """
        End current task logging.
        
        Args:
            success: Whether task completed successfully
            message: Optional completion message
        """
        if not self.current_task:
            return
        
        end_time = datetime.now()
        duration = (end_time - self.task_start_time).total_seconds() if self.task_start_time else 0
        
        self.task_log.update({
            "end_time": end_time.isoformat(),
            "duration": duration,
            "status": "completed" if success else "failed",
            "message": message
        })
        
        if success:
            self.logger.info(f"Task '{self.current_task}' completed successfully in {duration:.2f}s")
        else:
            self.logger.error(f"Task '{self.current_task}' failed after {duration:.2f}s: {message}")
        
        # Save task log to file
        self._save_task_log()
        
        self.current_task = None
        self.task_start_time = None
    
    def start_step(self, step_name: str, step_data: Dict[str, Any] = None):
        """
        Start logging a new step.
        
        Args:
            step_name: Name of the step
            step_data: Step descriptor data
        """
        self.current_step = step_name
        self.step_start_time = datetime.now()
        
        step_log = {
            "step_name": step_name,
            "step_data": step_data or {},
            "start_time": self.step_start_time.isoformat(),
            "status": "running"
        }
        
        if self.current_task:
            self.task_log["steps"].append(step_log)
        
        self.logger.info(f"Starting step: {step_name}")
        if step_data:
            self.logger.debug(f"Step data: {json.dumps(step_data, indent=2)}")
    
    def end_step(self, success: bool = True, message: str = ""):
        """
        End current step logging.
        
        Args:
            success: Whether step completed successfully
            message: Optional completion message
        """
        if not self.current_step or not self.task_log["steps"]:
            return
        
        end_time = datetime.now()
        duration = (end_time - self.step_start_time).total_seconds() if self.step_start_time else 0
        
        # Update the last step in the log
        step_log = self.task_log["steps"][-1]
        step_log.update({
            "end_time": end_time.isoformat(),
            "duration": duration,
            "status": "completed" if success else "failed",
            "message": message
        })
        
        if success:
            self.logger.info(f"Step '{self.current_step}' completed successfully in {duration:.2f}s")
        else:
            self.logger.error(f"Step '{self.current_step}' failed after {duration:.2f}s: {message}")
        
        self.current_step = None
        self.step_start_time = None
    
    def log_error(self, error: Exception, context: Dict[str, Any] = None):
        """
        Log an error with context.
        
        Args:
            error: Exception that occurred
            context: Additional context information
        """
        error_log = {
            "timestamp": datetime.now().isoformat(),
            "error_type": type(error).__name__,
            "error_message": str(error),
            "context": context or {},
            "task": self.current_task,
            "step": self.current_step
        }
        
        self.task_log["errors"].append(error_log)
        
        context_str = f" (context: {context})" if context else ""
        self.logger.error(f"Error in task '{self.current_task}', step '{self.current_step}': {error}{context_str}")
    
    def log_retry(self, step_name: str, attempt: int, max_attempts: int, delay: float):
        """
        Log a retry attempt.
        
        Args:
            step_name: Name of the step being retried
            attempt: Current attempt number
            max_attempts: Maximum number of attempts
            delay: Delay before retry
        """
        self.logger.warning(f"Retrying step '{step_name}' (attempt {attempt}/{max_attempts}) after {delay:.2f}s delay")
    
    def log_navigation(self, action: str, target: str, success: bool, details: str = ""):
        """
        Log navigation actions.
        
        Args:
            action: Type of navigation action
            target: Target location/object
            success: Whether action was successful
            details: Additional details
        """
        status = "successfully" if success else "failed"
        details_str = f" - {details}" if details else ""
        self.logger.info(f"Navigation {action} to '{target}' {status}{details_str}")
    
    def log_action(self, action_name: str, parameters: Dict[str, Any], success: bool, message: str = ""):
        """
        Log action execution.
        
        Args:
            action_name: Name of the action
            parameters: Action parameters
            success: Whether action was successful
            message: Optional message
        """
        status = "successfully" if success else "failed"
        params_str = f" with params {parameters}" if parameters else ""
        message_str = f" - {message}" if message else ""
        
        self.logger.info(f"Action '{action_name}' executed {status}{params_str}{message_str}")
    
    def log_state_change(self, from_state: str, to_state: str, context: str = ""):
        """
        Log state changes.
        
        Args:
            from_state: Previous state
            to_state: New state
            context: Additional context
        """
        context_str = f" ({context})" if context else ""
        self.logger.debug(f"State change: {from_state} -> {to_state}{context_str}")
    
    def log_template_match(self, template_path: str, position: tuple, confidence: float):
        """
        Log template matching results.
        
        Args:
            template_path: Path to template
            position: Match position (x, y)
            confidence: Match confidence
        """
        self.logger.debug(f"Template match: {template_path} at {position} with confidence {confidence:.3f}")
    
    def _save_task_log(self):
        """Save task log to JSON file."""
        try:
            if not self.task_log:
                return
            
            # Create logs directory if it doesn't exist
            logs_dir = Path("logs")
            logs_dir.mkdir(exist_ok=True)
            
            # Generate filename with timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"task_{self.current_task}_{timestamp}.json"
            filepath = logs_dir / filename
            
            # Save log file
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(self.task_log, f, indent=2, ensure_ascii=False)
            
            self.logger.debug(f"Task log saved to: {filepath}")
            
        except Exception as e:
            self.logger.error(f"Failed to save task log: {e}")
    
    def get_task_summary(self) -> Dict[str, Any]:
        """
        Get summary of current or last task.
        
        Args:
            task_name: Optional task name (uses current if None)
            
        Returns:
            Task summary dictionary
        """
        if not self.task_log:
            return {}
        
        summary = {
            "task_name": self.task_log.get("task_name"),
            "status": self.task_log.get("status"),
            "duration": self.task_log.get("duration", 0),
            "total_steps": len(self.task_log.get("steps", [])),
            "completed_steps": len([s for s in self.task_log.get("steps", []) if s.get("status") == "completed"]),
            "failed_steps": len([s for s in self.task_log.get("steps", []) if s.get("status") == "failed"]),
            "total_errors": len(self.task_log.get("errors", []))
        }
        
        return summary
    
    def set_level(self, level: int):
        """
        Set logging level.
        
        Args:
            level: Logging level
        """
        self.logger.setLevel(level)
        for handler in self.logger.handlers:
            handler.setLevel(level)