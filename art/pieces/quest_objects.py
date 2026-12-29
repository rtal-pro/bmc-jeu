"""Les objets du prologue posés sur la carte (D62) : ceux de Rodolphe, lus dans son zip des quêtes (objets/32), sans retouche."""
import io
import pathlib
import zipfile

import numpy as np
from PIL import Image

from pieces import Piece

BOOK = pathlib.Path(__file__).resolve().parents[2] / "zone 1/BMC_Quetes_Z01_V03.zip"
NAMES = ("sac", "poisson", "ecaille", "argile", "fleur", "larme", "fiole_pleine")


def copy(picture):
    def draw(canvas):
        canvas.paint(picture[..., 3] >= 128, picture[..., :3].astype(np.float32))
    return draw


with zipfile.ZipFile(BOOK) as archive:
    PICTURES = {name: np.asarray(Image.open(io.BytesIO(archive.read(f"objets/32/{name}.png"))).convert("RGBA")) for name in NAMES}
PIECES = [Piece(f"quest_{name}", 1, 1, 0.5, 0.9, False, copy(picture)) for name, picture in PICTURES.items()]
