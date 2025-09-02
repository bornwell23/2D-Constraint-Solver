"""
Geometric utilities for 2D rectangle operations.
"""

from typing import List, Tuple, NamedTuple
from dataclasses import dataclass


@dataclass
class Rectangle:
    """Represents a 2D rectangle with width and height."""
    width: float
    height: float
    x: float = 0  # Position for placement
    y: float = 0
    id: int = -1  # Identifier for tracking
    count: int = 1  # Number of containers available (for container rectangles)
    
    @property
    def area(self) -> float:
        """Calculate the area of the rectangle."""
        return self.width * self.height
    
    def can_contain(self, other: 'Rectangle', allow_rotation: bool = True) -> bool:
        """
        Check if this rectangle can contain another rectangle.
        
        Args:
            other: The rectangle to check if it can be contained
            allow_rotation: Whether to allow 90-degree rotation of the other rectangle
            
        Returns:
            True if this rectangle can contain the other rectangle
        """
        # Check direct fit
        if self.width >= other.width and self.height >= other.height:
            return True
        
        # Check rotated fit if rotation is allowed
        if allow_rotation and self.width >= other.height and self.height >= other.width:
            return True
        
        return False
    
    def fits_at_position(self, x: float, y: float, container: 'Rectangle') -> bool:
        """
        Check if this rectangle fits at the given position within a container.
        
        Args:
            x: X coordinate for placement
            y: Y coordinate for placement
            container: The container rectangle
            
        Returns:
            True if the rectangle fits at the position
        """
        return (x + self.width <= container.width and 
                y + self.height <= container.height)
    
    def overlaps_with(self, other: 'Rectangle') -> bool:
        """
        Check if this rectangle overlaps with another rectangle.
        
        Args:
            other: The other rectangle to check overlap with
            
        Returns:
            True if the rectangles overlap
        """
        return not (self.x + self.width <= other.x or 
                   other.x + other.width <= self.x or
                   self.y + self.height <= other.y or 
                   other.y + other.height <= self.y)
    
    def rotate(self) -> 'Rectangle':
        """
        Return a new rectangle rotated 90 degrees.
        
        Returns:
            A new Rectangle with width and height swapped
        """
        return Rectangle(
            width=self.height,
            height=self.width,
            x=self.x,
            y=self.y,
            id=self.id,
            count=self.count
        )
    
    def __str__(self) -> str:
        return f"Rectangle({self.width}x{self.height})"
    
    def __repr__(self) -> str:
        return f"Rectangle(width={self.width}, height={self.height}, x={self.x}, y={self.y}, id={self.id}, count={self.count})"


def parse_dimensions(dimension_string: str) -> List[Rectangle]:
    """
    Parse a string of dimensions into a list of Rectangle objects.
    
    Supports formats like:
    - "10x5, 15x8, 20x10"
    - "10 x 5; 15 x 8; 20 x 10"
    - "10x5*2, 15x8*3" (with counts - 2 items of 10x5, 3 items of 15x8)
    - "10x5 (2), 15x8 (3)" (alternative count format)
    
    When counts are specified, multiple Rectangle objects are created for each count.
    
    Args:
        dimension_string: String containing dimension specifications
        
    Returns:
        List of Rectangle objects (expanded based on counts)
        
    Raises:
        ValueError: If the dimension string cannot be parsed
    """
    if not dimension_string.strip():
        return []
    
    rectangles = []
    
    # Replace various separators with commas for consistent parsing
    normalized = dimension_string.replace(';', ',').replace('\n', ',')
    
    # Split by commas and process each dimension
    parts = [part.strip() for part in normalized.split(',') if part.strip()]
    
    rectangle_id = 0  # Global ID counter
    
    for i, part in enumerate(parts):
        try:
            count = 1  # Default count
            
            # Check for count notation: "10x5*3" or "10x5 (3)"
            if '*' in part:
                dimension_part, count_part = part.split('*', 1)
                count = int(count_part.strip())
                part = dimension_part.strip()
            elif '(' in part and ')' in part:
                # Handle format like "10x5 (3)"
                if part.endswith(')'):
                    dimension_part = part[:part.rfind('(')].strip()
                    count_part = part[part.rfind('(')+1:part.rfind(')')].strip()
                    count = int(count_part)
                    part = dimension_part
            
            # Handle different formats: "10x5", "10 x 5", "10,5", "10 5"
            if 'x' in part.lower():
                width_str, height_str = part.lower().split('x', 1)
            elif ' ' in part:
                width_str, height_str = part.split(None, 1)
            else:
                raise ValueError(f"Cannot parse dimension: {part}")
            
            width = float(width_str.strip())
            height = float(height_str.strip())
            
            if width <= 0 or height <= 0:
                raise ValueError(f"Dimensions must be positive: {width}x{height}")
            
            if count <= 0:
                raise ValueError(f"Count must be positive: {count}")
            
            # Create multiple rectangles based on count
            for _ in range(count):
                rectangles.append(Rectangle(width=width, height=height, id=rectangle_id, count=1))
                rectangle_id += 1
            
        except (ValueError, IndexError) as e:
            raise ValueError(f"Invalid dimension format: '{part}'. Expected format like '10x5' or '10x5*2' or '10x5 (2)'") from e
    
    return rectangles


def parse_containers(dimension_string: str) -> List[Rectangle]:
    """
    Parse container dimensions with count support.
    Unlike parse_dimensions, this keeps the count property for container management.
    
    Supports formats like:
    - "12x8, 15x10" (infinite supply - count=1 but infinite mode handles this)
    - "12x8*2, 15x10*3" (2 containers of 12x8, 3 containers of 15x10)
    - "12x8 (2), 15x10 (3)" (alternative count format)
    
    Args:
        dimension_string: String containing container dimension specifications
        
    Returns:
        List of Rectangle objects with count property preserved
        
    Raises:
        ValueError: If the dimension string cannot be parsed
    """
    if not dimension_string.strip():
        return []
    
    rectangles = []
    
    # Replace various separators with commas for consistent parsing
    normalized = dimension_string.replace(';', ',').replace('\n', ',')
    
    # Split by commas and process each dimension
    parts = [part.strip() for part in normalized.split(',') if part.strip()]
    
    for i, part in enumerate(parts):
        try:
            count = 1  # Default count
            
            # Check for count notation: "10x5*3" or "10x5 (3)"
            if '*' in part:
                dimension_part, count_part = part.split('*', 1)
                count = int(count_part.strip())
                part = dimension_part.strip()
            elif '(' in part and ')' in part:
                # Handle format like "10x5 (3)"
                if part.endswith(')'):
                    dimension_part = part[:part.rfind('(')].strip()
                    count_part = part[part.rfind('(')+1:part.rfind(')')].strip()
                    count = int(count_part)
                    part = dimension_part
            
            # Handle different formats: "10x5", "10 x 5", "10,5", "10 5"
            if 'x' in part.lower():
                width_str, height_str = part.lower().split('x', 1)
            elif ' ' in part:
                width_str, height_str = part.split(None, 1)
            else:
                raise ValueError(f"Cannot parse dimension: {part}")
            
            width = float(width_str.strip())
            height = float(height_str.strip())
            
            if width <= 0 or height <= 0:
                raise ValueError(f"Dimensions must be positive: {width}x{height}")
            
            if count <= 0:
                raise ValueError(f"Count must be positive: {count}")
            
            rectangles.append(Rectangle(width=width, height=height, id=i, count=count))
            
        except (ValueError, IndexError) as e:
            raise ValueError(f"Invalid dimension format: '{part}'. Expected format like '10x5' or '10x5*2' or '10x5 (2)'") from e
    
    return rectangles


def sort_rectangles_by_area(rectangles: List[Rectangle], descending: bool = True) -> List[Rectangle]:
    """
    Sort rectangles by area.
    
    Args:
        rectangles: List of rectangles to sort
        descending: If True, sort in descending order (largest first)
        
    Returns:
        Sorted list of rectangles
    """
    return sorted(rectangles, key=lambda r: r.area, reverse=descending)


def sort_rectangles_by_max_dimension(rectangles: List[Rectangle], descending: bool = True) -> List[Rectangle]:
    """
    Sort rectangles by their maximum dimension (width or height).
    
    Args:
        rectangles: List of rectangles to sort
        descending: If True, sort in descending order (largest first)
        
    Returns:
        Sorted list of rectangles
    """
    return sorted(rectangles, key=lambda r: max(r.width, r.height), reverse=descending)
