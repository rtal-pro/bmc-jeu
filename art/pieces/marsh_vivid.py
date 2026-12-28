"""Les plantes sauvages à couper (D53, Rodolphe le 28/12/2026 : « très vives », « dans le style des petites bestioles en
combat ») : dix-sept espèces, reconnaissables à leur forme et à leurs couleurs réelles (projet-l/recherche/
2026-12-17-vegetaux-faune-marais-audomarois.md), peintes avec kit/vivid.py. Les légumes : pieces/marsh_gardens.py.

- La roselière : roseau (deux touffes sur trois sans plumeau, sinon la masse se brouille), massette, rubanier, touradon.
- Dans l'eau : sagittaire, butome, massette à feuilles étroites, scirpe des lacs, hottonie.
- La berge : iris, salicaire, reine-des-prés, eupatoire, lysimaque, menthe aquatique, jonc épars ; la prairie : l'herbe haute.
"""
import numpy as np
from kit.canvas import CELL, shift
from kit.charter import VIVID
from kit.strokes import ellipse
from kit.vivid import blob, bloom, close, lay, ribbon, stem
from pieces import Piece

LIME, SEA, DEEP, SOIL = (VIVID[name] for name in ("lime", "sea_green", "deep_green", "soil"))
GOLD, FUCHSIA, ROSE, WHITE = (VIVID[name] for name in ("gold", "fuchsia", "rose", "white"))
CREAM, BROWN, ORANGE, LILAC = (VIVID[name] for name in ("cream", "brown", "orange", "lilac"))
RED, PLUME, CINNAMON = (VIVID[name] for name in ("red", "plume", "cinnamon"))


def reed(seed, plumes=3):
    def draw(canvas):
        rng, foot = np.random.default_rng(seed), canvas.height_px - 3
        for index, (x, top_x, top, lean) in enumerate(((11, 7, 17, -1), (21, 24, 13, 1), (16, 15, 4, 1))):
            top += rng.integers(0, 3)
            ramp = LIME if index == 2 else SEA
            plumed = index >= 3 - plumes                       # la tige du milieu d'abord ; sans plumeau, une pointe verte
            if plumed:
                stem(canvas, foot, [(x, foot), (top_x, top + 6)], ramp, 1.8, 0.65)
            else:
                ribbon(canvas, foot, (x, foot), ((x + top_x) / 2, (foot + top) / 2), (top_x, top + 4), 3.4, ramp, 0.55, "sword")
            for step, at in enumerate((0.12, 0.3, 0.48, 0.64)):  # les longues feuilles, en biais, la pointe en l'air
                side = 1 if (step + index) % 2 else -1
                bx, by = x + (top_x - x) * at, foot + (top - foot) * at
                tip = np.clip(bx + side * rng.uniform(8, 11), 1.5, 30.5)
                ribbon(canvas, foot, (bx, by), (bx + side * 3, by - 6), (tip, by - 9), 3.0, ramp, 0.52, "sword")
            if plumed:                                         # le plumeau : des mèches en arête, qui penchent d'un côté
                for step in range(6):
                    y = top + 12 - step * 2.5
                    reach = (6.4, 6.6, 6, 5, 3.8, 2.4)[step]
                    ribbon(canvas, foot, (top_x, y - 3), (top_x + lean * reach * 0.6, y - 3.5), (np.clip(top_x + lean * reach, 2, 30), y + 2.5),
                           2.6, PLUME, 0.42 + 0.09 * step, line=step % 2 == 0)
                    ribbon(canvas, foot, (top_x, y - 3), (top_x - lean * 2, y - 3), (top_x - lean * reach * 0.45, y + 1), 2.0, PLUME, 0.3 + 0.08 * step, line=False)
        close(canvas, foot, rx=9)
    return draw


def bulrush(canvas):
    foot = canvas.height_px - 3
    for x, bend, tip, top, ramp in ((14, 7, 3, 20, SEA), (18, 25, 29, 17, SEA), (15, 11, 9, 8, SEA), (18, 22, 24, 6, SEA)):
        ribbon(canvas, foot, (x, foot), (bend, foot - 28), (tip, top), 4.4, ramp, 0.42, "sword")
    for x, top in ((8, 17), (23, 13), (16, 5)):
        stem(canvas, foot, [(16, foot), (x, top + 18)], LIME, 1.8)
        ribbon(canvas, foot, (x, top), (x, top - 2), (x, top - 4), 1.6, GOLD, 0.45, "stem")
        blob(canvas, foot, x, top + 9, 3.3, 8.2, BROWN, 0.55)      # le cigare de velours
        canvas.paint(ellipse(canvas, x - 1.2, top + 6.5, 0.7, 3.4)[0], BROWN[4])
    for x, bend, tip, top in ((13, 9, 5, 34), (19, 23, 28, 32), (16, 17, 14, 30)):
        ribbon(canvas, foot, (x, foot), (bend, foot - 16), (tip, top), 4.6, LIME, 0.55, "sword")
    close(canvas, foot)


def narrow_bulrush(canvas):
    """La massette à feuilles étroites : cigares fins et cannelle, et le vide de tige nue sous l'épi mâle doré."""
    foot = canvas.height_px - 3
    for x, bend, tip, top in ((13, 8, 4, 16), (19, 24, 28, 13), (15, 13, 12, 5), (18, 20, 21, 3)):
        ribbon(canvas, foot, (x, foot), (bend, foot - 26), (tip, top), 2.6, DEEP, 0.55, "sword")
    for x, top in ((8, 11), (24, 9), (16, 4)):
        stem(canvas, foot, [(16, foot), (x, top + 24), (x, top + 6)], LIME, 1.4, 0.7)
        blob(canvas, foot, x, top + 3, 1.6, 4.2, GOLD, 0.45)
        blob(canvas, foot, x, top + 17, 2.1, 7.2, CINNAMON, 0.55)
    for x, bend, tip, top in ((14, 11, 7, 33), (18, 21, 26, 35)):
        ribbon(canvas, foot, (x, foot), (bend, foot - 15), (tip, top), 2.8, LIME, 0.55, "sword")
    close(canvas, foot, rx=9, water=True)


def bur_reed(canvas):
    foot = canvas.height_px - 3
    for x, bend, tip, top in ((13, 6, 3, 17), (19, 26, 29, 15), (14, 12, 9, 9), (18, 20, 24, 10)):
        ribbon(canvas, foot, (x, foot), (bend, foot - 18), (tip, top), 4.0, LIME, 0.45, "sword")
    points = [(16, foot), (18, foot - 14), (14, foot - 24), (17, foot - 33), (16, foot - 40)]
    stem(canvas, foot, points, LIME, 1.6, 0.75)
    for x, y, radius, ramp in ((22, foot - 13, 4.3, LIME), (10, foot - 22, 3.9, LIME), (19.5, foot - 31, 2.9, GOLD), (15, foot - 38, 2.5, GOLD)):
        for step in range(10):                                 # les piquants de la boule
            angle = step * np.pi / 5 + 0.2
            ribbon(canvas, foot, (x, y), (x + np.cos(angle) * radius, y + np.sin(angle) * radius),
                   (x + np.cos(angle) * (radius + 1.5), y + np.sin(angle) * (radius + 1.5)), 1.0, ramp, 0.75, "stem", line=False)
        blob(canvas, foot, x, y, radius, radius, ramp, 0.62)
        dots = ellipse(canvas, x, y, radius, radius)[0] & ((canvas.xs + 2 * canvas.ys) % 4 == 0)
        canvas.paint(dots, ramp[-1])
    for x, bend, tip, top in ((14, 9, 6, 31), (18, 23, 27, 32)):
        ribbon(canvas, foot, (x, foot), (bend, foot - 9), (tip, top), 4.2, LIME, 0.6, "sword")
    close(canvas, foot)


def tussock(canvas):
    foot = canvas.height_px - 3
    blob(canvas, foot, 16, foot - 4, 9.5, 5, SOIL, 0.6)
    for x, tip, top in ((12, 8, 6), (20, 24, 7), (16, 16, 2)):
        stem(canvas, foot, [(16, foot - 10), (tip, top + 6)], LIME, 1.4)
        blob(canvas, foot, tip, top + 4, 1.8, 4.6, BROWN, 0.7)
    for reach, rise, ramp, value in ((-14, 17, DEEP, 0.5), (14, 17, DEEP, 0.5), (-10, 23, DEEP, 0.55), (10, 23, DEEP, 0.55), (-13, 10, LIME, 0.5),
                                     (13, 10, LIME, 0.5), (-5, 21, LIME, 0.55), (6, 20, LIME, 0.55), (-8, 12, LIME, 0.62), (8, 12, LIME, 0.62), (0, 13, LIME, 0.65)):
        ribbon(canvas, foot, (16 + reach * 0.15, foot - 5), (16 + reach * 0.55, foot - 8 - rise * 1.25), (16 + reach, foot - 5 - rise * 0.35), 3.2, ramp, value)
    close(canvas, foot, rx=13)


def soft_rush(clusters):
    def draw(canvas):
        foot = canvas.height_px - 2
        for x, tip, top in ((12, 4, 11), (20, 28, 10), (13, 8, 5), (19, 24, 4), (15, 13, 2), (17, 19, 3), (14, 10, 13), (18, 22, 12), (16, 16, 9)):
            ribbon(canvas, foot, (x, foot), ((x + tip) / 2, (foot + top) / 2 - 2), (tip, top), 2.6, SEA if top < 6 else LIME, 0.5, "sword")
        for x, y in clusters:                   # les bouquets bruns, sur le côté de la tige
            blob(canvas, foot, x + 1, y, 2.1, 1.8, ORANGE, 0.45)
        blob(canvas, foot, 16, foot - 1, 5, 1.6, BROWN, 0.6)
        close(canvas, foot, rx=9, ry=1.6)
    return draw


def tall_grass(stems):
    def draw(canvas):
        foot = canvas.height_px - 2
        for x, tip, top in stems:
            stem(canvas, foot, [(x, foot - 6), ((x * 0.45 + tip * 0.55), (foot + top) / 2 - 1), (tip, top + 2)], LIME, 1.0, 0.75)
            for step in range(4):                                  # la panicule argent et mauve, en grains
                blob(canvas, foot, tip + (1.4 if step % 2 else -1.4), top + 1 + step * 1.9, 1.3, 1.2, LILAC if step % 2 else ROSE, 0.72, line=False)
        for x, tip, top in ((12, 2, 19), (20, 30, 19), (13, 6, 13), (19, 26, 13), (15, 11, 11), (17, 21, 11), (16, 16, 14), (14, 8, 21), (18, 24, 21)):
            ribbon(canvas, foot, (x, foot), ((x + tip) / 2, top - 1), (tip, top), 3.0, LIME, 0.58, "sword")
        close(canvas, foot, rx=10, ry=1.6)
    return draw


def iris(flowers):
    def draw(canvas):
        foot = canvas.height_px - 3
        for x, bend, tip, top in ((13, 7, 2, 24), (19, 25, 30, 23), (15, 13, 12, 14), (18, 19, 21, 16)):
            ribbon(canvas, foot, (x, foot), (bend, foot - 14), (tip, top), 4.8, SEA, 0.5, "sword")
        for x, y in flowers:
            stem(canvas, foot, [(16, foot), (x, y + 3)], LIME, 1.8)
            blob(canvas, foot, x, y - 2.4, 1.5, 3.0, GOLD, 0.85)         # le pétale dressé
            for side in (-1, 1):                                    # les deux grands sépales qui retombent, tachés de brun
                ribbon(canvas, foot, (x, y), (x + side * 4.4, y - 3.4), (x + side * 5.2, y + 4), 4.4, GOLD, 0.62)
                canvas.paint(ellipse(canvas, x + side * 3, y - 0.4, 0.8, 0.6)[0], ORANGE[1])
            blob(canvas, foot, x, y + 2.4, 2.1, 3.2, GOLD, 0.6)
            canvas.paint(ellipse(canvas, x, y + 0.8, 0.6, 1.1)[0], ORANGE[1])
        for x, bend, tip, top in ((14, 9, 7, 31), (18, 23, 25, 31), (16, 16, 17, 28)):
            ribbon(canvas, foot, (x, foot), (bend, foot - 7), (tip, top), 4.6, LIME, 0.58, "sword")
        close(canvas, foot)
    return draw


def leafy(canvas, foot, base, top, ramp=LIME, pairs=2, reach=6, width=3.6, stalk=None):
    """Une tige et ses paires de feuilles qui s'écartent en montant ; entre elles, la tige reste nue et le jour passe."""
    (bx, by), (tx, ty) = base, top
    stem(canvas, foot, [base, top], stalk if stalk is not None else ramp, 1.8)
    for step in range(pairs):
        at = 0.12 + step * 0.62 / max(pairs, 1)
        x, y = bx + (tx - bx) * at, by + (ty - by) * at
        for side in (-1, 1):
            span = reach * (1 - 0.15 * step)
            ribbon(canvas, foot, (x, y), (x + side * span * 0.5, y - 2), (np.clip(x + side * span, 1.5, 30.5), y - 6), width, ramp, 0.54 + 0.06 * step)


def loosestrife(stems):
    def draw(canvas):
        foot = canvas.height_px - 3
        for x, tip, top, ramp in stems:
            leafy(canvas, foot, (x, foot), (tip, top + 16), ramp, 2, 6)
            for step in range(8):                                  # la chandelle fuchsia, étage par étage
                y, spread = top + 18 - step * 2.4, 3.0 * (1 - step / 9)
                for side in (-1, 1):
                    blob(canvas, foot, tip + side * spread * 0.62, y, 1.4 + spread * 0.33, 1.7, FUCHSIA, 0.55 + 0.03 * step, line=step % 2 == 0)
                if step % 2 == 0 and step < 7:
                    canvas.paint(ellipse(canvas, tip, y, 0.6, 0.6)[0], GOLD[3])
        close(canvas, foot)
    return draw


def meadowsweet(stems):
    def draw(canvas):
        foot = canvas.height_px - 3
        for x, tip, top, ramp in stems:
            leafy(canvas, foot, (x, foot), (tip, top + 3), ramp, 2, 7, 4.2, RED)
            for dx, dy, size in ((-3.6, 1.6, 2.2), (3.6, 1.2, 2.2), (0, 2.6, 2.4), (-1.8, -1.6, 2.3), (2.2, -2, 2.1), (0.2, -4, 1.7)):
                blob(canvas, foot, tip + dx, top + dy, size, size * 0.9, CREAM, 0.66)
            for dx, dy in ((-5.4, -1.4), (5.2, -2), (-3.4, -4.2), (3.2, -5)):                     # les fleurettes qui s'échappent
                canvas.paint(ellipse(canvas, np.clip(tip + dx, 2, 30), top + dy, 0.9, 0.9)[0], CREAM[3])
        close(canvas, foot)
    return draw


def hemp_agrimony(canvas):
    foot = canvas.height_px - 3
    for x, tip, top, ramp in ((9, 7, 17, DEEP), (23, 25, 14, DEEP), (16, 16, 6, LIME)):
        leafy(canvas, foot, (x, foot), (tip, top + 5), ramp, 2, 7, 4.2, RED)
        for side in (-1, 1):
            stem(canvas, foot, [(tip, top + 6), (tip + side * 3.4, top + 1)], RED, 1.2, 0.5)
        for dx, dy in ((-4.4, 0.6), (4.4, 0.6), (0, 1.4), (-2.2, -0.8), (2.2, -0.8)):          # la tête plate, en houppes
            blob(canvas, foot, np.clip(tip + dx, 3.4, 28.6), top + dy, 2.2, 1.9, ROSE, 0.55)
            canvas.paint(ellipse(canvas, np.clip(tip + dx, 3.4, 28.6) - 0.4, top + dy - 1.6, 0.9, 0.6)[0], ROSE[4])
    close(canvas, foot)


def yellow_loosestrife(canvas):
    """La lysimaque : des étages d'étoiles jaunes à cinq pétales, au cœur orangé."""
    foot = canvas.height_px - 3
    for x, tip, top, ramp in ((9, 7, 17, DEEP), (23, 25, 15, DEEP), (16, 16, 6, LIME)):
        leafy(canvas, foot, (x, foot), (tip, top), ramp, 2, 7, 4.0)
        for dx, dy, size in ((-2.6, 6, 3.4), (2.8, 3, 3.4), (-0.4, -1.4, 3.2)):
            bloom(canvas, foot, np.clip(tip + dx, 4.4, 27.6), top + dy, size, 5, GOLD, ORANGE, core=0.32)
            ring = shift(ellipse(canvas, np.clip(tip + dx, 4.4, 27.6), top + dy, size, size * 0.85)[0], 1, 0)
            canvas.paint(ring & ~ellipse(canvas, np.clip(tip + dx, 4.4, 27.6), top + dy, size, size * 0.85)[0] & (canvas.rgba[..., 3] > 0), GOLD[0])
    close(canvas, foot)


def mint(canvas):
    """La menthe aquatique : des pompons lilas au bout de tiges pourpres, des feuilles dentées par paires."""
    foot = canvas.height_px - 3
    for x, tip, top in ((11, 7, 9), (21, 25, 8), (16, 16, 4)):
        leafy(canvas, foot, (x, foot), (tip, top + 4), SEA if x != 16 else LIME, 2, 7, 5.4, PLUME)
        blob(canvas, foot, tip, top + 7.5, 2.8, 1.9, LILAC, 0.45)
        blob(canvas, foot, tip, top + 2, 4.0, 3.6, LILAC, 0.58)
        for dx, dy in ((-2, 0), (0, -1.4), (1.8, 0.6), (-0.6, 1.8), (2, 3), (-2.4, 2.8)):
            canvas.paint(ellipse(canvas, tip + dx, top + dy + 0.6, 0.6, 0.6)[0], LILAC[4])
    close(canvas, foot, ry=1.8)


def arrow(canvas, foot, x, y, size, lean, ramp, value):
    """Le fer de flèche : une pointe large, deux oreilles qui descendent, l'échancrure et la nervure claire."""
    outline_points = [(x + lean, y - size), (x + size * 0.42, y - size * 0.1), (x + size * 0.56, y + size * 0.62), (x + 0.6, y + size * 0.08),
                      (x - 0.6, y + size * 0.08), (x - size * 0.56, y + size * 0.62), (x - size * 0.42, y - size * 0.1)]
    inside = np.zeros(canvas.xs.shape, bool)
    for (ax, ay), (bx, by) in zip(outline_points, outline_points[1:] + outline_points[:1]):
        across = (ay > canvas.ys + 0.5) != (by > canvas.ys + 0.5)
        inside ^= across & (canvas.xs + 0.5 < (bx - ax) * (canvas.ys + 0.5 - ay) / ((by - ay) or 1e-6) + ax)
    axis = x + lean * np.clip((y - canvas.ys) / size, 0, 1)
    lay(canvas, foot, inside, ramp, value + np.where(canvas.xs + 0.5 < axis, 0.16, -0.12) + 0.1 * (canvas.ys < y - size * 0.4))
    canvas.paint(inside & (np.abs(canvas.xs + 0.5 - axis) < 0.6) & (canvas.ys < y), ramp[5])


def arrowhead(canvas):
    foot = canvas.height_px - 3
    for x, y, size, lean, ramp in ((6.5, 15, 10, -1, SEA), (25.5, 14, 10, 1, SEA), (8, 28, 9, -1, LIME), (24, 28, 9, 1, LIME)):
        stem(canvas, foot, [(16, foot), (x, y)], LIME, 1.4)
        arrow(canvas, foot, x, y, size, lean, ramp, 0.55)
    stem(canvas, foot, [(16, foot), (16, 5)], LIME, 1.8, 0.7)
    for x, y, size in ((14, 21, 3.4), (18, 13, 3.4), (15, 5.6, 3.4)):
        bloom(canvas, foot, x, y, size, 3, WHITE, FUCHSIA, fat=0.95, core=0.36)
    close(canvas, foot, rx=9, water=True)


def flowering_rush(canvas):
    foot = canvas.height_px - 3
    for x, bend, tip, top in ((14, 8, 4, 28), (18, 24, 28, 26), (15, 13, 9, 20), (17, 20, 23, 21)):
        ribbon(canvas, foot, (x, foot), (bend, foot - 14), (tip, top), 2.8, LIME, 0.52, "sword")
    for ux, uy in ((9, 18), (22, 13)):
        stem(canvas, foot, [(16, foot), (ux, uy)], SEA, 1.6, 0.6)
        for dx, dy in ((-6, 0), (6, 0), (-4.6, -5), (4.6, -5), (0, -7.5), (0, -2)):           # le parasol
            stem(canvas, foot, [(ux, uy), (ux + dx * 0.8, uy + dy * 0.8)], PLUME, 0.9, 0.6)
        for dx, dy in ((0, -7.5), (-4.6, -5), (4.6, -5), (-6, 0), (6, 0), (0, -2)):
            bloom(canvas, foot, np.clip(ux + dx, 4, 28), uy + dy, 3.2, 6, ROSE if dy < -3 else FUCHSIA[1:], FUCHSIA, core=0.32)
    close(canvas, foot, rx=8, water=True)


def club_rush(canvas):
    """Le scirpe des lacs : des tiges rondes, lisses et sans feuille, coiffées de petits épis roux."""
    foot = canvas.height_px - 3
    for x, tip, top, ramp in ((12, 3, 19, DEEP), (20, 29, 17, DEEP), (14, 10, 8, SEA), (18, 23, 6, SEA), (16, 16, 24, LIME)):
        ribbon(canvas, foot, (x, foot), ((x + tip) / 2, (foot + top) / 2 - 4), (tip, top - 4), 2.8, ramp, 0.6, "sword" if ramp is LIME else "stem")
        for dx, dy in ((-2.4, 3.4), (2.2, 4.4), (0, 1.6)):      # les épillets, en bouquet sous la pointe
            blob(canvas, foot, np.clip(tip + dx, 3, 29), top + dy, 1.4, 2.1, BROWN, 0.72)
    close(canvas, foot, rx=9, water=True)


def water_violet(canvas):
    """La hottonie : des étages de fleurs rose pâle à gorge jaune, sur une rosette de feuilles en peigne."""
    foot = canvas.height_px - 5
    for angle in np.linspace(0, 2 * np.pi, 9)[:-1]:
        tip = (16 + np.cos(angle) * 13, foot - 1 + np.sin(angle) * 4)
        ribbon(canvas, foot, (16, foot - 1), ((16 + tip[0]) / 2, (foot - 1 + tip[1]) / 2 - 2), tip, 3.4, LIME, 0.5)
        for at in (0.45, 0.65, 0.85):                          # les dents du peigne
            x, y = 16 + (tip[0] - 16) * at, foot - 2 + (tip[1] - foot + 1) * at
            stem(canvas, foot, [(x, y - 2), (x, y + 2)], LIME, 0.8, 0.8)
    for x, top in ((7, 13), (25, 12), (16, 4)):
        stem(canvas, foot, [(16, foot - 2), (x, top)], LIME, 1.6, 0.7)
        for dx, dy in (((-3.2, 7), (3.2, 7), (0, 0)) if x == 16 else ((0, 0),)):
            bloom(canvas, foot, x + dx, top + dy, 3.4, 5, ROSE[1:], GOLD, core=0.32)
    close(canvas, foot, rx=14, ry=4.5, water=True)


def plant(name, height, draw, foot=3):
    """Une plante d'une case de large, son pied à `foot` points du bas de son image."""
    return Piece(f"marsh_{name}", 1, height, 0.5, height - foot / CELL, False, draw)


PIECES = [
    plant("reed_a", 2, reed(1, 1)), plant("reed_b", 2, reed(2, 0)), plant("reed_c", 2, reed(3, 0)),
    plant("bulrush", 2, bulrush), plant("bur_reed", 1.5, bur_reed), plant("tussock", 1.25, tussock),
    plant("arrowhead", 1.25, arrowhead), plant("flowering_rush", 1.75, flowering_rush),
    plant("narrow_bulrush", 2, narrow_bulrush), plant("club_rush", 2, club_rush), plant("water_violet", 1, water_violet, 5),
    plant("iris_a", 1.5, iris(((8, 18), (24, 15), (16, 6)))), plant("iris_b", 1.5, iris(((9, 12), (22, 7)))),
    plant("loosestrife_a", 1.5, loosestrife(((9, 6, 11, DEEP), (23, 26, 9, DEEP), (16, 16, 3, LIME)))),
    plant("loosestrife_b", 1.5, loosestrife(((9, 6, 6, DEEP), (23, 26, 13, DEEP), (16, 16, 4, LIME)))),
    plant("meadowsweet_a", 1.5, meadowsweet(((9, 7, 17, DEEP), (23, 25, 14, DEEP), (16, 16, 6, LIME)))),
    plant("meadowsweet_b", 1.5, meadowsweet(((9, 7, 12, DEEP), (23, 25, 18, DEEP), (16, 17, 7, LIME)))),
    plant("hemp_agrimony", 1.5, hemp_agrimony), plant("yellow_loosestrife", 1.5, yellow_loosestrife),
    plant("water_mint", 1, mint),
    plant("soft_rush_a", 1, soft_rush(((9, 11), (23, 9), (17, 8))), 2), plant("soft_rush_b", 1, soft_rush(((12, 7), (21, 12))), 2),
    plant("tall_grass_a", 1, tall_grass(((14, 5, 6), (18, 27, 5), (16, 16, 2), (15, 10, 3), (17, 22, 3))), 2),
    plant("tall_grass_b", 1, tall_grass(((15, 8, 5), (17, 21, 3))), 2),
]
