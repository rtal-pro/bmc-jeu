"""Deux repères du marais dans le style des bestioles de combat (D57) :
- `marsh_heronry`, la héronnière : deux grands saules et un petit devant, cinq nids, deux hérons ;
- `marsh_wreck`, l'épave sous les nénuphars : l'arrière noyé, l'avant dressé hors de l'eau. La case reste de l'eau, l'image
  est transparente hors du bois et des plantes (D32).
Emprises : maps/marsh_plan.py."""
import numpy as np
from kit.canvas import outline
from kit.charter import VIVID
from kit.strokes import bezier, ellipse, stroke
from kit.vivid import blob, lay, ribbon
from maps.marsh_plan import WRECK
from pieces import Piece
from pieces.marsh_landmarks import RELIEF_TOP, footprint, landmark_piece
from pieces.marsh_objects_vivid import plank, polygon, shine, tufts
from pieces.marsh_plants import lily_pad, star_flower
from pieces.marsh_trees import clump, trunk

BROWN, SOIL, TIMBER, TEAK, INK, STEEL, LIME, DEEP, GOLD, WHITE, RED, BLUE = (VIVID[name] for name in (
    "brown", "soil", "timber", "teak", "ink", "steel", "lime", "deep_green", "gold", "white", "red", "blue"))
WILLOW = VIVID["willow"]


def crown(canvas, foot, puffs, rng, leaf=6.0):
    """Une couronne de saule : des boules de feuillage du fond vers l'avant, chacune frangée de longues feuilles pendantes.
    `puffs` : (x, y, rayon, clarté)."""
    for x, y, radius, light in puffs:
        for way in np.linspace(-np.pi * 1.2, np.pi * 0.2, 9):
            way += rng.uniform(-0.1, 0.1)
            end = (float(np.clip(x + np.cos(way) * radius * 1.2, 3, canvas.width_px - 3)), max(y + np.sin(way) * radius * 1.02 + 3, 3))
            ribbon(canvas, foot, (x + np.cos(way) * radius * 0.4, y + np.sin(way) * radius * 0.4), ((x + end[0]) / 2, (y + end[1]) / 2 - 3), end, leaf * 1.5, WILLOW,
                   light - 0.1 * np.cos(way))
        clump(canvas, foot, x, y, min(radius, x - 2, canvas.width_px - 2 - x), radius * 0.84, WILLOW, rng, light, leaf)
        for way in (np.pi * 0.82, np.pi * 0.62, np.pi * 0.42, np.pi * 0.22):
            start = (x + np.cos(way) * radius * 0.7, y + radius * 0.42)
            ribbon(canvas, foot, start, (start[0] + np.cos(way) * 3, start[1] + radius * 0.3), (start[0] + np.cos(way) * 7, start[1] + radius * 0.62), leaf * 1.4, WILLOW,
                   light - 0.02)


def finish_landmark(canvas, foot, shadows):
    """Le cerne, les ombres au sol, la hauteur plafonnée."""
    outline(canvas, canvas.rgba[..., 3] > 0)
    for x, y, rx, ry in shadows:
        free = ellipse(canvas, x, y, rx, ry)[0] & (canvas.rgba[..., 3] == 0)
        canvas.rgba[free] = (18, 40, 58, 105)
    np.minimum(canvas.height, RELIEF_TOP, out=canvas.height)


def moss(canvas, foot, spots):
    for x, y, rx, ry in spots:
        blob(canvas, foot, x, y, rx, ry, LIME, 0.52, contrast=0.45)


# ---------------------------------------------------------------- la héronnière

def stick_nest(canvas, foot, x, y, half):
    """Un nid : trois rangs de grosses branches croisées, un bord creux."""
    blob(canvas, foot, x, y, half, half * 0.42, BROWN, 0.4)
    blob(canvas, foot, x, y - half * 0.16, half * 0.7, half * 0.2, SOIL, 0.1, line=False)
    for index in range(6):
        middle = x + (index - 2.5) / 2.5 * half * 0.62
        tilt = (index % 3 - 1) * 2
        plank(canvas, foot, (middle - half * 0.4, y + 2 + tilt), (middle + half * 0.4, y + 2 - tilt), 3.2, (TIMBER, BROWN, GOLD)[index % 3], 0.55)


def heron(canvas, foot, x, feet, flip=1):
    """Un héron : corps gris-bleu, cou blanc en S, huppe noire, long bec d'or."""
    for step in (-1.6, 2.4):
        plank(canvas, foot, (x + step, feet), (x + step, feet - 9), 1.8, GOLD, 0.5)
    ribbon(canvas, foot, (x + flip * 3, feet - 13), (x - flip * 7, feet - 12), (x - flip * 13, feet - 6), 6, INK, 0.6)
    blob(canvas, foot, x, feet - 13, 8, 5.4, STEEL, 0.6)
    ribbon(canvas, foot, (x + flip * 5, feet - 14), (x + flip * 12, feet - 20), (x + flip * 6, feet - 28), 4.6, WHITE, 0.72, "stem")
    ribbon(canvas, foot, (x + flip * 5, feet - 15), (x - flip * 3, feet - 17), (x - flip * 9, feet - 10), 6, STEEL, 0.5)
    ribbon(canvas, foot, (x + flip * 8, feet - 29), (x + flip * 13, feet - 29), (x + flip * 20, feet - 26), 3.8, GOLD, 0.55)
    blob(canvas, foot, x + flip * 6.4, feet - 29.6, 4, 3.4, WHITE, 0.72)
    ribbon(canvas, foot, (x + flip * 8, feet - 32), (x + flip * 2, feet - 34), (x - flip * 4, feet - 30), 3, INK, 0.6)
    canvas.paint(ellipse(canvas, x + flip * 7.6, feet - 29.8, 0.9, 0.9)[0], INK[0])


def willow(canvas, foot, foot_x, head, girth, limbs, back, front, rng):
    """Un grand saule : le fond de la couronne, ses branches, son tronc évasé, puis le feuillage de devant."""
    crown(canvas, foot, back, rng, 5.0)
    for tip in limbs:
        trunk(canvas, foot, bezier(head, ((head[0] + tip[0]) / 2 + (tip[0] - head[0]) * 0.2, (head[1] + tip[1]) / 2 + 6), tip), girth * 0.5, girth * 0.22, BROWN, 21, 0.55)
    for side in (-1, 1):
        trunk(canvas, foot, bezier((foot_x, foot - 12), (foot_x + side * girth * 0.5, foot - 3), (foot_x + side * girth, foot)), girth * 0.45, 4, BROWN, 23, 0.55)
    trunk(canvas, foot, bezier((foot_x, foot - girth * 0.45), ((foot_x + head[0]) / 2 - 3, (foot + head[1]) / 2), head), girth, girth * 0.72, BROWN, 25)
    crown(canvas, foot, front, rng, 5.0)


def heronry(canvas):
    rng = np.random.default_rng(4240)
    far_foot, main_foot, near_foot = 346, 366, 378
    willow(canvas, far_foot, 192, (190, 208), 23, ((168, 150), (222, 146), (194, 130)),
           ((180, 84, 24, 0.5), (212, 118, 24, 0.44), (250, 134, 25, 0.36), (165, 122, 23, 0.48), (258, 168, 21, 0.3)),
           ((190, 158, 22, 0.44), (230, 172, 23, 0.34)), rng)
    willow(canvas, main_foot, 113, (100, 252), 31, ((54, 196), (98, 170), (140, 196)),
           ((84, 80, 25, 0.62), (104, 116, 27, 0.58), (62, 120, 26, 0.62), (36, 158, 26, 0.6), (134, 134, 25, 0.48), (30, 190, 20, 0.52)),
           ((62, 212, 22, 0.52), (76, 168, 25, 0.58), (112, 176, 24, 0.5), (138, 186, 22, 0.42)), rng)
    blob(canvas, main_foot, 116, 300, 5.4, 9.4, SOIL, 0.12, contrast=0.1)
    willow(canvas, near_foot, 208, (212, 334), 15, ((196, 300), (244, 306), (222, 292)),
           ((214, 244, 20, 0.56), (244, 250, 19, 0.46), (264, 276, 18, 0.38)), ((212, 278, 21, 0.52), (240, 292, 20, 0.42), (258, 304, 15, 0.34)), rng)
    for x, y, half in ((84, 58, 19), (180, 62, 17), (130, 108, 16), (228, 96, 17), (36, 134, 17)):
        stick_nest(canvas, main_foot, x, y, half)
    heron(canvas, main_foot, 82, 54)
    heron(canvas, main_foot, 230, 92, -1)
    for x, foot in ((80, main_foot), (148, main_foot), (166, far_foot), (184, near_foot), (232, near_foot)):
        tufts(canvas, foot, ((x, 13),))
    finish_landmark(canvas, main_foot, ((118, main_foot, 40, 5), (196, far_foot, 30, 4), (212, near_foot, 24, 4)))


# ---------------------------------------------------------------- l'épave sous les nénuphars

def wreck(canvas):
    """L'épave : une barque bleue dont l'arrière est sous l'eau, l'avant dressé, mousse et nénuphars."""
    foot = 80
    outer = polygon(canvas, ((20, 66), (44, 54), (76, 42), (117, 33), (112, 48), (94, 66), (68, 80), (38, 84), (24, 78)))
    rim = polygon(canvas, ((20, 66), (44, 54), (76, 42), (117, 33), (98, 52), (70, 67), (40, 75), (24, 74)))
    inner = polygon(canvas, ((26, 67), (46, 58), (77, 46.5), (107, 38), (92, 51), (68, 62), (41, 70), (28, 71)))
    lay(canvas, foot, outer, BLUE, 0.52 - 0.014 * (canvas.ys - 60 + (canvas.xs - 60) * 0.35) - 0.2 * (np.mod(canvas.ys + canvas.xs * 0.45, 7) < 1.2))
    lay(canvas, foot, rim, TIMBER, 0.62 + 0.16 * (canvas.ys + canvas.xs * 0.36 < 82))
    lay(canvas, foot, inner, TEAK, 0.3 + 0.2 * (np.mod(canvas.ys + canvas.xs * 0.36, 6) > 1.4))
    plank(canvas, foot, (62, 50), (76, 60), 6, TIMBER, 0.66)
    plank(canvas, foot, (84, 43), (94, 52), 5, TIMBER, 0.6)
    moss(canvas, foot, ((108, 38, 7, 3.4), (98, 42, 6, 3), (100, 54, 6, 4), (78, 65, 7, 3.6), (88, 60, 4.6, 3)))
    outline(canvas, canvas.rgba[..., 3] > 0)
    depth = np.clip((58 - canvas.xs + (canvas.ys - 66) * 0.7) / 34, 0, 1)                # ce qui est noyé : teinté d'eau et à demi effacé
    sunk = (canvas.rgba[..., 3] > 0) & (depth > 0)
    canvas.rgba[sunk, :3] = (canvas.rgb[sunk] * 0.5 + np.array([30, 110, 120]) * 0.5).astype(np.uint8)
    canvas.rgba[sunk, 3] = np.round(200 - 110 * depth[sunk]).astype(np.uint8)
    for x, y, rx, ry in ((66, 81, 30, 5), (50, 88, 16, 3)):                              # les rides claires
        ring = ellipse(canvas, x, y, rx, ry)[0] & ~ellipse(canvas, x, y, rx - 1.4, ry - 1.2)[0] & (canvas.rgba[..., 3] == 0)
        canvas.rgba[ring] = (190, 240, 240, 150)
    oar, _ = stroke(canvas, bezier((92, 86), (100, 85), (108, 83)), 3)                    # la rame cassée qui flotte
    lay(canvas, foot, oar, TIMBER, 0.6)
    blob(canvas, foot, 113, 81.6, 8, 3.6, TIMBER, 0.6, -0.2)
    outline(canvas, oar | ellipse(canvas, 113, 81.6, 8, 3.6, -0.2)[0])
    for x, y, radius, notch, ramp, curl in ((26, 62, 8.6, 0.6, LIME, 0.24), (13, 82, 7.4, 2.4, DEEP, 0.0), (44, 87, 8, 4.4, LIME, 0.26), (12, 68, 5.4, 5.2, DEEP, 0.0),
                                            (120, 72, 6, 1.2, LIME, 0.0), (84, 90, 5.4, 3.4, DEEP, 0.0)):
        lily_pad(canvas, x, y, radius, notch, ramp, curl)
    bloom_box = ellipse(canvas, 30, 60, 10, 8)[0]
    star_flower(canvas, 30, 60, 8.6)
    outline(canvas, (canvas.rgba[..., 3] == 255) & bloom_box)


PIECES = [
    landmark_piece("marsh_heronry", 9, 12, heronry),
    Piece(WRECK, 4, 3, 2, 2.5, False, wreck),
]
