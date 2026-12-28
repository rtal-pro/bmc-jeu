"""Ce qui reste d'un décor cassé, coupé ou fouillé (D39, src/core/harvest.js), et les éclats qui volent. On marche sur les
restes : ils sont bas et sans relief marqué. Nommés remains_<reste> ; les éclats, shard_<matière>.
"""
import numpy as np
from kit.canvas import outline
from kit.strokes import bezier, contact_shadow, ellipse, segment
from pieces import Piece
from pieces.items import dome, line, shape, vivid


def grounded(draw, shadow=11.0):
    def painted(canvas):
        draw(canvas)
        contact_shadow(canvas, ellipse(canvas, 16, 26, shadow, 3.6)[0], 70)
    return painted


# Les planches tombées : (x, y, angle, demi-longueur), chacune cernée à part pour se lire dans le tas.
FALLEN = ((9, 21, 0.3, 5.5), (22, 20, -0.5, 6.0), (15, 25, 0.1, 7.0), (24, 26, 0.7, 4.5), (7, 26, -0.6, 4.0), (16, 18, -0.2, 5.0),
          (20, 23, 1.3, 4.0), (11, 17, 0.9, 4.0))


def boards(count, ramp):
    def draw(canvas):
        for index, (x, y, angle, reach) in enumerate(FALLEN[:count]):
            dx, dy = np.cos(angle) * reach, np.sin(angle) * reach * 0.6
            outline(canvas, line(canvas, segment((x - dx, y - dy), (x + dx, y + dy)), 3.4, ramp, 0.12 * (index % 3) - 0.05))
    return grounded(draw)


def barrel(canvas):
    boards(6, "oak")(canvas)
    line(canvas, bezier((6, 24), (15, 16), (26, 23)), 1.6, "slate", 0.1)
    line(canvas, bezier((6, 24), (15, 30), (26, 23)), 1.6, "slate", 0.0)


def stubble(ramp, tip, water=False):
    """Une touffe coupée ras : des chaumes courts, leur coupe claire."""
    def draw(canvas):
        rng = np.random.default_rng(len(ramp))
        for index in range(7):
            x, y = 6 + index * 3.2 + rng.random(), 23 + (index * 3) % 5
            tall = 4 + rng.random() * 3
            stalk = line(canvas, segment((x, y), (x + rng.random() * 2 - 1, y - tall)), 1.8, ramp, rng.random() * 0.3 - 0.1)
            outline(canvas, stalk)
            line(canvas, segment((x, y - tall), (x + 1, y - tall)), 1.2, tip, 0.2)
        if not water:
            contact_shadow(canvas, ellipse(canvas, 16, 27, 11, 2.6)[0], 60)
    return draw


def faggots(canvas):
    for y, start in ((24, 5), (26, 12), (22, 15)):
        line(canvas, segment((start, y), (start + 13, y - 2)), 1.8, "bark", 0.1, 1.0)
    line(canvas, bezier((8, 27), (14, 22), (20, 27)), 1.4, "straw", 0.1)
    outline(canvas, canvas.rgba[..., 3] > 0)


def strewn(canvas):
    rng = np.random.default_rng(3)
    for _ in range(26):
        x, y = 4 + rng.random() * 24, 19 + rng.random() * 9
        line(canvas, segment((x, y), (x + rng.random() * 7 - 3, y + rng.random() * 3 - 1.5)), 1.2, "straw", rng.random() * 0.4 - 0.2)


def shard(kind):
    def draw(canvas):
        if kind == "wood":
            shape(canvas, [(2, 6), (11, 2), (13, 5), (4, 10)], "wood", 0.1)
        elif kind == "leaf":
            line(canvas, bezier((2, 11), (5, 3), (12, 3)), 3.0, "leaf", 0.15, 1.0)
        elif kind == "hay":
            line(canvas, segment((2, 10), (12, 4)), 1.6, "straw", 0.15)
            line(canvas, segment((3, 4), (9, 11)), 1.4, "straw", -0.1)
        else:
            dome(canvas, 7, 7, 4.0, 3.4, "mud", 0.0, 0.1)
        outline(canvas, canvas.rgba[..., 3] > 0)
    return draw


REMAINS = {"crate": boards(5, "wood"), "crates": boards(8, "wood"), "barrel": barrel, "reeds": stubble("leaf", "straw", True),
           "flowers": stubble("rush", "fern"), "faggots": grounded(faggots), "hay": grounded(strewn, 9.0)}
def lively(draw):
    def painted(canvas):
        draw(canvas)
        vivid(canvas, 1.2, 1.05)
    return painted


PIECES = [Piece(f"remains_{name}", 1, 1, 0.5, 0.93, False, lively(draw), group="remains") for name, draw in REMAINS.items()]
PIECES += [Piece(f"shard_{kind}", 0.5, 0.5, 0.25, 0.25, False, lively(shard(kind)), group="shard") for kind in ("wood", "leaf", "hay", "mud")]
