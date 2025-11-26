"""
Screen Control Toolkit

A comprehensive module for GUI automation that wraps PyAutoGUI and OpenCV functionality.
Provides screenshot capture, template matching, fuzzy matching, wait-for-image,
click/drag operations, text input, and safety delays.
"""

from screen_control.core import (
    ScreenController,
    capture_screenshot,
    click_at,
    drag_to,
    type_text,
    press_key,
    hotkey,
)
from screen_control.exceptions import (
    ScreenControlError,
    TimeoutError,
    ImageNotFoundError,
    RegionError,
)
from screen_control.region import Region
from screen_control.template_matching import (
    TemplateMatchResult,
    find_template,
    find_all_templates,
)
from screen_control.wait import (
    wait_for_image,
    wait_for_image_to_disappear,
    wait_until_stable,
)
from screen_control.template_loader import TemplateLoader
from screen_control.image_provider import ImageProvider, LiveImageProvider
from screen_control.config import ScreenControlConfig

__version__ = "1.0.0"

__all__ = [
    "ScreenController",
    "capture_screenshot",
    "click_at",
    "drag_to",
    "type_text",
    "press_key",
    "hotkey",
    "ScreenControlError",
    "TimeoutError",
    "ImageNotFoundError",
    "RegionError",
    "Region",
    "TemplateMatchResult",
    "find_template",
    "find_all_templates",
    "wait_for_image",
    "wait_for_image_to_disappear",
    "wait_until_stable",
    "TemplateLoader",
    "ImageProvider",
    "LiveImageProvider",
    "ScreenControlConfig",
]
