#!/usr/bin/env python3
"""A-Maze-ing — Maze generator entry point.

Usage::

    python3 a_maze_ing.py config.txt

This script reads a configuration file, generates a maze, writes the
hex-encoded output, and optionally renders the maze in the terminal.
"""

from __future__ import annotations

import sys

from mazegen.config import (
    ConfigError,
    MazeConfig,
    parse_config,
)
from mazegen.generator import GeneratorError, MazeGenerator
from mazegen.grid import MazeGrid
from mazegen.renderer import interactive_loop
from mazegen.solver import solve_bfs
from mazegen.writer import write_maze


def _build_maze(
    config: MazeConfig,
) -> tuple[MazeGrid, list[str], set[tuple[int, int]]]:
    """Generate a maze and solve it.

    Returns:
        ``(grid, path_directions, pattern_cells)`` tuple.
    """
    gen: MazeGenerator = MazeGenerator(config)

    if config.animate:
        import time
        from mazegen.renderer import render_maze

        def step_callback(g: MazeGrid, cell: tuple[int, int]) -> None:
            sys.stdout.write("\033[2J\033[H")
            render_maze(g, config.entry, config.exit, None, 0, set())
            sys.stdout.flush()
            time.sleep(0.03)
        gen.on_step = step_callback

    grid: MazeGrid
    pattern: set[tuple[int, int]]
    grid, pattern = gen.generate_with_metadata()
    path_dirs: list[str] = solve_bfs(
        grid, config.entry, config.exit
    )
    return grid, path_dirs, pattern


def main(argv: list[str] | None = None) -> int:
    """Run the maze generator pipeline.

    Args:
        argv: Command-line arguments (defaults to ``sys.argv``).

    Returns:
        Exit code: ``0`` on success, ``1`` on error.
    """
    if argv is None:
        argv = sys.argv

    if len(argv) != 2:
        prog_name = argv[0] if argv else "a_maze_ing.py"
        print(
            f"Usage: python3 {prog_name} <config_file>",
            file=sys.stderr,
        )
        return 1

    config_path: str = argv[1]

    try:
        config: MazeConfig = parse_config(config_path)
    except ConfigError as exc:
        print(f"Configuration error: {exc}", file=sys.stderr)
        return 1

    try:
        grid, path_dirs, pattern = _build_maze(config)
    except (GeneratorError, ValueError) as exc:
        print(f"Generation error: {exc}", file=sys.stderr)
        return 1

    try:
        path_str: str = write_maze(
            grid, config.entry, config.exit, config.output_file
        )
    except (ValueError, OSError) as exc:
        print(f"Output error: {exc}", file=sys.stderr)
        return 1

    print(f"  {config.width}x{config.height}  "
          f"path={len(path_str)}  "
          f"output={config.output_file}")

    def regenerate() -> tuple[
        MazeConfig, MazeGrid, list[str], set[tuple[int, int]]
    ]:
        """Regenerate with a new random seed and fresh config."""
        import random
        from dataclasses import replace

        try:
            fresh_cfg = parse_config(config_path)
        except ConfigError:
            fresh_cfg = config

        new_seed: int = random.randint(0, 2**31)
        new_cfg: MazeConfig = replace(fresh_cfg, seed=new_seed)

        g: MazeGrid
        p: set[tuple[int, int]]
        gen2: MazeGenerator = MazeGenerator(new_cfg)
        if new_cfg.animate:
            import time
            from mazegen.renderer import render_maze

            def step_callback(g: MazeGrid, cell: tuple[int, int]) -> None:
                sys.stdout.write("\033[2J\033[H")
                render_maze(g, new_cfg.entry, new_cfg.exit, None, 0, set())
                sys.stdout.flush()
                time.sleep(0.03)
            gen2.on_step = step_callback
        g, p = gen2.generate_with_metadata()
        dirs: list[str] = solve_bfs(
            g, new_cfg.entry, new_cfg.exit
        )
        write_maze(
            g, new_cfg.entry, new_cfg.exit,
            new_cfg.output_file,
        )
        return new_cfg, g, dirs, p

    try:
        interactive_loop(
            config, regenerate,
            initial_grid=grid,
            initial_path=path_dirs,
            initial_pattern=pattern,
        )
    except Exception as exc:
        print(f"Renderer error: {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
