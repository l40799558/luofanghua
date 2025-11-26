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
    
    def __init__(self):
        self.APP_VERSION: str = "0.1.0"
        self.ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")
        
        # Game configuration
        self.GAME_TYPE: str = os.getenv("GAME_TYPE", "web")  # "web" or "client"
        self.GAME_URL: Optional[str] = os.getenv("GAME_URL")
        self.GAME_EXECUTABLE: Optional[str] = os.getenv("GAME_EXECUTABLE")
        self.GAME_WINDOW_TITLE: str = os.getenv("GAME_WINDOW_TITLE", "梦幻西游")
        
        # Authentication
        self.USERNAME: Optional[str] = os.getenv("USERNAME")
        self.PASSWORD: Optional[str] = os.getenv("PASSWORD")
        
        # Directory paths
        self.SCREENSHOT_DIR: Path = Path(os.getenv("SCREENSHOT_DIR", str(BASE_DIR / "screenshots")))
        self.LOGS_DIR: Path = Path(os.getenv("LOGS_DIR", str(BASE_DIR / "logs")))
        self.ASSETS_DIR: Path = Path(os.getenv("ASSETS_DIR", str(BASE_DIR / "assets")))
        self.TEMPLATES_DIR: Path = Path(os.getenv("TEMPLATES_DIR", str(BASE_DIR / "templates")))
        
        # Logging configuration
        self.LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
        self.LOG_FORMAT: str = os.getenv(
            "LOG_FORMAT",
            "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
        )
        
        # Screen configuration
        self.SCREEN_WIDTH: int = int(os.getenv("SCREEN_WIDTH", "1920"))
        self.SCREEN_HEIGHT: int = int(os.getenv("SCREEN_HEIGHT", "1080"))
        
        # Timing configuration
        self.ACTION_DELAY: float = float(os.getenv("ACTION_DELAY", "0.5"))
        self.SCREENSHOT_DELAY: float = float(os.getenv("SCREENSHOT_DELAY", "1.0"))
        self.LOGIN_TIMEOUT: float = float(os.getenv("LOGIN_TIMEOUT", "60.0"))
        self.RETRY_DELAY: float = float(os.getenv("RETRY_DELAY", "2.0"))
        self.MAX_RETRIES: int = int(os.getenv("MAX_RETRIES", "3"))
        
        # Screen control configuration
        self.CONFIDENCE_THRESHOLD: float = float(os.getenv("CONFIDENCE_THRESHOLD", "0.8"))
        self.ENABLE_FAILSAFE: bool = os.getenv("ENABLE_FAILSAFE", "true").lower() == "true"
        self.FAILSAFE_POSITION: tuple = (0, 0)
        
        self._ensure_directories()
    
    def _ensure_directories(self):
        """Ensure required directories exist."""
        self.SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
        self.LOGS_DIR.mkdir(parents=True, exist_ok=True)
        self.ASSETS_DIR.mkdir(parents=True, exist_ok=True)
        self.TEMPLATES_DIR.mkdir(parents=True, exist_ok=True)
    
    def validate(self) -> list[str]:
        """Validate configuration and return list of errors."""
        errors = []
        
        if not self.USERNAME:
            errors.append("USERNAME is not set in environment")
        
        if not self.PASSWORD:
            errors.append("PASSWORD is not set in environment")
        
        if self.GAME_TYPE == "web" and not self.GAME_URL:
            errors.append("GAME_URL is required when GAME_TYPE is 'web'")
        
        if self.GAME_TYPE == "client" and not self.GAME_EXECUTABLE:
            errors.append("GAME_EXECUTABLE is required when GAME_TYPE is 'client'")
        
        if self.SCREEN_WIDTH <= 0 or self.SCREEN_HEIGHT <= 0:
            errors.append("Invalid screen dimensions")
        
        if self.ACTION_DELAY < 0:
            errors.append("ACTION_DELAY must be non-negative")
        
        if not (0 <= self.CONFIDENCE_THRESHOLD <= 1):
            errors.append("CONFIDENCE_THRESHOLD must be between 0 and 1")
        
        if self.MAX_RETRIES < 0:
            errors.append("MAX_RETRIES must be non-negative")
        
        return errors


settings = Settings()