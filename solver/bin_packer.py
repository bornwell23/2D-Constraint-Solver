"""
2D Bin Packing Algorithm Implementation

This module implements various algorithms for solving the 2D bin packing problem,
specifically for covering target rectangles using the minimum number of available rectangles.
"""

from typing import List, Tuple, Optional, Dict
from dataclasses import dataclass
import copy
import random
from utils.geometry import Rectangle, sort_rectangles_by_area, sort_rectangles_by_max_dimension


@dataclass
class PackingResult:
    """Represents the result of a packing operation."""
    used_containers: List[Rectangle]
    packed_items: List[List[Rectangle]]  # Items packed in each container
    unpacked_items: List[Rectangle]
    total_containers_used: int
    packing_efficiency: float = 0.0  # Percentage of area utilized - calculated in __post_init__
    
    def __post_init__(self):
        """Calculate packing efficiency after initialization."""
        if self.total_containers_used == 0:
            self.packing_efficiency = 0.0
            return
        
        total_container_area = sum(container.area for container in self.used_containers)
        total_packed_area = sum(
            sum(item.area for item in container_items)
            for container_items in self.packed_items
        )
        
        if total_container_area > 0:
            self.packing_efficiency = (total_packed_area / total_container_area) * 100
        else:
            self.packing_efficiency = 0.0


class BinPacker:
    """
    2D Bin Packing solver using various algorithms.
    """
    
    def __init__(self, allow_rotation: bool = True, infinite_containers: bool = True, 
                 num_iterations: int = 10, random_seed: Optional[int] = None):
        """
        Initialize the bin packer.
        
        Args:
            allow_rotation: Whether items can be rotated 90 degrees
            infinite_containers: If True, assume unlimited supply of each container type.
                                If False, respect the count property of container rectangles.
            num_iterations: Number of randomized iterations to try for better solutions
            random_seed: Random seed for reproducible results (None for random)
        """
        self.allow_rotation = allow_rotation
        self.infinite_containers = infinite_containers
        self.num_iterations = max(1, num_iterations)  # At least 1 iteration
        self.random_seed = random_seed
    
    def solve(self, target_items: List[Rectangle], available_containers: List[Rectangle]) -> PackingResult:
        """
        Solve the bin packing problem to minimize the number of containers used.
        Uses multiple iterations with different item orderings to find the best solution.
        
        Args:
            target_items: Items that need to be packed
            available_containers: Available containers to pack items into
            
        Returns:
            PackingResult with the best solution found across all iterations
        """
        if not target_items:
            return PackingResult([], [], [], 0)
        
        if not available_containers:
            return PackingResult([], [], target_items, 0)
        
        # Expand containers based on their count if not infinite mode
        if not self.infinite_containers:
            expanded_containers = []
            for container in available_containers:
                for _ in range(container.count):
                    expanded_containers.append(copy.deepcopy(container))
            containers_to_use = expanded_containers
        else:
            containers_to_use = available_containers
        
        # Set random seed if specified
        if self.random_seed is not None:
            random.seed(self.random_seed)
        
        best_result = None
        best_score = float('inf')
        
        # Run multiple iterations with different strategies and randomizations
        for iteration in range(self.num_iterations):
            # Create a copy of items for this iteration
            items_copy = [copy.deepcopy(item) for item in target_items]
            
            # For first iteration, use deterministic ordering
            # For subsequent iterations, apply randomization
            if iteration == 0:
                # Use standard deterministic approach for baseline
                iteration_results = self._run_strategies(items_copy, containers_to_use, randomize=False)
            else:
                # Apply randomization for better exploration
                iteration_results = self._run_strategies(items_copy, containers_to_use, randomize=True)
            
            # Find the best result from this iteration
            for result in iteration_results:
                if result is None:
                    continue
                    
                # Score based on: containers used (primary), then efficiency (secondary)
                # Lower score is better
                unpacked_penalty = len(result.unpacked_items) * 10000  # Heavy penalty for unpacked items
                container_penalty = result.total_containers_used * 1000
                efficiency_bonus = result.packing_efficiency  # Higher efficiency is better
                
                score = unpacked_penalty + container_penalty - efficiency_bonus
                
                if score < best_score:
                    best_score = score
                    best_result = result
        
        return best_result or PackingResult([], [], target_items, 0)
    
    def _run_strategies(self, items: List[Rectangle], containers: List[Rectangle], 
                       randomize: bool = False) -> List[PackingResult]:
        """
        Run all packing strategies with optional randomization.
        
        Args:
            items: Items to pack
            containers: Available containers
            randomize: Whether to randomize item order
            
        Returns:
            List of PackingResults from different strategies
        """
        strategies = [
            ("first_fit_decreasing", self._first_fit_decreasing),
            ("best_fit_decreasing", self._best_fit_decreasing),
            ("bottom_left_fill", self._bottom_left_fill),
        ]
        
        results = []
        
        for strategy_name, strategy_func in strategies:
            try:
                # Create a fresh copy of items for each strategy
                strategy_items = [copy.deepcopy(item) for item in items]
                
                if randomize:
                    # Apply different randomization techniques
                    randomization_methods = [
                        self._randomize_with_area_bias,
                        self._randomize_with_size_bias,
                        self._randomize_completely,
                        self._randomize_with_aspect_ratio_bias
                    ]
                    
                    # Try each randomization method with this strategy
                    for randomize_func in randomization_methods:
                        randomized_items = randomize_func([copy.deepcopy(item) for item in strategy_items])
                        result = strategy_func(randomized_items, containers)
                        results.append(result)
                else:
                    # Use standard deterministic ordering
                    result = strategy_func(strategy_items, containers)
                    results.append(result)
                    
            except Exception as e:
                # Skip failed strategies but don't crash
                print(f"Strategy {strategy_name} failed: {e}")
                continue
        
        return results
    
    def _randomize_with_area_bias(self, items: List[Rectangle]) -> List[Rectangle]:
        """Randomize items with bias towards larger areas first."""
        # Sort by area but add some randomness
        items_with_noise = [(item, item.area + random.uniform(-item.area * 0.2, item.area * 0.2)) 
                           for item in items]
        items_with_noise.sort(key=lambda x: x[1], reverse=True)
        return [item for item, _ in items_with_noise]
    
    def _randomize_with_size_bias(self, items: List[Rectangle]) -> List[Rectangle]:
        """Randomize items with bias towards larger max dimension first."""
        # Sort by max dimension but add some randomness
        items_with_noise = [(item, max(item.width, item.height) + random.uniform(-2, 2)) 
                           for item in items]
        items_with_noise.sort(key=lambda x: x[1], reverse=True)
        return [item for item, _ in items_with_noise]
    
    def _randomize_completely(self, items: List[Rectangle]) -> List[Rectangle]:
        """Completely randomize item order."""
        shuffled = items.copy()
        random.shuffle(shuffled)
        return shuffled
    
    def _randomize_with_aspect_ratio_bias(self, items: List[Rectangle]) -> List[Rectangle]:
        """Randomize with bias towards items with extreme aspect ratios."""
        # Sort by aspect ratio deviation from square, with noise
        items_with_ratio = []
        for item in items:
            ratio = max(item.width, item.height) / min(item.width, item.height)
            noise = random.uniform(-0.5, 0.5)
            items_with_ratio.append((item, ratio + noise))
        
        items_with_ratio.sort(key=lambda x: x[1], reverse=True)
        return [item for item, _ in items_with_ratio]
    
    def _first_fit_decreasing(self, items: List[Rectangle], containers: List[Rectangle]) -> PackingResult:
        """
        First Fit Decreasing algorithm: Sort items by area (largest first),
        then place each item in the first container where it fits.
        """
        # Sort items by area (largest first)
        sorted_items = sort_rectangles_by_area(items, descending=True)
        
        # Keep track of used containers and their packed items
        used_containers = []
        packed_items = []
        unpacked_items = []
        
        for item in sorted_items:
            placed = False
            
            # Try to place in existing containers
            for i, (container, container_items) in enumerate(zip(used_containers, packed_items)):
                if self._can_place_item(item, container, container_items):
                    position = self._find_best_position(item, container, container_items)
                    if position:
                        item_copy = copy.deepcopy(item)
                        item_copy.x, item_copy.y = position
                        container_items.append(item_copy)
                        placed = True
                        break
            
            # If not placed, try a new container
            if not placed:
                for container in containers:
                    # Skip if this is not infinite mode and we've used all of this container type
                    if not self.infinite_containers:
                        # Count how many of this container type we've already used
                        used_count = sum(1 for used_container in used_containers 
                                       if (used_container.width == container.width and 
                                           used_container.height == container.height))
                        if used_count >= container.count:
                            continue
                    
                    if self._can_place_item(item, container, []):
                        position = self._find_best_position(item, container, [])
                        if position:
                            item_copy = copy.deepcopy(item)
                            item_copy.x, item_copy.y = position
                            used_containers.append(copy.deepcopy(container))
                            packed_items.append([item_copy])
                            placed = True
                            break
            
            if not placed:
                unpacked_items.append(item)
        
        return PackingResult(
            used_containers=used_containers,
            packed_items=packed_items,
            unpacked_items=unpacked_items,
            total_containers_used=len(used_containers)
        )
    
    def _best_fit_decreasing(self, items: List[Rectangle], containers: List[Rectangle]) -> PackingResult:
        """
        Best Fit Decreasing algorithm: Sort items by area, place each item in the
        container that results in the least wasted space.
        """
        sorted_items = sort_rectangles_by_area(items, descending=True)
        
        used_containers = []
        packed_items = []
        unpacked_items = []
        
        for item in sorted_items:
            best_container_idx = -1
            best_waste = float('inf')
            best_position = None
            
            # Check existing containers
            for i, (container, container_items) in enumerate(zip(used_containers, packed_items)):
                if self._can_place_item(item, container, container_items):
                    position = self._find_best_position(item, container, container_items)
                    if position:
                        # Calculate wasted space
                        remaining_area = container.area - sum(packed_item.area for packed_item in container_items) - item.area
                        if remaining_area < best_waste:
                            best_waste = remaining_area
                            best_container_idx = i
                            best_position = position
            
            # Place in best existing container if found
            if best_container_idx >= 0:
                item_copy = copy.deepcopy(item)
                item_copy.x, item_copy.y = best_position
                packed_items[best_container_idx].append(item_copy)
            else:
                # Try new containers
                placed = False
                for container in containers:
                    # Skip if this is not infinite mode and we've used all of this container type
                    if not self.infinite_containers:
                        # Count how many of this container type we've already used
                        used_count = sum(1 for used_container in used_containers 
                                       if (used_container.width == container.width and 
                                           used_container.height == container.height))
                        if used_count >= container.count:
                            continue
                    
                    if self._can_place_item(item, container, []):
                        position = self._find_best_position(item, container, [])
                        if position:
                            item_copy = copy.deepcopy(item)
                            item_copy.x, item_copy.y = position
                            used_containers.append(copy.deepcopy(container))
                            packed_items.append([item_copy])
                            placed = True
                            break
                
                if not placed:
                    unpacked_items.append(item)
        
        return PackingResult(
            used_containers=used_containers,
            packed_items=packed_items,
            unpacked_items=unpacked_items,
            total_containers_used=len(used_containers)
        )
    
    def _bottom_left_fill(self, items: List[Rectangle], containers: List[Rectangle]) -> PackingResult:
        """
        Bottom-Left Fill algorithm: Place items at the bottom-left-most position.
        """
        sorted_items = sort_rectangles_by_max_dimension(items, descending=True)
        
        used_containers = []
        packed_items = []
        unpacked_items = []
        
        for item in sorted_items:
            placed = False
            
            # Try existing containers
            for i, (container, container_items) in enumerate(zip(used_containers, packed_items)):
                position = self._find_bottom_left_position(item, container, container_items)
                if position:
                    item_copy = copy.deepcopy(item)
                    item_copy.x, item_copy.y = position
                    container_items.append(item_copy)
                    placed = True
                    break
            
            # Try new container if not placed
            if not placed:
                for container in containers:
                    # Skip if this is not infinite mode and we've used all of this container type
                    if not self.infinite_containers:
                        # Count how many of this container type we've already used
                        used_count = sum(1 for used_container in used_containers 
                                       if (used_container.width == container.width and 
                                           used_container.height == container.height))
                        if used_count >= container.count:
                            continue
                    
                    position = self._find_bottom_left_position(item, container, [])
                    if position:
                        item_copy = copy.deepcopy(item)
                        item_copy.x, item_copy.y = position
                        used_containers.append(copy.deepcopy(container))
                        packed_items.append([item_copy])
                        placed = True
                        break
            
            if not placed:
                unpacked_items.append(item)
        
        return PackingResult(
            used_containers=used_containers,
            packed_items=packed_items,
            unpacked_items=unpacked_items,
            total_containers_used=len(used_containers)
        )
    
    def _can_place_item(self, item: Rectangle, container: Rectangle, existing_items: List[Rectangle]) -> bool:
        """Check if an item can be placed in a container with existing items."""
        # Check if item fits in container (considering rotation)
        if not container.can_contain(item, self.allow_rotation):
            return False
        
        # Check if there's a valid position
        return self._find_best_position(item, container, existing_items) is not None
    
    def _find_best_position(self, item: Rectangle, container: Rectangle, existing_items: List[Rectangle]) -> Optional[Tuple[float, float]]:
        """Find the best position for placing an item in a container."""
        # Try different orientations if rotation is allowed
        orientations = [item]
        if self.allow_rotation and item.width != item.height:
            orientations.append(item.rotate())
        
        best_position = None
        best_waste = float('inf')
        
        for oriented_item in orientations:
            if not container.can_contain(oriented_item, allow_rotation=False):
                continue
            
            # Try grid positions - start with (0,0) if no existing items
            x_positions = [0]
            y_positions = [0]
            
            # Add positions based on existing items
            for existing in existing_items:
                x_positions.append(existing.x + existing.width)
                y_positions.append(existing.y + existing.height)
            
            # Remove duplicates and sort
            x_positions = sorted(set(x_positions))
            y_positions = sorted(set(y_positions))
            
            for x in x_positions:
                for y in y_positions:
                    if (x + oriented_item.width <= container.width and 
                        y + oriented_item.height <= container.height and
                        self._is_valid_position(oriented_item, x, y, container, existing_items)):
                        # Calculate waste (distance from bottom-left corner)
                        waste = x + y
                        if waste < best_waste:
                            best_waste = waste
                            best_position = (x, y)
                            # Update item dimensions if rotated
                            item.width = oriented_item.width
                            item.height = oriented_item.height
        
        return best_position
    
    def _find_bottom_left_position(self, item: Rectangle, container: Rectangle, existing_items: List[Rectangle]) -> Optional[Tuple[float, float]]:
        """Find the bottom-left-most position for placing an item."""
        orientations = [item]
        if self.allow_rotation and item.width != item.height:
            orientations.append(item.rotate())
        
        for oriented_item in orientations:
            if not container.can_contain(oriented_item, allow_rotation=False):
                continue
            
            # Check if item fits at position (0, 0) first
            if self._is_valid_position(oriented_item, 0, 0, container, existing_items):
                # Update item dimensions if rotated
                item.width = oriented_item.width
                item.height = oriented_item.height
                return (0, 0)
            
            # Try other positions if (0,0) doesn't work
            max_x = int(container.width - oriented_item.width)
            max_y = int(container.height - oriented_item.height)
            
            for y in range(0, max_y + 1):
                for x in range(0, max_x + 1):
                    if self._is_valid_position(oriented_item, x, y, container, existing_items):
                        # Update item dimensions if rotated
                        item.width = oriented_item.width
                        item.height = oriented_item.height
                        return (float(x), float(y))
        
        return None
    
    def _is_valid_position(self, item: Rectangle, x: float, y: float, container: Rectangle, existing_items: List[Rectangle]) -> bool:
        """Check if placing an item at a position is valid."""
        # Check if item fits within container bounds
        if x + item.width > container.width or y + item.height > container.height:
            return False
        
        # Create temporary item at position for overlap checking
        temp_item = Rectangle(item.width, item.height, x, y)
        
        # Check for overlaps with existing items
        for existing in existing_items:
            if temp_item.overlaps_with(existing):
                return False
        
        return True
