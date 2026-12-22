"""Tilted overhead view that follows a ball the player moves (WASD)."""
import math
from typing import TYPE_CHECKING

from . import graphic_utils as utils
from . import view_2D

if TYPE_CHECKING:
    from .main_interface import Interface

Grid = list[list[int]]

NORTH, EAST, SOUTH, WEST = 1, 2, 4, 8
FLOOR = 0xFF2B2B3A
ENTRY_COLOR, EXIT_COLOR, SHADOW = 0xFF388E3C, 0xFFE94560, 0xFF15151F
CELL = 80       # Pixels of one cell on screen
TILT = 0.7      # Vertical squash: < 1 makes the camera look tilted
WALL_H = 28     # Wall height in pixels
THICK = 8       # Wall thickness in pixels
STEP = 0.12     # Distance (in cells) the ball moves per key event
RADIUS = 0.25   # Ball radius in cells, also the collision margin
MOVES = {119: (0, -1), 97: (-1, 0), 115: (0, 1), 100: (1, 0)}   # W A S D
REWARD = 50     # Coins for reaching the exit


def blocked(grid: Grid, x: float, y: float, dx: float, dy: float) -> bool:
    """Return True if moving the ball by (dx, dy) goes through a wall."""
    nx = x + dx + math.copysign(RADIUS, dx) if dx else x
    ny = y + dy + math.copysign(RADIUS, dy) if dy else y
    if math.floor(nx) == int(x) and math.floor(ny) == int(y):
        return False
    bit = (EAST if dx > 0 else WEST) if dx else (SOUTH if dy > 0 else NORTH)
    return bool(grid[int(x)][int(y)] & bit)


def move(screen: "Interface", key: int) -> None:
    """Move the ball; on the exit cell, give coins and go back to the entry."""
    x, y = screen.player
    dx, dy = MOVES[key][0] * STEP, MOVES[key][1] * STEP
    if not blocked(screen.grid, x, y, dx, dy):
        screen.player = [x + dx, y + dy]
    if (int(screen.player[0]), int(screen.player[1])) == screen.exit:
        screen.coins += REWARD
        screen.player = [screen.entry[0] + 0.5, screen.entry[1] + 0.5]


def to_screen(screen: "Interface", wx: float, wy: float) -> tuple[int, int]:
    """Convert a maze position into a pixel; the camera follows the ball."""
    return (int((wx - screen.player[0]) * CELL + screen.width // 2),
            int((wy - screen.player[1]) * CELL * TILT + screen.height // 2))


def disc(screen: "Interface", cx: int, cy: int, r: int, color: int,
         squash: float = 1.0) -> None:
    """Fill a circle (an ellipse when squash < 1) row by row."""
    for dy in range(-int(r * squash), int(r * squash) + 1):
        half = int(math.sqrt(max(0.0, r * r - (dy / squash) ** 2)))
        utils.draw_rect(screen, cx - half, cy + dy, 2 * half + 1, 1, color)


def draw_ball(screen: "Interface", cx: int, cy: int, r: int,
              color: int) -> None:
    """Draw a ball with a light spot (its colour mixed with white)."""
    disc(screen, cx, cy, r, color)
    shine = ((color & 0xFEFEFE) >> 1) + 0xFF7F7F7F
    disc(screen, cx - r // 3, cy - r // 3, r // 3, shine)


def wall(screen: "Interface", x0: int, y0: int, x1: int, y1: int) -> None:
    """Draw a raised wall: dark front face and light top WALL_H higher."""
    side = ((screen.wall_color & 0xFEFEFE) >> 1) | 0xFF000000
    utils.draw_rect(screen, x0, y0 - WALL_H, x1 - x0, y1 - y0 + WALL_H, side)
    utils.draw_rect(screen, x0, y0 - WALL_H, x1 - x0, y1 - y0,
                    screen.wall_color)


def draw_tiles(screen: "Interface") -> None:
    """Draw the floor tiles: path, "42", entry and exit."""
    done = not screen.steps
    tiles = [(c, screen.trace_color, 6) for c in view_2D.path_cells(screen)
             if screen.show_path and done]
    tiles += [((x, y), view_2D.PATTERN_42_COLOR, 0)
              for x, column in enumerate(screen.grid)
              for y, value in enumerate(column) if value == 0xF and done]
    tiles += [(screen.entry, ENTRY_COLOR, 0), (screen.exit, EXIT_COLOR, 0)]
    for (x, y), color, pad in tiles:
        x0, y0 = to_screen(screen, x, y)
        x1, y1 = to_screen(screen, x + 1, y + 1)
        utils.draw_rect(screen, x0 + pad * 3, y0 + pad * 2,
                        x1 - x0 - pad * 6, y1 - y0 - pad * 4, color)


def draw_3d(screen: "Interface") -> None:
    """Draw the visible walls from back to front, the ball and the minimap."""
    grid, (px, py) = screen.grid, screen.player
    cols, rows = len(grid), len(grid[0])
    utils.draw_rect(screen, 0, 0, screen.width, screen.height, FLOOR)
    draw_tiles(screen)
    seen_x = screen.width // (2 * CELL) + 2
    seen_y = int(screen.height / (2 * CELL * TILT)) + 3
    h, v = THICK // 2, int(THICK * TILT) // 2
    for y in range(max(0, int(py) - seen_y), min(rows, int(py) + seen_y) + 1):
        for x in range(max(0, int(px) - seen_x),
                       min(cols, int(px) + seen_x) + 1):
            x0, y0 = to_screen(screen, x, y)
            x1, y1 = to_screen(screen, x + 1, y + 1)
            if x < cols and (y == rows or grid[x][y] & NORTH):
                wall(screen, x0 - h, y0 - v, x1 + h, y0 + v)
            if y < rows and (x == cols or grid[x][y] & WEST):
                wall(screen, x0 - h, y0 - v, x0 + h, y1 + v)
        if y == int(py):
            bx, by = to_screen(screen, px, py)
            r = int(RADIUS * CELL)
            disc(screen, bx, by, r, SHADOW, TILT)
            draw_ball(screen, bx, by - r, r, screen.ball_color)
    view_2D.draw_2d(screen, (screen.width - 190, 10, 180, 135))
