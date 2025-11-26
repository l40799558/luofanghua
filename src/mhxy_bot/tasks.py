"""
Tasks module for MHXY Bot.

Handles execution of various in-game tasks and activities.
"""

from typing import List, Optional, Dict, Any
from enum import Enum
from .logger import get_logger
from .config import settings

logger = get_logger(__name__)


class TaskStatus(Enum):
    """Task execution status."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"


class Task:
    """Base class for game tasks."""
    
    def __init__(self, name: str, priority: int = 0):
        self.name = name
        self.priority = priority
        self.status = TaskStatus.PENDING
        logger.debug(f"Task created: {name} (priority: {priority})")
    
    def execute(self) -> bool:
        """
        Execute the task.
        
        Returns:
            True if task completed successfully, False otherwise
        """
        logger.info(f"Executing task: {self.name}")
        self.status = TaskStatus.IN_PROGRESS
        logger.warning(f"Task execution implementation pending: {self.name}")
        return False
    
    def validate(self) -> bool:
        """
        Validate task prerequisites.
        
        Returns:
            True if task can be executed, False otherwise
        """
        logger.debug(f"Validating task: {self.name}")
        return True
    
    def cleanup(self):
        """Perform cleanup after task execution."""
        logger.debug(f"Cleaning up task: {self.name}")


class TaskManager:
    """Manages task queue and execution."""
    
    def __init__(self):
        self.tasks: List[Task] = []
        self.current_task: Optional[Task] = None
        logger.info("TaskManager initialized")
    
    def add_task(self, task: Task):
        """
        Add a task to the queue.
        
        Args:
            task: Task to add
        """
        self.tasks.append(task)
        self.tasks.sort(key=lambda t: t.priority, reverse=True)
        logger.info(f"Task added: {task.name} (total tasks: {len(self.tasks)})")
    
    def execute_next(self) -> bool:
        """
        Execute the next task in the queue.
        
        Returns:
            True if task executed successfully, False otherwise
        """
        if not self.tasks:
            logger.info("No tasks in queue")
            return False
        
        self.current_task = self.tasks.pop(0)
        logger.info(f"Executing next task: {self.current_task.name}")
        
        if not self.current_task.validate():
            logger.warning(f"Task validation failed: {self.current_task.name}")
            self.current_task.status = TaskStatus.SKIPPED
            return False
        
        result = self.current_task.execute()
        
        if result:
            self.current_task.status = TaskStatus.COMPLETED
            logger.info(f"Task completed: {self.current_task.name}")
        else:
            self.current_task.status = TaskStatus.FAILED
            logger.error(f"Task failed: {self.current_task.name}")
        
        self.current_task.cleanup()
        return result
    
    def execute_all(self) -> Dict[str, int]:
        """
        Execute all tasks in the queue.
        
        Returns:
            Dictionary with execution statistics
        """
        logger.info(f"Executing all tasks (total: {len(self.tasks)})")
        stats = {
            "total": len(self.tasks),
            "completed": 0,
            "failed": 0,
            "skipped": 0
        }
        
        while self.tasks:
            result = self.execute_next()
            if self.current_task:
                if self.current_task.status == TaskStatus.COMPLETED:
                    stats["completed"] += 1
                elif self.current_task.status == TaskStatus.FAILED:
                    stats["failed"] += 1
                elif self.current_task.status == TaskStatus.SKIPPED:
                    stats["skipped"] += 1
        
        logger.info(f"All tasks executed: {stats}")
        return stats
    
    def clear_queue(self):
        """Clear all tasks from the queue."""
        count = len(self.tasks)
        self.tasks.clear()
        logger.info(f"Task queue cleared ({count} tasks removed)")
