"""Configuration parser for the A-Maze-ing maze generator.

Example ``config.txt``:

    # Maze configuration
    WIDTH=20
    HEIGHT=15
    ENTRY=0,0
    EXIT=19,14
    OUTPUT_FILE=maze.txt
    PERFECT=True
    SEED=42
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Optional


class ConfigError(Exception):
    """Base exception for all configuration-related errors."""


class ConfigSyntaxError(ConfigError):
    """Raised when a line in the configuration file has bad syntax."""


class ConfigValueError(ConfigError):
    """Raised when a configuration value fails validation."""


@dataclass(frozen=True, slots=True)
class MazeConfig:
    """Immutable configuration for maze generation.

    Attributes:
        width: Number of columns in the maze (≥ 2).
        height: Number of rows in the maze (≥ 2).
        entry: ``(x, y)`` coordinates of the maze entrance.
        exit: ``(x, y)`` coordinates of the maze exit.
        output_file: Path to the output file for hex-encoded walls.
        perfect: Whether the maze must be *perfect* (single path).
        seed: Optional random seed for reproducible generation.
        algorithm: Name of the generation algorithm to use.
    """

    width: int
    height: int
    entry: tuple[int, int]
    exit: tuple[int, int]
    output_file: str
    perfect: bool
    seed: Optional[int] = None
    algorithm: str = field(default="recursive_backtracker")


def _parse_inputline(line: str, line_no: int) -> tuple[str, str] | None:
    """Parse a single configuration line into a (key, value) pair.

    Args:
        line: Raw line from the configuration file.
        line_no: 1-based line number (used in error messages).

    Returns:
        A ``(key, value)`` tuple, or ``None`` if the line is a comment
        or blank.

    Raises:
        ConfigSyntaxError: If the line is non-empty but has no ``=``.
    """
    stripped: str = line.strip()

    if not stripped or stripped.startswith("#"):
        return None

    if "=" not in stripped:
        raise ConfigSyntaxError(
            f"Line {line_no}: expected 'KEY=VALUE' format, "
            f"got '{stripped}'"
        )

    key: str
    value: str
    key, value = stripped.split("=", maxsplit=1)
    key = key.strip().upper()
    value = value.strip()

    if not key:
        raise ConfigSyntaxError(
            f"Line {line_no}: empty key in '{stripped}'"
        )

    return (key, value)


def _parse_int(raw: str, key: str) -> int:
    """Convert a raw string value to ``int``.

    Args:
        raw: The string representation of the integer.
        key: Configuration key name (used in error messages).

    Returns:
        The parsed integer value.

    Raises:
        ConfigValueError: If *raw* cannot be converted to ``int``.
    """
    try:
        return int(raw)
    except ValueError:
        raise ConfigValueError(
            f"'{key}' must be an integer, got '{raw}'"
        )


def _parse_coordinate(raw: str, key: str) -> tuple[int, int]:
    """Parse a ``'x,y'`` string into an integer 2-tuple.

    Args:
        raw: Comma-separated coordinate string (e.g. ``'3,7'``).
        key: Configuration key name (used in error messages).

    Returns:
        A ``(x, y)`` tuple of non-negative integers.

    Raises:
        ConfigValueError: If *raw* does not match the expected format
            or contains negative values.
    """
    if raw.lower().strip() == "random":
        return (-1, -1)

    parts: list[str] = raw.split(",")
    if len(parts) != 2:
        raise ConfigValueError(
            f"'{key}' must be in 'x,y' format or 'random', got '{raw}'"
        )
    try:
        x: int = int(parts[0].strip())
        y: int = int(parts[1].strip())
    except ValueError:
        raise ConfigValueError(
            f"'{key}' coordinates must be integers, got '{raw}'"
        )
    if x < 0 or y < 0:
        raise ConfigValueError(
            f"'{key}' coordinates must be non-negative, got ({x}, {y})"
        )
    return (x, y)


def _parse_bool(raw: str, key: str) -> bool:
    """Parse a boolean string (``'True'`` / ``'False'``).

    Args:
        raw: String representation of a boolean.
        key: Configuration key name (used in error messages).

    Returns:
        The corresponding ``bool`` value.

    Raises:
        ConfigValueError: If *raw* is not ``'True'`` or ``'False'``.
    """
    normalized: str = raw.strip().capitalize()
    if normalized == "True":
        return True
    if normalized == "False":
        return False
    raise ConfigValueError(
        f"'{key}' must be 'True' or 'False', got '{raw}'"
    )
