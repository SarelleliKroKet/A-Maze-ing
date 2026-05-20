"""
File export logic.
To be implemented by @usolak.
"""

from __future__ import annotations
from mazegen.grid import MazeGrid
from mazegen.solver import solve_bfs


def write_maze(
    grid: MazeGrid,
    entry: tuple[int, int],
    exit_: tuple[int, int],
    filepath: str,
) -> str:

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
