"""
Unit tests for Region class.
"""

import pytest
from screen_control.region import Region
from screen_control.exceptions import RegionError


def test_region_creation():
    """Test basic region creation."""
    region = Region(x=10, y=20, width=100, height=200)
    assert region.x == 10
    assert region.y == 20
    assert region.width == 100
    assert region.height == 200


def test_region_validation():
    """Test region validation."""
    # Valid region
    Region(x=0, y=0, width=100, height=100)
    
    # Invalid: negative width
    with pytest.raises(RegionError):
        Region(x=0, y=0, width=-100, height=100)
    
    # Invalid: zero height
    with pytest.raises(RegionError):
        Region(x=0, y=0, width=100, height=0)
    
    # Invalid: negative x
    with pytest.raises(RegionError):
        Region(x=-10, y=0, width=100, height=100)
    
    # Invalid: negative y
    with pytest.raises(RegionError):
        Region(x=0, y=-10, width=100, height=100)


def test_region_center():
    """Test center property."""
    region = Region(x=0, y=0, width=100, height=200)
    assert region.center == (50, 100)
    
    region = Region(x=10, y=20, width=100, height=100)
    assert region.center == (60, 70)


def test_region_corners():
    """Test corner properties."""
    region = Region(x=10, y=20, width=100, height=200)
    
    assert region.top_left == (10, 20)
    assert region.top_right == (110, 20)
    assert region.bottom_left == (10, 220)
    assert region.bottom_right == (110, 220)


def test_region_contains():
    """Test contains method."""
    region = Region(x=10, y=20, width=100, height=200)
    
    # Points inside
    assert region.contains(50, 100) is True
    assert region.contains(10, 20) is True
    assert region.contains(110, 220) is True
    
    # Points outside
    assert region.contains(5, 100) is False
    assert region.contains(50, 10) is False
    assert region.contains(120, 100) is False
    assert region.contains(50, 230) is False


def test_region_intersects():
    """Test intersects method."""
    region1 = Region(x=0, y=0, width=100, height=100)
    
    # Intersecting region
    region2 = Region(x=50, y=50, width=100, height=100)
    assert region1.intersects(region2) is True
    assert region2.intersects(region1) is True
    
    # Non-intersecting region
    region3 = Region(x=150, y=150, width=100, height=100)
    assert region1.intersects(region3) is False
    assert region3.intersects(region1) is False
    
    # Adjacent regions (touching but not overlapping)
    region4 = Region(x=100, y=0, width=100, height=100)
    assert region1.intersects(region4) is False


def test_region_expand():
    """Test expand method."""
    region = Region(x=50, y=50, width=100, height=100)
    
    expanded = region.expand(10)
    assert expanded.x == 40
    assert expanded.y == 40
    assert expanded.width == 120
    assert expanded.height == 120
    
    # Expand near screen edge (x=0, y=0)
    region_edge = Region(x=5, y=5, width=100, height=100)
    expanded_edge = region_edge.expand(10)
    assert expanded_edge.x == 0  # Clamped to 0
    assert expanded_edge.y == 0  # Clamped to 0


def test_region_to_tuple():
    """Test to_tuple method."""
    region = Region(x=10, y=20, width=100, height=200)
    assert region.to_tuple() == (10, 20, 100, 200)


def test_region_from_bounds():
    """Test from_bounds class method."""
    region = Region.from_bounds(left=10, top=20, right=110, bottom=220)
    assert region.x == 10
    assert region.y == 20
    assert region.width == 100
    assert region.height == 200


def test_region_repr():
    """Test string representation."""
    region = Region(x=10, y=20, width=100, height=200)
    repr_str = repr(region)
    assert "Region" in repr_str
    assert "x=10" in repr_str
    assert "y=20" in repr_str
    assert "width=100" in repr_str
    assert "height=200" in repr_str
