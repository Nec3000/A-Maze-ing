from . import graphic_utils as utils
from . import view_3D

WHITE, BG, CARD, GOLD = 0xFFFFFFFF, 0xFF16213E, 0xFF1F2B4D, 0xFFFFD000
CARD_W, CARD_H, GAP = 200, 300, 30
# (nombre, qué cambia, color, precio) -> "ball" = color de la bola,
# "trace" = color del camino en 2D, 3D y minimapa
ITEMS = [("Classic", "ball", 0xFFFFD000, 0), ("Ruby", "ball", 0xFFE63946, 50),
         ("Mint", "ball", 0xFF2EC4B6, 50), ("Galaxy", "ball", 0xFF9D4EDD, 100),
         ("Cyan trail", "trace", 0xFF00B4D8, 0),
         ("Lime trail", "trace", 0xFF9EF01A, 50),
         ("Gold trail", "trace", 0xFFFFB703, 100)]

# Rectángulo de cada tarjeta, desplazado según el scroll
def get_cards(screen):
    y = (screen.height - CARD_H) // 2
    return [(40 + i * (CARD_W + GAP) - screen.shop_scroll, y, CARD_W, CARD_H)
            for i in range(len(ITEMS))]

# Mueve el scroll sin pasarse de la primera ni de la última tarjeta
def scroll(screen, amount):
    end = 80 + len(ITEMS) * (CARD_W + GAP) - GAP - screen.width
    screen.shop_scroll = max(0, min(end, screen.shop_scroll + amount))


def equipped(screen, kind, color):
    return getattr(screen, kind + "_color") == color

# Fondo y tarjetas: borde dorado si está equipado, bola o franja
def draw_shop(screen):
    utils.draw_rect(screen, 0, 0, screen.width, screen.height, BG)
    for (x, y, w, h), (_, kind, color, _) in zip(get_cards(screen), ITEMS):
        utils.draw_rect(screen, x, y, w, h, CARD)
        if equipped(screen, kind, color):
            utils.draw_border(screen, x, y, w, h, 4, GOLD)
        if kind == "ball":
            view_3D.draw_ball(screen, x + w // 2, y + 140, 50, color)
        else:
            utils.draw_rect(screen, x + 30, y + 130, w - 60, 20, color)

# Textos (van después de mostrar la imagen, como en el menú)
def draw_shop_text(screen):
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

# Compra (si llega el dinero) y equipa la tarjeta clicada.
def click(screen, mx, my):
    for i, (x, y, w, h) in enumerate(get_cards(screen)):
        name, kind, color, price = ITEMS[i]
        if not (x <= mx < x + w and y <= my < y + h):
            continue
        if i not in screen.owned and screen.coins >= price:
            screen.coins -= price
            screen.owned.add(i)
        if i in screen.owned:
            setattr(screen, kind + "_color", color)
