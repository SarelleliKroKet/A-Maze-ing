"""
Terminal UI and rendering logic.
To be implemented by @usolak.
"""

from typing import Callable, Any
from mazegen.config import MazeConfig
from mazegen.grid import MazeGrid

def render_maze(grid: MazeGrid, entry: tuple[int, int], exit_: tuple[int, int], path: list[tuple[int, int]], color_idx: int = 0, pattern_cells: set[tuple[int, int]] | None = None) -> None:
    """Render the maze in terminal. To be implemented."""
    pass

def interactive_loop(config: MazeConfig, generate_fn: Callable[[], tuple[Any, MazeGrid, list[str], set[tuple[int, int]]]], initial_grid: MazeGrid | None = None, initial_path: list[str] | None = None, initial_pattern: set[tuple[int, int]] | None = None) -> None:
    """Run the interactive UI loop. To be implemented."""
    pass
