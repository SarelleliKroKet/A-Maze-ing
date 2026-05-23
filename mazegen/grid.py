"""Maze grid data structures with bitwise wall encoding.

This module provides the core data model for the A-Maze-ing project:

- :class:`Wall` — Cardinal direction enum with bit-position semantics.
- :class:`Cell` — Single maze cell storing walls as a 4-bit integer.
- :class:`MazeGrid` — 2-D grid of cells with neighbour-consistent wall
  operations and boundary enforcement.

Bitwise encoding reference::

    Bit 0 (LSB) = North  → 0x1
    Bit 1       = East   → 0x2
    Bit 2       = South  → 0x4
    Bit 3 (MSB) = West   → 0x8

A bit value of **1** means the wall is **closed** (present).
"""

from __future__ import annotations

from enum import IntEnum
from typing import Iterator



class Wall(IntEnum):
    """Cardinal direction with its bit position in the wall nibble.

    Each member's *value* is the bit index (0–3), **not** the bitmask.
    Use :meth:`mask` to obtain the bitmask for bitwise operations.

    Attributes:
        NORTH: Bit 0 — top edge of the cell.
        EAST:  Bit 1 — right edge of the cell.
        SOUTH: Bit 2 — bottom edge of the cell.
        WEST:  Bit 3 — left edge of the cell.
    """

    NORTH = 0
    EAST = 1
    SOUTH = 2
    WEST = 3

    @property
    def mask(self) -> int:
        """Return the single-bit mask for this wall direction.

        Returns:
            An integer with only the bit at position ``self.value`` set.

        Example::

            >>> Wall.NORTH.mask   # 1 << 0
            1
            >>> Wall.WEST.mask    # 1 << 3
            8
        """
        return 1 << self.value

    @property
    def opposite(self) -> Wall:
        """Return the wall on the opposite side.

        Returns:
            The :class:`Wall` that is directly across from this one.

        Example::

            >>> Wall.NORTH.opposite
            <Wall.SOUTH: 2>
        """
        return _OPPOSITES[self]

    @property
    def delta(self) -> tuple[int, int]:
        """Return the ``(dx, dy)`` offset to reach the neighbour cell.

        The coordinate system uses **x** for columns (East = +1) and
        **y** for rows (South = +1), with the origin at top-left.

        Returns:
            A ``(dx, dy)`` tuple.
        """
        return _DELTAS[self]


_OPPOSITES: dict[Wall, Wall] = {
    Wall.NORTH: Wall.SOUTH,
    Wall.SOUTH: Wall.NORTH,
    Wall.EAST: Wall.WEST,
    Wall.WEST: Wall.EAST,
}

_DELTAS: dict[Wall, tuple[int, int]] = {
    Wall.NORTH: (0, -1),
    Wall.EAST: (1, 0),
    Wall.SOUTH: (0, 1),
    Wall.WEST: (-1, 0),
}



class Cell:
    """A single maze cell whose walls are stored as a 4-bit integer.

    The internal ``_walls`` attribute is an ``int`` in the range
    ``0x0`` (all open) to ``0xF`` (all closed).

    Args:
        walls: Initial wall state.  Defaults to ``0xF`` (fully walled).

    Raises:
        ValueError: If *walls* is outside the range ``0x0 .. 0xF``.
    """

    __slots__ = ("_walls",)

    def __init__(self, walls: int = 0xF) -> None:
        """Initialise the cell with the given wall configuration."""
        if not (0x0 <= walls <= 0xF):
            raise ValueError(
                f"Wall value must be 0x0–0xF, got 0x{walls:X}"
            )
        self._walls: int = walls

    # --- read access ---

    @property
    def walls(self) -> int:
        """Return the raw 4-bit wall integer.

        Returns:
            Integer in ``0x0 .. 0xF``.
        """
        return self._walls

    @walls.setter
    def walls(self, value: int) -> None:
        """Set the raw wall value directly.

        Args:
            value: New 4-bit wall integer.

        Raises:
            ValueError: If *value* is outside ``0x0 .. 0xF``.
        """
        if not (0x0 <= value <= 0xF):
            raise ValueError(
                f"Wall value must be 0x0–0xF, got 0x{value:X}"
            )
        self._walls = value

    def has_wall(self, direction: Wall) -> bool:
        """Check whether the wall in *direction* is closed.

        Args:
            direction: The :class:`Wall` direction to test.

        Returns:
            ``True`` if the wall is closed (bit is 1).
        """
        return bool(self._walls & direction.mask)

    def to_hex(self) -> str:
        """Return the single hex character for this cell's walls.

        Returns:
            A single upper-case hexadecimal character (``'0'``–``'F'``).
        """
        return f"{self._walls:X}"

    def add_wall(self, direction: Wall) -> None:
        """Close (set) the wall in *direction*.

        Args:
            direction: The :class:`Wall` to close.
        """
        self._walls |= direction.mask

    def remove_wall(self, direction: Wall) -> None:
        """Open (clear) the wall in *direction*.

        Args:
            direction: The :class:`Wall` to open.
        """
        self._walls &= ~direction.mask

    def is_fully_closed(self) -> bool:
        """Return ``True`` if all four walls are closed (``0xF``).

        Returns:
            Whether the cell is completely isolated.
        """
        return self._walls == 0xF

    def closed_wall_count(self) -> int:
        """Return the number of closed walls (0–4).

        Returns:
            Population count of the wall nibble.
        """
        return bin(self._walls).count("1")

    # --- dunder ---

    def __repr__(self) -> str:
        """Return a debug-friendly representation."""
        return f"Cell(0x{self._walls:X})"

    def __eq__(self, other: object) -> bool:
        """Compare by wall value."""
        if isinstance(other, Cell):
            return self._walls == other._walls
        return NotImplemented


class MazeGrid:
    """2-D rectangular grid of :class:`Cell` objects.

    All cells start fully walled (``0xF``).  Boundary walls (outer
    edges of the grid) are enforced automatically.

    Coordinate system:
        - ``x`` = column index, ``0`` is leftmost.
        - ``y`` = row index, ``0`` is topmost.

    Args:
        width: Number of columns (≥ 2).
        height: Number of rows (≥ 2).

    Raises:
        ValueError: If *width* or *height* is less than 2.
    """

    __slots__ = ("_width", "_height", "_cells")

    def __init__(self, width: int, height: int) -> None:
        """Create a *width* × *height* grid of fully-walled cells."""
        if width < 2:
            raise ValueError(f"width must be ≥ 2, got {width}")
        if height < 2:
            raise ValueError(f"height must be ≥ 2, got {height}")

        self._width: int = width
        self._height: int = height
        self._cells: list[list[Cell]] = [
            [Cell(0xF) for _ in range(width)]
            for _ in range(height)
        ]

    @property
    def width(self) -> int:
        """Column count."""
        return self._width

    @property
    def height(self) -> int:
        """Row count."""
        return self._height

    def in_bounds(self, x: int, y: int) -> bool:
        """Check whether ``(x, y)`` is inside the grid.

        Args:
            x: Column index.
            y: Row index.

        Returns:
            ``True`` if the coordinates are valid.
        """
        return 0 <= x < self._width and 0 <= y < self._height

    def cell(self, x: int, y: int) -> Cell:
        """Return the :class:`Cell` at ``(x, y)``.

        Args:
            x: Column index.
            y: Row index.

        Returns:
            The :class:`Cell` instance at the given position.

        Raises:
            IndexError: If ``(x, y)`` is out of bounds.
        """
        if not self.in_bounds(x, y):
            raise IndexError(
                f"({x}, {y}) is out of bounds for "
                f"{self._width}×{self._height} grid"
            )
        return self._cells[y][x]

    def remove_wall_between(self, x: int, y: int, direction: Wall) -> None:
        """Open the wall between ``(x, y)`` and its neighbour.

        This method removes the wall from *both* cells to maintain
        data coherence as required by the subject specification.

        Args:
            x: Column of the source cell.
            y: Row of the source cell.
            direction: Which wall to open.

        Raises:
            IndexError: If the source or neighbour is out of bounds.
        """
        if not self.in_bounds(x, y):
            raise IndexError(
                f"Source ({x}, {y}) is out of bounds"
            )
        dx, dy = direction.delta
        nx, ny = x + dx, y + dy
        if not self.in_bounds(nx, ny):
            raise IndexError(
                f"Neighbour ({nx}, {ny}) is out of bounds "
                f"when going {direction.name} from ({x}, {y})"
            )
        self._cells[y][x].remove_wall(direction)
        self._cells[ny][nx].remove_wall(direction.opposite)

    def add_wall_between(self, x: int, y: int, direction: Wall) -> None:
        """Close the wall between ``(x, y)`` and its neighbour.

        Symmetric counterpart of :meth:`remove_wall_between`.

        Args:
            x: Column of the source cell.
            y: Row of the source cell.
            direction: Which wall to close.

        Raises:
            IndexError: If the source or neighbour is out of bounds.
        """
        if not self.in_bounds(x, y):
            raise IndexError(
                f"Source ({x}, {y}) is out of bounds"
            )
        dx, dy = direction.delta
        nx, ny = x + dx, y + dy
        if not self.in_bounds(nx, ny):
            raise IndexError(
                f"Neighbour ({nx}, {ny}) is out of bounds "
                f"when going {direction.name} from ({x}, {y})"
            )
        self._cells[y][x].add_wall(direction)
        self._cells[ny][nx].add_wall(direction.opposite)

    def has_wall_between(
        self, x: int, y: int, direction: Wall
    ) -> bool:
        """Check if the wall between ``(x, y)`` and its neighbour is closed.

        Args:
            x: Column of the source cell.
            y: Row of the source cell.
            direction: Which wall to check.

        Returns:
            ``True`` if the wall exists (closed) on the source side.

        Raises:
            IndexError: If ``(x, y)`` is out of bounds.
        """
        return self.cell(x, y).has_wall(direction)

    def neighbours(
        self, x: int, y: int
    ) -> list[tuple[int, int, Wall]]:
        """Return all valid in-bounds neighbours of ``(x, y)``.

        Args:
            x: Column index.
            y: Row index.

        Returns:
            A list of ``(nx, ny, direction)`` tuples for each
            neighbour that exists within the grid.
        """
        result: list[tuple[int, int, Wall]] = []
        for direction in Wall:
            dx, dy = direction.delta
            nx, ny = x + dx, y + dy
            if self.in_bounds(nx, ny):
                result.append((nx, ny, direction))
        return result

    def accessible_neighbours(
        self, x: int, y: int
    ) -> list[tuple[int, int, Wall]]:
        """Return neighbours reachable from ``(x, y)`` (no wall).

        Args:
            x: Column index.
            y: Row index.

        Returns:
            A list of ``(nx, ny, direction)`` tuples where the wall
            between ``(x, y)`` and ``(nx, ny)`` is open.
        """
        result: list[tuple[int, int, Wall]] = []
        for nx, ny, direction in self.neighbours(x, y):
            if not self.cell(x, y).has_wall(direction):
                result.append((nx, ny, direction))
        return result

    def iter_cells(self) -> Iterator[tuple[int, int, Cell]]:
        """Iterate over all cells, yielding ``(x, y, cell)``.

        Yields:
            ``(x, y, cell)`` tuples in row-major order.
        """
        for y in range(self._height):
            for x in range(self._width):
                yield x, y, self._cells[y][x]

    def to_hex_rows(self) -> list[str]:
        """Convert the grid to a list of hex-encoded row strings.

        Each row becomes one string where every character is a single
        hex digit representing the cell's 4-bit wall value.

        Returns:
            A list of strings, one per row.
        """
        rows: list[str] = []
        for y in range(self._height):
            row: str = "".join(
                self._cells[y][x].to_hex()
                for x in range(self._width)
            )
            rows.append(row)
        return rows

    def __repr__(self) -> str:
        """Return a debug-friendly representation."""
        return f"MazeGrid({self._width}×{self._height})"

