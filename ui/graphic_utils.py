"""Drawing tools shared by every screen.

Every function receives the Interface as ``screen`` and draws either into its
off-screen image (``put_pixel``, ``draw_rect``, ``draw_border``) or directly on
the window (``draw_text``, ``draw_image``).
"""
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from .main_interface import Interface


def put_pixel(screen: "Interface", x: int, y: int, color: int) -> None:
    """Write one pixel in the image, ignoring points outside the window."""
    if 0 <= x < screen.width and 0 <= y < screen.height:
        i = y * screen.line_len + x * 4
        screen.data[i:i + 4] = color.to_bytes(4, "little")


def draw_rect(screen: "Interface", x: int, y: int, w: int, h: int,
              color: int) -> None:
    """Fill a rectangle, clipped to the window, one whole row at a time."""
    x_start, y_start = max(0, x), max(0, y)
    x_end, y_end = min(screen.width, x + w), min(screen.height, y + h)
    real_w = x_end - x_start
    if real_w <= 0 or y_end <= y_start:
        return
    row_bytes = color.to_bytes(4, "little") * real_w
    for row in range(y_start, y_end):
        start = row * screen.line_len + x_start * 4
        screen.data[start:start + real_w * 4] = row_bytes


def draw_border(screen: "Interface", x: int, y: int, w: int, h: int,
                thickness: int, color: int) -> None:
    """Draw a frame of the given thickness around a rectangle."""
    t = thickness
    draw_rect(screen, x - t, y - t, w + 2 * t, t, color)
    draw_rect(screen, x - t, y + h, w + 2 * t, t, color)
    draw_rect(screen, x - t, y, t, h, color)
    draw_rect(screen, x + w, y, t, h, color)


def draw_text(screen: "Interface", x: int, y: int, text: str,
              color: int) -> None:
    """Write text on the window (call it after showing the image)."""
    screen.app.mlx_string_put(screen.mlx_ptr, screen.window, x, y, color, text)


def draw_image(screen: "Interface", img: Any, x: int, y: int) -> None:
    """Show an MLX image (e.g. a loaded PNG) on the window."""
    screen.app.mlx_put_image_to_window(screen.mlx_ptr, screen.window, img,
                                       x, y)
