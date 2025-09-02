# Dimension Solver

A Python application for solving 2D dimension constraint problems using bin packing optimization.

## Overview

This application helps solve the problem of covering a set of 2D rectangles (target items) using the minimum number of rectangles from another set (available items). This is essentially a 2D bin packing optimization problem.

## Features

- **GUI Interface**: User-friendly interface for inputting dimensions
- **Constraint Solving**: Optimized algorithms to minimize the number of covering items
- **Container Count Support**: Both unlimited and limited container supply modes
- **Visualization**: Visual representation of the solution
- **Flexible Input**: Support for various dimension input formats

## Installation

1. Clone or download this project
2. Install required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

Run the application:
```bash
python main.py
```

### Input Format

#### Target Items
List of dimensions that need to be covered with optional counts:
- **Single items**: `10x5, 15x8, 20x10`
- **Multiple identical items**: `10x5*3, 15x8*2` (3 items of 10x5, 2 items of 15x8)
- **Alternative format**: `10x5 (3), 15x8 (2)`
- **Mixed format**: `10x5, 15x8*2, 20x10 (1)` (1 of 10x5, 2 of 15x8, 1 of 20x10)

#### Available Containers
List of dimensions available for covering with optional counts:
- **Infinite supply**: `25x15, 30x20, 12x8` (unlimited containers of each type)
- **Limited supply**: `25x15*2, 30x20*1, 12x8*3` (2 of 25x15, 1 of 30x20, 3 of 12x8)
- **Alternative format**: `25x15 (2), 30x20 (1), 12x8 (3)`
- **Mixed format**: `25x15, 30x20*2, 12x8 (1)` (unlimited 25x15, 2 of 30x20, 1 of 12x8)

### Container Modes

1. **Infinite Supply Mode** (default): Assumes unlimited containers of each type
2. **Limited Supply Mode**: Respects the count specified for each container type

## Project Structure

```
dimension-solver/
├── main.py                 # Main application entry point
├── requirements.txt        # Python dependencies
├── solver/                 # Core solving algorithms
│   ├── __init__.py
│   ├── bin_packer.py      # Main bin packing algorithm
│   └── optimizer.py       # Optimization strategies
├── ui/                    # User interface components
│   ├── __init__.py
│   ├── main_window.py     # Main GUI window
│   └── visualizer.py      # Solution visualization
├── utils/                 # Utility functions
│   ├── __init__.py
│   └── geometry.py        # Geometric operations
└── tests/                 # Unit tests
    ├── __init__.py
    ├── test_solver.py
    └── test_utils.py
```

## Algorithm

The application uses a combination of:
- First Fit Decreasing (FFD) algorithm for initial placement
- Best Fit Decreasing (BFD) for minimizing wasted space
- Bottom-left fill heuristic for efficient packing
- Multi-iteration optimization with randomized item ordering
- Multiple randomization strategies (area-biased, size-biased, aspect-ratio-biased, complete shuffle)

### Optimization Process
1. Runs multiple iterations (configurable 1-50) with different item orderings
2. Uses 4 different randomization strategies per iteration
3. Tests each strategy with each of the 3 core algorithms
4. Selects the solution with the best score (fewest containers, highest efficiency, fewest unpacked items)

## License

MIT License
