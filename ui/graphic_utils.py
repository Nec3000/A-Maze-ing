# Pasamos screen como parametro todo el rato

def put_pixel(screen, x, y, color):
    if 0 <= x < screen.width and 0 <= y < screen.height:
        i = y * screen.line_len + x * 4
        screen.data[i:i + 4] = color.to_bytes(4, "little")


def draw_rect(screen, x, y, w, h, color):
    # Recortamos los límites para no salirnos de la ventana
    x_start = max(0, x)
    y_start = max(0, y)
    x_end = min(screen.width, x + w)
    y_end = min(screen.height, y + h)

    real_w = x_end - x_start
    if real_w <= 0 or y_end <= y_start:
        return

    # Creamos una fila completa de bytes de golpe (mucho más rápido que píxel a píxel)
    row_bytes = color.to_bytes(4, "little") * real_w
    for row in range(y_start, y_end):
        start = row * screen.line_len + x_start * 4
        screen.data[start:start + real_w * 4] = row_bytes


# La fuente que deja Mlx es una basura, pero es lo que hay. Si queda muy mal, ponemos una imagen
def draw_text(screen, x, y, text, color):
    screen.app.mlx_string_put(screen.mlx_ptr, screen.window, x, y, color, text)

# Mostrar las imagenes
def draw_image(screen, img, x, y):
    screen.app.mlx_put_image_to_window(screen.mlx_ptr, screen.window, img, x, y)

# Dibujar el hover (borde) de una card
def draw_border(screen, x, y, w, h, thickness, color):
    # Borde superior e inferior
    draw_rect(screen, x - thickness, y - thickness, w + 2 * thickness, thickness, color)
    draw_rect(screen, x - thickness, y + h, w + 2 * thickness, thickness, color)
    # Borde izquierdo y derecho
    draw_rect(screen, x - thickness, y, thickness, h, color)
    draw_rect(screen, x + w, y, thickness, h, color)
