from . import graphic_utils as utils

NORTH = 1
EAST = 2
SOUTH = 3
WEST = 8

# Colores
BG_COLOR = 0xFF555555
WALL_COLOR = 0xFFFFA500
ENTRY_COLOR = 0xFF388E3C
EXIT_COLOR = 0xFF1976D2
PATH_COLOR = 0xFF7B1FA2

MARGIN = 40

# Cuanto mide cada casila
def get_grid(screen):
    rows = len(screen.grid)
    cols = len(screen.grid[0])
    cell = min((screen.width - 2 * MARGIN) // cols,
            (screen.height - 2 * MARGIN) // rows)

    ox = (screen.width - cols * cell) // 2
    oy = (screen.height - rows * cell) // 2
    return cell, ox, oy

# Pintar cada pared
def draw_walls(screen, px, py, cell, value, t):
    h = t // 2
    if value & NORTH:
        utils.draw_rect(screen, px - h, py - h, cell + t, t, WALL_COLOR)
    if value & EAST:
        utils.draw_rect(screen, px -h, py + cell, cell + t, t, WALL_COLOR)
    if value & SOUTH:
        utils.draw_rect(screen, px - h, py - h, t, cell + t, WALL_COLOR)
    if value & WEST:
        utils.draw_rect(screen, px + cell - h, py - h, t, cell + t, t, WALL_COLOR)


# Pintar cuadrado entrada y salida
def draw_limit(screen, pos, color):
    cell, ox, oy = get_grid(screen)
    x, y = pos 
    pad = cell // 4
    utils.draw_rect(screen,ox + x * cell + pad, oy + y * cell + pad,
                    cell - 2 * pad, cell - 2 * pad, color)


# Lee screen.grid[x][y]
def draw_2d(screen):
    utils.draw_rect(screen, 0, 0, screen.width, screen.height, BG_COLOR)
    cell, ox, oy = get_grid(screen)
    t = max(2, cell // 10)

    for y in range(len(screen.grid)):
        for x in range(len(screen.grid[0])):
            px = ox + x * cell
            py = oy + y * cell
            value = screen.grid[x][y]
            if value == 0xF:
                utils.draw_rect(screen, px, py, cell, cell, PATH_COLOR)
            draw_walls(screen, px, py, cell, value, t)

    draw_limit(screen, screen.entry, ENTRY_COLOR)
    draw_limit(screen, screen.exit_pos, EXIT_COLOR)