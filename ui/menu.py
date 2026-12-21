from . import graphic_utils as utils

WHITE = 0xFFFFFFFF
BLACK = 0xFF000000
CARD_COLOR = 0xFF16213E
BORDER_COLOR = 0xFFFF00FF
COIN_COLOR = 0xFFFFD000

GREEN_NIESTEBAN = 0xFF2A9D8F # Verde azulado
BLUE_GAGRANAD = 0xFF3A6EA5 # Azul

CHAR_WIDTH = 10 # Lo que mide (más o menos) cada letra de mlx_string_put


# Dibujamos el menu
def draw_menu(screen):
    utils.draw_rect(screen, 0, 0, screen.width, screen.height, WHITE)
    cards = get_cards(screen)

    for i, (x, y, w, h) in enumerate(cards):
        utils.draw_rect(screen, x, y, w, h, CARD_COLOR)
        if screen.hovered_card == i:
            utils.draw_border(screen, x, y, w, h, 6, BORDER_COLOR)
    x, y, w, h, _ = coins_button(screen)
    utils.draw_rect(screen, x, y, w, h, COIN_COLOR)


# Título principal del menu
def draw_menu_text(screen):
    utils.draw_text(screen, 10, 10, "Choose the Mode:", BLACK)
    x, y, _, _, text = coins_button(screen)
    utils.draw_text(screen, x + 10, y + 5, text, BLACK)


# Botón de las monedas (arriba a la derecha): al clicarlo se abre la tienda
def coins_button(screen):
    text = f"{screen.coins} coins"
    w = len(text) * CHAR_WIDTH + 20
    return screen.width - w - 15, 8, w, 26, text

# Dibujamos el texto de las tarjetas
def draw_cards_text(screen):
    utils.draw_text(screen, 180, 125, "2D MODE", BLACK)
    utils.draw_text(screen, 540, 125, "3D MODE", BLACK)

# Firmas XD -> abajo del todo, cada palabra empieza donde acaba la anterior
def draw_credits(screen):
    y = screen.height - 30
    x = 20
    parts = [("Made by:", BLACK),
             ("niesteba", GREEN_NIESTEBAN),
             ("&", BLACK),
             ("gagranad", BLUE_GAGRANAD)]
    for text, color in parts:
        utils.draw_text(screen, x, y, text, color)
        x += (len(text) + 1) * CHAR_WIDTH

# Dibujamos las imagenes de las tarjetas
def draw_cards_images(screen):
    cards = get_cards(screen)
    for i in range(len(cards)):
        x, y, w, h = cards[i]
        img = screen.card_images[i]
        if img is not None:
            utils.draw_image(screen, img, x, y)

# Calcula y devuelve el tamaño de las dos tarjetas
def get_cards(screen):
    margin = 60
    gap = 40

    card_width = (screen.width - 2 * margin - gap) // 2
    card_height = screen.height // 2
    card_y = (screen.height - card_height) // 2

    left_x = margin
    right_x = margin + card_width + gap

    return [(left_x, card_y, card_width, card_height),
            (right_x, card_y, card_width, card_height)]