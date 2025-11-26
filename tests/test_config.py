"""
Unit tests for ScreenControlConfig.
"""

import pytest
from screen_control.config import ScreenControlConfig, get_default_config, set_default_config


def test_config_creation():
    """Test basic config creation with defaults."""
    config = ScreenControlConfig()
    assert config.default_delay == 0.1
    assert config.click_delay == 0.2
    assert config.type_delay == 0.05
    assert config.move_duration == 0.25
    assert config.screenshot_delay == 0.0
    assert config.default_timeout == 10.0
    assert config.default_confidence == 0.8
    assert config.fail_safe is True
    assert config.pause == 0.1


def test_config_custom_values():
    """Test config with custom values."""
    config = ScreenControlConfig(
        default_delay=0.5,
        click_delay=0.3,
        type_delay=0.1,
        default_timeout=20.0,
        default_confidence=0.9,
        fail_safe=False
    )
    assert config.default_delay == 0.5
    assert config.click_delay == 0.3
    assert config.type_delay == 0.1
    assert config.default_timeout == 20.0
    assert config.default_confidence == 0.9
    assert config.fail_safe is False


def test_config_validation():
    """Test config validation."""
    # Valid config
    ScreenControlConfig(
        default_delay=0.0,
        click_delay=0.0,
        type_delay=0.0,
        default_timeout=1.0,
        default_confidence=0.5
    )
    
    # Invalid: negative default_delay
    with pytest.raises(ValueError):
        ScreenControlConfig(default_delay=-0.1)
    
    # Invalid: negative click_delay
    with pytest.raises(ValueError):
        ScreenControlConfig(click_delay=-0.1)
    
    # Invalid: negative type_delay
    with pytest.raises(ValueError):
        ScreenControlConfig(type_delay=-0.1)
    
    # Invalid: negative move_duration
    with pytest.raises(ValueError):
        ScreenControlConfig(move_duration=-0.1)
    
    # Invalid: negative screenshot_delay
    with pytest.raises(ValueError):
        ScreenControlConfig(screenshot_delay=-0.1)
    
    # Invalid: zero timeout
    with pytest.raises(ValueError):
        ScreenControlConfig(default_timeout=0)
    
    # Invalid: negative timeout
    with pytest.raises(ValueError):
        ScreenControlConfig(default_timeout=-1)
    
    # Invalid: confidence < 0
    with pytest.raises(ValueError):
        ScreenControlConfig(default_confidence=-0.1)
    
    # Invalid: confidence > 1
    with pytest.raises(ValueError):
        ScreenControlConfig(default_confidence=1.5)
    
    # Invalid: negative pause
    with pytest.raises(ValueError):
        ScreenControlConfig(pause=-0.1)


def test_get_default_config():
    """Test getting default config."""
    config = get_default_config()
    assert isinstance(config, ScreenControlConfig)


def test_set_default_config():
    """Test setting default config."""
    original = get_default_config()
    
    # Create and set new config
    new_config = ScreenControlConfig(default_delay=0.5)
    set_default_config(new_config)
    
    # Verify it was set
    current = get_default_config()
    assert current.default_delay == 0.5
    
    # Restore original
    set_default_config(original)
