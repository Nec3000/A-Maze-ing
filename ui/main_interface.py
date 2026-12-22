"""MLX window of A-Maze-ing: state, input hooks and rendering."""
import os
import time
from typing import Any, Callable, Optional

from mlx import Mlx

from . import graphic_utils as utils
from . import menu, view_2D, view_3D, view_shop

Grid = list[list[int]]
Step = tuple[tuple[int, int], tuple[int, int], int]
Regen = Callable[[], tuple[Grid, str, list[Step]]]

ASSETS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                          "assets")
KEY_A, KEY_D, KEY_M, KEY_P, KEY_R, KEY_C = 97, 100, 109, 112, 114, 99
KEY_ESC = 65307
WALL_COLORS = [0xFFFFA500, 0xFF9FB4D9, 0xFF2EC4B6, 0xFFE63946, 0xFFFFFFFF]
WHITE = 0xFFFFFFFF
ANIM_FRAMES = 30   # The generation animation lasts about this many frames
HELP = "WASD move | P path | R new | C colour | M menu"


def inside(x: int, y: int, rect: tuple[int, int, int, int]) -> bool:
    """Return True if the point (x, y) is inside the rectangle."""
    rx, ry, rw, rh = rect
    return rx <= x < rx + rw and ry <= y < ry + rh


class Interface:
    """Window with the menu, the 2D and 3D views and the shop.

    It never generates a maze itself: it receives one, plus an optional
    ``regen`` function that returns a new (grid, path, steps) when R is
    pressed. ``grid[x][y]`` holds the 4 wall bits (N=1, E=2, S=4, W=8).
    """

    def __init__(self, width: int, height: int, grid: Grid,
                 entry: tuple[int, int], exit_pos: tuple[int, int],
                 path: str = "", steps: Optional[list[Step]] = None,
                 regen: Optional[Regen] = None) -> None:
        """Store the state, open the window and load the card pictures."""
        self.width, self.height = width, height
        self.entry, self.exit = entry, exit_pos
        self.regen = regen
        self.grid: Grid = grid
        self.path = path
        self.steps: list[Step] = []
        self.anim_speed = 1
        self.player = [entry[0] + 0.5, entry[1] + 0.5]
        self.load_maze(grid, path, steps or [])
        self.mode = "menu"            # "menu", "2d", "3d" or "shop"
        self.dirty = True             # Something changed: redraw next frame
        self.hovered_card: Optional[int] = None
        self.show_path = True
        self.wall_color = WALL_COLORS[0]
        self.coins = 0
        self.owned = {0, 4}           # Indexes of view_shop.ITEMS bought
        self.ball_color = view_shop.ITEMS[0][2]
        self.trace_color = view_shop.ITEMS[4][2]
        self.shop_scroll = 0

        self.app = Mlx()
        self.mlx_ptr = self.app.mlx_init()
        self.window = self.app.mlx_new_window(self.mlx_ptr, width, height,
                                              "A-Maze-ing")
        self.image = self.app.mlx_new_image(self.mlx_ptr, width, height)
        self.data, _, self.line_len, _ = self.app.mlx_get_data_addr(
            self.image)
        self.card_images: list[Any] = []
        for name in ("lab_2d.png", "lab_3d.png"):
            path_png = os.path.join(ASSETS_DIR, name)
            img, _, _ = self.app.mlx_png_file_to_image(self.mlx_ptr, path_png)
            if img is None:
                print(f"Warning: cannot load {path_png}")
            self.card_images.append(img)

    def load_maze(self, grid: Grid, path: str, steps: list[Step]) -> None:
        """Show a new maze; with steps, start closed and open it wall by wall.

        ``grid`` must be a fresh table: the animation rebuilds it from
        ``steps`` on a copy where every wall is closed.
        """
        self.path = path
        self.steps = list(steps)
        self.anim_speed = max(1, len(self.steps) // ANIM_FRAMES)
        self.grid = [[0xF] * len(grid[0]) for _ in grid] if steps else grid
        self.player = [self.entry[0] + 0.5, self.entry[1] + 0.5]
        self.dirty = True

    def close_window(self, param: Any) -> int:
        """Window cross: stop the MLX loop."""
        self.app.mlx_loop_exit(self.mlx_ptr)
        return 0

    def key_released(self, key: int, param: Any) -> int:
        """One-shot keys: Esc, M (menu), P (path), C (colour), R (new)."""
        if key == KEY_ESC:
            self.app.mlx_loop_exit(self.mlx_ptr)
        elif key == KEY_M:
            self.mode = "menu"
        elif key == KEY_P:
            self.show_path = not self.show_path
        elif key == KEY_C:
            i = WALL_COLORS.index(self.wall_color) + 1
            self.wall_color = WALL_COLORS[i % len(WALL_COLORS)]
        elif key == KEY_R and self.regen:
            self.load_maze(*self.regen())
        self.dirty = True
        return 0

    def key_down(self, key: int, param: Any) -> int:
        """Held keys (they repeat): move the ball or scroll the shop."""
        if self.mode in ("2d", "3d") and key in view_3D.MOVES:
            view_3D.move(self, key)
        elif self.mode == "shop" and key in (KEY_A, KEY_D):
            step = view_shop.SCROLL_STEP
            view_shop.scroll(self, step if key == KEY_D else -step)
        self.dirty = True
        return 0

    def mouse_click(self, button: int, x: int, y: int, param: Any) -> int:
        """Menu: open a card or the shop. Shop: buy/equip or wheel-scroll."""
        if self.mode == "menu" and button == 1:
            for rect, mode in zip(menu.get_cards(self), ("2d", "3d")):
                if inside(x, y, rect):
                    self.mode = mode
            if inside(x, y, menu.coins_button(self)[0]):
                self.mode = "shop"
        elif self.mode == "shop":
            if button == 1:
                view_shop.click(self, x, y)
            elif button in (4, 5):
                step = view_shop.SCROLL_STEP
                view_shop.scroll(self, step if button == 5 else -step)
        self.dirty = True
        return 0

    def mouse_move(self, x: int, y: int, param: Any) -> int:
        """Highlight the card under the mouse (redraw only if it changes)."""
        if self.mode == "menu":
            hover = next((i for i, rect in enumerate(menu.get_cards(self))
                          if inside(x, y, rect)), None)
            if hover != self.hovered_card:
                self.hovered_card = hover
                self.dirty = True
        return 0

    def update(self, param: Any) -> int:
        """Loop hook: advance the animation and redraw only when needed.

        Hooks just set ``dirty``; drawing here once per loop turn means many
        queued events (held keys) cost a single redraw.
        """
        if self.steps and self.mode in ("2d", "3d"):
            batch = self.steps[:self.anim_speed]
            self.steps = self.steps[self.anim_speed:]
            for (x, y), (nx, ny), b in batch:
                self.grid[x][y] &= ~(1 << b)
                self.grid[nx][ny] &= ~(1 << ((b + 2) % 4))
            self.dirty = True
        if self.dirty:
            self.dirty = False
            self.render()
        else:
            time.sleep(0.005)   # Nothing to do: do not burn the CPU
        return 0

    def render(self) -> None:
        """Draw the current screen: image first, then what goes on top."""
        draw = {"menu": menu.draw_menu, "2d": view_2D.draw_2d,
                "3d": view_3D.draw_3d, "shop": view_shop.draw_shop}
        draw[self.mode](self)
        self.app.mlx_put_image_to_window(self.mlx_ptr, self.window,
                                         self.image, 0, 0)
        if self.mode == "menu":
            menu.draw_menu_over(self)
        elif self.mode == "shop":
            view_shop.draw_shop_text(self)
        elif self.mode == "2d":
            utils.draw_text(self, 20, 12, HELP, WHITE)
        else:
            utils.draw_text(self, 20, 12, f"{self.coins} coins", WHITE)
            utils.draw_text(self, 20, self.height - 30, HELP, WHITE)

    def run_interface(self) -> None:
        """Register the hooks, run the MLX loop and free everything after."""
        self.app.mlx_hook(self.window, 33, 0, self.close_window, None)
        self.app.mlx_key_hook(self.window, self.key_released, None)
        self.app.mlx_hook(self.window, 2, 1 << 0, self.key_down, None)
        self.app.mlx_mouse_hook(self.window, self.mouse_click, None)
        self.app.mlx_hook(self.window, 6, 1 << 6, self.mouse_move, None)
        self.app.mlx_loop_hook(self.mlx_ptr, self.update, None)
        self.render()
        self.app.mlx_loop(self.mlx_ptr)
        self.app.mlx_destroy_image(self.mlx_ptr, self.image)
        for img in self.card_images:
            if img is not None:
                self.app.mlx_destroy_image(self.mlx_ptr, img)
        self.app.mlx_destroy_window(self.mlx_ptr, self.window)
        self.app.mlx_release(self.mlx_ptr)
