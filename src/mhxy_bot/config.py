"""
Configuration module for MHXY Bot.

Loads settings from environment variables (.env file) and provides
configuration constants for the application.
"""

import os
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent.parent
ENV_FILE = BASE_DIR / ".env"

if ENV_FILE.exists():
    load_dotenv(ENV_FILE)


class Settings:
    """Application settings loaded from environment variables."""
    
    APP_VERSION: str = "0.1.0"
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")
    
    GAME_WINDOW_TITLE: str = os.getenv("GAME_WINDOW_TITLE", "梦幻西游")
    
    USERNAME: Optional[str] = os.getenv("USERNAME")
    PASSWORD: Optional[str] = os.getenv("PASSWORD")
    
    SCREENSHOT_DIR: Path = Path(os.getenv("SCREENSHOT_DIR", str(BASE_DIR / "screenshots")))
    LOGS_DIR: Path = Path(os.getenv("LOGS_DIR", str(BASE_DIR / "logs")))
    ASSETS_DIR: Path = Path(os.getenv("ASSETS_DIR", str(BASE_DIR / "assets")))
    
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_FORMAT: str = os.getenv(
        "LOG_FORMAT",
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )
    
    SCREEN_WIDTH: int = int(os.getenv("SCREEN_WIDTH", "1920"))
    SCREEN_HEIGHT: int = int(os.getenv("SCREEN_HEIGHT", "1080"))
    
    ACTION_DELAY: float = float(os.getenv("ACTION_DELAY", "0.5"))
    SCREENSHOT_DELAY: float = float(os.getenv("SCREENSHOT_DELAY", "1.0"))
    
    CONFIDENCE_THRESHOLD: float = float(os.getenv("CONFIDENCE_THRESHOLD", "0.8"))
    
    ENABLE_FAILSAFE: bool = os.getenv("ENABLE_FAILSAFE", "true").lower() == "true"
    FAILSAFE_POSITION: tuple = (0, 0)
    
    def __init__(self):
        self._ensure_directories()
    
    def _ensure_directories(self):
        """Ensure required directories exist."""
        self.SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
        self.LOGS_DIR.mkdir(parents=True, exist_ok=True)
        self.ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    
    def validate(self) -> list[str]:
        """Validate configuration and return list of errors."""
        errors = []
        
        if not self.USERNAME:
            errors.append("USERNAME is not set in environment")
        
        if not self.PASSWORD:
            errors.append("PASSWORD is not set in environment")
        
        if self.SCREEN_WIDTH <= 0 or self.SCREEN_HEIGHT <= 0:
            errors.append("Invalid screen dimensions")
        
        if self.ACTION_DELAY < 0:
            errors.append("ACTION_DELAY must be non-negative")
        
        if not (0 <= self.CONFIDENCE_THRESHOLD <= 1):
            errors.append("CONFIDENCE_THRESHOLD must be between 0 and 1")
        
        return errors


settings = Settings()
