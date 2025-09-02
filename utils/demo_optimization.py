#!/usr/bin/env python3
"""
Demonstration script showing the improvement from multi-iteration optimization.
"""

import time
from utils.geometry import parse_dimensions
from solver.bin_packer import BinPacker


def demonstrate_optimization():
    """Demonstrate the improvement from multi-iteration optimization."""
    print("🚀 MULTI-ITERATION OPTIMIZATION DEMONSTRATION")
    print("=" * 60)
    
    # Test case with many small items that can be arranged in different ways
    targets = parse_dimensions("""
        3x2, 4x3, 2x5, 6x2, 3x4, 5x3, 2x7, 4x4, 3x5, 5x2,
        4x2, 3x3, 2x4, 5x4, 6x3, 2x6, 4x5, 3x6, 5x5, 2x3
    """)
    
    containers = parse_dimensions("8x10*3, 12x8*2")  # Limited containers
    
    print(f"📦 Test Case:")
    print(f"   Items to pack: {len(targets)} pieces")
    print(f"   Available containers: 3×(8x10) + 2×(12x8) = 5 total")
    print()
    
    # Test different iteration counts
    test_cases = [
        ("Single iteration (deterministic)", 1),
        ("Few iterations (5)", 5), 
        ("Many iterations (25)", 25)
    ]
    
    results = []
    
    for name, iterations in test_cases:
        print(f"🔄 {name}:")
        start_time = time.time()
        
        packer = BinPacker(
            allow_rotation=True, 
            infinite_containers=False, 
            num_iterations=iterations,
            random_seed=None  # Use random seed for realistic results
        )
        
        result = packer.solve(targets, containers)
        end_time = time.time()
        
        results.append((name, result, end_time - start_time))
        
        print(f"   ⏱️  Time: {end_time - start_time:.3f}s")
        print(f"   📦 Containers used: {result.total_containers_used}/5")
        print(f"   📊 Efficiency: {result.packing_efficiency:.1f}%")
        print(f"   ❌ Unpacked items: {len(result.unpacked_items)}")
        
        if result.unpacked_items:
            unpacked_area = sum(item.area for item in result.unpacked_items)
            print(f"   📏 Unpacked area: {unpacked_area:.1f} sq units")
        
        print()
    
    # Summary comparison
    print("📈 OPTIMIZATION IMPACT SUMMARY:")
    print("-" * 40)
    
    baseline = results[0][1]  # First result (1 iteration)
    best = min(results, key=lambda x: (len(x[1].unpacked_items), x[1].total_containers_used, -x[1].packing_efficiency))
    
    print(f"Baseline (1 iteration):")
    print(f"  Containers: {baseline.total_containers_used}, Efficiency: {baseline.packing_efficiency:.1f}%, Unpacked: {len(baseline.unpacked_items)}")
    
    print(f"Best result ({best[0]}):")
    print(f"  Containers: {best[1].total_containers_used}, Efficiency: {best[1].packing_efficiency:.1f}%, Unpacked: {len(best[1].unpacked_items)}")
    
    efficiency_improvement = best[1].packing_efficiency - baseline.packing_efficiency
    container_improvement = baseline.total_containers_used - best[1].total_containers_used
    unpacked_improvement = len(baseline.unpacked_items) - len(best[1].unpacked_items)
    
    print(f"\n🎯 Improvements:")
    if efficiency_improvement > 0:
        print(f"  ✅ Efficiency: +{efficiency_improvement:.1f}%")
    if container_improvement > 0:
        print(f"  ✅ Fewer containers: -{container_improvement}")
    if unpacked_improvement > 0:
        print(f"  ✅ Better packing: {unpacked_improvement} more items packed")
    
    if efficiency_improvement <= 0 and container_improvement <= 0 and unpacked_improvement <= 0:
        print(f"  ℹ️  Already optimal with single iteration for this case")
    
    print("\n" + "=" * 60)
    print("✨ Multi-iteration optimization provides better results by exploring")
    print("   different item orderings and finding superior packing arrangements!")


if __name__ == "__main__":
    demonstrate_optimization()
