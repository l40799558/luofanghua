"""
Logging configuration for MHXY Bot.

Provides centralized logging setup with file and console handlers.
"""

import logging
import sys
from pathlib import Path
from typing import Optional
from .config import settings


_loggers: dict[str, logging.Logger] = {}


def get_logger(name: str) -> logging.Logger:
    """
    Get or create a logger with the specified name.
    
    Args:
        name: Logger name (typically __name__ of the calling module)
    
    Returns:
        Configured logger instance
    """
    if name in _loggers:
        return _loggers[name]
    
    logger = logging.getLogger(name)
    logger.setLevel(settings.LOG_LEVEL)
    
    if not logger.handlers:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(settings.LOG_LEVEL)
        console_formatter = logging.Formatter(settings.LOG_FORMAT)
        console_handler.setFormatter(console_formatter)
        logger.addHandler(console_handler)
        
        log_file = settings.LOGS_DIR / "mhxy_bot.log"
        file_handler = logging.FileHandler(log_file, encoding="utf-8")
        file_handler.setLevel(settings.LOG_LEVEL)
        file_formatter = logging.Formatter(settings.LOG_FORMAT)
        file_handler.setFormatter(file_formatter)
        logger.addHandler(file_handler)
    
    logger.propagate = False
    
    _loggers[name] = logger
    return logger


def setup_logging(level: Optional[str] = None):
    """
    Setup logging configuration for the entire application.
    
    Args:
        level: Optional log level override (DEBUG, INFO, WARNING, ERROR, CRITICAL)
    """
    if level:
        log_level = getattr(logging, level.upper(), logging.INFO)
    else:
        log_level = getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO)
    
    logging.basicConfig(
        level=log_level,
        format=settings.LOG_FORMAT,
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler(
                settings.LOGS_DIR / "mhxy_bot.log",
                encoding="utf-8"
            )
        ]
    )
