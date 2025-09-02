"""
Unit tests for the bin packing solver.
"""

import unittest
from solver.bin_packer import BinPacker, PackingResult
from utils.geometry import Rectangle


class TestBinPacker(unittest.TestCase):
    """Test cases for the BinPacker class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.packer = BinPacker(allow_rotation=True)
    
    def test_empty_inputs(self):
        """Test with empty inputs."""
        result = self.packer.solve([], [])
        self.assertEqual(result.total_containers_used, 0)
        self.assertEqual(len(result.unpacked_items), 0)
    
    def test_no_containers(self):
        """Test with items but no containers."""
        items = [Rectangle(5, 3)]
        result = self.packer.solve(items, [])
        self.assertEqual(result.total_containers_used, 0)
        self.assertEqual(len(result.unpacked_items), 1)
    
    def test_simple_packing(self):
        """Test simple successful packing."""
        items = [Rectangle(5, 3), Rectangle(4, 2)]
        containers = [Rectangle(10, 10)]
        
        result = self.packer.solve(items, containers)
        
        self.assertEqual(result.total_containers_used, 1)
        self.assertEqual(len(result.unpacked_items), 0)
        self.assertEqual(len(result.packed_items[0]), 2)
    
    def test_item_too_large(self):
        """Test with item that doesn't fit in any container."""
        items = [Rectangle(15, 15)]
        containers = [Rectangle(10, 10)]
        
        result = self.packer.solve(items, containers)
        
        self.assertEqual(result.total_containers_used, 0)
        self.assertEqual(len(result.unpacked_items), 1)
    
    def test_rotation_needed(self):
        """Test case where rotation is needed for optimal packing."""
        items = [Rectangle(8, 3)]  # Fits in 10x5 only when rotated
        containers = [Rectangle(5, 10)]
        
        result = self.packer.solve(items, containers)
        
        self.assertEqual(result.total_containers_used, 1)
        self.assertEqual(len(result.unpacked_items), 0)
    
    def test_multiple_containers_needed(self):
        """Test case requiring multiple containers."""
        items = [Rectangle(8, 8), Rectangle(8, 8), Rectangle(8, 8)]
        containers = [Rectangle(10, 10)]  # Each container can fit only one item
        
        result = self.packer.solve(items, containers)
        
        self.assertEqual(result.total_containers_used, 3)
        self.assertEqual(len(result.unpacked_items), 0)


class TestPackingResult(unittest.TestCase):
    """Test cases for the PackingResult class."""
    
    def test_packing_efficiency_calculation(self):
        """Test packing efficiency calculation."""
        containers = [Rectangle(10, 10)]  # area = 100
        packed_items = [[Rectangle(5, 5), Rectangle(3, 3)]]  # areas = 25 + 9 = 34
        
        result = PackingResult(
            used_containers=containers,
            packed_items=packed_items,
            unpacked_items=[],
            total_containers_used=1
        )
        
        expected_efficiency = (34 / 100) * 100  # 34%
        self.assertAlmostEqual(result.packing_efficiency, expected_efficiency, places=1)


if __name__ == '__main__':
    unittest.main()
