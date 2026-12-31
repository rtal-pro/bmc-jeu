"""Le grand arbre de Bourrasque (D58) : le plus grand arbre du marais, un saule de seize cases de haut dont on entre
dans le tronc. Il se peint en couches posées au même pied, que le moteur balance chacune à son rythme
(levels/marsh/tileset.js, `couches`) :
- `marsh_great_tree_back` : le fond de la couronne, sombre ;
- `marsh_great_tree` : les racines, le fût torsadé, les maîtresses branches, la porte ronde, les lanternes ; il ne bouge pas ;
- `marsh_great_tree_crown_w`, `_crown_e`, `_crown` : les nuages de feuilles de devant, à l'ouest, à l'est, au milieu ;
- `marsh_great_tree_veil_w`, `_veil_e` : les longs rameaux qui pendent de chaque côté.
`great_tree_*` : ce qui vole autour (src/app/great_tree.js). `marsh_great_tree_lit` : ses lumières de la nuit, comme celles des maisons (D37). Les points se comptent depuis le milieu du
pied : x vers l'est, `up` vers le haut. Emprise et porte : maps/marsh_plan.py."""
from copy import copy

import numpy as np
from kit.canvas import noise_2d, outline
from kit.charter import CELL, VIVID
from kit.strokes import bezier, ellipse, stroke
from kit.vivid import blob, lay, ribbon
from maps.marsh_plan import CONSTRUCTION_PIECES
from pieces import Piece
from pieces.marsh_landmarks import FOOT, RELIEF_TOP
from pieces.marsh_objects_vivid import plank, shine, tufts

BROWN, SOIL, TIMBER, LIME, SEA, GOLD, WHITE, RED, CROWN, ORANGE, ROSE = (VIVID[name] for name in (
    "brown", "soil", "timber", "lime", "sea_green", "gold", "white", "red", "great_willow", "orange", "rose"))
LIGHT_NORMAL = np.array([-1.0, -1.0, 0.0])                 # le code lumière du relief (pieces/marsh_house_lights.py)
LANTERNS = ((-72, 100), (74, 96), (-150, 196), (152, 188), (-104, 214), (100, 222))    # (x, up) : pendues aux branches
WINDOWS = ((-24, 136, 10), (30, 168, 8))                   # (x, up, rayon) : les nœuds percés du fût


class Frame:
    """Une couche : sa toile, dont le bas peut être bien au-dessus du pied de l'arbre."""
    def __init__(self, canvas, foot, middle):
        self.canvas, self.foot, self.middle = canvas, foot, middle
        self.rise = foot - canvas.ys - 0.5                 # la hauteur de chaque point au-dessus du pied
        self.side = canvas.xs + 0.5 - self.middle

    def at(self, x, up):
        return self.middle + x, self.foot - up

    def path(self, *points):
        return bezier(*[self.at(x, up) for x, up in points])

    def near(self, west, east, low, high):
        """La même couche, réduite à la boîte de ces bornes : une forme ne se calcule que là où elle est."""
        whole = self.canvas
        left, right = int(np.clip(self.middle + west, 0, whole.width_px - 1)), int(np.clip(self.middle + east + 1, 1, whole.width_px))
        top, bottom = int(np.clip(self.foot - high, 0, whole.height_px - 1)), int(np.clip(self.foot - low + 1, 1, whole.height_px))
        part, box = copy(whole), (slice(top, max(bottom, top + 1)), slice(left, max(right, left + 1)))
        for name in ("rgba", "normal", "height", "relief", "occupied", "dither"):
            setattr(part, name, getattr(whole, name)[box])                               # des vues : peindre ici peint la couche
        part.height_px, part.width_px = part.height.shape
        part.xs, part.ys = whole.xs[:part.height_px, :part.width_px], whole.ys[:part.height_px, :part.width_px]
        return Frame(part, self.foot - top, self.middle - left)

    def around(self, x, up, reach):
        return self.near(x - reach, x + reach, up - reach, up + reach)

    def dot(self, x, up, rx, ry, *look, **options):
        """Une forme ronde (kit/vivid.blob) posée en (x, up)."""
        part = self.around(x, up, max(rx, ry) + 3)
        blob(part.canvas, part.foot, *part.at(x, up), rx, ry, *look, **options)

    def gleam(self, x, up, rx, ry):
        part = self.around(x, up, max(rx, ry) + 2)
        shine(part.canvas, *part.at(x, up), rx, ry)

    def bar(self, start, end, width, ramp, value):
        xs, ups = (start[0], end[0]), (start[1], end[1])
        part = self.near(min(xs) - width - 2, max(xs) + width + 2, min(ups) - width - 2, max(ups) + width + 2)
        plank(part.canvas, part.foot, part.at(*start), part.at(*end), width, ramp, value)


def finish(frame):
    outline(frame.canvas, frame.canvas.rgba[..., 3] > 0)
    np.minimum(frame.canvas.height, RELIEF_TOP, out=frame.canvas.height)


# ---------------------------------------------------------------- le feuillage

def puff(frame, x, up, rx, ry, ramp, light, rng, leaf=0.0):
    """Une boule de feuilles : un bord festonné, des aplats du sommet éclairé au dessous sombre, quelques feuilles claires."""
    part = frame.near(x - rx * 1.2, x + rx * 1.2, up - ry * 1.2, up + ry * 1.2)
    canvas = part.canvas
    dx, dy = (part.side - x) / rx, (up - part.rise) / ry
    angle, turn, lobes = np.arctan2(dy, dx), rng.uniform(0, 6.28), int(np.clip(rx / 3.4, 6, 15))
    mask = np.hypot(dx, dy) < 0.88 + 0.13 * np.abs(np.sin(angle * lobes / 2 + turn))
    ruffle = 0.05 * np.sin(dx * 7 + turn) * np.cos(dy * 6 - turn)
    lay(canvas, part.foot, mask, ramp, light - 0.13 * dx - 0.24 * dy + ruffle, np.stack([dx * 0.6, dy * 0.6, np.full(dx.shape, 0.8)], -1))
    for _ in range(int(leaf * rx / 14)):
        way, far = rng.uniform(np.pi * 0.95, np.pi * 1.7), rng.uniform(0.3, 0.8)
        spot = ellipse(canvas, *part.at(x + np.cos(way) * rx * far, up - np.sin(way) * ry * far), leaf * 0.62, leaf * 0.3, rng.uniform(-0.8, 0.5))[0] & mask
        canvas.paint(spot, ramp[int(np.clip(round((light + 0.32) * (len(ramp) - 1)), 0, len(ramp) - 1))])


def cloud(frame, x, up, rx, ry, ramp, light, rng, leaf=6.0):
    """Un nuage de feuilles : une frange de feuilles sur tout son bord, un gros volume, des boules qui s'étagent du dessous
    sombre au sommet clair."""
    whole = frame.near(x - rx * 1.45, x + rx * 1.45, up - ry * 1.6, up + ry * 1.5)
    for way in np.linspace(0, 2 * np.pi, int(14 + rx / 4), endpoint=False):
        way += rng.uniform(-0.12, 0.12)
        out = rng.uniform(1.06, 1.2)
        start, end = (x + np.cos(way) * rx * 0.7, up + np.sin(way) * ry * 0.7), (x + np.cos(way) * rx * out, up + np.sin(way) * ry * out - 5)
        ribbon(whole.canvas, whole.foot, whole.at(*start), whole.at((start[0] + end[0]) / 2, (start[1] + end[1]) / 2 + 4), whole.at(*end), leaf * 1.5, ramp,
               light - 0.1 * np.cos(way) + 0.14 * np.sin(way))
    puff(frame, x, up, rx, ry, ramp, light - 0.1, rng)
    for tier, high in enumerate((-0.52, -0.12, 0.24, 0.56)):
        spread = 0.78 * np.sqrt(1 - high * high)
        count = max(2, int(rx * spread / 15))
        for index in rng.permutation(count):
            side = ((index + 0.5) / count * 2 - 1) * spread + rng.uniform(-0.06, 0.06)
            size = rng.uniform(0.3, 0.38)
            puff(frame, x + side * rx, up + (high + rng.uniform(-0.08, 0.08)) * ry, rx * size, ry * size * 1.08, ramp, light + 0.17 * high - 0.12 * side, rng,
                 leaf * (tier > 0))


def strand(frame, x, up, length, sway, ramp, light, rng, leaf=5.4):
    """Un rameau pleureur : une tige souple, de longues feuilles étroites qui glissent vers le bas, une fois d'un côté, une fois
    de l'autre."""
    part = frame.near(min(x, x + sway) - 14, max(x, x + sway) + 14, up - length - 12, up + 4)
    canvas, foot = part.canvas, part.foot
    points = part.path((x, up), (x + sway * 0.15, up - length * 0.55), (x + sway, up - length))
    canvas.paint(stroke(canvas, points, 1.4, 1)[0], ramp[1])
    steps = max(4, int(length / 5.2))
    for index in range(steps):
        px, py = points[int(index / steps * (len(points) - 1))]
        side, size = (1 if index % 2 else -1), leaf * (1.2 - 0.55 * index / steps) * rng.uniform(0.85, 1.15)
        tone = light + (0.12 if side < 0 else -0.06) + rng.uniform(-0.06, 0.08)
        ribbon(canvas, foot, (px, py), (px + side * size * 0.75, py + size * 0.7), (px + side * size * 0.7, py + size * 2.1), size * 0.72, ramp, tone, line=False)


def tress(frame, x, up, length, sway, ramp, light, rng, count=5):
    """Une tresse de rameaux : les plus courts dehors, le plus long au milieu, qui se rejoignent vers le bas."""
    for index in rng.permutation(count):
        off = index - (count - 1) / 2
        strand(frame, x + off * 6.4, up - abs(off) * 3, length * (1 - 0.14 * abs(off)) * rng.uniform(0.9, 1.06), sway - off * 2.4, ramp, light - 0.03 * off, rng, 6)


BACK = ((0, 452, 74, 50, 0.4), (-88, 430, 66, 46, 0.42), (88, 426, 66, 46, 0.3), (-168, 378, 62, 46, 0.4), (168, 372, 62, 46, 0.26),
        (-226, 312, 52, 42, 0.38), (226, 306, 52, 42, 0.22), (-40, 382, 76, 52, 0.36), (56, 380, 76, 52, 0.3), (-128, 322, 66, 46, 0.32),
        (132, 318, 66, 46, 0.22), (0, 330, 72, 44, 0.24))
FRONT = ((14, 470, 60, 38, 0.62), (-66, 452, 56, 38, 0.66), (94, 440, 54, 36, 0.52), (-146, 412, 54, 36, 0.62), (166, 398, 52, 35, 0.44),
         (-218, 344, 48, 34, 0.58), (226, 334, 46, 33, 0.38), (-18, 410, 58, 36, 0.6), (74, 384, 52, 34, 0.48), (-100, 368, 56, 36, 0.56),
         (138, 340, 50, 33, 0.42), (-176, 304, 48, 32, 0.52), (196, 288, 44, 30, 0.36), (-30, 344, 46, 28, 0.5))


def back(canvas, foot, middle):
    frame, rng = Frame(canvas, foot, middle), np.random.default_rng(5701)
    for x, up, length in ((-196, 284, 96), (-158, 280, 70), (-122, 290, 56), (124, 286, 58), (160, 276, 74), (200, 280, 98)):
        tress(frame, x, up, length, np.sign(x) * 5, SEA, 0.26, rng, 4)
    for x, up, rx, ry, light in BACK:
        cloud(frame, x, up, rx, ry, SEA, light, rng, 7)
    finish(frame)


def crown(part):
    """Les nuages de devant d'une des trois parts de la couronne : ouest, est, milieu. Chacune prend le vent à son heure."""
    return lambda canvas, foot, middle: crown_part(Frame(canvas, foot, middle), part)


def crown_part(frame, part):
    rng = np.random.default_rng(5702 + part)
    for x, up, rx, ry, light in reversed([spot for spot in FRONT if (0 if spot[0] < -90 else 1 if spot[0] > 90 else 2) == part]):
        for spot in (-0.6, 0.05, 0.62):                                                 # la frange pendante sous le nuage
            tress(frame, x + (spot + rng.uniform(-0.1, 0.1)) * rx, up - ry * 0.6, rng.uniform(26, 46), rng.uniform(-4, 4), CROWN, light - 0.1, rng, 3)
        cloud(frame, x, up, rx, ry, CROWN, light, rng, 6)
        for _ in range(5):                                                              # des fleurs pâles, par petits bouquets
            way, far = rng.uniform(0, 6.28), rng.uniform(0.2, 0.8)
            px, high = x + np.cos(way) * rx * far, up + np.sin(way) * ry * far
            for off_x, off_up in ((-2.6, 0), (2.6, 0.6), (0, 3), (0.4, -2.2)):
                frame.dot(px + off_x, high + off_up, 2.3, 2, ROSE, 0.78, line=False, contrast=0.24)
            frame.dot(px, high + 0.3, 1.2, 1.1, GOLD, 0.6, line=False)
    finish(frame)


def veil(side):
    """Les rameaux pleureurs d'un côté : -1 l'ouest, 1 l'est."""
    return lambda canvas, foot, middle: veil_part(Frame(canvas, foot, middle), side)


def veil_part(frame, side):
    rng = np.random.default_rng(5705 + side)
    for x, up, length in ((108, 292, 62), (134, 318, 112), (162, 322, 164), (190, 318, 216), (218, 318, 236), (246, 316, 176), (268, 302, 110)):
        tress(frame, side * (x + rng.uniform(-4, 4)), up, length * rng.uniform(0.86, 1.08), side * rng.uniform(6, 16), CROWN, 0.5 - 0.1 * side, rng)
    finish(frame)


# ---------------------------------------------------------------- le bois

def cord(frame, points, start, end, seed, value=0.55):
    """Une corde de bois : une face claire à l'ouest, des fibres qui filent avec elle. `points` : une ou plusieurs courbes de
    trois points mises bout à bout (la racine, le fût, la branche)."""
    xs, ups, pad = [x for x, _ in points], [up for _, up in points], start / 2 + 3
    part = frame.near(min(xs) - pad, max(xs) + pad, min(ups) - pad, max(ups) + pad)
    canvas = part.canvas
    line = np.concatenate([part.path(*points[index:index + 3]) for index in range(0, len(points) - 2, 2)])
    mask, _ = stroke(canvas, line, start, end)
    left = mask.argmax(1)[:, None]
    across = np.clip((canvas.xs - left) / np.maximum(mask.sum(1)[:, None] - 1, 1), 0, 1)
    fibre = noise_2d(canvas, 1.5, 12, seed) > 0.68
    lay(canvas, part.foot, mask, BROWN, value + 0.24 - 0.5 * across - 0.2 * fibre * (across > 0.2),
        np.stack([(across - 0.5) * 1.3, np.full(across.shape, 0.2), np.full(across.shape, 0.75)], -1))


def moss(frame, x, up, size, rng):
    """Un coussin de mousse : des boules serrées, et quatre coulures qui descendent sur l'écorce."""
    part = frame.around(x, up, size * 2.4)
    for step in (-0.72, -0.3, 0.16, 0.6):
        drip = size * rng.uniform(0.7, 1.5)
        ribbon(part.canvas, part.foot, part.at(x + step * size, up + 2), part.at(x + step * size, up - drip / 2), part.at(x + step * size * 0.9, up - drip), size * 0.36, LIME, 0.34, "sword")
    for step in (-0.85, 0.85, -0.45, 0.45, 0):
        puff(frame, x + step * size, up + (1 - abs(step)) * size * 0.16, size * 0.42, size * 0.32, LIME, 0.5 - 0.1 * step, rng, 3)


def lantern(frame, x, up, drop=16):
    """Une lanterne ronde pendue à sa corde, sa coiffe de bois, son verre couleur de miel."""
    frame.bar((x, up + drop + 6), (x, up + 6), 1.6, SOIL, 0.4)
    frame.dot(x, up, 6.6, 7.4, GOLD, 0.62)
    frame.canvas.paint((np.abs(np.abs(frame.side - x) - 3) < 0.6) & (np.abs(frame.rise - up) < 6), ORANGE[1])
    frame.dot(x, up + 7, 6, 2.6, TIMBER, 0.5)
    frame.dot(x, up - 7, 4.4, 1.9, TIMBER, 0.36)
    frame.gleam(x - 2.4, up + 2, 1.1, 2)


def arch(frame, wide, tall, bottom=0):
    """Une ouverture ronde en haut, à fleur du sol, au milieu du fût."""
    high = frame.rise - bottom
    return (high >= 0) & (high < tall) & (np.abs(frame.side) < wide * np.sqrt(1 - np.clip(high / tall, 0, 1) ** 2.6))


def doorway(frame):
    """La porte ronde : un cadre de bois clair, la chaleur du dedans, le battant ouvert, deux marches usées."""
    canvas, foot = frame.canvas, frame.foot
    lay(canvas, foot, arch(frame, 27, 71), TIMBER, 0.66 - 0.013 * frame.side)
    joints = np.abs(np.mod(np.arctan2(frame.rise - 34, frame.side) * 4.2, 1) - 0.5) > 0.44
    canvas.paint(arch(frame, 27, 71) & joints & (frame.rise > 30), TIMBER[1])
    inside = arch(frame, 20, 63)
    warmth = 1 - np.hypot(frame.side / 24, (frame.rise - 16) / 54)
    lay(canvas, foot, inside, ORANGE, 0.12 + 0.72 * np.clip(warmth, 0, 1))
    canvas.paint(inside & (warmth > 0.66), GOLD[3])
    leaf = inside & (frame.side < -8 - 0.04 * frame.rise)                                # le battant, rabattu vers le dedans
    lay(canvas, foot, leaf, BROWN, 0.5 + 0.2 * (np.mod(frame.side, 5) < 1.2))
    frame.dot(-11.5, 30, 1.7, 1.7, GOLD, 0.7)
    for wide, bottom, tone in ((34, -5, 0.44), (28, 0, 0.62)):
        lay(canvas, foot, (np.abs(frame.side) < wide - 0.6 * np.abs(frame.rise - bottom - 2)) & (np.abs(frame.rise - bottom - 2) < 3.4), TIMBER, tone - 0.004 * frame.side)


def shelf(frame, x, up, size):
    """Un champignon en étagère, accroché au fût."""
    frame.dot(x, up - size * 0.24, size, size * 0.42, WHITE, 0.4)
    frame.dot(x, up, size * 1.08, size * 0.46, ORANGE, 0.6)
    frame.gleam(x - size * 0.4, up + size * 0.14, size * 0.2, size * 0.1)


# Chaque corde : ses points (x, up), sa largeur au départ et à l'arrivée, sa clarté.
ROOTS = (((-64, 70), (-104, 22), (-176, 3), 38, 7, 0.56), ((64, 70), (106, 22), (178, 2), 38, 7, 0.44), ((-54, 60), (-86, 12), (-130, -3), 32, 6, 0.6),
         ((54, 60), (84, 12), (126, -4), 32, 6, 0.46), ((-42, 52), (-54, 10), (-80, -5), 26, 7, 0.62), ((42, 52), (56, 10), (84, -5), 26, 7, 0.48))
TWIGS = (((-128, 292), (-150, 262), (-152, 214), 12, 4, 0.5), ((132, 286), (154, 256), (154, 206), 12, 4, 0.4), ((-70, 250), (-96, 262), (-104, 232), 11, 4, 0.5),
         ((70, 246), (94, 266), (101, 240), 11, 4, 0.4), ((-40, 118), (-66, 142), (-72, 118), 11, 4, 0.56), ((40, 114), (68, 138), (74, 114), 11, 4, 0.42), ((-160, 316), (-206, 312), (-236, 340), 16, 6, 0.52), ((160, 308), (206, 302), (238, 330), 16, 6, 0.4),
         ((-100, 330), (-108, 380), (-90, 420), 18, 6, 0.5), ((104, 326), (118, 370), (106, 416), 18, 6, 0.42))
LIMBS = (((6, 20), (-14, 110), (0, 200), (12, 280), (-34, 440), 46, 12, 0.5), ((-6, 60), (16, 140), (4, 220), (0, 300), (50, 440), 42, 12, 0.46),
         ((-52, 14), (-14, 110), (-34, 196), (-52, 288), (-160, 400), 42, 11, 0.58), ((52, 14), (14, 118), (36, 196), (56, 286), (164, 392), 42, 11, 0.44),
         ((-70, 24), (-40, 120), (-46, 180), (-54, 262), (-226, 326), 40, 11, 0.62), ((70, 24), (40, 120), (46, 180), (56, 258), (228, 318), 40, 11, 0.46))


def wood(canvas, foot, middle):
    frame, rng = Frame(canvas, foot, middle), np.random.default_rng(5704)
    half = np.interp(frame.rise, (0, 16, 50, 110, 170, 206, 236), (92, 80, 64, 52, 50, 46, 4))
    across = frame.side / half
    body = (frame.rise >= 0) & (frame.rise <= 236) & (np.abs(across) <= 1)
    lay(canvas, foot, body, BROWN, 0.3 - 0.2 * across, np.stack([across * 0.8, np.full(across.shape, 0.2), np.full(across.shape, 0.6)], -1))
    for number, (*points, start, end, value) in enumerate(TWIGS + LIMBS + ROOTS):         # du fond vers l'avant : le fût est leur torsade
        cord(frame, points, start, end, 23 + number, value)
    for x, up, radius in WINDOWS:                                                       # les nœuds percés, éclairés du dedans
        frame.dot(x, up, radius + 5, radius + 4, BROWN, 0.66)
        frame.dot(x, up, radius, radius - 1, SOIL, 0.1)
        frame.dot(x + 0.6, up - 0.6, radius - 2, radius - 3, GOLD, 0.5)
        canvas.paint((np.abs(frame.side - x) < 0.8) & (np.abs(frame.rise - up) < radius - 2) | (np.abs(frame.rise - up) < 0.8) & (np.abs(frame.side - x) < radius - 2), SOIL[1])
    doorway(frame)
    for x, up, size in ((-62, 72, 15), (50, 116, 11), (-118, 26, 13), (114, 26, 13), (-52, 204, 12), (46, 214, 12), (-140, 318, 13), (138, 310, 13), (0, 80, 20)):
        moss(frame, x, up, size, rng)
    for x, up, size in ((-50, 114, 12), (-43, 126, 9), (56, 66, 12), (49, 79, 9), (48, 146, 9)):
        shelf(frame, x, up, size)
    for x, up, size in ((-94, 8, 7), (-104, 5, 5), (96, 7, 7), (87, 4, 5)):                # les amanites, entre les racines
        frame.bar((x, up - 7), (x, up + 4), size * 0.6, WHITE, 0.6)
        frame.dot(x, up + 6, size, size * 0.72, RED, 0.6)
        for spot in (-0.4, 0.3):
            frame.gleam(x + spot * size, up + 7 - spot * 2, 1.1, 0.9)
    for x, up in LANTERNS:
        lantern(frame, x, up)
    tufts(canvas, foot + 2, [(frame.middle + x, size) for x, size in ((-156, 12), (-140, 9), (-60, 10), (60, 11), (108, 9), (146, 12), (162, 9))])
    finish(frame)
    shade = ellipse(canvas, *frame.at(4, -1), 184, 7)[0] & (canvas.rgba[..., 3] == 0)
    canvas.rgba[shade] = (18, 40, 58, 105)


def lit(canvas, foot, middle):
    """La nuit : la porte, les nœuds du fût et les lanternes s'allument ; autour d'eux, le code lumière éclaire l'écorce et le
    seuil (src/app/lights.js pose cette image sur l'arbre)."""
    frame = Frame(canvas, foot, middle)
    glow = np.zeros(canvas.xs.shape)
    for x, up, reach, force in [(x, up, 46, 0.9) for x, up in LANTERNS] + [(x, up, radius * 3, 0.8) for x, up, radius in WINDOWS] + [(0, 26, 74, 1.0)]:
        glow = np.maximum(glow, force * np.clip(1 - np.hypot(frame.side - x, (frame.rise - up) * 1.1) / reach, 0, 1) ** 1.3)
    seen = glow > 0.03
    canvas.normal[seen] = LIGHT_NORMAL
    canvas.height[seen] = np.round(glow[seen] * 255)
    canvas.relief[seen] = True
    panes = arch(frame, 18, 60) & (frame.side > -10)
    for x, up, radius in WINDOWS:
        panes |= np.hypot(frame.side - x, frame.rise - up) < radius - 3
    for x, up in LANTERNS:
        panes |= np.hypot((frame.side - x) / 5.4, (frame.rise - up) / 6) < 1
    canvas.rgba[panes] = (*GOLD[3], 255)
    canvas.rgba[panes & (glow > 0.72)] = (*GOLD[4], 255)


def layer(suffix, west, east, bottom, top, draw, glows=None):
    """Une couche, de `west` à `east` (en cases depuis le milieu du tronc) et de `bottom` à `top` (au-dessus du pied) ; son
    ancre reste le bord ouest de l'emprise, au pied."""
    corner = -west - CONSTRUCTION_PIECES["marsh_great_tree"][0] / 2
    return Piece(f"marsh_great_tree{suffix}", east - west, top - bottom, corner, top, False, lambda canvas: draw(canvas, top * CELL, -west * CELL), glows=glows)


# ---------------------------------------------------------------- ce qui vole autour

def flying(kind):
    """Une petite image d'une demi-case : une feuille, un pétale, ou un oiseau blanc, l'aile haute, à plat, basse."""
    def draw(canvas):
        middle = CELL / 4
        if kind == "leaf":
            ribbon(canvas, middle, (2, 11), (8, 9), (14, 4), 5, CROWN, 0.6)
        elif kind == "petal":
            blob(canvas, middle, middle, middle, 3.4, 2.4, ROSE, 0.7, -0.5)
        else:
            lift = {"bird0": -6, "bird1": -1, "bird2": 4}[kind]
            for side in (-1, 1):
                ribbon(canvas, middle, (middle, middle), (middle + side * 4, middle + lift * 0.9), (middle + side * 7.4, middle + lift), 3.6, WHITE, 0.6)
            blob(canvas, middle, middle, middle + 0.6, 2, 3.4, WHITE, 0.7)
        outline(canvas, canvas.rgba[..., 3] > 0)
    return Piece(f"great_tree_{kind}", 0.5, 0.5, 0.25, 0.25, False, draw, group="great_tree")


GROUND = FOOT / CELL                                      # l'image du bois descend de FOOT points sous le pied
SMALL_LIGHTS = tuple((CONSTRUCTION_PIECES["marsh_great_tree"][0] / 2 + x / CELL, -up / CELL) for x, up in LANTERNS + tuple(spot[:2] for spot in WINDOWS))
# Au plus juste : la planche du jeu touche la surface qu'un iPad accepte (D39).
PIECES = [layer("_back", -9, 9, 5, 16, back), layer("", -8, 8, -GROUND, 15 - GROUND, wood, SMALL_LIGHTS), layer("_veil_w", -9, -2, 2, 11, veil(-1)),
          layer("_veil_e", 2, 10, 2, 11, veil(1)), layer("_crown_w", -9, -1, 7, 15, crown(0)), layer("_crown_e", 0, 9, 7, 15, crown(1)),
          layer("_crown", -5, 5, 8, 16, crown(2)), layer("_lit", -5, 5, 0, 8, lit)]
PIECES += [flying(kind) for kind in ("leaf", "petal", "bird0", "bird1", "bird2")]
