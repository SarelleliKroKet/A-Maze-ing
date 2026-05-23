"""Terminal UI and rendering logic."""

import os
import sys
import termios
import tty
from typing import Callable, Any, TextIO
from mazegen.config import MazeConfig
from mazegen.grid import MazeGrid, Wall

_COLOR_SCHEMES: list[dict[str, str]] = [
    {"wall": "\033[37m", "path": "\033[32m",
     "entry": "\033[33m", "exit": "\033[31m",
     "pat42": "\033[35m", "reset": "\033[0m",
     "name": "default"},
    {"wall": "\033[36m", "path": "\033[33m",
     "entry": "\033[32m", "exit": "\033[31m",
     "pat42": "\033[34m", "reset": "\033[0m",
     "name": "ocean"},
    {"wall": "\033[31m", "path": "\033[37m",
     "entry": "\033[33m", "exit": "\033[36m",
     "pat42": "\033[35m", "reset": "\033[0m",
     "name": "lava"},
    {"wall": "\033[32m", "path": "\033[36m",
     "entry": "\033[33m", "exit": "\033[31m",
     "pat42": "\033[35m", "reset": "\033[0m",
     "name": "forest"},
]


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

    """Terminal ASCII maze renderer with interactive controls."""

    if out is None:
        out = sys.stdout

    c: dict[str, str] = _COLOR_SCHEMES[color_idx % len(_COLOR_SCHEMES)]
    path_set: set[tuple[int, int]] = set(path) if path else set()
    pat42: set[tuple[int, int]] = cells or set()

    for y in range(grid.height):
        top: str = ""
        mid: str = ""

        for x in range(grid.width):
            cell = grid.cell(x, y)

            top += c["wall"] + "+"

            if cell.has_wall(Wall.NORTH):
                if (x, y) in pat42:
                    top += c["pat42"] + "---"
                else:
                    top += c["wall"] + "---"
            else:
                top += "   "

            if cell.has_wall(Wall.WEST):
                if (x, y) in pat42:
                    mid += c["pat42"] + "|"
                else:
                    mid += c["wall"] + "|"
            else:
                mid += " "

            if (x, y) == entry:
                mid += c["entry"] + " E "
            elif (x, y) == exit_:
                mid += c["exit"] + " X "
            elif (x, y) in pat42:
                mid += c["pat42"] + "███"
            elif (x, y) in path_set:
                mid += c["path"] + " · "
            else:
                mid += "   "

        top += c["wall"] + "+"
        last_cell = grid.cell(grid.width - 1, y)
        if last_cell.has_wall(Wall.EAST):
            mid += c["wall"] + "|"
        else:
            mid += " "

        out.write(top + c["reset"] + "\n")
        out.write(mid + c["reset"] + "\n")

    bottom: str = ""
    for x in range(grid.width):
        cell = grid.cell(x, grid.height - 1)
        bottom += c["wall"] + "+"
        if cell.has_wall(Wall.SOUTH):
            if (x, grid.height - 1) in pat42:
                bottom += c["pat42"] + "---"
            else:
                bottom += c["wall"] + "---"
        else:
            bottom += "   "
    bottom += c["wall"] + "+"
    out.write(bottom + c["reset"] + "\n")


def path_coordinates(
    entry: tuple[int, int],
    directions: list[str],
) -> list[tuple[int, int]]:
    """Convert direction letters to a list of ``(x, y)`` coordinates.

    Args:
        entry: Starting ``(x, y)`` position.
        directions: List of ``'N'``, ``'E'``, ``'S'``, ``'W'``.

    Returns:
        All cells visited along the path, including *entry*.
    """
    direction_map: dict[str, tuple[int, int]] = {
        "N": (0, -1), "E": (1, 0),
        "S": (0, 1), "W": (-1, 0),
    }
    coords: list[tuple[int, int]] = [entry]
    x, y = entry
    for d in directions:
        ddx, ddy = direction_map[d]
        x += ddx
        y += ddy
        coords.append((x, y))
    return coords


def _getch() -> str:
    """Read a single character from stdin without echo.

    Returns:
        The character read.
    """
    fd: int = sys.stdin.fileno()
    ex_termial: list[Any] = termios.tcgetattr(fd)
    try:
        tty.setraw(fd)
        output: str = sys.stdin.read(1)
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, ex_termial)
    return output


_GenFn = Callable[
    [],
    tuple[Any, MazeGrid, list[str], set[tuple[int, int]]],
]


def interactive_loop(
    config: object,
    generate_fn: _GenFn,
    initial_grid: MazeGrid | None = None,
    initial_path: list[str] | None = None,
    initial_pattern: set[tuple[int, int]] | None = None,
) -> None:
    """Run the interactive terminal UI.

    Args:
        config: A ``MazeConfig`` instance.
        generate_fn: Callable returning
            ``(config, grid, path_dirs, pattern_cells)``.
        initial_grid: Pre-generated grid (skips first gen call).
        initial_path: Pre-solved path directions.
        initial_pattern: Pre-computed "42" pattern cells.
    """
    if not isinstance(config, MazeConfig):
        return

    cfg: MazeConfig = config
    color_idx: int = 0
    show_path: bool = False

    grid: MazeGrid
    path_dirs: list[str]
    pattern_cells: set[tuple[int, int]]

    if initial_grid is not None and initial_path is not None:
        grid = initial_grid
        path_dirs = initial_path
        pattern_cells = initial_pattern or set()
    else:
        cfg, grid, path_dirs, pattern_cells = generate_fn()

    while True:
        os.system("clear")
        if cfg.width < 9 or cfg.height < 7:
            print(
                "Error: Maze too small for '42' pattern "
                f"(need ≥ 9×7, got {cfg.width}×{cfg.height})",
                file=sys.stderr,
            )
        p: list[tuple[int, int]] | None = None
        if show_path:
            p = path_coordinates(cfg.entry, path_dirs)

        render_maze(
            grid, cfg.entry, cfg.exit, p,
            color_idx, pattern_cells,
        )

        scheme: str = _COLOR_SCHEMES[color_idx % len(_COLOR_SCHEMES)]["name"]
        ptxt: str = "hide" if show_path else "show"
        print(
            f"\n  [r] regenerate  [p] path {ptxt}"
            f"  [c] color ({scheme})  [q] quit"
        )

        key: str = _getch()

        if key == "q":
            break
        elif key == "r":
            cfg, grid, path_dirs, pattern_cells = generate_fn()
            show_path = False
        elif key == "p":
            show_path = not show_path
        elif key == "c":
            color_idx = (color_idx + 1) % len(_COLOR_SCHEMES)
