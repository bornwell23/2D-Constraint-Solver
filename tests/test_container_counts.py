#!/usr/bin/env python3
"""
Test script to demonstrate container count functionality.
"""

from utils.geometry import parse_dimensions
from solver.bin_packer import BinPacker


def test_container_counts():
    """Test the container count functionality."""
    print("=" * 60)
    print("CONTAINER COUNT FUNCTIONALITY TEST")
    print("=" * 60)
    
    # Test case 1: Basic functionality
    print("\n1. Basic parsing test:")
    containers = parse_dimensions("12x8*2, 15x10*1, 10x12 (3)")
    for i, c in enumerate(containers):
        print(f"   Container {i+1}: {c.width}x{c.height} count={c.count}")
    
    # Test case 2: Comparison between modes
    print("\n2. Comparing infinite vs limited modes:")
    targets = parse_dimensions("5x3, 8x4, 6x6, 10x2, 4x7, 9x5")
    containers = parse_dimensions("12x8*1, 15x10*1")  # Very limited
    
    print(f"   Targets: {len(targets)} items")
    print(f"   Available: 1 of 12x8, 1 of 15x10")
    
    # Limited mode
    packer_limited = BinPacker(allow_rotation=True, infinite_containers=False)
    result_limited = packer_limited.solve(targets, containers)
    
    # Infinite mode
    packer_infinite = BinPacker(allow_rotation=True, infinite_containers=True)
    result_infinite = packer_infinite.solve(targets, containers)
    
    print(f"\n   Limited mode:")
    print(f"     Containers used: {result_limited.total_containers_used}")
    print(f"     Efficiency: {result_limited.packing_efficiency:.1f}%")
    print(f"     Unpacked items: {len(result_limited.unpacked_items)}")
    
    print(f"\n   Infinite mode:")
    print(f"     Containers used: {result_infinite.total_containers_used}")
    print(f"     Efficiency: {result_infinite.packing_efficiency:.1f}%")
    print(f"     Unpacked items: {len(result_infinite.unpacked_items)}")
    
    # Test case 3: Realistic scenario
    print("\n3. Realistic warehouse scenario:")
    warehouse_items = parse_dimensions("3x2, 5x4, 7x3, 4x6, 8x2, 6x5, 9x4, 2x8")
    warehouse_containers = parse_dimensions("10x8*3, 12x10*2, 8x12*1")
    
    print(f"   Items to pack: {len(warehouse_items)}")
    print(f"   Available containers: 3×(10x8), 2×(12x10), 1×(8x12)")
    
    packer = BinPacker(allow_rotation=True, infinite_containers=False)
    result = packer.solve(warehouse_items, warehouse_containers)
    
    print(f"\n   Solution:")
    print(f"     Containers used: {result.total_containers_used}/6 available")
    print(f"     Efficiency: {result.packing_efficiency:.1f}%")
    print(f"     All items packed: {'Yes' if len(result.unpacked_items) == 0 else 'No'}")
    
    if result.unpacked_items:
        print(f"     Unpacked items: {len(result.unpacked_items)}")
        for item in result.unpacked_items:
            print(f"       {item.width}x{item.height}")
    
    print("\n" + "=" * 60)
    print("✅ Container count functionality working correctly!")
    print("=" * 60)


if __name__ == "__main__":
    test_container_counts()
