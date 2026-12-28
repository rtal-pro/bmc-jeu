"""Les arbres du marais audomarois (lot 4, tâche 18 ; cahier, « La faune et la flore », les trois arbres) : ils
bloquent et bougent au vent (src/tilesets/marsh.js). Dans le trait des bestioles de combat depuis D55 (kit/vivid.py) : un
cerne sombre, des masses de feuilles nettes en aplats francs, quelques grandes feuilles lisibles.

- Le saule blanc têtard : un tronc court et trapu, creusé, coiffé d'une tête noueuse d'où jaillissent des rejets en
  éventail (on le taille tous les quelques ans), aux feuilles étroites vert argenté. Il borde les canaux.
- L'aulne glutineux : un tronc droit et sombre, un houppier ovale vert profond, des feuilles rondes, de petits cônes
  bruns.
- Le saule cendré : un buisson à plusieurs tiges, rond, vert tendre et gris, plus bas qu'un homme et demi.
"""
import numpy as np
from kit.canvas import noise_2d
from kit.charter import CELL, VIVID
from kit.strokes import bezier, ellipse, stroke
from kit.vivid import blob, close, lay, ribbon
from pieces import Piece

WILLOW_W, WILLOW_H, WILLOW_FOOT = 2, 3, 2.85       # en cases : le saule têtard, son pied
ALDER_W, ALDER_H, ALDER_FOOT = 2, 3.5, 3.35
SALLOW_W, SALLOW_H, SALLOW_FOOT = 2, 2, 1.85
WILLOW_LEAVES = ("marram", "scrub", "fen_cool")     # les feuillages du grand arbre (pieces/marsh_landmarks_3.py)
WILLOW, SALLOW, DEEP, BROWN, SOIL = (VIVID[name] for name in ("willow", "sallow", "deep_green", "brown", "soil"))


def trunk(canvas, foot, points, start_width, end_width, ramp, seed, value=0.55):
    """Un tronc cerné : clair à gauche (le nord-ouest), quelques fentes sombres en long."""
    mask, _ = stroke(canvas, points, start_width, end_width)
    left = mask.argmax(1)[:, None]
    span = np.maximum(mask.sum(1)[:, None] - 1, 1)
    across = np.clip((canvas.xs - left) / span, 0, 1)
    fissure = (noise_2d(canvas, 1, 5, seed) > 0.68) & (across > 0.25)
    lay(canvas, foot, mask, ramp, value + 0.25 - 0.55 * across - 0.2 * fissure)
    return mask


def clump(canvas, foot, x, y, rx, ry, ramp, rng, light=0.5, leaf=2.6):
    """Une masse de feuilles : un bord festonné, trois aplats, puis de grandes feuilles claires en haut à gauche et sombres
    en bas à droite."""
    dx, dy = (canvas.xs + 0.5 - x) / rx, (canvas.ys + 0.5 - y) / ry
    angle, phase, lobes = np.arctan2(dy, dx), rng.uniform(0, 6.28), int(rng.integers(8, 11))
    mask = np.hypot(dx, dy) < 0.9 + 0.12 * np.abs(np.sin(angle * lobes / 2 + phase))
    slope = -(dx + 1.3 * dy) / 2.3
    lay(canvas, foot, mask, ramp, light + 0.3 * slope, np.stack([dx * 0.6, dy * 0.6, np.full(dx.shape, 0.8)], -1))
    for side, count in ((-1, 7), (1, 5)):
        for _ in range(count):
            turn, far = rng.uniform(-1.1, 1.1) + (np.pi * 1.28 if side < 0 else 0.9), rng.uniform(0.3, 0.78)
            leaf_x, leaf_y = x + np.cos(turn) * rx * far, y + np.sin(turn) * ry * far
            spot = ellipse(canvas, leaf_x, leaf_y, leaf, leaf * 0.55, rng.uniform(-0.7, 0.7))[0] & mask
            canvas.paint(spot, ramp[4 if side < 0 and far > 0.5 else 3 if side < 0 else 1])


def pollard_willow(seed, lean):
    """Le saule têtard : tronc trapu et creux, tête noueuse, rejets en éventail qui retombent, feuilles étroites argentées."""
    def draw(canvas):
        rng = np.random.default_rng(seed)
        foot_x, foot = WILLOW_W * CELL / 2, WILLOW_FOOT * CELL
        head_x, head_y = foot_x + lean * 0.4, foot - 27
        for spread in (-1, -0.66, -0.33, 0, 0.33, 0.66, 1):                          # les rejets, droits, en éventail
            ribbon(canvas, foot, (head_x + spread * 7, head_y - 2), (head_x + spread * 11, head_y - 12),
                   (head_x + spread * 20, head_y - 34), 2.4, BROWN, 0.62, "stem")

        def leaves(x, y, reach, turns, light):
            """Des feuilles étroites et longues, qui rayonnent de (x, y) et retombent."""
            for turn in turns:
                way = turn + rng.uniform(-0.12, 0.12)
                end = (np.clip(x + np.cos(way) * reach, 2, canvas.width_px - 2), max(y + np.sin(way) * reach + 2.5, 2))
                ribbon(canvas, foot, (x, y), ((x + end[0]) / 2, (y + end[1]) / 2 - 2.5), end, 4.2, WILLOW, light - 0.1 * np.cos(way))

        for x, y, light in ((0, 45, 0.6), (-14, 38, 0.58), (14, 37, 0.48), (-19, 25, 0.5), (19, 24, 0.4), (0, 31, 0.54), (-9, 20, 0.46), (10, 19, 0.38)):
            x, y = head_x + x + rng.uniform(-1, 1), head_y - 8 - y + rng.uniform(-1, 1)
            leaves(x, y, 12.5, np.linspace(-np.pi * 1.12, np.pi * 0.12, 7) if light > 0.55 else np.linspace(-np.pi * 1.35, np.pi * 0.35, 8), light)
            clump(canvas, foot, x, y, 8.5, 7, WILLOW, rng, light, 3.2)
            leaves(x, y + 1, 9, (np.pi * 0.72, np.pi * 0.5, np.pi * 0.28), light + 0.06)
        trunk(canvas, foot, bezier((foot_x, foot - 1), (foot_x - 2, foot - 14), (head_x, head_y)), 17, 12, BROWN, seed)
        for offset, size in ((-8, 5), (8, 5), (-3, 6), (4, 5.6)):                    # la tête noueuse
            blob(canvas, foot, head_x + offset, head_y - 1 + abs(offset) * 0.15, size, size * 0.85, BROWN, 0.6 - offset * 0.012)
        blob(canvas, foot, foot_x + 1.5, foot - 13, 2.6, 4.4, SOIL, 0.12, contrast=0.1)      # le creux du vieux tronc
        close(canvas, foot - 1, foot_x + 1, 14, 3.4)
    return draw


def alder(seed, lean):
    """L'aulne glutineux : tronc droit et sombre, houppier ovale vert profond en étages, petits cônes bruns."""
    def draw(canvas):
        rng = np.random.default_rng(seed)
        foot_x, foot = ALDER_W * CELL / 2, ALDER_FOOT * CELL
        trunk(canvas, foot, bezier((foot_x, foot - 1), (foot_x, foot - 30), (foot_x + lean * 0.3, foot - 60)), 8.5, 4.5, SOIL, seed, 0.6)
        for side in (-1, 1):                                                         # deux branches basses sous le houppier
            trunk(canvas, foot, bezier((foot_x, foot - 34), (foot_x + side * 7, foot - 40), (foot_x + side * 13, foot - 50)), 3.2, 2, SOIL, seed + 2, 0.6)
        top = foot_x + lean
        for x, y, rx, ry, light in ((0, 94, 11, 9.5, 0.56), (-13, 82, 11.5, 10, 0.54), (13, 80, 11.5, 10, 0.42), (0, 76, 13, 11, 0.5),
                                    (-17, 64, 11.5, 10, 0.5), (17, 62, 11.5, 10, 0.38), (-1, 58, 14, 11, 0.46), (-11, 50, 10, 8, 0.4), (11, 49, 10, 8, 0.34)):
            clump(canvas, foot, top + x + rng.uniform(-1.2, 1.2), foot - y + rng.uniform(-1, 1), rx, ry, DEEP, rng, light)
        for index in rng.permutation(4)[:3]:                                         # les cônes, par deux
            x, y = ((-15, 72), (4, 85), (14, 70), (-4, 57))[index]
            x, y = top + x + rng.uniform(-2, 2), foot - y + rng.uniform(-2, 2)
            for offset in (-1.7, 1.7):
                blob(canvas, foot, x + offset, y + offset * 0.4, 1.9, 2.3, BROWN, 0.55)
        close(canvas, foot - 1, foot_x + 1, 12, 3)
    return draw


def grey_willow(seed):
    """Le saule cendré : un buisson rond, vert tendre et gris, sur plusieurs tiges qui se voient au pied."""
    def draw(canvas):
        rng = np.random.default_rng(seed)
        foot_x, foot = SALLOW_W * CELL / 2, SALLOW_FOOT * CELL
        for offset in (-9, 9, -3, 4):
            trunk(canvas, foot, bezier((foot_x + offset * 0.5, foot - 1), (foot_x + offset, foot - 10), (foot_x + offset * 1.7, foot - 22)), 3.8, 2.4, BROWN, seed, 0.6)
        for x, y, rx, ry, light in ((0, 45, 13, 10, 0.58), (-15, 37, 12, 10, 0.56), (15, 36, 12, 10, 0.44), (0, 31, 14, 11, 0.52),
                                    (-16, 24, 11, 8.5, 0.46), (16, 23, 11, 8.5, 0.36), (0, 19, 11, 8, 0.42)):
            clump(canvas, foot, foot_x + x + rng.uniform(-1.5, 1.5), foot - y + rng.uniform(-1, 1), rx, ry, SALLOW, rng, light, 3.0)
        close(canvas, foot - 1, foot_x + 1, 17, 3.2)
    return draw


PIECES = [
    Piece("marsh_pollard_willow_a", WILLOW_W, WILLOW_H, WILLOW_W / 2, WILLOW_FOOT, False, pollard_willow(701, 4)),
    Piece("marsh_pollard_willow_b", WILLOW_W, WILLOW_H, WILLOW_W / 2, WILLOW_FOOT, False, pollard_willow(709, -3)),
    Piece("marsh_alder_a", ALDER_W, ALDER_H, ALDER_W / 2, ALDER_FOOT, False, alder(721, 3)),
    Piece("marsh_alder_b", ALDER_W, ALDER_H, ALDER_W / 2, ALDER_FOOT, False, alder(727, -2)),
    Piece("marsh_grey_willow_a", SALLOW_W, SALLOW_H, SALLOW_W / 2, SALLOW_FOOT, False, grey_willow(741)),
    Piece("marsh_grey_willow_b", SALLOW_W, SALLOW_H, SALLOW_W / 2, SALLOW_FOOT, False, grey_willow(747)),
]
