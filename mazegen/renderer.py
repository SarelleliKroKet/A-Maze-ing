"""Terminal UI and rendering logic."""

from typing import Callable, Any
from mazegen.config import MazeConfig
from typing import TextIO
from mazegen.grid import MazeGrid


def render_maze(
    grid: MazeGrid,
    entry: tuple[int, int],
    exit_: tuple[int, int],
    path: list[tuple[int, int]] | None = None,
    color_idx: int = 0,
    cells: set[tuple[int, int]] | None = None,
    out: TextIO | None = None,
) -> None:
    """Render the maze as ASCII art to *out*.

    Args:
        grid: The maze grid.
        entry: Entry coordinates ``(x, y)``.
        exit_: Exit coordinates ``(x, y)``.
        path: Optional list of ``(x, y)`` cells on the solution path.
        color_idx: Index into ``_COLOR_SCHEMES``.
        cells: "42" pattern cell coordinates.
        out: Output stream (defaults to ``sys.stdout``).
    """


def interactive_loop(config: MazeConfig, generate_fn: Callable[[], tuple[Any, MazeGrid, list[str], set[tuple[int, int]]]], initial_grid: MazeGrid | None = None, initial_path: list[str] | None = None, initial_pattern: set[tuple[int, int]] | None = None) -> None:
    """Run the interactive UI loop. To be implemented."""
    pass
