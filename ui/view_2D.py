"""Top-down 2D view of the maze, also reused as the minimap of the 3D view."""
from typing import TYPE_CHECKING, Optional

from . import graphic_utils as utils

if TYPE_CHECKING:
    from .main_interface import Interface

Rect = tuple[int, int, int, int]
Layout = tuple[int, int, int]   # cell size, x and y of the maze origin

NORTH, EAST, SOUTH, WEST = 1, 2, 4, 8
BG_COLOR = 0xFF555555
ENTRY_COLOR = 0xFF388E3C
EXIT_COLOR = 0xFF1976D2
PATTERN_42_COLOR = 0xFF7B1FA2
MARGIN = 40
STEPS = {"N": (0, -1), "E": (1, 0), "S": (0, 1), "W": (-1, 0)}


def get_grid(screen: "Interface", area: Rect) -> Layout:
    """Biggest square cell that fits in ``area``, and the centred origin."""
    ax, ay, aw, ah = area
    cols, rows = len(screen.grid), len(screen.grid[0])
    cell = max(2, min(aw // cols, ah // rows))
    return (cell, ax + (aw - cols * cell) // 2, ay + (ah - rows * cell) // 2)


def draw_walls(screen: "Interface", px: int, py: int, cell: int, value: int,
               t: int) -> None:
    """Draw the closed walls of one cell, centred on the cell borders."""
    h, c = t // 2, screen.wall_color
    if value & NORTH:
        utils.draw_rect(screen, px - h, py - h, cell + t, t, c)
    if value & EAST:
        utils.draw_rect(screen, px + cell - h, py - h, t, cell + t, c)
    if value & SOUTH:
        utils.draw_rect(screen, px - h, py + cell - h, cell + t, t, c)
    if value & WEST:
        utils.draw_rect(screen, px - h, py - h, t, cell + t, c)


def draw_limit(screen: "Interface", pos: tuple[float, float], color: int,
               layout: Layout) -> None:
    """Draw a square centred in a cell (entry, exit, path or ball)."""
    cell, ox, oy = layout
    pad = cell // 4
    utils.draw_rect(screen, int(ox + pos[0] * cell) + pad,
                    int(oy + pos[1] * cell) + pad,
                    cell - 2 * pad, cell - 2 * pad, color)


def path_cells(screen: "Interface") -> list[tuple[int, int]]:
    """Turn the path letters ("EESN...") into the cells they go through."""
    x, y = screen.entry
    cells = []
    for letter in screen.path:
        dx, dy = STEPS[letter]
        x, y = x + dx, y + dy
        cells.append((x, y))
    return cells


def draw_2d(screen: "Interface", area: Optional[Rect] = None) -> None:
    """Draw the maze in ``area`` (whole window when None, else a minimap)."""
    bx, by, bw, bh = area or (0, 0, screen.width, screen.height)
    utils.draw_rect(screen, bx, by, bw, bh, BG_COLOR)
    area = area or (MARGIN, MARGIN, screen.width - 2 * MARGIN,
                    screen.height - 2 * MARGIN)
    layout = get_grid(screen, area)
    cell, ox, oy = layout
    t = max(1, cell // 10)
    done = not screen.steps   # No path or "42" while the maze is animated
    for x, column in enumerate(screen.grid):
        for y, value in enumerate(column):
            px, py = ox + x * cell, oy + y * cell
            if value == 0xF and done:
                utils.draw_rect(screen, px, py, cell, cell, PATTERN_42_COLOR)
            draw_walls(screen, px, py, cell, value, t)
    if screen.show_path and done:
        for pos in path_cells(screen):
            draw_limit(screen, pos, screen.trace_color, layout)
    draw_limit(screen, screen.entry, ENTRY_COLOR, layout)
    draw_limit(screen, screen.exit, EXIT_COLOR, layout)
    ball_x, ball_y = screen.player
    draw_limit(screen, (ball_x - 0.5, ball_y - 0.5), screen.ball_color, layout)
