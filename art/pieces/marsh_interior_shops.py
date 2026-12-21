"""Les meubles des boutiques du marais (lot 6, D31 ; docs/conception/2026-12-21-marais-lot6-batiments.md) :
l'épicerie, le casier à pains et le comptoir de la boulangerie. La suite (le four, le pétrin, le fumoir, l'herboristerie,
la poste) est dans marsh_interior_shops_2.py, qui reprend les outils d'ici.

Mêmes règles que pieces/interior_furniture.py : l'emprise est la rangée du bas de l'image, ce qui dépasse se dessine
devant le mur du fond ; lumière du nord-ouest (le dessus et la gauche au jour), jamais en miroir. Chaque objet posé a son
cerne, adouci (SOFT) dans le meuble et presque noir autour de la silhouette, pour se lire à la taille du jeu.
"""
import numpy as np
from kit.canvas import fbm, noise_2d, outline, to_ramp, to_ramps
from kit.charter import RAMPS
from kit.finish import finish
from kit.furniture import standing, wood
from kit.house_parts import FACADE_NORMAL, UP, box, dot
from kit.strokes import dome_normal, ellipse
from pieces import Piece
from pieces.interior_furniture import foot_of, opaque
from pieces.interior_room import wall_hung

SOFT = (0.42, 0.36, 0.52)                       # le cerne d'un objet posé dans le meuble : sa couleur assombrie, violacée
COPPER = ("starfish", "shell_orange")           # le cuivre rouge des balances et de l'alambic
BRASS = ("buttercup", "wash_ochre")             # le laiton des caisses, des grilles, des poids
KRAFT = ("straw", "sand")                       # le papier d'emballage, la toile de jute
CRUST = ("shell_orange", "ochre")               # la croûte dorée du pain
PALE_WOOD = ("oak", "straw")                    # le bois blanc des cagettes
FLOUR = ("linen", "chalk_warm")                 # la farine, la toile de coton des sacs


# ---------------------------------------------------------------- les outils communs aux boutiques
def begin(canvas):
    """Le pied du meuble, la place de chaque point de gauche à droite (de 0 à 1) et sa hauteur au-dessus du sol."""
    foot = foot_of(canvas)
    return foot, canvas.xs / canvas.width_px, standing(canvas, foot)


def close(canvas, foot, **light):
    """La finition (le haut chauffé, le bas refroidi, le noir de contact), puis le cerne de la silhouette."""
    finish(canvas, foot, **light)
    outline(canvas, opaque(canvas))


def tone(canvas, value, names, hue=0.5):
    """Une valeur (0 : l'ombre, 1 : la lumière) vers une rampe, ou vers plusieurs rampes mêlées selon `hue`."""
    value = value + np.zeros(canvas.xs.shape)
    if len(names) == 1:
        return to_ramp(value, RAMPS[names[0]])
    return to_ramps(value, [RAMPS[name] for name in names], hue, steps=4, substeps=5)


def ball(canvas, cx, cy, rx, ry, names, foot, hue=0.5, lift=0.0, shine=True, ring=True):
    """Un volume rond éclairé du nord-ouest (un fruit, une boule de pain, un fromage, un œuf, un oignon) : le haut
    gauche au jour, le bas droit dans l'ombre, un point de lumière ; cerné si `ring`. Rend son masque."""
    mask, across, down = ellipse(canvas, cx, cy, rx, ry)
    grain = 0.06 * (noise_2d(canvas, 1, 1, int(cx * 13 + cy * 7)) - 0.5)
    value = lift + 0.64 - 0.24 * across - 0.28 * down - 0.16 * (across ** 2 + down ** 2) + grain
    canvas.paint(mask, tone(canvas, value, names, hue), normal=dome_normal(across, down), height=standing(canvas, foot))
    if shine:
        canvas.paint(mask & (np.hypot(across + 0.42, down + 0.46) < 0.3), tone(canvas, lift + 0.98, names, hue))
    if ring:
        outline(canvas, mask, SOFT)
    return mask


def cylinder(canvas, cx, top, bottom, half, names, foot, hue=0.5, lift=0.0, lid=0.0):
    """Un cylindre debout (bocal, pot, poids, meule) : la panse ombrée de gauche à droite avec son reflet ; son dessus
    et son fond en ellipse de `lid` points de haut. Rend (tout le cylindre, son dessus)."""
    across = np.clip((canvas.xs + 0.5 - cx) / half, -1, 1)
    body = (np.abs(canvas.xs + 0.5 - cx) <= half) & (canvas.ys >= top) & (canvas.ys <= bottom)
    cap = np.zeros(body.shape, bool)
    if lid:
        body |= ellipse(canvas, cx, bottom, half, lid)[0] & (canvas.ys > bottom)
        cap, cap_x, cap_y = ellipse(canvas, cx, top, half, lid)
    value = lift + 0.62 - 0.3 * across - 0.2 * across ** 2 + 0.2 * ((across > -0.66) & (across < -0.36))
    normal = np.stack([across, np.sqrt(1 - across ** 2), np.zeros(across.shape)], -1)
    canvas.paint(body & ~cap, tone(canvas, value, names, hue), normal=normal, height=standing(canvas, foot))
    if lid:
        canvas.paint(cap, tone(canvas, lift + 0.84 - 0.16 * cap_x - 0.08 * cap_y, names, hue), normal=UP, height=foot - top)
    return body | cap, cap


def tube(canvas, points, width_start, width_end=None):
    """Un boudin le long d'une suite de points (une anguille, une baguette, un poireau, un saucisson) : rend
    (masque, fraction le long de 0 à 1, valeur de lumière du boudin rond éclairé du nord-ouest, normale)."""
    width_end = width_start if width_end is None else width_end
    best = np.full(canvas.xs.shape, np.inf)
    along, off_x, off_y = (np.zeros(canvas.xs.shape) for _ in range(3))
    for index, (x, y) in enumerate(points):
        fraction = index / max(len(points) - 1, 1)
        radius = max((width_start + (width_end - width_start) * fraction) / 2, 0.55)
        dx, dy = (canvas.xs + 0.5 - x) / radius, (canvas.ys + 0.5 - y) / radius
        distance = dx * dx + dy * dy
        closer = distance < best
        best[closer], along[closer], off_x[closer], off_y[closer] = distance[closer], fraction, dx[closer], dy[closer]
    normal = dome_normal(np.clip(off_x, -1, 1), np.clip(off_y, -1, 1))
    return best <= 1, along, 0.62 - 0.3 * off_x - 0.3 * off_y - 0.12 * best, normal


def path(start, end, bend=0.0, count=40, wave=0.0, waves=1.0):
    """Les points d'un trait de `start` à `end`, tiré de côté de `bend` points au milieu, ondulant de `wave` points."""
    fraction = np.linspace(0, 1, count)
    (x0, y0), (x1, y1) = start, end
    length = max(np.hypot(x1 - x0, y1 - y0), 1e-6)
    offset = bend * 4 * fraction * (1 - fraction) + wave * np.sin(fraction * np.pi * 2 * waves)
    return list(zip(x0 + (x1 - x0) * fraction - (y1 - y0) / length * offset, y0 + (y1 - y0) * fraction + (x1 - x0) / length * offset))


def wicker(canvas, mask, value, foot, names=("straw", "oak"), hue=0.35):
    """L'osier tressé : des brins couchés sur des montants, un rang sur deux décalé, les creux sombres."""
    row = (canvas.ys // 3).astype(int)
    over = (((canvas.xs + 2 * (row % 2)) // 3) % 2) == 0
    value = value + 0.13 * over - 0.2 * ((canvas.ys % 3) == 2) + 0.06 * (noise_2d(canvas, 1, 1, 77) - 0.5)
    canvas.paint(mask, tone(canvas, value, names, hue), normal=FACADE_NORMAL, height=standing(canvas, foot))


def basket(canvas, x0, x1, top, bottom, foot, taper=0.3):
    """Un panier d'osier vu de face : la panse qui se resserre vers le bas, le bord roulé au jour ; cerné."""
    centre, half = (x0 + x1 + 1) / 2, (x1 - x0 + 1) / 2
    body = box(canvas, x0, top, x1, bottom) & (np.abs(canvas.xs + 0.5 - centre) < half - taper * (canvas.ys - top))
    wicker(canvas, body, 0.62 - 0.3 * (canvas.xs - x0) / (x1 - x0), foot)
    rim = box(canvas, x0, top, x1, top + 1)
    canvas.paint(rim, tone(canvas, 0.88 - 0.32 * (canvas.xs - x0) / (x1 - x0) - 0.15 * (canvas.ys > top), ("straw", "oak"), 0.2), normal=UP, height=foot - top)
    outline(canvas, body | rim)


def crate(canvas, x0, x1, top, bottom, seed, foot, names=PALE_WOOD, hue=0.45, slat=4):
    """La face d'une cagette de bois blanc : des planches séparées par des jours sombres, deux montants cloués, le
    chant clair de la planche du haut ; cernée. Rend son masque."""
    front = box(canvas, x0, top, x1, bottom)
    across, row = (canvas.xs - x0) / max(x1 - x0, 1), (canvas.ys - top) % slat
    posts = front & ((canvas.xs <= x0 + 1) | (canvas.xs >= x1 - 1))
    wood(canvas, front, 0.64 - 0.2 * across + 0.1 * (row == 0) - 0.12 * (row == slat - 2), seed, FACADE_NORMAL, standing(canvas, foot), True, names, hue)
    canvas.paint(front & (row == slat - 1) & ~posts, to_ramp(0.1 + 0.12 * (1 - across), RAMPS["wood"]))
    wood(canvas, posts, 0.46 - 0.2 * across, seed + 1, FACADE_NORMAL, standing(canvas, foot), False, names, hue)
    canvas.paint(box(canvas, x0, top, x1, top), to_ramp(0.95 - 0.2 * across, RAMPS["oak"]))
    for nail_y in range(top + 1, bottom, slat):
        dot(canvas, x0 + 1, nail_y, RAMPS["slate"][4])
        dot(canvas, x1 - 1, nail_y, RAMPS["slate"][2])
    outline(canvas, front)
    return front


def chalk_slate(canvas, x0, y0, width, seed):
    """Une petite ardoise à prix écrite à la craie, dans son cadre de bois clair."""
    card, inner = box(canvas, x0, y0, x0 + width - 1, y0 + 5), box(canvas, x0 + 1, y0 + 1, x0 + width - 2, y0 + 4)
    canvas.paint(card, to_ramp(0.55 + 0.2 * (canvas.xs < x0 + 1) - 0.2 * (canvas.ys == y0 + 5), RAMPS["oak"]), normal=FACADE_NORMAL)
    canvas.paint(inner, to_ramp(0.3 + 0.08 * noise_2d(canvas, 1, 1, seed), RAMPS["slate"]))
    canvas.paint(inner & (canvas.ys == y0 + 2) & (((canvas.xs + seed) % 4) != 0), RAMPS["chalk"][5])
    canvas.paint(inner & (canvas.ys == y0 + 3) & (canvas.xs > x0 + width // 2) & ((canvas.xs % 2) == 0), RAMPS["chalk"][4])
    outline(canvas, card)


def painted_panels(canvas, x0, x1, top, bottom, count, names, foot, seed, filet="trefoil"):
    """Des panneaux moulurés peints dans un bâti de bois : la moulure sombre en haut à gauche, claire en bas à droite,
    un filet tiré au pinceau, la peinture en traînées."""
    width, across = (x1 - x0 + 1) / count, (canvas.xs - x0) / max(x1 - x0, 1)
    for index in range(count):
        left, right = round(x0 + index * width) + 2, round(x0 + (index + 1) * width) - 3
        frame = box(canvas, left, top, right, bottom)
        canvas.paint(frame & ((canvas.ys == top) | (canvas.xs == left)), to_ramp(0.2, RAMPS["oak"]))
        canvas.paint(frame & ((canvas.ys == bottom) | (canvas.xs == right)), to_ramp(0.85 - 0.2 * across, RAMPS["oak"]))
        streaks = 0.14 * (noise_2d(canvas, 1, 5, seed + index) - 0.5)
        canvas.paint(box(canvas, left + 1, top + 1, right - 1, bottom - 1), tone(canvas, 0.58 - 0.2 * across + streaks + 0.1 * (canvas.ys < top + 3), names, 0.35),
                     normal=FACADE_NORMAL, height=standing(canvas, foot))
        lines = box(canvas, left + 3, top + 3, right - 3, bottom - 3) & ~box(canvas, left + 4, top + 4, right - 4, bottom - 4)
        canvas.paint(lines, to_ramp(0.5 - 0.3 * across + 0.15 * (canvas.ys == top + 3), RAMPS[filet]))


def bricks(canvas, mask, value, foot, seed, names=("brick", "brick_rose"), course=4, length=8):
    """Un appareil de briques : chaque brique à son ton, l'arête du haut au jour, les joints de mortier clair."""
    row = (canvas.ys // course).astype(int)
    shifted = canvas.xs + (length // 2) * (row % 2)
    own = np.random.default_rng(seed).uniform(-0.1, 0.1, (64, 64))[row % 64, (shifted // length).astype(int) % 64]
    mortar = ((canvas.ys % course) == course - 1) | ((shifted % length) == length - 1)
    canvas.paint(mask & ~mortar, tone(canvas, value + own + 0.1 * ((canvas.ys % course) == 0) + 0.05 * (noise_2d(canvas, 1, 1, seed) - 0.5), names, 0.5 + 2.5 * own),
                 normal=FACADE_NORMAL, height=standing(canvas, foot))
    canvas.paint(mask & mortar, tone(canvas, 0.3 + 0.5 * value + 0.1 * noise_2d(canvas, 1, 1, seed + 1), ("chalk_warm",)))


def loaf(canvas, cx, cy, rx, ry, foot, slashes=0):
    """Un pain de campagne fariné : la croûte dorée, les grignes claires (en croix, ou `slashes` en biais), la farine."""
    bread = ball(canvas, cx, cy, rx, ry, CRUST, foot, 0.45, ring=False)
    across, down = (canvas.xs + 0.5 - cx) / rx, (canvas.ys + 0.5 - cy) / ry
    inner = (across ** 2 + down ** 2) < 0.62
    cut = inner & ((((canvas.xs - 0.9 * canvas.ys) % (2 * rx / max(slashes, 1))) < 1.3) if slashes else ((np.abs(across - down) < 0.15) | (np.abs(across + down) < 0.15)))
    canvas.paint(cut, tone(canvas, 0.92 - 0.25 * across - 0.15 * down, ("straw", "buttercup"), 0.3))
    canvas.paint(bread & ~cut & (noise_2d(canvas, 1, 1, int(cx * 7)) > 0.78) & (down < 0.2), RAMPS["linen"][4])        # la farine
    outline(canvas, bread, SOFT)


# ---------------------------------------------------------------- l'épicerie
def candy_jar(canvas, cx, top, bottom, half, sweets, foot, seed):
    """Un bocal de verre à couvercle bombé, plein de bonbons de couleur ; le reflet à gauche, l'ombre à droite."""
    across = (canvas.xs + 0.5 - cx) / half
    jar = ((np.abs(across) <= 1) & (canvas.ys >= top + 3) & (canvas.ys <= bottom)) | ellipse(canvas, cx, top + 3, half, 2.2)[0]
    inside = jar & (np.abs(across) < 0.8) & (canvas.ys >= top + 3 + round((bottom - top) * 0.18)) & (canvas.ys <= bottom - 1)
    canvas.paint(jar & ~inside, to_ramp(0.72 + 0.15 * (across < -0.2) - 0.2 * (across > 0.5), RAMPS["glass"]), normal=FACADE_NORMAL, height=standing(canvas, foot))
    row = ((canvas.ys - bottom + 60) // 3).astype(int)
    column, within_x = ((canvas.xs + 2 * (row % 2) - cx + 60) // 3).astype(int), (canvas.xs + 2 * (row % 2) - cx + 60) % 3
    within_y, which = (canvas.ys - bottom + 60) % 3, (column * 5 + row * 3 + seed) % len(sweets)
    for index, name in enumerate(sweets):
        canvas.paint(inside & (which == index), to_ramp(0.92 - 0.18 * within_x - 0.18 * within_y - 0.2 * (across + 1) / 2, RAMPS[name]), normal=FACADE_NORMAL, height=standing(canvas, foot))
    canvas.paint(inside & (within_x == 2) & (within_y == 2), RAMPS["wood"][2])
    canvas.paint(jar & (across > -0.78) & (across < -0.52) & (canvas.ys < bottom - 2) & (canvas.ys > top + 3), RAMPS["glass"][-1])    # le reflet
    lid = ellipse(canvas, cx - 0.5, top + 1.5, half + 0.6, 2)[0] | ellipse(canvas, cx - 0.5, top - 1, 1.6, 1.5)[0]
    canvas.paint(lid, to_ramp(0.95 - 0.35 * (canvas.xs > cx) - 0.2 * (canvas.ys > top + 1), RAMPS["glass"]), normal=UP, height=foot - top)
    outline(canvas, jar | lid, SOFT)


def grocer_counter(canvas):
    """Le long comptoir de l'épicier : plateau de marbre veiné sur une façade à panneaux verts filetés d'or ; dessus,
    la balance de cuivre et ses poids, trois bocaux de bonbons, la caisse enregistreuse de laiton, des sacs de kraft."""
    foot, across, up = begin(canvas)
    wood(canvas, box(canvas, 1, 47, 126, foot), 0.5 - 0.16 * across, 900, FACADE_NORMAL, up)
    painted_panels(canvas, 3, 124, 50, foot - 7, 5, ("shutter_green", "boat_green"), foot, 901)
    wood(canvas, box(canvas, 1, foot - 5, 126, foot), 0.24 - 0.1 * across + 0.4 * (canvas.ys == foot - 5), 902, FACADE_NORMAL, up)
    slab = box(canvas, 0, 34, 127, 46)
    veins = slab & (canvas.ys < 44) & (np.abs(np.sin(canvas.xs * 0.11 + canvas.ys * 0.5 + 7 * fbm(canvas, 16, 8, 903))) < 0.1)
    canvas.paint(slab, tone(canvas, 0.86 - 0.14 * across + 0.1 * (fbm(canvas, 8, 4, 904) - 0.5) - (0.24 + 0.12 * (canvas.ys - 44)) * (canvas.ys >= 44), ("whitewash", "chalk_cool"), 0.3),
                 normal=UP, height=foot - 34)
    canvas.paint(veins, to_ramp(0.45 + 0.15 * noise_2d(canvas, 2, 2, 905), RAMPS["chalk"]))
    canvas.paint(box(canvas, 0, 34, 127, 34), RAMPS["whitewash"][-1])
    # la balance de Roberval : socle de cuivre et son cadran, l'aiguille, deux plateaux de laiton ; un sac d'un côté, les poids de l'autre
    base, dial = box(canvas, 6, 33, 29, 40), ellipse(canvas, 18, 36, 3.5, 2.2)[0]
    canvas.paint(base, tone(canvas, 0.58 - 0.35 * (canvas.xs - 6) / 23 + 0.25 * (canvas.ys < 34) + 0.2 * (canvas.ys == 38), COPPER, 0.3), normal=FACADE_NORMAL, height=up)
    canvas.paint(dial, to_ramp(0.95 - 0.15 * (canvas.xs > 18), RAMPS["whitewash"]))
    canvas.paint(box(canvas, 18, 34, 18, 36) | box(canvas, 17, 21, 18, 32), tone(canvas, 0.9 - 0.4 * (canvas.xs > 17) - 0.6 * (canvas.ys > 33), BRASS), normal=FACADE_NORMAL, height=up)
    stems, pans = box(canvas, 10, 30, 11, 32) | box(canvas, 24, 30, 25, 32), ellipse(canvas, 10.5, 28.5, 6.5, 2.3)[0] | ellipse(canvas, 24.5, 28.5, 6.5, 2.3)[0]
    canvas.paint(stems, RAMPS["iron"][2])
    canvas.paint(pans, tone(canvas, 0.95 - 0.35 * ((canvas.xs % 14) > 8) - 0.3 * (canvas.ys > 28), BRASS, 0.2), normal=UP, height=foot - 28)
    outline(canvas, base | dial | stems | pans | box(canvas, 17, 21, 18, 32), SOFT)
    bag = box(canvas, 7, 19, 14, 27) & ~((canvas.ys == 19) & ((canvas.xs % 2) == 0))
    canvas.paint(bag, tone(canvas, 0.78 - 0.35 * (canvas.xs - 7) / 7 - 0.15 * (canvas.ys == 22), KRAFT, 0.4), normal=FACADE_NORMAL, height=up)
    outline(canvas, bag, SOFT)
    for centre, half, top, bottom in ((24.5, 3.2, 23, 27), (24.5, 2.2, 19, 22), (35, 1.8, 34, 40), (39, 1.6, 36, 40)):
        outline(canvas, cylinder(canvas, centre, top, bottom, half, BRASS, foot, lift=0.05, lid=1.1)[0], SOFT)
    # trois bocaux de bonbons : berlingots, dragées, boules de citron
    candy_jar(canvas, 45, 19, 40, 4.5, ("geranium", "whitewash", "shutter_red", "thrift"), foot, 1)
    candy_jar(canvas, 55, 22, 40, 4.5, ("thrift", "clover_flower", "forget_me_not", "buttercup", "fern"), foot, 2)
    candy_jar(canvas, 65, 20, 40, 4.5, ("buttercup", "berry", "gorse", "fern"), foot, 3)
    # la caisse enregistreuse : tiroir de chêne, clavier de touches blanches en pente, fronton ciselé, manivelle
    drawer = box(canvas, 72, 31, 101, 41)
    wood(canvas, drawer, 0.5 - 0.2 * (canvas.xs - 72) / 29 - 0.35 * (canvas.ys == 35), 907, FACADE_NORMAL, up)
    chased = 0.14 * ((np.sin(canvas.xs * 1.4) * np.cos(canvas.ys * 1.2)) > 0.35)
    body = box(canvas, 74, 19, 99, 30) | box(canvas, 78, 10, 95, 18) | (ellipse(canvas, 86.5, 10, 8.5, 5)[0] & (canvas.ys <= 10)) | box(canvas, 100, 22, 101, 29)
    canvas.paint(body, tone(canvas, 0.5 - 0.32 * (canvas.xs - 74) / 25 + chased + 0.12 * (canvas.ys < 22), BRASS, 0.55), normal=FACADE_NORMAL, height=up)
    canvas.paint(box(canvas, 84, 37, 89, 38) | ellipse(canvas, 86.5, 4, 1.6, 1.6)[0], RAMPS["buttercup"][4])
    canvas.paint(box(canvas, 76, 21, 97, 29), to_ramp(0.18 + 0.1 * (canvas.ys < 23), RAMPS["oak"]))
    canvas.paint(box(canvas, 80, 12, 93, 16), to_ramp(0.2, RAMPS["glass"]))
    for tab_x in (81, 84, 87, 90):
        canvas.paint(box(canvas, tab_x, 13, tab_x + 1, 15), to_ramp(0.95 - 0.2 * (canvas.ys > 14), RAMPS["whitewash"]))
        dot(canvas, tab_x + (tab_x % 2), 14, RAMPS["tar"][2])
    for key_row, key_y in enumerate((22, 25, 28)):
        for key_x in range(77 + key_row, 96, 3):
            ramp = RAMPS["shutter_red" if (key_x * 3 + key_row) % 11 == 0 else "whitewash"]
            canvas.paint(box(canvas, key_x, key_y, key_x + 1, key_y), ramp[-2])
            dot(canvas, key_x, key_y, ramp[-1])
    canvas.paint(box(canvas, 102, 22, 103, 23), RAMPS["iron"][2])
    outline(canvas, drawer | body | box(canvas, 102, 22, 103, 23), SOFT)
    ball(canvas, 104, 21, 1.8, 1.8, ("shutter_red",), foot)
    for left, top, width in ((106, 26, 8), (115, 22, 9)):                                          # les sacs de kraft
        bag = box(canvas, left, top, left + width, 40) & ~((canvas.ys == top) & ((canvas.xs % 2) == 1))
        fold = 0.12 * (canvas.xs == left + width // 2) + 0.25 * (canvas.ys == top + 3)
        canvas.paint(bag, tone(canvas, 0.76 - 0.32 * (canvas.xs - left) / width - fold + 0.05 * (noise_2d(canvas, 1, 3, left) - 0.5), KRAFT, 0.4), normal=FACADE_NORMAL, height=up)
        outline(canvas, bag, SOFT)
    twine = ball(canvas, 122.5, 39, 3.2, 2.8, ("linen", "straw"), foot, 0.3, ring=False)               # la pelote de ficelle
    canvas.paint(twine & (((canvas.xs + 2 * canvas.ys) % 3) == 0), RAMPS["straw"][1])
    outline(canvas, twine, SOFT)
    close(canvas, foot)


FRUITS = {   # forme (demi-largeur, demi-hauteur), rampes, teinte la plus froide et la plus chaude
    "red": (3.8, 3.5, ("geranium", "shutter_red", "berry"), 0.0, 0.5), "green": (3.8, 3.5, ("fern", "meadow_warm"), 0.0, 0.35),
    "pear": (3.4, 3.4, ("buttercup", "fen_warm"), 0.35, 0.75), "plum": (2.9, 3.3, ("mussel", "ragged_robin"), 0.4, 0.7)}


def fruit(canvas, kind, cx, cy, foot, rng):
    """Un fruit de l'étal, reconnaissable à sa forme et à sa couleur : la pomme rouge flammée de jaune, la pomme verte,
    la poire à col tachée de roux, la prune bleu violacé à pruine ; une queue d'un point, parfois une feuille."""
    rx, ry, names, cold, warm = FRUITS[kind]
    hue = rng.uniform(cold, warm)
    body = ball(canvas, cx, cy + 1.2 * (kind == "pear"), rx, ry, names, foot, hue, 0.05, shine=kind != "plum", ring=False)
    if kind == "pear":
        body |= ball(canvas, cx + 0.6, cy - 2.6, 2.2, 2.5, names, foot, hue + 0.1, 0.1, shine=False, ring=False)
        canvas.paint(body & (noise_2d(canvas, 1, 1, int(cx * 5 + cy)) > 0.8), RAMPS["ochre"][3])                              # les taches rousses
    elif kind == "plum":
        canvas.paint(body & (canvas.xs < cx) & (canvas.ys < cy) & (noise_2d(canvas, 1, 1, int(cx * 3 + cy)) > 0.4), RAMPS["clover_flower"][0])   # la pruine
        canvas.paint(body & (np.abs(canvas.xs + 0.5 - cx - 0.8) < 0.5) & (canvas.ys > cy - 2), RAMPS["mussel"][1])               # le sillon
    else:
        canvas.paint(body & (np.abs(canvas.xs - cx - (canvas.ys - cy) * 0.4) < 0.6) & (canvas.ys > cy - 1), tone(canvas, 0.78, names, min(hue + 0.4, 1)))   # la flamme
    outline(canvas, body, SOFT)
    top, stem_x = int(cy - ry - (3.2 if kind == "pear" else 0)), int(cx) + (kind == "pear")
    if kind != "plum":
        canvas.paint(box(canvas, stem_x, top - 1, stem_x, top + 1), RAMPS["bark"][2])                                         # la queue
    if kind in ("red", "green") and rng.random() < 0.35:
        canvas.paint(box(canvas, int(cx) + 1, top - 1, int(cx) + 2, top), RAMPS["leaf"][4])


def fruit_stand(canvas):
    """L'étal en gradins : en haut, les poires et les pommes vertes ; devant, les pommes rouges et les prunes ; deux
    ardoises à prix ; le bâti de chêne monte en escalier. Deux rangs par cagette, le rang du fond d'abord."""
    foot, across, up = begin(canvas)
    wood(canvas, box(canvas, 2, 22, 61, 42), 0.3 - 0.1 * across, 910, FACADE_NORMAL, up)
    for kind, x0, top, step, seed in (("pear", 3, 11, 7.0, 911), ("green", 32, 11, 7.4, 912), ("red", 3, 34, 7.4, 913), ("plum", 32, 34, 6.0, 914)):
        rng = np.random.default_rng(seed)
        for row in range(2):
            for x in np.arange(x0 + 4 + step / 2 * row, x0 + 25, step):
                fruit(canvas, kind, x + rng.uniform(-0.4, 0.4), top + row * 4 + rng.uniform(-0.3, 0.3), foot, rng)
        crate(canvas, x0, x0 + 28, top + 8, top + 14 + (top > 20), seed, foot)
    chalk_slate(canvas, 13, 20, 9, 1)
    chalk_slate(canvas, 42, 42, 9, 2)
    wood(canvas, box(canvas, 1, 49, 62, foot), 0.36 - 0.12 * across - 0.08 * (canvas.ys > foot - 2), 915, FACADE_NORMAL, up)
    wood(canvas, box(canvas, 0, 15, 2, foot) | box(canvas, 61, 15, 63, foot), 0.55 - 0.25 * (canvas.xs > 32) + 0.3 * (canvas.ys == 15), 916, FACADE_NORMAL, up, False)
    close(canvas, foot)


def leek(canvas, x, bottom, top, lean, foot):
    """Un poireau debout : le fût blanc, le vert tendre, puis les feuilles bleu-vert qui s'ouvrent en éventail."""
    stalk, along, light, normal = tube(canvas, path((x, bottom), (x + lean * 0.5, top + 7)), 4.2, 3.6)
    white, green = tone(canvas, light + 0.2, ("whitewash", "linen"), 0.3), tone(canvas, light + 0.05 * (along > 0.8), ("fern", "fen"), 0.3)
    canvas.paint(stalk, np.where((along < 0.55)[..., None], white, green), normal=normal, height=standing(canvas, foot))
    for spread in (-3.5, 0.5, 3.8):
        blade, blade_along, blade_light, blade_normal = tube(canvas, path((x + lean * 0.5, top + 8), (x + lean + spread, top), spread * 0.3), 3.2, 1.4)
        canvas.paint(blade, tone(canvas, blade_light - 0.12 + 0.1 * (spread < 0), ("fen_cool", "rush"), 0.3), normal=blade_normal, height=standing(canvas, foot))
        stalk |= blade
    outline(canvas, stalk, SOFT)


def vegetable_crates(canvas):
    """Les cagettes du maraîcher : au fond, les poireaux debout et les choux verts frisés ; devant, les choux-fleurs
    dans leurs feuilles, les carottes à fanes et les chicons couchés sur leur papier bleu."""
    foot, across, up = begin(canvas)
    for index, x in enumerate((6, 11, 16, 21, 26, 9, 19)):
        leek(canvas, x, 26, 1 + (index % 3) * 2 + 3 * (index > 4), 1.5 if index % 2 else -1.5, foot)
    for cx, cy, size in ((40, 14, 6.5), (55, 14, 6.3), (47.5, 18, 6.4)):                          # les choux frisés
        cabbage = ball(canvas, cx, cy, size, size * 0.85, ("leaf",), foot, ring=False, shine=False)
        angle, crinkle = np.arctan2(canvas.ys + 0.5 - cy - size, canvas.xs + 0.5 - cx), 0.18 * (noise_2d(canvas, 1.5, 1.5, int(cx)) - 0.5)
        canvas.paint(cabbage, tone(canvas, 0.62 - 0.3 * (canvas.xs - cx) / size - 0.3 * (canvas.ys - cy) / size + crinkle, ("leaf", "fen_warm"), 0.35), normal=UP, height=up)
        canvas.paint(cabbage & (np.abs(np.sin(angle * 5)) < 0.14) & (canvas.ys < cy + size * 0.5), RAMPS["fen_warm"][6])                 # les nervures
        outline(canvas, cabbage, SOFT)
    crate(canvas, 1, 30, 24, 31, 921, foot)
    crate(canvas, 33, 62, 21, 29, 922, foot)
    for cx in (5.5, 15):                                                                            # les choux-fleurs
        for side in (-1, 1):
            leaf, along, light, normal = tube(canvas, path((cx, 36), (cx + side * 6, 27), -side * 2), 3, 5)
            canvas.paint(leaf, tone(canvas, light - 0.1 + 0.15 * (side < 0), ("leaf", "fen_cool"), 0.4), normal=normal, height=up)
            canvas.paint(leaf & (np.abs(canvas.xs + 0.5 - cx - side * 6 * along) < 0.6), RAMPS["fern"][3])
            outline(canvas, leaf, SOFT)
        curd, florets = ball(canvas, cx, 31, 4.8, 4, ("whitewash",), foot, ring=False, shine=False), noise_2d(canvas, 1.3, 1.3, int(cx * 9))
        canvas.paint(curd, tone(canvas, 0.7 - 0.22 * (canvas.xs - cx) / 4.8 - 0.24 * (canvas.ys - 31) / 4 + 0.32 * (florets - 0.5), ("whitewash", "chalk_warm", "buttercup"), 0.35),
                     normal=UP, height=up)
        outline(canvas, curd, SOFT)
    carrots = [(23 + (index % 3) * 3.5, 29 + index * 1.4) for index in range(5)]
    for x, y in carrots:                                                                            # les fanes, puis les carottes par-dessus
        for spread in (-1.2, 0.0, 1.2):
            frond, frond_along, frond_light, frond_normal = tube(canvas, path((x, y), (x - 3 + spread * 2, y - 5 + abs(spread)), 0.6), 1.3)
            canvas.paint(frond, tone(canvas, frond_light, ("fern",)), normal=frond_normal, height=up)
            outline(canvas, frond, SOFT)
    for x, y in carrots:
        root, along, light, normal = tube(canvas, path((x, y), (x + 12, y + 4), 0.8), 4.6, 1.2)
        canvas.paint(root, tone(canvas, light + 0.08 * ((np.floor(along * 10) % 2) == 0), ("berry", "starfish"), 0.3), normal=normal, height=up)
        outline(canvas, root, SOFT)
    paper = box(canvas, 43, 29, 63, 37) | (box(canvas, 42, 25, 46, 37) & (canvas.xs - 42 < (37 - canvas.ys) * 0.4 + 1))
    canvas.paint(paper, tone(canvas, 0.5 - 0.2 * (canvas.xs > 54) + 0.12 * (noise_2d(canvas, 3, 2, 923) - 0.5), ("shutter_blue", "boat_blue"), 0.4), normal=UP, height=up)
    outline(canvas, paper)
    for cx, cy in ((49, 30), (56, 29.5), (52, 33.5), (59, 33)):                                    # les chicons
        chicon, along, light, normal = tube(canvas, path((cx - 5, cy + 1.6), (cx + 4, cy - 1.4)), 5, 1.8)
        tip, body = tone(canvas, light + 0.12, ("buttercup", "fern"), 0.2), tone(canvas, light + 0.25, ("whitewash", "linen"), 0.5)
        canvas.paint(chicon, np.where((along > 0.68)[..., None], tip, body), normal=normal, height=up)
        canvas.paint(chicon & (along > 0.25) & (along < 0.7) & (((canvas.xs - canvas.ys) % 4) == 0), RAMPS["linen"][3])                   # les feuilles serrées
        outline(canvas, chicon, SOFT)
    for x0, x1, seed in ((0, 20, 924), (21, 42, 925), (43, 63, 926)):
        crate(canvas, x0, x1, 37, 45, seed, foot)
    chalk_slate(canvas, 27, 39, 10, 4)
    close(canvas, foot)


def potato_sacks(canvas):
    """Le sac de jute ouvert, roulé sur lui-même, plein de pommes de terre ; devant, le panier d'oignons jaunes et
    rouges ; deux patates échappées."""
    foot, across, up = begin(canvas)
    rng, rise = np.random.default_rng(930), np.clip((foot - canvas.ys) / 26, 0, 1)
    half = 8.5 + 1.6 * np.sin(np.pi * np.clip(rise * 1.2, 0, 1))
    sack_body = (np.abs(canvas.xs + 0.5 - 11) <= half) & (canvas.ys >= 13) & (canvas.ys <= foot - 1)
    weave = 0.08 * (((canvas.xs + canvas.ys) % 2) - 0.5) + 0.1 * (noise_2d(canvas, 2, 2, 931) - 0.5)
    canvas.paint(sack_body, tone(canvas, 0.66 - 0.36 * (canvas.xs + 0.5 - 11 + half) / (2 * half) + weave - 0.12 * (rise < 0.1), ("straw", "oak"), 0.35), normal=FACADE_NORMAL, height=up)
    canvas.paint(sack_body & (np.abs(canvas.ys - 25) < 1) & (canvas.xs > 3) & (canvas.xs < 19), RAMPS["shutter_red"][1])             # le pochoir
    emblem = np.hypot(canvas.xs + 0.5 - 11, canvas.ys + 0.5 - 30)
    canvas.paint(sack_body & (emblem < 2.6) & (emblem > 1.4), RAMPS["shutter_blue"][1])
    cuff, mouth = (np.abs(canvas.xs + 0.5 - 11) <= 10) & (canvas.ys >= 12) & (canvas.ys <= 16), ellipse(canvas, 11, 12, 9.5, 3)[0]
    canvas.paint(cuff, tone(canvas, 0.78 - 0.34 * (canvas.xs - 1) / 20 + weave - 0.25 * (canvas.ys == 16), ("straw", "oak"), 0.25), normal=FACADE_NORMAL, height=up)
    canvas.paint(mouth, to_ramp(0.15, RAMPS["oak"]))
    outline(canvas, sack_body | cuff | mouth)
    for cx, cy in ((6, 11), (11, 10), (16, 11), (8, 8), (14, 7.5), (11, 5)):
        potato = ball(canvas, cx + rng.uniform(-0.4, 0.4), cy, 2.9, 2.3, ("earth", "sand"), foot, 0.6, 0.05, ring=False)
        canvas.paint(potato & (noise_2d(canvas, 1, 1, int(cx * 7 + cy)) > 0.84), RAMPS["earth"][2])                                # les yeux
        outline(canvas, potato, SOFT)
    for cx, cy, red in ((17, 25, False), (22, 24, True), (27, 25, False), (19.5, 27.5, False), (25, 27.5, True), (29.5, 28, False)):
        names = ("ragged_robin", "pack_red") if red else ("ochre", "berry")
        onion = ball(canvas, cx, cy, 2.7, 2.5, names, foot, 0.5 if red else 0.2, -0.1 if red else 0.04, ring=False)
        canvas.paint(onion & (((canvas.xs - int(cx)) % 2) == 0) & (canvas.ys > cy - 1), tone(canvas, 0.3, names[:1]))
        tip = box(canvas, int(cx), int(cy - 4), int(cx), int(cy - 3))
        canvas.paint(tip, RAMPS["straw"][1])
        outline(canvas, onion | tip, SOFT)
    basket(canvas, 14, 31, 28, foot - 1, foot, 0.25)
    for cx, cy in ((3.5, 36), (8, 37)):
        ball(canvas, cx, cy, 2.6, 1.9, ("earth", "sand"), foot, 0.6)
    close(canvas, foot)


def cheese_shelf(canvas):
    """L'étagère du crémier, rayons bordés de dentelle : les meules (l'une entamée), les mimolettes (l'une coupée), les
    maroilles carrés et la motte de beurre ; en bas, le panier d'œufs et le pot de crème en grès bleu."""
    foot, across, up = begin(canvas)
    wood(canvas, box(canvas, 2, 4, 61, foot), 0.24 - 0.08 * across, 940, FACADE_NORMAL, up)
    for shelf_y in (21, 41, 59):
        wood(canvas, box(canvas, 2, shelf_y, 61, shelf_y + 2), 0.78 - 0.1 * across - 0.3 * (canvas.ys > shelf_y), 941 + shelf_y, UP, foot - shelf_y)
        lace = ((canvas.ys == shelf_y + 3) & ((canvas.xs % 4) != 3)) | ((canvas.ys == shelf_y + 4) & ((canvas.xs % 4) == 1))
        canvas.paint(lace & (canvas.xs > 2) & (canvas.xs < 61), to_ramp(0.95 - 0.25 * across, RAMPS["whitewash"]))
    for cx, half, names, cut in ((15, 12, ("wash_ochre", "ochre"), False), (46, 11, ("berry", "wash_ochre"), True)):     # les meules
        wheel, cap = cylinder(canvas, cx, 13, 17, half, names, foot, 0.35, lid=3.4)
        canvas.paint(wheel & ~cap & (canvas.ys == 15), tone(canvas, 0.35 - 0.2 * (canvas.xs > cx), names, 0.6))
        if cut:
            theta = np.arctan2((canvas.ys + 0.5 - 13) / 3.4, (canvas.xs + 0.5 - cx) / half)
            gap = (cap & (theta > 0.3) & (theta < 1.3)) | (wheel & ~cap & (canvas.xs + 0.5 > cx + half * np.cos(1.3)) & (canvas.xs + 0.5 < cx + half * np.cos(0.3)))
            canvas.paint(gap, tone(canvas, 0.9 - 0.3 * (canvas.xs > cx + 6) - 0.25 * (noise_2d(canvas, 1, 1, 943) > 0.78), ("buttercup",)))
        dot(canvas, cx - 4, 16, RAMPS["shutter_blue"][1])
        outline(canvas, wheel, SOFT)
    for cx, cy in ((9.5, 33.5), (23.5, 34)):                                                       # les mimolettes
        sphere = ball(canvas, cx, cy, 6.6, 6, ("berry", "ochre"), foot, 0.2, ring=False)
        canvas.paint(sphere & (noise_2d(canvas, 1.3, 1.3, int(cx)) > 0.7), tone(canvas, 0.32 + 0.1 * (canvas.xs < cx), ("ochre",)))
        outline(canvas, sphere, SOFT)
    half_ball = ball(canvas, 39, 34, 6.4, 6, ("berry", "ochre"), foot, 0.3, ring=False)
    canvas.paint(ellipse(canvas, 39.8, 34.8, 5, 4.9)[0], tone(canvas, 0.9 - 0.08 * (canvas.xs - 35) / 5 + 0.06 * (noise_2d(canvas, 1, 1, 944) - 0.5), ("berry", "buttercup"), 0.25))
    outline(canvas, half_ball, SOFT)
    knife = box(canvas, 48, 38, 58, 39) | box(canvas, 55, 37, 58, 40)
    canvas.paint(knife, np.where((canvas.xs < 55)[..., None], tone(canvas, 0.85 - 0.3 * (canvas.ys > 38), ("chalk_cool",)), tone(canvas, 0.5, ("oak",))), normal=UP, height=foot - 38)
    outline(canvas, knife, SOFT)
    for x0, top, cut in ((4, 50, False), (15, 50, True), (9, 42, False)):                          # les maroilles, croûte lavée quadrillée par la claie
        face, front = box(canvas, x0, top, x0 + 9, top + 3), box(canvas, x0, top + 4, x0 + 9, top + 9)
        grid = 0.12 * ((((canvas.xs - x0) % 3) == 2) | (((canvas.ys - top) % 3) == 2))
        canvas.paint(face, tone(canvas, 0.86 - 0.25 * (canvas.xs - x0) / 9 - grid, ("berry", "shell_orange"), 0.4), normal=UP, height=foot - top)
        canvas.paint(front, tone(canvas, 0.6 - 0.3 * (canvas.xs - x0) / 9 - grid, ("berry", "shell_orange"), 0.7), normal=FACADE_NORMAL, height=up)
        if cut:
            canvas.paint(box(canvas, x0 + 6, top + 1, x0 + 9, top + 9), tone(canvas, 0.92 - 0.12 * (canvas.ys > top + 3) - 0.1 * (canvas.xs > x0 + 7), ("whitewash", "buttercup"), 0.3))
        outline(canvas, face | front, SOFT)
    butter = ball(canvas, 38, 54, 8, 5.5, ("buttercup", "shell"), foot, 0.2, 0.2, ring=False)        # la motte de beurre, sa fleur imprimée, sa spatule
    canvas.paint(butter & (np.abs(np.hypot(canvas.xs + 0.5 - 37, (canvas.ys + 0.5 - 52) * 1.6) - 2.6) < 0.5), RAMPS["buttercup"][2])
    paddle = box(canvas, 42, 44, 43, 52) | box(canvas, 41, 44, 44, 46)
    wood(canvas, paddle, 0.75, 945, FACADE_NORMAL, up, False)
    outline(canvas, butter | paddle, SOFT)
    board, wrapped = box(canvas, 28, 56, 48, 58), box(canvas, 51, 49, 59, 58)
    wood(canvas, board, 0.7 - 0.3 * (canvas.ys > 56), 946, UP, foot - 56)
    canvas.paint(wrapped, tone(canvas, 0.92 - 0.25 * (canvas.xs - 51) / 8 - 0.15 * (canvas.ys > 51), ("whitewash",)), normal=FACADE_NORMAL, height=up)
    canvas.paint(wrapped & (canvas.ys >= 53) & (canvas.ys <= 55), tone(canvas, 0.6 - 0.2 * (canvas.xs > 55), ("shutter_blue",)))
    outline(canvas, board | wrapped, SOFT)
    rng = np.random.default_rng(947)                                                                 # le panier d'œufs
    for index in range(11):
        cx, cy = 7 + (index % 6) * 4 + 2 * (index > 5), 63 + 2.5 * (index > 5)
        ball(canvas, cx + rng.uniform(-0.3, 0.3), cy, 1.9, 2.4, ("shell", "chalk_warm") if index % 3 else ("sand", "shell"), foot, 0.5, 0.15)
    basket(canvas, 4, 30, 66, 72, foot, 0.2)
    crock, lid = cylinder(canvas, 44, 61, 70, 6.5, ("chalk_warm", "stone"), foot, 0.3, 0.05, lid=2)
    canvas.paint(crock & ~lid & ((canvas.ys == 64) | (canvas.ys == 66)), tone(canvas, 0.55 - 0.3 * (canvas.xs > 44), ("shutter_blue",)))
    canvas.paint(ellipse(canvas, 44, 61, 4.5, 1.3)[0], tone(canvas, 0.95, ("whitewash",)))
    outline(canvas, crock, SOFT)
    wood(canvas, box(canvas, 0, 73, 63, foot), 0.3 - 0.1 * across + 0.4 * (canvas.ys == 73), 948, FACADE_NORMAL, up)
    wood(canvas, box(canvas, 0, 0, 63, 4), 0.8 - 0.08 * canvas.ys - 0.12 * across, 949, FACADE_NORMAL, up)
    wood(canvas, box(canvas, 0, 5, 2, 72) | box(canvas, 61, 5, 63, 72), 0.55 - 0.25 * (canvas.xs > 32), 950, FACADE_NORMAL, up, False)
    close(canvas, foot)


def hams_hanging(canvas):
    """La perche aux salaisons, sur deux équerres de fer : deux jambons fumés dans leur filet, trois saucissons poudrés
    de fleur blanche, deux tresses d'ail aux têtes veinées de mauve."""
    foot, high = canvas.height_px, standing(canvas, canvas.height_px + 40)
    for bracket_x in (3, 58):
        canvas.paint(box(canvas, bracket_x, 0, bracket_x + 2, 6), to_ramp(0.55 - 0.3 * (canvas.xs > bracket_x), RAMPS["iron"]), normal=FACADE_NORMAL, height=high)
    pole, along, light, normal = tube(canvas, path((0, 4.5), (63, 4.5), count=64), 4)
    wood(canvas, pole, light - 0.05, 955, normal, high)
    outline(canvas, pole)
    for x, count in ((8, 7), (57, 6)):                                                               # les tresses d'ail
        canvas.paint(box(canvas, x, 5, x, 8), RAMPS["straw"][2])
        for index in range(count):
            cx, cy = x + 0.5 + (1.6 if index % 2 else -1.6), 10 + index * 3.4
            head = ball(canvas, cx, cy, 2.6, 2.3, ("linen", "clover_flower"), foot, 0.3, 0.1, ring=False)
            canvas.paint(head & (((canvas.xs - int(cx)) % 2) == 1) & (canvas.ys > cy - 1), RAMPS["thrift"][0])
            outline(canvas, head, SOFT)
        canvas.paint(box(canvas, x - 1, 9 + count * 3.4, x + 2, 12 + count * 3.4) & (((canvas.xs + canvas.ys) % 2) == 0), RAMPS["straw"][3])
    for cx, names, seed in ((19.5, ("earth_red", "shell_orange"), 956), (45.5, ("ochre", "earth_red"), 957)):            # les jambons
        canvas.paint(box(canvas, int(cx), 5, int(cx), 8), RAMPS["linen"][2])
        shank, along, light, normal = tube(canvas, path((cx, 10), (cx, 22)), 4, 11)
        canvas.paint(shank, tone(canvas, light, names, 0.4), normal=normal, height=high)
        ham = shank | ball(canvas, cx, 28, 7.5, 8.5, names, foot, 0.4, ring=False)
        canvas.paint(ham & (fbm(canvas, 4, 4, seed) > 0.6), tone(canvas, 0.3 + 0.2 * (canvas.xs < cx), names, 0.9))
        net = ham & ((((canvas.xs + canvas.ys) % 7) == 0) | (((canvas.xs - canvas.ys) % 7) == 0)) & (canvas.ys > 13)
        canvas.paint(net, tone(canvas, 0.82 - 0.25 * (canvas.xs - cx) / 7 - 0.2 * (canvas.ys - 28) / 9, names, 0.1))
        knuckle = ellipse(canvas, cx, 9.5, 2.3, 1.5)[0]
        canvas.paint(knuckle, tone(canvas, 0.95 - 0.3 * (canvas.xs > cx), ("whitewash",)))
        outline(canvas, ham | knuckle, SOFT)
    for x, length in ((29, 22), (33, 27), (37, 20)):                                                 # les saucissons
        canvas.paint(box(canvas, x, 5, x, 7), RAMPS["linen"][2])
        stick, along, light, normal = tube(canvas, path((x + 0.5, 9), (x + 0.5 + (x % 3 - 1) * 0.8, 8 + length), (x % 2) * 0.8), 4, 3.6)
        canvas.paint(stick, tone(canvas, light - 0.05, ("pack_red", "felt"), 0.3), normal=normal, height=high)
        canvas.paint(stick & (noise_2d(canvas, 2, 2, x) > 0.66), tone(canvas, light + 0.15, ("linen",)))                       # la fleur
        canvas.paint(stick & (((canvas.ys - 9) % 8) == 0), RAMPS["linen"][4])
        outline(canvas, stick, SOFT)
    close(canvas, foot, warmth=0.05, coolness=0.06)


# ---------------------------------------------------------------- la boulangerie
def bread_shelves(canvas):
    """Le casier à pains derrière la boutique : en haut les brioches à tête dorées à l'œuf, au milieu les boules de
    campagne et le bâtard ; en bas, les baguettes debout dans leurs paniers ; l'épi de blé doré au fronton."""
    foot, across, up = begin(canvas)
    wood(canvas, box(canvas, 2, 6, 61, foot), 0.26 - 0.08 * across, 960, FACADE_NORMAL, up)
    wood(canvas, box(canvas, 0, 0, 63, 5), 0.8 - 0.08 * canvas.ys - 0.12 * across, 961, FACADE_NORMAL, up)
    ear = box(canvas, 31, 0, 32, 4) | ((np.abs(canvas.xs - 31.5) < 3) & (canvas.ys <= 3) & ((canvas.xs + canvas.ys) % 2 == 0))
    canvas.paint(ear, tone(canvas, 0.8 - 0.3 * (canvas.xs > 31), ("trefoil",)))
    for shelf_y in (23, 43):
        wood(canvas, box(canvas, 2, shelf_y, 61, shelf_y + 2), 0.78 - 0.1 * across - 0.3 * (canvas.ys > shelf_y), 962 + shelf_y, UP, foot - shelf_y)
    for x in (8, 19, 30, 41, 52):                                                                    # les brioches : le corps à côtes, la tête
        body = ball(canvas, x, 19.4, 5, 3.8, CRUST, foot, 0.2, 0.1, ring=False)
        canvas.paint(body & (((canvas.xs - x) % 3) == 1) & (canvas.ys > 18), tone(canvas, 0.4 - 0.1 * (canvas.xs > x), CRUST, 0.4))
        head = ball(canvas, x - 0.3, 14.8, 2.6, 2.3, CRUST, foot, 0.15, 0.15, ring=False)
        outline(canvas, body | head, SOFT)
    for cx, cy, rx, ry, slashes in ((10, 36.5, 7.2, 5.6, 0), (25.5, 37, 7, 5.4, 0), (47, 38.5, 11, 4.4, 3)):    # deux boules, un bâtard
        loaf(canvas, cx, cy, rx, ry, foot, slashes)
    rng = np.random.default_rng(963)
    for x0, x1, top in ((4, 29, 45), (33, 59, 47)):                                                 # les baguettes debout dans leurs paniers
        for x in np.linspace(x0 + 3.5, x1 - 3.5, 5):
            stick, along, light, normal = tube(canvas, path((x, foot - 7), (x + rng.uniform(-2.5, 2.5), top + rng.integers(0, 5))), 3.4, 3)
            grigne = ((np.floor(along * 26) % 4) == 0) & (light > 0.4)
            canvas.paint(stick, tone(canvas, light + 0.02 + 0.22 * grigne, CRUST, 0.55 - 0.4 * grigne), normal=normal, height=up)
            outline(canvas, stick, SOFT)
        basket(canvas, x0, x1, foot - 15, foot - 4, foot, 0.15)
    wood(canvas, box(canvas, 0, foot - 3, 63, foot) | box(canvas, 0, 6, 2, foot) | box(canvas, 61, 6, 63, foot), 0.5 - 0.25 * (canvas.xs > 32), 965, FACADE_NORMAL, up, False)
    close(canvas, foot)


def croissant(canvas, cx, cy, foot, size=1.0):
    """Un croissant en croissant de lune : cinq rouleaux de pâte feuilletée, les bouts d'abord, le ventre par-dessus."""
    mask = np.zeros(canvas.xs.shape, bool)
    for roll in (-2, 2, -1, 1, 0):
        mask |= ball(canvas, cx + roll * 2.2 * size, cy + 0.45 * roll * roll * size, (3 - 0.5 * abs(roll)) * size, (2.5 - 0.35 * abs(roll)) * size, ("berry", "shell_orange"),
                     foot, 0.55 + 0.1 * abs(roll), 0.04, shine=roll == 0, ring=False)
    outline(canvas, mask, SOFT)


def tart(canvas, cx, cy, rx, ry, foot, filling, seed):
    """Une tarte de trois quarts : le flanc, le bord doré, la garniture (sucre roux, flan brûlé, fruits rouges)."""
    side = (box(canvas, cx - rx, cy, cx + rx, cy + 2) & (np.abs(canvas.xs + 0.5 - cx) <= rx)) | ellipse(canvas, cx, cy + 2, rx, ry)[0]
    flank = ("buttercup", "berry") if filling == "flan" else CRUST
    canvas.paint(side, tone(canvas, 0.68 - 0.3 * (canvas.xs - cx) / rx - 0.1 * (canvas.ys > cy + 2), flank, 0.3), normal=FACADE_NORMAL, height=standing(canvas, foot))
    rim, rim_x, rim_y = ellipse(canvas, cx, cy, rx, ry)
    canvas.paint(rim, tone(canvas, 0.85 - 0.2 * rim_x, CRUST, 0.2), normal=UP, height=foot - cy)
    inner, inner_x, inner_y = ellipse(canvas, cx, cy, rx - 1.6, ry - 0.8)
    names = {"sugar": ("wash_ochre", "shell_orange"), "flan": ("ochre", "earth_red"), "fruit": ("geranium", "shutter_red")}[filling]
    grain = noise_2d(canvas, 1, 1, seed)
    canvas.paint(inner, tone(canvas, 0.62 - 0.2 * inner_x + 0.3 * (grain - 0.5), names, 0.4))
    canvas.paint(inner & (grain > 0.8), tone(canvas, 0.95, ("buttercup",) if filling != "fruit" else ("thrift",)))
    outline(canvas, side | rim, SOFT)


def bakery_counter(canvas):
    """Le comptoir du boulanger : une vitrine de verre à montants de laiton où sont rangés les tartes au sucre, le
    flan, la tartelette aux fruits rouges et les croissants ; à côté, la corbeille de croissants ; façade crème."""
    foot, across, up = begin(canvas)
    wood(canvas, box(canvas, 1, 43, 94, foot), 0.5 - 0.15 * across, 970, FACADE_NORMAL, up)
    painted_panels(canvas, 3, 92, 46, foot - 6, 4, ("chalk_warm", "beach_pale"), foot, 971, "shell_orange")
    wood(canvas, box(canvas, 1, foot - 4, 94, foot), 0.24 - 0.1 * across + 0.4 * (canvas.ys == foot - 4), 972, FACADE_NORMAL, up)
    wood(canvas, box(canvas, 0, 35, 95, 42), 0.8 - 0.15 * across - 0.35 * (canvas.ys > 40), 973, UP, foot - 35)
    canvas.paint(box(canvas, 4, 9, 61, 39), tone(canvas, 0.22 + 0.12 * (canvas.ys > 26) + 0.05 * (noise_2d(canvas, 4, 4, 974) - 0.5), ("oak",)))
    canvas.paint(box(canvas, 4, 26, 61, 27), tone(canvas, 0.85 - 0.3 * (canvas.ys > 26), ("glass",)))       # la tablette de verre
    for cx, cy, rx, ry, filling, seed in ((12, 21, 7, 2.6, "sugar", 975), (28, 21, 7, 2.6, "sugar", 976), (47, 20, 9, 3, "flan", 977)):
        tart(canvas, cx, cy, rx, ry, foot, filling, seed)
    for cx in (10, 21, 32, 43):
        croissant(canvas, cx, 34 + (cx % 2), foot, 0.9)
    tart(canvas, 55, 34, 4, 1.6, foot, "fruit", 978)
    glass = box(canvas, 5, 10, 60, 39)
    canvas.rgba[glass, :3] = np.round(canvas.rgba[glass, :3] * 0.9 + np.array(RAMPS["glass"][4], float) * 0.1).astype(np.uint8)
    canvas.paint(glass & ((((canvas.xs + canvas.ys) % 31) == 0) | (canvas.ys == 17)) & (canvas.xs > 8), RAMPS["glass"][-1])     # les reflets
    frame = box(canvas, 3, 8, 62, 9) | box(canvas, 3, 16, 62, 16) | box(canvas, 3, 40, 62, 41) | box(canvas, 3, 8, 4, 41) | box(canvas, 61, 8, 62, 41)
    canvas.paint(frame, tone(canvas, 0.85 - 0.4 * (canvas.xs > 60) - 0.25 * (canvas.ys > 39), BRASS, 0.3), normal=FACADE_NORMAL, height=up)
    outline(canvas, frame | glass, SOFT)
    for cx, cy in ((72.5, 27), (84.5, 27.5), (78.5, 24)):
        croissant(canvas, cx, cy, foot, 1.25)
    basket(canvas, 66, 91, 30, 40, foot, 0.25)
    close(canvas, foot)


def furniture(name, cells_w, cells_h, draw, lamp=None):
    """Un meuble posé sur sa rangée : son pied à 0,06 case du bas de l'image (pieces/interior_furniture.py)."""
    return Piece(name, cells_w, cells_h, 0, cells_h - 0.06, False, draw, lamp=lamp)


PIECES = [
    furniture("grocer_counter", 4, 2.25, grocer_counter), furniture("fruit_stand", 2, 1.75, fruit_stand),
    furniture("vegetable_crates", 2, 1.5, vegetable_crates), furniture("potato_sacks", 1, 1.25, potato_sacks),
    furniture("cheese_shelf", 2, 2.5, cheese_shelf), wall_hung("hams_hanging", 2, 1.25, 0.6, hams_hanging),
    furniture("bread_shelves", 2, 2.5, bread_shelves), furniture("bakery_counter", 3, 2, bakery_counter),
]
