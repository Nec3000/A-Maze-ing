"""Scrollable shop to buy and equip ball skins and path colours."""
from typing import TYPE_CHECKING

from . import graphic_utils as utils
from . import view_3D

if TYPE_CHECKING:
    from .main_interface import Interface

Rect = tuple[int, int, int, int]

WHITE, BG, CARD, GOLD = 0xFFFFFFFF, 0xFF16213E, 0xFF1F2B4D, 0xFFFFD000
CARD_W, CARD_H, GAP = 200, 300, 30
SCROLL_STEP = 115
# (name, kind, colour, price): "ball" = ball colour, "trace" = path colour
ITEMS = [("Classic", "ball", 0xFFFFD000, 0), ("Ruby", "ball", 0xFFE63946, 50),
         ("Mint", "ball", 0xFF2EC4B6, 50), ("Galaxy", "ball", 0xFF9D4EDD, 100),
         ("Cyan trail", "trace", 0xFF00B4D8, 0),
         ("Lime trail", "trace", 0xFF9EF01A, 50),
         ("Gold trail", "trace", 0xFFFFB703, 100)]


def get_cards(screen: "Interface") -> list[Rect]:
    """Return the rectangle of every card, shifted by the scroll."""
    y = (screen.height - CARD_H) // 2
    return [(40 + i * (CARD_W + GAP) - screen.shop_scroll, y, CARD_W, CARD_H)
            for i in range(len(ITEMS))]


def scroll(screen: "Interface", amount: int) -> None:
    """Scroll without going past the first or the last card."""
    end = 80 + len(ITEMS) * (CARD_W + GAP) - GAP - screen.width
    screen.shop_scroll = max(0, min(end, screen.shop_scroll + amount))


def equipped(screen: "Interface", kind: str, color: int) -> bool:
    """Return True if this colour is the one in use for its kind."""
    return bool(getattr(screen, kind + "_color") == color)


def draw_shop(screen: "Interface") -> None:
    """Draw the cards: gold border if equipped, then a ball or a stripe."""
    utils.draw_rect(screen, 0, 0, screen.width, screen.height, BG)
    for (x, y, w, h), (_, kind, color, _) in zip(get_cards(screen), ITEMS):
        utils.draw_rect(screen, x, y, w, h, CARD)
        if equipped(screen, kind, color):
            utils.draw_border(screen, x, y, w, h, 4, GOLD)
        if kind == "ball":
            view_3D.draw_ball(screen, x + w // 2, y + 140, 50, color)
        else:
            utils.draw_rect(screen, x + 30, y + 130, w - 60, 20, color)


def draw_shop_text(screen: "Interface") -> None:
    """Write the texts (after the image is on the window)."""
    utils.draw_text(screen, 20, 20, f"SHOP - {screen.coins} coins", WHITE)
    utils.draw_text(screen, 20, screen.height - 30,
                    "A/D or wheel: scroll | click: buy/equip | M: menu", WHITE)
    for i, (x, y, w, h) in enumerate(get_cards(screen)):
        name, kind, color, price = ITEMS[i]
        label = ("EQUIPPED" if equipped(screen, kind, color) else
                 "OWNED" if i in screen.owned else f"{price} coins")
        if 0 <= x and x + w <= screen.width:
            utils.draw_text(screen, x + 15, y + 20, name, WHITE)
            utils.draw_text(screen, x + 15, y + h - 35, label, WHITE)


def click(screen: "Interface", mx: int, my: int) -> None:
    """Buy the clicked card if there are enough coins, then equip it."""
    for i, (x, y, w, h) in enumerate(get_cards(screen)):
        _, kind, color, price = ITEMS[i]
        if not (x <= mx < x + w and y <= my < y + h):
            continue
        if i not in screen.owned and screen.coins >= price:
            screen.coins -= price
            screen.owned.add(i)
        if i in screen.owned:
            setattr(screen, kind + "_color", color)
