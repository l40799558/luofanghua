"""
Unit tests for wait operations.
"""

import pytest
import numpy as np
import time
from screen_control.wait import (
    wait_for_image,
    wait_for_image_to_disappear,
    wait_for_condition,
    retry_on_failure,
)
from screen_control.image_provider import MockImageProvider
from screen_control.exceptions import TimeoutError, ImageNotFoundError


def test_wait_for_condition_success():
    """Test waiting for a condition that becomes true."""
    counter = {"value": 0}
    
    def condition():
        counter["value"] += 1
        return counter["value"] >= 3
    
    # Should succeed after 3 checks
    wait_for_condition(
        condition,
        timeout=5,
        check_interval=0.1
    )
    
    assert counter["value"] >= 3


def test_wait_for_condition_timeout():
    """Test timeout when condition never becomes true."""
    def condition():
        return False
    
    with pytest.raises(TimeoutError) as exc_info:
        wait_for_condition(
            condition,
            timeout=0.5,
            check_interval=0.1,
            error_message="Test condition not met"
        )
    
    assert "Test condition not met" in str(exc_info.value)


def test_wait_for_condition_immediate():
    """Test condition that is immediately true."""
    def condition():
        return True
    
    start = time.time()
    wait_for_condition(condition, timeout=5, check_interval=0.1)
    elapsed = time.time() - start
    
    # Should return almost immediately
    assert elapsed < 0.5


def test_retry_on_failure_success():
    """Test retry logic with eventual success."""
    counter = {"attempts": 0}
    
    def flaky_function():
        counter["attempts"] += 1
        if counter["attempts"] < 3:
            raise ValueError("Not yet!")
        return "success"
    
    result = retry_on_failure(
        flaky_function,
        max_attempts=5,
        retry_delay=0.1,
        exceptions=(ValueError,)
    )
    
    assert result == "success"
    assert counter["attempts"] == 3


def test_retry_on_failure_all_fail():
    """Test retry logic when all attempts fail."""
    counter = {"attempts": 0}
    
    def always_fails():
        counter["attempts"] += 1
        raise ValueError("Always fails")
    
    with pytest.raises(ValueError):
        retry_on_failure(
            always_fails,
            max_attempts=3,
            retry_delay=0.1,
            exceptions=(ValueError,)
        )
    
    assert counter["attempts"] == 3


def test_retry_on_failure_wrong_exception():
    """Test retry logic doesn't catch wrong exception type."""
    def fails_with_type_error():
        raise TypeError("Wrong exception")
    
    # Should not retry on TypeError if we only catch ValueError
    with pytest.raises(TypeError):
        retry_on_failure(
            fails_with_type_error,
            max_attempts=3,
            retry_delay=0.1,
            exceptions=(ValueError,)
        )


def test_retry_on_failure_no_exception():
    """Test retry logic with function that doesn't raise."""
    counter = {"calls": 0}
    
    def no_exception():
        counter["calls"] += 1
        return "success"
    
    result = retry_on_failure(
        no_exception,
        max_attempts=3,
        retry_delay=0.1
    )
    
    assert result == "success"
    assert counter["calls"] == 1


def test_wait_for_image_timeout():
    """Test wait_for_image with timeout."""
    # Create blank image provider
    provider = MockImageProvider()
    
    # Template that will never be found
    template = np.ones((50, 50, 3), dtype=np.uint8) * 255
    
    with pytest.raises(TimeoutError) as exc_info:
        wait_for_image(
            template,
            timeout=0.5,
            confidence=0.8,
            check_interval=0.1,
            image_provider=provider
        )
    
    assert "did not appear" in str(exc_info.value).lower()


def test_wait_for_image_to_disappear_timeout():
    """Test wait_for_image_to_disappear with timeout."""
    # Create image with template always present
    image = np.zeros((600, 800, 3), dtype=np.uint8)
    template = np.ones((50, 50, 3), dtype=np.uint8) * 255
    image[100:150, 100:150] = template
    
    provider = MockImageProvider(image)
    
    with pytest.raises(TimeoutError) as exc_info:
        wait_for_image_to_disappear(
            template,
            timeout=0.5,
            confidence=0.8,
            check_interval=0.1,
            image_provider=provider
        )
    
    assert "did not disappear" in str(exc_info.value).lower()
