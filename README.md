*This project has been created as part of the 42 curriculum by kapaydin, usolak.*

# A-Maze-ing

A feature-rich, standalone Python maze generation and solving library with an interactive terminal-based ASCII renderer.

## Description
A-Maze-ing is a highly modular Python tool capable of generating random mazes using the Recursive Backtracker algorithm. It ensures there are no isolated cells and guarantees paths to an exit. You can generate perfect mazes (a single valid path) or imperfect ones (multiple loops and alternate paths). A hidden easter egg — the "42" pattern — is embedded into generated mazes that are large enough to support it. The package provides an interactive terminal user interface, an intelligent BFS solver, and exports the maze structure to hex-encoded plain text files. 

## Instructions

### Requirements
- Python >= 3.10
- A terminal supporting ANSI color codes.

### Installation & Usage

**1. Clone the repository and navigate to the project directory:**
```bash
git clone <repository_url>
cd a-maze-ing
```

**2. Create a virtual environment and install dependencies via Makefile:**
```bash
python3 -m venv .venv
source .venv/bin/activate (changes refer to your terminal)
make install
```

**3. Run the generator:**
```bash
make run
```
*Or manually:*
```bash
python3 a_maze_ing.py config.txt
```

**Interactive Controls (Terminal UI):**
- `[r]`: Regenerate a new maze with a random seed.
- `[p]`: Toggle the visibility of the shortest path to the exit.
- `[c]`: Cycle through different color schemes.
- `[q]`: Quit the application.

## Algorithm Details

The project utilizes the **Recursive Backtracker** algorithm (an iterative Depth-First Search approach) to generate the mazes.

**Why Recursive Backtracker?**
- **Perfect Spanning Tree:** It natively constructs perfect mazes with exactly one solution path from entry to exit.
- **Iterative Implementation:** To avoid Python's recursion limit `RecursionError` on very large grids, the algorithm was implemented iteratively using an explicit stack.
- **Long Corridors:** It tends to carve long, winding, and intricate corridors that look visually appealing and create reasonably complex paths, which fits the maze aesthetic perfectly.

**Imperfect Mazes:**
When `PERFECT=False` is set in the configuration, the generator takes the perfect spanning tree and carefully removes approximately 10% of internal walls. During this process, a strict validation check is performed to ensure no 3x3 open areas are created, maintaining the structural integrity of the maze.

## Configuration Format

The maze generation is governed by a simple text-based configuration file (`config.txt`). It uses a strict `KEY=VALUE` format. Lines starting with `#` are ignored as comments.

**Mandatory Keys:**
- `WIDTH`: Width of the maze in cells (e.g., `WIDTH=20`). Minimum: 2.
- `HEIGHT`: Height of the maze in cells (e.g., `HEIGHT=15`). Minimum: 2.
- `ENTRY`: Starting coordinates format `x,y` (e.g., `ENTRY=0,0`).
- `EXIT`: Exit coordinates format `x,y` (e.g., `EXIT=19,14`).
- `OUTPUT_FILE`: Name of the file where the hex-encoded maze data will be written.
- `PERFECT`: Boolean flag (`True` or `False`).

**Optional Keys:**
- `SEED`: Integer seed for the random number generator to produce reproducible mazes.
- `ALGORITHM`: Which generation algorithm to use (supports `recursive_backtracker` and `prim`).
- `ANIMATE`: Boolean flag (`True` or `False`) to enable live generation animation in the terminal.

## Code Reusability

The entire generation logic is encapsulated within the `mazegen` package, designed to be fully decoupled from the CLI interface.

**Installation as a standalone pip package:**
The repository includes `.whl` and `.tar.gz` distributions. You can install it directly via pip into any other project:
```bash
pip install ./mazegen-1.0.0-py3-none-any.whl
```

**Usage Example in Python:**
```python
from mazegen.config import MazeConfig
from mazegen.generator import MazeGenerator

# 1. Create a configuration
cfg = MazeConfig(
    width=20, 
    height=15, 
    entry=0,0, 
    exit=19,14, 
    output_file="out.txt", 
    perfect=True
)

# 2. Instantiate and generate
generator = MazeGenerator(cfg)
maze_grid = generator.generate()

# 3. Access the generated structure
print(f"Maze size: {maze_grid.width}x{maze_grid.height}")

# The grid provides access to individual cells and hex strings
hex_rows = maze_grid.to_hex_rows()
print(hex_rows[0]) # e.g. "D539553955553D517913"
```

## Team and Project Management

- **Roles**: kapaydin and usolak worked closely. kapaydin focused heavily on the grid architecture, algorithm implementation, and bitwise encoding logic. usolak managed the configuration parsing, pathfinding solver, terminal renderer UI, and the final pip package build process. Both collaborated on code reviews and testing.
- **Planning & Evolution**: Initially, we planned to use standard recursion for the generator, but early testing revealed Python's strict recursion limits caused crashes on large mazes. We quickly pivoted to an iterative stack-based DFS. Later on, we also implemented Prim's Algorithm to provide diverse maze textures.
- **What worked well and what could be improved**: The separation of concerns (Parser -> Grid -> Generator -> Solver -> Renderer) proved highly successful, making debugging and packaging seamless. As an improvement, we added a live terminal animation system to visualize the maze construction process.
- **Tools Used**: `flake8` and `mypy` for strict linting/typing. `build` and `setuptools` for Python packaging.

## Resources
- [Maze Generation Algorithms on Wikipedia](https://en.wikipedia.org/wiki/Maze_generation_algorithm)
- [Python tutorial on W3 schools](https://www.w3schools.com/python)
- [Python `termios` and `tty` documentation for non-blocking raw terminal input](https://docs.python.org/3/library/termios.html)
- [For the coloring in the terminal](https://ahakan.com/docs/linux/terminal/ansi-renk-kodlari/)
- [We assume the top left corner is (0, 0)](https://gamedev.stackexchange.com/questions/83570/why-is-the-origin-in-computer-graphics-coordinates-at-the-top-left)
- [Python os documentation for fileno](https://docs.python.org/3/library/os.html)
- [Callable allows us to create a new maze whenever we want](https://typing.python.org/en/latest/spec/callables.html)
- [dataclass, frozen and slots for immutable maze](https://docs.python.org/3.11/library/dataclasses.html)
- [Constants for maze mandatory structure](https://realpython.com/python-constants/)

**AI Usage Acknowledgment**
AI was utilized to assist in writing this project's README, project docstrings, and structuring the `pyproject.toml` file to adhere strictly to modern Python packaging standards.