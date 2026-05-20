"""
Configuration parsing and validation.
To be implemented by @usolak.
"""

from dataclasses import dataclass

@dataclass
class MazeConfig:
    width: int
    height: int
    entry: tuple[int, int]
    exit: tuple[int, int]
    output_file: str
    perfect: bool
    seed: int | None = None
    algorithm: str = "recursive_backtracker"

class ConfigError(Exception):
    pass

class ConfigValueError(ConfigError):
    pass

class ConfigSyntaxError(ConfigError):
    pass

def parse_config(filepath: str) -> MazeConfig:
    """Read and validate the configuration file. To be implemented."""
    pass
