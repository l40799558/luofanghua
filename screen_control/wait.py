"""
Wait operations with retry logic for screen control.
"""

import time
from typing import Optional, Union, Callable
import numpy as np
from screen_control.region import Region
from screen_control.template_matching import find_template, TemplateMatchResult
from screen_control.exceptions import TimeoutError, ImageNotFoundError
from screen_control.image_provider import ImageProvider, LiveImageProvider
from screen_control.config import get_default_config


def wait_for_image(
    template: Union[str, np.ndarray],
    timeout: Optional[float] = None,
    confidence: float = 0.8,
    region: Optional[Region] = None,
    check_interval: float = 0.5,
    image_provider: Optional[ImageProvider] = None
) -> TemplateMatchResult:
    """
    Wait for an image to appear on screen.
    
    Args:
        template: Template image (numpy array) or path to template file
        timeout: Maximum time to wait in seconds (uses default if None)
        confidence: Minimum confidence threshold (0.0-1.0)
        region: Optional region to search within
        check_interval: Time between checks in seconds
        image_provider: Optional image provider for dependency injection
        
    Returns:
        TemplateMatchResult when image is found
        
    Raises:
        TimeoutError: If image is not found within timeout period
    """
    if timeout is None:
        timeout = get_default_config().default_timeout
    
    if image_provider is None:
        image_provider = LiveImageProvider()
    
    template_name = template if isinstance(template, str) else "template"
    start_time = time.time()
    
    while True:
        try:
            # Try to find the template
            result = find_template(
                template=template,
                confidence=confidence,
                region=region,
                image_provider=image_provider
            )
            return result
        
        except ImageNotFoundError:
            # Check if timeout has been reached
            elapsed = time.time() - start_time
            if elapsed >= timeout:
                raise TimeoutError(
                    f"Image '{template_name}' did not appear within timeout",
                    timeout
                )
            
            # Wait before next check
            time.sleep(check_interval)


def wait_for_image_to_disappear(
    template: Union[str, np.ndarray],
    timeout: Optional[float] = None,
    confidence: float = 0.8,
    region: Optional[Region] = None,
    check_interval: float = 0.5,
    image_provider: Optional[ImageProvider] = None
) -> None:
    """
    Wait for an image to disappear from screen.
    
    Args:
        template: Template image (numpy array) or path to template file
        timeout: Maximum time to wait in seconds (uses default if None)
        confidence: Minimum confidence threshold (0.0-1.0)
        region: Optional region to search within
        check_interval: Time between checks in seconds
        image_provider: Optional image provider for dependency injection
        
    Raises:
        TimeoutError: If image does not disappear within timeout period
    """
    if timeout is None:
        timeout = get_default_config().default_timeout
    
    if image_provider is None:
        image_provider = LiveImageProvider()
    
    template_name = template if isinstance(template, str) else "template"
    start_time = time.time()
    
    while True:
        try:
            # Try to find the template
            find_template(
                template=template,
                confidence=confidence,
                region=region,
                image_provider=image_provider
            )
            
            # Image still present, check timeout
            elapsed = time.time() - start_time
            if elapsed >= timeout:
                raise TimeoutError(
                    f"Image '{template_name}' did not disappear within timeout",
                    timeout
                )
            
            # Wait before next check
            time.sleep(check_interval)
        
        except ImageNotFoundError:
            # Image not found, it has disappeared
            return


def wait_until_stable(
    template: Union[str, np.ndarray],
    stable_duration: float = 1.0,
    timeout: Optional[float] = None,
    confidence: float = 0.8,
    region: Optional[Region] = None,
    check_interval: float = 0.1,
    position_tolerance: int = 5,
    image_provider: Optional[ImageProvider] = None
) -> TemplateMatchResult:
    """
    Wait until an image appears and remains stable at the same position.
    
    Useful for waiting for animations or transitions to complete.
    
    Args:
        template: Template image (numpy array) or path to template file
        stable_duration: How long the image must remain stable (seconds)
        timeout: Maximum time to wait in seconds (uses default if None)
        confidence: Minimum confidence threshold (0.0-1.0)
        region: Optional region to search within
        check_interval: Time between checks in seconds
        position_tolerance: Maximum pixel difference to consider position stable
        image_provider: Optional image provider for dependency injection
        
    Returns:
        TemplateMatchResult when image is stable
        
    Raises:
        TimeoutError: If image does not stabilize within timeout period
    """
    if timeout is None:
        timeout = get_default_config().default_timeout
    
    if image_provider is None:
        image_provider = LiveImageProvider()
    
    template_name = template if isinstance(template, str) else "template"
    start_time = time.time()
    last_match: Optional[TemplateMatchResult] = None
    stable_since: Optional[float] = None
    
    while True:
        try:
            # Try to find the template
            result = find_template(
                template=template,
                confidence=confidence,
                region=region,
                image_provider=image_provider
            )
            
            # Check if position is stable
            if last_match is None:
                # First match
                last_match = result
                stable_since = time.time()
            else:
                # Check if position changed significantly
                dx = abs(result.x - last_match.x)
                dy = abs(result.y - last_match.y)
                
                if dx <= position_tolerance and dy <= position_tolerance:
                    # Position is stable
                    if time.time() - stable_since >= stable_duration:
                        return result
                else:
                    # Position changed, reset stability timer
                    last_match = result
                    stable_since = time.time()
        
        except ImageNotFoundError:
            # Image not found, reset stability tracking
            last_match = None
            stable_since = None
        
        # Check if timeout has been reached
        elapsed = time.time() - start_time
        if elapsed >= timeout:
            raise TimeoutError(
                f"Image '{template_name}' did not stabilize within timeout",
                timeout
            )
        
        # Wait before next check
        time.sleep(check_interval)


def retry_on_failure(
    func: Callable,
    max_attempts: int = 3,
    retry_delay: float = 1.0,
    exceptions: tuple = (Exception,)
) -> any:
    """
    Retry a function call on failure.
    
    Args:
        func: Function to call
        max_attempts: Maximum number of attempts
        retry_delay: Delay between retries in seconds
        exceptions: Tuple of exceptions to catch and retry on
        
    Returns:
        Result of successful function call
        
    Raises:
        Last exception if all attempts fail
    """
    last_exception = None
    
    for attempt in range(max_attempts):
        try:
            return func()
        except exceptions as e:
            last_exception = e
            if attempt < max_attempts - 1:
                time.sleep(retry_delay)
    
    if last_exception:
        raise last_exception


def wait_for_condition(
    condition: Callable[[], bool],
    timeout: Optional[float] = None,
    check_interval: float = 0.5,
    error_message: str = "Condition was not met within timeout"
) -> None:
    """
    Wait for a custom condition to become true.
    
    Args:
        condition: Callable that returns True when condition is met
        timeout: Maximum time to wait in seconds (uses default if None)
        check_interval: Time between checks in seconds
        error_message: Error message for timeout
        
    Raises:
        TimeoutError: If condition is not met within timeout period
    """
    if timeout is None:
        timeout = get_default_config().default_timeout
    
    start_time = time.time()
    
    while True:
        if condition():
            return
        
        elapsed = time.time() - start_time
        if elapsed >= timeout:
            raise TimeoutError(error_message, timeout)
        
        time.sleep(check_interval)
