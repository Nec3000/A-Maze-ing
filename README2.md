*This project has been created as part of the 42 curriculum by niesteba, gagranad.*

# A-Maze-ing

## Description

**A-Maze-ing** is a Python maze generator, solver, and interactive visualizer built for the 42 curriculum. Given a `KEY=VALUE` configuration file, the program generates either a **perfect maze** (a single path between any two cells, with no loops) or a **braided / playable maze** (dead-ends removed to create loops), solves it from entry to exit, exports the result in a compact hexadecimal format, and displays it in a graphical window built with **MiniLibX (MLX)**.

Key highlights of the project:
- Two maze generation algorithms: **Recursive Backtracker (DFS)** and **Randomized Prim**.
- Two pathfinding algorithms: **Breadth-First Search (BFS)** (shortest path) and **Depth-First Search (DFS)**.
- Optional centred **"42"** closed-cell pattern (for mazes of size $\ge 11 \times 9$).
- Strict configuration validation powered by **Pydantic**.
- A standalone, installable, and reusable Python module (`mazegen`).
- An interactive MLX interface featuring a **main menu**, **2D top-down view**, **3D tilted overhead view** with a playable ball and minimap, real-time generation animation, and an in-memory **coins & shop** system.

---

## Instructions

### Requirements
- Python **3.10+**
- Linux with **X11** (targeted by the bundled MLX build)
- Dependencies listed in `requirements.txt` (including `pydantic`) and the local `mlx-2.2/mlx-2.2-py3-none-any.whl` wheel.

### Installation & Execution

All commands are run from the root of the repository via the `Makefile`:

```bash
# Install Python dependencies and the MLX wheel
make install

# Run the program with the default config.txt
make run

# Or run directly with a custom configuration file
python3 a_maze_ing.py path/to/config.txt

# Run under the Python debugger (pdb)
make debug

# Build the reusable mazegen wheel package
make build

# Run style and type checks
make lint
make lint-strict

# Remove caches and build artifacts
make clean
```

To verify the generated output file (wall coherence, connectivity, loops, dead-ends, and reachability), use the included analyzer:

```bash
python3 maze_analyzer.py maze.txt [--min-loops N] [--max-dead-ends N]
```

---

## Configuration File Structure

The configuration file is a plain text file with one `KEY=VALUE` entry per line.
- Blank lines and lines starting with `#` are ignored.
- Keys are case-insensitive (automatically upper-cased and stripped).
- Unknown keys are **rejected** (`extra="forbid"`).
- `ENTRY` and `EXIT` must be inside `[0, WIDTH - 1]` × `[0, HEIGHT - 1]` and cannot be the same cell.

| Key | Type | Required | Constraints / Allowed Values | Default | Description |
|---|---|---|---|---|---|
| `WIDTH` | `int` | Yes | $2 \le \text{WIDTH} \le 200$ | — | Number of columns in the maze. |
| `HEIGHT` | `int` | Yes | $2 \le \text{HEIGHT} \le 200$ | — | Number of rows in the maze. |
| `ENTRY` | `x,y` | Yes | Integers $\ge 0$, within bounds, not in `"42"` | — | Entry cell coordinates. |
| `EXIT` | `x,y` | Yes | Integers $\ge 0$, within bounds, $\neq$ `ENTRY`, not in `"42"` | — | Exit cell coordinates. |
| `PERFECT` | `bool` | Yes | Pydantic booleans (`True`/`False`, `on`/`off`, `1`/`0`, etc.) | — | `True` for a single-path maze; `False` to remove dead-ends and create loops. |
| `SEED` | `int` or empty | No | Integer, or empty (`SEED=`) for random | `None` | Seed for reproducible generation. |
| `OUTPUT_FILE` | `str` | Yes | Non-empty string | — | Destination path for the exported maze file. |
| `CREATION` | `str` | No | `dfs`, `prim` (case-insensitive) | `dfs` | Maze generation algorithm. |
| `SEARCH` | `str` | No | `bfs`, `dfs` (case-insensitive) | `bfs` | Pathfinding algorithm used for the solution. |

### Example `config.txt`
```ini
WIDTH=20
HEIGHT=16
ENTRY=0,0
EXIT=12,10
SEED=2
OUTPUT_FILE=maze.txt
PERFECT=off
```

### Output File Format
The generated `OUTPUT_FILE` contains:
1. `HEIGHT` rows of `WIDTH` hexadecimal digits (`0`–`F`), where each set bit represents a **closed wall**: bit `0` (`1`) = North, bit `1` (`2`) = East, bit `2` (`4`) = South, bit `3` (`8`) = West.
2. A blank line.
3. Entry coordinates (`x,y`), exit coordinates (`x,y`), and the solution path as a string of `N`, `E`, `S`, `W` characters.

---

## Maze Generation Algorithm

The project supports two generation algorithms inside `MazeGenerator` (`mazegen.py`):

1. **Randomized Depth-First Search (Recursive Backtracker)** (`CREATION=dfs`, default) — starts at `ENTRY`, carves passages to a random unvisited neighbour using an explicit stack, and backtracks when stuck at a dead-end.
2. **Randomized Prim's Algorithm** (`CREATION=prim`) — grows the maze outward from `ENTRY` by maintaining a frontier of walls and repeatedly popping a random wall leading to an unvisited cell.

When `PERFECT=False`, a post-processing pass (`__clean_dead_ends`) iterates over the grid and opens one closed wall on each dead-end cell (preferring to connect two adjacent dead-ends when possible), creating loops while preserving the `"42"` pattern and wall coherence.

### Why We Chose These Algorithms
- **DFS (Recursive Backtracker)** was chosen as the default because it is simple, fast ($O(W \cdot H)$), uses an iterative stack (avoiding Python's recursion limit on large mazes), and naturally produces long, winding corridors that look engaging in both 2D and 3D views.
- **Randomized Prim** was added as a second option to offer a contrasting maze style with shorter dead-ends and more frequent branching, giving users more variety without adding complexity to the data model.
- **BFS** is the default solver because it guarantees the **shortest path** from entry to exit, while **DFS** is available for comparison.

---

## Reusable Code (`mazegen`)

The entire maze generation, solving, ASCII rendering, and file-export logic is isolated in `mazegen.py`, with **zero dependency** on the MLX interface or the config parser. It is packaged with `pyproject.toml` so it can be built and installed as a standalone wheel:

```bash
make build
pip install mazegen-1.0.0-py3-none-any.whl
```

### Usage Example
```python
from mazegen import MazeGenerator, output_maze

gen = MazeGenerator(
    width=20,
    height=15,
    seed=42,
    is_perfect=True,
    creation="dfs",
    search="bfs",
    entry=(0, 0),
    exitt=(19, 14),
)

maze = gen.gen_maze()       # maze[x][y] -> 4-bit wall mask (N=1, E=2, S=4, W=8)
path = gen.find_path()      # e.g. "EESSSW..." from entry to exit
steps = gen.steps           # ordered list of opened walls for animation

print(gen)                  # ASCII representation
output_maze(maze, (0, 0), (19, 14), path, "maze.txt")
```

---

## Interface & Advanced Features

The graphical interface lives in the `ui/` package and is built with **MiniLibX (MLX)**. It never generates mazes itself: it only consumes the grid, entry, exit, solution path, and step list returned by `MazeGenerator`.

### Architecture
| File | Role |
|---|---|
| `ui/main_interface.py` | `Interface` class: window lifecycle, MLX hooks, state machine (`menu`, `2d`, `3d`, `shop`), animation loop. |
| `ui/graphic_utils.py` | Shared drawing helpers: `put_pixel`, `draw_rect`, `draw_border`, `draw_text`, `draw_image`. |
| `ui/menu.py` | Main menu with 2D / 3D mode cards, hover border, coins button, and credits. |
| `ui/view_2D.py` | Top-down 2D map, also reused scaled down as the minimap inside the 3D view. |
| `ui/view_3D.py` | Tilted overhead view following a movable ball with wall collision detection and painter's-algorithm rendering. |
| `ui/view_shop.py` | Horizontally scrollable shop to buy and equip ball skins and path colours. |

### Controls
| Screen | Input | Action |
|---|---|---|
| Menu | Mouse hover / click | Highlight / open a mode card (`2D MODE` or `3D MODE`) |
| Menu | Click on *coins* | Open the shop |
| 2D / 3D | `W` `A` `S` `D` | Move the ball (hold to keep moving) |
| 2D / 3D | `P` | Show / hide the solution path |
| 2D / 3D | `R` | Generate a new maze (replayed with wall-opening animation) |
| 2D / 3D | `C` | Cycle through wall colours |
| Shop | `A` `D` / mouse wheel | Scroll cards horizontally |
| Shop | Click on a card | Buy (if enough coins) and equip skin / trail |
| Any | `M` | Return to the main menu |
| Any | `Esc` / window close | Quit and free all MLX resources |

### Coins & Shop
Reaching the exit in either the 2D or 3D view awards **50 coins** and resets the ball to the entry. Coins can be spent in the shop on ball skins (`ball_color`) and path trail colours (`trace_color`). All items are defined in a single list (`ITEMS` in `ui/view_shop.py`), and coins persist in memory for the current session.

---

## Team and Project Management

- **Roles:**
  - **niesteba:** Maze generation and solving (`mazegen.py`), configuration parsing and validation (`config_parser.py`), packaging (`pyproject.toml`), and project integration (`a_maze_ing.py`).
  - **gagranad:** Graphical interface (`ui/`), including the off-screen rendering utilities, main menu, 2D view, 3D tilted view with player collisions, animation replay, and coins/shop system.
- **Planning & Evolution:**
  - We started by agreeing on the shared data contract: a column-major grid `maze[x][y]` of 4-bit integers (`N=1, E=2, S=4, W=8`) plus the ordered `steps` list for animation.
  - This allowed both parts—core generation/parsing and the MLX interface—to be developed in parallel and integrated cleanly through `a_maze_ing.py`.
  - Later in the project, we added support for a second generation algorithm (`prim`), dead-end removal for non-perfect mazes (`PERFECT=False`), deterministic seeding, and the 3D view with an in-memory shop.
- **What Worked Well:**
  - Keeping `mazegen.py` completely decoupled from the UI made testing with `maze_analyzer.py` and packaging as a wheel straightforward.
  - Using Pydantic in `config_parser.py` gave us clean, readable validation errors with minimal boilerplate.
  - Using an off-screen `memoryview` image and row-by-row rectangle fills kept the MLX rendering responsive.
- **What Could Be Improved:**
  - Adding an automated unit test suite (e.g., with `pytest`) covering edge cases for config parsing, seed reproducibility, and both generation/search algorithms.
  - Persisting shop coins and unlocked skins across sessions.
  - Adding a more intuitive way to switch algorithms or toggle `PERFECT` directly from the UI.
- **Tools Used:**
  - **Git** for version control and collaboration.
  - **Pydantic** for configuration validation.
  - **MiniLibX (MLX)** for window management, input hooks, and pixel rendering.
  - **flake8** and **mypy** (including `--strict`) for linting and static type checking.
  - **build / setuptools** to package `mazegen`.
  - **pdb** for debugging and `maze_analyzer.py` for validating maze output files.

---

## Resources

- [Jamis Buck — Maze Generation Algorithms](https://weblog.jamisbuck.org/2011/2/7/maze-generation-algorithm-recap) (overview of DFS Recursive Backtracker and Prim's algorithm)
- [Wikipedia — Maze Generation Algorithm](https://en.wikipedia.org/wiki/Maze_generation_algorithm)
- [Pydantic Documentation](https://docs.pydantic.dev/)
- [Python `random` & `collections.deque` Documentation](https://docs.python.org/3/library/)
- [42 MiniLibX Documentation](https://harm-smits.github.io/42docs/libs/minilibx)

### Use of AI
AI assistance was used during the project for:
- Debugging specific logic issues (such as ensuring deterministic seed resets in `gen_maze()` and diagnosing `PERFECT` / dead-end removal behaviour with `maze_analyzer.py`).
- Reviewing code structure, edge cases, and drafting documentation such as this `README.md`.