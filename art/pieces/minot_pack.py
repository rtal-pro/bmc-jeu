"""Le Minot sur la carte, tel que l'a dessiné sa planche (D81) : zone 1/BMC_Minot_Sprites.zip, seule source. Elle est agrandie
environ 5,4 fois, sur une grille un peu irrégulière : chaque point du jeu prend la couleur médiane de son carré, donc une couleur
de la planche. Rien n'est repeint. En combat, il garde ses poses de BMC_Ajout_Minot_V18.zip (D62).
"""
import io
import pathlib
import zipfile

import numpy as np
from PIL import Image

from piece_index import FIGURE_VIEWS
from pieces import Piece

PACK = pathlib.Path(__file__).resolve().parents[2] / "zone 1/BMC_Minot_Sprites.zip"
SIDE = 64                                              # l'image du jeu, en points ; le pied au milieu de son bord bas
# La grille de chaque dessin : (côté d'un carré, bord gauche, bord haut) en points de la planche. Mesurée une fois, en cherchant
# celle dont les carrés sont les plus unis. Lignes : repos, un pas, l'autre pas.
GRIDS = {
    "s": ((5.45, 113.4, 23.9), (5.45, 113.4, 381.9), (5.45, 112.4, 737.9)),
    "o": ((5.30, 434.6, 34.6), (5.30, 433.6, 389.6), (5.40, 431.8, 744.8)),
    "n": ((5.40, 794.8, 27.8), (5.30, 796.6, 388.6), (5.40, 795.8, 743.8)),
    "e": ((5.45, 1155.4, 23.9), (5.40, 1155.3, 385.8), (5.40, 1156.3, 743.8)),
}
COLUMNS, ROWS = 36, 58                                 # les carrés lus autour de chaque dessin
OPAQUE = 200                                           # en dessous, c'est la frange laissée par le détourage


def sheet():
    with zipfile.ZipFile(PACK) as opened:
        return np.asarray(Image.open(io.BytesIO(opened.read("BMC_Minot_Sprites.png"))).convert("RGBA"))


def reduce(source, grid):
    """Un dessin de la planche ramené à ses vrais points, posé au bas de l'image du jeu."""
    pitch, left, top = grid
    small = np.zeros((ROWS, COLUMNS, 4), np.uint8)
    for row in range(ROWS):
        for column in range(COLUMNS):
            y, x = top + row * pitch, left + column * pitch
            square = source[max(0, round(y + 1)):round(y + pitch - 1), max(0, round(x + 1)):round(x + pitch - 1)].reshape(-1, 4).astype(int)
            solid = square[square[:, 3] >= OPAQUE]
            if len(square) and len(solid) * 2 >= len(square):
                middle = np.median(solid[:, :3], axis=0)
                small[row, column] = (*solid[np.abs(solid[:, :3] - middle).sum(1).argmin(), :3], 255)
    drawn = np.flatnonzero(small[..., 3].any(1))
    small = small[drawn[0]:drawn[-1] + 1]
    image = np.zeros((SIDE, SIDE, 4), np.uint8)
    edge = (SIDE - COLUMNS) // 2
    image[SIDE - len(small):, edge:edge + COLUMNS] = small
    return image


WAIST_ROW = 24                                         # la rangée du blouson, depuis le bas, qui s'efface quand il expire


def exhale(image):
    """Le même dessin, le buste un point plus bas."""
    lowered = image.copy()
    lowered[1:SIDE - WAIST_ROW] = image[:SIDE - WAIST_ROW - 1]
    return lowered


def frames(source):
    """Le repos respire en deux temps ; la marche passe par le repos entre ses deux pas, comme celle de Quinquin."""
    made = {}
    for view in FIGURE_VIEWS:
        rest, one, other = (reduce(source, grid) for grid in GRIDS[view])
        made[view] = {"idle": [rest, exhale(rest)], "walk": [one, rest, other, rest]}
    return made


def draw(image):
    def paint(canvas):
        canvas.rgba[:] = image
    return paint


FRAMES = frames(sheet())
COUNTS = {"idle": 2, "walk": 4}
IDLE_MS = (900, 700)
PIECES = [Piece(f"marsh_minot_{view}_{animation}{index}", 2, 2, 1, 2, False, draw(image), figure=("marsh_minot", COUNTS, None), idle_ms=IDLE_MS)
          for view, animations in FRAMES.items() for animation, images in animations.items() for index, image in enumerate(images)]
