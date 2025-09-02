"""
Unit tests for the geometry utilities.
"""

import unittest
from utils.geometry import Rectangle, parse_dimensions, sort_rectangles_by_area


class TestRectangle(unittest.TestCase):
    """Test cases for the Rectangle class."""
    
    def test_rectangle_creation(self):
        """Test rectangle creation and properties."""
        rect = Rectangle(10, 5)
        self.assertEqual(rect.width, 10)
        self.assertEqual(rect.height, 5)
        self.assertEqual(rect.area, 50)
    
    def test_can_contain(self):
        """Test the can_contain method."""
        container = Rectangle(10, 8)
        item1 = Rectangle(5, 3)  # Fits normally
        item2 = Rectangle(6, 9)  # Fits only when rotated
        item3 = Rectangle(12, 4)  # Doesn't fit
        
        self.assertTrue(container.can_contain(item1))
        self.assertTrue(container.can_contain(item2, allow_rotation=True))
        self.assertFalse(container.can_contain(item2, allow_rotation=False))
        self.assertFalse(container.can_contain(item3))
    
    def test_rotation(self):
        """Test rectangle rotation."""
        rect = Rectangle(10, 5, 2, 3, 1)
        rotated = rect.rotate()
        
        self.assertEqual(rotated.width, 5)
        self.assertEqual(rotated.height, 10)
        self.assertEqual(rotated.x, 2)
        self.assertEqual(rotated.y, 3)
        self.assertEqual(rotated.id, 1)
    
    def test_overlaps_with(self):
        """Test overlap detection."""
        rect1 = Rectangle(5, 5, 0, 0)
        rect2 = Rectangle(3, 3, 2, 2)  # Overlaps
        rect3 = Rectangle(3, 3, 6, 6)  # No overlap
        
        self.assertTrue(rect1.overlaps_with(rect2))
        self.assertFalse(rect1.overlaps_with(rect3))


class TestDimensionParsing(unittest.TestCase):
    """Test cases for dimension parsing."""
    
    def test_parse_simple_format(self):
        """Test parsing simple 'widthxheight' format."""
        rectangles = parse_dimensions("10x5, 15x8, 20x10")
        
        self.assertEqual(len(rectangles), 3)
        self.assertEqual(rectangles[0].width, 10)
        self.assertEqual(rectangles[0].height, 5)
        self.assertEqual(rectangles[1].width, 15)
        self.assertEqual(rectangles[1].height, 8)
    
    def test_parse_with_spaces(self):
        """Test parsing with spaces."""
        rectangles = parse_dimensions("10 x 5, 15 x 8")
        
        self.assertEqual(len(rectangles), 2)
        self.assertEqual(rectangles[0].width, 10)
        self.assertEqual(rectangles[0].height, 5)
    
    def test_parse_empty_string(self):
        """Test parsing empty string."""
        rectangles = parse_dimensions("")
        self.assertEqual(len(rectangles), 0)
    
    def test_parse_invalid_format(self):
        """Test parsing invalid format."""
        with self.assertRaises(ValueError):
            parse_dimensions("invalid format")
    
    def test_parse_negative_dimensions(self):
        """Test parsing negative dimensions."""
        with self.assertRaises(ValueError):
            parse_dimensions("-10x5")


class TestSorting(unittest.TestCase):
    """Test cases for rectangle sorting."""
    
    def test_sort_by_area(self):
        """Test sorting rectangles by area."""
        rectangles = [
            Rectangle(2, 3),  # area = 6
            Rectangle(4, 5),  # area = 20
            Rectangle(1, 10), # area = 10
        ]
        
        sorted_rects = sort_rectangles_by_area(rectangles, descending=True)
        areas = [rect.area for rect in sorted_rects]
        
        self.assertEqual(areas, [20, 10, 6])


if __name__ == '__main__':
    unittest.main()
