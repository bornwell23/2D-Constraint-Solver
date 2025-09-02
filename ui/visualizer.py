"""
Solution visualization components for the Dimension Solver.
"""

import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.figure import Figure
import numpy as np
from typing import List, Tuple
import random

from solver.bin_packer import PackingResult
from utils.geometry import Rectangle


class SolutionVisualizer:
    """Visualizes bin packing solutions using matplotlib."""
    
    def __init__(self):
        """Initialize the visualizer with color schemes."""
        # Predefined colors for different items
        self.colors = [
            '#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7',
            '#DDA0DD', '#98D8C8', '#F7DC6F', '#BB8FCE', '#85C1E9',
            '#F8C471', '#82E0AA', '#F1948A', '#85929E', '#AED6F1'
        ]
        self.item_colors = {}
        self.color_index = 0
    
    def visualize_solution(self, result: PackingResult, fig: Figure) -> None:
        """
        Visualize the packing solution.
        
        Args:
            result: The packing result to visualize
            fig: Matplotlib figure to draw on
        """
        fig.clear()
        
        if not result.used_containers:
            self._show_no_solution(fig)
            return
        
        # Calculate subplot layout
        num_containers = len(result.used_containers)
        cols = min(3, num_containers)  # Max 3 columns
        rows = (num_containers + cols - 1) // cols
        
        # Create subplots for each container
        for i, (container, items) in enumerate(zip(result.used_containers, result.packed_items)):
            ax = fig.add_subplot(rows, cols, i + 1)
            self._draw_container(ax, container, items, i + 1)
        
        # Add overall title
        title = f"Solution: {result.total_containers_used} containers, "
        title += f"{result.packing_efficiency:.1f}% efficiency"
        if result.unpacked_items:
            title += f", {len(result.unpacked_items)} unpacked items"
        
        fig.suptitle(title, fontsize=12, fontweight='bold')
        fig.tight_layout(rect=[0, 0.03, 1, 0.95])
    
    def _show_no_solution(self, fig: Figure) -> None:
        """Show message when no solution is available."""
        ax = fig.add_subplot(111)
        ax.text(0.5, 0.5, 'No solution found\nCheck your inputs and try again',
                horizontalalignment='center', verticalalignment='center',
                transform=ax.transAxes, fontsize=12, alpha=0.7)
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.set_xticks([])
        ax.set_yticks([])
    
    def _draw_container(self, ax, container: Rectangle, items: List[Rectangle], container_num: int) -> None:
        """
        Draw a single container with its packed items.
        
        Args:
            ax: Matplotlib axes to draw on
            container: The container rectangle
            items: List of items packed in the container
            container_num: Container number for labeling
        """
        # Draw container outline
        container_rect = patches.Rectangle(
            (0, 0), container.width, container.height,
            linewidth=2, edgecolor='black', facecolor='lightgray', alpha=0.3
        )
        ax.add_patch(container_rect)
        
        # Draw packed items
        for item in items:
            color = self._get_item_color(item.id)
            item_rect = patches.Rectangle(
                (item.x, item.y), item.width, item.height,
                linewidth=1, edgecolor='black', facecolor=color, alpha=0.7
            )
            ax.add_patch(item_rect)
            
            # Add item label
            center_x = item.x + item.width / 2
            center_y = item.y + item.height / 2
            ax.text(center_x, center_y, f'{item.width:.0f}×{item.height:.0f}',
                   ha='center', va='center', fontsize=8, fontweight='bold')
        
        # Set up axes
        ax.set_xlim(-0.5, container.width + 0.5)
        ax.set_ylim(-0.5, container.height + 0.5)
        ax.set_aspect('equal')
        ax.grid(True, alpha=0.3)
        
        # Calculate utilization
        total_item_area = sum(item.area for item in items)
        utilization = (total_item_area / container.area) * 100 if container.area > 0 else 0
        
        # Set title
        ax.set_title(f'Container {container_num}: {container.width:.0f}×{container.height:.0f}\n'
                    f'{len(items)} items, {utilization:.1f}% utilized',
                    fontsize=10)
        
        # Set labels
        ax.set_xlabel('Width')
        ax.set_ylabel('Height')
    
    def _get_item_color(self, item_id: int) -> str:
        """
        Get a consistent color for an item based on its ID.
        
        Args:
            item_id: The item identifier
            
        Returns:
            Hex color string
        """
        if item_id not in self.item_colors:
            if self.color_index < len(self.colors):
                self.item_colors[item_id] = self.colors[self.color_index]
                self.color_index += 1
            else:
                # Generate random color if we run out of predefined colors
                self.item_colors[item_id] = f"#{random.randint(0, 0xFFFFFF):06x}"
        
        return self.item_colors[item_id]
    
    def save_visualization(self, result: PackingResult, filename: str, dpi: int = 300) -> None:
        """
        Save the visualization to a file.
        
        Args:
            result: The packing result to visualize
            filename: Output filename
            dpi: Resolution for the saved image
        """
        fig = plt.figure(figsize=(12, 8))
        self.visualize_solution(result, fig)
        fig.savefig(filename, dpi=dpi, bbox_inches='tight')
        plt.close(fig)
