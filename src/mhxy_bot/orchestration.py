"""
Orchestration module for MHXY Bot.

Coordinates and manages the execution flow of all bot components.
"""

from typing import Optional, Dict, Any
from .logger import get_logger
from .config import settings
from .auth import AuthManager
from .navigation import Navigator
from .tasks import TaskManager
from .rewards import RewardCollector

logger = get_logger(__name__)


class BotOrchestrator:
    """Main orchestrator coordinating all bot operations."""
    
    def __init__(self):
        self.auth_manager = AuthManager()
        self.navigator = Navigator()
        self.task_manager = TaskManager()
        self.reward_collector = RewardCollector()
        self.is_running = False
        self.is_paused = False
        logger.info("BotOrchestrator initialized")
    
    def initialize(self) -> bool:
        """
        Initialize the bot and all its components.
        
        Returns:
            True if initialization successful, False otherwise
        """
        logger.info("Initializing bot...")
        
        errors = settings.validate()
        if errors:
            logger.error("Configuration validation failed:")
            for error in errors:
                logger.error(f"  - {error}")
            return False
        
        logger.info("Configuration validated successfully")
        
        window = self.navigator.find_game_window()
        if not window:
            logger.warning("Game window not found (this is expected in development)")
        
        logger.info("Bot initialization complete")
        return True
    
    def start(self) -> bool:
        """
        Start the bot execution.
        
        Returns:
            True if started successfully, False otherwise
        """
        if self.is_running:
            logger.warning("Bot is already running")
            return False
        
        logger.info("Starting bot...")
        
        if not self.initialize():
            logger.error("Bot initialization failed")
            return False
        
        if not self.auth_manager.login():
            logger.warning("Login failed (implementation pending)")
        
        self.is_running = True
        logger.info("Bot started successfully")
        return True
    
    def stop(self):
        """Stop the bot execution."""
        if not self.is_running:
            logger.warning("Bot is not running")
            return
        
        logger.info("Stopping bot...")
        self.is_running = False
        self.is_paused = False
        logger.info("Bot stopped")
    
    def pause(self):
        """Pause the bot execution."""
        if not self.is_running:
            logger.warning("Cannot pause: bot is not running")
            return
        
        logger.info("Pausing bot...")
        self.is_paused = True
        logger.info("Bot paused")
    
    def resume(self):
        """Resume the bot execution."""
        if not self.is_paused:
            logger.warning("Bot is not paused")
            return
        
        logger.info("Resuming bot...")
        self.is_paused = False
        logger.info("Bot resumed")
    
    def run_daily_routine(self) -> Dict[str, Any]:
        """
        Execute the daily routine workflow.
        
        Returns:
            Dictionary with routine execution results
        """
        logger.info("Starting daily routine...")
        
        results = {
            "started_at": None,
            "completed_at": None,
            "tasks_executed": 0,
            "rewards_collected": 0,
            "success": False
        }
        
        if not self.is_running:
            logger.warning("Cannot run routine: bot is not started")
            return results
        
        logger.info("Collecting rewards...")
        reward_results = self.reward_collector.collect_all()
        results["rewards_collected"] = sum(len(r) for r in reward_results.values())
        
        logger.info("Executing tasks...")
        task_stats = self.task_manager.execute_all()
        results["tasks_executed"] = task_stats.get("completed", 0)
        
        results["success"] = True
        logger.info(f"Daily routine completed: {results}")
        
        return results
    
    def get_status(self) -> Dict[str, Any]:
        """
        Get current bot status.
        
        Returns:
            Dictionary with status information
        """
        return {
            "running": self.is_running,
            "paused": self.is_paused,
            "authenticated": self.auth_manager.is_authenticated,
            "pending_tasks": len(self.task_manager.tasks),
            "current_location": self.navigator.get_current_location(),
        }
