"""Base task class for all automation tasks."""

import time
from abc import ABC, abstractmethod
from typing import Optional, Dict, Any
from dataclasses import dataclass
from loguru import logger

from core.template import TemplateMatcher
from core.input import InputController
from core.logger import get_logger


@dataclass
class TaskResult:
    """Result of a task execution."""
    success: bool
    task_name: str
    duration: float = 0.0
    error_message: Optional[str] = None
    screenshot_path: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


class BaseTask(ABC):
    """Base class for all automation tasks."""
    
    def __init__(self, name: Optional[str] = None, timeout: float = 30.0):
        self.name = name or self.__class__.__name__
        self.timeout = timeout
        self.template_matcher = TemplateMatcher()
        self.input_controller = InputController()
        self.logger = get_logger()
        self.start_time: Optional[float] = None
        self.end_time: Optional[float] = None
    
    def execute(self) -> TaskResult:
        """
        Execute the task and return the result.
        
        Returns:
            TaskResult indicating success or failure
        """
        self.start_time = time.time()
        
        try:
            self.logger.log_task_start(self.name)
            
            # Pre-execution setup
            self._setup()
            
            # Execute the main task logic
            success = self._execute_task()
            
            # Post-execution cleanup
            self._cleanup()
            
            self.end_time = time.time()
            duration = self.end_time - self.start_time
            
            if success:
                self.logger.log_task_success(self.name, duration)
                return TaskResult(
                    success=True,
                    task_name=self.name,
                    duration=duration,
                    metadata=self._get_metadata()
                )
            else:
                error_msg = "Task execution returned False"
                self.logger.log_task_failure(self.name, error_msg)
                screenshot_path = self._take_error_screenshot()
                
                return TaskResult(
                    success=False,
                    task_name=self.name,
                    duration=duration,
                    error_message=error_msg,
                    screenshot_path=screenshot_path,
                    metadata=self._get_metadata()
                )
                
        except Exception as e:
            self.end_time = time.time()
            duration = self.end_time - self.start_time
            error_msg = f"Exception during task execution: {str(e)}"
            self.logger.log_task_failure(self.name, error_msg)
            screenshot_path = self._take_error_screenshot()
            
            return TaskResult(
                success=False,
                task_name=self.name,
                duration=duration,
                error_message=error_msg,
                screenshot_path=screenshot_path,
                metadata=self._get_metadata()
            )
    
    @abstractmethod
    def _execute_task(self) -> bool:
        """
        Main task execution logic.
        
        Returns:
            True if task completed successfully, False otherwise
        """
        pass
    
    def _setup(self) -> None:
        """Setup before task execution. Override if needed."""
        pass
    
    def _cleanup(self) -> None:
        """Cleanup after task execution. Override if needed."""
        pass
    
    def _get_metadata(self) -> Optional[Dict[str, Any]]:
        """Get task-specific metadata. Override if needed."""
        return None
    
    def _take_error_screenshot(self) -> Optional[str]:
        """Take a screenshot when an error occurs."""
        try:
            import datetime
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"error_{self.name}_{timestamp}.png"
            
            screenshot_path = self.input_controller.take_screenshot(filename)
            return screenshot_path
        except Exception as e:
            logger.error(f"Failed to take error screenshot: {e}")
            return None
    
    def get_name(self) -> str:
        """Get the task name."""
        return self.name
    
    def get_timeout(self) -> float:
        """Get the task timeout."""
        return self.timeout
    
    def set_timeout(self, timeout: float) -> None:
        """Set the task timeout."""
        self.timeout = timeout
    
    def wait_for_template(self, template_name: str, timeout: Optional[float] = None) -> bool:
        """
        Wait for a template to appear.
        
        Args:
            template_name: Name of the template to wait for
            timeout: Timeout in seconds (uses task timeout if None)
            
        Returns:
            True if template appeared, False otherwise
        """
        if timeout is None:
            timeout = self.timeout
            
        position = self.template_matcher.wait_for_template(template_name, timeout)
        return position is not None
    
    def click_template(self, template_name: str, timeout: Optional[float] = None) -> bool:
        """
        Find and click a template.
        
        Args:
            template_name: Name of the template to click
            timeout: Timeout in seconds (uses task timeout if None)
            
        Returns:
            True if template was found and clicked, False otherwise
        """
        if timeout is None:
            timeout = self.timeout
            
        position = self.template_matcher.wait_for_template(template_name, timeout)
        if position:
            self.input_controller.click(*position)
            return True
        return False
    
    def type_text_with_delay(self, text: str, field_template: str = None) -> bool:
        """
        Type text into a field with optional field detection.
        
        Args:
            text: Text to type
            field_template: Optional template for the text field
            
        Returns:
            True if typing was successful, False otherwise
        """
        if field_template:
            position = self.template_matcher.find_template(field_template)
            if position:
                self.input_controller.click(*position)
                time.sleep(0.5)
        
        self.input_controller.type_text(text)
        return True
    
    def is_template_visible(self, template_name: str) -> bool:
        """
        Check if a template is currently visible.
        
        Args:
            template_name: Name of the template to check
            
        Returns:
            True if template is visible, False otherwise
        """
        return self.template_matcher.is_template_visible(template_name)


class RetryableTask(BaseTask):
    """Base task class with retry functionality."""
    
    def __init__(self, name: Optional[str] = None, timeout: float = 30.0, max_retries: int = 3):
        super().__init__(name, timeout)
        self.max_retries = max_retries
    
    def execute(self) -> TaskResult:
        """Execute task with retry logic."""
        last_result = None
        
        for attempt in range(self.max_retries + 1):
            if attempt > 0:
                logger.info(f"Retrying task '{self.name}' (attempt {attempt + 1}/{self.max_retries + 1})")
                time.sleep(2.0)  # Wait before retry
            
            last_result = super().execute()
            
            if last_result.success:
                if attempt > 0:
                    logger.info(f"Task '{self.name}' succeeded on attempt {attempt + 1}")
                return last_result
        
        logger.error(f"Task '{self.name}' failed after {self.max_retries + 1} attempts")
        return last_result


class ConditionalTask(BaseTask):
    """Base task class that only executes if a condition is met."""
    
    def __init__(self, name: Optional[str] = None, timeout: float = 30.0):
        super().__init__(name, timeout)
    
    def execute(self) -> TaskResult:
        """Execute task only if condition is met."""
        if not self._should_execute():
            logger.info(f"Skipping task '{self.name}' - condition not met")
            return TaskResult(
                success=True,
                task_name=self.name,
                duration=0.0,
                metadata={"skipped": True, "reason": "Condition not met"}
            )
        
        return super().execute()
    
    @abstractmethod
    def _should_execute(self) -> bool:
        """
        Check if the task should execute.
        
        Returns:
            True if task should execute, False otherwise
        """
        pass