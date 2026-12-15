from . import graphic_utils as utils

BG_2D = 0xFF1A1A2E
GREEN = 0xFF2A9D8F


def draw_test_2d(screen):
    utils.draw_rect(screen, 0, 0, screen.width, screen.height, BG_2D)
    utils.draw_rect(screen, 300, 200, 200, 200, GREEN)
