"""
Main GUI window for the Dimension Solver application.
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from typing import List
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from utils.geometry import Rectangle, parse_dimensions, parse_containers
from solver.bin_packer import BinPacker, PackingResult
from ui.visualizer import SolutionVisualizer


class MainWindow:
    """Main application window for the Dimension Solver."""
    
    def __init__(self, root: tk.Tk):
        """
        Initialize the main window.
        
        Args:
            root: The root Tkinter window
        """
        self.root = root
        self.root.title("Dimension Solver - 2D Bin Packing Optimizer")
        self.root.geometry("1200x800")
        
        # Initialize components
        self.bin_packer = BinPacker(allow_rotation=True, infinite_containers=True, num_iterations=10)
        self.visualizer = SolutionVisualizer()
        self.current_result = None
        
        # Setup the GUI
        self._setup_gui()
        
        # Example data
        self._load_example_data()
    
    def _setup_gui(self):
        """Set up the GUI components."""
        # Create main frame with paned window for resizable layout
        main_paned = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        main_paned.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Left panel for input and controls
        left_frame = ttk.Frame(main_paned)
        main_paned.add(left_frame, weight=1)
        
        # Right panel for visualization
        right_frame = ttk.Frame(main_paned)
        main_paned.add(right_frame, weight=2)
        
        self._setup_input_panel(left_frame)
        self._setup_visualization_panel(right_frame)
    
    def _setup_input_panel(self, parent: ttk.Frame):
        """Set up the input panel with text fields and controls."""
        # Title
        title_label = ttk.Label(parent, text="2D Dimension Constraint Solver", 
                               font=("Arial", 14, "bold"))
        title_label.pack(pady=(0, 10))
        
        # Target items input
        target_frame = ttk.LabelFrame(parent, text="Target Items (items to be covered)", padding=5)
        target_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 5))
        
        target_info_label = ttk.Label(target_frame, 
                                     text="Enter dimensions with optional counts:\n• 5x3, 8x4, 6x6 (single items)\n• 5x3*2, 8x4*3 (multiple identical items)\n• 5x3 (2), 8x4 (3) (alternative format)")
        target_info_label.pack(anchor=tk.W, pady=(0, 5))
        
        self.target_text = scrolledtext.ScrolledText(target_frame, height=6, width=40)
        self.target_text.pack(fill=tk.BOTH, expand=True, pady=(5, 0))
        
        # Available containers input
        container_frame = ttk.LabelFrame(parent, text="Available Containers", padding=5)
        container_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        info_label = ttk.Label(container_frame, 
                              text="Enter dimensions with optional counts:\n• 12x8, 15x10 (infinite supply)\n• 12x8*2, 15x10*3 (limited counts)\n• 12x8 (2), 15x10 (3) (alternative format)")
        info_label.pack(anchor=tk.W, pady=(0, 5))
        
        self.container_text = scrolledtext.ScrolledText(container_frame, height=6, width=40)
        self.container_text.pack(fill=tk.BOTH, expand=True, pady=(5, 0))
        
        # Options frame
        options_frame = ttk.LabelFrame(parent, text="Options", padding=5)
        options_frame.pack(fill=tk.X, pady=5)
        
        self.allow_rotation_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(options_frame, text="Allow 90° rotation", 
                       variable=self.allow_rotation_var).pack(anchor=tk.W)
        
        self.infinite_containers_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(options_frame, text="Infinite container supply (ignore counts)", 
                       variable=self.infinite_containers_var).pack(anchor=tk.W, pady=(5, 0))
        
        # Iterations setting
        iterations_frame = ttk.Frame(options_frame)
        iterations_frame.pack(fill=tk.X, pady=(5, 0))
        
        ttk.Label(iterations_frame, text="Optimization iterations:").pack(side=tk.LEFT)
        self.iterations_var = tk.StringVar(value="10")
        iterations_spinbox = ttk.Spinbox(iterations_frame, from_=1, to=50, width=5, 
                                       textvariable=self.iterations_var)
        iterations_spinbox.pack(side=tk.LEFT, padx=(5, 0))
        
        ttk.Label(iterations_frame, text="(more = better results, slower)").pack(side=tk.LEFT, padx=(5, 0))
        
        # Control buttons
        button_frame = ttk.Frame(parent)
        button_frame.pack(fill=tk.X, pady=5)
        
        ttk.Button(button_frame, text="Solve", command=self._solve_problem).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(button_frame, text="Clear", command=self._clear_inputs).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Load Example", command=self._load_example_data).pack(side=tk.LEFT, padx=5)
        
        # Results frame
        results_frame = ttk.LabelFrame(parent, text="Results", padding=5)
        results_frame.pack(fill=tk.BOTH, expand=True, pady=(5, 0))
        
        self.results_text = scrolledtext.ScrolledText(results_frame, height=8, width=40, 
                                                     state=tk.DISABLED)
        self.results_text.pack(fill=tk.BOTH, expand=True)
    
    def _setup_visualization_panel(self, parent: ttk.Frame):
        """Set up the visualization panel."""
        # Title
        viz_title = ttk.Label(parent, text="Solution Visualization", 
                             font=("Arial", 12, "bold"))
        viz_title.pack(pady=(0, 10))
        
        # Create matplotlib figure
        self.fig = Figure(figsize=(8, 6), dpi=100)
        self.canvas = FigureCanvasTkAgg(self.fig, parent)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # Initially show empty plot
        self._show_empty_plot()
    
    def _show_empty_plot(self):
        """Show an empty plot with instructions."""
        self.fig.clear()
        ax = self.fig.add_subplot(111)
        ax.text(0.5, 0.5, 'Enter dimensions and click "Solve" to see the solution',
                horizontalalignment='center', verticalalignment='center',
                transform=ax.transAxes, fontsize=12, alpha=0.7)
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.set_xticks([])
        ax.set_yticks([])
        self.canvas.draw()
    
    def _load_example_data(self):
        """Load example data for demonstration."""
        example_targets = "5x3*2, 8x4, 6x6*3, 10x2, 4x7*2"  # Mix of single and multiple items
        example_containers = "12x8*2, 15x10*1, 10x12*3"
        
        self.target_text.delete(1.0, tk.END)
        self.target_text.insert(1.0, example_targets)
        
        self.container_text.delete(1.0, tk.END)
        self.container_text.insert(1.0, example_containers)
    
    def _clear_inputs(self):
        """Clear all input fields and results."""
        self.target_text.delete(1.0, tk.END)
        self.container_text.delete(1.0, tk.END)
        
        self.results_text.config(state=tk.NORMAL)
        self.results_text.delete(1.0, tk.END)
        self.results_text.config(state=tk.DISABLED)
        
        self._show_empty_plot()
        self.current_result = None
    
    def _solve_problem(self):
        """Solve the bin packing problem with current inputs."""
        try:
            # Get input data
            target_input = self.target_text.get(1.0, tk.END).strip()
            container_input = self.container_text.get(1.0, tk.END).strip()
            
            if not target_input:
                messagebox.showwarning("Input Error", "Please enter target items.")
                return
            
            if not container_input:
                messagebox.showwarning("Input Error", "Please enter available containers.")
                return
            
            # Parse dimensions
            try:
                target_items = parse_dimensions(target_input)  # Expands counts into individual items
                containers = parse_containers(container_input)  # Preserves counts for container management
            except ValueError as e:
                messagebox.showerror("Parse Error", f"Error parsing dimensions: {str(e)}")
                return
            
            if not target_items:
                messagebox.showwarning("Input Error", "No valid target items found.")
                return
            
            if not containers:
                messagebox.showwarning("Input Error", "No valid containers found.")
                return
            
            # Update bin packer settings
            self.bin_packer.allow_rotation = self.allow_rotation_var.get()
            self.bin_packer.infinite_containers = self.infinite_containers_var.get()
            
            # Update iterations
            try:
                iterations = int(self.iterations_var.get())
                self.bin_packer.num_iterations = max(1, min(50, iterations))  # Clamp between 1-50
            except ValueError:
                self.bin_packer.num_iterations = 10  # Default fallback
            
            # Solve the problem
            self.current_result = self.bin_packer.solve(target_items, containers)
            
            # Display results
            self._display_results()
            self._visualize_solution()
            
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred while solving: {str(e)}")
    
    def _display_results(self):
        """Display the solving results in the text area."""
        if not self.current_result:
            return
        
        result_text = "SOLUTION RESULTS\n"
        result_text += "=" * 50 + "\n\n"
        
        result_text += f"Containers used: {self.current_result.total_containers_used}\n"
        result_text += f"Packing efficiency: {self.current_result.packing_efficiency:.1f}%\n"
        result_text += f"Unpacked items: {len(self.current_result.unpacked_items)}\n"
        result_text += f"Container mode: {'Infinite supply' if self.bin_packer.infinite_containers else 'Limited supply'}\n"
        result_text += f"Optimization iterations: {self.bin_packer.num_iterations}\n\n"
        
        # Details for each container
        for i, (container, items) in enumerate(zip(self.current_result.used_containers, 
                                                  self.current_result.packed_items)):
            result_text += f"Container {i+1}: {container.width}x{container.height}\n"
            result_text += f"  Items packed: {len(items)}\n"
            
            for j, item in enumerate(items):
                result_text += f"    Item {j+1}: {item.width}x{item.height} at ({item.x}, {item.y})\n"
            
            container_utilization = sum(item.area for item in items) / container.area * 100
            result_text += f"  Utilization: {container_utilization:.1f}%\n\n"
        
        # Unpacked items
        if self.current_result.unpacked_items:
            result_text += "UNPACKED ITEMS:\n"
            for i, item in enumerate(self.current_result.unpacked_items):
                result_text += f"  {i+1}. {item.width}x{item.height}\n"
        else:
            result_text += "All items successfully packed!\n"
        
        # Update results display
        self.results_text.config(state=tk.NORMAL)
        self.results_text.delete(1.0, tk.END)
        self.results_text.insert(1.0, result_text)
        self.results_text.config(state=tk.DISABLED)
    
    def _visualize_solution(self):
        """Visualize the packing solution."""
        if not self.current_result:
            self._show_empty_plot()
            return
        
        self.visualizer.visualize_solution(self.current_result, self.fig)
        self.canvas.draw()
