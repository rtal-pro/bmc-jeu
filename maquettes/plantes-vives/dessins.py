"""Les 23 plantes à couper, redessinées dans le style des bestioles de combat (demande de Rodolphe, 28/12/2026) :
un cerne sombre autour de la silhouette, des aplats saturés en tons francs, peu de feuilles mais larges et lisibles.
Maquette à valider sur image : rien ici n'entre encore dans le jeu. Formes et couleurs réelles :
projet-l/recherche/2026-12-17-vegetaux-faune-marais-audomarois.md. Même échelle (32 points par case) et mêmes tailles
que les pièces d'art/pieces/marsh_{plants,banks,gardens}.py, pour les remplacer sans toucher à la carte.
"""
import pathlib
import sys
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "art"))
from kit.canvas import Canvas, outline, shift                                    # noqa: E402
from kit.strokes import bezier, dome_normal, ellipse                             # noqa: E402


def tones(codes):
    return np.array([[int(code[i:i + 2], 16) for i in (0, 2, 4)] for code in codes.split()], np.uint8)


LIME = tones("0c3b33 0f6140 1c8f42 4dbf3b 97e046 dcf77a")
SEA = tones("0b3340 0e5a5a 178a72 3cb98a 86e0a6 d3f7c4")
DEEP = tones("0a2a30 0d4a3c 14703f 2f9a3e 6cc544 b4e65e")
GOLD = tones("8a4a08 d98a0c ffc21a ffe445 fffab0")
FUCHSIA = tones("5c1152 a31a78 e32d92 ff62b4 ffb8e0")
ROSE = tones("8a3a72 cf5f9c f78fc0 ffc4de fff0f6")
WHITE = tones("5a6a9a 9fb0d6 dbe6f7 ffffff ffffff")
CREAM = tones("94703e d6b878 fae5ae fffbe2 ffffff")
BROWN = tones("2e130f 5a2614 8a3f1a bf6428 eb9a4a")
ORANGE = tones("7a2208 c94a0a ff7a12 ffa83a ffdc7a")
LILAC = tones("4a2a8a 7a4acb a878f0 d0b0ff f3e8ff")
RED = tones("6a0f22 b81a2a f03a32 ff6a48 ffb08a")
PLUME = tones("4d1f4a 84366a bd5f88 eda0a4 ffdcc0")
SOIL = tones("2a1622 47262c 6b3b32 8f5638 b57a48")


def lay(c, foot, mask, ramp, value, normal=(0.0, 0.3, 0.95), line=True):
    """Pose une forme : son trait intérieur, du côté de l'ombre, sur ce qui est déjà peint, puis ses tons francs."""
    if line:
        rim = (shift(mask, 1, 0) | shift(mask, 0, 1)) & ~mask & (c.rgba[..., 3] > 0)
        c.paint(rim, ramp[0])
    level = np.clip(np.round(np.broadcast_to(value, mask.shape) * (len(ramp) - 1)), 0, len(ramp) - 1).astype(int)
    c.paint(mask, ramp[level], normal=np.asarray(normal), height=np.clip(foot - c.ys, 0, 255))


def ribbon(c, foot, start, bend, end, width, ramp, value=0.5, profile="leaf", line=True):
    """Une feuille le long d'une courbe : moitié éclairée, moitié à l'ombre, le pied sombre, la pointe claire."""
    points = bezier(start, bend, end, 70)
    along = np.linspace(0, 1, 70)
    if profile == "leaf":                                    # large au milieu, pointue aux deux bouts
        half = width / 2 * np.sin(np.pi * np.clip(along * 0.88 + 0.1, 0, 1)) ** 0.7
    elif profile == "sword":                                 # large au pied, pointue en haut
        half = width / 2 * np.clip((1 - along) * 3.2, 0, 1) ** 0.8
    else:
        half = np.full(70, width / 2)
    dx, dy = c.xs[..., None] + 0.5 - points[:, 0], c.ys[..., None] + 0.5 - points[:, 1]
    gap = np.hypot(dx, dy) - np.maximum(half, 0.5)
    near = gap.argmin(-1)
    mask = np.take_along_axis(gap, near[..., None], -1)[..., 0] <= 0
    tangent = np.gradient(points, axis=0)[near]
    off_x, off_y = np.take_along_axis(dx, near[..., None], -1)[..., 0], np.take_along_axis(dy, near[..., None], -1)[..., 0]
    normal_x, normal_y = -tangent[..., 1], tangent[..., 0]
    flip = np.where(normal_x + normal_y > 0, -1, 1)          # la lumière vient du nord-ouest
    lit = (off_x * normal_x + off_y * normal_y) * flip > 0
    light = value - 0.22 + 0.32 * along[near] + np.where(lit, 0.16, -0.08)
    lay(c, foot, mask, ramp, light, line=line)
    return mask


def blob(c, foot, x, y, rx, ry, ramp, value=0.55, angle=0.0, line=True, contrast=0.42):
    """Une forme ronde (pétale, fruit, pompon), éclairée en haut à gauche par paliers."""
    mask, major, minor = ellipse(c, x, y, rx, ry, angle)
    light = value - contrast * ((c.xs + 0.5 - x) / rx + (c.ys + 0.5 - y) / ry) / 1.6
    lay(c, foot, mask, ramp, light, dome_normal(major, minor), line)
    return mask


def stem(c, foot, points, ramp=LIME, width=1.6, value=0.55):
    for start, end in zip(points, points[1:]):
        ribbon(c, foot, start, ((start[0] + end[0]) / 2, (start[1] + end[1]) / 2), end, width, ramp, value, "stem")


def bloom(c, foot, x, y, radius, count, ramp, heart, turn=-np.pi / 2, squash=0.85, fat=0.62, core=0.34):
    """Une fleur ouverte : ses pétales, et son cœur."""
    for index in np.argsort(-np.sin(turn + np.arange(count) * 2 * np.pi / count))[::-1]:
        angle = turn + index * 2 * np.pi / count
        px, py = x + np.cos(angle) * radius * 0.58, y + np.sin(angle) * radius * 0.58 * squash
        blob(c, foot, px, py, radius * 0.55, radius * fat * 0.62, ramp, 0.72 - 0.1 * np.sin(angle), angle, line=False, contrast=0.2)
    if heart is not None:
        blob(c, foot, x, y, radius * core, radius * core, heart, 0.6, line=False)


def close(c, foot, x=16, rx=11, ry=2.4, water=False):
    """Le cerne de la silhouette, puis l'ombre au sol (ou le rond d'eau)."""
    outline(c, c.rgba[..., 3] > 0)
    ground, _, _ = ellipse(c, x, foot + 0.6, rx, ry)
    free = ground & (c.rgba[..., 3] == 0)
    c.rgba[free] = (18, 40, 58, 105) if not water else (190, 240, 240, 110)


# ------------------------------------------------------------------ les six herbes

def reed(seed, plumes=3):
    def draw(c):
        rng, foot = np.random.default_rng(seed), c.height_px - 3
        for index, (x, top_x, top, lean) in enumerate(((11, 7, 17, -1), (21, 24, 13, 1), (16, 15, 4, 1))):
            top += rng.integers(0, 3)
            ramp = LIME if index == 2 else SEA
            plumed = index >= 3 - plumes                       # la tige du milieu d'abord ; sans plumeau, une pointe verte
            if plumed:
                stem(c, foot, [(x, foot), (top_x, top + 6)], ramp, 1.8, 0.65)
            else:
                ribbon(c, foot, (x, foot), ((x + top_x) / 2, (foot + top) / 2), (top_x, top + 4), 3.4, ramp, 0.55, "sword")
            for step, at in enumerate((0.12, 0.3, 0.48, 0.64)):  # les longues feuilles, en biais, la pointe en l'air
                side = 1 if (step + index) % 2 else -1
                bx, by = x + (top_x - x) * at, foot + (top - foot) * at
                tip = np.clip(bx + side * rng.uniform(8, 11), 1.5, 30.5)
                ribbon(c, foot, (bx, by), (bx + side * 3, by - 6), (tip, by - 9), 3.0, ramp, 0.52, "sword")
            if plumed:                                         # le plumeau : des mèches en arête, qui penchent d'un côté
                for step in range(6):
                    y = top + 12 - step * 2.5
                    reach = (6.4, 6.6, 6, 5, 3.8, 2.4)[step]
                    ribbon(c, foot, (top_x, y - 3), (top_x + lean * reach * 0.6, y - 3.5), (np.clip(top_x + lean * reach, 2, 30), y + 2.5),
                           2.6, PLUME, 0.42 + 0.09 * step, line=step % 2 == 0)
                    ribbon(c, foot, (top_x, y - 3), (top_x - lean * 2, y - 3), (top_x - lean * reach * 0.45, y + 1), 2.0, PLUME, 0.3 + 0.08 * step, line=False)
        close(c, foot, rx=9)
    return draw


def bulrush(c):
    foot = c.height_px - 3
    for x, bend, tip, top, ramp in ((14, 7, 3, 20, SEA), (18, 25, 29, 17, SEA), (15, 11, 9, 8, SEA), (18, 22, 24, 6, SEA)):
        ribbon(c, foot, (x, foot), (bend, foot - 28), (tip, top), 4.4, ramp, 0.42, "sword")
    for x, top in ((8, 17), (23, 13), (16, 5)):
        stem(c, foot, [(16, foot), (x, top + 18)], LIME, 1.8)
        ribbon(c, foot, (x, top), (x, top - 2), (x, top - 4), 1.6, GOLD, 0.45, "stem")
        blob(c, foot, x, top + 9, 3.3, 8.2, BROWN, 0.55)      # le cigare de velours
        c.paint(ellipse(c, x - 1.2, top + 6.5, 0.7, 3.4)[0], BROWN[4])
    for x, bend, tip, top in ((13, 9, 5, 34), (19, 23, 28, 32), (16, 17, 14, 30)):
        ribbon(c, foot, (x, foot), (bend, foot - 16), (tip, top), 4.6, LIME, 0.55, "sword")
    close(c, foot)


def narrow_bulrush(c):
    """La massette à feuilles étroites : cigares fins et cannelle, et le vide de tige nue sous l'épi mâle doré."""
    foot = c.height_px - 3
    for x, bend, tip, top in ((13, 8, 4, 16), (19, 24, 28, 13), (15, 13, 12, 5), (18, 20, 21, 3)):
        ribbon(c, foot, (x, foot), (bend, foot - 26), (tip, top), 2.6, DEEP, 0.55, "sword")
    for x, top in ((8, 11), (24, 9), (16, 4)):
        stem(c, foot, [(16, foot), (x, top + 24), (x, top + 6)], LIME, 1.4, 0.7)
        blob(c, foot, x, top + 3, 1.6, 4.2, GOLD, 0.45)
        blob(c, foot, x, top + 17, 2.1, 7.2, tones("3d180c 7a3312 b8581c e58a34 ffc070"), 0.55)
    for x, bend, tip, top in ((14, 11, 7, 33), (18, 21, 26, 35)):
        ribbon(c, foot, (x, foot), (bend, foot - 15), (tip, top), 2.8, LIME, 0.55, "sword")
    close(c, foot, rx=9, water=True)


def bur_reed(c):
    foot = c.height_px - 3
    for x, bend, tip, top in ((13, 6, 3, 17), (19, 26, 29, 15), (14, 12, 9, 9), (18, 20, 24, 10)):
        ribbon(c, foot, (x, foot), (bend, foot - 18), (tip, top), 4.0, LIME, 0.45, "sword")
    points = [(16, foot), (18, foot - 14), (14, foot - 24), (17, foot - 33), (16, foot - 40)]
    stem(c, foot, points, LIME, 1.6, 0.75)
    for x, y, radius, ramp in ((22, foot - 13, 4.3, LIME), (10, foot - 22, 3.9, LIME), (19.5, foot - 31, 2.9, GOLD), (15, foot - 38, 2.5, GOLD)):
        for step in range(10):                                 # les piquants de la boule
            angle = step * np.pi / 5 + 0.2
            ribbon(c, foot, (x, y), (x + np.cos(angle) * radius, y + np.sin(angle) * radius),
                   (x + np.cos(angle) * (radius + 1.5), y + np.sin(angle) * (radius + 1.5)), 1.0, ramp, 0.75, "stem", line=False)
        blob(c, foot, x, y, radius, radius, ramp, 0.62)
        dots = ellipse(c, x, y, radius, radius)[0] & ((c.xs + 2 * c.ys) % 4 == 0)
        c.paint(dots, ramp[-1])
    for x, bend, tip, top in ((14, 9, 6, 31), (18, 23, 27, 32)):
        ribbon(c, foot, (x, foot), (bend, foot - 9), (tip, top), 4.2, LIME, 0.6, "sword")
    close(c, foot)


def tussock(c):
    foot = c.height_px - 3
    blob(c, foot, 16, foot - 4, 9.5, 5, SOIL, 0.6)
    for x, tip, top in ((12, 8, 6), (20, 24, 7), (16, 16, 2)):
        stem(c, foot, [(16, foot - 10), (tip, top + 6)], LIME, 1.4)
        blob(c, foot, tip, top + 4, 1.8, 4.6, BROWN, 0.7)
    for reach, rise, ramp, value in ((-14, 17, DEEP, 0.5), (14, 17, DEEP, 0.5), (-10, 23, DEEP, 0.55), (10, 23, DEEP, 0.55), (-13, 10, LIME, 0.5),
                                     (13, 10, LIME, 0.5), (-5, 21, LIME, 0.55), (6, 20, LIME, 0.55), (-8, 12, LIME, 0.62), (8, 12, LIME, 0.62), (0, 13, LIME, 0.65)):
        ribbon(c, foot, (16 + reach * 0.15, foot - 5), (16 + reach * 0.55, foot - 8 - rise * 1.25), (16 + reach, foot - 5 - rise * 0.35), 3.2, ramp, value)
    close(c, foot, rx=13)


def soft_rush(c):
    foot = c.height_px - 2
    for x, tip, top in ((12, 4, 11), (20, 28, 10), (13, 8, 5), (19, 24, 4), (15, 13, 2), (17, 19, 3), (14, 10, 13), (18, 22, 12), (16, 16, 9)):
        ribbon(c, foot, (x, foot), ((x + tip) / 2, (foot + top) / 2 - 2), (tip, top), 2.6, SEA if top < 6 else LIME, 0.5, "sword")
    for x, y in ((9, 11), (23, 9), (17, 8)):                   # les bouquets bruns, sur le côté de la tige
        blob(c, foot, x + 1, y, 2.1, 1.8, ORANGE, 0.45)
    blob(c, foot, 16, foot - 1, 5, 1.6, BROWN, 0.6)
    close(c, foot, rx=9, ry=1.6)


def tall_grass(c):
    foot = c.height_px - 2
    for x, tip, top in ((14, 5, 6), (18, 27, 5), (16, 16, 2), (15, 10, 3), (17, 22, 3)):
        stem(c, foot, [(x, foot - 6), ((x * 0.45 + tip * 0.55), (foot + top) / 2 - 1), (tip, top + 2)], LIME, 1.0, 0.75)
        for step in range(4):                                  # la panicule argent et mauve, en grains
            blob(c, foot, tip + (1.4 if step % 2 else -1.4), top + 1 + step * 1.9, 1.3, 1.2, LILAC if step % 2 else ROSE, 0.72, line=False)
    for x, tip, top in ((12, 2, 19), (20, 30, 19), (13, 6, 13), (19, 26, 13), (15, 11, 11), (17, 21, 11), (16, 16, 14), (14, 8, 21), (18, 24, 21)):
        ribbon(c, foot, (x, foot), ((x + tip) / 2, top - 1), (tip, top), 3.0, LIME, 0.58, "sword")
    close(c, foot, rx=10, ry=1.6)


# ------------------------------------------------------------------ les fleurs de la berge et de l'eau

def iris(c):
    foot = c.height_px - 3
    for x, bend, tip, top in ((13, 7, 2, 24), (19, 25, 30, 23), (15, 13, 12, 14), (18, 19, 21, 16)):
        ribbon(c, foot, (x, foot), (bend, foot - 14), (tip, top), 4.8, SEA, 0.5, "sword")
    for x, y in ((8, 18), (24, 15), (16, 6)):
        stem(c, foot, [(16, foot), (x, y + 3)], LIME, 1.8)
        blob(c, foot, x, y - 2.4, 1.5, 3.0, GOLD, 0.85)         # le pétale dressé
        for side in (-1, 1):                                    # les deux grands sépales qui retombent, tachés de brun
            ribbon(c, foot, (x, y), (x + side * 4.4, y - 3.4), (x + side * 5.2, y + 4), 4.4, GOLD, 0.62)
            c.paint(ellipse(c, x + side * 3, y - 0.4, 0.8, 0.6)[0], ORANGE[1])
        blob(c, foot, x, y + 2.4, 2.1, 3.2, GOLD, 0.6)
        c.paint(ellipse(c, x, y + 0.8, 0.6, 1.1)[0], ORANGE[1])
    for x, bend, tip, top in ((14, 9, 7, 31), (18, 23, 25, 31), (16, 16, 17, 28)):
        ribbon(c, foot, (x, foot), (bend, foot - 7), (tip, top), 4.6, LIME, 0.58, "sword")
    close(c, foot)


def leafy(c, foot, base, top, ramp=LIME, pairs=2, reach=6, width=3.6, stalk=None):
    """Une tige et ses paires de feuilles qui s'écartent en montant ; entre elles, la tige reste nue et le jour passe."""
    (bx, by), (tx, ty) = base, top
    stem(c, foot, [base, top], stalk if stalk is not None else ramp, 1.8)
    for step in range(pairs):
        at = 0.12 + step * 0.62 / max(pairs, 1)
        x, y = bx + (tx - bx) * at, by + (ty - by) * at
        for side in (-1, 1):
            span = reach * (1 - 0.15 * step)
            ribbon(c, foot, (x, y), (x + side * span * 0.5, y - 2), (np.clip(x + side * span, 1.5, 30.5), y - 6), width, ramp, 0.54 + 0.06 * step)


def loosestrife(c):
    foot = c.height_px - 3
    for x, tip, top, ramp in ((9, 6, 11, DEEP), (23, 26, 9, DEEP), (16, 16, 3, LIME)):
        leafy(c, foot, (x, foot), (tip, top + 16), ramp, 2, 6)
        for step in range(8):                                  # la chandelle fuchsia, étage par étage
            y, spread = top + 18 - step * 2.4, 3.0 * (1 - step / 9)
            for side in (-1, 1):
                blob(c, foot, tip + side * spread * 0.62, y, 1.4 + spread * 0.33, 1.7, FUCHSIA, 0.55 + 0.03 * step, line=step % 2 == 0)
            if step % 2 == 0 and step < 7:
                c.paint(ellipse(c, tip, y, 0.6, 0.6)[0], GOLD[3])
    close(c, foot)


def meadowsweet(c):
    foot = c.height_px - 3
    for x, tip, top, ramp in ((9, 7, 17, DEEP), (23, 25, 14, DEEP), (16, 16, 6, LIME)):
        leafy(c, foot, (x, foot), (tip, top + 3), ramp, 2, 7, 4.2, RED)
        for dx, dy, size in ((-3.6, 1.6, 2.2), (3.6, 1.2, 2.2), (0, 2.6, 2.4), (-1.8, -1.6, 2.3), (2.2, -2, 2.1), (0.2, -4, 1.7)):
            blob(c, foot, tip + dx, top + dy, size, size * 0.9, CREAM, 0.66)
        for dx, dy in ((-5.4, -1.4), (5.2, -2), (-3.4, -4.2), (3.2, -5)):                     # les fleurettes qui s'échappent
            c.paint(ellipse(c, np.clip(tip + dx, 2, 30), top + dy, 0.9, 0.9)[0], CREAM[3])
    close(c, foot)


def hemp_agrimony(c):
    foot = c.height_px - 3
    for x, tip, top, ramp in ((9, 7, 17, DEEP), (23, 25, 14, DEEP), (16, 16, 6, LIME)):
        leafy(c, foot, (x, foot), (tip, top + 5), ramp, 2, 7, 4.2, RED)
        for side in (-1, 1):
            stem(c, foot, [(tip, top + 6), (tip + side * 3.4, top + 1)], RED, 1.2, 0.5)
        for dx, dy in ((-4.4, 0.6), (4.4, 0.6), (0, 1.4), (-2.2, -0.8), (2.2, -0.8)):          # la tête plate, en houppes
            blob(c, foot, np.clip(tip + dx, 3.4, 28.6), top + dy, 2.2, 1.9, ROSE, 0.55)
            c.paint(ellipse(c, np.clip(tip + dx, 3.4, 28.6) - 0.4, top + dy - 1.6, 0.9, 0.6)[0], ROSE[4])
    close(c, foot)


def yellow_loosestrife(c):
    """La lysimaque : des étages d'étoiles jaunes à cinq pétales, au cœur orangé."""
    foot = c.height_px - 3
    for x, tip, top, ramp in ((9, 7, 17, DEEP), (23, 25, 15, DEEP), (16, 16, 6, LIME)):
        leafy(c, foot, (x, foot), (tip, top), ramp, 2, 7, 4.0)
        for dx, dy, size in ((-2.6, 6, 3.4), (2.8, 3, 3.4), (-0.4, -1.4, 3.2)):
            bloom(c, foot, np.clip(tip + dx, 4.4, 27.6), top + dy, size, 5, GOLD, ORANGE, core=0.32)
            ring = shift(ellipse(c, np.clip(tip + dx, 4.4, 27.6), top + dy, size, size * 0.85)[0], 1, 0)
            c.paint(ring & ~ellipse(c, np.clip(tip + dx, 4.4, 27.6), top + dy, size, size * 0.85)[0] & (c.rgba[..., 3] > 0), GOLD[0])
    close(c, foot)


def mint(c):
    """La menthe aquatique : des pompons lilas au bout de tiges pourpres, des feuilles dentées par paires."""
    foot = c.height_px - 3
    for x, tip, top in ((11, 7, 9), (21, 25, 8), (16, 16, 4)):
        leafy(c, foot, (x, foot), (tip, top + 4), SEA if x != 16 else LIME, 2, 7, 5.4, PLUME)
        blob(c, foot, tip, top + 7.5, 2.8, 1.9, LILAC, 0.45)
        blob(c, foot, tip, top + 2, 4.0, 3.6, LILAC, 0.58)
        for dx, dy in ((-2, 0), (0, -1.4), (1.8, 0.6), (-0.6, 1.8), (2, 3), (-2.4, 2.8)):
            c.paint(ellipse(c, tip + dx, top + dy + 0.6, 0.6, 0.6)[0], LILAC[4])
    close(c, foot, ry=1.8)


def arrow(c, foot, x, y, size, lean, ramp, value):
    """Le fer de flèche : une pointe large, deux oreilles qui descendent, l'échancrure et la nervure claire."""
    outline_points = [(x + lean, y - size), (x + size * 0.42, y - size * 0.1), (x + size * 0.56, y + size * 0.62), (x + 0.6, y + size * 0.08),
                      (x - 0.6, y + size * 0.08), (x - size * 0.56, y + size * 0.62), (x - size * 0.42, y - size * 0.1)]
    inside = np.zeros(c.xs.shape, bool)
    for (ax, ay), (bx, by) in zip(outline_points, outline_points[1:] + outline_points[:1]):
        across = (ay > c.ys + 0.5) != (by > c.ys + 0.5)
        inside ^= across & (c.xs + 0.5 < (bx - ax) * (c.ys + 0.5 - ay) / ((by - ay) or 1e-6) + ax)
    axis = x + lean * np.clip((y - c.ys) / size, 0, 1)
    lay(c, foot, inside, ramp, value + np.where(c.xs + 0.5 < axis, 0.16, -0.12) + 0.1 * (c.ys < y - size * 0.4))
    c.paint(inside & (np.abs(c.xs + 0.5 - axis) < 0.6) & (c.ys < y), ramp[5])


def arrowhead(c):
    foot = c.height_px - 3
    for x, y, size, lean, ramp in ((6.5, 15, 10, -1, SEA), (25.5, 14, 10, 1, SEA), (8, 28, 9, -1, LIME), (24, 28, 9, 1, LIME)):
        stem(c, foot, [(16, foot), (x, y)], LIME, 1.4)
        arrow(c, foot, x, y, size, lean, ramp, 0.55)
    stem(c, foot, [(16, foot), (16, 5)], LIME, 1.8, 0.7)
    for x, y, size in ((14, 21, 3.4), (18, 13, 3.4), (15, 5.6, 3.4)):
        bloom(c, foot, x, y, size, 3, WHITE, FUCHSIA, fat=0.95, core=0.36)
    close(c, foot, rx=9, water=True)


def flowering_rush(c):
    foot = c.height_px - 3
    for x, bend, tip, top in ((14, 8, 4, 28), (18, 24, 28, 26), (15, 13, 9, 20), (17, 20, 23, 21)):
        ribbon(c, foot, (x, foot), (bend, foot - 14), (tip, top), 2.8, LIME, 0.52, "sword")
    for ux, uy in ((9, 18), (22, 13)):
        stem(c, foot, [(16, foot), (ux, uy)], SEA, 1.6, 0.6)
        for dx, dy in ((-6, 0), (6, 0), (-4.6, -5), (4.6, -5), (0, -7.5), (0, -2)):           # le parasol
            stem(c, foot, [(ux, uy), (ux + dx * 0.8, uy + dy * 0.8)], PLUME, 0.9, 0.6)
        for dx, dy in ((0, -7.5), (-4.6, -5), (4.6, -5), (-6, 0), (6, 0), (0, -2)):
            bloom(c, foot, np.clip(ux + dx, 4, 28), uy + dy, 3.2, 6, ROSE if dy < -3 else FUCHSIA[1:], FUCHSIA, core=0.32)
    close(c, foot, rx=8, water=True)


def club_rush(c):
    """Le scirpe des lacs : des tiges rondes, lisses et sans feuille, coiffées de petits épis roux."""
    foot = c.height_px - 3
    for x, tip, top, ramp in ((12, 3, 19, DEEP), (20, 29, 17, DEEP), (14, 10, 8, SEA), (18, 23, 6, SEA), (16, 16, 24, LIME)):
        ribbon(c, foot, (x, foot), ((x + tip) / 2, (foot + top) / 2 - 4), (tip, top - 4), 2.8, ramp, 0.6, "sword" if ramp is LIME else "stem")
        for dx, dy in ((-2.4, 3.4), (2.2, 4.4), (0, 1.6)):      # les épillets, en bouquet sous la pointe
            blob(c, foot, np.clip(tip + dx, 3, 29), top + dy, 1.4, 2.1, BROWN, 0.72)
    close(c, foot, rx=9, water=True)


def water_violet(c):
    """La hottonie : des étages de fleurs rose pâle à gorge jaune, sur une rosette de feuilles en peigne."""
    foot = c.height_px - 5
    for angle in np.linspace(0, 2 * np.pi, 9)[:-1]:
        tip = (16 + np.cos(angle) * 13, foot - 1 + np.sin(angle) * 4)
        ribbon(c, foot, (16, foot - 1), ((16 + tip[0]) / 2, (foot - 1 + tip[1]) / 2 - 2), tip, 3.4, LIME, 0.5)
        for at in (0.45, 0.65, 0.85):                          # les dents du peigne
            x, y = 16 + (tip[0] - 16) * at, foot - 2 + (tip[1] - foot + 1) * at
            stem(c, foot, [(x, y - 2), (x, y + 2)], LIME, 0.8, 0.8)
    for x, top in ((7, 13), (25, 12), (16, 4)):
        stem(c, foot, [(16, foot - 2), (x, top)], LIME, 1.6, 0.7)
        for dx, dy in (((-3.2, 7), (3.2, 7), (0, 0)) if x == 16 else ((0, 0),)):
            bloom(c, foot, x + dx, top + dy, 3.4, 5, ROSE[1:], GOLD, core=0.32)
    close(c, foot, rx=14, ry=4.5, water=True)


# ------------------------------------------------------------------ les six légumes

def ridge(c):
    foot = c.height_px - 4
    mask, major, minor = ellipse(c, 16, foot - 1, 15.4, 4)
    lay(c, foot, mask, SOIL, 0.45 - 0.3 * minor + 0.18 * (((c.xs // 2) * 5 + (c.ys // 1) * 3) % 7 == 0), line=False)
    return foot


def carrots(c):
    foot = ridge(c)
    for x in (7, 25, 16):
        for tip, top in ((-6, 9), (6, 9), (-3, 13), (3, 13), (0, 15)):
            ex, ey = np.clip(x + tip, 2, 30), foot - 4 - top
            ribbon(c, foot, (x, foot - 4), (x + tip * 0.3, ey + 3), (ex, ey), 1.4, LIME, 0.6, "stem")
            for at in (0.55, 0.8, 1.0):
                blob(c, foot, x + (ex - x) * at, foot - 4 + (ey - foot + 4) * at, 1.9, 1.5, LIME, 0.62, line=at == 1.0)
        blob(c, foot, x, foot - 2.6, 3.2, 3.0, ORANGE, 0.6)
        c.paint(ellipse(c, x + 0.6, foot - 1.5, 1.5, 0.5)[0], ORANGE[1])
    close(c, foot, rx=15, ry=4)


def cauliflowers(c):
    foot = ridge(c)
    for x in (8.5, 23.5):
        for tip, top in ((-6.5, 9), (6.5, 9), (-4, 15), (4, 15), (0, 17)):
            ribbon(c, foot, (x, foot - 2), (x + tip * 1.2, foot - top * 0.6), (x + tip * 0.9, foot - top), 6.0, SEA, 0.5)
        for dx, dy, size in ((-2.6, -9, 2.8), (2.6, -9, 2.8), (0, -11, 2.8), (0, -7.6, 3.0)):
            blob(c, foot, x + dx, foot + dy, size, size * 0.9, CREAM, 0.66)
        for side in (-1, 1):
            ribbon(c, foot, (x, foot - 1), (x + side * 6, foot - 2), (x + side * 5.6, foot - 9), 5.0, SEA, 0.62)
    close(c, foot, rx=15, ry=4)


def leeks(c):
    foot = ridge(c)
    for x in (5.5, 26.5, 16):
        for tip, top in ((-5.4, 13), (5.4, 13), (-3, 20), (3, 20)):  # l'éventail plat, bleu-vert
            ribbon(c, foot, (x, foot - 7), (x + tip * 0.25, foot - top), (np.clip(x + tip, 1.5, 30.5), foot - top - 1), 3.2, SEA, 0.58, "sword")
        ribbon(c, foot, (x, foot - 1), (x, foot - 4), (x, foot - 7.5), 4.0, WHITE, 0.62, "stem")
        c.paint(ellipse(c, x, foot - 8, 1.8, 1.0)[0], LIME[5])
    close(c, foot, rx=15, ry=4)


def lettuces(c):
    foot = ridge(c)
    purple = tones("3d0f2e 74193f ab2a4c dd5a5a ffa07a f7e07a")
    for x, ramp in ((7, LIME), (25, LIME), (16, purple)):
        for dx, dy, size in ((-4, -4, 3.2), (4, -4, 3.2), (-3, -7.6, 3.2), (3, -7.6, 3.2), (0, -9, 3.0), (-2, -4, 3.2), (2, -4, 3.2), (0, -6, 2.8)):
            blob(c, foot, np.clip(x + dx, 4, 28), foot + dy, size, size * 0.85, ramp, 0.6)
        c.paint(ellipse(c, x, foot - 6.4, 1.2, 0.8)[0], ramp[-1])
    close(c, foot, rx=15, ry=4)


def pumpkins(c):
    foot = ridge(c)
    for x, y, r in ((6.5, 12, 5.2), (25.5, 11, 5.4), (16, 17, 5.2)):
        blob(c, foot, x, foot - y, r, r * 0.8, LIME, 0.5)
        stem(c, foot, [(x, foot - y + 3), (x, foot - y - 3)], LIME, 1.0, 0.9)
    for dx, rx in ((-6, 4), (6, 4), (-3, 4.2), (3, 4.2), (0, 3.6)):                         # les côtes
        blob(c, foot, 16 + dx, foot - 5.4, rx, 6.2 - abs(dx) * 0.16, ORANGE, 0.56 - 0.02 * dx, contrast=0.35)
    ribbon(c, foot, (16, foot - 10.5), (16, foot - 14), (19.5, foot - 14.5), 2.4, LIME, 0.5, "stem")
    c.paint(ellipse(c, 12.5, foot - 8, 1.2, 1.7)[0], ORANGE[4])
    for x, y in ((5, 3), (27, 3)):
        blob(c, foot, x, foot - y, 3.8, 2.8, LIME, 0.62)
    close(c, foot, rx=15, ry=4)


def beans(c):
    foot = ridge(c)
    for x, tip in ((5, 14), (27, 18), (16, 16)):                # le tipi de saule, ouvert
        ribbon(c, foot, (x, foot - 1), ((x + tip) / 2, foot - 13), (tip, foot - 26), 1.8, BROWN, 0.85, "stem")
    for x, y, size in ((6, 5, 3.6), (27, 6, 3.6), (9, 12, 3.4), (22, 14, 3.4), (16, 8, 3.4), (12, 19, 3.2), (20, 21, 3.0), (15.5, 25, 2.8)):
        for side in (-1, 1):                                    # la feuille en cœur
            ribbon(c, foot, (x + side * 1.4, foot - y - 2), (x + side * size, foot - y - 0.4), (x, foot - y + size), size, LIME, 0.62 - 0.08 * side, line=side < 0)
    for x, y in ((11, 8), (24, 10), (16, 14), (18, 18)):
        blob(c, foot, x, foot - y, 1.9, 1.7, RED, 0.62)
        c.paint(ellipse(c, x - 0.6, foot - y - 0.6, 0.7, 0.6)[0], RED[4])
    close(c, foot, rx=15, ry=4)


# nom français, pièce d'aujourd'hui (None : espèce nouvelle), largeur et hauteur en cases, dessin
PLANTS = [
    ("Roseau", "reed_a", 1, 2, reed(1)), ("Massette", "bulrush", 1, 2, bulrush), ("Massette étroite", None, 1, 2, narrow_bulrush),
    ("Scirpe des lacs", None, 1, 2, club_rush), ("Rubanier", "bur_reed", 1, 1.5, bur_reed), ("Touradon de laîche", "tussock", 1, 1.25, tussock),
    ("Jonc épars", "soft_rush_a", 1, 1, soft_rush), ("Herbe haute", "tall_grass_a", 1, 1, tall_grass),
    ("Iris des marais", "iris_a", 1, 1.5, iris), ("Salicaire", "loosestrife_a", 1, 1.5, loosestrife),
    ("Reine-des-prés", "meadowsweet_a", 1, 1.5, meadowsweet), ("Eupatoire", "hemp_agrimony", 1, 1.5, hemp_agrimony),
    ("Lysimaque", None, 1, 1.5, yellow_loosestrife), ("Menthe aquatique", None, 1, 1, mint),
    ("Sagittaire", "arrowhead", 1, 1.25, arrowhead), ("Butome", "flowering_rush", 1, 1.75, flowering_rush),
    ("Hottonie", None, 1, 1, water_violet),
    ("Carottes", "carrots", 1, 1, carrots), ("Choux-fleurs", "cauliflowers", 1, 1, cauliflowers), ("Poireaux", "leeks", 1, 1, leeks),
    ("Salades", "lettuces", 1, 1, lettuces), ("Potirons", "pumpkins", 1, 1, pumpkins), ("Haricots", "beans", 1, 1, beans),
]


def paint(entry):
    canvas = Canvas(entry[2], entry[3])
    entry[4](canvas)
    return canvas
