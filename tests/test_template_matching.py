"""
Unit tests for template matching.
"""

import pytest
import numpy as np
import cv2
from screen_control.template_matching import (
    find_template,
    find_all_templates,
    TemplateMatchResult,
    _calculate_overlap,
)
from screen_control.image_provider import MockImageProvider
from screen_control.region import Region
from screen_control.exceptions import ImageNotFoundError


def create_test_image_with_template(template_size=(50, 50), template_pos=(100, 100)):
    """Helper to create a test image with a template at a specific position."""
    # Create a blank image
    image = np.zeros((600, 800, 3), dtype=np.uint8)
    
    # Create a template (colored rectangle)
    template = np.ones((template_size[1], template_size[0], 3), dtype=np.uint8)
    template[:, :] = [0, 255, 0]  # Green
    
    # Place template in image
    x, y = template_pos
    image[y:y+template_size[1], x:x+template_size[0]] = template
    
    return image, template


def test_template_match_result():
    """Test TemplateMatchResult dataclass."""
    result = TemplateMatchResult(x=100, y=200, width=50, height=60, confidence=0.95)
    
    assert result.x == 100
    assert result.y == 200
    assert result.width == 50
    assert result.height == 60
    assert result.confidence == 0.95
    assert result.center == (125, 230)
    
    region = result.region
    assert region.x == 100
    assert region.y == 200
    assert region.width == 50
    assert region.height == 60


def test_find_template_basic():
    """Test basic template finding."""
    image, template = create_test_image_with_template(
        template_size=(50, 50),
        template_pos=(100, 100)
    )
    
    provider = MockImageProvider(image)
    
    result = find_template(
        template=template,
        confidence=0.8,
        image_provider=provider
    )
    
    # Should find template at position (100, 100)
    assert result.x == 100
    assert result.y == 100
    assert result.width == 50
    assert result.height == 50
    assert result.confidence >= 0.8


def test_find_template_not_found():
    """Test template not found scenario."""
    image = np.zeros((600, 800, 3), dtype=np.uint8)
    template = np.ones((50, 50, 3), dtype=np.uint8) * 255
    
    provider = MockImageProvider(image)
    
    with pytest.raises(ImageNotFoundError):
        find_template(
            template=template,
            confidence=0.8,
            image_provider=provider
        )


def test_find_template_with_region():
    """Test finding template within a specific region."""
    image, template = create_test_image_with_template(
        template_size=(50, 50),
        template_pos=(100, 100)
    )
    
    provider = MockImageProvider(image)
    
    # Search in region that contains the template
    region = Region(x=50, y=50, width=200, height=200)
    result = find_template(
        template=template,
        confidence=0.8,
        region=region,
        image_provider=provider
    )
    
    # Result coordinates should be absolute (not relative to region)
    assert result.x == 100
    assert result.y == 100


def test_find_template_outside_region():
    """Test that template outside search region is not found."""
    image, template = create_test_image_with_template(
        template_size=(50, 50),
        template_pos=(100, 100)
    )
    
    provider = MockImageProvider(image)
    
    # Search in region that doesn't contain the template
    region = Region(x=300, y=300, width=200, height=200)
    
    with pytest.raises(ImageNotFoundError):
        find_template(
            template=template,
            confidence=0.8,
            region=region,
            image_provider=provider
        )


def test_find_all_templates():
    """Test finding multiple occurrences of a template."""
    # Create image with multiple templates
    image = np.zeros((600, 800, 3), dtype=np.uint8)
    template = np.ones((50, 50, 3), dtype=np.uint8)
    template[:, :] = [0, 255, 0]
    
    # Place template in multiple positions
    positions = [(100, 100), (300, 100), (100, 300)]
    for x, y in positions:
        image[y:y+50, x:x+50] = template
    
    provider = MockImageProvider(image)
    
    results = find_all_templates(
        template=template,
        confidence=0.8,
        image_provider=provider
    )
    
    # Should find all three
    assert len(results) == 3
    
    # Results should be sorted by confidence (highest first)
    for i in range(len(results) - 1):
        assert results[i].confidence >= results[i + 1].confidence


def test_find_all_templates_max_matches():
    """Test limiting number of matches."""
    # Create image with multiple templates
    image = np.zeros((600, 800, 3), dtype=np.uint8)
    template = np.ones((50, 50, 3), dtype=np.uint8)
    template[:, :] = [0, 255, 0]
    
    positions = [(100, 100), (300, 100), (500, 100), (100, 300)]
    for x, y in positions:
        image[y:y+50, x:x+50] = template
    
    provider = MockImageProvider(image)
    
    results = find_all_templates(
        template=template,
        confidence=0.8,
        max_matches=2,
        image_provider=provider
    )
    
    # Should find only 2
    assert len(results) == 2


def test_calculate_overlap():
    """Test overlap calculation between matches."""
    match1 = TemplateMatchResult(x=0, y=0, width=100, height=100, confidence=0.9)
    match2 = TemplateMatchResult(x=50, y=50, width=100, height=100, confidence=0.9)
    
    overlap = _calculate_overlap(match1, match2)
    
    # 50x50 intersection, 100x100 + 100x100 - 50x50 union
    expected = (50 * 50) / (100 * 100 + 100 * 100 - 50 * 50)
    assert abs(overlap - expected) < 0.01


def test_calculate_overlap_no_intersection():
    """Test overlap calculation with no intersection."""
    match1 = TemplateMatchResult(x=0, y=0, width=100, height=100, confidence=0.9)
    match2 = TemplateMatchResult(x=200, y=200, width=100, height=100, confidence=0.9)
    
    overlap = _calculate_overlap(match1, match2)
    assert overlap == 0.0


def test_template_match_repr():
    """Test string representation of TemplateMatchResult."""
    result = TemplateMatchResult(x=100, y=200, width=50, height=60, confidence=0.95)
    repr_str = repr(result)
    
    assert "TemplateMatchResult" in repr_str
    assert "100" in repr_str
    assert "200" in repr_str
    assert "0.950" in repr_str
