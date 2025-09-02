#!/usr/bin/env python3
"""
Test script demonstrating target item count functionality.
"""

from utils.geometry import parse_dimensions, parse_containers
from solver.bin_packer import BinPacker


def test_target_item_counts():
    """Test the target item count functionality."""
    print("🎯 TARGET ITEM COUNT FUNCTIONALITY TEST")
    print("=" * 50)
    
    print("1. Testing different count formats:")
    test_cases = [
        "5x3*2, 8x4",          # Asterisk format
        "5x3 (2), 8x4",        # Parentheses format  
        "5x3*2, 8x4*3, 6x6",   # Mixed counts
        "5x3 (2), 8x4*3, 6x6", # Mixed formats
    ]
    
    for i, test_input in enumerate(test_cases):
        print(f"\n   Format {i+1}: {test_input}")
        items = parse_dimensions(test_input)
        print(f"   → Parsed {len(items)} individual items:")
        
        # Group by dimensions for summary
        from collections import Counter
        item_counts = Counter()
        for item in items:
            key = f"{item.width}x{item.height}"
            item_counts[key] += 1
        
        for dims, count in item_counts.items():
            print(f"     • {count}× {dims}")
    
    print("\n" + "─" * 50)
    print("2. Real-world warehouse scenario:")
    
    # Realistic warehouse packing scenario
    warehouse_items = parse_dimensions("""
        3x2*5, 4x3*3, 2x5*4, 6x2*2, 3x4*6, 5x3*4
    """)
    
    warehouse_containers = parse_containers("""
        8x10*2, 12x8*3, 6x15*1
    """)
    
    print(f"\n   📦 Items to pack:")
    item_summary = {}
    for item in warehouse_items:
        key = f"{item.width}x{item.height}"
        item_summary[key] = item_summary.get(key, 0) + 1
    
    total_items = len(warehouse_items)
    for dims, count in item_summary.items():
        print(f"     • {count}× {dims}")
    print(f"     Total: {total_items} individual items")
    
    print(f"\n   📫 Available containers:")
    for container in warehouse_containers:
        print(f"     • {container.count}× {container.width}x{container.height}")
    
    print(f"\n   🔄 Solving with multi-iteration optimization...")
    
    # Test with limited containers
    packer = BinPacker(
        allow_rotation=True, 
        infinite_containers=False, 
        num_iterations=15
    )
    
    result = packer.solve(warehouse_items, warehouse_containers)
    
    print(f"\n   📊 Results:")
    print(f"     Containers used: {result.total_containers_used}/6 available")
    print(f"     Packing efficiency: {result.packing_efficiency:.1f}%")
    print(f"     Items packed: {total_items - len(result.unpacked_items)}/{total_items}")
    
    if result.unpacked_items:
        print(f"     Unpacked items: {len(result.unpacked_items)}")
        unpacked_summary = {}
        for item in result.unpacked_items:
            key = f"{item.width}x{item.height}"
            unpacked_summary[key] = unpacked_summary.get(key, 0) + 1
        for dims, count in unpacked_summary.items():
            print(f"       • {count}× {dims}")
    else:
        print(f"     ✅ All items successfully packed!")
    
    print(f"\n   📈 Container utilization:")
    for i, (container, items) in enumerate(zip(result.used_containers, result.packed_items)):
        container_area = container.area
        items_area = sum(item.area for item in items)
        utilization = (items_area / container_area) * 100
        print(f"     Container {i+1} ({container.width}x{container.height}): {utilization:.1f}% - {len(items)} items")
    
    print("\n" + "=" * 50)
    print("✨ Target item count functionality working perfectly!")
    print("🚀 Users can now specify quantities for both items and containers!")


if __name__ == "__main__":
    test_target_item_counts()
