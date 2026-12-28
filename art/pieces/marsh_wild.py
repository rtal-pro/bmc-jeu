"""Les bestioles sauvages du marais (D42) : une bande d'images par espèce, celles du labo de Rodolphe
(art/sources/marsh_wild.png et .json). Hors planche : le rendu ne charge que l'image du moment (src/rendu/monde.js, showStrip)."""
import json
import pathlib

import numpy as np
from PIL import Image

from kit.charter import CELL
from pieces import Piece

SOURCES = pathlib.Path(__file__).resolve().parents[1] / "sources"
SHEET = np.asarray(Image.open(SOURCES / "marsh_wild.png").convert("RGBA"))
CREATURES = json.loads((SOURCES / "marsh_wild.json").read_text(encoding="utf-8"))["creatures"]


# Réduites de moitié (Rodolphe, 28/12) : un peu plus petites que Chiconou, qui est à 71 %. Même méthode que lui.
SOURCE, DRAWN = 64, 32


def strip(row, count, drawn):
    """La bande réduite : chaque point est la moyenne de ceux qu'il couvre, le contour reste franc."""
    def draw(canvas):
        image = SHEET[row * SOURCE:(row + 1) * SOURCE, :count * SOURCE].astype(np.float32)
        alpha = image[..., 3] / 255
        channels = [image[..., channel] * alpha for channel in range(3)] + [alpha]
        red, green, blue, cover = (np.asarray(Image.fromarray(channel).resize((count * drawn, drawn), Image.Resampling.BOX))
                                   for channel in channels)
        colours = np.stack([red, green, blue], -1) / np.maximum(cover, 1e-3)[..., None]
        canvas.paint(cover >= 0.5, np.clip(np.round(colours), 0, 255))
    return draw


def piece(code, entry):
    drawn = entry.get("drawn", DRAWN)                  # Silurne, un grand silure, garde ses 64 points (D50)
    return Piece(f"wild_{code[4:]}", entry["count"] * drawn / CELL, drawn / CELL, drawn / CELL / 2, drawn * 31 / 32 / CELL, False, strip(entry["row"], entry["count"], drawn))


PIECES = [piece(code, entry) for code, entry in CREATURES.items()]
