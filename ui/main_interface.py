import os
from mlx import Mlx # Traemos la lib
from . import menu # El menu 2D/3D (el punto = "de esta misma carpeta")

# Carpeta assets/ al lado de este archivo, se ejecute desde donde se ejecute
ASSETS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")


# Voy a bindear las teclas para no tener que poner el codigo numérico todo el rato (estándar X11)
W = 119
A = 97
S = 115
D = 100
M = 109
SPACE = 32
TAB = 65289
ESC = 65307


class Interface:
    def __init__(self, width, height):
        # Ancho y alto en vars para poder cambiarlos
        self.width = width
        self.height = height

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
        return 0

    # He tenido que poner esta función porque si no era un lío todo. Pinta todo en orden
    def render(self):
        menu.draw_menu(self)
        self.app.mlx_put_image_to_window(self.mlx_ptr, self.window, self.image, 0, 0)
        menu.draw_cards_images(self)
        menu.draw_menu_text(self)
        menu.draw_cards_text(self)
        menu.draw_credits(self)
    
    def run_interface(self):
        # Mlx funciona por hooks, es decir, el que llama a las funciones es MLX, no nosotros
        self.app.mlx_hook(self.window, 33, 0, self.close_window, None) # Cerrar con la X
        self.app.mlx_key_hook(self.window, self.key_pressed, None) # Registrar teclas (usamos key_hook en vez del general)
        self.render() # Mostramos la imagen -> Menu -> He cambiado a render()
        self.app.mlx_loop(self.mlx_ptr) # Quedamos a la espera de un event (y evitamos que se cierre de golpe)
        self.app.mlx_destroy_image(self.mlx_ptr, self.image) # Destruimos la imagen antes que la ventana
        for img in self.card_images: # Destruir las imagenes tambien
            if img is not None:
                self.app.mlx_destroy_image(self.mlx_ptr, img)
        self.app.mlx_destroy_window(self.mlx_ptr, self.window) # Cerramos primero la ventana
        self.app.mlx_release(self.mlx_ptr) # Luego la conexión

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

