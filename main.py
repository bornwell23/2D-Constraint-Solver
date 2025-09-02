#!/usr/bin/env python3
"""
Dimension Solver - Main Application Entry Point

A 2D bin packing optimization application that solves the problem of covering
target rectangles using the minimum number of available rectangles.
"""

import tkinter as tk
from tkinter import messagebox
import sys
import os

# Add the project root to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ui.main_window import MainWindow


def main():
    """Main application entry point."""
    try:
        # Create the main window
        root = tk.Tk()
        app = MainWindow(root)
        
        # Start the GUI event loop
        root.mainloop()
        
    except Exception as e:
        messagebox.showerror("Error", f"An error occurred: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
