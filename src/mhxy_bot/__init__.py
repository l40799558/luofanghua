"""
MHXY Bot - Automation script for MHXY game tasks.

This package provides authentication, navigation, task execution, and reward collection
functionality for the MHXY (梦幻西游) game.
"""

__version__ = "0.1.0"
__author__ = "MHXY Bot Team"

from .auth import AuthManager, login, logout, check_session, LoginResult
from .config import settings

__all__ = [
    "AuthManager",
    "login", 
    "logout",
    "check_session",
    "LoginResult",
    "settings"
]