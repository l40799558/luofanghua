"""Example usage and custom tasks for the rewards automation bot."""

from bot import Bot, BotConfig, run_bot
from tasks.base import BaseTask, TaskResult, ConditionalTask
from tasks.login import LoginTask
from rewards.detector import RewardDetector
from rewards.collector import RewardCollector
from core.template import TemplateMatcher
from core.input import InputController
from core.logger import get_logger
import time

# Get logger
logger = get_logger()


class CustomNavigationTask(BaseTask):
    """Example custom task for navigation."""
    
    def __init__(self, destination: str = "main_menu", timeout: float = 30.0):
        super().__init__(f"Navigate to {destination}", timeout)
        self.destination = destination
    
    def _execute_task(self) -> bool:
        """Navigate to the specified destination."""
        logger.info(f"Navigating to {self.destination}")
        
        # Example navigation logic
        if self.destination == "main_menu":
            # Look for and click main menu button
            if self.click_template("main_menu_button.png"):
                time.sleep(2.0)
                return self.wait_for_template("main_screen.png", timeout=10.0)
        
        elif self.destination == "settings":
            # Navigate to settings
            if self.click_template("settings_button.png"):
                time.sleep(2.0)
                return self.wait_for_template("settings_screen.png", timeout=10.0)
        
        return False


class DailyCheckInTask(BaseTask):
    """Example task for daily check-in."""
    
    def __init__(self, timeout: float = 30.0):
        super().__init__("Daily Check-In", timeout)
    
    def _execute_task(self) -> bool:
        """Perform daily check-in."""
        logger.info("Performing daily check-in")
        
        # Navigate to daily check-in screen
        if not self.click_template("daily_checkin_button.png"):
            logger.warning("Daily check-in button not found")
            return False
        
        time.sleep(2.0)
        
        # Check if already claimed
        if self.is_template_visible("already_claimed.png"):
            logger.info("Daily reward already claimed")
            return True
        
        # Claim the reward
        if self.click_template("claim_daily_button.png"):
            time.sleep(2.0)
            return True
        
        return False


class ConditionalRewardTask(ConditionalTask):
    """Example task that only runs if rewards are available."""
    
    def __init__(self, timeout: float = 30.0):
        super().__init__("Conditional Reward Check", timeout)
        self.reward_detector = RewardDetector(TemplateMatcher())
    
    def _should_execute(self) -> bool:
        """Check if rewards are available."""
        rewards = self.reward_detector.detect_rewards()
        return len(rewards) > 0
    
    def _execute_task(self) -> bool:
        """Execute conditional task logic."""
        rewards = self.reward_detector.detect_rewards()
        logger.info(f"Found {len(rewards)} rewards, executing task")
        
        # Custom logic for handling rewards
        for reward in rewards:
            logger.info(f"Processing reward: {reward.reward_type}")
            # Add custom reward handling logic here
        
        return True


def run_basic_example():
    """Run a basic example with default configuration."""
    print("Running basic example...")
    
    # Simple usage with default settings
    summary = run_bot(include_rewards=True)
    
    print(f"Execution completed:")
    print(f"  Tasks: {summary.successful_tasks}/{summary.total_tasks} successful")
    print(f"  Rewards: {summary.collected_rewards}/{summary.total_rewards} collected")
    print(f"  Duration: {summary.total_duration:.2f}s")


def run_custom_example():
    """Run an example with custom tasks and configuration."""
    print("Running custom example...")
    
    # Create custom configuration
    config = BotConfig(
        template_dir="./custom_templates",
        screenshot_dir="./custom_screenshots",
        log_level="DEBUG",
        min_delay=0.3,
        max_delay=1.5
    )
    
    # Create bot with custom configuration
    bot = Bot(config)
    
    # Add custom tasks to the queue
    bot.add_task(LoginTask())
    bot.add_task(CustomNavigationTask("main_menu"))
    bot.add_task(DailyCheckInTask())
    bot.add_task(CustomNavigationTask("settings"))
    bot.add_task(ConditionalRewardTask())
    
    # Run the bot
    summary = bot.run(include_rewards=True)
    
    print(f"Custom execution completed:")
    print(f"  Tasks: {summary.successful_tasks}/{summary.total_tasks} successful")
    print(f"  Rewards: {summary.collected_rewards}/{summary.total_rewards} collected")
    print(f"  Duration: {summary.total_duration:.2f}s")


def run_task_queue_example():
    """Run an example with a predefined task queue."""
    print("Running task queue example...")
    
    # Define task queue
    tasks = [
        LoginTask(),
        CustomNavigationTask("main_menu"),
        DailyCheckInTask(),
        ConditionalRewardTask(),
    ]
    
    # Create bot and add tasks
    bot = Bot()
    bot.add_tasks(tasks)
    
    # Run without automatic reward collection (handled by ConditionalRewardTask)
    summary = bot.run(include_rewards=False)
    
    print(f"Task queue execution completed:")
    print(f"  Tasks: {summary.successful_tasks}/{summary.total_tasks} successful")
    print(f"  Rewards: {summary.collected_rewards}/{summary.total_rewards} collected")
    print(f"  Duration: {summary.total_duration:.2f}s")


def run_reward_collection_only():
    """Run only reward collection without tasks."""
    print("Running reward collection only...")
    
    # Create bot components
    template_matcher = TemplateMatcher()
    reward_detector = RewardDetector(template_matcher)
    reward_collector = RewardCollector(template_matcher)
    
    # Detect available rewards
    rewards = reward_detector.detect_rewards()
    print(f"Found {len(rewards)} rewards")
    
    if rewards:
        # Collect all rewards
        results = reward_collector.collect_all_rewards()
        summary = reward_collector.get_collection_summary(results)
        
        print(f"Reward collection completed:")
        print(f"  Collected: {summary['successful_collections']}/{summary['total_rewards']}")
        print(f"  Success rate: {summary['success_rate']:.1f}%")
        print(f"  Total time: {summary['total_collection_time']:.2f}s")
    else:
        print("No rewards found to collect")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        example = sys.argv[1]
        
        if example == "basic":
            run_basic_example()
        elif example == "custom":
            run_custom_example()
        elif example == "queue":
            run_task_queue_example()
        elif example == "rewards":
            run_reward_collection_only()
        else:
            print("Available examples: basic, custom, queue, rewards")
    else:
        print("Usage: python examples.py [basic|custom|queue|rewards]")
        print("Running basic example by default...")
        run_basic_example()