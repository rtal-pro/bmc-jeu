"""Les objets du prologue posés sur la carte (D62) : ceux de Rodolphe, lus dans son zip des quêtes (objets/32), sans retouche."""
import io
import pathlib
import zipfile

import numpy as np
from PIL import Image

from pieces import Piece

BOOK = pathlib.Path(__file__).resolve().parents[2] / "zone 1/BMC_Quetes_Z01_V03.zip"
NAMES = ("sac", "poisson", "ecaille", "argile", "fleur", "larme", "fiole_pleine", "boite")


def copy(picture):
    def draw(canvas):
        canvas.paint(picture[..., 3] >= 128, picture[..., :3].astype(np.float32))
    return draw


with zipfile.ZipFile(BOOK) as archive:
    PICTURES = {name: np.asarray(Image.open(io.BytesIO(archive.read(f"objets/32/{name}.png"))).convert("RGBA")) for name in NAMES}


def photograph():
    """La photographie du coffre (D67), la nôtre : le village d'avant, sépia, dans sa marge claire, un coin corné."""
    y, x = np.mgrid[0:32, 0:32]
    made = np.zeros((32, 32, 4), np.uint8)
    def put(mask, color):
        made[mask] = [*color, 255]
    put((x >= 3) & (x <= 28) & (y >= 6) & (y <= 26), (58, 38, 34))                      # le contour
    put((x >= 4) & (x <= 27) & (y >= 7) & (y <= 25), (240, 226, 192))                   # la marge
    put((x >= 6) & (x <= 25) & (y >= 9) & (y <= 21), (214, 178, 124))                   # le ciel
    put((x >= 6) & (x <= 25) & (y >= 9) & (y <= 12), (228, 197, 146))
    for left, right, top in ((7, 10, 15), (11, 13, 13), (17, 20, 14), (21, 24, 16)):    # les pignons, et le beffroi au milieu
        put((x >= left) & (x <= right) & (y >= top) & (y <= 19), (126, 82, 54))
        put((abs(x - (left + right) / 2) <= y - top + 2) & (x >= left) & (x <= right) & (y >= top - 2) & (y < top), (92, 56, 42))
    put((x >= 14) & (x <= 16) & (y >= 11) & (y <= 19), (108, 68, 48))
    put((x == 15) & (y >= 9) & (y <= 11), (74, 46, 38))
    put(((x == 8) | (x == 12) | (x == 18) | (x == 22)) & (y == 17), (240, 206, 140))    # des fenêtres
    put((x >= 6) & (x <= 25) & (y >= 20) & (y <= 21), (156, 112, 74))                   # la place
    put((x + y >= 51) & (x <= 28) & (y <= 26), (58, 38, 34))                            # le coin corné
    made[(x + y >= 53)] = 0
    return made


PICTURES["photo"] = photograph()
PIECES = [Piece(f"quest_{name}", 1, 1, 0.5, 0.9, False, copy(picture)) for name, picture in PICTURES.items()]
