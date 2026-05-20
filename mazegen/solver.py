"""BFS shortest-path solver for maze grids."""

from __future__ import annotations

from collections import deque
from mazegen.grid import MazeGrid, Wall


Direction_letter: dict[Wall, str] = {
    Wall.NORTH: "N",
    Wall.EAST: "E",
    Wall.SOUTH: "S",
    Wall.WEST: "W",
}


def solve_bfs(
    grid: MazeGrid,
    entry: tuple[int, int],
    exit_: tuple[int, int],
) -> list[str]:
    """Find the shortest path from *entry* to *exit_* using BFS.

    Args:
        grid: The maze grid to solve.
        entry: ``(x, y)`` start coordinates.
        exit_: ``(x, y)`` goal coordinates.

    Returns:
        A list of direction letters (``'N'``, ``'E'``, ``'S'``,
        ``'W'``) representing the shortest path.

    Raises:
        ValueError: If no path exists between *entry* and *exit_*.
    """
    if entry == exit_:
        return []

    visited: set[tuple[int, int]] = {entry}
    walked: dict[tuple[int, int], tuple[int, int, Wall]] = {}
    queue: deque[tuple[int, int]] = deque([entry])

    while queue:
        x, y = queue.popleft()

        for nx, ny, direction in grid.accessible_neighbours(x, y):
            if (nx, ny) in visited:
                continue
            visited.add((nx, ny))
            walked[(nx, ny)] = (x, y, direction)

            if (nx, ny) == exit_:
                return _reconstruct(walked, entry, exit_)

            queue.append((nx, ny))

    raise ValueError(
        f"No path from {entry} to {exit_}"
    )


def _reconstruct(
    parent: dict[tuple[int, int], tuple[int, int, Wall]],
    entry: tuple[int, int],
    exit_: tuple[int, int],
) -> list[str]:
    """Reconstruct the path from parent map.

    Args:
        parent: Mapping of each cell to its predecessor and direction.
        entry: Start coordinates.
        exit_: Goal coordinates.

    Returns:
        List of direction letters from *entry* to *exit_*.
    """
    path: list[str] = []
    current: tuple[int, int] = exit_

    while current != entry:
        px, py, direction = parent[current]
        path.append(Direction_letter[direction])
        current = (px, py)

    path.reverse()
    return path
