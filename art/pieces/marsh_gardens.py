"""Les légumes des potagers du marais (lot 4, tâche 20 ; cahier : « aux potagers : carottes, choux-fleurs, poireaux,
salades, potirons »). Le maraîchage est le métier du marais audomarois : ses planches sont cultivées en rangs serrés,
entre deux allées de terre.

Une pièce est un bout de rang d'une case : deux ou trois légumes sur leur butte de terre sombre, vus de trois quarts ;
l'arrosoir de zinc attend au bout d'un rang.
Les rangs bloquent ; les allées se traversent (art/maps/flora.py).
"""
import numpy as np
from kit.canvas import CELL, outline, to_ramp, to_ramps
from kit.charter import RAMPS
from kit.strokes import bezier, contact_shadow, dome_normal, ellipse, stroke
from pieces import Piece
from pieces.marsh_plants import UP, leaf_blade
from pieces.opal_plants import standing

ROW_FOOT = CELL - 4                   # le pied des légumes, en points
LEAF_GREENS = [RAMPS["meadow_cool"], RAMPS["meadow"], RAMPS["meadow_warm"]]
GLAUCOUS = [RAMPS["marram"], RAMPS["fen_cool"], RAMPS["scrub"]]


def ridge(canvas):
    """La butte du rang : une bande de terre sombre et fraîche, ameublie en mottes."""
    mound, major, minor = ellipse(canvas, 16, ROW_FOOT - 1, 16, 4)
    lumps = np.mod(canvas.xs * 7 + canvas.ys * 3, 5) == 0
    canvas.paint(mound, to_ramp(0.35 - 0.25 * minor + 0.12 * lumps, RAMPS["fen_earth"]), normal=dome_normal(major * 0.3, minor),
                 height=1)


def round_leaf(canvas, x, y, width, height, angle, value, ramps, hue):
    leaf, major, minor = ellipse(canvas, x, y, width, height, angle)
    canvas.paint(leaf, to_ramps(value + 0.25 * (minor < 0) - 0.15 * (major > 0.4), ramps, np.full(leaf.shape, hue)),
                 normal=dome_normal(major, minor), height=standing(canvas, ROW_FOOT))
    return leaf


def carrots(seed):
    """Les carottes : des fanes plumeuses vert vif, et l'épaule orange qui sort de terre."""
    def draw(canvas):
        rng = np.random.default_rng(seed)
        ridge(canvas)
        for x in (7, 16, 25):
            shoulder, major, minor = ellipse(canvas, x, ROW_FOOT - 2, 2.2, 1.6)
            canvas.paint(shoulder, to_ramp(0.55 - 0.3 * major, RAMPS["shell_orange"]), normal=dome_normal(major, minor), height=2)
            for _ in range(9):
                tip = leaf_blade(canvas, x + rng.uniform(-1, 1), ROW_FOOT - 3, rng.uniform(-7, 7), rng.uniform(9, 15), rng.uniform(-2, 2),
                                 1.0, 0.15 + rng.uniform(0, 0.1), rng.uniform(0.5, 1), LEAF_GREENS)
                fern, _, _ = ellipse(canvas, tip[0], tip[1] + 2, 1.6, 2.2)
                canvas.paint(fern & (np.mod(canvas.xs + canvas.ys, 2) == 0), RAMPS["meadow"][5])
    return draw


def cauliflowers(seed):
    """Les choux-fleurs : de grandes feuilles bleu-vert dressées qui couvent la pomme blanche grenue."""
    def draw(canvas):
        rng = np.random.default_rng(seed)
        ridge(canvas)
        for x in (9, 23):
            for angle in (-1.1, -0.5, 0.5, 1.1):
                round_leaf(canvas, x + np.sin(angle) * 5, ROW_FOOT - 7 - 3 * np.cos(angle), 3.4, 6.5, angle, 0.25, GLAUCOUS, rng.uniform(0, 1))
            curd, major, minor = ellipse(canvas, x, ROW_FOOT - 9, 4.2, 3.2)
            grain = np.mod(canvas.xs * 3 + canvas.ys * 5, 4) == 0
            canvas.paint(curd, to_ramp(0.6 - 0.3 * (major + minor) / 2 + 0.1 * grain, RAMPS["chalk_warm"]), normal=dome_normal(major, minor),
                         height=standing(canvas, ROW_FOOT))
            for angle in (-0.25, 0.25):                              # deux feuilles devant la pomme
                round_leaf(canvas, x + angle * 14, ROW_FOOT - 5, 3.0, 5.0, angle * 2.5, 0.38, GLAUCOUS, 0.4)
            outline(canvas, curd)
    return draw


def leeks(seed):
    """Les poireaux : des fûts blancs buttés, des feuilles bleu-vert en éventail plat qui retombent."""
    def draw(canvas):
        rng = np.random.default_rng(seed)
        ridge(canvas)
        for x in (5, 12, 19, 26):
            shaft, _ = stroke(canvas, bezier((x, ROW_FOOT - 1), (x, ROW_FOOT - 5), (x, ROW_FOOT - 9)), 2.6, 2.2)
            canvas.paint(shaft, to_ramp(0.75 - 0.3 * (canvas.xs > x), RAMPS["chalk_cool"]), normal=UP, height=standing(canvas, ROW_FOOT))
            for side in (-1, 1, -1, 1):
                leaf_blade(canvas, x, ROW_FOOT - 8, side * rng.uniform(4, 8), rng.uniform(9, 15), side * rng.uniform(2, 4), 2.0,
                           0.15 + rng.uniform(0, 0.12), rng.uniform(0, 0.6), GLAUCOUS)
    return draw


def lettuces(seed):
    """Les salades : des rosettes rondes vert tendre, les feuilles frisées, une rouge dans le rang."""
    def draw(canvas):
        rng = np.random.default_rng(seed)
        ridge(canvas)
        for index, x in enumerate((7, 16, 25)):
            red = index == 1
            ramps = [RAMPS["meadow_warm"], RAMPS["meadow"]] if not red else [RAMPS["earth_red"], RAMPS["meadow_warm"]]
            for ring, (count, reach) in enumerate(((7, 3.4), (5, 1.8), (1, 0))):
                for leaf in range(count):
                    angle = leaf * 2 * np.pi / max(count, 1) + rng.uniform(-0.3, 0.3)
                    round_leaf(canvas, x + np.cos(angle) * reach, ROW_FOOT - 5 + np.sin(angle) * reach * 0.6 - ring,
                               2.6 - 0.4 * ring, 2.0 - 0.2 * ring, angle, 0.3 + 0.15 * ring, ramps, rng.uniform(0, 0.6))
    return draw


def pumpkins(seed):
    """Les potirons : un gros fruit orange côtelé sous de grandes feuilles rondes, la vrille de la tige."""
    def draw(canvas):
        rng = np.random.default_rng(seed)
        ridge(canvas)
        for x, y, angle in ((6, ROW_FOOT - 8, -0.4), (26, ROW_FOOT - 9, 0.5), (16, ROW_FOOT - 12, 0.0)):
            round_leaf(canvas, x, y, 5.5, 4.0, angle, 0.22, LEAF_GREENS, rng.uniform(0, 1))
        fruit, major, minor = ellipse(canvas, 16, ROW_FOOT - 5, 6.5, 4.6)
        ribs = np.abs(np.mod(major * 3 + 0.5, 1) - 0.5) < 0.12
        canvas.paint(fruit, to_ramp(0.6 - 0.3 * (major + minor) / 2 - 0.18 * ribs, RAMPS["shell_orange"]),
                     normal=dome_normal(major, minor), height=standing(canvas, ROW_FOOT))
        stalk, _ = stroke(canvas, bezier((16, ROW_FOOT - 9), (17, ROW_FOOT - 11), (19, ROW_FOOT - 11)), 1.6)
        canvas.paint(stalk, RAMPS["oak"][2])
        outline(canvas, fruit)
        for x, y, angle in ((10, ROW_FOOT - 2, -0.3), (23, ROW_FOOT - 2, 0.3)):
            round_leaf(canvas, x, y, 4.5, 3.0, angle, 0.35, LEAF_GREENS, rng.uniform(0, 1))
    return draw


def beans(seed):
    """Les haricots à rames : des tuteurs de saule en tipi, des feuilles en cœur, des fleurs rouge vif."""
    def draw(canvas):
        rng = np.random.default_rng(seed)
        ridge(canvas)
        poles = []
        for x, lean in ((6, 5), (26, -5), (14, 2), (18, -2)):
            pole, _ = stroke(canvas, bezier((x, ROW_FOOT - 1), (x + lean * 0.5, ROW_FOOT - 15), (x + lean, ROW_FOOT - 28)), 1.4, 1.0)
            canvas.paint(pole, to_ramp(0.55 - 0.25 * (lean < 0), RAMPS["oak"]), normal=UP, height=standing(canvas, ROW_FOOT))
            poles.append((x, lean))
        for _ in range(16):
            x, lean = poles[int(rng.integers(len(poles)))]
            at = rng.uniform(0.1, 0.9)
            round_leaf(canvas, x + lean * at + rng.uniform(-2, 2), ROW_FOOT - 1 - 27 * at, 2.2, 1.8, rng.uniform(-1, 1), 0.3,
                       LEAF_GREENS, rng.uniform(0, 1))
        for _ in range(6):
            x, lean = poles[int(rng.integers(len(poles)))]
            at = rng.uniform(0.3, 0.9)
            flower = ellipse(canvas, x + lean * at + 1.5, ROW_FOOT - 1 - 27 * at, 1.1, 0.9)[0]
            canvas.paint(flower, RAMPS["geranium"][2])
        contact_shadow(canvas, ellipse(canvas, 16, ROW_FOOT, 13, 2)[0], alpha=60)
    return draw


def watering_can(canvas):
    """L'arrosoir de zinc au bout du rang : un corps rond, une anse, un long bec et sa pomme percée, posé sur la butte."""
    ridge(canvas)
    contact_shadow(canvas, ellipse(canvas, 15, ROW_FOOT, 8, 2)[0], alpha=90)
    zinc = [RAMPS["chalk_cool"], RAMPS["stone"]]
    body = (np.abs(canvas.xs + 0.5 - 13) < 6.5) & (canvas.ys + 0.5 > ROW_FOOT - 13) & (canvas.ys + 0.5 <= ROW_FOOT)
    round_x = (canvas.xs + 0.5 - 13) / 6.5
    canvas.paint(body, to_ramps(0.62 - 0.4 * round_x + 0.1 * (np.mod(canvas.ys, 4) == 0), zinc, np.full(body.shape, 0.3)),
                 normal=np.stack([round_x, np.zeros_like(round_x), np.sqrt(np.clip(1 - round_x ** 2, 0, 1))], -1), height=standing(canvas, ROW_FOOT))
    top, major, minor = ellipse(canvas, 13, ROW_FOOT - 13, 6.5, 2)
    canvas.paint(top, to_ramp(0.35 + 0.3 * minor, RAMPS["stone"]), normal=UP, height=13)
    handle, _ = stroke(canvas, bezier((8, ROW_FOOT - 13), (13, ROW_FOOT - 22), (18, ROW_FOOT - 13)), 1.2)
    canvas.paint(handle, to_ramp(0.5, RAMPS["stone"]), normal=UP, height=18)
    spout, along = stroke(canvas, bezier((18, ROW_FOOT - 4), (23, ROW_FOOT - 10), (27, ROW_FOOT - 16)), 1.6, 1.0)
    canvas.paint(spout, to_ramp(0.6 - 0.2 * along, RAMPS["chalk_cool"]), normal=UP, height=12)
    rose, major, minor = ellipse(canvas, 28, ROW_FOOT - 17, 2.2, 1.6)
    canvas.paint(rose, to_ramp(0.55 - 0.3 * major + 0.2 * (np.mod(canvas.xs + canvas.ys, 2) == 0), RAMPS["iron"]), normal=UP, height=16)
    outline(canvas, body | top | handle | spout | rose)


PIECES = [
    Piece("marsh_carrots", 1, 1, 0.5, ROW_FOOT / CELL, False, carrots(801)),
    Piece("marsh_cauliflowers", 1, 1, 0.5, ROW_FOOT / CELL, False, cauliflowers(811)),
    Piece("marsh_leeks", 1, 1, 0.5, ROW_FOOT / CELL, False, leeks(821)),
    Piece("marsh_lettuces", 1, 1, 0.5, ROW_FOOT / CELL, False, lettuces(831)),
    Piece("marsh_pumpkins", 1, 1, 0.5, ROW_FOOT / CELL, False, pumpkins(841)),
    Piece("marsh_beans", 1, 1, 0.5, ROW_FOOT / CELL, False, beans(851)),
    Piece("marsh_watering_can", 1, 1, 0.5, ROW_FOOT / CELL, False, watering_can),
]
