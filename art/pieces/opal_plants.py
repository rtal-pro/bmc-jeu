"""Les plantes du jeu de tuiles Côte d'Opale (D15) : les herbes hautes du plateau (opal_tuft_a, _b), l'oyat des
dunes (opal_marram_a, _b), et les fleurs semées dans l'herbe (marguerites, trèfle, armérie, boutons d'or).

Rodolphe, le 17/12 : « les herbes hautes font vraiment pitié ». Une touffe est faite de brins courbes, chacun
sa teinte (froide, moyenne, chaude) et son dégradé du pied sombre à la pointe claire ; ceux de derrière plus
sombres, ceux de devant plus clairs. La lumière vient du nord-ouest : un brin penché à gauche est plus clair.
Le moteur en pose six par case (src/rendu/pose.js), sans miroir (miroirTouffes: false) : le relief ne se
retourne pas. Pas de cerne sur les herbes (un cerne épaissirait les brins) ; les fleurs ont des feuilles sombres.
"""
import numpy as np
from kit.canvas import to_ramp, to_ramps
from kit.charter import RAMPS
from kit.strokes import bezier, contact_shadow, ellipse, stroke
from pieces import Piece

TUFT_FOOT = 30.5                       # la ligne de pied des touffes, en points (ancre 0,96 d'une case)
GREENS = [RAMPS["meadow_cool"], RAMPS["meadow"], RAMPS["meadow_warm"]]


def blade_normal(lean):
    normal = np.array([0.6 * lean, 0.35, 0.75])
    return normal / np.linalg.norm(normal)


def standing(canvas, foot):
    return np.clip(foot - canvas.ys, 0, 255)


def blade(canvas, base_x, lean, height, bend, width, value, hue, ramps, foot=TUFT_FOOT, substeps=6):
    """Un brin : du pied (base_x, foot) à sa pointe, penché de `lean` points, courbé de `bend`. Son dégradé va
    du sombre au pied au clair à la pointe ; `value` décale le tout, `hue` choisit sa teinte entre les rampes."""
    tip = (base_x + lean, foot - height)
    control = (base_x + lean * 0.3 + bend, foot - height * 0.55)
    mask, along = stroke(canvas, bezier((base_x, foot), control, tip), width, 0.8)
    light = value + 0.58 * along + 0.06 * np.sign(-lean)
    canvas.paint(mask, to_ramps(light, ramps, np.full(mask.shape, hue), steps=6, substeps=substeps),
                 normal=blade_normal(-np.sign(lean)), height=standing(canvas, foot))
    return tip


def tuft(seed, flowers):
    """Une touffe d'herbe haute : une vingtaine de brins, des épis, et (variante b) deux petites fleurs."""
    def draw(canvas):
        rng = np.random.default_rng(seed)
        contact_shadow(canvas, ellipse(canvas, 17, TUFT_FOOT, 10, 2.4)[0])
        # La masse du pied : un buisson sombre de brins courts, qui pose la touffe sur l'herbe.
        for _ in range(16):
            blade(canvas, 16 + rng.uniform(-6, 6), rng.uniform(-6, 6), rng.uniform(6, 11), rng.uniform(-2, 2),
                  rng.uniform(2.6, 3.4), -0.06 + rng.uniform(-0.04, 0.04), rng.uniform(0, 0.5), GREENS)
        tips = []
        for layer, (count, value, spread) in enumerate(((12, 0.06, 7), (11, 0.16, 6), (8, 0.26, 4))):   # derrière → devant
            for _ in range(count):
                base_x = 16 + rng.uniform(-spread, spread) * 0.7
                lean = rng.uniform(-spread, spread) * 1.3
                height = rng.uniform(14, 25) - 3 * layer
                tips.append(blade(canvas, base_x, lean, height, rng.uniform(-3, 3), rng.uniform(2.2, 3.0),
                                  value + rng.uniform(-0.05, 0.05), rng.uniform(0, 1), GREENS))
        tall = sorted(tips, key=lambda tip: tip[1])[:2]
        for index, (x, y) in enumerate(tall[: 2 - flowers]):          # les épis : un grain doré sur la pointe
            head, major, minor = ellipse(canvas, x, y + 1.5, 1.4, 3.2, angle=0.2 * (index - 0.5))
            canvas.paint(head, to_ramp(0.45 + 0.35 * (major < 0) - 0.25 * minor, RAMPS["straw"], 6), normal=blade_normal(-major.mean()))
        for index in range(flowers):                                  # deux petites fleurs de trèfle blanc
            x, y = 11 + 10 * index, 13 + 3 * index
            stem, _ = stroke(canvas, bezier((x + 1, TUFT_FOOT - 4), (x, y + 8), (x, y + 2)), 1.0)
            canvas.paint(stem, RAMPS["meadow"][2])
            head, major, minor = ellipse(canvas, x, y, 2.6, 2.3)
            canvas.paint(head, to_ramp(0.55 + 0.3 * (major + minor < 0) - 0.25 * (major + minor > 0.9), RAMPS["clover_flower"], 6),
                         normal=np.array([0, 0, 1.0]), height=standing(canvas, TUFT_FOOT))
    return draw


def marram(seed, spike):
    """Une touffe d'oyat : des feuilles raides et roulées, bleu-vert, quelques-unes sèches couleur paille,
    et (variante a) un épi dense de paille."""
    def draw(canvas):
        rng = np.random.default_rng(seed)
        contact_shadow(canvas, ellipse(canvas, 17, TUFT_FOOT, 8, 2)[0])
        for layer, (count, value) in enumerate(((10, 0.04), (9, 0.14), (6, 0.24))):
            for _ in range(count):
                dead = rng.random() < 0.22
                ramps = [RAMPS["straw"], RAMPS["straw"]] if dead else [RAMPS["marram"], RAMPS["meadow_cool"]]
                blade(canvas, 16 + rng.uniform(-4, 4), rng.uniform(-11, 11), rng.uniform(16, 27) - 3 * layer,
                      rng.uniform(-1.5, 1.5), rng.uniform(1.4, 2.0), value + rng.uniform(-0.04, 0.06) + 0.12 * dead,
                      rng.uniform(0, 0.6), ramps)
        if spike:
            stem, _ = stroke(canvas, bezier((15, TUFT_FOOT), (14, 14), (13, 6)), 1.0)
            canvas.paint(stem, RAMPS["straw"][2])
            head, major, minor = ellipse(canvas, 12.8, 6.5, 1.8, 5.5, angle=-0.1)
            grain = (np.round(canvas.ys) % 2 == 0) & (major < 0.2)
            canvas.paint(head, to_ramp(0.5 + 0.3 * (major < -0.2) - 0.25 * (major > 0.5) + 0.12 * grain - 0.2 * (minor > 0.6),
                                       RAMPS["straw"], 6), normal=blade_normal(0.5))
    return draw


# ---------------------------------------------------------------- les fleurs semées dans l'herbe (16 × 16 points)
SEED_FOOT = 14


def leaves(canvas, rng, count, ramp="meadow_cool", size=(2.4, 1.3)):
    """Une rosette de feuilles sombres au pied des fleurs."""
    for _ in range(count):
        angle = rng.uniform(-0.6, 0.6) + (np.pi / 2 if rng.random() < 0.5 else 0)
        leaf, major, minor = ellipse(canvas, 8 + rng.uniform(-5, 5), SEED_FOOT - rng.uniform(0, 3), size[0], size[1], angle)
        canvas.paint(leaf, to_ramp(0.25 + 0.3 * (minor < 0) + 0.1 * (major < 0) + rng.uniform(0, 0.1), RAMPS[ramp], 6),
                     normal=np.array([0, -0.3, 1.0]))


def flower_head(canvas, x, y, radius, ramp, heart=None, petals=0):
    """Une fleur vue d'en haut : sa corolle éclairée du nord-ouest, son cœur, ses pétales en étoile."""
    head, major, minor = ellipse(canvas, x, y, radius, radius * 0.85)
    angle = np.arctan2(minor, major)
    petal = 0.12 * np.cos(petals * angle) if petals else 0
    canvas.paint(head, to_ramp(0.62 - 0.28 * (major + minor) / 2 + petal - 0.15 * (major * major + minor * minor > 0.8), RAMPS[ramp], 6),
                 normal=np.array([0, 0, 1.0]))
    if heart:
        core, cu, cv = ellipse(canvas, x - 0.2, y - 0.2, radius * 0.4, radius * 0.36)
        canvas.paint(core, to_ramp(0.75 - 0.3 * (cu + cv > 0), RAMPS[heart], 6))


def stem(canvas, x, y, foot=SEED_FOOT):
    mask, _ = stroke(canvas, bezier((x + 0.5, foot), (x - 0.5, (y + foot) / 2), (x, y)), 1.0)
    canvas.paint(mask, RAMPS["meadow"][2])


def grass_flowers(seed, ramp, heart, petals, count, radius, leaf_count):
    def draw(canvas):
        rng = np.random.default_rng(seed)
        contact_shadow(canvas, ellipse(canvas, 8, SEED_FOOT + 0.5, 6.5, 1.8)[0], alpha=70)
        leaves(canvas, rng, leaf_count)
        heads = [(4 + 8 * index / max(count - 1, 1) + rng.uniform(-1, 1), 5 + rng.uniform(0, 5)) for index in range(count)]
        for x, y in sorted(heads, key=lambda head: head[1]):
            stem(canvas, x, y)
            flower_head(canvas, x, y, radius + rng.uniform(-0.3, 0.3), ramp, heart, petals)
    return draw


def clover(canvas):
    """Le trèfle : des feuilles à trois folioles, une marque pâle sur chacune, et une boule de fleurs."""
    rng = np.random.default_rng(431)
    contact_shadow(canvas, ellipse(canvas, 8, SEED_FOOT + 0.5, 6.5, 1.8)[0], alpha=70)
    for x, y in ((4, 10), (11, 11), (7, 13), (12, 6.5)):
        for angle in (-np.pi / 2, np.pi / 6, 5 * np.pi / 6):
            leaflet, major, minor = ellipse(canvas, x + 1.7 * np.cos(angle), y + 1.6 * np.sin(angle), 1.7, 1.5)
            mark = np.abs(np.hypot(major, minor) - 0.55) < 0.18
            canvas.paint(leaflet, to_ramp(0.42 + 0.22 * (major + minor < 0) + rng.uniform(0, 0.08) + 0.2 * mark, RAMPS["meadow_cool"], 6),
                         normal=np.array([0, -0.2, 1.0]))
    stem(canvas, 6, 4)
    flower_head(canvas, 6, 4, 2.6, "clover_flower", None, 7)


PIECES = [
    Piece("opal_tuft_a", 1, 1, 0.5, 0.96, False, tuft(401, 0)),
    Piece("opal_tuft_b", 1, 1, 0.5, 0.96, False, tuft(402, 2)),
    Piece("opal_marram_a", 1, 1, 0.5, 0.96, False, marram(411, True)),
    Piece("opal_marram_b", 1, 1, 0.5, 0.96, False, marram(412, False)),
    Piece("opal_daisies", 0.5, 0.5, 0.25, 0.44, False, grass_flowers(421, "chalk_cool", "buttercup", 10, 3, 2.4, 4)),
    Piece("opal_clover", 0.5, 0.5, 0.25, 0.44, False, clover),
    Piece("opal_thrift", 0.5, 0.5, 0.25, 0.44, False, grass_flowers(441, "thrift", None, 0, 3, 2.2, 6)),
    Piece("opal_buttercups", 0.5, 0.5, 0.25, 0.44, False, grass_flowers(451, "buttercup", "straw", 5, 3, 2.0, 5)),
]
