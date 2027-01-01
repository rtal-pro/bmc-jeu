"""La famille de Quinquin sur la carte, telle que l'a dessinée sa planche (D105) : zone 1/BMC_Famille_Quinquin_Sprites_V01.zip,
seule source. Le père, la mère, le grand-père et les deux sœurs, à la taille du jeu : chaque image est reprise point pour point, avec
le relief livré pour la lumière (D11). Rien n'est repeint.
"""
import io
import pathlib
import zipfile

import numpy as np
from PIL import Image

from pieces import Piece
from pieces.characters import ANCHOR_X, ANCHOR_Y, IMAGE_H, IMAGE_W

PACK = pathlib.Path(__file__).resolve().parents[2] / "zone 1/BMC_Famille_Quinquin_Sprites_V01.zip"
FAMILY = ("marsh_father", "marsh_mother", "marsh_grandfather", "marsh_big_sister", "marsh_little_sister")
COUNTS = {"idle": 4, "blink": 1, "walk": 8}
VIEWS = "sone"                                         # les lignes de ses planches


def images():
    """{nom : (image, relief)}, lus dans le zip."""
    found = {}
    with zipfile.ZipFile(PACK) as opened:
        read = lambda path: np.asarray(Image.open(io.BytesIO(opened.read(path))).convert("RGBA"))
        for figure in FAMILY:
            for view in VIEWS:
                for animation, count in COUNTS.items():
                    for index in range(count):
                        name = f"{figure}_{view}_{animation}{index}"
                        found[name] = read(f"sprites/{name}.png"), read(f"reliefs/{name}.png")
    return found


def draw(image, relief):
    """Le relief livré a le format du jeu (kit/canvas.py, save) : la normale en rouge et vert, la hauteur en bleu."""
    def paint(canvas):
        canvas.rgba[:] = image
        canvas.normal[..., :2] = relief[..., :2] / 255 * 2 - 1
        canvas.height[:] = relief[..., 2]
        canvas.relief[:] = relief[..., 3] > 0
    return paint


PIECES = [Piece(name, IMAGE_W, IMAGE_H, ANCHOR_X, ANCHOR_Y, False, draw(image, relief), figure=(name.rsplit("_", 2)[0], COUNTS, None))
          for name, (image, relief) in images().items()]
