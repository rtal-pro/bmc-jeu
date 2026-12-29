"""Les objets que Quinquin ramasse (D39) : une petite image d'une case par objet de levels/*/items.json, nommée item_<id>. Elle
sert au sol, au-dessus de sa tête quand il la brandit, et dans le sac.
"""
import numpy as np
from kit.canvas import outline, shade, to_ramp
from kit.charter import RAMPS
from kit.strokes import bezier, dome_normal, ellipse, segment, stroke
from pieces import Piece

FLAT = (-0.3, -0.4, 0.85)


def tone(normal, ramp, shift=0.0):
    return to_ramp(np.clip(shade(normal[..., 0], normal[..., 1], normal[..., 2]) + shift, 0, 1), RAMPS[ramp])


def dome(canvas, x, y, radius_x, radius_y, ramp, angle=0.0, shift=0.0):
    mask, major, minor = ellipse(canvas, x, y, radius_x, radius_y, angle)
    normal = dome_normal(major * np.cos(angle) - minor * np.sin(angle), major * np.sin(angle) + minor * np.cos(angle))
    canvas.paint(mask, tone(normal, ramp, shift), normal=normal, height=np.clip(28 - canvas.ys, 0, 28))
    return mask


def line(canvas, points, width, ramp, shift=0.0, end=None):
    mask, _ = stroke(canvas, points, width, end)
    normal = np.broadcast_to(np.array(FLAT), mask.shape + (3,)).copy()
    canvas.paint(mask, tone(normal, ramp, shift), normal=normal, height=np.clip(28 - canvas.ys, 0, 28))
    return mask


def shape(canvas, points, ramp, shift=0.0):
    """Un polygone convexe plein, ses points dans le sens des aiguilles d'une montre."""
    mask = np.ones(canvas.xs.shape, bool)
    for (x0, y0), (x1, y1) in zip(points, points[1:] + points[:1]):
        mask &= (x1 - x0) * (canvas.ys + 0.5 - y0) - (y1 - y0) * (canvas.xs + 0.5 - x0) >= 0
    normal = np.broadcast_to(np.array(FLAT), mask.shape + (3,)).copy()
    grain = 0.08 * np.sin(canvas.xs * 0.9 + canvas.ys * 2.1)
    canvas.paint(mask, to_ramp(np.clip(shade(*FLAT) + shift + grain, 0, 1), RAMPS[ramp]), normal=normal, height=np.clip(28 - canvas.ys, 0, 28))
    return mask


def dot(canvas, x, y, ramp, step, width=1, height=1):
    canvas.rgba[int(y):int(y) + height, int(x):int(x) + width, :3] = RAMPS[ramp][step]
    canvas.rgba[int(y):int(y) + height, int(x):int(x) + width, 3] = 255


INK = (26, 18, 34)                       # le cerne des bestioles et du labo de combat (la DA attendue, D39)


def vivid(canvas, saturation=1.32, light=1.1):
    """Les couleurs franches de la DA : la teinte s'écarte du gris, les clairs montent, les ombres restent."""
    seen = canvas.rgba[..., 3] > 0
    colour = canvas.rgba[seen, :3].astype(float)
    grey = colour @ np.array((0.3, 0.59, 0.11))
    lifted = grey[:, None] + (colour - grey[:, None]) * saturation
    canvas.rgba[seen, :3] = np.clip(lifted * (1 + (light - 1) * (grey[:, None] / 255) * 2), 0, 255).astype(np.uint8)


def glint(canvas):
    """Le reflet blanc, en haut à gauche de la matière : deux points là où elle est la plus claire."""
    ys, xs = np.nonzero(canvas.rgba[..., 3] > 0)
    inside = [(x, y) for x, y in zip(xs, ys) if 2 < x < 29 and 2 < y < 29 and (canvas.rgba[y - 1:y + 2, x - 1:x + 2, 3] > 0).all()]
    if inside:
        x, y = min(inside, key=lambda point: point[0] + 1.6 * point[1] - canvas.rgba[point[1], point[0], :3].sum() / 60)
        canvas.rgba[y, x:x + 2, :3] = 255
        canvas.rgba[y + 1, x, :3] = (255, 252, 226)


def finished(draw, shiny=True):
    def painted(canvas):
        draw(canvas)
        vivid(canvas)
        if shiny:
            glint(canvas)
        solid = canvas.rgba[..., 3] > 0
        outline(canvas, solid)
        ring = (canvas.rgba[..., 3] > 0) & ~solid
        canvas.rgba[ring, :3] = INK
    return painted


def fish(body, belly, fin, length=11.0, depth=4.6, stripes=None, spots=None, forked=True, dorsal=1.0):
    """Un poisson de profil, la tête à gauche : corps, ventre clair, nageoires, œil ; des rayures ou des taches."""
    def draw(canvas):
        x, y = 15.0, 17.0
        tail = x + length
        for side in (-1, 1):
            line(canvas, bezier((tail - 2, y), (tail + 1.5, y + side * 1.5), (tail + 4, y + side * (5 if forked else 3.4))), 2.6, fin, 0.0, 1.4)
        line(canvas, bezier((x - 3, y - depth * 0.8), (x + 2, y - depth - 3.4 * dorsal), (x + 6, y - depth * 0.7)), 2.6, fin, 0.05)
        line(canvas, segment((x + 1, y + depth * 0.7), (x + 4, y + depth + 2)), 2.4, fin, -0.1, 1.2)
        mask = dome(canvas, x, y, length, depth, body, 0.0, 0.1)
        normal = np.broadcast_to(np.array(FLAT), mask.shape + (3,)).copy()
        canvas.paint(mask & (canvas.ys > y + depth * 0.25), tone(normal, belly, 0.18), normal=normal)
        scales = mask & ((canvas.xs + 2 * (canvas.ys % 2)) % 4 == 0) & (canvas.ys <= y + 1) & (canvas.xs > x - length * 0.45)
        canvas.rgba[scales, :3] = np.round(canvas.rgba[scales, :3] * 0.82).astype(np.uint8)
        if stripes:
            bars = mask & ((canvas.xs.astype(int) - 9) % 5 < 2) & (canvas.ys < y + depth * 0.5) & (canvas.xs > 9)
            canvas.rgba[bars, :3] = RAMPS[stripes][1]
        if spots:
            for index in range(9):
                spot_x, spot_y = x - 5 + (index * 5) % 14, y - 2 + (index * 3) % 4
                dot(canvas, spot_x, spot_y, spots, -1, 2, 1)
        gill = x - length * 0.5
        line(canvas, bezier((gill, y - 2.6), (gill + 1.6, y), (gill, y + 2.6)), 1.0, body, -0.35)
        dot(canvas, x - length * 0.76, y - 2, "linen", -1, 2, 2)
        dot(canvas, x - length * 0.76, y - 2, "tar", 0, 1, 2)
    return finished(draw)


def flatfish(ramp, spots):
    def draw(canvas):
        dome(canvas, 15, 17, 11, 7.4, "sand", 0.0, 0.0)
        dome(canvas, 14, 17, 9, 5.6, ramp, 0.0, 0.1)
        line(canvas, segment((25, 17), (29, 17)), 5, ramp, -0.05, 6)
        for index in range(8):
            dot(canvas, 9 + (index * 7) % 13, 13 + (index * 5) % 8, spots, 1, 2, 1)
        dot(canvas, 7, 14, "tar", 0, 2, 2)
        dot(canvas, 10, 13, "tar", 0, 2, 2)
    return finished(draw)


def eel(canvas):
    line(canvas, bezier((5, 11), (16, 3), (19, 14)), 4.4, "olive_cloth", 0.1)
    line(canvas, bezier((19, 14), (21, 25), (8, 24)), 4.2, "olive_cloth", 0.0, 1.6)
    line(canvas, bezier((6, 13), (15, 6), (18, 15)), 1.2, "straw", 0.0)
    dot(canvas, 6, 10, "tar", 0, 2, 2)
    dot(canvas, 6, 10, "linen", -1)


def plank(canvas):
    shape(canvas, [(4, 20), (23, 7), (28, 11), (9, 25)], "wood", 0.1)
    for start, end in (((8, 19), (22, 9.5)), ((10, 22), (25, 11.5))):
        line(canvas, segment(start, end), 1.0, "wood", -0.35)
    for x, y in ((8, 21), (24, 11)):
        dot(canvas, x, y, "iron", 0, 2, 2)


def nail(canvas):
    line(canvas, bezier((10, 9), (17, 13), (22, 24)), 2.6, "stone", 0.0, 1.2)
    line(canvas, segment((7, 11), (13, 6)), 3.0, "stone", 0.15)


def hoop(canvas):
    outer, _, _ = ellipse(canvas, 16, 17, 11.5, 7.5)
    inner, _, _ = ellipse(canvas, 16, 16, 9.0, 5.0)
    ring = outer & ~inner
    normal = np.broadcast_to(np.array(FLAT), ring.shape + (3,)).copy()
    canvas.paint(ring, to_ramp(np.clip(0.35 + 0.4 * (canvas.ys < 15) + 0.2 * np.sin(canvas.xs * 0.6), 0, 1), RAMPS["slate"]), normal=normal, height=np.full(ring.shape, 6))
    for x in (12, 18):
        dot(canvas, x, 22, "stone", -2, 2, 2)


def log(canvas):
    line(canvas, segment((9, 21), (24, 12)), 9.0, "bark", 0.15)
    for shift in (-2, 1):
        line(canvas, segment((11, 20 + shift), (24, 12 + shift)), 1.0, "bark", -0.3)
    dome(canvas, 8, 21, 4.2, 5.0, "straw", 0.5, 0.05)
    dome(canvas, 8, 21, 2.0, 2.6, "wood", 0.5, 0.05)


def bundle(ramps, tie, spread=3.0, width=1.8):
    """Une botte de brins liée au milieu."""
    def draw(canvas):
        for index in range(7):
            across = (index - 3) / 3
            line(canvas, bezier((7 + across * 2, 25 + across), (15, 16), (24 + across * spread, 7 + abs(across) * 1.5 + across * spread)),
                 width, ramps[index % len(ramps)], 0.12 * ((index % 3) - 1), width * 0.7)
        line(canvas, segment((12, 15), (18, 20)), 3.0, tie, 0.0)
    return finished(draw)


def clay(canvas):
    dome(canvas, 16, 20, 11, 6.6, "silt", 0.0, 0.0)
    dome(canvas, 13, 15, 6.4, 5.0, "silt", -0.3, 0.12)
    dome(canvas, 21, 17, 4.6, 3.8, "silt", 0.3, 0.05)
    line(canvas, bezier((8, 21), (14, 23), (20, 20)), 1.0, "silt", -0.4)


def scrap(canvas):
    shape(canvas, [(5, 13), (16, 7), (20, 15), (9, 23)], "brick", -0.05)
    line(canvas, bezier((12, 24), (24, 25), (26, 12)), 3.2, "slate", 0.0)
    outer, _, _ = ellipse(canvas, 21, 21, 5.4, 5.4)
    inner, _, _ = ellipse(canvas, 21, 21, 2.2, 2.2)
    normal = np.broadcast_to(np.array(FLAT), outer.shape + (3,)).copy()
    canvas.paint(outer & ~inner, tone(normal, "brick", 0.15), normal=normal)
    dot(canvas, 10, 14, "ochre", 1, 3, 2)


def down(canvas):
    for x, y, size in ((11, 18, 5.4), (20, 18, 5.6), (15.5, 12.5, 6.0), (16, 20, 5.6)):
        dome(canvas, x, y, size, size * 0.9, "linen", 0.0, 0.14)
    for x, y in ((9, 8), (24, 9), (27, 15)):
        line(canvas, segment((x, y), (x + 1, y + 3)), 1.0, "linen", 0.2)


def string(canvas):
    dome(canvas, 15, 17, 9, 8.4, "straw", 0.0, 0.05)
    for shift in (-5, -2, 1, 4):
        line(canvas, bezier((8, 17 + shift), (15, 12 + shift), (23, 18 + shift)), 1.0, "straw", -0.35)
    line(canvas, bezier((21, 23), (28, 27), (27, 19)), 1.4, "straw", 0.1)


def flower(petal, form):
    """Une tige coupée, ses feuilles, et sa fleur : en épi, en ombelle ou en trois pétales."""
    def draw(canvas):
        line(canvas, bezier((12, 29), (14, 20), (17, 10)), 2.0, "leaf", 0.0, 1.4)
        for side, y in ((-1, 23), (1, 20), (-1, 17)):
            line(canvas, bezier((14, y), (14 + side * 4, y - 3), (14 + side * 7.5, y - 1)), 3.0, "leaf", 0.1, 1.0)
        if form == "spike":
            for index in range(8):
                dome(canvas, 16.6 + (index % 2) * 2 - 1 + index * 0.1, 16 - index * 1.7, 2.6 - index * 0.18, 1.8, petal, 0.0, 0.1 * (index % 3))
        elif form == "umbel":
            for x, y in ((11, 9), (15, 6), (20, 6), (23, 10), (17, 10), (13, 12), (20, 12)):
                dome(canvas, x, y, 2.9, 2.4, petal, 0.0, 0.14)
        else:
            for angle in (0.3, 2.4, 4.4):
                dome(canvas, 17 + np.cos(angle) * 4.6, 9 + np.sin(angle) * 3.6, 4.4, 2.8, petal, angle, 0.1)
            dome(canvas, 17, 9, 2.0, 1.8, "ochre", 0.0, 0.1)
    return finished(draw)


def worm(canvas):
    line(canvas, bezier((7, 21), (10, 7), (16, 17)), 4.0, "thrift", 0.1)
    line(canvas, bezier((16, 17), (20, 27), (26, 12)), 3.8, "thrift", 0.05, 2.4)
    for x, y in ((9, 15), (12, 13), (17, 20), (21, 20)):
        dot(canvas, x, y, "thrift", 0, 1, 2)


def grasshopper(canvas):
    line(canvas, bezier((11, 20), (15, 8), (24, 24)), 2.2, "leaf", -0.1, 1.4)
    dome(canvas, 16, 19, 9.0, 3.6, "leaf", 0.12, 0.2)
    dome(canvas, 8, 17, 3.4, 3.2, "leaf", 0.0, 0.25)
    line(canvas, bezier((7, 14), (5, 8), (2, 8)), 1.0, "leaf", -0.2)
    line(canvas, segment((13, 22), (10, 26)), 1.2, "leaf", -0.2)
    dot(canvas, 7, 16, "tar", 0, 2, 2)


def butterfly(canvas):
    for side in (-1, 1):
        dome(canvas, 16 + side * 6.0, 12.5, 6.2, 5.6, "buttercup", side * -0.5, 0.1)
        dome(canvas, 16 + side * 4.8, 20.5, 4.4, 4.4, "buttercup", side * 0.4, 0.0)
        dot(canvas, 16 + side * 7 - 1, 12, "geranium", 1, 3, 2)
    line(canvas, segment((16, 9), (16, 24)), 2.4, "tar", 0.3)
    for side in (-1, 1):
        line(canvas, bezier((16, 9), (16 + side * 2, 5), (16 + side * 5, 4)), 1.0, "tar", 0.2)


def dragonfly(canvas):
    for angle, reach in ((-0.5, 11), (0.05, 11), (2.6, 11), (3.2, 11)):
        dome(canvas, 15 + np.cos(angle) * 7, 12 + np.sin(angle) * 5, 7.0, 2.0, "glass", angle, 0.35)
    line(canvas, segment((15, 9), (17, 27)), 3.0, "boat_blue", 0.2, 1.8)
    dome(canvas, 15, 8, 3.2, 2.8, "boat_blue", 0.0, 0.3)
    dot(canvas, 13, 7, "tar", 0, 1, 2)
    dot(canvas, 17, 7, "tar", 0, 1, 2)


def firefly(canvas):
    glow, major, minor = ellipse(canvas, 16, 21, 9, 8)
    canvas.rgba[glow, :3] = (214, 255, 122)
    canvas.rgba[glow, 3] = np.round(150 * (1 - np.sqrt(major ** 2 + minor ** 2))[glow] + 20).astype(np.uint8)
    dome(canvas, 16, 20, 4.4, 5.6, "oilskin", 0.0, 0.35)
    dome(canvas, 16, 13, 5.0, 5.6, "work_brown", 0.0, 0.05)
    line(canvas, segment((16, 9), (16, 17)), 1.0, "work_brown", -0.4)
    dome(canvas, 16, 7, 3.0, 2.4, "pack_red", 0.0, 0.0)
    outline(canvas, canvas.rgba[..., 3] > 200)


def frog(canvas):
    for side in (-1, 1):
        dome(canvas, 16 + side * 8, 22, 5.0, 3.6, "leaf", side * 0.5, 0.05)
    dome(canvas, 16, 19, 9.0, 7.0, "leaf", 0.0, 0.25)
    dome(canvas, 16, 22.5, 6.6, 3.4, "straw", 0.0, 0.2)
    for side in (-1, 1):
        dome(canvas, 16 + side * 5, 12, 3.2, 3.2, "leaf", 0.0, 0.3)
        dot(canvas, 15 + side * 5, 11, "tar", 0, 2, 2)
        dot(canvas, 15 + side * 5, 11, "linen", -1)
    line(canvas, bezier((11, 18), (16, 20.5), (21, 18)), 1.0, "leaf", -0.4)


def boot(canvas):
    line(canvas, segment((12, 7), (13, 20)), 9.0, "rubber", 0.1)
    line(canvas, segment((13, 22), (24, 23)), 7.0, "rubber", 0.05)
    line(canvas, segment((8, 26), (26, 27)), 2.4, "bark", 0.0)
    line(canvas, segment((8, 6), (17, 5)), 3.0, "rubber", 0.3)
    dot(canvas, 15, 15, "algae", 2, 3, 2)
    dot(canvas, 20, 21, "algae", 3, 2, 2)


def coin(canvas):
    dome(canvas, 16, 16, 9.4, 9.4, "buttercup", 0.0, -0.05)
    dome(canvas, 16, 16, 7.0, 7.0, "buttercup", 0.0, 0.1)
    dome(canvas, 16, 14, 2.6, 3.2, "buttercup", 0.0, -0.3)
    dome(canvas, 16.5, 20, 4.2, 2.4, "buttercup", 0.0, -0.3)


def pipe(canvas):
    line(canvas, bezier((26, 8), (18, 16), (11, 20)), 2.4, "chalk", 0.1, 3.4)
    line(canvas, segment((9, 13), (10, 22)), 7.4, "chalk", 0.05)
    dome(canvas, 9, 11.5, 3.8, 2.0, "bark", 0.0, 0.0)


def medal(canvas):
    shape(canvas, [(10, 3), (15, 3), (18, 14), (14, 15)], "boat_blue", 0.1)
    shape(canvas, [(17, 3), (22, 3), (18, 15), (14, 14)], "pack_red", 0.1)
    dome(canvas, 16, 21, 7.4, 7.4, "buttercup", 0.0, 0.05)
    for angle in np.linspace(-np.pi / 2, np.pi * 1.5, 5, endpoint=False):
        line(canvas, segment((16, 21), (16 + np.cos(angle) * 4.6, 21 + np.sin(angle) * 4.6)), 1.8, "buttercup", 0.35, 1.0)


def compass(canvas):
    dome(canvas, 16, 17, 10.4, 10.0, "ochre", 0.0, 0.0)
    dome(canvas, 16, 17, 7.8, 7.4, "linen", 0.0, 0.1)
    line(canvas, segment((16, 17), (20, 11.5)), 2.6, "pack_red", 0.1, 1.0)
    line(canvas, segment((16, 17), (12, 22.5)), 2.6, "navy_wool", 0.1, 1.0)
    dome(canvas, 16, 5, 2.6, 2.4, "ochre", 0.0, 0.1)


def bottle(canvas):
    line(canvas, segment((13, 23), (18, 14)), 10.0, "boat_green", 0.1, 9.0)
    line(canvas, segment((19, 13), (23, 6)), 4.4, "boat_green", 0.2)
    line(canvas, segment((22, 7), (24, 4)), 4.4, "pack_red", 0.0)
    line(canvas, segment((13, 21), (18, 14)), 4.0, "linen", 0.05)
    line(canvas, segment((10, 20), (14, 13)), 1.2, "linen", 0.3)


def rod(canvas):
    line(canvas, segment((5, 27), (27, 4)), 2.2, "straw", 0.05, 1.2)
    line(canvas, segment((4, 28), (11, 21)), 3.2, "work_brown", 0.1)
    dome(canvas, 14, 21, 2.8, 2.8, "stone", 0.0, 0.1)
    line(canvas, bezier((27, 4), (28, 14), (23, 19)), 1.0, "linen", 0.2)
    dome(canvas, 23, 21, 2.4, 2.8, "pack_red", 0.0, 0.15)


def net(canvas):
    line(canvas, segment((4, 28), (16, 16)), 3.0, "wood", 0.05)
    outer, _, _ = ellipse(canvas, 21, 11, 8.6, 7.6, -0.8)
    inner, _, _ = ellipse(canvas, 21, 11, 6.8, 5.8, -0.8)
    normal = np.broadcast_to(np.array(FLAT), outer.shape + (3,)).copy()
    columns, rows = canvas.xs.astype(int), canvas.ys.astype(int)
    mesh = inner & (((columns + rows) % 4 == 0) | ((columns - rows) % 4 == 0))
    canvas.paint(mesh, tone(normal, "linen", 0.0), normal=normal)
    canvas.paint(outer & ~inner, tone(normal, "wood", 0.15), normal=normal)


def sickle(canvas):
    line(canvas, segment((6, 27), (11, 20)), 4.0, "work_brown", 0.15)
    line(canvas, bezier((11, 20), (14, 3), (24, 6)), 3.6, "slate", 0.25, 3.0)
    line(canvas, bezier((24, 6), (29, 9), (25, 17)), 3.0, "slate", 0.25, 1.0)
    line(canvas, bezier((13, 18), (16, 6), (24, 8)), 1.0, "stone", 0.4)


def brick(canvas):
    shape(canvas, [(4, 14), (19, 9), (28, 13), (13, 19)], "brick", 0.3)
    shape(canvas, [(4, 14), (13, 19), (13, 26), (4, 21)], "brick", -0.1)
    shape(canvas, [(13, 19), (28, 13), (28, 20), (13, 26)], "brick", 0.08)


DRAWN = {
    "plank": finished(plank), "nail": finished(nail), "hoop": finished(hoop), "log": finished(log),
    "osier": bundle(("bark", "wood", "moss_wool"), "straw", 2.0, 1.8), "hay": bundle(("straw", "sand"), "bark", 5.0, 2.2),
    "clay": finished(clay), "scrap": finished(scrap), "fiber": bundle(("leaf", "rush"), "straw", 2.4, 2.2),
    "down": finished(down), "string": finished(string),
    "meadowsweet": flower("linen", "umbel"), "loosestrife": flower("ragged_robin", "spike"), "agrimony": flower("thrift", "umbel"),
    "iris": flower("buttercup", "iris"),
    "worm": finished(worm), "grasshopper": finished(grasshopper), "butterfly": finished(butterfly), "dragonfly": finished(dragonfly),
    "firefly": firefly, "bleak": fish("glass", "linen", "stone", 8.0, 2.8),
    "roach": fish("stone", "linen", "shutter_red", 10.0, 4.4), "rudd": fish("ochre", "straw", "geranium", 10.0, 4.8),
    "perch": fish("moss_wool", "straw", "geranium", 10.5, 5.2, stripes="tar", dorsal=1.6),
    "bream": fish("wood", "straw", "felt", 10.0, 6.6), "tench": fish("olive_cloth", "ochre", "moss_wool", 10.5, 5.2, forked=False),
    "carp": fish("ochre", "straw", "bark", 11.0, 6.4, dorsal=1.4),
    "pike": fish("moss_wool", "straw", "bark", 12.5, 3.8, spots="straw", dorsal=0.4),
    "zander": fish("felt", "linen", "stone", 12.0, 4.0, stripes="bark", dorsal=1.5), "eel": finished(eel),
    "flounder": flatfish("olive_cloth", "geranium"), "sole": flatfish("work_brown", "tar"),
    "mackerel": fish("boat_blue", "linen", "stone", 11.5, 3.6, stripes="navy_wool", dorsal=0.6),
    "bass": fish("slate", "linen", "stone", 12.0, 4.6, dorsal=1.5), "cod": fish("felt", "linen", "felt", 11.5, 5.0, spots="straw", forked=False),
    "frog": finished(frog), "boot": finished(boot), "coin": finished(coin), "pipe": finished(pipe), "medal": finished(medal),
    "compass": finished(compass), "bottle": finished(bottle), "rod": finished(rod), "net": finished(net), "sickle": finished(sickle),
    "brick": finished(brick),
}
PIECES = [Piece(f"item_{name}", 1, 1, 0.5, 0.88, False, draw, group="item") for name, draw in DRAWN.items()]
