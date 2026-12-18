"""Les pavés de grès de la place (cobble_square.py) : des rangs de pavés décalés d'un rang à l'autre, chacun bombé
(éclairé en haut à gauche), de ton un peu différent ; des joints sombres où pousse un peu de mousse et où
s'accroche du sable. Ce fichier ne dessine aucune pièce : il donne le tracé (stone_layout) et la peinture
(paint_cobbles) des pavés.
"""
from typing import NamedTuple

import numpy as np
from kit.canvas import fbm, noise_2d, shade, to_ramp, to_ramps
from kit.charter import CELL, RAMPS

ROW = 8                                                     # hauteur d'un rang, joint compris
ROW_WIDTHS = [[9, 7, 8, 8], [8, 9, 7, 8], [7, 8, 9, 8], [8, 8, 7, 9]]   # largeurs des pavés, joint compris
ROW_SHIFT = [0, 4, 1, 5]                                    # décalage de chaque rang
STONES = 64                                                 # numéros de pavé possibles (rang × 8 + rang dans le rang)
TONE_SEED = 31


class StoneLayout(NamedTuple):
    stone_id: np.ndarray        # le pavé de chaque point (son joint droit et son joint bas compris)
    local_x: np.ndarray         # position du point dans son pavé
    local_y: np.ndarray
    width: np.ndarray           # largeur de son pavé, joint compris
    joint: np.ndarray           # le point est un joint
    corner: np.ndarray          # un coin arrondi, peint comme un joint


def stone_layout(canvas):
    row = (canvas.ys // ROW).astype(int) % len(ROW_WIDTHS)
    local_y = canvas.ys % ROW
    stone_id = np.zeros((canvas.height_px, canvas.width_px), int)
    local_x = np.zeros((canvas.height_px, canvas.width_px))
    width = np.zeros((canvas.height_px, canvas.width_px))
    for row_index, widths in enumerate(ROW_WIDTHS):
        starts = np.cumsum([0] + widths[:-1])
        shifted = (canvas.xs - ROW_SHIFT[row_index]) % CELL
        for i, (start, stone_width) in enumerate(zip(starts, widths)):
            here = (row == row_index) & (shifted >= start) & (shifted < start + stone_width)
            stone_id[here] = row_index * 8 + i
            local_x[here] = (shifted - start)[here]
            width[here] = stone_width
    joint = (local_y >= ROW - 1) | (local_x >= width - 1)
    corner = ((local_x == 0) | (local_x == width - 2)) & ((local_y == 0) | (local_y == ROW - 2))
    corner &= (np.random.default_rng(37).uniform(0, 1, STONES)[stone_id] < 0.8)   # des coins arrondis, pas tous
    return StoneLayout(stone_id, local_x, local_y, width, joint, corner)


def stone_tones(seed=TONE_SEED):
    """Le ton de chaque pavé et ceux en grès roux, tirés dans cet ordre (le carreau d'origine en dépend)."""
    rng = np.random.default_rng(seed)
    return rng.uniform(-0.09, 0.09, STONES), rng.uniform(0, 1, STONES) < 0.22


def paint_cobbles(canvas, layout, where, tones, warm_stones):
    """Peint pavés et joints là où `where` est vrai ; `tones` et `warm_stones` : un ton et un drapeau par pavé."""
    cobble, grass, path = RAMPS["cobble"], RAMPS["grass"], RAMPS["path"]
    stone_id, local_x, local_y, width, joint, corner = layout
    # chaque pavé : un coussin (bord arrondi), la normale tirée de sa hauteur
    stone_u = (local_x + 0.5) / (width - 1) * 2 - 1
    stone_v = (local_y + 0.5) / (ROW - 1) * 2 - 1
    bump = np.sqrt(np.clip(1 - np.abs(stone_u) ** 4 - np.abs(stone_v) ** 4, 0, 1))
    nx, ny = stone_u * 1.4 * (1 - bump) + stone_u * 0.3, stone_v * 1.4 * (1 - bump) + stone_v * 0.3
    tone = tones[stone_id]
    grain = 0.05 * (noise_2d(canvas, 1, 1, 14) - 0.5)
    value = 0.2 + 0.62 * shade(nx, ny, np.ones_like(nx)) + tone + 0.07 * (fbm(canvas, 8, 8, 3) - 0.5) + grain
    # Chaque pavé sa pierre, du grès gris au grès brun (17/12, « au moins 60 couleurs ») ; les plus chauds en grès roux.
    hue = np.where(warm_stones[stone_id], 1.0, np.clip(0.3 + 3 * tone, 0, 0.7))
    canvas.paint(~joint & where, to_ramps(value, [cobble, RAMPS["stone"], path], hue, steps=6, substeps=6),
                 normal=np.stack([nx, ny, np.ones_like(nx)], -1) / np.sqrt(nx * nx + ny * ny + 1)[..., None], height=1 + 2 * bump)
    lit_edge = ~joint & (local_y == 0) & (local_x < width - 2) & (tone > -0.05)
    canvas.paint(lit_edge & where, to_ramps(value + 0.25, [cobble, RAMPS["stone"], path], hue, steps=6, substeps=6))   # l'arête au soleil
    # les joints : sombres, avec du sable clair et de la mousse par endroits
    canvas.paint((joint | corner) & where, cobble[2], normal=(0.0, 0.0, 1.0), height=0)
    canvas.paint(joint & (local_y >= ROW - 1) & where, cobble[1])       # le joint au pied d'un pavé, dans son ombre
    sand = (joint | corner) & (noise_2d(canvas, 3, 3, 7) > 0.6)
    canvas.paint(sand & where, path[1])
    moss = joint & (fbm(canvas, 8, 8, 11) > 0.66) & (noise_2d(canvas, 2, 2, 12) > 0.55)
    canvas.paint(moss & where, grass[2])
    canvas.paint(moss & (noise_2d(canvas, 2, 2, 13) > 0.7) & where, grass[4])

