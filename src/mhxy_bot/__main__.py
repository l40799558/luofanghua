"""
Main entry point for MHXY Bot.

Provides CLI interface for running the bot and individual modules.
"""

import argparse
import sys
import os
from pathlib import Path

# Add parent directory to path to import screen_control
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from .config import settings
from .logger import setup_logging
from .auth import login, LoginResult


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="MHXY Bot - Automation for MHXY game",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python -m mhxy_bot login                    # Test login functionality
  python -m mhxy_bot --verbose                # Run with verbose logging
  python -m mhxy_bot --config custom.env      # Use custom config file
        """
    )
    
    parser.add_argument(
        "command",
        nargs="?",
        choices=["login"],
        help="Command to execute (currently only 'login' is supported)"
    )
    
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Enable verbose logging"
    )
    
    parser.add_argument(
        "--config", "-c",
        type=str,
        help="Path to configuration file"
    )
    
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Perform a dry run (no actual actions)"
    )
    
    args = parser.parse_args()
    
    # Load custom config file if specified
    if args.config:
        from dotenv import load_dotenv
        config_path = Path(args.config)
        if config_path.exists():
            load_dotenv(config_path)
            # Create new settings instance after loading config
            from .config import Settings
            global settings
            settings = Settings()
            logger = None  # Will be set up after loading config
        else:
            print(f"Error: Configuration file not found: {args.config}")
            sys.exit(1)
    
    # Set up logging
    if args.verbose:
        settings.LOG_LEVEL = "DEBUG"
    
    logger = setup_logging()
    
    # Validate configuration
    errors = settings.validate()
    if errors:
        logger.error("Configuration validation failed:")
        for error in errors:
            logger.error(f"  - {error}")
        sys.exit(1)
    
    # Handle commands
    if args.command == "login":
        logger.info("Testing login functionality")
        
        if args.dry_run:
            logger.info("DRY RUN MODE - No actual actions will be performed")
            # TODO: Implement dry run logic
            logger.info("Dry run completed successfully")
            return
        
        # Perform login
        result = login()
        
        if result.success:
            logger.info(f"✅ Login successful! (Attempt {result.attempt_count})")
            logger.info(f"Message: {result.message}")
        else:
            logger.error(f"❌ Login failed! (Attempt {result.attempt_count})")
            logger.error(f"Message: {result.message}")
            sys.exit(1)
    
    else:
        # Default behavior - show help
        parser.print_help()
        logger.info("Use 'python -m mhxy_bot login' to test login functionality")


if __name__ == "__main__":
    main()