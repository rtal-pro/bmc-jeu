"""Les lumières du lot 10 (D37), des images blanches que le moteur ajoute à la scène éclairée (la couche des lueurs,
src/rendu/monde.js) teintées et dosées par src/app/lights.js : le point doux (une luciole, un grain de poussière
dans un rai), le rai de soleil du matin, oblique, qui descend de l'est à travers la brume et les saules, et le rai
d'une fenêtre d'intérieur, qui tombe du carreau sur le plancher et y pose la tache claire de la croisée.
Leur couleur est le blanc ; leur opacité porte toute la lumière, sans contour ni relief.
"""
import numpy as np
from kit.charter import CELL
from pieces import Piece


def smooth(edge0, edge1, values):
    share = np.clip((values - edge0) / (edge1 - edge0), 0, 1)
    return share * share * (3 - 2 * share)


def put_light(canvas, alpha):
    canvas.rgba[..., :3] = 255
    canvas.rgba[..., 3] = np.clip(np.round(alpha * 255), 0, 255).astype(np.uint8)


def soft_dot(canvas):
    """Un point de lumière : plein au centre, qui s'efface en douceur jusqu'au bord de la case."""
    centre = CELL / 2
    distance = np.hypot(canvas.xs + 0.5 - centre, canvas.ys + 0.5 - centre) / centre
    put_light(canvas, np.clip(1 - distance, 0, 1) ** 2.2)


def sunbeam(canvas):
    """Le rai du matin : une bande qui descend de l'est (en haut à droite) vers l'ouest, s'élargit un peu, naît et
    s'efface en fondu à ses deux bouts ; trois filets plus clairs courent dans sa longueur."""
    height, width = canvas.height_px, canvas.width_px
    along = (canvas.ys + 0.5) / height
    axis = width * (0.8 - 0.6 * along)
    half = width * (0.17 + 0.1 * along)
    across = (canvas.xs + 0.5 - axis) / half
    body = smooth(1.0, 0.2, np.abs(across))
    streaks = 0.85 + 0.15 * np.sin(across * 6.0 + 1.3) * np.sin(across * 2.3)
    ends = smooth(0.0, 0.3, along) * smooth(1.0, 0.62, along)
    put_light(canvas, 0.5 * body * streaks * ends)


def window_beam(canvas):
    """Le rai d'une fenêtre d'intérieur, la fenêtre au milieu du haut de l'image (l'ancre) : le faisceau descend
    vers le sud-ouest jusqu'au plancher, où il pose la tache claire du carreau, barrée par sa croisée."""
    height, width = canvas.height_px, canvas.width_px
    x, y = canvas.xs + 0.5, canvas.ys + 0.5
    top, floor = 6, height * 0.72                               # le carreau, le haut de la tache sur le plancher
    along = np.clip((y - top) / (floor - top), 0, 1)
    shift = -0.3 * width * along                                # le faisceau penche vers l'ouest en descendant
    half = 0.13 * width + 0.03 * width * along
    across = (x - width / 2 - shift) / half
    shaft = smooth(1.0, 0.55, np.abs(across)) * smooth(0.0, 0.25, along) * (y < floor + 4) * 0.28
    # La tache : le carreau couché sur le plancher, un peu plus large que haut, ses bords nets, sa croisée sombre.
    patch_x = (x - width / 2 + 0.3 * width) / (0.17 * width)
    patch_y = (y - floor) / (height - floor - 3)
    inside = smooth(1.0, 0.85, np.abs(patch_x)) * smooth(0.0, 0.1, patch_y) * smooth(1.0, 0.85, patch_y)
    cross = (np.abs(patch_x) < 0.07) | (np.abs(patch_y - 0.5) < 0.07)
    patch = inside * np.where(cross, 0.25, 0.85)
    put_light(canvas, np.maximum(shaft, patch))


PIECES = [
    Piece("light_soft_dot", 1, 1, 0.5, 0.5, False, soft_dot),
    Piece("light_sunbeam", 4, 7, 3.2, 0, False, sunbeam),          # ancré en haut, au départ du rai
    Piece("light_window_beam", 3, 4, 1.5, 0, False, window_beam),  # ancré sur le carreau de la fenêtre
]
