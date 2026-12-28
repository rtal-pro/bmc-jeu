"""Le Minot, peint par art/kit comme Quinquin : sweat blanc à manches bleues, casquette orange, lunettes de soleil
relevées, boucle d'oreille (planche « Le Minot, le rival »). Provisoire, pour la maquette de combat."""
import pathlib
import sys

import numpy as np

ART = pathlib.Path(__file__).resolve().parents[2] / "art"
sys.path.insert(0, str(ART))
from kit.canvas import Canvas                                   # noqa: E402
from kit.figure import Outfit                                   # noqa: E402
from kit.gait import HERO_POSES                                 # noqa: E402
from pieces.characters import ANCHOR_X, ANCHOR_Y, CHILD, IMAGE_H, IMAGE_W, frame   # noqa: E402

MINOT = Outfit(top="linen", bottom="denim", hat="cap", hat_ramp="roof_tile", band="boat_blue", collar="boat_blue",
               skin="skin_tan", hair="hair_black", hem=-3.0, shoes="linen", buttons=False)


def paint(view, animation, index):
    canvas = Canvas(IMAGE_W, IMAGE_H)
    frame(CHILD, MINOT, HERO_POSES[animation][index], view, None)(canvas)
    image = canvas.rgba.copy()
    if view == "o":                                             # de profil : les lunettes sur la casquette, l'anneau
        red, green, blue = (image[..., channel].astype(int) for channel in range(3))
        ys, xs = np.nonzero((blue > 150) & (blue > red + 60) & (image[..., 3] > 0) & (np.arange(image.shape[0])[:, None] < 24))
        left, top = xs.min(), ys.min()
        image[top - 1:top + 3, left + 1:left + 8, :3] = (30, 26, 48)
        image[top, left + 2:left + 5, :3] = (120, 170, 220)
        image[top + 1, left + 2, :3] = (76, 110, 170)
        image[top + 10:top + 13, left + 9, :3] = (255, 208, 60)
        image[top + 12, left + 8, :3] = (214, 150, 30)
    return image
