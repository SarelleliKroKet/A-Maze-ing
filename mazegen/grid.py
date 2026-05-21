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

