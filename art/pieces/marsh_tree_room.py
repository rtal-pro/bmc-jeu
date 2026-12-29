"""Le dedans du grand arbre de Bourrasque (D58) : le sol de bois de cœur, la paroi d'aubier, et les meubles que l'arbre et
le vent y ont mis, dans le trait des bestioles de combat (kit/vivid.py). Le plan de la pièce : maps/marsh_interior_plans.py ;
ce qui luit et vole dedans : src/app/great_tree.js.

Au sol : `tree_rings_rug` 5×4 (les cernes de l'arbre). Contre la paroi (rangée 0) : `tree_knot_window` 2, `tree_garland` 3,
`tree_owl_nook`, `tree_honeycomb`, `tree_feather_mobile`. Debout : `tree_sap_spring` 3×2 (la source de sève), `tree_hammock`
3×2, `tree_root_shelves` 3, `tree_stump_table` 3, `tree_nest` 2×2, `tree_glow_mushrooms`, `tree_fern`, `tree_acorn_basket`,
`tree_mushroom_stool`."""
import numpy as np
from kit.canvas import noise_2d, outline
from kit.charter import CELL, VIVID
from kit.house_parts import FACADE_NORMAL, UP
from kit.strokes import bezier, ellipse, stroke
from kit.vivid import blob, lay, ribbon
from pieces import Piece
from pieces.interior_furniture import foot_of
from pieces.marsh_interior_room import pinned_fbm, pinned_noise
from pieces.marsh_objects_vivid import plank, polygon, shine

BROWN, SOIL, TIMBER, LIME, DEEP, GOLD, WHITE, RED, ORANGE, CREAM, BLUE, STEEL, CROWN, ROSE, CINNAMON, SEA, LILAC = (VIVID[name] for name in (
    "brown", "soil", "timber", "lime", "deep_green", "gold", "white", "red", "orange", "cream", "blue", "steel", "great_willow", "rose", "cinnamon", "sea_green", "lilac"))
WALL_CELLS = 2.5                                           # comme les murs des maisons (marsh_interior_room_2.py)
WALL_PX = round(WALL_CELLS * CELL)
BAND = 7                                                   # la tranche du haut, comme les autres murs (marsh_interior_room_2.py)


def flat(ramp, value):
    return ramp[np.clip(np.round(np.asarray(value) * (len(ramp) - 1)), 0, len(ramp) - 1).astype(int)]


# ---------------------------------------------------------------- le sol et la paroi

def heartwood(variant):
    """Le bois de cœur, poli par les pas : de longues veines douces d'une case à l'autre ; un nœud, ici ou là."""
    def draw(canvas):
        xs, ys = canvas.xs, canvas.ys
        drift = 0.9 * np.sin(2 * np.pi * xs / CELL) + 11 * (pinned_noise(canvas, 16, 16, 5710, variant) - 0.5)
        vein = np.mod(ys + drift, 16)
        tone = TIMBER[2] * 0.86 + (pinned_fbm(canvas, 16, 8, 5711, variant)[..., None] - 0.5) * 26
        tone = np.where((vein < 1)[..., None], tone * 0.8, np.where((np.abs(vein - 9) < 0.6)[..., None], tone * 1.13, tone))
        canvas.paint(np.ones(xs.shape, bool), np.clip(tone, 0, 255).astype(np.uint8), normal=UP, height=0)
        if variant == 1:                                   # un nœud, loin des bords
            for size, shade in ((4, 1.14), (3, 0.72), (1.6, 0.5)):
                canvas.paint(ellipse(canvas, 17, 15, size, size * 0.66)[0], np.clip(TIMBER[2] * 0.86 * shade, 0, 255).astype(np.uint8))
    return draw


def mat(canvas):
    """Le seuil : un paillasson de feuilles tressées."""
    heartwood(0)(canvas)
    for row in range(4):
        for column in range(5):
            x = 5.5 + column * 5.2 + (row % 2) * 1.4
            ribbon(canvas, 28, (x - 3.4, 11 + row * 4.4), (x, 9 + row * 4.4), (x + 3.8, 12 + row * 4.4), 4.8, CROWN, 0.4 + 0.1 * ((row + column) % 3))


def bark_top(canvas):
    """La tranche du tronc, vue d'en haut : des cernes serrés."""
    ring = np.mod(canvas.ys + 1.5 * np.sin(2 * np.pi * canvas.xs / CELL), 8)
    canvas.paint(np.ones(ring.shape, bool), flat(BROWN, 0.26 + 0.24 * (ring < 1) + 0.1 * (pinned_noise(canvas, 8, 8, 5721) > 0.6)), normal=UP, height=WALL_PX - BAND)


def bark_wall(variant):
    """La paroi : des côtes de bois rondes qui montent, chacune éclairée à gauche, des filets de sève d'or, de la mousse au pied."""
    def draw(canvas):
        xs, ys = canvas.xs, canvas.ys
        sway = 2.4 * np.sin(2 * np.pi * ys / WALL_PX * 1.5)
        rib = np.mod(xs + sway, 16) / 16
        cord = np.floor(np.mod(xs + sway, 32) / 16)
        fibre = pinned_noise(canvas, 2, 14, 5730, variant, pin_rows=False) > 0.74
        value = 0.62 - 0.46 * rib + 0.06 * cord - 0.12 * fibre + 0.1 * (ys > 56) - 0.1 * (ys < 18)
        height = np.clip(WALL_PX - ys, 0, WALL_PX)
        canvas.paint(ys >= BAND, flat(BROWN, value), normal=FACADE_NORMAL, height=height)
        canvas.paint((ys >= BAND) & (rib > 0.93), SOIL[0])
        if variant == 0:                                   # un filet de sève, qui descend entre deux côtes
            line, _ = stroke(canvas, bezier((13, 14), (18, 36), (12, 58)), 2.2, 1.2)
            canvas.paint(line, GOLD[2])
            canvas.paint(line & (np.mod(ys, 9) < 3), GOLD[4])
            blob(canvas, WALL_PX, 12, 60, 2.4, 3, GOLD, 0.62)
        if variant == 1:                                   # deux champignons en étagère
            for x, y, size in ((11, 30, 5), (19, 42, 4)):
                blob(canvas, WALL_PX, x, y + 1.4, size, size * 0.4, WHITE, 0.4)
                blob(canvas, WALL_PX, x, y, size, size * 0.46, ORANGE, 0.6)
        for x in range(0, 32, 4):                          # la mousse au pied, la même à chaque raccord
            tall = 3 + 2.6 * np.sin(x * 1.9)
            canvas.paint((np.abs(xs - x - 1.5) < 2.4) & (ys > WALL_PX - 1 - tall), LIME[2])
            canvas.paint((np.abs(xs - x - 1) < 1.2) & (np.abs(ys - (WALL_PX - tall)) < 1), LIME[3])
        top = type(canvas)(1, 1)
        bark_top(top)
        colours = np.zeros(canvas.rgba.shape[:2] + (3,), np.uint8)
        colours[:BAND] = top.rgb[:BAND]
        canvas.paint(ys < BAND, colours, normal=UP, height=WALL_PX - BAND)
        canvas.paint(ys == BAND, SOIL[0])
    return draw


def rings_rug(canvas):
    """Les cernes du vieux tronc, au milieu du sol : un anneau par siècle, polis, avec leurs fentes."""
    x, y, rx, ry = canvas.width_px / 2, canvas.height_px / 2, canvas.width_px / 2 - 3, canvas.height_px / 2 - 3
    dx, dy = (canvas.xs + 0.5 - x) / rx, (canvas.ys + 0.5 - y) / ry
    way, far = np.arctan2(dy, dx), np.hypot(dx, dy)
    far = far * (1 + 0.035 * np.sin(way * 3 + 1) + 0.02 * np.sin(way * 7))
    disc = far < 0.97
    ring = np.mod(far * 9.5, 1)
    canvas.paint(disc, flat(TIMBER, 0.7 - 0.2 * (ring < 0.2) - 0.1 * (np.floor(far * 9.5) % 2) + 0.06 * (dx + dy < 0)), normal=UP, height=1)
    canvas.paint(disc & (far > 0.88), BROWN[2])
    canvas.paint(disc & (far > 0.88) & (dx + dy < -0.4), BROWN[3])
    for turn, near in ((0.5, 0.45), (2.4, 0.6), (4.1, 0.35), (5.3, 0.7)):
        canvas.paint(disc & (np.abs(np.angle(np.exp(1j * (way - turn)))) * far < 0.012) & (far > near), TIMBER[1])
    blob(canvas, 4, x, y, 5, 3.4, BROWN, 0.4)
    outline(canvas, disc)


# ---------------------------------------------------------------- les meubles

def finish(canvas):
    outline(canvas, canvas.rgba[..., 3] == 255)                                          # l'ombre au sol n'a pas de cerne
    np.minimum(canvas.height, 255, out=canvas.height)


def shadow(canvas, x, y, rx, ry):
    free = ellipse(canvas, x, y, rx, ry)[0] & (canvas.rgba[..., 3] == 0)
    canvas.rgba[free] = (30, 14, 24, 110)


def root(canvas, foot, start, bend, end, wide, tip, value=0.55):
    mask, _ = stroke(canvas, bezier(start, bend, end), wide, tip)
    upright = abs(end[1] - start[1]) > abs(end[0] - start[0])                             # clair à l'ouest s'il monte, dessus s'il file
    first, length = mask.argmax(int(upright)), np.maximum(mask.sum(int(upright)), 1)
    across = (canvas.xs - first[:, None]) / length[:, None] if upright else (canvas.ys - first[None, :]) / length[None, :]
    grain = noise_2d(canvas, *((1.6, 9) if upright else (9, 1.6)), 57) > 0.7
    lay(canvas, foot, mask, BROWN, value + 0.24 - 0.5 * across - 0.16 * grain)


def candle(canvas, foot, x, y, tall=7):
    plank(canvas, foot, (x, y), (x, y - tall), 4, CREAM, 0.62)
    blob(canvas, foot, x, y - tall - 4, 2.1, 3.4, ORANGE, 0.72)
    blob(canvas, foot, x, y - tall - 3.4, 1.1, 1.9, GOLD, 0.95, line=False)


def jar(canvas, foot, x, y, size, ramp):
    blob(canvas, foot, x, y - size, size * 0.86, size, ramp, 0.56)
    plank(canvas, foot, (x - size * 0.5, y - size * 2), (x + size * 0.5, y - size * 2), 2.4, TIMBER, 0.55)
    shine(canvas, x - size * 0.34, y - size * 1.2, 0.8, 1.6)


def acorn(canvas, foot, x, y, size, tilt=0.0):
    blob(canvas, foot, x, y, size * 0.8, size, CINNAMON, 0.6, tilt)
    blob(canvas, foot, x + np.sin(tilt) * size, y - np.cos(tilt) * size * 0.8, size, size * 0.55, BROWN, 0.6, tilt)
    shine(canvas, x - size * 0.3, y, 0.7, 1.2)


def mushroom(canvas, foot, x, y, tall, cap, ramp, spots=True):
    plank(canvas, foot, (x, y), (x, y - tall), cap * 0.55, CREAM, 0.6)
    blob(canvas, foot, x, y - tall, cap, cap * 0.62, ramp, 0.58)
    if spots:
        for dx, dy in ((-0.45, -0.1), (0.1, -0.3), (0.5, 0.05)):
            shine(canvas, x + dx * cap, y - tall + dy * cap, cap * 0.13 + 0.4, cap * 0.1 + 0.4)


def sap_spring(canvas):
    """La source de sève : des racines dressées en arche, un cœur d'or qui coule dans un bassin de bois."""
    foot, middle = foot_of(canvas), canvas.width_px / 2
    shadow(canvas, middle, foot - 3, 46, 7)
    for side in (-1, 1):
        root(canvas, foot, (middle + side * 40, foot - 16), (middle + side * 46, foot - 84), (middle + side * 6, foot - 100), 15, 8, 0.55 - 0.08 * side)
        root(canvas, foot, (middle + side * 25, foot - 20), (middle + side * 30, foot - 62), (middle + side * 3, foot - 84), 10, 6, 0.62 - 0.08 * side)
    glow = np.hypot((canvas.xs - middle) / 15, (canvas.ys - foot + 62) / 26)
    lay(canvas, foot, glow < 1, ORANGE, 0.9 - 0.6 * glow)
    blob(canvas, foot, middle, foot - 64, 9, 13, GOLD, 0.72)
    shine(canvas, middle - 3, foot - 69, 1.8, 3.4)
    for x, top, low in ((-4, 54, 22), (3, 52, 20), (0, 58, 20)):
        ribbon(canvas, foot, (middle + x, foot - top), (middle + x * 1.5, foot - (top + low) / 2), (middle + x * 1.2, foot - low), 4, GOLD, 0.7, "stem")
    blob(canvas, foot, middle, foot - 14, 40, 13, BROWN, 0.5, contrast=0.3)                  # le bassin
    blob(canvas, foot, middle, foot - 20, 34, 8.6, TIMBER, 0.6, contrast=0.2)
    blob(canvas, foot, middle, foot - 19.4, 29, 6.4, GOLD, 0.45, contrast=0.26)
    for x, y, rx in ((-10, 20, 6), (9, 18, 8), (0, 21, 4)):
        canvas.paint(ellipse(canvas, middle + x, foot - y, rx, 0.9)[0], GOLD[4])
    for x, tall, cap in ((-41, 9, 6), (-34, 5, 4), (42, 8, 6)):
        mushroom(canvas, foot, middle + x, foot - 2, tall, cap, BLUE)
    for x, y, size in ((-37, 48, 8), (38, 56, 8), (-14, 97, 9), (12, 98, 8)):
        blob(canvas, foot, middle + x, foot - y, size, size * 0.6, LIME, 0.5)
    finish(canvas)


def hammock(canvas):
    """Le hamac de Bourrasque : une grande feuille pendue entre deux souches, un oreiller de duvet, une couverture de pétales."""
    foot, wide = foot_of(canvas), canvas.width_px
    shadow(canvas, wide / 2, foot - 8, 36, 6)
    for x in (9, wide - 9):
        root(canvas, foot, (x, foot - 3), (x + (2 if x < 20 else -2), foot - 30), (x, foot - 54), 12, 9)
        blob(canvas, foot, x, foot - 55, 6.6, 4, TIMBER, 0.6)
        blob(canvas, foot, x - 1, foot - 4, 8, 3.6, LIME, 0.5)
    for x, way in ((12, 1), (wide - 12, -1)):
        for drop in (0, 5):
            ribbon(canvas, foot, (x, foot - 48), (x + way * 6, foot - 42 + drop), (x + way * 14, foot - 34 + drop), 2, CREAM, 0.5, "stem")
    dx = (canvas.xs + 0.5 - wide / 2) / (wide / 2 - 14)
    top, low = foot - 36 + 8 * (1 - dx ** 2), foot - 31 + 19 * np.sqrt(np.clip(1 - dx ** 2, 0, 1))
    leaf = (np.abs(dx) < 1) & (canvas.ys > top) & (canvas.ys < low)
    lay(canvas, foot, leaf, CROWN, 0.7 - 0.024 * (canvas.ys - top) - 0.14 * (np.mod(canvas.xs + 0.5 * canvas.ys, 9) < 1.3))
    blob(canvas, foot, 29, foot - 31, 11, 6, WHITE, 0.6)
    cover = leaf & (canvas.xs > 40) & (canvas.ys < low - 5)
    lay(canvas, foot, cover, ROSE, 0.62 - 0.02 * (canvas.ys - top) - 0.2 * (np.mod(canvas.xs - 0.4 * canvas.ys, 8) < 1.2))
    canvas.paint(cover & (canvas.xs < 44), WHITE[2])
    finish(canvas)


def root_shelves(canvas):
    """L'étagère de racines : trois planches vivantes, des bocaux de sève et de baies, des livres d'écorce, des noisettes."""
    foot, wide = foot_of(canvas), canvas.width_px
    lay(canvas, foot, (canvas.xs > 6) & (canvas.xs < wide - 6) & (canvas.ys > foot - 72) & (canvas.ys < foot - 2), SOIL, 0.12)
    for x, way in ((8, 1), (wide - 8, -1)):
        root(canvas, foot, (x, foot - 1), (x - way * 7, foot - 40), (x + way * 5, foot - 77), 11, 8)
    root(canvas, foot, (10, foot - 74), (wide / 2, foot - 86), (wide - 10, foot - 74), 9, 9, 0.6)
    for level in (6, 28, 51):
        plank(canvas, foot, (9, foot - level), (wide - 9, foot - level), 5, TIMBER, 0.62)
    for x, level, size, ramp in ((20, 9, 6, RED), (33, 9, 5, LILAC), (74, 9, 6.4, GOLD), (22, 31, 5.4, GOLD), (76, 31, 5, BLUE), (64, 54, 5, SEA), (78, 54, 6, RED)):
        jar(canvas, foot, x, foot - level, size, ramp)
    for index, (tall, ramp) in enumerate(((14, RED), (12, BLUE), (15, SEA), (13, GOLD), (14, LILAC))):      # les livres
        x = 37 + index * 5
        lay(canvas, foot, (np.abs(canvas.xs - x) < 2.4) & (canvas.ys > foot - 31 - tall) & (canvas.ys <= foot - 31), ramp, 0.56 - 0.1 * (canvas.xs - x))
        canvas.paint((np.abs(canvas.xs - x) < 2) & (np.abs(canvas.ys - foot + 28 + tall) < 0.6), GOLD[3])
    for x, y in ((46, 13), (55, 13), (50.5, 18)):
        acorn(canvas, foot, x, foot - y, 3.8)
    blob(canvas, foot, 27, foot - 59, 9, 5, BROWN, 0.5)                                           # un petit nid, ses deux œufs
    for x in (24, 30):
        blob(canvas, foot, x, foot - 63, 3, 3.8, BLUE, 0.8)
    candle(canvas, foot, 47, foot - 54)
    for x, y in ((14, 78), (50, 82), (84, 77)):
        blob(canvas, foot, x, foot - y, 9, 4.4, LIME, 0.52)
        ribbon(canvas, foot, (x, foot - y), (x + 3, foot - y + 8), (x + 1, foot - y + 15), 4, LIME, 0.5)
    finish(canvas)


def stump_table(canvas):
    """La table : une souche aux cernes clairs, un bougeoir, deux tasses en cupule de gland, une tarte aux baies."""
    foot, middle = foot_of(canvas), canvas.width_px / 2
    shadow(canvas, middle, foot - 2, 44, 6)
    for x in (-34, 34, -14, 15):
        root(canvas, foot, (middle + x * 0.7, foot - 16), (middle + x, foot - 7), (middle + x * 1.18, foot - 2), 11, 5)
    lay(canvas, foot, (np.abs(canvas.xs + 0.5 - middle) < 34) & (canvas.ys > foot - 23) & (canvas.ys < foot - 6), BROWN,
        0.6 - 0.012 * (canvas.xs - middle) - 0.2 * (np.mod(canvas.xs, 7) < 1.2))
    blob(canvas, foot, middle, foot - 24, 42, 11, TIMBER, 0.72, contrast=0.14)
    far = np.hypot((canvas.xs + 0.5 - middle) / 42, (canvas.ys + 0.5 - foot + 24) / 11)
    canvas.paint((far < 0.86) & (np.mod(far * 5, 1) < 0.2), TIMBER[2])
    blob(canvas, foot, middle - 20, foot - 26, 8, 4, CINNAMON, 0.6)
    blob(canvas, foot, middle - 20, foot - 27.4, 6, 2.6, RED, 0.6)
    for x, y in ((13, 20), (26, 25)):
        blob(canvas, foot, middle + x, foot - y, 3.8, 3.2, BROWN, 0.6)
        blob(canvas, foot, middle + x, foot - y - 1.8, 2.8, 1.2, GOLD, 0.6)
    candle(canvas, foot, middle - 1, foot - 27, 9)
    finish(canvas)


def nest(canvas):
    """Le grand nid : des branches tressées, un lit de duvet, trois œufs tachetés, deux plumes."""
    foot, middle = foot_of(canvas), canvas.width_px / 2
    shadow(canvas, middle, foot - 3, 31, 7)
    blob(canvas, foot, middle, foot - 15, 30, 14, BROWN, 0.42, contrast=0.3)
    blob(canvas, foot, middle, foot - 24, 24, 8, SOIL, 0.14, contrast=0.1)
    blob(canvas, foot, middle, foot - 22, 21, 6.4, WHITE, 0.4, contrast=0.2)
    for x, y, size, ramp in ((-10, 28, 8, SEA), (9, 28, 8, ROSE), (0, 25, 8.6, BLUE)):
        blob(canvas, foot, middle + x, foot - y, size, size * 1.24, ramp, 0.72, contrast=0.3)
        for dx, dy in ((-2, 2), (3, -1), (1, 5), (-3, -4)):
            canvas.paint(ellipse(canvas, middle + x + dx, foot - y + dy, 1.2, 1)[0], ramp[1])
        shine(canvas, middle + x - size * 0.35, foot - y - size * 0.6, 1.4, 2)
    for index in range(13):                                                                 # les branches du bord
        way = np.pi * (0.03 + 0.94 * index / 12)
        x, y = middle + np.cos(way) * 26, foot - 15 + np.sin(way) * 7.5
        tilt = (index % 3 - 1) * 4
        plank(canvas, foot, (x - 9, y + tilt), (x + 9, y - tilt), 3.4, (TIMBER, BROWN, CINNAMON)[index % 3], 0.55)
    for x, lean, ramp in ((-22, -4, WHITE), (23, 4, GOLD)):
        ribbon(canvas, foot, (middle + x, foot - 14), (middle + x + lean * 0.3, foot - 28), (middle + x + lean, foot - 40), 7, ramp, 0.6)
    finish(canvas)


def glow_mushrooms(canvas):
    """Des champignons qui luisent, bleu clair, en bouquet."""
    foot = foot_of(canvas)
    shadow(canvas, 16, foot - 1, 13, 3)
    for x, tall, cap in ((9, 21, 6.6), (22, 27, 8.4), (15, 13, 6), (26, 9, 4.6), (6, 7, 4)):
        plank(canvas, foot, (x, foot - 2), (x, foot - tall), cap * 0.5, WHITE, 0.55)
        blob(canvas, foot, x, foot - tall, cap, cap * 0.72, BLUE, 0.72)
        blob(canvas, foot, x, foot - tall + cap * 0.5, cap * 0.8, cap * 0.2, WHITE, 0.7, line=False)
        shine(canvas, x - cap * 0.36, foot - tall - cap * 0.24, cap * 0.2, cap * 0.18)
    finish(canvas)


def fern(canvas):
    """Une fougère dans un pot de racine."""
    foot = foot_of(canvas)
    shadow(canvas, 16, foot - 1, 11, 3)
    for turn, reach in ((-1.35, 15), (1.35, 15), (-0.95, 23), (0.95, 23), (-0.5, 28), (0.5, 27), (0, 31)):
        tip = (16 + np.sin(turn) * min(reach, 14.5), foot - 14 - np.cos(turn) * reach)
        line = bezier((16, foot - 13), (16 + np.sin(turn) * 7, foot - 17 - reach * 0.7), tip)
        for index in range(12, len(line) - 1, max(3, len(line) // 9)):
            px, py = line[index]
            size = 4.6 * (1 - 0.6 * index / len(line))
            for side in (-1, 1):
                ribbon(canvas, foot, (px, py), (px + side * size * 0.6, py), (px + side * size, py + size * 0.7), 2.6, LIME, 0.58 - 0.12 * side, line=False)
        canvas.paint(stroke(canvas, line, 1.2)[0], DEEP[2])
    blob(canvas, foot, 16, foot - 7, 9.4, 7, BROWN, 0.55)
    blob(canvas, foot, 16, foot - 12.6, 8.4, 2.6, SOIL, 0.2)
    finish(canvas)


def acorn_basket(canvas):
    """Un panier d'osier débordant de glands."""
    foot = foot_of(canvas)
    shadow(canvas, 16, foot - 1, 13, 3)
    for x, y, tilt in ((9, 18, -0.4), (22, 18, 0.5), (16, 21, 0), (12, 14, 0.3), (20, 14, -0.3)):
        acorn(canvas, foot, x, foot - y, 4.6, tilt)
    half = 11 + 0.1 * (foot - canvas.ys)
    body = (np.abs(canvas.xs + 0.5 - 16) < half) & (canvas.ys > foot - 13) & (canvas.ys < foot - 1)
    weave = (np.floor(canvas.xs / 4) + np.floor((canvas.ys - foot) / 3)) % 2
    lay(canvas, foot, body, TIMBER, 0.5 + 0.18 * weave - 0.014 * (canvas.xs - 16))
    plank(canvas, foot, (4, foot - 13), (28, foot - 13), 3.6, TIMBER, 0.62)
    finish(canvas)


def mushroom_stool(canvas):
    foot = foot_of(canvas)
    shadow(canvas, 16, foot - 1, 10, 3)
    mushroom(canvas, foot, 16, foot - 2, 13, 12, RED)
    finish(canvas)


# ---------------------------------------------------------------- contre la paroi

def knot_window(canvas):
    """La fenêtre ronde, percée dans un nœud : le ciel et la cime au travers, un rebord de mousse."""
    foot, x, y = canvas.height_px, canvas.width_px / 2, 25
    blob(canvas, foot, x, y, 27, 23, BROWN, 0.62)
    blob(canvas, foot, x, y, 22, 18.4, TIMBER, 0.62)
    pane = blob(canvas, foot, x, y, 18, 14.8, BLUE, 0.9, contrast=0.2)
    for px, py, size in ((-9, 8, 8), (4, 10, 9), (13, 6, 6)):
        canvas.paint(pane & ellipse(canvas, x + px, y + py, size, size * 0.7)[0], CROWN[3])
        canvas.paint(pane & ellipse(canvas, x + px - 2, y + py - 2, size * 0.6, size * 0.36)[0], CROWN[4])
    canvas.paint(pane & ((np.abs(canvas.xs - x) < 1.4) | (np.abs(canvas.ys - y) < 1.4)), TIMBER[1])
    for px in (-19, -9, 1, 11, 20):
        blob(canvas, foot, x + px, y + 20 - abs(px) * 0.16, 6.4, 3.4, LIME, 0.52)
    for px in (-13, 14):
        blob(canvas, foot, x + px, y + 16, 2.6, 2.4, ROSE, 0.8)
        blob(canvas, foot, x + px, y + 16, 1, 1, GOLD, 0.7, line=False)
    finish(canvas)


def garland(canvas):
    """Une guirlande de feuilles et de lanternes-glands, pendue en deux vagues."""
    foot, wide = canvas.height_px, canvas.width_px
    for start, end in ((3, wide / 2), (wide / 2, wide - 3)):
        line = bezier((start, 6), ((start + end) / 2, 32), (end, 6), 60)
        canvas.paint(stroke(canvas, line, 1.6)[0], SOIL[1])
        for index in range(2, 60, 5):
            x, y = line[index]
            for side in (-1, 1):
                ribbon(canvas, foot, (x, y), (x + side * 2, y + 3), (x + side * 4, y + 7), 4, CROWN, 0.56 - 0.1 * side)
        for index in (14, 30, 46):
            x, y = line[index]
            plank(canvas, foot, (x, y), (x, y + 6), 1.4, SOIL, 0.4)
            blob(canvas, foot, x, y + 11, 4, 5, GOLD, 0.66)
            blob(canvas, foot, x, y + 6.8, 4.4, 2.2, BROWN, 0.6)
            shine(canvas, x - 1.4, y + 10, 0.8, 1.6)
    finish(canvas)


def owl_nook(canvas):
    """Une niche dans la paroi, une chouette ronde qui veille."""
    foot = canvas.height_px
    blob(canvas, foot, 16, 21, 15, 18, BROWN, 0.6)
    blob(canvas, foot, 16, 22, 11.6, 14.6, SOIL, 0.05)
    blob(canvas, foot, 16, 26, 9, 10.6, CINNAMON, 0.56)
    blob(canvas, foot, 16, 29, 5.6, 7, CREAM, 0.6)
    for x, y in ((14, 27), (18, 27), (16, 30), (14, 33), (18, 33)):
        canvas.paint(ellipse(canvas, x, y, 1.1, 0.8)[0], CINNAMON[2])
    for side in (-1, 1):
        ribbon(canvas, foot, (16 + side * 8, 21), (16 + side * 10, 28), (16 + side * 6, 35), 5, BROWN, 0.6)
        ribbon(canvas, foot, (16 + side * 4, 17), (16 + side * 6, 14), (16 + side * 8, 11), 4, CINNAMON, 0.5)
        blob(canvas, foot, 16 + side * 4, 20, 4, 4, CREAM, 0.7)
        blob(canvas, foot, 16 + side * 4, 20, 2.7, 2.7, GOLD, 0.6, line=False)
        canvas.paint(ellipse(canvas, 16 + side * 4, 20, 1.3, 1.6)[0], SOIL[0])
        shine(canvas, 16 + side * 4 - 0.8, 19.2, 0.6, 0.6)
    canvas.paint(polygon(canvas, ((14.6, 22), (17.4, 22), (16, 25.4))), ORANGE[2])
    plank(canvas, foot, (4, 37), (28, 37), 4.4, TIMBER, 0.6)
    finish(canvas)


def honeycomb(canvas):
    """Un rayon de miel accroché à la paroi, qui goutte ; deux abeilles."""
    foot = canvas.height_px
    for row in range(5):
        for column in range(3 + row % 2):
            x, y = 16 + (column - (2 + row % 2) / 2) * 7, 8 + row * 6
            blob(canvas, foot, x, y, 4.2, 3.9, GOLD, 0.62)
            canvas.paint(ellipse(canvas, x + 0.4, y + 0.4, 2.2, 2)[0], ORANGE[1] if (row + column) % 3 else GOLD[4])
    for x, low in ((10, 42), (18, 46), (23, 40)):
        ribbon(canvas, foot, (x, 32), (x + 0.5, 36), (x, low), 3.4, GOLD, 0.66, "stem")
        blob(canvas, foot, x, low, 2, 2.6, GOLD, 0.7)
    for x, y in ((5, 14), (27, 24)):
        for side in (-1, 1):
            blob(canvas, foot, x + side * 1.6, y - 2.6, 1.8, 1.3, WHITE, 0.6, side * 0.6)
        blob(canvas, foot, x, y, 3, 2.1, GOLD, 0.62)
        canvas.paint(ellipse(canvas, x, y, 3, 2.1)[0] & (np.mod(canvas.xs - x, 3) < 1), SOIL[0])
    finish(canvas)


def feather_mobile(canvas):
    """Le mobile du vent : un anneau d'osier, des plumes, des perles, un petit moulinet au milieu."""
    foot = canvas.height_px
    far = np.hypot(canvas.xs + 0.5 - 16, canvas.ys + 0.5 - 16)
    plank(canvas, foot, (16, 1), (16, 6), 1.6, SOIL, 0.4)
    lay(canvas, foot, (far < 11.4) & (far > 8.4), TIMBER, 0.75 - 0.018 * (canvas.xs + canvas.ys - 16))
    for index in range(4):
        way = index * np.pi / 2 + 0.4
        ribbon(canvas, foot, (16, 16), (16 + np.cos(way) * 6, 16 + np.sin(way) * 6), (16 + np.cos(way + 0.7) * 8, 16 + np.sin(way + 0.7) * 8), 5, (BLUE, ROSE)[index % 2], 0.66)
    blob(canvas, foot, 16, 16, 2, 2, GOLD, 0.7)
    for x, top, low, ramp in ((7, 24, 44, WHITE), (16, 27, 54, BLUE), (25, 24, 46, GOLD)):
        plank(canvas, foot, (x, top), (x, top + 6), 1.2, SOIL, 0.4)
        blob(canvas, foot, x, top + 6, 2, 2, RED, 0.6)
        ribbon(canvas, foot, (x, top + 8), (x - 2, (top + low) / 2 + 4), (x + 1, low), 7, ramp, 0.6)
    finish(canvas)


def standing_piece(name, wide, tall, draw):
    """Un meuble debout : son ancre est son coin sud-ouest, à 0,06 case du bas (pieces/interior_furniture.foot_of)."""
    return Piece(name, wide, tall, 0, tall - 0.06, False, draw)


def hung(name, wide, tall, up, draw):
    """Ce qui est accroché à la paroi, son bas à `up` cases du sol."""
    return Piece(name, wide, tall, 0, tall + up - 0.06, False, draw)


PIECES = ([Piece(f"heartwood_floor_{'abcd'[variant]}", 1, 1, 0, 0, True, heartwood(variant)) for variant in range(4)]
          + [Piece("heartwood_floor_mat", 1, 1, 0, 0, True, mat), Piece("bark_wall_cap", 1, 1, 0, 0, True, bark_top)]
          + [Piece(f"bark_wall_{'abc'[variant]}", 1, WALL_CELLS, 0, 0, True, bark_wall(variant)) for variant in range(3)]
          + [Piece("tree_rings_rug", 5, 4, 0, 0, False, rings_rug)]
          + [standing_piece(*piece) for piece in (
              ("tree_sap_spring", 3, 3.5, sap_spring), ("tree_hammock", 3, 2.5, hammock), ("tree_root_shelves", 3, 3, root_shelves),
              ("tree_stump_table", 3, 1.75, stump_table), ("tree_nest", 2, 1.75, nest), ("tree_glow_mushrooms", 1, 1.25, glow_mushrooms),
              ("tree_fern", 1, 1.75, fern), ("tree_acorn_basket", 1, 1, acorn_basket), ("tree_mushroom_stool", 1, 1, mushroom_stool))]
          + [hung(*piece) for piece in (("tree_knot_window", 2, 1.75, 0.62, knot_window), ("tree_garland", 3, 1.25, 1.1, garland), ("tree_owl_nook", 1, 1.5, 0.75, owl_nook),
                                        ("tree_honeycomb", 1, 1.75, 0.55, honeycomb), ("tree_feather_mobile", 1, 1.75, 0.55, feather_mobile))])
