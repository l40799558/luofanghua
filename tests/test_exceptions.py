"""
Unit tests for exception classes.
"""

import pytest
from screen_control.exceptions import (
    ScreenControlError,
    TimeoutError,
    ImageNotFoundError,
    RegionError,
    TemplateLoadError,
)


def test_base_exception():
    """Test base exception."""
    error = ScreenControlError("Test error")
    assert str(error) == "Test error"
    assert isinstance(error, Exception)


def test_timeout_error():
    """Test timeout error."""
    error = TimeoutError("Operation timed out", timeout=5.0)
    assert "Operation timed out" in str(error)
    assert "5" in str(error)
    assert error.timeout == 5.0


def test_image_not_found_error():
    """Test image not found error."""
    error = ImageNotFoundError("button.png", confidence=0.8)
    assert "button.png" in str(error)
    assert "0.8" in str(error)
    assert error.template_name == "button.png"
    assert error.confidence == 0.8


def test_image_not_found_error_no_confidence():
    """Test image not found error without confidence."""
    error = ImageNotFoundError("button.png")
    assert "button.png" in str(error)
    assert error.template_name == "button.png"
    assert error.confidence is None


def test_region_error():
    """Test region error."""
    error = RegionError("Invalid region")
    assert str(error) == "Invalid region"


def test_template_load_error():
    """Test template load error."""
    error = TemplateLoadError("template.png", "File not found")
    assert "template.png" in str(error)
    assert "File not found" in str(error)
    assert error.template_path == "template.png"
    assert error.reason == "File not found"


def test_exception_inheritance():
    """Test exception inheritance."""
    assert issubclass(TimeoutError, ScreenControlError)
    assert issubclass(ImageNotFoundError, ScreenControlError)
    assert issubclass(RegionError, ScreenControlError)
    assert issubclass(TemplateLoadError, ScreenControlError)
