"""Ce qui reste d'un décor cassé, coupé ou fouillé (D39, levels/<zone>/harvest.json), et les éclats qui volent. On marche sur les
restes : ils sont bas et sans relief marqué. Nommés remains_<reste> ; les éclats, shard_<matière>.
Dessinés comme les bestioles de combat (D57) : de gros morceaux ronds, cernés, en aplats francs.
"""
import numpy as np
from kit.charter import VIVID
from kit.strokes import ellipse
from kit.vivid import blob, close, ribbon
from pieces import Piece
from pieces.marsh_objects_vivid import plank

TIMBER, BROWN, STEEL, GOLD, LIME, DEEP, SOIL, RED = (VIVID[name] for name in ("timber", "brown", "steel", "gold", "lime", "deep_green", "soil", "red"))
FOOT = 27

# Les planches tombées : (x, y, angle, demi-longueur), chacune cernée à part pour se lire dans le tas.
FALLEN = ((8, 20, 0.3, 5.5), (23, 19, -0.5, 6.0), (15, 25, 0.1, 7.5), (25, 25, 0.7, 4.5), (6, 25, -0.6, 4.0), (16, 17, -0.2, 5.0),
          (20, 22, 1.3, 4.0), (11, 16, 0.9, 4.0))


def boards(count, ramp, other):
    def draw(canvas):
        for index, (x, y, angle, reach) in enumerate(FALLEN[:count]):
            dx, dy = np.cos(angle) * reach, np.sin(angle) * reach * 0.6
            plank(canvas, FOOT, (x - dx, y - dy), (x + dx, y + dy), 4.4, other if index % 3 == 1 else ramp, 0.6)
            canvas.paint(ellipse(canvas, x + dx * 0.8, y + dy * 0.8, 0.6, 0.6)[0], STEEL[4])
        close(canvas, FOOT, 16, 12, 2.6)
    return draw


def barrel(canvas):
    """Des douves éparpillées, un cercle de fer tordu, le couvercle rond."""
    for x, y, angle, reach in FALLEN[:5]:
        dx, dy = np.cos(angle) * reach, np.sin(angle) * reach * 0.6
        plank(canvas, FOOT, (x - dx, y - dy), (x + dx, y + dy), 4.6, BROWN, 0.62)
    ribbon(canvas, FOOT, (6, 24), (13, 12), (27, 20), 2.4, STEEL, 0.6, "stem")
    blob(canvas, FOOT, 19, 23, 5.4, 3.4, TIMBER, 0.66)
    close(canvas, FOOT, 16, 12, 2.6)


def stubble(ramp, tip, water=False):
    """Une touffe coupée ras : cinq gros chaumes, leur coupe claire et ronde."""
    def draw(canvas):
        for x, y, tall in ((11, 22, 6), (21, 22, 7), (7, 25, 5), (16, 25.4, 8), (25, 25.4, 5)):
            ribbon(canvas, FOOT, (x, y), (x + 2.6, y - 2), (x + 4.4, y - 0.6), 2.4, ramp, 0.5)
            plank(canvas, FOOT, (x, y), (x, y - tall), 4, ramp, 0.55)
            blob(canvas, FOOT, x, y - tall - 0.6, 2, 1.4, tip, 0.75, contrast=0.2)
        close(canvas, FOOT - 1, 16, 12, 2.4, water)
    return draw


def faggots(canvas):
    for start, end, ramp in (((5, 20), (20, 17), BROWN), ((12, 25), (28, 21), TIMBER), ((4, 26), (17, 22), BROWN), ((17, 27), (28, 26), LIME)):
        plank(canvas, FOOT, start, end, 3, ramp, 0.58)
    ribbon(canvas, FOOT, (9, 19), (14, 29), (20, 23), 2, RED, 0.55, "stem")
    close(canvas, FOOT, 16, 12, 2.4)


def strewn(canvas):
    for x, y, lean in ((6, 23, -4), (12, 19, -3), (20, 19, 3), (25, 23, 5), (9, 26, -5), (22, 26, 4), (16, 23, 1), (15, 26, -2)):
        for side in (-1, 1):
            ribbon(canvas, FOOT, (x - lean * 0.6, y + 1.4), (x, y - 2), (x + lean + side * 1.6, y + side * 1.4), 3.2, GOLD, 0.6 + 0.08 * side)
    close(canvas, FOOT, 16, 12, 2.4)


def shard(kind):
    def draw(canvas):
        if kind == "wood":
            plank(canvas, 12, (4, 10), (12, 5), 5, BROWN, 0.62)
        elif kind == "leaf":
            ribbon(canvas, 12, (2, 12), (5, 3), (13, 3), 6, LIME, 0.6)
        elif kind == "hay":
            ribbon(canvas, 12, (3, 11), (8, 6), (13, 4), 3.4, GOLD, 0.6)
            ribbon(canvas, 12, (3, 4), (6, 7), (11, 12), 3, GOLD, 0.5)
        else:
            blob(canvas, 12, 7.5, 8, 4.8, 4, SOIL, 0.55)
        close(canvas, 60, 8, 1, 1)
    return draw


REMAINS = {"crate": boards(5, TIMBER, BROWN), "crates": boards(8, TIMBER, BROWN), "barrel": barrel, "reeds": stubble(LIME, GOLD, True),
           "flowers": stubble(DEEP, LIME), "faggots": faggots, "hay": strewn}
PIECES = [Piece(f"remains_{name}", 1, 1, 0.5, 0.93, False, draw, group="remains") for name, draw in REMAINS.items()]
PIECES += [Piece(f"shard_{kind}", 0.5, 0.5, 0.25, 0.25, False, shard(kind), group="shard") for kind in ("wood", "leaf", "hay", "mud")]
