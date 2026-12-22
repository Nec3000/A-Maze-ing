"""Main menu: two mode cards, coins button and credits."""
from typing import TYPE_CHECKING

from . import graphic_utils as utils

if TYPE_CHECKING:
    from .main_interface import Interface

Rect = tuple[int, int, int, int]

WHITE = 0xFFFFFFFF
BLACK = 0xFF000000
CARD_COLOR = 0xFF16213E
BORDER_COLOR = 0xFFFF00FF
COIN_COLOR = 0xFFFFD000
GREEN_NIESTEBA = 0xFF2A9D8F
BLUE_GAGRANAD = 0xFF3A6EA5
CHAR_WIDTH = 10   # Approximate width of one mlx_string_put character
MARGIN = 60       # Space between the window border and the cards
GAP = 40          # Space between the two cards


def get_cards(screen: "Interface") -> list[Rect]:
    """Return the (x, y, w, h) of the 2D and 3D cards, centred."""
    card_w = (screen.width - 2 * MARGIN - GAP) // 2
    card_h = screen.height // 2
    card_y = (screen.height - card_h) // 2
    return [(MARGIN, card_y, card_w, card_h),
            (MARGIN + card_w + GAP, card_y, card_w, card_h)]


def coins_button(screen: "Interface") -> tuple[Rect, str]:
    """Return the clickable rectangle (top right) and text of the coins."""
    text = f"{screen.coins} coins"
    w = len(text) * CHAR_WIDTH + 20
    return (screen.width - w - 15, 8, w, 26), text


def draw_menu(screen: "Interface") -> None:
    """Draw the background, the cards, the hover border and the coins box."""
    utils.draw_rect(screen, 0, 0, screen.width, screen.height, WHITE)
    for i, (x, y, w, h) in enumerate(get_cards(screen)):
        utils.draw_rect(screen, x, y, w, h, CARD_COLOR)
        if screen.hovered_card == i:
            utils.draw_border(screen, x, y, w, h, 6, BORDER_COLOR)
    utils.draw_rect(screen, *coins_button(screen)[0], COIN_COLOR)


def draw_menu_over(screen: "Interface") -> None:
    """Draw what goes on top of the image: card pictures and every text."""
    cards = get_cards(screen)
    for (x, y, _, _), img in zip(cards, screen.card_images):
        if img is not None:
            utils.draw_image(screen, img, x, y)
    utils.draw_text(screen, 10, 10, "Choose the Mode:", BLACK)
    (x, y, _, _), text = coins_button(screen)
    utils.draw_text(screen, x + 10, y + 5, text, BLACK)
    for (x, y, w, _), label in zip(cards, ("2D MODE", "3D MODE")):
        utils.draw_text(screen, x + (w - len(label) * CHAR_WIDTH) // 2,
                        y - 25, label, BLACK)
    x, y = 20, screen.height - 30
    for text, color in (("Made by:", BLACK), ("niesteba", GREEN_NIESTEBA),
                        ("&", BLACK), ("gagranad", BLUE_GAGRANAD)):
        utils.draw_text(screen, x, y, text, color)
        x += (len(text) + 1) * CHAR_WIDTH
