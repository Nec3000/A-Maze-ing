from . import graphic_utils as utils

NORTH = 1
EAST = 2
SOUTH = 4
WEST = 8

# Colores
BG_COLOR = 0xFF555555
ENTRY_COLOR = 0xFF388E3C
EXIT_COLOR = 0xFF1976D2
PATTERN_42_COLOR = 0xFF7B1FA2

MARGIN = 40
STEPS = {"N": (0, -1), "E": (1, 0), "S": (0, 1), "W": (-1, 0)}


# Cuanto mide cada casilla y donde empieza el laberinto dentro de "area"
def get_grid(screen, area):
    ax, ay, aw, ah = area
    cols = len(screen.grid)
    rows = len(screen.grid[0])
    cell = max(2, min(aw // cols, ah // rows))
    ox = ax + (aw - cols * cell) // 2
    oy = ay + (ah - rows * cell) // 2
    return cell, ox, oy


# Pintar cada pared
def draw_walls(screen, px, py, cell, value, t):
    h = t // 2
    if value & NORTH:
        utils.draw_rect(screen, px - h, py - h, cell + t, t, screen.wall_color)
    if value & EAST:
        utils.draw_rect(screen, px + cell - h, py - h, t, cell + t,
                        screen.wall_color)
    if value & SOUTH:
        utils.draw_rect(screen, px - h, py + cell - h, cell + t, t,
                        screen.wall_color)
    if value & WEST:
        utils.draw_rect(screen, px - h, py - h, t, cell + t, screen.wall_color)


# Cuadrado centrado en una casilla (entrada, salida, camino, bola)
def draw_limit(screen, pos, color, cell, ox, oy):
    x, y = pos
    pad = cell // 4
    utils.draw_rect(screen, int(ox + x * cell) + pad, int(oy + y * cell) + pad,
                    cell - 2 * pad, cell - 2 * pad, color)


# Convierte "EESN..." en la lista de casillas por las que pasa
def path_cells(screen):
    x, y = screen.entry
    cells = []
    for letter in screen.path:
        dx, dy = STEPS[letter]
        x += dx
        y += dy
        cells.append((x, y))
    return cells


# Lee screen.grid[x][y]. Sin area -> pantalla entera; con area -> minimapa
def draw_2d(screen, area=None):
    full = (0, 0, screen.width, screen.height)
    utils.draw_rect(screen, *(area or full), BG_COLOR)
    area = area or (MARGIN, MARGIN, screen.width - 2 * MARGIN,
                    screen.height - 2 * MARGIN)
    cell, ox, oy = get_grid(screen, area)
    t = max(1, cell // 10)

    for x in range(len(screen.grid)):
        for y in range(len(screen.grid[0])):
            px = ox + x * cell
            py = oy + y * cell
            value = screen.grid[x][y]
            if value == 0xF and not screen.steps:
                utils.draw_rect(screen, px, py, cell, cell, PATTERN_42_COLOR)
            draw_walls(screen, px, py, cell, value, t)

    if screen.show_path and not screen.steps:  # Camino al acabar la animación
        for pos in path_cells(screen):
            draw_limit(screen, pos, screen.trace_color, cell, ox, oy)
    draw_limit(screen, screen.entry, ENTRY_COLOR, cell, ox, oy)
    draw_limit(screen, screen.exit, EXIT_COLOR, cell, ox, oy)
    x, y = screen.player  # La bola (aquí y en el minimapa del 3D)
    draw_limit(screen, (x - 0.5, y - 0.5), screen.ball_color, cell, ox, oy)
    return cell, ox, oy
