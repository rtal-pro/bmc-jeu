"""Les plantes de l'eau et du bord du marais audomarois (lot 4, tâche 17 ; cahier, « La faune et la flore ») :
douze des vingt végétaux, du large vers la berge. Faits de botanique : projet-l/recherche/2026-12-17-vegetaux-faune-
marais-audomarois.md (formes, couleurs de juin, hauteurs : une case vaut un mètre).

- Sur l'eau, à plat (une tuile posée sur l'eau, tuileSur) : le nénuphar blanc (grande fleur en étoile au cœur jaune),
  le nénuphar jaune (feuilles plus grandes, petite fleur en coupe), la morène (des rosettes de petites feuilles).
- Sur l'eau, debout : la sagittaire (feuilles en fer de flèche, fleurs blanches tachées de pourpre), le butome (un
  parasol de fleurs roses sur une tige nue).
- Au bord, qui bloquent : le roseau (des touffes de deux mètres, plumeaux violacés), la massette (le cigare brun),
  l'iris des marais (éventail d'épées et fleurs jaune éclatant), le rubanier (feuilles en V et boules hérissées), la
  laîche paniculée (le touradon : une motte d'où jaillit une fontaine de feuilles sombres).
- Au bord, qui se traverse : le jonc épars (une brosse de tiges lisses, fleurs brunes sur le côté).

Toutes les fleurs de juin sont ouvertes ensemble (cahier). Lumière du nord-ouest : ce qui penche à gauche est plus
clair. Les feuilles larges ont un cerne ; les brins n'en ont pas (comme les herbes de la côte, opal_plants.py).
"""
import numpy as np
from kit.canvas import CELL, outline, to_ramp, to_ramps
from kit.charter import RAMPS
from kit.strokes import bezier, contact_shadow, segment, dome_normal, ellipse, stroke
from pieces import Piece
from pieces.opal_plants import blade, blade_normal, standing

FENS = [RAMPS["fen_cool"], RAMPS["fen"], RAMPS["fen_warm"]]
UP = np.array([0.0, 0.0, 1.0])


# ---------------------------------------------------------------- sur l'eau, à plat (32 × 32 points)

def lily_pad(canvas, x, y, radius, notch, hue, curl=0.0, squash=0.62):
    """Une feuille de nénuphar vue de trois quarts : un disque aplati fendu d'une encoche (le cœur) dirigée vers
    `notch` (radians), ses nervures claires en rayons, son bord éclairé au nord-ouest. `curl` relève le bord sud-est,
    qui montre alors le dessous rouge de la feuille."""
    pad, across, down = ellipse(canvas, x, y, radius, radius * squash)
    angle = np.arctan2(down, across)
    gap = np.abs(np.angle(np.exp(1j * (angle - notch)))) < 0.16 + 0.1 * (np.hypot(across, down) > 0.3)
    pad &= ~gap
    ring = np.hypot(across, down)
    veins = (np.abs(np.angle(np.exp(1j * angle * 6))) < 0.22) & (ring > 0.25) & (ring < 0.85)
    light = 0.42 + 0.22 * (-across - down) / 2 + 0.08 * veins - 0.12 * (ring > 0.9)
    canvas.paint(pad, to_ramps(light, FENS, np.full(pad.shape, hue), steps=4), normal=UP, height=1)
    if curl > 0:
        lip = pad & (ring > 1 - curl) & (across + down > 0.4)
        canvas.paint(lip, to_ramp(0.35 + 0.3 * ring, RAMPS["earth_red"]), normal=np.array([0.3, 0.5, 0.8]), height=2)
    outline(canvas, pad)
    return pad


def star_flower(canvas, x, y, radius, petals_ramp, heart_ramp, rows=2):
    """La fleur du nénuphar blanc : deux couronnes de pétales pointus, les plus courts devant, un cœur d'étamines."""
    for row in range(rows):
        count, length = (12, radius) if row == 0 else (8, radius * 0.68)
        for index in range(count):
            angle = (index + 0.5 * row) * 2 * np.pi / count
            tip_x, tip_y = x + np.cos(angle) * length, y + np.sin(angle) * length * 0.62 - row * 1.2
            petal, _ = stroke(canvas, bezier((x, y - row), ((x + tip_x) / 2, (y + tip_y) / 2 - 0.6), (tip_x, tip_y)), 2.6, 0.8)
            lit = 0.62 + 0.2 * (-np.cos(angle) - np.sin(angle)) / 2 + 0.18 * row
            canvas.paint(petal, to_ramp(np.full(petal.shape, lit), petals_ramp), normal=UP, height=3 + row)
    heart, major, minor = ellipse(canvas, x, y - rows, radius * 0.28, radius * 0.2)
    canvas.paint(heart, to_ramp(0.55 - 0.3 * (major + minor) / 2, heart_ramp), normal=dome_normal(major, minor), height=5)


def white_lily(seed, flower):
    """Le nénuphar blanc : quatre ou cinq feuilles rondes, une fleur blanche ouverte (a) ou un bouton (b)."""
    def draw(canvas):
        rng = np.random.default_rng(seed)
        spots = [(9, 10, 6.5), (23, 9, 5.5), (19, 22, 7.5), (7, 24, 5.0), (27, 25, 4.2)][: 4 + (not flower)]
        for x, y, radius in spots:
            lily_pad(canvas, x + rng.uniform(-1, 1), y + rng.uniform(-1, 1), radius, rng.uniform(0, 2 * np.pi),
                     rng.uniform(0, 1), curl=0.25 * (rng.random() < 0.4))
        if flower:
            contact_shadow(canvas, ellipse(canvas, 17, 17, 6, 2.6)[0], alpha=120)
            star_flower(canvas, 15.5, 15, 6.5, RAMPS["chalk_cool"][2:], RAMPS["buttercup"])
        else:
            bud, major, minor = ellipse(canvas, 15, 13, 2.6, 4.0, angle=0.25)
            canvas.paint(bud, to_ramp(0.5 - 0.35 * major + 0.25 * (minor < -0.3), RAMPS["chalk_cool"][2:]),
                         normal=dome_normal(major, minor), height=4)
            sepal = bud & (minor > 0.35)
            canvas.paint(sepal, to_ramp(0.45 - 0.3 * major, RAMPS["fen"]))
            outline(canvas, bud)
    return draw


def yellow_lily(seed, flower):
    """Le nénuphar jaune : de grandes feuilles ovales, une petite fleur jaune en coupe dressée (a)."""
    def draw(canvas):
        rng = np.random.default_rng(seed)
        for x, y, radius in [(10, 11, 8.5), (24, 18, 7.5), (11, 25, 6.5)][: 2 + (not flower)] + [(26, 7, 4.5)]:
            lily_pad(canvas, x + rng.uniform(-1, 1), y + rng.uniform(-1, 1), radius, rng.uniform(0, 2 * np.pi),
                     0.55 + rng.uniform(0, 0.45), curl=0.3 * (rng.random() < 0.5), squash=0.58)
        if flower:
            stalk, _ = stroke(canvas, bezier((15, 24), (14, 21), (15, 18)), 1.6)
            canvas.paint(stalk, RAMPS["fen_warm"][3], normal=UP, height=3)
            contact_shadow(canvas, ellipse(canvas, 17, 24, 4, 1.6)[0], alpha=120)
            cup, major, minor = ellipse(canvas, 15, 16, 3.6, 3.0)
            canvas.paint(cup, to_ramp(0.45 - 0.3 * (major + minor) / 2 + 0.25 * (minor < -0.4), RAMPS["buttercup"]),
                         normal=dome_normal(major, minor), height=6)
            mouth = ellipse(canvas, 15, 14.6, 2.0, 1.1)[0]
            canvas.paint(mouth, RAMPS["buttercup"][1])
            outline(canvas, cup)
    return draw


def frogbit(seed):
    """La morène : des rosettes de petites feuilles rondes serrées, quelques fleurs blanches à trois pétales."""
    def draw(canvas):
        rng = np.random.default_rng(seed)
        for _ in range(4):
            centre_x, centre_y = rng.uniform(7, 25), rng.uniform(7, 25)
            for _ in range(int(rng.integers(3, 6))):
                angle = rng.uniform(0, 2 * np.pi)
                distance = rng.uniform(1.5, 4.5)
                lily_pad(canvas, centre_x + np.cos(angle) * distance, centre_y + np.sin(angle) * distance * 0.6,
                         rng.uniform(2.4, 3.4), rng.uniform(0, 2 * np.pi), rng.uniform(0.2, 1))
        for _ in range(2):
            x, y = rng.uniform(8, 24), rng.uniform(8, 22)
            for petal in range(3):
                angle = petal * 2 * np.pi / 3 - np.pi / 2
                leaf, major, minor = ellipse(canvas, x + np.cos(angle) * 1.4, y + np.sin(angle) * 1.0, 1.6, 1.2, angle=angle)
                canvas.paint(leaf, to_ramp(0.75 - 0.15 * major, RAMPS["chalk_cool"][2:]), normal=UP, height=3)
            canvas.paint(ellipse(canvas, x, y, 0.8, 0.8)[0], RAMPS["buttercup"][4])
    return draw


# ---------------------------------------------------------------- debout, dans l'eau peu profonde ou sur la berge

def leaf_blade(canvas, foot_x, foot_y, lean, height, bend, width, value, hue, ramps=None):
    """Une feuille en ruban, comme un brin (opal_plants.blade), d'un pied posé à foot_y."""
    return blade(canvas, foot_x, lean, height, bend, width, value, hue, ramps or FENS, foot=foot_y)


def side_normal(side):
    """La normale d'une feuille dont chaque moitié penche de son côté (side : -1 à gauche, 1 à droite, par point)."""
    normal = np.stack([-0.6 * side, np.full(side.shape, 0.35), np.full(side.shape, 0.75)], -1)
    return normal / np.linalg.norm(normal, axis=-1, keepdims=True)


def arrow_leaf(canvas, x, y, size, lean, value):
    """Une feuille de sagittaire en fer de flèche : la pointe en haut, deux oreilles en bas."""
    tip = (x + lean, y - size)
    body, along = stroke(canvas, bezier((x, y), (x + lean * 0.5, y - size * 0.5), tip), size * 0.55, 0.6)
    ears = stroke(canvas, bezier((x - size * 0.45, y + size * 0.35), (x - size * 0.1, y - size * 0.05), (x, y - size * 0.1)), 1.8, 1.0)[0]
    ears |= stroke(canvas, bezier((x + size * 0.45, y + size * 0.35), (x + size * 0.1, y - size * 0.05), (x, y - size * 0.1)), 1.8, 1.0)[0]
    leaf = body | ears
    side = np.sign(canvas.xs + 0.5 - x - lean * 0.5)
    canvas.paint(leaf, to_ramps(value + 0.35 * along - 0.12 * side, FENS, np.full(leaf.shape, 0.4), steps=3),
                 normal=side_normal(side), height=standing(canvas, y + size))
    return leaf


def arrowhead(seed):
    """La sagittaire : des feuilles en fer de flèche sur leurs tiges, une hampe de fleurs blanches à cœur pourpre."""
    def draw(canvas):
        rng = np.random.default_rng(seed)
        foot = canvas.rgba.shape[0] - 3
        leaves = np.zeros(canvas.rgba.shape[:2], bool)
        for index in range(5):
            x = 16 + rng.uniform(-8, 8)
            top = foot - rng.uniform(14, 26)
            stem, _ = stroke(canvas, bezier((16 + rng.uniform(-2, 2), foot), (x, (foot + top) / 2 + 4), (x, top + 2)), 1.2)
            canvas.paint(stem, RAMPS["fen"][3 + index % 2], normal=UP, height=standing(canvas, foot))
            leaves |= arrow_leaf(canvas, x, top + 3, rng.uniform(6, 8.5), rng.uniform(-2, 2), 0.25 + 0.05 * index)
        outline(canvas, leaves)
        stalk, _ = stroke(canvas, bezier((17, foot), (18, foot - 18), (19, foot - 33)), 1.2)
        canvas.paint(stalk, RAMPS["fen"][4], normal=UP, height=standing(canvas, foot))
        for height_up, side in ((33, 1), (28, -1), (23, 1)):
            x, y = 19 + side * 3, foot - height_up
            for petal in range(3):
                angle = petal * 2 * np.pi / 3 - np.pi / 2
                leaf, major, _ = ellipse(canvas, x + np.cos(angle) * 1.5, y + np.sin(angle) * 1.3, 1.7, 1.3, angle=angle)
                canvas.paint(leaf, to_ramp(0.8 - 0.2 * major, RAMPS["chalk_cool"][2:]), normal=UP, height=foot - y)
            canvas.paint(ellipse(canvas, x, y, 0.9, 0.9)[0], RAMPS["ragged_robin"][1])
        contact_shadow(canvas, ellipse(canvas, 16, foot, 9, 2)[0], alpha=70)
    return draw


def flowering_rush(seed):
    """Le butome en ombelle : des feuilles fines à trois angles vrillées au bout, deux tiges nues coiffées d'un
    parasol de fleurs roses."""
    def draw(canvas):
        rng = np.random.default_rng(seed)
        foot = canvas.rgba.shape[0] - 3
        for layer in range(3):
            for _ in range(5):
                leaf_blade(canvas, 16 + rng.uniform(-4, 4), foot, rng.uniform(-9, 9), rng.uniform(22, 36) - 4 * layer,
                           rng.uniform(-4, 4), rng.uniform(1.4, 2.0), 0.05 + 0.1 * layer, rng.uniform(0, 1))
        for umbel_x, umbel_y in ((12, foot - 44), (21, foot - 38)):
            stem, _ = stroke(canvas, bezier((16, foot), ((16 + umbel_x) / 2, foot - 20), (umbel_x, umbel_y)), 1.3)
            canvas.paint(stem, RAMPS["fen_cool"][4], normal=UP, height=standing(canvas, foot))
            for index in range(9):
                angle = -np.pi / 2 + (index - 4) * 0.36
                reach = rng.uniform(3.5, 5.5)
                x, y = umbel_x + np.cos(angle) * reach, umbel_y + np.sin(angle) * reach * 0.8 + 1.5
                ray, _ = stroke(canvas, segment((umbel_x, umbel_y), (x, y)), 0.8)
                canvas.paint(ray, RAMPS["fen_warm"][4])
                bloom, major, minor = ellipse(canvas, x, y, 1.8, 1.5)
                canvas.paint(bloom, to_ramp(0.55 - 0.3 * (major + minor) / 2, RAMPS["thrift"]), normal=dome_normal(major, minor),
                             height=foot - y)
                canvas.paint(bloom & (np.hypot(major, minor) < 0.35), RAMPS["ragged_robin"][0])
        contact_shadow(canvas, ellipse(canvas, 16, foot, 7, 1.8)[0], alpha=70)
    return draw


def bulrush(seed):
    """La massette : de larges feuilles glauques et raides qui dépassent les hampes, trois cigares bruns, l'épi mâle
    étroit juste au-dessus."""
    def draw(canvas):
        rng = np.random.default_rng(seed)
        foot = canvas.rgba.shape[0] - 3
        glaucous = [RAMPS["marram"], RAMPS["fen_cool"], RAMPS["fen"]]
        for layer in range(2):
            for _ in range(6):
                leaf_blade(canvas, 16 + rng.uniform(-5, 5), foot, rng.uniform(-10, 10), rng.uniform(38, 56) - 6 * layer,
                           rng.uniform(-3, 3), rng.uniform(2.6, 3.4), 0.02 + 0.12 * layer, rng.uniform(0, 1), glaucous)
        for index, (x, top) in enumerate(((11, 46), (18, 52), (23, 41))):
            stem, _ = stroke(canvas, bezier((16, foot), (x, foot - top / 2), (x, foot - top + 10)), 1.4)
            canvas.paint(stem, RAMPS["fen"][3], normal=UP, height=standing(canvas, foot))
            cigar, major, minor = ellipse(canvas, x, foot - top + 5, 2.6, 6.5)
            canvas.paint(cigar, to_ramp(0.45 - 0.35 * major + 0.1 * (minor < -0.5) - 0.15 * (minor > 0.6), RAMPS["mud"][1:]),
                         normal=dome_normal(major, minor * 0.3), height=top - 5)
            spike, _ = stroke(canvas, segment((x, foot - top - 1), (x, foot - top - 6)), 1.2, 0.6)
            canvas.paint(spike, RAMPS["straw"][1 + index % 2])
            outline(canvas, cigar)
        for _ in range(4):                                          # devant : trois feuilles plus claires
            leaf_blade(canvas, 16 + rng.uniform(-4, 4), foot, rng.uniform(-9, 9), rng.uniform(26, 40), rng.uniform(-3, 3),
                       rng.uniform(2.6, 3.2), 0.24, rng.uniform(0, 1), glaucous)
        contact_shadow(canvas, ellipse(canvas, 16, foot, 9, 2.2)[0], alpha=80)
    return draw


def iris(seed, flowers):
    """L'iris des marais : un éventail de feuilles en épée, glauques, et des fleurs jaune éclatant (trois sépales
    qui retombent, veinés de brun, et trois pétales dressés)."""
    def draw(canvas):
        rng = np.random.default_rng(seed)
        foot = canvas.rgba.shape[0] - 3
        swords = [RAMPS["fen_cool"], RAMPS["marram"], RAMPS["fen"]]
        for layer in range(3):
            for index in range(5):
                lean = (index - 2) * 4 + rng.uniform(-1.5, 1.5)
                leaf_blade(canvas, 16 + (index - 2) * 1.2, foot, lean, rng.uniform(28, 40) - 5 * layer, lean * 0.1,
                           rng.uniform(2.8, 3.4), 0.04 + 0.12 * layer, rng.uniform(0, 1), swords)
        for x, y in flowers:
            stem, _ = stroke(canvas, bezier((16, foot), (x, (foot + y) / 2), (x, y + 2)), 1.2)
            canvas.paint(stem, RAMPS["fen"][4], normal=UP, height=standing(canvas, foot))
            for side in (-1, 1):                                    # les sépales qui retombent
                fall, major, minor = ellipse(canvas, x + side * 2.4, y + 1.6, 2.6, 1.7, angle=side * 0.7)
                canvas.paint(fall, to_ramp(0.62 - 0.25 * major * side + 0.1 * (minor < 0), RAMPS["buttercup"]), normal=UP, height=foot - y)
                canvas.paint(fall & (np.abs(minor) < 0.25) & (np.abs(major) < 0.5), RAMPS["oak"][1])   # les veines brunes
            front, major, minor = ellipse(canvas, x, y + 2.4, 1.6, 2.0)
            canvas.paint(front, to_ramp(0.75 - 0.3 * minor, RAMPS["buttercup"]), normal=UP, height=foot - y)
            standard, major, minor = ellipse(canvas, x, y - 1.6, 1.3, 2.2)
            canvas.paint(standard, to_ramp(0.55 - 0.25 * major, RAMPS["buttercup"]), normal=UP, height=foot - y + 2)
        contact_shadow(canvas, ellipse(canvas, 16, foot, 8, 2)[0], alpha=80)
    return draw


def bur_reed(seed):
    """Le rubanier dressé : des feuilles carénées en V sur deux rangs, une tige en zigzag portant des boules
    hérissées, les vertes (femelles) en bas, les petites pâles (mâles) en haut."""
    def draw(canvas):
        rng = np.random.default_rng(seed)
        foot = canvas.rgba.shape[0] - 3
        for layer in range(3):
            for side in (-1, 1):
                for _ in range(3):
                    leaf_blade(canvas, 16 + side * rng.uniform(0, 3), foot, side * rng.uniform(3, 11), rng.uniform(24, 38) - 4 * layer,
                               -side * rng.uniform(0, 3), rng.uniform(2.4, 3.0), 0.06 + 0.11 * layer, rng.uniform(0.3, 1))
        points = [(15, foot - 8), (18, foot - 18), (14, foot - 27), (17, foot - 36), (15, foot - 42)]
        for start, end in zip(points, points[1:]):
            stem, _ = stroke(canvas, segment(start, end), 1.2)
            canvas.paint(stem, RAMPS["fen"][4], normal=UP, height=standing(canvas, foot))
        for index, (x, y) in enumerate(points[1:]):
            male = index >= 2
            side = 1 if index % 2 else -1
            ball_x = x + side * 3.5
            pedicel, _ = stroke(canvas, segment((x, y), (ball_x, y + 1)), 1.0)
            canvas.paint(pedicel, RAMPS["fen"][4])
            radius = 2.0 if male else 3.2
            ball, major, minor = ellipse(canvas, ball_x, y + 1, radius, radius)
            ramp = RAMPS["straw"] if male else RAMPS["fen_warm"]
            canvas.paint(ball, to_ramp(0.55 - 0.35 * (major + minor) / 2, ramp), normal=dome_normal(major, minor), height=foot - y)
            burrs = ball & (np.hypot(major, minor) > 0.55) & (np.mod(canvas.xs * 2 + canvas.ys * 3, 5) == 0)
            canvas.paint(burrs, ramp[-1])                           # les pointes hérissées
            outline(canvas, ball)
        contact_shadow(canvas, ellipse(canvas, 16, foot, 8, 2)[0], alpha=80)
    return draw


def arch_leaf(canvas, x, y, reach, rise, width, value, hue, ramps):
    """Une feuille qui jaillit puis retombe : de (x, y) elle monte de `rise` et retombe à `reach` points de côté."""
    end = (x + reach, y - rise * 0.2)
    mask, along = stroke(canvas, bezier((x, y), (x + reach * 0.35, y - rise * 1.6), end), width, 0.5)
    canvas.paint(mask, to_ramps(value + 0.45 * (1 - np.abs(along - 0.45) * 2), ramps, np.full(mask.shape, hue), steps=3),
                 normal=blade_normal(-np.sign(reach)), height=np.clip(y - canvas.ys + rise * 0.5, 0, 255))
    return mask


def tussock(seed):
    """La laîche paniculée : un touradon, motte sombre haute comme un tabouret, presque cachée par la fontaine de
    feuilles vert foncé qui en jaillit et retombe jusqu'à l'eau, et quelques panicules brunes dressées."""
    def draw(canvas):
        rng = np.random.default_rng(seed)
        foot = canvas.rgba.shape[0] - 3
        contact_shadow(canvas, ellipse(canvas, 16, foot, 12, 2.6)[0], alpha=100)
        mound, major, minor = ellipse(canvas, 16, foot - 4, 9, 4.5)
        mound &= canvas.ys + 0.5 <= foot
        canvas.paint(mound, to_ramp(0.3 - 0.25 * (major + minor) / 2 + 0.08 * (np.mod(canvas.xs * 3 + canvas.ys, 5) == 0),
                                    RAMPS["fen_earth"][:5]), normal=dome_normal(major, minor), height=standing(canvas, foot))
        dark = [RAMPS["rush"], RAMPS["fen_cool"], RAMPS["fen"]]
        for layer in range(3):                                      # derrière → devant, les plus courtes devant
            for _ in range(9):
                reach = rng.uniform(-15, 15)
                arch_leaf(canvas, 16 + reach * 0.15, foot - 7 + layer, reach, rng.uniform(10, 17) - 2 * layer,
                          rng.uniform(1.6, 2.2), 0.02 + 0.1 * layer, rng.uniform(0, 0.8), dark)
        for x, lean in ((12, -3), (19, 3), (16, 0)):
            panicle, _ = stroke(canvas, bezier((x, foot - 12), (x + lean * 0.5, foot - 22), (x + lean, foot - 28)), 1.8, 0.9)
            canvas.paint(panicle, to_ramp(0.35 + 0.3 * (np.mod(canvas.ys, 2) == 0), RAMPS["wrack_brown"]))
    return draw


# ---------------------------------------------------------------- en touffes (six par case, src/rendu/pose.js)

REED_FOOT = 2 * CELL - 1.3            # la ligne de pied des touffes de roseau (ancre 1,96 de leurs deux cases)
RUSH_FOOT = 30.5                      # celle du jonc, comme les herbes de la côte (ancre 0,96 d'une case)


def reed(seed, plumes):
    """Une touffe de roseau commun, haute de deux cases : des tiges raides, des feuilles glauques étagées en biais,
    et (variante a) les plumeaux soyeux violacés qui penchent ; la b, plus jeune, est verte jusqu'en haut."""
    def draw(canvas):
        rng = np.random.default_rng(seed)
        greens = [RAMPS["marram"], RAMPS["fen_cool"], RAMPS["fen_warm"]]
        contact_shadow(canvas, ellipse(canvas, 16, REED_FOOT, 9, 2)[0])
        tops = []
        for layer in range(3):
            for _ in range(5):
                x = 16 + rng.uniform(-7, 7)
                height = rng.uniform(40, 58) - 5 * layer
                lean = rng.uniform(-4, 4)
                top = leaf_blade(canvas, x, REED_FOOT, lean, height, rng.uniform(-1, 1), 1.4, 0.02 + 0.12 * layer,
                                 rng.uniform(0, 1), greens)
                tops.append(top)
                for _ in range(2):                                  # les longues feuilles qui partent en biais et retombent
                    at = rng.uniform(0.3, 0.75)
                    base = (x + lean * at, REED_FOOT - height * at)
                    side = rng.choice([-1, 1])
                    leaf, along = stroke(canvas, bezier(base, (base[0] + side * 6, base[1] - 8), (base[0] + side * 12, base[1] + 3)), 1.8, 0.5)
                    canvas.paint(leaf, to_ramps(0.1 + 0.12 * layer + 0.3 * along, greens, np.full(leaf.shape, 0.5)),
                                 normal=blade_normal(-side), height=standing(canvas, REED_FOOT))
        if plumes:
            for x, y in sorted(tops, key=lambda top: top[1])[:6]:
                droop = rng.uniform(2, 5)
                for strand in (-1, 0, 1):                           # le plumeau : trois mèches soyeuses qui penchent
                    plume, along = stroke(canvas, bezier((x, y + 1), (x + droop + strand, y - 3), (x + droop * 1.5 + 2 * strand, y + 4)), 2.0, 0.8)
                    canvas.paint(plume, to_ramp(0.4 + 0.5 * (1 - along) - 0.15 * (strand == 1) + 0.1 * (np.mod(canvas.ys, 2) == 0),
                                                RAMPS["felt"]), normal=blade_normal(-1), height=standing(canvas, REED_FOOT))
    return draw


def soft_rush(seed):
    """Une touffe de jonc épars, à hauteur de genou : une brosse de tiges vert sombre luisantes, gainées de brun au
    pied, et des bouquets de fleurs brun jaune qui sortent sur le côté."""
    def draw(canvas):
        rng = np.random.default_rng(seed)
        contact_shadow(canvas, ellipse(canvas, 16, RUSH_FOOT, 8, 2)[0])
        tops = []
        for layer in range(3):
            for _ in range(9):
                x = 16 + rng.uniform(-6, 6) * 0.8
                tops.append(leaf_blade(canvas, x, RUSH_FOOT, rng.uniform(-6, 6), rng.uniform(16, 25) - 2 * layer,
                                       rng.uniform(-1, 1), 1.3, 0.05 + 0.13 * layer, rng.uniform(0, 0.6),
                                       [RAMPS["rush"], RAMPS["fen_cool"], RAMPS["fen"]]))
        sheath = (np.abs(canvas.xs + 0.5 - 16) < 5) & (canvas.ys + 0.5 > RUSH_FOOT - 3) & (canvas.ys + 0.5 <= RUSH_FOOT) & (canvas.rgba[..., 3] > 0)
        canvas.paint(sheath, to_ramp(0.4 + 0.2 * (np.mod(canvas.xs, 2) == 0), RAMPS["wrack_brown"]))
        for x, y in rng.permutation(np.array(tops))[:4]:
            cluster, major, minor = ellipse(canvas, x + 1.5, y + 6, 1.6, 1.3)
            canvas.paint(cluster, to_ramp(0.5 - 0.3 * major, RAMPS["straw"]), normal=UP, height=RUSH_FOOT - y)
    return draw


PIECES = [
    Piece("marsh_white_lily_a", 1, 1, 0, 0, False, white_lily(501, True)),
    Piece("marsh_white_lily_b", 1, 1, 0, 0, False, white_lily(502, False)),
    Piece("marsh_yellow_lily_a", 1, 1, 0, 0, False, yellow_lily(511, True)),
    Piece("marsh_yellow_lily_b", 1, 1, 0, 0, False, yellow_lily(512, False)),
    Piece("marsh_frogbit_a", 1, 1, 0, 0, False, frogbit(521)),
    Piece("marsh_frogbit_b", 1, 1, 0, 0, False, frogbit(522)),
    Piece("marsh_arrowhead", 1, 1.25, 0.5, 1.25 - 3 / CELL, False, arrowhead(531)),
    Piece("marsh_flowering_rush", 1, 1.75, 0.5, 1.75 - 3 / CELL, False, flowering_rush(541)),
    Piece("marsh_bulrush", 1, 2, 0.5, 2 - 3 / CELL, False, bulrush(551)),
    Piece("marsh_iris_a", 1, 1.5, 0.5, 1.5 - 3 / CELL, False, iris(561, [(10, 12), (22, 17), (15, 22)])),
    Piece("marsh_iris_b", 1, 1.5, 0.5, 1.5 - 3 / CELL, False, iris(562, [(20, 11), (11, 19)])),
    Piece("marsh_bur_reed", 1, 1.5, 0.5, 1.5 - 3 / CELL, False, bur_reed(571)),
    Piece("marsh_tussock", 1, 1.25, 0.5, 1.25 - 3 / CELL, False, tussock(581)),
    Piece("marsh_reed_a", 1, 2, 0.5, REED_FOOT / CELL, False, reed(591, True)),
    Piece("marsh_reed_b", 1, 2, 0.5, REED_FOOT / CELL, False, reed(592, False)),
    Piece("marsh_reed_c", 1, 2, 0.5, REED_FOOT / CELL, False, reed(593, True)),
    Piece("marsh_soft_rush_a", 1, 1, 0.5, RUSH_FOOT / CELL, False, soft_rush(601)),
    Piece("marsh_soft_rush_b", 1, 1, 0.5, RUSH_FOOT / CELL, False, soft_rush(602)),
]
