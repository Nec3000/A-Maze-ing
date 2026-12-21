import math
from . import graphic_utils as utils
from . import view_2D

NORTH, EAST, SOUTH, WEST = 1, 2, 4, 8
FLOOR, TOP, SIDE = 0xFF2B2B3A, 0xFF9FB4D9, 0xFF3A4E7A
ENTRY_COLOR, EXIT_COLOR, SHADOW = 0xFF388E3C, 0xFFE94560, 0xFF15151F

CELL = 80       # Píxeles que mide una casilla en pantalla
TILT = 0.7      # Aplastado vertical: < 1 = cámara inclinada
WALL_H = 28     # Altura de las paredes en píxeles
THICK = 8       # Grosor de las paredes
STEP = 0.12     # Lo que avanza la bola por cada pulsación
RADIUS = 0.25   # Radio de la bola en casillas (también margen de choque)
MOVES = {119: (0, -1), 97: (-1, 0), 115: (0, 1), 100: (1, 0)}   # W A S D


def blocked(grid, x, y, dx, dy):
    """True si moverse (dx, dy) atraviesa una pared de la casilla actual."""
    nx = x + dx + math.copysign(RADIUS, dx) if dx else x
    ny = y + dy + math.copysign(RADIUS, dy) if dy else y
    if math.floor(nx) == int(x) and math.floor(ny) == int(y):
        return False
    bit = (EAST if dx > 0 else WEST) if dx else (SOUTH if dy > 0 else NORTH)
    return bool(grid[int(x)][int(y)] & bit)


def move(screen, key):
    """Mueve la bola; al llegar a la salida, +50 monedas y vuelta al inicio."""
    x, y = screen.player
    dx, dy = MOVES[key][0] * STEP, MOVES[key][1] * STEP
    if not blocked(screen.grid, x, y, dx, dy):
        screen.player = [x + dx, y + dy]
    if (int(screen.player[0]), int(screen.player[1])) == screen.exit:
        screen.coins += 50
        screen.player = [screen.entry[0] + 0.5, screen.entry[1] + 0.5]


def to_screen(screen, wx, wy):
    """Casilla del mundo -> píxel. La cámara sigue a la bola."""
    return (int((wx - screen.player[0]) * CELL + screen.width // 2),
            int((wy - screen.player[1]) * CELL * TILT + screen.height // 2))


def disc(screen, cx, cy, r, color, squash=1.0):
    """Círculo relleno (o elipse si squash < 1), fila a fila."""
    for dy in range(-int(r * squash), int(r * squash) + 1):
        half = int(math.sqrt(max(0, r * r - (dy / squash) ** 2)))
        utils.draw_rect(screen, cx - half, cy + dy, 2 * half + 1, 1, color)


def draw_ball(screen, cx, cy, r, color):
    """Bola con brillo: el color mezclado con blanco, arriba a la izquierda."""
    disc(screen, cx, cy, r, color)
    shine = ((color & 0xFEFEFE) >> 1) + 0xFF7F7F7F
    disc(screen, cx - r // 3, cy - r // 3, r // 3, shine)


def wall(screen, x0, y0, x1, y1):
    """Pared en relieve: cara frontal oscura y tapa clara WALL_H más arriba."""
    utils.draw_rect(screen, x0, y0 - WALL_H, x1 - x0, y1 - y0 + WALL_H, SIDE)
    utils.draw_rect(screen, x0, y0 - WALL_H, x1 - x0, y1 - y0, TOP)


def draw_3d(screen):
    """Suelo, casillas especiales, paredes de atrás hacia delante y la bola."""
    grid, (px, py) = screen.grid, screen.player
    cols, rows = len(grid), len(grid[0])
    utils.draw_rect(screen, 0, 0, screen.width, screen.height, FLOOR)
    tiles = [(c, screen.trace_color, 6) for c in view_2D.path_cells(screen)
             if screen.show_path and not screen.steps]
    tiles += [((x, y), view_2D.PATTERN_42_COLOR, 0) for x in range(cols)
              for y in range(rows) if grid[x][y] == 0xF and not screen.steps]
    for (x, y), color, pad in tiles + [(screen.entry, ENTRY_COLOR, 0),
                                       (screen.exit, EXIT_COLOR, 0)]:
        x0, y0 = to_screen(screen, x, y)
        x1, y1 = to_screen(screen, x + 1, y + 1)
        utils.draw_rect(screen, x0 + pad * 3, y0 + pad * 2,
                        x1 - x0 - pad * 6, y1 - y0 - pad * 4, color)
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
    minimap = (screen.width - 190, 10, 180, 135)   # arriba a la derecha
    cell, ox, oy = view_2D.draw_2d(screen, minimap)
    view_2D.draw_limit(screen, (px - 0.5, py - 0.5), screen.ball_color,
                       cell, ox, oy)
