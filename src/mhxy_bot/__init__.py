"""
MHXY Bot - An automation script for MHXY game tasks.

This package provides modules for game automation including:
- Authentication
- Navigation
- Task execution
- Reward collection
- Orchestration
"""

__version__ = "0.1.0"
__author__ = "MHXY Bot Team"

from .config import settings
from .logger import get_logger

__all__ = ["settings", "get_logger", "__version__"]
