"""Les bestioles marines du village, en attendant d'être peintes : une silhouette grise par direction, avec ses yeux.
Le moteur la pose comme un personnage d'une seule image par direction (<nom>_<direction>0, src/da/figures.js).
"""
import numpy as np
from kit.canvas import outline
from pieces import Piece

BACK, BELLY, EYE = (141, 138, 156), (180, 177, 194), (31, 29, 42)


def seal(direction):
    def draw(canvas):
        body = (((canvas.xs - 16) / 13) ** 2 + ((canvas.ys - 15) / 7) ** 2) < 1
        canvas.paint(body, np.array(BACK, np.uint8))
        canvas.paint(body & (canvas.ys < 13), np.array(BELLY, np.uint8))
        for x in {"s": (12, 20), "o": (8,), "e": (24,), "n": ()}[direction]:
            canvas.paint((canvas.xs >= x) & (canvas.xs < x + 2) & (canvas.ys >= 12) & (canvas.ys < 14), np.array(EYE, np.uint8))
        outline(canvas, canvas.rgba[..., 3] > 0)
    return Piece(f"seal_{direction}0", 1, 0.75, 0.5, 0.7, False, draw)


PIECES = [seal(direction) for direction in "snoe"]
