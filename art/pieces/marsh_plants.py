"""Les plantes flottantes du marais audomarois (lot 4, tâche 17 ; cahier, « La faune et la flore »), à plat sur l'eau
(une tuile posée dessus, tuileSur) : le nénuphar blanc (grande fleur en étoile au cœur jaune), le nénuphar jaune (feuilles
plus grandes, petite fleur en coupe), la morène (des rosettes de petites feuilles). Faits de botanique : projet-l/recherche/
2026-12-17-vegetaux-faune-marais-audomarois.md. Les plantes debout : pieces/marsh_vivid.py (D53) ; le brin d'herbe
(leaf_blade) sert encore aux objets du marais. Lumière du nord-ouest : ce qui penche à gauche est plus clair.
"""
import numpy as np
from kit.canvas import outline, to_ramp, to_ramps
from kit.charter import RAMPS
from kit.strokes import bezier, contact_shadow, dome_normal, ellipse, stroke
from pieces import Piece
from pieces.opal_plants import blade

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



PIECES = [
    Piece("marsh_white_lily_a", 1, 1, 0, 0, False, white_lily(501, True)),
    Piece("marsh_white_lily_b", 1, 1, 0, 0, False, white_lily(502, False)),
    Piece("marsh_yellow_lily_a", 1, 1, 0, 0, False, yellow_lily(511, True)),
    Piece("marsh_yellow_lily_b", 1, 1, 0, 0, False, yellow_lily(512, False)),
    Piece("marsh_frogbit_a", 1, 1, 0, 0, False, frogbit(521)),
    Piece("marsh_frogbit_b", 1, 1, 0, 0, False, frogbit(522)),
]
