# Pasamos screen como parametro todo el rato

# El if para no pintar fuera de la imagen y vamos utilizando el offset
def put_pixel(screen, x, y, color):
    if 0 <= x < screen.width and 0 <= y < screen.height:
        i = y * screen.line_len + x * 4
        screen.data[i:i + 4] = color.to_bytes(4, "little")

# Dibujar un rectangulo (w y h son el ancho y el alto) -> (0, 0) es la esquina de arriba a la izquierda
def draw_rect(screen, x, y, w, h, color):
    for row in range(y, y + h):
        for col in range(x, x + w):
            put_pixel(screen, col, row, color)

# La fuente que deja Mlx es una basura, pero es lo que hay. Si queda muy mal, ponemos una imagen
def draw_text(screen, x, y, text, color):
    screen.app.mlx_string_put(screen.mlx_ptr, screen.window, x, y, color, text)

# Mostrar las imagenes
def draw_image(screen, img, x, y):
    screen.app.mlx_put_image_to_window(screen.mlx_ptr, screen.window, img, x, y)