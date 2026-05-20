"""File export logic."""

from __future__ import annotations
from mazegen.grid import MazeGrid
from mazegen.solver import solve_bfs


def write_maze(
    grid: MazeGrid,
    entry: tuple[int, int],
    exit_: tuple[int, int],
    filepath: str,
) -> str:
    """Write the maze to a file in the subject-specified format.

    Format:
        - Hex-encoded wall rows (one row per line).
        - Empty line.
        - Entry coordinates.
        - Exit coordinates.
        - Shortest path as NESW letters.

    Args:
        grid: The generated maze grid.
        entry: ``(x, y)`` entry coordinates.
        exit_: ``(x, y)`` exit coordinates.
        filepath: Output file path.

    Returns:
        The shortest path string (for display purposes).

    Raises:
        ValueError: If no path exists.
        OSError: If the file cannot be written.
    """
    path: list[str] = solve_bfs(grid, entry, exit_)
    path_str: str = "".join(path)

    try:
        with open(filepath, "w", encoding="utf-8") as fh:
            for row in grid.to_hex_rows():
                fh.write(row + "\n")
            fh.write("\n")
            fh.write(f"{entry[0]},{entry[1]}\n")
            fh.write(f"{exit_[0]},{exit_[1]}\n")
            fh.write(path_str + "\n")
    except OSError as error:
        raise OSError(
            f"Cannot write to '{filepath}': {error}"
        ) from error

    return path_str
