*This project has been created as part of the 42 curriculum by niesteba, gagranad*

## Description
## Instructions
## Resources
## Interface

The graphical interface is built with the **MiniLibX (MLX)** Python wrapper and lives in the `ui/` package. It never generates anything by itself: it only **reads** the data produced by `MazeGenerator` (grid, entry, exit and shortest path) and draws it.

### Architecture

| File | Role |
|---|---|
| `main_interface.py` | `Interface` class: opens the window, registers the MLX hooks, stores the state and decides which screen to draw. |
| `graphic_utils.py` | Drawing tools shared by every screen: `put_pixel`, `draw_rect`, `draw_border`, `draw_text`, `draw_image`. |
| `menu.py` | Main menu: two mode cards (2D / 3D), hover border, coins button and credits. |
| `view_2D.py` | Full top-down map. Also reused, scaled down, as the minimap of the 3D view. |
| `view_3D.py` | Tilted overhead view that follows a ball the player moves through the maze. |
| `view_shop.py` | Horizontal, scrollable shop to buy and equip ball skins and path colours. |

Every view receives the `Interface` object as its first parameter (`screen`) and only reads its attributes, so no view imports another one and there are no circular imports.

### How it works

- **Off-screen image** — each frame is drawn into an MLX image (a `memoryview` of raw BGRA bytes) and sent to the window in a single `mlx_put_image_to_window` call. Pixel `(x, y)` starts at byte `y * line_len + x * 4`.
- **Fast rectangles** — `draw_rect` clips the rectangle to the window once and copies a whole row of bytes per line instead of writing pixel by pixel.
- **Layers** — `render()` always draws in the same order: image, then PNG card pictures, then text (`mlx_string_put` writes on the window, so it must come last).
- **State machine** — `self.mode` is `"menu"`, `"2d"`, `"3d"` or `"shop"`. Hooks change the state and call `render()`; nothing is redrawn when nothing changes.
- **Walls** — each cell is a 4-bit value (`N=1`, `E=2`, `S=4`, `W=8`). A wall is drawn centred on the line between two cells, so shared walls overlap exactly.
- **3D view** — the camera follows the ball (`to_screen`). Walls are drawn as a dark front face plus a light top, from the back rows to the front ones (painter's algorithm), so closer walls hide what is behind them.
- **Collisions** — before moving, `blocked()` checks the wall bit of the current cell in the direction of the movement, keeping a margin equal to the ball radius.
- **"42" pattern** — fully closed cells (`0xF`) are painted with their own colour in every view.

### Controls

| Screen | Input | Action |
|---|---|---|
| Menu | Mouse hover / click | Highlight / open a mode card |
| Menu | Click on *coins* | Open the shop |
| 2D / 3D | `P` | Show / hide the shortest path |
| 2D / 3D | `R` | Generate a new maze (with animation) |
| 2D / 3D | `C` | Change the wall colour |
| 2D / 3D | `W` `A` `S` `D` | Move the ball (hold to keep moving) |
| Shop | `A` `D` / mouse wheel | Scroll the cards |
| Shop | Click on a card | Buy (if you have enough coins) and equip |
| Any | `M` | Back to the menu |
| Any | `Esc` / window cross | Quit and free every MLX resource |

### Coins and shop

Reaching the exit with the ball (2D or 3D view) gives **50 coins** and sends the ball back to the entry. Coins can be spent in the shop on ball skins (`ball_color`) or path colours (`trace_color`, used in the 2D view, the 3D floor and the minimap).

All items are declared in a single list, so adding one is a single line:

```python
ITEMS = [("Ruby", "ball", 0xFFE63946, 50), ...]   # (name, kind, colour, price)
```

Coins only live in memory: they are reset when the program closes.

### Run the interface

```bash
pip install mlx-2.2/mlx-2.2-py3-none-any.whl
python3 -m ui.main_interface     # from the repository root
```

The MLX build shipped with the project targets Linux (X11). Always run it from the repository root so the `ui` package and its `assets/` folder are found.
