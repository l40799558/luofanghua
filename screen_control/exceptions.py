"""
Custom exception classes for screen control operations.
"""


class ScreenControlError(Exception):
    """Base exception for all screen control errors."""
    pass


class TimeoutError(ScreenControlError):
    """Raised when an operation times out."""
    
    def __init__(self, message: str, timeout: float):
        """
        Initialize timeout error.
        
        Args:
            message: Error message
            timeout: Timeout duration in seconds
        """
        super().__init__(f"{message} (timeout: {timeout}s)")
        self.timeout = timeout


class ImageNotFoundError(ScreenControlError):
    """Raised when a template image cannot be found on screen."""
    
    def __init__(self, template_name: str, confidence: float = None):
        """
        Initialize image not found error.
        
        Args:
            template_name: Name of the template image
            confidence: Confidence threshold used
        """
        msg = f"Image '{template_name}' not found on screen"
        if confidence is not None:
            msg += f" (confidence threshold: {confidence})"
        super().__init__(msg)
        self.template_name = template_name
        self.confidence = confidence


class RegionError(ScreenControlError):
    """Raised when a region definition is invalid."""
    pass


class TemplateLoadError(ScreenControlError):
    """Raised when a template cannot be loaded."""
    
    def __init__(self, template_path: str, reason: str):
        """
        Initialize template load error.
        
        Args:
            template_path: Path to the template file
            reason: Reason for the error
        """
        super().__init__(f"Failed to load template '{template_path}': {reason}")
        self.template_path = template_path
        self.reason = reason
