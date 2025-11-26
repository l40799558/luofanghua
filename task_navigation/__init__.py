"""
Task Navigation Engine

A modular system for automating game tasks using image recognition,
pathing helpers, and state detection.
"""

from .navigation_engine import NavigationEngine
from .task_parser import TaskParser
from .image_recognition import ImageRecognition
from .state_detector import StateDetector
from .action_hooks import ActionHooks
from .error_recovery import ErrorRecovery
from .logger import TaskLogger

__version__ = "1.0.0"
__all__ = [
    "NavigationEngine",
    "TaskParser", 
    "ImageRecognition",
    "StateDetector",
    "ActionHooks",
    "ErrorRecovery",
    "TaskLogger"
]