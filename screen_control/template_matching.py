"""
Template matching with fuzzy matching and confidence thresholds.
"""

from dataclasses import dataclass
from typing import List, Optional, Union
import cv2
import numpy as np
from screen_control.region import Region
from screen_control.exceptions import ImageNotFoundError
from screen_control.image_provider import ImageProvider, LiveImageProvider


@dataclass
class TemplateMatchResult:
    """
    Result of a template matching operation.
    
    Attributes:
        x: X-coordinate of the match (top-left corner)
        y: Y-coordinate of the match (top-left corner)
        width: Width of the matched template
        height: Height of the matched template
        confidence: Confidence score of the match (0.0-1.0)
    """
    x: int
    y: int
    width: int
    height: int
    confidence: float
    
    @property
    def center(self) -> tuple[int, int]:
        """Get the center coordinates of the match."""
        return (self.x + self.width // 2, self.y + self.height // 2)
    
    @property
    def region(self) -> Region:
        """Get the match as a Region object."""
        return Region(self.x, self.y, self.width, self.height)
    
    def __repr__(self) -> str:
        """String representation of the match result."""
        return (f"TemplateMatchResult(x={self.x}, y={self.y}, "
                f"width={self.width}, height={self.height}, "
                f"confidence={self.confidence:.3f})")


def find_template(
    template: Union[str, np.ndarray],
    confidence: float = 0.8,
    region: Optional[Region] = None,
    method: int = cv2.TM_CCOEFF_NORMED,
    grayscale: bool = True,
    image_provider: Optional[ImageProvider] = None
) -> TemplateMatchResult:
    """
    Find a template image on the screen.
    
    Args:
        template: Template image (numpy array) or path to template file
        confidence: Minimum confidence threshold (0.0-1.0)
        region: Optional region to search within
        method: OpenCV template matching method
        grayscale: Whether to convert images to grayscale before matching
        image_provider: Optional image provider for dependency injection
        
    Returns:
        TemplateMatchResult with the best match
        
    Raises:
        ImageNotFoundError: If template is not found with sufficient confidence
    """
    if image_provider is None:
        image_provider = LiveImageProvider()
    
    # Load template if it's a string path
    if isinstance(template, str):
        template_img = cv2.imread(template)
        if template_img is None:
            raise ImageNotFoundError(template, confidence)
        template_name = template
    else:
        template_img = template
        template_name = "template"
    
    # Capture screenshot
    screenshot = image_provider.capture(region)
    
    # Convert to grayscale if requested
    if grayscale:
        screenshot_gray = cv2.cvtColor(screenshot, cv2.COLOR_BGR2GRAY)
        template_gray = cv2.cvtColor(template_img, cv2.COLOR_BGR2GRAY)
    else:
        screenshot_gray = screenshot
        template_gray = template_img
    
    # Perform template matching
    result = cv2.matchTemplate(screenshot_gray, template_gray, method)
    
    # Find the best match
    min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
    
    # For TM_SQDIFF and TM_SQDIFF_NORMED, lower values are better
    if method in [cv2.TM_SQDIFF, cv2.TM_SQDIFF_NORMED]:
        match_confidence = 1.0 - min_val
        match_loc = min_loc
    else:
        match_confidence = max_val
        match_loc = max_loc
    
    # Check if match meets confidence threshold
    if match_confidence < confidence:
        raise ImageNotFoundError(template_name, confidence)
    
    # Calculate absolute coordinates (adjust for region if provided)
    x, y = match_loc
    if region:
        x += region.x
        y += region.y
    
    h, w = template_gray.shape[:2]
    
    return TemplateMatchResult(
        x=int(x),
        y=int(y),
        width=int(w),
        height=int(h),
        confidence=float(match_confidence)
    )


def find_all_templates(
    template: Union[str, np.ndarray],
    confidence: float = 0.8,
    region: Optional[Region] = None,
    method: int = cv2.TM_CCOEFF_NORMED,
    grayscale: bool = True,
    max_matches: Optional[int] = None,
    overlap_threshold: float = 0.5,
    image_provider: Optional[ImageProvider] = None
) -> List[TemplateMatchResult]:
    """
    Find all occurrences of a template image on the screen.
    
    Args:
        template: Template image (numpy array) or path to template file
        confidence: Minimum confidence threshold (0.0-1.0)
        region: Optional region to search within
        method: OpenCV template matching method
        grayscale: Whether to convert images to grayscale before matching
        max_matches: Maximum number of matches to return (None for unlimited)
        overlap_threshold: Threshold for non-maximum suppression (0.0-1.0)
        image_provider: Optional image provider for dependency injection
        
    Returns:
        List of TemplateMatchResult objects, sorted by confidence (highest first)
    """
    if image_provider is None:
        image_provider = LiveImageProvider()
    
    # Load template if it's a string path
    if isinstance(template, str):
        template_img = cv2.imread(template)
        if template_img is None:
            return []
    else:
        template_img = template
    
    # Capture screenshot
    screenshot = image_provider.capture(region)
    
    # Convert to grayscale if requested
    if grayscale:
        screenshot_gray = cv2.cvtColor(screenshot, cv2.COLOR_BGR2GRAY)
        template_gray = cv2.cvtColor(template_img, cv2.COLOR_BGR2GRAY)
    else:
        screenshot_gray = screenshot
        template_gray = template_img
    
    # Perform template matching
    result = cv2.matchTemplate(screenshot_gray, template_gray, method)
    
    # Get template dimensions
    h, w = template_gray.shape[:2]
    
    # Find all matches above threshold
    matches = []
    
    # For TM_SQDIFF and TM_SQDIFF_NORMED, lower values are better
    if method in [cv2.TM_SQDIFF, cv2.TM_SQDIFF_NORMED]:
        locations = np.where(result <= (1.0 - confidence))
        confidences = 1.0 - result[locations]
    else:
        locations = np.where(result >= confidence)
        confidences = result[locations]
    
    # Create match results
    for (y, x), conf in zip(zip(*locations), confidences):
        # Adjust for region if provided
        abs_x = int(x) + (region.x if region else 0)
        abs_y = int(y) + (region.y if region else 0)
        
        matches.append(TemplateMatchResult(
            x=abs_x,
            y=abs_y,
            width=int(w),
            height=int(h),
            confidence=float(conf)
        ))
    
    # Sort by confidence (highest first)
    matches.sort(key=lambda m: m.confidence, reverse=True)
    
    # Apply non-maximum suppression to remove overlapping matches
    if overlap_threshold < 1.0:
        matches = _non_maximum_suppression(matches, overlap_threshold)
    
    # Limit number of matches if requested
    if max_matches is not None:
        matches = matches[:max_matches]
    
    return matches


def _non_maximum_suppression(
    matches: List[TemplateMatchResult],
    overlap_threshold: float
) -> List[TemplateMatchResult]:
    """
    Apply non-maximum suppression to remove overlapping matches.
    
    Args:
        matches: List of match results (should be sorted by confidence)
        overlap_threshold: Overlap threshold (0.0-1.0)
        
    Returns:
        Filtered list of matches
    """
    if not matches:
        return matches
    
    filtered = []
    
    for match in matches:
        # Check if this match overlaps significantly with any accepted match
        is_overlapping = False
        
        for accepted in filtered:
            overlap = _calculate_overlap(match, accepted)
            if overlap > overlap_threshold:
                is_overlapping = True
                break
        
        if not is_overlapping:
            filtered.append(match)
    
    return filtered


def _calculate_overlap(match1: TemplateMatchResult, match2: TemplateMatchResult) -> float:
    """
    Calculate the overlap ratio between two matches.
    
    Args:
        match1: First match
        match2: Second match
        
    Returns:
        Overlap ratio (0.0-1.0)
    """
    # Calculate intersection
    x_left = max(match1.x, match2.x)
    y_top = max(match1.y, match2.y)
    x_right = min(match1.x + match1.width, match2.x + match2.width)
    y_bottom = min(match1.y + match1.height, match2.y + match2.height)
    
    if x_right < x_left or y_bottom < y_top:
        return 0.0
    
    intersection_area = (x_right - x_left) * (y_bottom - y_top)
    
    # Calculate union
    match1_area = match1.width * match1.height
    match2_area = match2.width * match2.height
    union_area = match1_area + match2_area - intersection_area
    
    return intersection_area / union_area if union_area > 0 else 0.0
