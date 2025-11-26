"""
Configuration and safety settings for screen control operations.
"""

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class ScreenControlConfig:
    """
    Configuration for screen control operations.
    
    Attributes:
        default_delay: Default delay after actions (seconds)
        click_delay: Delay after click operations (seconds)
        type_delay: Delay between keystrokes (seconds)
        move_duration: Duration for mouse movements (seconds)
        screenshot_delay: Delay before taking screenshots (seconds)
        default_timeout: Default timeout for wait operations (seconds)
        default_confidence: Default confidence threshold for template matching (0.0-1.0)
        fail_safe: Enable PyAutoGUI fail-safe (move mouse to corner to abort)
        pause: PyAutoGUI pause between actions (seconds)
    """
    default_delay: float = 0.1
    click_delay: float = 0.2
    type_delay: float = 0.05
    move_duration: float = 0.25
    screenshot_delay: float = 0.0
    default_timeout: float = 10.0
    default_confidence: float = 0.8
    fail_safe: bool = True
    pause: float = 0.1
    
    def __post_init__(self):
        """Validate configuration values."""
        if self.default_delay < 0:
            raise ValueError("default_delay must be non-negative")
        if self.click_delay < 0:
            raise ValueError("click_delay must be non-negative")
        if self.type_delay < 0:
            raise ValueError("type_delay must be non-negative")
        if self.move_duration < 0:
            raise ValueError("move_duration must be non-negative")
        if self.screenshot_delay < 0:
            raise ValueError("screenshot_delay must be non-negative")
        if self.default_timeout <= 0:
            raise ValueError("default_timeout must be positive")
        if not 0.0 <= self.default_confidence <= 1.0:
            raise ValueError("default_confidence must be between 0.0 and 1.0")
        if self.pause < 0:
            raise ValueError("pause must be non-negative")


# Global default configuration
_default_config = ScreenControlConfig()


def get_default_config() -> ScreenControlConfig:
    """
    Get the global default configuration.
    
    Returns:
        Default ScreenControlConfig instance
    """
    return _default_config


def set_default_config(config: ScreenControlConfig) -> None:
    """
    Set the global default configuration.
    
    Args:
        config: New default configuration
    """
    global _default_config
    _default_config = config
