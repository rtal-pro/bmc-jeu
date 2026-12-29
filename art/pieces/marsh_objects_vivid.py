"""Les objets posés du marais, redessinés dans le style des bestioles de combat (D57) : des formes rondes et un peu
exagérées, de gros volumes en aplats francs, un cerne sombre, un reflet net."""
import numpy as np
from PIL import Image, ImageDraw
from kit.canvas import CELL, outline
from kit.charter import VIVID
from kit.strokes import bezier, ellipse, segment, stroke
from kit.vivid import blob, bloom, close, lay, ribbon
from pieces import Piece

LIME, DEEP, GOLD, RED, WHITE, BROWN, SOIL, ORANGE = (VIVID[name] for name in ("lime", "deep_green", "gold", "red", "white", "brown", "soil", "orange"))
TIMBER, TEAK, STEEL, BLUE, INK, STONE = (VIVID[name] for name in ("timber", "teak", "steel", "blue", "ink", "stone"))


def polygon(canvas, points):
    image = Image.new("1", (canvas.width_px, canvas.height_px))
    ImageDraw.Draw(image).polygon([(float(x), float(y)) for x, y in points], fill=1)
    return np.asarray(image, bool)


def plank(canvas, foot, start, end, width, ramp=TIMBER, value=0.55):
    """Une planche ronde aux bouts : une arête claire en haut, une face, un dessous sombre."""
    mask, _ = stroke(canvas, segment(start, end, max(40, int(np.hypot(end[0] - start[0], end[1] - start[1])) * 2)), width)
    dx, dy = end[0] - start[0], end[1] - start[1]
    span = max(np.hypot(dx, dy), 1)
    across = ((canvas.xs + 0.5 - start[0]) * -dy + (canvas.ys + 0.5 - start[1]) * dx) / span / (width / 2)
    across *= 1 if dx > 0.1 or abs(dx) <= 0.1 and dy < 0 else -1
    lay(canvas, foot, mask, ramp, value + np.where(across < -0.45, 0.26, np.where(across > 0.5, -0.26, 0.0)))
    return mask


def tufts(canvas, foot, spots):
    """Quelques brins d'herbe fins au pied, en éventail."""
    for x, size in spots:
        for lean, rise in ((-1, 0.6), (1, 0.7), (0, 1)):
            ribbon(canvas, foot, (x + lean * 0.8, foot + 1), (x + lean * 1.4, foot - size * rise * 0.6), (x + lean * 3.6, foot - size * rise), 1.7, LIME,
                   0.5 + 0.1 * (lean < 1), "sword")


def shine(canvas, x, y, rx=1.0, ry=1.6, colour=WHITE[3]):
    canvas.paint(ellipse(canvas, x, y, rx, ry)[0], colour)


def barrel_up(canvas, foot, x, bottom, half, tall):
    """Un tonneau debout, bien ventru : des douves en aplats, deux cercles d'acier bleu, le couvercle."""
    up = (bottom - canvas.ys - 0.5) / tall
    belly = half * (0.8 + 0.2 * np.sin(np.pi * np.clip(up, 0, 1)))
    across = (canvas.xs + 0.5 - x) / belly
    body = (np.abs(across) < 1) & (up > 0) & (up < 1) | ellipse(canvas, x, bottom - 0.6, half * 0.8, 2.4)[0]
    seams = np.abs(np.mod(across * 2.5 + 0.5, 1) - 0.5) > 0.42
    lay(canvas, foot, body, BROWN, 0.68 - 0.4 * across - 0.24 * seams)
    for level in (0.2, 0.72):
        sag = 1.8 * np.sqrt(np.clip(1 - across ** 2, 0, 1))
        hoop = body & (np.abs(canvas.ys + 0.5 - (bottom - tall * level + sag)) < 1.7)
        lay(canvas, foot, hoop, STEEL, 0.36 - 0.3 * across)
        canvas.paint(hoop & (np.abs(across + 0.45) < 0.12), STEEL[4])
    lid = blob(canvas, foot, x, bottom - tall, half * 0.82, 3.1, TIMBER, 0.62, contrast=0.2)
    canvas.paint(lid & (np.mod(canvas.xs - x, 5) < 1), TIMBER[1])
    shine(canvas, x - half * 0.5, bottom - tall * 0.48, 1.0, 2.6, BROWN[4])


def barrels(canvas):
    foot = 60
    barrel_up(canvas, foot, 10.5, 48, 8.5, 25)
    barrel_up(canvas, foot, 21, 58, 9.5, 28)
    blob(canvas, foot, 7, 54.5, 5.4, 5.4, TIMBER, 0.62)                       # un tonnelet couché, vu par le bout
    blob(canvas, foot, 7, 54.5, 3.4, 3.4, TIMBER, 0.45)
    blob(canvas, foot, 7, 54.5, 1.2, 1.2, SOIL, 0.1, line=False)
    close(canvas, foot, 16, 15, 3)


def crate(canvas, foot, x, bottom, half, tall, ramp, badge=None):
    """Une caisse trapue : un cadre épais, une planche en travers, le dessus clair."""
    box = lambda inset: (np.abs(canvas.xs + 0.5 - x) < half - inset) & (canvas.ys + 0.5 < bottom - inset) & (canvas.ys + 0.5 > bottom - tall + inset)
    top = polygon(canvas, ((x - half, bottom - tall), (x - half + 3, bottom - tall - 4), (x + half - 3, bottom - tall - 4), (x + half - 1, bottom - tall)))
    lay(canvas, foot, top, ramp, 0.88)
    lay(canvas, foot, box(0), ramp, 0.7 - 0.2 * (canvas.xs > x + half - 3) - 0.24 * (canvas.ys > bottom - 2.5))
    lay(canvas, foot, box(3.2), ramp, 0.3 + 0.16 * (np.mod(canvas.ys - bottom, 5) > 1.4), line=False)
    if badge is None:
        plank(canvas, foot, (x - half + 4, bottom - 4), (x + half - 4, bottom - tall + 4), 3.6, ramp, 0.66)
    else:
        blob(canvas, foot, x, bottom - tall / 2, 4.2, 4, badge, 0.6)
        shine(canvas, x - 1.4, bottom - tall / 2 - 1.6, 1.1, 0.9)
    for side_x in (x - half + 1.8, x + half - 1.8):
        for side_y in (bottom - 2, bottom - tall + 2):
            canvas.paint(ellipse(canvas, side_x, side_y, 0.8, 0.8)[0], STEEL[4])


def crates_stack(canvas):
    foot = 60
    crate(canvas, foot, 15, 42, 9, 16, BROWN)
    crate(canvas, foot, 12, 59, 11, 17, TIMBER, RED)
    blob(canvas, foot, 25, 52, 6.4, 7.6, GOLD, 0.52)                           # le sac de grain, noué
    blob(canvas, foot, 25.6, 43.6, 3.6, 2.4, GOLD, 0.66)
    ribbon(canvas, foot, (22, 45.6), (25, 47), (28.6, 45.4), 1.8, BROWN, 0.3, "stem")
    shine(canvas, 22.4, 50, 1.2, 2.4, GOLD[4])
    close(canvas, foot, 16, 15, 3)


def haycock(canvas):
    """La meule : un gros dôme de foin en mèches retombantes, étage sur étage, une fourche plantée."""
    foot = 60
    plank(canvas, foot, (24, 28), (29, 4), 2.6, BROWN, 0.6)
    blob(canvas, foot, 15.5, 42, 14, 18, GOLD, 0.4, contrast=0.4)
    blob(canvas, foot, 15.5, 25, 9, 12, GOLD, 0.5, contrast=0.4)
    for y, half, reach in ((56, 13.5, 6), (48, 13.6, 9), (40, 12.8, 9), (32, 10.6, 9), (24, 7.6, 8), (17, 3.6, 7)):
        for index, side in enumerate(np.linspace(-1, 1, max(3, int(half / 1.9)))):      # les mèches, du bas vers le haut
            x = 15.5 + side * half * 0.86
            sag = 2.5 * side ** 2
            ribbon(canvas, foot, (x - side, y - reach * 0.55 - sag), (x + side * 1.6, y), (x + side * 2.6, min(y + reach * 0.5 - sag, 60)), 5.4, GOLD,
                   0.56 - 0.2 * side + 0.08 * (index % 2))
    close(canvas, foot, 16, 15, 3)


def eel_trap(canvas, foot, x, y, half, thick):
    """Une nasse d'osier : une bouteille ventrue, ses cercles, sa gueule noire."""
    left = (canvas.xs + 0.5 - (x - half)) / (2 * half)
    radius = thick * (0.62 + 0.38 * np.sin(np.pi * np.clip(left * 0.9 + 0.15, 0, 1)))
    down = (canvas.ys + 0.5 - y) / radius
    body = (np.abs(down) < 1) & (left > 0) & (left < 1)
    lay(canvas, foot, body, TIMBER, 0.66 - 0.36 * down - 0.2 * (np.mod(canvas.ys - y, 3) < 1))
    for at in (0.3, 0.55, 0.8):
        hoop = body & (np.abs(left - at - 0.03 * np.sqrt(np.clip(1 - down ** 2, 0, 1))) < 0.035 + 0.6 / half / 2)
        lay(canvas, foot, hoop, BROWN, 0.6 - 0.3 * down)
    blob(canvas, foot, x - half + 1.4, y, 2.8, thick * 0.74, TIMBER, 0.75)
    blob(canvas, foot, x - half + 1.2, y, 1.6, thick * 0.46, INK, 0.1, line=False)


def eel_traps(canvas):
    foot = 28
    eel_trap(canvas, foot, 18, 11, 10, 6)
    eel_trap(canvas, foot, 15, 21.6, 12.5, 6.8)
    ribbon(canvas, foot, (27, 21), (31.5, 24), (27.5, 28), 1.8, RED, 0.5, "stem")
    tufts(canvas, foot, ((29, 9),))
    close(canvas, foot, 16, 14, 2.6)


def log_pile(canvas):
    """Le tas de bûches : six gros rondins vus par le bout, leurs cernes, et le billot à la hache."""
    foot = 36
    for x, y in ((7, 30), (18.5, 30), (30, 30), (12.8, 20.5), (24.2, 20.5), (18.5, 11)):
        blob(canvas, foot, x, y, 6.1, 5.8, BROWN, 0.42)
        blob(canvas, foot, x, y, 4.5, 4.2, TIMBER, 0.72, contrast=0.2)
        ring = np.hypot((canvas.xs + 0.5 - x) / 4.5, (canvas.ys + 0.5 - y) / 4.2)
        canvas.paint((ring > 0.42) & (ring < 0.64), TIMBER[2])
    block = (np.abs(canvas.xs + 0.5 - 50) < 8) & (canvas.ys > 22) & (canvas.ys < 36) | ellipse(canvas, 50, 35, 8, 2.4)[0]
    lay(canvas, foot, block, BROWN, 0.6 - 0.045 * (canvas.xs - 50) - 0.2 * (np.mod(canvas.xs, 4) < 1))
    blob(canvas, foot, 50, 22.5, 8, 3.4, TIMBER, 0.75, contrast=0.2)
    plank(canvas, foot, (49, 18), (59, 5), 2.8, TIMBER, 0.6)
    lay(canvas, foot, polygon(canvas, ((43, 13), (47, 11), (52, 15), (50, 21), (45, 22.5))), STEEL, 0.66 - 0.05 * (canvas.xs - 47))
    canvas.paint(polygon(canvas, ((43, 13), (45, 22.5), (46, 21), (44.6, 13))), STEEL[5])
    tufts(canvas, foot, ((40, 9), (61, 7)))
    close(canvas, foot, 32, 30, 3)


def fence(canvas):
    """La barrière : deux pieux taillés en pointe, deux grosses traverses ; bord à bord, elle se prolonge."""
    foot = 36
    for y in (17, 27):
        plank(canvas, foot, (-3, y), (35, y + 0.5), 5, TIMBER, 0.56)
    for x in (6.5, 25.5):
        post = polygon(canvas, ((x - 3.4, 36), (x - 3.4, 9), (x, 4), (x + 3.4, 9), (x + 3.4, 36)))
        lay(canvas, foot, post, BROWN, 0.66 - 0.09 * (canvas.xs + 0.5 - x))
        canvas.paint(polygon(canvas, ((x - 3.4, 9), (x, 4), (x + 0.4, 9))), TIMBER[4])
        for y in (17, 27):
            canvas.paint(ellipse(canvas, x, y, 1.1, 1.1)[0], STEEL[4])
    tufts(canvas, foot, ((3, 8), (15, 10), (29, 9)))
    close(canvas, foot, 16, 15, 2.4)


def milestone(canvas):
    """La borne : une grosse pierre blanche arrondie, sa bande rouge, son chiffre gravé, une fleur au pied."""
    foot = 28
    body = polygon(canvas, ((5, 28), (5, 11), (7, 6), (11, 3), (18, 3), (22, 6), (24, 11), (24, 28)))
    side = body & (canvas.xs > 20 - 0.05 * np.maximum(12 - canvas.ys, 0) ** 2)
    lay(canvas, foot, body, WHITE, 0.74 - 0.012 * (canvas.ys - 4))
    lay(canvas, foot, side, WHITE, 0.3, line=False)
    band = body & (np.abs(canvas.ys - 11.5) < 2.5)
    lay(canvas, foot, band, RED, 0.6 - 0.22 * side, line=False)
    for x, y, wide, tall in ((11, 17, 1, 6), (14, 17, 4, 1), (17, 17, 1, 3), (14, 19.6, 4, 1), (14, 22, 4, 1)):      # « 12 », gravé
        canvas.paint((np.abs(canvas.xs + 0.5 - x) < wide / 2 + 0.3) & (canvas.ys >= y) & (canvas.ys < y + tall), INK[2])
    shine(canvas, 9.5, 7, 1.4, 1.2)
    tufts(canvas, foot, ((6, 8), (22, 9)))
    bloom(canvas, foot, 27.5, 24, 3.4, 5, GOLD, ORANGE)
    close(canvas, foot, 16, 13, 2.4)


def mossy_chest(canvas):
    """Le coffre moussu : une caisse large, un couvercle en demi-tonneau, des ferrures d'or, une grosse serrure, la mousse."""
    foot = 60
    body = (np.abs(canvas.xs + 0.5 - 16) < 13.5) & (canvas.ys >= 46) & (canvas.ys < 59)
    lay(canvas, foot, body, BROWN, 0.5 - 0.012 * (canvas.xs - 8) - 0.24 * (np.isin(canvas.ys, (50, 54))))
    lid = (np.abs(canvas.xs + 0.5 - 16) < 14.8) & (canvas.ys >= 33) & (canvas.ys < 46)
    lid &= ~((np.abs(canvas.xs + 0.5 - 16) > 12.8) & (canvas.ys < 35))
    lay(canvas, foot, lid, BROWN, 0.92 - 0.05 * (canvas.ys - 33) - 0.2 * (np.isin(canvas.ys, (37, 41))))
    for x in (6, 26):                                                          # les ferrures
        lay(canvas, foot, (np.abs(canvas.xs + 0.5 - x) < 2.2) & (body | lid), GOLD, 0.72 - 0.022 * (canvas.ys - 34))
    lay(canvas, foot, (np.abs(canvas.xs + 0.5 - 16) < 14.8) & (canvas.ys >= 44) & (canvas.ys < 47), GOLD, 0.62 - 0.014 * (canvas.xs - 8))
    lay(canvas, foot, (np.abs(canvas.xs + 0.5 - 16) < 3.6) & (canvas.ys >= 43) & (canvas.ys < 52), GOLD, 0.8 - 0.05 * (canvas.ys - 43))
    canvas.paint(ellipse(canvas, 16, 46.6, 1.3, 1.3)[0] | (np.abs(canvas.xs + 0.5 - 16) < 0.8) & (canvas.ys >= 47) & (canvas.ys < 50), INK[0])
    for x, y, rx, ry in ((22, 33.5, 5, 2.6), (27.5, 36, 3.4, 4.4), (15.5, 33, 4, 2), (28, 41, 2.4, 2.6)):
        blob(canvas, foot, x, y, rx, ry, LIME, 0.55, contrast=0.5)
    shine(canvas, 9.8, 35.6, 1.6, 0.8, BROWN[4])
    tufts(canvas, foot, ((3, 8), (30, 9)))
    close(canvas, foot, 16, 15, 3)


def skep_hive(canvas):
    """La ruche de paille : des boudins dorés empilés, un toit pointu, une bouche noire et trois abeilles rondes."""
    foot = 60
    for x in (8, 24):
        plank(canvas, foot, (x, 59), (x, 52), 4.4, BROWN, 0.6)
    plank(canvas, foot, (3, 50), (29, 50), 5, BROWN, 0.6)
    for y, half in ((45, 12), (39.5, 12), (34, 10.6), (28.8, 8.4), (24.4, 5.4)):
        blob(canvas, foot, 16, y, half, 3.9, GOLD, 0.6, contrast=0.55)
    blob(canvas, foot, 16, 20.6, 2.4, 2.4, ORANGE, 0.55)
    blob(canvas, foot, 16, 45, 3, 3.6, INK, 0.1)
    shine(canvas, 9.4, 33, 2.0, 0.9, GOLD[4])
    for x, y in ((5, 25), (28, 31), (25, 17)):
        blob(canvas, foot, x + 0.4, y - 2, 1.8, 1.5, WHITE, 0.75)
        blob(canvas, foot, x, y, 2.4, 1.8, GOLD, 0.66)
        canvas.paint((canvas.xs == int(x)) & (np.abs(canvas.ys + 0.5 - y) < 1.8), INK[0])
    tufts(canvas, foot, ((4, 8), (28, 9)))
    close(canvas, foot, 16, 13, 2.8)


def flower_tub(canvas):
    """Le bac à fleurs : un baquet turquoise cerclé d'or, une grosse boule de géraniums rouges."""
    foot = 60
    tub = polygon(canvas, ((4, 45), (28, 45), (25.5, 59), (6.5, 59)))
    lay(canvas, foot, tub, BLUE, 0.68 - 0.026 * (canvas.xs - 8) - 0.2 * (np.mod(canvas.xs, 6) < 1))
    plank(canvas, foot, (4, 45.5), (28, 45.5), 4.4, BLUE, 0.7)
    lay(canvas, foot, tub & (np.abs(canvas.ys - 53) < 1.3), GOLD, 0.62 - 0.02 * (canvas.xs - 10))
    for x, y in ((5, 41), (12, 42), (20, 42), (27, 41), (9, 35), (23, 35), (16, 31)):
        blob(canvas, foot, x, y, 5, 4, LIME, 0.5, contrast=0.5)
    for x, y in ((7, 37), (25, 37), (16, 39), (11, 30.5), (21, 30.5), (16, 25)):
        bloom(canvas, foot, x, y, 4.4, 5, RED, GOLD)
    close(canvas, foot, 16, 13, 2.8)


def standing_object(name, width, height, draw):
    """Un objet posé : son pied est à quatre points du bas de son image, au milieu de sa largeur."""
    return Piece(f"marsh_{name}", width, height, width / 2, height - 4 / CELL, False, draw)


PIECES = [
    standing_object("barrels", 1, 2, barrels), standing_object("crates_stack", 1, 2, crates_stack), standing_object("haycock", 1, 2, haycock),
    standing_object("eel_traps", 1, 1, eel_traps), standing_object("log_pile", 2, 1.25, log_pile), standing_object("fence", 1, 1.25, fence),
    standing_object("milestone", 1, 1, milestone), standing_object("mossy_chest", 1, 2, mossy_chest), standing_object("skep_hive", 1, 2, skep_hive),
    standing_object("flower_tub", 1, 2, flower_tub),
]
