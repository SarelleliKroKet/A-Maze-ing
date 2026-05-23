"""Configuration parser for the A-Maze-ing maze generator.

This module provides the ``MazeConfig`` dataclass and ``parse_config``
function to read, validate, and return a strongly-typed configuration
object from a plain-text ``KEY=VALUE`` file.

Supported keys
--------------
WIDTH, HEIGHT, ENTRY, EXIT, OUTPUT_FILE, PERFECT, SEED, ALGORITHM

File format
-----------
One ``KEY=VALUE`` pair per line.
Lines starting with ``#`` are treated as comments and ignored.
Blank / whitespace-only lines are ignored.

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
import os
import random
from dataclasses import dataclass, field
from typing import Optional


class ConfigError(Exception):
    """Base exception for all configuration-related errors."""


class ConfigSyntaxError(ConfigError):
    """Raised when a line in the configuration file has bad syntax."""


class ConfigValueError(ConfigError):
    """Raised when a configuration value fails validation."""


class ConfigMissingKeyError(ConfigError):
    """Raised when a mandatory configuration key is missing."""


class ConfigFileNotFoundError(ConfigError):
    """Raised when the configuration file does not exist."""


_MANDATORY_KEYS: frozenset[str] = frozenset(
    {"WIDTH", "HEIGHT", "ENTRY", "EXIT", "OUTPUT_FILE", "PERFECT"}
)

_OPTIONAL_KEYS: frozenset[str] = frozenset(
    {"SEED", "ALGORITHM", "ANIMATE"}
)

_VALID_ALGORITHMS: frozenset[str] = frozenset(
    {"recursive_backtracker", "prim", "kruskal"}
)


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
        animate: Boolean flag to enable generation animation in the UI.
    """

    width: int
    height: int
    entry: tuple[int, int]
    exit: tuple[int, int]
    output_file: str
    perfect: bool
    seed: Optional[int] = None
    algorithm: str = field(default="recursive_backtracker")
    animate: bool = field(default=False)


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


def _validate_config(values: dict[str, str]) -> MazeConfig:
    """Build and validate a ``MazeConfig`` from a raw key→value mapping.

    This function checks for:
    - Missing mandatory keys.
    - Unknown / unsupported keys (warning only).
    - Integer range constraints (WIDTH ≥ 2, HEIGHT ≥ 2).
    - Coordinate bounds (ENTRY / EXIT inside the grid).
    - ENTRY ≠ EXIT.
    - Non-empty OUTPUT_FILE.
    - Valid algorithm name (if provided).

    Args:
        values: Dictionary mapping upper-case keys to raw string values.

    Returns:
        A fully validated ``MazeConfig`` instance.

    Raises:
        ConfigMissingKeyError: If one or more mandatory keys are absent.
        ConfigValueError: If any value fails validation.
    """
    absent: frozenset[str] = _MANDATORY_KEYS - values.keys()
    if absent:
        raise ConfigMissingKeyError(
            f"Missing mandatory config key(s): {', '.join(sorted(absent))}"
        )

    width: int = _parse_int(values["WIDTH"], "WIDTH")
    height: int = _parse_int(values["HEIGHT"], "HEIGHT")
    entry: tuple[int, int] = _parse_coordinate(values["ENTRY"], "ENTRY")
    exit_coord: tuple[int, int] = _parse_coordinate(values["EXIT"], "EXIT")
    output_file: str = values["OUTPUT_FILE"]
    perfect: bool = _parse_bool(values["PERFECT"], "PERFECT")

    seed: Optional[int] = None
    if "SEED" in values:
        seed = _parse_int(values["SEED"], "SEED")
        random.seed(seed)

    if width < 2 or width > 1000:
        raise ConfigValueError(
            f"WIDTH must be between 2 and 1000, got {width}"
        )
    if height < 2 or height > 1000:
        raise ConfigValueError(
            f"HEIGHT must be between 2 and 1000, got {height}"
        )

    def _get_random_border() -> tuple[int, int]:
        if random.choice([True, False]):
            return (
                random.randint(0, width - 1),
                random.choice([0, height - 1])
            )
        return (
            random.choice([0, width - 1]),
            random.randint(0, height - 1)
        )

    if entry == (-1, -1):
        entry = _get_random_border()

    if exit_coord == (-1, -1):
        exit_coord = _get_random_border()
        while exit_coord == entry:
            exit_coord = _get_random_border()
    ex, ey = entry
    if ex < 0 or ex >= width or ey < 0 or ey >= height:
        raise ConfigValueError(
            f"ENTRY ({ex}, {ey}) is outside the maze "
            f"bounds (0..{width - 1}, 0..{height - 1})"
        )

    xx, xy = exit_coord
    if xx < 0 or xx >= width or xy < 0 or xy >= height:
        raise ConfigValueError(
            f"EXIT ({xx}, {xy}) is outside the maze "
            f"bounds (0..{width - 1}, 0..{height - 1})"
        )

    if entry == exit_coord:
        raise ConfigValueError(
            f"ENTRY and EXIT must be different, "
            f"both are ({ex}, {ey})"
        )

    if not output_file:
        raise ConfigValueError(
            "OUTPUT_FILE cannot be empty"
        )
    algorithm: str = "recursive_backtracker"
    if "ALGORITHM" in values:
        algorithm = values["ALGORITHM"].strip().lower()
        if algorithm not in _VALID_ALGORITHMS:
            raise ConfigValueError(
                f"ALGORITHM must be one of "
                f"{sorted(_VALID_ALGORITHMS)}, got '{algorithm}'"
            )

    animate: bool = False
    if "ANIMATE" in values:
        animate = _parse_bool(values["ANIMATE"], "ANIMATE")

    return MazeConfig(
        width=width,
        height=height,
        entry=entry,
        exit=exit_coord,
        output_file=output_file,
        perfect=perfect,
        seed=seed,
        algorithm=algorithm,
        animate=animate,
    )


def parse_config(filepath: str) -> MazeConfig:
    """Parse and validate a maze configuration file.

    This is the main entry-point for reading configuration. It opens the
    file, parses every ``KEY=VALUE`` line, validates all values, and
    returns an immutable ``MazeConfig``.

    Args:
        filepath: Path to the plain-text configuration file.

    Returns:
        A validated ``MazeConfig`` dataclass instance.

    Raises:
        ConfigFileNotFoundError: If *filepath* does not exist.
        ConfigSyntaxError: If any non-comment line is malformed.
        ConfigValueError: If a parsed value is out of range or invalid.
        ConfigMissingKeyError: If a mandatory key is absent.
    """
    if not os.path.isfile(filepath):
        raise ConfigFileNotFoundError(
            f"Configuration file not found: '{filepath}'"
        )

    values: dict[str, str] = {}

    try:
        with open(filepath, "r", encoding="utf-8") as fh:
            for line_no, line in enumerate(fh, start=1):
                result: tuple[str, str] | None = _parse_inputline(
                    line, line_no
                )
                if result is None:
                    continue
                key, value = result
                if key in values:
                    raise ConfigSyntaxError(
                        f"Line {line_no}: duplicate key '{key}'"
                    )
                values[key] = value
    except OSError as exc:
        raise ConfigError(
            f"Cannot read configuration file '{filepath}': {exc}"
        ) from exc

    return _validate_config(values)
