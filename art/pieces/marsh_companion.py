"""Le compagnon de Quinquin (D38) : Chiconou, ou l'une des trois autres bestioles du premier départ (D62). Rien n'est peint par
art/kit : images et durées sont lues dans les archives de leur dessinateur, Starter/*.zip, seule source — une nouvelle version s'y
dépose, sans copie. Le moteur les fait suivre le héros dans src/app/companion.js.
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

STARTER = pathlib.Path(__file__).resolve().parents[2] / "Starter"
# La figure, son archive, sa fiche, et sa cinquième animation : le salut, ou ce qu'elle fait quand on la rencontre.
FIGURES = {
    "chiconou": ("BMC_Chiconou_V01", "BMC_Chiconou_V01", "salut"),
    "marmotte": ("BMC_Marmotte_Eau_C_V02", "BMC_Marmotte_Eau_C_V02", "vol_poisson"),
    "boule_de_vase": ("BMC_Boule_de_Vase_V01", "BMC_Boule_de_Vase_V01", "argile_medicinale"),
    "cerf_volant": ("BMC_Cerf_Volant_V01", "BMC_Cerf_Volant_V01", "larme_medicinale"),
}
VIEW_NAMES = {"s": "face", "n": "dos", "o": "gauche", "e": "droite"}      # nos directions, celles des archives
# Dessinés en 64 points, ils seraient aussi grands que Quinquin. Réduits à 46, ils font 71 % de sa hauteur : la proportion que
# leur dessinateur leur donne dans sa page d'essai (BMC_Chiconou_Suivi_V01.html, dans l'archive de Chiconou).
DRAWN = 46


def read_sheet(archive_name, sheet_name):
    with zipfile.ZipFile(STARTER / f"{archive_name}.zip") as archive:
        sheet = json.loads(archive.read(f"{sheet_name}.json"))
        images = {pathlib.PurePosixPath(name).stem: np.asarray(Image.open(io.BytesIO(archive.read(name))).convert("RGBA"))
                  for name in archive.namelist() if name.startswith("frames/") and name.endswith(".png")}
    return sheet, images


def shrink_frame(picture):
    """L'image réduite : chaque point est la moyenne de ceux qu'il couvre, et le contour reste franc (opaque ou vide)."""
    def draw(canvas):
        image = picture.astype(np.float32)
        alpha = image[..., 3] / 255
        channels = [image[..., channel] * alpha for channel in range(3)] + [alpha]
        red, green, blue, cover = (np.asarray(Image.fromarray(channel).resize((DRAWN, DRAWN), Image.Resampling.BOX))
                                   for channel in channels)
        colours = np.stack([red, green, blue], -1) / np.maximum(cover, 1e-3)[..., None]
        canvas.paint(cover >= 0.5, np.clip(np.round(colours), 0, 255))
    return draw


def companion(name, archive_name, sheet_name, special):
    sheet, images = read_sheet(archive_name, sheet_name)
    animations, shrink = sheet["animations"], DRAWN / sheet["frameWidth"]
    size = (DRAWN / CELL, DRAWN / CELL, sheet["anchor"]["x"] * shrink / CELL, sheet["anchor"]["y"] * shrink / CELL)
    poses = {"idle": len(animations["attente_face"]["frames"]), "walk": len(animations["face"]["frames"])}
    made = [Piece(f"{name}_{view}_{animation}{index}", *size, False, shrink_frame(images[f"{prefix}{VIEW_NAMES[view]}_{index}"]),
                  figure=(name, poses, None), idle_ms=tuple(animations["attente_face"]["durationsMs"]))
            for view in FIGURE_VIEWS for animation, prefix in (("idle", "attente_"), ("walk", ""))
            for index in range(poses[animation])]
    # La cinquième animation n'est dessinée que de face : des pièces simples, plutôt que quatre fois les mêmes images.
    return made + [Piece(f"{name}_greet{index}", *size, False, shrink_frame(images[f"{special}_{index}"]))
                   for index in range(len(animations[special]["frames"]))]


PIECES = [piece for name, source in FIGURES.items() for piece in companion(name, *source)]
