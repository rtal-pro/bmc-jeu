"""Les légumes des potagers du marais (lot 4, tâche 20 ; cahier : « aux potagers : carottes, choux-fleurs, poireaux,
salades, potirons »). Le maraîchage est le métier du marais audomarois : ses planches sont cultivées en rangs serrés,
entre deux allées de terre.

Une pièce est un bout de rang d'une case : deux ou trois légumes sur leur butte de terre sombre, vus de trois quarts ;
l'arrosoir attend au bout d'un rang.
Dans le trait des bestioles de combat depuis D53 (kit/vivid.py). On marche dans les rangs (D24), et la serpe les coupe.
"""
import numpy as np
from kit.canvas import CELL, outline, to_ramp, to_ramps
from kit.charter import RAMPS, VIVID
from kit.strokes import bezier, contact_shadow, ellipse, stroke
from kit.vivid import blob, close, lay, ribbon, stem
from pieces import Piece
from pieces.marsh_plants import UP
from pieces.opal_plants import standing

ROW_FOOT = CELL - 4                   # le pied des légumes, en points
LIME, SEA, SOIL, WHITE = (VIVID[name] for name in ("lime", "sea_green", "soil", "white"))
CREAM, BROWN, ORANGE, RED = (VIVID[name] for name in ("cream", "brown", "orange", "red"))
STEEL, BLUE, GOLD = (VIVID[name] for name in ("steel", "blue", "gold"))
GLAUCOUS = [RAMPS["marram"], RAMPS["fen_cool"], RAMPS["scrub"]]


def row(canvas):
    """La butte du rang, en tons francs ; rend le pied des légumes."""
    foot = ROW_FOOT
    mask, major, minor = ellipse(canvas, 16, foot - 1, 15.4, 4)
    lay(canvas, foot, mask, SOIL, 0.45 - 0.3 * minor + 0.18 * (((canvas.xs // 2) * 5 + (canvas.ys // 1) * 3) % 7 == 0), line=False)
    return foot


def carrots(canvas):
    foot = row(canvas)
    for x in (7, 25, 16):
        for tip, top in ((-6, 9), (6, 9), (-3, 13), (3, 13), (0, 15)):
            ex, ey = np.clip(x + tip, 2, 30), foot - 4 - top
            ribbon(canvas, foot, (x, foot - 4), (x + tip * 0.3, ey + 3), (ex, ey), 1.4, LIME, 0.6, "stem")
            for at in (0.55, 0.8, 1.0):
                blob(canvas, foot, x + (ex - x) * at, foot - 4 + (ey - foot + 4) * at, 1.9, 1.5, LIME, 0.62, line=at == 1.0)
        blob(canvas, foot, x, foot - 2.6, 3.2, 3.0, ORANGE, 0.6)
        canvas.paint(ellipse(canvas, x + 0.6, foot - 1.5, 1.5, 0.5)[0], ORANGE[1])
    close(canvas, foot, rx=15, ry=4)


def cauliflowers(canvas):
    foot = row(canvas)
    for x in (8.5, 23.5):
        for tip, top in ((-6.5, 9), (6.5, 9), (-4, 15), (4, 15), (0, 17)):
            ribbon(canvas, foot, (x, foot - 2), (x + tip * 1.2, foot - top * 0.6), (x + tip * 0.9, foot - top), 6.0, SEA, 0.5)
        for dx, dy, size in ((-2.6, -9, 2.8), (2.6, -9, 2.8), (0, -11, 2.8), (0, -7.6, 3.0)):
            blob(canvas, foot, x + dx, foot + dy, size, size * 0.9, CREAM, 0.66)
        for side in (-1, 1):
            ribbon(canvas, foot, (x, foot - 1), (x + side * 6, foot - 2), (x + side * 5.6, foot - 9), 5.0, SEA, 0.62)
    close(canvas, foot, rx=15, ry=4)


def leeks(canvas):
    foot = row(canvas)
    for x in (5.5, 26.5, 16):
        for tip, top in ((-5.4, 13), (5.4, 13), (-3, 20), (3, 20)):  # l'éventail plat, bleu-vert
            ribbon(canvas, foot, (x, foot - 7), (x + tip * 0.25, foot - top), (np.clip(x + tip, 1.5, 30.5), foot - top - 1), 3.2, SEA, 0.58, "sword")
        ribbon(canvas, foot, (x, foot - 1), (x, foot - 4), (x, foot - 7.5), 4.0, WHITE, 0.62, "stem")
        canvas.paint(ellipse(canvas, x, foot - 8, 1.8, 1.0)[0], LIME[5])
    close(canvas, foot, rx=15, ry=4)


def lettuces(canvas):
    foot = row(canvas)
    purple = VIVID["lettuce_red"]
    for x, ramp in ((7, LIME), (25, LIME), (16, purple)):
        for dx, dy, size in ((-4, -4, 3.2), (4, -4, 3.2), (-3, -7.6, 3.2), (3, -7.6, 3.2), (0, -9, 3.0), (-2, -4, 3.2), (2, -4, 3.2), (0, -6, 2.8)):
            blob(canvas, foot, np.clip(x + dx, 4, 28), foot + dy, size, size * 0.85, ramp, 0.6)
        canvas.paint(ellipse(canvas, x, foot - 6.4, 1.2, 0.8)[0], ramp[-1])
    close(canvas, foot, rx=15, ry=4)


def pumpkins(canvas):
    foot = row(canvas)
    for x, y, reach in ((6.5, 12, 5.2), (25.5, 11, 5.4), (16, 17, 5.2)):
        blob(canvas, foot, x, foot - y, reach, reach * 0.8, LIME, 0.5)
        stem(canvas, foot, [(x, foot - y + 3), (x, foot - y - 3)], LIME, 1.0, 0.9)
    for dx, rx in ((-6, 4), (6, 4), (-3, 4.2), (3, 4.2), (0, 3.6)):                         # les côtes
        blob(canvas, foot, 16 + dx, foot - 5.4, rx, 6.2 - abs(dx) * 0.16, ORANGE, 0.56 - 0.02 * dx, contrast=0.35)
    ribbon(canvas, foot, (16, foot - 10.5), (16, foot - 14), (19.5, foot - 14.5), 2.4, LIME, 0.5, "stem")
    canvas.paint(ellipse(canvas, 12.5, foot - 8, 1.2, 1.7)[0], ORANGE[4])
    for x, y in ((5, 3), (27, 3)):
        blob(canvas, foot, x, foot - y, 3.8, 2.8, LIME, 0.62)
    close(canvas, foot, rx=15, ry=4)


def beans(canvas):
    foot = row(canvas)
    for x, tip in ((5, 14), (27, 18), (16, 16)):                # le tipi de saule, ouvert
        ribbon(canvas, foot, (x, foot - 1), ((x + tip) / 2, foot - 13), (tip, foot - 26), 1.8, BROWN, 0.85, "stem")
    for x, y, size in ((6, 5, 3.6), (27, 6, 3.6), (9, 12, 3.4), (22, 14, 3.4), (16, 8, 3.4), (12, 19, 3.2), (20, 21, 3.0), (15.5, 25, 2.8)):
        for side in (-1, 1):                                    # la feuille en cœur
            ribbon(canvas, foot, (x + side * 1.4, foot - y - 2), (x + side * size, foot - y - 0.4), (x, foot - y + size), size, LIME, 0.62 - 0.08 * side, line=side < 0)
    for x, y in ((11, 8), (24, 10), (16, 14), (18, 18)):
        blob(canvas, foot, x, foot - y, 1.9, 1.7, RED, 0.62)
        canvas.paint(ellipse(canvas, x - 0.6, foot - y - 0.6, 0.7, 0.6)[0], RED[4])
    close(canvas, foot, rx=15, ry=4)


def watering_can(canvas):
    """L'arrosoir bleu au bout du rang : un corps rond et trapu, une grosse anse, un long bec, sa pomme d'or, posé sur la butte."""
    row(canvas)
    foot = ROW_FOOT
    ribbon(canvas, foot, (7, foot - 12), (13, foot - 34), (20, foot - 12), 2.6, STEEL, 0.6, "stem")
    ribbon(canvas, foot, (18, foot - 4), (23, foot - 7), (27, foot - 15), 3.6, BLUE, 0.6, "stem")
    blob(canvas, foot, 27.4, foot - 16.4, 3.4, 2.6, GOLD, 0.62)
    body = (np.abs(canvas.xs + 0.5 - 13) < 7.5) & (canvas.ys + 0.5 > foot - 13) & (canvas.ys + 0.5 <= foot)
    lay(canvas, foot, body, BLUE, 0.66 - 0.035 * (canvas.xs - 9))
    lay(canvas, foot, body & (np.abs(canvas.ys - foot + 6) < 1.5), GOLD, 0.6)
    blob(canvas, foot, 13, foot - 13, 7.5, 2.6, STEEL, 0.62)
    canvas.paint(ellipse(canvas, 13, foot - 12.8, 4.6, 1.2)[0], BLUE[0])
    close(canvas, foot, rx=14, ry=3)


PIECES = [
    Piece("marsh_carrots", 1, 1, 0.5, ROW_FOOT / CELL, False, carrots),
    Piece("marsh_cauliflowers", 1, 1, 0.5, ROW_FOOT / CELL, False, cauliflowers),
    Piece("marsh_leeks", 1, 1, 0.5, ROW_FOOT / CELL, False, leeks),
    Piece("marsh_lettuces", 1, 1, 0.5, ROW_FOOT / CELL, False, lettuces),
    Piece("marsh_pumpkins", 1, 1, 0.5, ROW_FOOT / CELL, False, pumpkins),
    Piece("marsh_beans", 1, 1, 0.5, ROW_FOOT / CELL, False, beans),
    Piece("marsh_watering_can", 1, 1, 0.5, ROW_FOOT / CELL, False, watering_can),
]
