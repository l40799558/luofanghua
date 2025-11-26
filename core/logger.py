"""Logging utilities for the rewards automation bot."""

import sys
from pathlib import Path
from loguru import logger
from typing import Optional


class Logger:
    """Enhanced logging with file output and structured formatting."""
    
    def __init__(self, log_dir: str = "logs", log_level: str = "INFO"):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True)
        self.log_level = log_level
        self._setup_logger()
    
    def _setup_logger(self) -> None:
        """Configure the logger with console and file handlers."""
        # Remove default handler
        logger.remove()
        
        # Console handler with colors
        logger.add(
            sys.stdout,
            format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
            level=self.log_level,
            colorize=True
        )
        
        # File handler for all logs
        logger.add(
            self.log_dir / "bot.log",
            format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
            level="DEBUG",
            rotation="10 MB",
            retention="7 days",
            compression="zip"
        )
        
        # File handler for errors only
        logger.add(
            self.log_dir / "errors.log",
            format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
            level="ERROR",
            rotation="5 MB",
            retention="30 days",
            compression="zip"
        )
    
    def log_task_start(self, task_name: str) -> None:
        """Log the start of a task."""
        logger.info(f"Starting task: {task_name}")
    
    def log_task_success(self, task_name: str, duration: Optional[float] = None) -> None:
        """Log the successful completion of a task."""
        if duration:
            logger.info(f"Task '{task_name}' completed successfully in {duration:.2f}s")
        else:
            logger.info(f"Task '{task_name}' completed successfully")
    
    def log_task_failure(self, task_name: str, error: str, screenshot_path: Optional[str] = None) -> None:
        """Log the failure of a task."""
        logger.error(f"Task '{task_name}' failed: {error}")
        if screenshot_path:
            logger.error(f"Screenshot saved: {screenshot_path}")
    
    def log_reward_detected(self, reward_type: str, position: tuple) -> None:
        """Log reward detection."""
        logger.info(f"Reward detected: {reward_type} at {position}")
    
    def log_reward_collected(self, reward_type: str) -> None:
        """Log successful reward collection."""
        logger.info(f"Reward collected: {reward_type}")
    
    def log_reward_collection_failed(self, reward_type: str, error: str) -> None:
        """Log failed reward collection."""
        logger.warning(f"Failed to collect reward '{reward_type}': {error}")
    
    def log_summary(self, total_tasks: int, successful_tasks: int, failed_tasks: int, 
                    total_rewards: int, collected_rewards: int, duration: float) -> None:
        """Log execution summary."""
        logger.info("=" * 60)
        logger.info("EXECUTION SUMMARY")
        logger.info("=" * 60)
        logger.info(f"Total Tasks: {total_tasks}")
        logger.info(f"Successful Tasks: {successful_tasks}")
        logger.info(f"Failed Tasks: {failed_tasks}")
        logger.info(f"Success Rate: {(successful_tasks/total_tasks*100):.1f}%" if total_tasks > 0 else "N/A")
        logger.info(f"Total Rewards Detected: {total_rewards}")
        logger.info(f"Rewards Collected: {collected_rewards}")
        logger.info(f"Collection Rate: {(collected_rewards/total_rewards*100):.1f}%" if total_rewards > 0 else "N/A")
        logger.info(f"Total Duration: {duration:.2f}s")
        logger.info("=" * 60)
    
    def get_logger(self):
        """Get the configured logger instance."""
        return logger


# Global logger instance
_logger_instance = None

def get_logger(log_dir: str = "logs", log_level: str = "INFO") -> Logger:
    """Get or create the global logger instance."""
    global _logger_instance
    if _logger_instance is None:
        _logger_instance = Logger(log_dir, log_level)
    return _logger_instance

def setup_logging(log_dir: str = "logs", log_level: str = "INFO") -> None:
    """Setup global logging configuration."""
    global _logger_instance
    _logger_instance = Logger(log_dir, log_level)