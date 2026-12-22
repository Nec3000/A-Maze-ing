import os
from mlx import Mlx # Traemos la lib
from . import graphic_utils as utils 
from . import menu # El menu 2D/3D (el punto = "de esta misma carpeta")
from . import view_2D
from . import view_3D
from . import view_shop

# Carpeta assets/ al lado de este archivo, se ejecute desde donde se ejecute
ASSETS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")


# Voy a bindear las teclas para no tener que poner el codigo numérico todo el rato (estándar X11)
KEY_W = 119
KEY_A = 97
KEY_S = 115
KEY_D = 100
KEY_M = 109
KEY_P = 112
KEY_R = 114
KEY_C = 99
WALL_COLORS = [0xFFFFA500, 0xFF9FB4D9, 0xFF2EC4B6, 0xFFE63946, 0xFFFFFFFF]
SPACE = 32
TAB = 65289
ESC = 65307


class Interface:
    def __init__(self, width, height, grid, entry, exit_pos, path="",
                 steps=(), regen=None):
        # Ancho y alto en vars para poder cambiarlos
        self.width = width
        self.height = height
        self.grid = grid
        self.steps = list(steps)  # Paredes que quedan por abrir (animación)
        self.anim_speed = max(1, len(self.steps) // 100)  # ~100 frames
        if self.steps:  # Empezamos con todo cerrado y lo vamos abriendo
            self.grid = [[0xF] * len(grid[0]) for _ in grid]
        self.entry = entry
        self.exit = exit_pos
        self.path = path  # Camino solución: "EESN..."
        self.regen = regen  # Función que devuelve (grid, path, steps) nuevos
        self.wall_color = WALL_COLORS[0]
        self.show_path = True
        self.player = [entry[0] + 0.5, entry[1] + 0.5]  # Bola, en casillas
        self.coins = 0
        self.owned = {0, 4}  # Índices de view_shop.ITEMS ya comprados
        self.ball_color = view_shop.ITEMS[0][2]
        self.trace_color = view_shop.ITEMS[4][2]
        self.shop_scroll = 0
        self.mode = "menu" # Default, al iniciar la app
        self.hovered_card = None

        # Todo lo de la lib ahora funciona con app.x
        self.app = Mlx()
        self.mlx_ptr = self.app.mlx_init() # Conectar pantalla con PC (devuelve un id)
        self.window = self.app.mlx_new_window(self.mlx_ptr, width, height, "Nic-Gab Maze") # Creamos la window
        # En vez de usar mxl_pixel_put (que es muy lento), hacemos una imagen
        self.image = self.app.mlx_new_image(self.mlx_ptr, width, height) # Devuelve id de la imagen

        # Cargamos las imagenes (deben coincidir con el tamaño de las tarjetas)
        self.card_images = []
        for name in ["lab_2d.png", "lab_3d.png"]:
            path = os.path.join(ASSETS_DIR, name)
            img, w, h = self.app.mlx_png_file_to_image(self.mlx_ptr, path)
            if img is None:
                print(f"Error: no se pudo cargar {path}")
            self.card_images.append(img)

        # Le pedimos acceso
        self.data, self.bits_per_pixel, self.line_len, self.order = self.app.mlx_get_data_addr(self.image)
        print(self.bits_per_pixel, self.line_len, self.order) # Debug -> Con 800x600, line_len debería salir 3200 (800 x 4)

    # Función para cerrar la window con la x o con el escape
    def close_window(self, param):
        self.app.mlx_loop_exit(self.mlx_ptr)
        return 0
    
    def key_pressed(self, key, param):
        if key == ESC:
            self.app.mlx_loop_exit(self.mlx_ptr)
        elif key == KEY_M:
            self.mode = "menu"
            self.render()
        elif key == KEY_P:
            self.show_path = not self.show_path
            self.render()
        elif key == KEY_C:  # Siguiente color de la lista (vuelve al primero)
            i = WALL_COLORS.index(self.wall_color) + 1
            self.wall_color = WALL_COLORS[i % len(WALL_COLORS)]
            self.render()
        elif key == KEY_R and self.regen:  # Laberinto nuevo, con animación
            grid, self.path, steps = self.regen()
            self.steps = list(steps)
            self.grid = [[0xF] * len(grid[0]) for _ in grid]
            self.player = [self.entry[0] + 0.5, self.entry[1] + 0.5]
            self.app.mlx_loop_hook(self.mlx_ptr, self.animate, None)
        return 0
    
    # Tecla pulsada (se repite sola si la mantienes): mover bola / scroll
    def key_down(self, key, param):
        if self.mode in ("2d", "3d") and key in view_3D.MOVES:
            view_3D.move(self, key)
        elif self.mode == "shop" and key in (KEY_A, KEY_D):
            view_shop.scroll(self, 115 if key == KEY_D else -115)
        else:
            return 0
        self.render()
        return 0

    # Bonus: cada vuelta del bucle abre unas cuantas paredes y redibuja
    def animate(self, param):
        if self.mode not in ("2d", "3d"):
            return 0
        batch = self.steps[:self.anim_speed]
        self.steps = self.steps[self.anim_speed:]
        for (x, y), (nx, ny), b in batch:
            self.grid[x][y] &= ~(1 << b)
            self.grid[nx][ny] &= ~(1 << ((b + 2) % 4))
        if not self.steps:  # Terminado: dejamos de llamar a animate
            self.app.mlx_loop_hook(self.mlx_ptr, None, None)
        self.render()
        return 0

    def left_click(self, button, x, y, param):
        if button == 1 and self.mode == "menu":
            cards = menu.get_cards(self)
            x0, y0, w0, h0 = cards[0]  # 2D MODE
            if x0 <= x <= x0 + w0 and y0 <= y <= y0 + h0:
                self.mode = "2d"
                self.render()
            x1, y1, w1, h1 = cards[1]  # 3D MODE
            if x1 <= x <= x1 + w1 and y1 <= y <= y1 + h1:
                self.mode = "3d"
                self.render()
            bx, by, bw, bh, _ = menu.coins_button(self)  # Botón de monedas
            if bx <= x <= bx + bw and by <= y <= by + bh:
                self.mode = "shop"
                self.render()
        elif self.mode == "shop":  # 1 = clic, 4 y 5 = rueda del ratón
            if button == 1:
                view_shop.click(self, x, y)
            elif button in (4, 5):
                view_shop.scroll(self, 115 if button == 5 else -115)
            self.render()
        return 0

    # Detectar el movimiento del raton
    def mouse_move(self, x, y, param):
        if self.mode != "menu":
            return 0
        cards = menu.get_cards(self)
        new_hover = None
        for i, (cx, cy, cw, ch) in enumerate(cards):
            if cx <= x <= cx + cw and cy <= y <= cy + ch:
                new_hover = i
                break
        if new_hover != self.hovered_card:
            self.hovered_card = new_hover
            self.render()
        return 0
            

    # He tenido que poner esta función porque si no era un lío todo. Pinta todo en orden
    def render(self):
        if self.mode == "menu":
            menu.draw_menu(self)
            self.app.mlx_put_image_to_window(self.mlx_ptr, self.window, self.image, 0, 0)
            menu.draw_cards_images(self)
            menu.draw_menu_text(self)
            menu.draw_cards_text(self)
            menu.draw_credits(self)
        elif self.mode == "2d":
            view_2D.draw_2d(self)
            self.app.mlx_put_image_to_window(self.mlx_ptr, self.window, self.image, 0, 0)
            utils.draw_text(self, 20, 20, "VISTA 2D - WASD: mover | R: nuevo | C: color"
                            " | P: camino | M: menu", 0xFFFFFFFF)
        elif self.mode == "3d":
            view_3D.draw_3d(self)
            self.app.mlx_put_image_to_window(self.mlx_ptr, self.window, self.image, 0, 0)
            utils.draw_text(self, 20, 20, "VISTA 3D - WASD: mover | "
                            f"{self.coins} coins", 0xFFFFFFFF)
            utils.draw_text(self, 20, 40, "R: nuevo | C: color | P: camino | "
                            "M: menu", 0xFFFFFFFF)
        elif self.mode == "shop":
            view_shop.draw_shop(self)
            self.app.mlx_put_image_to_window(self.mlx_ptr, self.window, self.image, 0, 0)
            view_shop.draw_shop_text(self)
    
    def run_interface(self):
        # Mlx funciona por hooks, es decir, el que llama a las funciones es MLX, no nosotros
        self.app.mlx_hook(self.window, 33, 0, self.close_window, None) # Cerrar con la X
        self.app.mlx_key_hook(self.window, self.key_pressed, None) # Registrar teclas (usamos key_hook en vez del general)
        self.app.mlx_hook(self.window, 2, 1 << 0, self.key_down, None) # Tecla pulsada (3D)
        self.app.mlx_mouse_hook(self.window, self.left_click, None) # Registrar click izquierdo
        self.app.mlx_hook(self.window, 6, 1 << 6, self.mouse_move, None) # Registrar movimiento del raton
        if self.steps:
            self.app.mlx_loop_hook(self.mlx_ptr, self.animate, None)  # Animación
        self.render() # Mostramos la imagen -> Menu -> He cambiado a render()
        self.app.mlx_loop(self.mlx_ptr) # Quedamos a la espera de un event (y evitamos que se cierre de golpe)
        self.app.mlx_destroy_image(self.mlx_ptr, self.image) # Destruimos la imagen antes que la ventana
        for img in self.card_images: # Destruir las imagenes tambien
            if img is not None:
                self.app.mlx_destroy_image(self.mlx_ptr, img)
        self.app.mlx_destroy_window(self.mlx_ptr, self.window) # Cerramos primero la ventana
        self.app.mlx_release(self.mlx_ptr) # Luego la conexión

if __name__ == "__main__":
    from maze_creation import MazeGenerator

    def new_maze(seed=None):
        gen = MazeGenerator(20, 15, seed, True, "dfs", "dfs", (0, 0), (19, 14))
        return gen.gen_maze(), gen.find_path(), gen.steps

    maze, path, steps = new_maze(42)
    interface = Interface(800, 600, maze, (0, 0), (19, 14), path, steps,
                          new_maze) # Si es pequeña cambiamos los valores y la reso de los assets
    interface.run_interface()

"""Funciones de Mlx:
mlx_key_hook(window, funcion, param) -> Al soltar una tecla
mlx_mouse_hook(window, funcion, param) -> Al hacer clic
mlx_loop_hook(mlx_ptr, funcion, param) -> En cada vuelta del bucle

mlx_hook(window, evento, mascara, funcion, param) -> Aviso general

Para enmascarar:

Evento	                     Número	        Máscara
Tecla pulsada	               2	         1 << 0
Tecla soltada	               3	         1 << 1
Botón del ratón pulsado	       4	         1 << 2
Botón del ratón soltado	       5	         1 << 3
Ratón moviéndose	           6	         1 << 6
Pulsar la X de la ventana	   33	            0

Parámetros que reciben mis funciones:

Evento	                                            Función 
Teclas (key_hook, eventos 2 y 3)	        def f(self, key, param)
Clic (mouse_hook, eventos 4 y 5)	        def f(self, button, x, y, param)
Ratón moviéndose (6)	                    def f(self, x, y, param)
X de la ventana (33) y loop_hook	        def f(self, param)

Los colores se escriben así: 0xAARRGGBB -> cada par de 00 a FF

Data se organiza linealmente en 1D:
data:  [fila 0 .................][fila 1 .................][fila 2 ...
        ↑                         ↑
        byte 0                    byte 3200 (= line_len)

Para pintar bytes se debe acceder a cada fila con: i = y * self.line_len + x * 4

Con y saltas filas enteras y con 4 bytes.
"""

