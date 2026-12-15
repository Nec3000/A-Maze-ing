from . import graphic_utils as utils

SKY_COLOR = 0xFF87CEEB
FLOOR_COLOR = 0xFF333333
WALL_COLOR = 0xFF3A6EA5


def draw_test_3d(screen):
    # Mitad superior (cielo) y mitad inferior (suelo)
    utils.draw_rect(screen, 0, 0, screen.width, screen.height // 2, SKY_COLOR)
    utils.draw_rect(screen, 0, screen.height // 2, screen.width, screen.height // 2, FLOOR_COLOR)
    # Pared central de prueba
    utils.draw_rect(screen, 250, 150, 300, 300, WALL_COLOR)
