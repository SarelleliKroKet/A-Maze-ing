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



