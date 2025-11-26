"""
CLI entry point for MHXY Bot.

Usage:
    python -m mhxy_bot [options]
"""

import argparse
import sys
from .logger import get_logger
from .config import settings

logger = get_logger(__name__)


def parse_args():
    parser = argparse.ArgumentParser(
        description="MHXY Bot - Automation script for MHXY game tasks",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        help="Enable verbose logging",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Run in dry-run mode without executing actions",
    )
    parser.add_argument(
        "--config",
        type=str,
        help="Path to custom .env configuration file",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    
    logger.info("MHXY Bot starting...")
    logger.info(f"Version: {settings.APP_VERSION}")
    logger.info(f"Environment: {settings.ENVIRONMENT}")
    
    if args.dry_run:
        logger.info("Running in DRY-RUN mode")
    
    if args.verbose:
        logger.info("Verbose logging enabled")
    
    logger.info("Bot initialization complete")
    logger.info("Ready to execute tasks (implementation pending)")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
