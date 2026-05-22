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
