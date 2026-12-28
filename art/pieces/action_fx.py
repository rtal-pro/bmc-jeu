"""Les effets des gestes de Quinquin (D39), dans la DA du labo de combat : des formes pleines en trois tons, cernées, un cœur
blanc. L'étoile qui éclate, l'anneau, la poussière, l'eau qui gicle en couronne (quatre images), et l'ombre du poisson sous la
surface (trois images : la queue bat). Nommés fx_<effet>.
"""
import numpy as np
from kit.canvas import outline
from pieces import Piece
from pieces.items import INK


def fill(canvas, mask, colour, alpha=255):
    canvas.rgba[mask, :3] = colour
    canvas.rgba[mask, 3] = alpha


def inked(canvas):
    solid = canvas.rgba[..., 3] > 0
    outline(canvas, solid)
    canvas.rgba[(canvas.rgba[..., 3] > 0) & ~solid, :3] = INK


def star(canvas):
    across, down = np.abs(canvas.xs - 7.5), np.abs(canvas.ys - 7.5)
    for reach, colour in ((6.5, (255, 190, 40)), (5.0, (255, 236, 110)), (3.2, (255, 255, 255))):
        fill(canvas, np.sqrt(across) + np.sqrt(down) <= np.sqrt(reach), colour)
    inked(canvas)


def ring(canvas):
    away = np.hypot(canvas.xs - 15.5, canvas.ys - 15.5)
    fill(canvas, (away < 14.5) & (away > 10.5), (255, 214, 84))
    fill(canvas, (away < 13.5) & (away > 11.5), (255, 255, 240))


def puff(canvas):
    for x, y, radius in ((5, 9, 4), (10, 8, 4.6), (8, 6, 4)):
        fill(canvas, np.hypot(canvas.xs - x, canvas.ys - y) < radius, (222, 196, 150))
    for x, y, radius in ((5, 8, 2.8), (9.5, 6.5, 3.4), (7, 5, 2.6)):
        fill(canvas, np.hypot(canvas.xs - x, canvas.ys - y) < radius, (255, 244, 214))
    inked(canvas)


def crown(step):
    """La couronne d'eau : elle jaillit, s'ouvre, retombe."""
    tall, wide, alpha = ((7, 6, 255), (14, 9, 255), (11, 12, 235), (4, 14, 180))[step]

    def draw(canvas):
        for index in range(7):
            side = (index - 3) / 3
            top = tall * (1 - 0.45 * abs(side)) * (0.75 + 0.25 * (index % 2))
            centre = 16 + side * wide
            for lean, colour in ((2.6, (34, 140, 214)), (1.7, (116, 226, 255)), (0.8, (255, 255, 255))):
                share = np.clip((26 - canvas.ys) / max(top, 1), 0, 1)
                middle = centre + side * share * 4
                fill(canvas, (canvas.ys <= 26) & (canvas.ys > 26 - top) & (np.abs(canvas.xs - middle) < lean * (1.1 - share * 0.8)), colour, alpha)
        fill(canvas, (np.hypot((canvas.xs - 16) / (wide + 2), (canvas.ys - 26) / 3) < 1) & (np.hypot((canvas.xs - 16) / wide, (canvas.ys - 26) / 1.8) >= 1), (206, 250, 255), alpha)
    return draw


def shoal(step):
    def draw(canvas):
        sway = (-1.5, 0.0, 1.5)[step]
        body = np.hypot((canvas.xs - 12) / 8, (canvas.ys - 8) / 2.8) < 1
        tail = (canvas.xs > 18) & (canvas.xs < 25) & (np.abs(canvas.ys - 8 - sway * (canvas.xs - 18) / 5) < (canvas.xs - 17) * 0.45)
        fill(canvas, body | tail, (12, 44, 70), 150)
        fill(canvas, np.hypot((canvas.xs - 11) / 5, (canvas.ys - 7) / 1.0) < 1, (70, 140, 160), 170)
    return draw


PIECES = [Piece("fx_star", 0.5, 0.5, 0.25, 0.25, False, star), Piece("fx_ring", 1, 1, 0.5, 0.5, False, ring),
          Piece("fx_puff", 0.5, 0.5, 0.25, 0.3, False, puff)]
PIECES += [Piece(f"fx_crown{step}", 1, 1, 0.5, 0.82, False, crown(step), group="fx") for step in range(4)]
PIECES += [Piece(f"fxs_{step}", 0.8125, 0.5, 0.4, 0.25, False, shoal(step), group="fxs") for step in range(3)]
