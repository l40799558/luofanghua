#!/usr/bin/env python3
"""
Simple demonstration script for the rewards automation bot.
This script shows how to use the bot for basic reward collection.
"""

import sys
import time
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from bot import Bot, BotConfig, run_bot
from tasks.login import LoginTask
from core.logger import get_logger

# Get logger
logger = get_logger()


def demo_basic_usage():
    """Demonstrate basic bot usage."""
    print("=" * 60)
    print("REWARDS AUTOMATION BOT - DEMO")
    print("=" * 60)
    print()
    print("This demo shows how to run the bot with default settings.")
    print("Make sure you have:")
    print("1. Created template images in the 'templates/' directory")
    print("2. Set up your .env file with credentials (if needed)")
    print("3. The target application is visible on screen")
    print()
    
    # Wait for user to prepare
    input("Press Enter to start the demo...")
    
    try:
        print("\nStarting bot with default configuration...")
        summary = run_bot(include_rewards=True)
        
        print("\n" + "=" * 60)
        print("DEMO RESULTS")
        print("=" * 60)
        print(f"Total Tasks: {summary.total_tasks}")
        print(f"Successful Tasks: {summary.successful_tasks}")
        print(f"Failed Tasks: {summary.failed_tasks}")
        print(f"Total Rewards: {summary.total_rewards}")
        print(f"Collected Rewards: {summary.collected_rewards}")
        print(f"Total Duration: {summary.total_duration:.2f} seconds")
        
        if summary.failed_tasks > 0:
            print("\nFailed Tasks:")
            for result in summary.task_results:
                if not result.success:
                    print(f"  - {result.task_name}: {result.error_message}")
        
        return True
        
    except KeyboardInterrupt:
        print("\nDemo interrupted by user")
        return False
    except Exception as e:
        print(f"\nDemo failed with error: {e}")
        logger.error(f"Demo error: {e}")
        return False


def demo_custom_configuration():
    """Demonstrate custom configuration."""
    print("=" * 60)
    print("CUSTOM CONFIGURATION DEMO")
    print("=" * 60)
    print()
    print("This demo shows how to use custom bot configuration.")
    print()
    
    # Create custom configuration
    config = BotConfig(
        log_level="DEBUG",
        min_delay=0.3,
        max_delay=1.0,
        template_dir="./templates",
        screenshot_dir="./demo_screenshots",
        reward_check_interval=3.0,
        max_reward_wait_time=15.0
    )
    
    print("Custom configuration:")
    print(f"  Log Level: {config.log_level}")
    print(f"  Delay Range: {config.min_delay}-{config.max_delay}s")
    print(f"  Template Directory: {config.template_dir}")
    print(f"  Screenshot Directory: {config.screenshot_dir}")
    print()
    
    input("Press Enter to start with custom configuration...")
    
    try:
        bot = Bot(config)
        
        # Add custom task queue
        bot.add_task(LoginTask())
        
        print("\nRunning bot with custom configuration...")
        summary = bot.run(include_rewards=True)
        
        print("\n" + "=" * 60)
        print("CUSTOM CONFIGURATION RESULTS")
        print("=" * 60)
        print(f"Total Tasks: {summary.total_tasks}")
        print(f"Successful Tasks: {summary.successful_tasks}")
        print(f"Total Rewards: {summary.total_rewards}")
        print(f"Collected Rewards: {summary.collected_rewards}")
        print(f"Total Duration: {summary.total_duration:.2f} seconds")
        
        return True
        
    except KeyboardInterrupt:
        print("\nDemo interrupted by user")
        return False
    except Exception as e:
        print(f"\nDemo failed with error: {e}")
        logger.error(f"Custom config demo error: {e}")
        return False


def demo_reward_collection_only():
    """Demonstrate reward collection only."""
    print("=" * 60)
    print("REWARD COLLECTION ONLY DEMO")
    print("=" * 60)
    print()
    print("This demo shows how to collect rewards without running tasks.")
    print("Make sure rewards are visible on screen.")
    print()
    
    input("Press Enter to start reward collection...")
    
    try:
        from core.template import TemplateMatcher
        from rewards.detector import RewardDetector
        from rewards.collector import RewardCollector
        
        # Initialize components
        template_matcher = TemplateMatcher()
        reward_detector = RewardDetector(template_matcher)
        reward_collector = RewardCollector(template_matcher)
        
        print("\nScanning for rewards...")
        rewards = reward_detector.detect_rewards()
        
        if not rewards:
            print("No rewards detected on screen.")
            return True
        
        print(f"Found {len(rewards)} rewards:")
        for reward in rewards:
            print(f"  - {reward.reward_type} at {reward.position}")
        
        print("\nCollecting rewards...")
        results = reward_collector.collect_all_rewards()
        
        print("\n" + "=" * 60)
        print("REWARD COLLECTION RESULTS")
        print("=" * 60)
        
        successful = sum(1 for r in results if r.success)
        print(f"Total Rewards: {len(results)}")
        print(f"Successfully Collected: {successful}")
        print(f"Failed: {len(results) - successful}")
        
        if len(results) > 0:
            summary = reward_collector.get_collection_summary(results)
            print(f"Success Rate: {summary['success_rate']:.1f}%")
            print(f"Total Collection Time: {summary['total_collection_time']:.2f}s")
        
        return True
        
    except KeyboardInterrupt:
        print("\nDemo interrupted by user")
        return False
    except Exception as e:
        print(f"\nDemo failed with error: {e}")
        logger.error(f"Reward collection demo error: {e}")
        return False


def demo_template_testing():
    """Demonstrate template testing functionality."""
    print("=" * 60)
    print("TEMPLATE TESTING DEMO")
    print("=" * 60)
    print()
    print("This demo helps you test if your templates are working.")
    print("Make sure you have template images in the 'templates/' directory.")
    print()
    
    try:
        from core.template import TemplateMatcher
        from core.input import InputController
        
        template_matcher = TemplateMatcher()
        input_controller = InputController()
        
        # Get list of template files
        template_dir = Path("templates")
        if not template_dir.exists():
            print("Templates directory not found. Creating it...")
            template_dir.mkdir(exist_ok=True)
            print("Please add template images to the 'templates/' directory and try again.")
            return False
        
        template_files = list(template_dir.glob("*.png"))
        if not template_files:
            print("No template images found in 'templates/' directory.")
            print("Please add PNG template images and try again.")
            return False
        
        print(f"Found {len(template_files)} template files:")
        for template_file in template_files:
            print(f"  - {template_file.name}")
        
        print()
        input("Press Enter to test templates...")
        
        print("\nTesting templates on current screen...")
        input_controller.take_screenshot("template_test_screenshot.png")
        
        found_templates = []
        for template_file in template_files:
            position = template_matcher.find_template(template_file.name)
            if position:
                found_templates.append((template_file.name, position))
                print(f"✓ Found '{template_file.name}' at {position}")
            else:
                print(f"✗ '{template_file.name}' not found")
        
        print(f"\nSummary: {len(found_templates)}/{len(template_files)} templates found")
        
        if found_templates:
            print("\nFound templates:")
            for name, pos in found_templates:
                print(f"  - {name}: {pos}")
        
        return True
        
    except KeyboardInterrupt:
        print("\nDemo interrupted by user")
        return False
    except Exception as e:
        print(f"\nDemo failed with error: {e}")
        logger.error(f"Template testing demo error: {e}")
        return False


def main():
    """Main demo menu."""
    print("REWARDS AUTOMATION BOT - DEMO SUITE")
    print("=" * 60)
    print()
    print("Choose a demo to run:")
    print("1. Basic Usage - Run bot with default settings")
    print("2. Custom Configuration - Use custom bot configuration")
    print("3. Reward Collection Only - Just collect rewards")
    print("4. Template Testing - Test if your templates work")
    print("5. Exit")
    print()
    
    while True:
        try:
            choice = input("Enter your choice (1-5): ").strip()
            
            if choice == "1":
                success = demo_basic_usage()
            elif choice == "2":
                success = demo_custom_configuration()
            elif choice == "3":
                success = demo_reward_collection_only()
            elif choice == "4":
                success = demo_template_testing()
            elif choice == "5":
                print("Goodbye!")
                return 0
            else:
                print("Invalid choice. Please enter 1-5.")
                continue
            
            if success:
                print("\nDemo completed successfully!")
            else:
                print("\nDemo encountered issues.")
            
            print()
            again = input("Run another demo? (y/n): ").strip().lower()
            if again != 'y':
                break
                
            print("\n" + "=" * 60)
            print("REWARDS AUTOMATION BOT - DEMO SUITE")
            print("=" * 60)
            print()
            print("Choose a demo to run:")
            print("1. Basic Usage")
            print("2. Custom Configuration")
            print("3. Reward Collection Only")
            print("4. Template Testing")
            print("5. Exit")
            print()
            
        except KeyboardInterrupt:
            print("\n\nDemo suite interrupted. Goodbye!")
            return 0
        except Exception as e:
            print(f"\nUnexpected error: {e}")
            logger.error(f"Demo suite error: {e}")
            return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main())