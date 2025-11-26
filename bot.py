"""Main bot orchestrator for full-cycle automation."""

import time
import signal
import sys
import os
from typing import List, Optional, Dict, Any
from dataclasses import dataclass
from loguru import logger

from core.template import TemplateMatcher
from core.input import InputController
from core.logger import get_logger, setup_logging
from rewards.detector import RewardDetector
from rewards.collector import RewardCollector
from tasks.base import BaseTask, TaskResult
from tasks.login import LoginTask


@dataclass
class BotConfig:
    """Configuration for the bot."""
    template_dir: str = "templates"
    screenshot_dir: str = "screenshots"
    log_dir: str = "logs"
    log_level: str = "INFO"
    min_delay: float = 0.5
    max_delay: float = 2.0
    reward_check_interval: float = 5.0
    max_reward_wait_time: float = 30.0
    graceful_shutdown_timeout: float = 10.0


@dataclass
class ExecutionSummary:
    """Summary of bot execution."""
    total_tasks: int
    successful_tasks: int
    failed_tasks: int
    total_rewards: int
    collected_rewards: int
    total_duration: float
    task_results: List[TaskResult]
    reward_results: List[Any]  # CollectionResult objects


class Bot:
    """Main bot orchestrator that manages the full automation cycle."""
    
    def __init__(self, config: Optional[BotConfig] = None):
        self.config = config or BotConfig()
        self._setup_logging()
        
        # Initialize components
        self.template_matcher = TemplateMatcher(
            template_dir=self.config.template_dir,
            confidence=0.8
        )
        self.input_controller = InputController(
            min_delay=self.config.min_delay,
            max_delay=self.config.max_delay
        )
        self.logger = get_logger()
        
        # Initialize reward components
        self.reward_detector = RewardDetector(self.template_matcher)
        self.reward_collector = RewardCollector(
            self.template_matcher,
            self.config.screenshot_dir
        )
        
        # Execution state
        self.running = False
        self.shutdown_requested = False
        self.task_queue: List[BaseTask] = []
        self.execution_results: List[TaskResult] = []
        self.reward_results: List[Any] = []
        
        # Setup signal handlers for graceful shutdown
        self._setup_signal_handlers()
        
        # Ensure directories exist
        self._ensure_directories()
    
    def _setup_logging(self) -> None:
        """Setup logging configuration."""
        setup_logging(self.config.log_dir, self.config.log_level)
    
    def _setup_signal_handlers(self) -> None:
        """Setup signal handlers for graceful shutdown."""
        def signal_handler(signum, frame):
            logger.info(f"Received signal {signum}, initiating graceful shutdown")
            self.request_shutdown()
        
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
    
    def _ensure_directories(self) -> None:
        """Ensure required directories exist."""
        directories = [
            self.config.template_dir,
            self.config.screenshot_dir,
            self.config.log_dir
        ]
        
        for directory in directories:
            os.makedirs(directory, exist_ok=True)
    
    def add_task(self, task: BaseTask) -> None:
        """Add a task to the execution queue."""
        self.task_queue.append(task)
        logger.info(f"Added task to queue: {task.get_name()}")
    
    def add_tasks(self, tasks: List[BaseTask]) -> None:
        """Add multiple tasks to the execution queue."""
        for task in tasks:
            self.add_task(task)
    
    def clear_tasks(self) -> None:
        """Clear all tasks from the queue."""
        self.task_queue.clear()
        logger.info("Task queue cleared")
    
    def run_full_cycle(self, include_rewards: bool = True) -> ExecutionSummary:
        """
        Run the complete automation cycle with default task queue.
        
        Args:
            include_rewards: Whether to include reward collection
            
        Returns:
            ExecutionSummary with results
        """
        # Create default task queue
        self.clear_tasks()
        self.add_tasks(self._get_default_task_queue())
        
        return self.run(include_rewards)
    
    def run(self, include_rewards: bool = True) -> ExecutionSummary:
        """
        Run the bot with the current task queue.
        
        Args:
            include_rewards: Whether to include reward collection
            
        Returns:
            ExecutionSummary with results
        """
        start_time = time.time()
        self.running = True
        self.shutdown_requested = False
        
        logger.info("=" * 60)
        logger.info("STARTING BOT EXECUTION")
        logger.info("=" * 60)
        logger.info(f"Task queue size: {len(self.task_queue)}")
        logger.info(f"Include rewards: {include_rewards}")
        
        try:
            # Execute all tasks
            self._execute_tasks()
            
            # Collect rewards if requested
            if include_rewards and not self.shutdown_requested:
                self._collect_rewards()
            
        except Exception as e:
            logger.error(f"Fatal error during execution: {e}")
            self._take_error_screenshot("fatal_error")
        
        finally:
            self.running = False
            total_duration = time.time() - start_time
            
            # Generate summary
            summary = self._generate_summary(total_duration)
            
            # Log summary
            self.logger.log_summary(
                total_tasks=summary.total_tasks,
                successful_tasks=summary.successful_tasks,
                failed_tasks=summary.failed_tasks,
                total_rewards=summary.total_rewards,
                collected_rewards=summary.collected_rewards,
                duration=total_duration
            )
            
            return summary
    
    def _execute_tasks(self) -> None:
        """Execute all tasks in the queue."""
        logger.info("Starting task execution")
        
        for i, task in enumerate(self.task_queue):
            if self.shutdown_requested:
                logger.info("Shutdown requested, stopping task execution")
                break
            
            logger.info(f"Executing task {i + 1}/{len(self.task_queue)}: {task.get_name()}")
            
            try:
                result = task.execute()
                self.execution_results.append(result)
                
                if not result.success:
                    logger.warning(f"Task failed: {task.get_name()} - {result.error_message}")
                
                # Check for rewards between tasks
                if not self.shutdown_requested:
                    self._check_for_rewards()
                
            except Exception as e:
                logger.error(f"Exception executing task {task.get_name()}: {e}")
                error_result = TaskResult(
                    success=False,
                    task_name=task.get_name(),
                    error_message=f"Exception: {str(e)}"
                )
                self.execution_results.append(error_result)
        
        logger.info("Task execution completed")
    
    def _collect_rewards(self) -> None:
        """Collect all available rewards."""
        logger.info("Starting reward collection")
        
        try:
            # Collect all rewards with timeout
            results = self.reward_collector.collect_all_rewards(
                timeout=self.config.max_reward_wait_time
            )
            self.reward_results.extend(results)
            
            # Log collection summary
            summary = self.reward_collector.get_collection_summary(results)
            logger.info(f"Reward collection summary: {summary}")
            
        except Exception as e:
            logger.error(f"Error during reward collection: {e}")
            self._take_error_screenshot("reward_collection_error")
    
    def _check_for_rewards(self) -> None:
        """Check for rewards and collect them if found."""
        try:
            rewards = self.reward_detector.detect_rewards()
            if rewards:
                logger.info(f"Found {len(rewards)} rewards during task execution")
                
                # Collect the found rewards
                for reward in rewards:
                    if self.shutdown_requested:
                        break
                    
                    result = self.reward_collector.collect_reward(reward)
                    self.reward_results.append(result)
                    
        except Exception as e:
            logger.warning(f"Error checking for rewards: {e}")
    
    def _get_default_task_queue(self) -> List[BaseTask]:
        """Get the default task queue."""
        return [
            LoginTask(),
            # Add more default tasks here as needed
        ]
    
    def _generate_summary(self, total_duration: float) -> ExecutionSummary:
        """Generate execution summary."""
        total_tasks = len(self.execution_results)
        successful_tasks = sum(1 for r in self.execution_results if r.success)
        failed_tasks = total_tasks - successful_tasks
        
        total_rewards = len(self.reward_results)
        collected_rewards = sum(1 for r in self.reward_results if r.success)
        
        return ExecutionSummary(
            total_tasks=total_tasks,
            successful_tasks=successful_tasks,
            failed_tasks=failed_tasks,
            total_rewards=total_rewards,
            collected_rewards=collected_rewards,
            total_duration=total_duration,
            task_results=self.execution_results,
            reward_results=self.reward_results
        )
    
    def request_shutdown(self) -> None:
        """Request graceful shutdown."""
        self.shutdown_requested = True
        logger.info("Shutdown requested")
    
    def stop(self) -> None:
        """Force stop the bot immediately."""
        logger.info("Force stopping bot")
        self.running = False
        self.shutdown_requested = True
    
    def _take_error_screenshot(self, context: str) -> None:
        """Take a screenshot for error context."""
        try:
            import datetime
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"error_{context}_{timestamp}.png"
            
            screenshot_path = self.input_controller.take_screenshot(filename)
            logger.error(f"Error screenshot saved: {screenshot_path}")
        except Exception as e:
            logger.error(f"Failed to take error screenshot: {e}")
    
    def get_status(self) -> Dict[str, Any]:
        """Get current bot status."""
        return {
            "running": self.running,
            "shutdown_requested": self.shutdown_requested,
            "task_queue_size": len(self.task_queue),
            "completed_tasks": len(self.execution_results),
            "collected_rewards": sum(1 for r in self.reward_results if r.success),
            "config": {
                "template_dir": self.config.template_dir,
                "screenshot_dir": self.config.screenshot_dir,
                "log_level": self.config.log_level
            }
        }


# Convenience function for quick usage
def run_bot(include_rewards: bool = True, config: Optional[BotConfig] = None) -> ExecutionSummary:
    """
    Convenience function to run the bot with default settings.
    
    Args:
        include_rewards: Whether to include reward collection
        config: Optional bot configuration
        
    Returns:
        ExecutionSummary with results
    """
    bot = Bot(config)
    return bot.run_full_cycle(include_rewards)


if __name__ == "__main__":
    # Example usage
    logger.info("Starting bot from command line")
    
    # Create and run bot
    bot = Bot()
    summary = bot.run_full_cycle()
    
    # Exit with appropriate code
    exit_code = 0 if summary.failed_tasks == 0 else 1
    sys.exit(exit_code)