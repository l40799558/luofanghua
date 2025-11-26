"""
Region definition utilities for screen control operations.
"""

from dataclasses import dataclass
from typing import Tuple, Optional
from screen_control.exceptions import RegionError


@dataclass
class Region:
    """
    Represents a rectangular region on the screen.
    
    Attributes:
        x: X-coordinate of the top-left corner
        y: Y-coordinate of the top-left corner
        width: Width of the region
        height: Height of the region
    """
    x: int
    y: int
    width: int
    height: int
    
    def __post_init__(self):
        """Validate region parameters."""
        if self.width <= 0:
            raise RegionError(f"Width must be positive, got {self.width}")
        if self.height <= 0:
            raise RegionError(f"Height must be positive, got {self.height}")
        if self.x < 0:
            raise RegionError(f"X coordinate must be non-negative, got {self.x}")
        if self.y < 0:
            raise RegionError(f"Y coordinate must be non-negative, got {self.y}")
    
    @property
    def center(self) -> Tuple[int, int]:
        """Get the center coordinates of the region."""
        return (self.x + self.width // 2, self.y + self.height // 2)
    
    @property
    def top_left(self) -> Tuple[int, int]:
        """Get the top-left coordinates of the region."""
        return (self.x, self.y)
    
    @property
    def top_right(self) -> Tuple[int, int]:
        """Get the top-right coordinates of the region."""
        return (self.x + self.width, self.y)
    
    @property
    def bottom_left(self) -> Tuple[int, int]:
        """Get the bottom-left coordinates of the region."""
        return (self.x, self.y + self.height)
    
    @property
    def bottom_right(self) -> Tuple[int, int]:
        """Get the bottom-right coordinates of the region."""
        return (self.x + self.width, self.y + self.height)
    
    def contains(self, x: int, y: int) -> bool:
        """
        Check if a point is within the region.
        
        Args:
            x: X-coordinate of the point
            y: Y-coordinate of the point
            
        Returns:
            True if the point is within the region, False otherwise
        """
        return (self.x <= x <= self.x + self.width and
                self.y <= y <= self.y + self.height)
    
    def intersects(self, other: 'Region') -> bool:
        """
        Check if this region intersects with another region.
        
        Args:
            other: Another region to check intersection with
            
        Returns:
            True if the regions intersect, False otherwise
        """
        return not (self.x + self.width < other.x or
                   other.x + other.width < self.x or
                   self.y + self.height < other.y or
                   other.y + other.height < self.y)
    
    def expand(self, margin: int) -> 'Region':
        """
        Create a new region expanded by a margin in all directions.
        
        Args:
            margin: Pixels to expand in each direction
            
        Returns:
            New expanded Region
        """
        return Region(
            x=max(0, self.x - margin),
            y=max(0, self.y - margin),
            width=self.width + 2 * margin,
            height=self.height + 2 * margin
        )
    
    def to_tuple(self) -> Tuple[int, int, int, int]:
        """
        Convert region to tuple format (x, y, width, height).
        
        Returns:
            Tuple of (x, y, width, height)
        """
        return (self.x, self.y, self.width, self.height)
    
    @classmethod
    def from_bounds(cls, left: int, top: int, right: int, bottom: int) -> 'Region':
        """
        Create a Region from boundary coordinates.
        
        Args:
            left: Left boundary (x)
            top: Top boundary (y)
            right: Right boundary (x + width)
            bottom: Bottom boundary (y + height)
            
        Returns:
            New Region instance
        """
        return cls(
            x=left,
            y=top,
            width=right - left,
            height=bottom - top
        )
    
    def __repr__(self) -> str:
        """String representation of the region."""
        return f"Region(x={self.x}, y={self.y}, width={self.width}, height={self.height})"
