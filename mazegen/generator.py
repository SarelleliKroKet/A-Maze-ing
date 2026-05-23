"""Maze generation engine with multiple algorithm support.

This module contains the :class:`MazeGenerator` class — the core
reusable component of the ``mazegen`` package.  It builds a valid maze
on a :class:`~mazegen.grid.MazeGrid`, enforces structural constraints
(perfect / imperfect, no 3×3 open areas), and embeds the "42" easter
egg pattern.

Supported algorithms:
    - **Recursive Backtracker** (iterative DFS with explicit stack)
    - **Randomized Prim** (expanding radial generation)

Example::

    from mazegen.config import parse_config
    from mazegen.generator import MazeGenerator

    cfg = parse_config("config.txt")
    gen = MazeGenerator(cfg)
    maze = gen.generate()
    print(maze.to_hex_rows())
"""

from __future__ import annotations

import random
import sys
from typing import Callable


from mazegen.config import MazeConfig
from mazegen.grid import Cell, MazeGrid, Wall


_DIGIT_4: list[list[int]] = [
    [1, 0, 1],
    [1, 0, 1],
    [1, 1, 1],
    [0, 0, 1],
    [0, 0, 1],
]

_DIGIT_2: list[list[int]] = [
    [1, 1, 1],
    [0, 0, 1],
    [1, 1, 1],
    [1, 0, 0],
    [1, 1, 1],
]

_PATTERN_WIDTH: int = 7
_PATTERN_HEIGHT: int = 5

_MIN_PATTERN_WIDTH: int = _PATTERN_WIDTH + 2

_MIN_PATTERN_HEIGHT: int = _PATTERN_HEIGHT + 2


class GeneratorError(Exception):
    """Raised when maze generation encounters an unrecoverable error."""


class MazeGenerator:
    """Reusable maze generator.

    This class takes a :class:`~mazegen.config.MazeConfig`, builds a
    :class:`~mazegen.grid.MazeGrid`, carves passages, optionally embeds
    the "42" pattern, and returns the finished grid.

    The generator is stateless after construction — you may call
    :meth:`generate` multiple times (each call resets the grid).

    Args:
        config: A validated :class:`MazeConfig` instance.

    Attributes:
        config: The configuration used for generation.
        on_step: Optional callback function triggered after each cell
            is carved. It receives the current MazeGrid and the
            coordinates of the active cell. Useful for animations.
    """

    __slots__ = ("config", "on_step")

    def __init__(self, config: MazeConfig) -> None:
        """Initialise the generator with *config*."""
        self.config: MazeConfig = config
        self.on_step: Callable[[MazeGrid, tuple[int, int]], None] | None = None

    def generate(self) -> MazeGrid:
        """Generate a maze and return the resulting grid.

        Returns:
            A fully-built :class:`MazeGrid` instance.

        Raises:
            GeneratorError: If the algorithm is unknown or generation
                fails.
        """
        grid, _ = self.generate_with_metadata()
        return grid

    def generate_with_metadata(
        self,
    ) -> tuple[MazeGrid, set[tuple[int, int]]]:
        """Generate a maze and return grid + pattern cell positions.

        Returns:
            A tuple of ``(grid, pattern_cells)``.

        Raises:
            GeneratorError: If the algorithm is unknown.
        """
        cfg: MazeConfig = self.config

        if cfg.seed is not None:
            random.seed(cfg.seed)

        grid: MazeGrid = MazeGrid(cfg.width, cfg.height)

        pattern_cells: set[tuple[int, int]] = set()
        if cfg.width >= _MIN_PATTERN_WIDTH and \
                cfg.height >= _MIN_PATTERN_HEIGHT:
            pattern_cells = self._place_42_pattern(grid)
            pattern_cells.discard(cfg.entry)
            pattern_cells.discard(cfg.exit)
        else:
            print(
                "Error: Maze too small for '42' pattern "
                f"(need ≥ {_MIN_PATTERN_WIDTH}×{_MIN_PATTERN_HEIGHT},"
                f" got {cfg.width}×{cfg.height})",
                file=sys.stderr,
            )

        if cfg.algorithm == "recursive_backtracker":
            self._carve_recursive_backtracker(
                grid, pattern_cells
            )
        elif cfg.algorithm == "prim":
            self._carve_prim(grid, pattern_cells)
        else:
            raise GeneratorError(
                f"Unknown algorithm: '{cfg.algorithm}'"
            )

        if not cfg.perfect:
            self._make_imperfect(grid, pattern_cells)

        return grid, pattern_cells

    def _place_42_pattern(
        self, grid: MazeGrid
    ) -> set[tuple[int, int]]:
        """Embed the "42" pattern in the centre of the grid.

        Cells belonging to the pattern are set to ``0xF`` (fully
        walled) and excluded from passage carving.

        Args:
            grid: The maze grid to modify.

        Returns:
            Set of ``(x, y)`` coordinates that are pattern cells.
        """
        ox: int = (grid.width - _PATTERN_WIDTH) // 2
        oy: int = (grid.height - _PATTERN_HEIGHT) // 2

        pattern_cells: set[tuple[int, int]] = set()

        for dy in range(_PATTERN_HEIGHT):
            for dx in range(3):
                if _DIGIT_4[dy][dx]:
                    cx: int = ox + dx
                    cy: int = oy + dy
                    pattern_cells.add((cx, cy))

                if _DIGIT_2[dy][dx]:
                    cx2: int = ox + dx + 4
                    cy2: int = oy + dy
                    pattern_cells.add((cx2, cy2))

        for px, py in pattern_cells:
            grid.cell(px, py).walls = 0xF

        return pattern_cells

    def _carve_recursive_backtracker(
        self,
        grid: MazeGrid,
        excluded: set[tuple[int, int]],
    ) -> None:
        """Carve a perfect maze using iterative DFS.

        Uses an explicit stack instead of recursion to avoid hitting
        Python's recursion limit on large mazes.

        The algorithm guarantees every non-excluded cell is visited
        exactly once, producing a spanning tree (perfect maze).

        Args:
            grid: The grid to carve.
            excluded: Cells to skip (e.g. "42" pattern cells).
        """
        cfg: MazeConfig = self.config

        start: tuple[int, int] = cfg.entry
        if start in excluded:
            start = self._find_free_start(grid, excluded)

        visited: set[tuple[int, int]] = set(excluded)
        visited.add(start)

        stack: list[tuple[int, int]] = [start]

        while stack:
            x, y = stack[-1]

            unvisited: list[tuple[int, int, Wall]] = [
                (nx, ny, d)
                for nx, ny, d in grid.neighbours(x, y)
                if (nx, ny) not in visited
            ]

            if unvisited:
                nx, ny, direction = random.choice(unvisited)
                grid.remove_wall_between(x, y, direction)
                visited.add((nx, ny))
                stack.append((nx, ny))
                if cfg.animate and self.on_step:
                    self.on_step(grid, (nx, ny))
            else:
                stack.pop()

        if excluded:
            self._connect_isolated(grid, visited, excluded)

    def _carve_prim(
        self,
        grid: MazeGrid,
        excluded: set[tuple[int, int]],
    ) -> None:
        """Carve a perfect maze using Randomized Prim's algorithm.

        Produces mazes with more short dead ends and a more organic,
        radial appearance compared to Recursive Backtracker.

        Args:
            grid: The grid to carve.
            excluded: Cells to skip (e.g. "42" pattern cells).
        """
        cfg: MazeConfig = self.config

        start: tuple[int, int] = cfg.entry
        if start in excluded:
            start = self._find_free_start(grid, excluded)

        visited: set[tuple[int, int]] = set(excluded)
        visited.add(start)

        frontier: list[tuple[int, int]] = []
        frontier_set: set[tuple[int, int]] = set()

        for nx, ny, _ in grid.neighbours(*start):
            if (nx, ny) not in visited:
                frontier.append((nx, ny))
                frontier_set.add((nx, ny))

        while frontier:
            idx = random.randrange(len(frontier))
            fx, fy = frontier.pop(idx)
            frontier_set.remove((fx, fy))
            visited_neighbours = [
                (nx, ny, d)
                for nx, ny, d in grid.neighbours(fx, fy)
                if (nx, ny) in visited and (nx, ny) not in excluded
            ]

            if visited_neighbours:
                nx, ny, direction = random.choice(visited_neighbours)
                grid.remove_wall_between(fx, fy, direction)

            visited.add((fx, fy))
            if cfg.animate and self.on_step:
                self.on_step(grid, (fx, fy))

            for nx, ny, _ in grid.neighbours(fx, fy):
                if (nx, ny) not in visited and (nx, ny) not in frontier_set:
                    frontier.append((nx, ny))
                    frontier_set.add((nx, ny))

        if excluded:
            self._connect_isolated(grid, visited, excluded)

    def _find_free_start(
        self,
        grid: MazeGrid,
        excluded: set[tuple[int, int]],
    ) -> tuple[int, int]:
        """Find a non-excluded starting cell.

        Tries the entry, then exit, then scans the grid.

        Args:
            grid: The maze grid.
            excluded: Cells to skip.

        Returns:
            A ``(x, y)`` coordinate not in *excluded*.

        Raises:
            GeneratorError: If every cell is excluded.
        """
        cfg: MazeConfig = self.config

        if cfg.entry not in excluded:
            return cfg.entry
        if cfg.exit not in excluded:
            return cfg.exit

        for x, y, _ in grid.iter_cells():
            if (x, y) not in excluded:
                return (x, y)

        raise GeneratorError(
            "Cannot find a free starting cell — "
            "all cells are excluded by the '42' pattern"
        )

    def _connect_isolated(
        self,
        grid: MazeGrid,
        visited: set[tuple[int, int]],
        excluded: set[tuple[int, int]],
    ) -> None:
        """Ensure all non-excluded cells are reachable.

        The "42" pattern can create isolated pockets. This method
        finds unvisited cells and connects them to the main tree
        by removing a wall to an already-visited neighbour.

        Args:
            grid: The maze grid.
            visited: Already-connected cells.
            excluded: Pattern cells to skip.
        """
        total_free: int = (
            grid.width * grid.height - len(excluded)
        )

        if len(visited) - len(excluded) >= total_free:
            return

        for x, y, _ in grid.iter_cells():
            if (x, y) in visited or (x, y) in excluded:
                continue

            neighbours: list[tuple[int, int, Wall]] = [
                (nx, ny, d)
                for nx, ny, d in grid.neighbours(x, y)
                if (nx, ny) in visited
                and (nx, ny) not in excluded
            ]

            if neighbours:
                nx, ny, d = random.choice(neighbours)
                grid.remove_wall_between(x, y, d)
                visited.add((x, y))

                self._carve_from(grid, x, y, visited, excluded)

    def _carve_from(
        self,
        grid: MazeGrid,
        start_x: int,
        start_y: int,
        visited: set[tuple[int, int]],
        excluded: set[tuple[int, int]],
    ) -> None:
        """Continue DFS carving from a specific cell.

        Used to extend the maze tree into newly-connected regions.

        Args:
            grid: The maze grid.
            start_x: Starting column.
            start_y: Starting row.
            visited: Shared visited set (modified in place).
            excluded: Pattern cells to skip.
        """
        stack: list[tuple[int, int]] = [(start_x, start_y)]

        while stack:
            x, y = stack[-1]

            unvisited: list[tuple[int, int, Wall]] = [
                (nx, ny, d)
                for nx, ny, d in grid.neighbours(x, y)
                if (nx, ny) not in visited
                and (nx, ny) not in excluded
            ]

            if unvisited:
                nx, ny, d = random.choice(unvisited)
                grid.remove_wall_between(x, y, d)
                visited.add((nx, ny))
                stack.append((nx, ny))
            else:
                stack.pop()

    def _make_imperfect(
        self,
        grid: MazeGrid,
        excluded: set[tuple[int, int]],
    ) -> None:
        """Remove random internal walls to create loops.

        Removes walls while respecting:
        - "42" pattern cells stay fully walled.
        - No 3×3 open area is created.

        The number of walls removed is approximately 10% of the
        total removable internal walls.

        Args:
            grid: The maze grid.
            excluded: Pattern cells whose walls must not be touched.
        """
        candidates: list[tuple[int, int, Wall]] = []
        for x, y, cell in grid.iter_cells():
            if (x, y) in excluded:
                continue
            for direction in (Wall.EAST, Wall.SOUTH):
                dx, dy = direction.delta
                nx, ny = x + dx, y + dy
                if not grid.in_bounds(nx, ny):
                    continue
                if (nx, ny) in excluded:
                    continue
                if cell.has_wall(direction):
                    candidates.append((x, y, direction))

        random.shuffle(candidates)

        to_remove: int = max(1, len(candidates) // 10)
        removed: int = 0

        for x, y, direction in candidates:
            if removed >= to_remove:
                break

            grid.remove_wall_between(x, y, direction)

            if self._has_3x3_open_area(grid, x, y):
                grid.add_wall_between(x, y, direction)
                continue

            dx, dy = direction.delta
            nx, ny = x + dx, y + dy
            if self._has_3x3_open_area(grid, nx, ny):
                grid.add_wall_between(x, y, direction)
                continue

            removed += 1

    @staticmethod
    def _has_3x3_open_area(
        grid: MazeGrid, cx: int, cy: int
    ) -> bool:
        """Check if any 3×3 block around ``(cx, cy)`` is fully open.

        A 3×3 block is "fully open" when all internal walls between
        the 9 cells are open (corridors wider than 2 cells).

        We check all 3×3 windows whose bounding box includes
        ``(cx, cy)``.

        Args:
            grid: The maze grid.
            cx: Column of the recently modified cell.
            cy: Row of the recently modified cell.

        Returns:
            ``True`` if a 3×3 open area exists near ``(cx, cy)``.
        """
        for top_y in range(max(0, cy - 2), cy + 1):
            for top_x in range(max(0, cx - 2), cx + 1):
                if top_x + 2 >= grid.width or top_y + 2 >= grid.height:
                    continue

                if _is_block_open(grid, top_x, top_y, 3, 3):
                    return True

        return False


def _is_block_open(
    grid: MazeGrid,
    left: int,
    top: int,
    w: int,
    h: int,
) -> bool:
    """Check if all internal walls in a w×h block are open.

    Args:
        grid: The maze grid.
        left: Left column of the block.
        top: Top row of the block.
        w: Block width in cells.
        h: Block height in cells.

    Returns:
        ``True`` if every internal wall within the block is open.
    """
    for dy in range(h):
        for dx in range(w):
            x: int = left + dx
            y: int = top + dy
            cell: Cell = grid.cell(x, y)

            if dx < w - 1 and cell.has_wall(Wall.EAST):
                return False

            if dy < h - 1 and cell.has_wall(Wall.SOUTH):
                return False

    return True
