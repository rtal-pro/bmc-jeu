"""Chiconou, le compagnon de Quinquin (D38). Il n'est pas peint par art/kit : ses images et ses durées sont lues dans
l'archive de son dessinateur, Starter/BMC_Chiconou_V01.zip, seule source — une nouvelle version s'y dépose, sans copie.
Le moteur le fait suivre le héros dans src/app/companion.js.
"""
import io
import json
import pathlib
import zipfile

import numpy as np
from PIL import Image

from kit.charter import CELL
from piece_index import FIGURE_VIEWS
from pieces import Piece

NAME = "chiconou"
ARCHIVE = pathlib.Path(__file__).resolve().parents[2] / "Starter/BMC_Chiconou_V01.zip"
VIEW_NAMES = {"s": "face", "n": "dos", "o": "gauche", "e": "droite"}      # nos directions, celles de l'archive


def read_sheet():
    with zipfile.ZipFile(ARCHIVE) as archive:
        sheet = json.loads(archive.read("BMC_Chiconou_V01.json"))
        images = {pathlib.PurePosixPath(name).stem: np.asarray(Image.open(io.BytesIO(archive.read(name))).convert("RGBA"))
                  for name in archive.namelist() if name.startswith("frames/") and name.endswith(".png")}
    return sheet, images


SHEET, IMAGES = read_sheet()
ANIMATIONS = SHEET["animations"]
# Dessiné en 64 points, il serait aussi grand que Quinquin. Réduit à 46, il fait 71 % de sa hauteur : la proportion que
# son dessinateur leur donne dans sa page d'essai (BMC_Chiconou_Suivi_V01.html, dans l'archive).
DRAWN = 46
SHRINK = DRAWN / SHEET["frameWidth"]
SIZE = (DRAWN / CELL, DRAWN / CELL, SHEET["anchor"]["x"] * SHRINK / CELL, SHEET["anchor"]["y"] * SHRINK / CELL)
POSES = {"idle": len(ANIMATIONS["attente_face"]["frames"]), "walk": len(ANIMATIONS["face"]["frames"])}


def shrink_frame(frame_name):
    """L'image réduite : chaque point est la moyenne de ceux qu'il couvre, et le contour reste franc (opaque ou vide)."""
    def draw(canvas):
        image = IMAGES[frame_name].astype(np.float32)
        alpha = image[..., 3] / 255
        channels = [image[..., channel] * alpha for channel in range(3)] + [alpha]
        red, green, blue, cover = (np.asarray(Image.fromarray(channel).resize((DRAWN, DRAWN), Image.Resampling.BOX))
                                   for channel in channels)
        colours = np.stack([red, green, blue], -1) / np.maximum(cover, 1e-3)[..., None]
        canvas.paint(cover >= 0.5, np.clip(np.round(colours), 0, 255))
    return draw


PIECES = [Piece(f"{NAME}_{view}_{animation}{index}", *SIZE, False, shrink_frame(f"{prefix}{VIEW_NAMES[view]}_{index}"),
                figure=(NAME, POSES, None), idle_ms=tuple(ANIMATIONS["attente_face"]["durationsMs"]))
          for view in FIGURE_VIEWS for animation, prefix in (("idle", "attente_"), ("walk", ""))
          for index in range(POSES[animation])]
# Le salut n'est dessiné que de face : des pièces simples, plutôt que quatre fois les mêmes images.
PIECES += [Piece(f"{NAME}_greet{index}", *SIZE, False, shrink_frame(f"salut_{index}"))
           for index in range(len(ANIMATIONS["salut"]["frames"]))]
