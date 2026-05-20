"""mazegen — A reusable maze generation library.

This package provides tools for generating, solving, and rendering mazes.
It can be installed as a standalone pip package and imported into any project.

Example usage::

    from mazegen.config import MazeConfig, parse_config
    from mazegen.generator import MazeGenerator

    config = parse_config("config.txt")
    generator = MazeGenerator(config)
    maze = generator.generate()
"""

__version__: str = "1.0.0"
__author__: str = "kapaydin, usolak"

from mazegen.config import MazeConfig, parse_config  # noqa: F401
from mazegen.generator import MazeGenerator  # noqa: F401
from mazegen.grid import Cell, MazeGrid, Wall  # noqa: F401

__all__: list[str] = [
    "MazeConfig",
    "parse_config",
    "MazeGenerator",
    "Wall",
    "Cell",
    "MazeGrid",
    "__version__",
    "__author__",
]
