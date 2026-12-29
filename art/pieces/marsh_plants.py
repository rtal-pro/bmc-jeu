"""Les plantes flottantes du marais audomarois (lot 4, tâche 17 ; cahier, « La faune et la flore »), à plat sur l'eau
(une tuile posée dessus, tuileSur) : le nénuphar blanc (grande fleur en étoile au cœur jaune), le nénuphar jaune (feuilles
plus grandes, petite fleur en coupe), la morène (des rosettes de petites feuilles). Faits de botanique : projet-l/recherche/
2026-12-17-vegetaux-faune-marais-audomarois.md. Les plantes debout : pieces/marsh_vivid.py (D53) ; le brin d'herbe
(leaf_blade) sert encore aux objets du marais. Lumière du nord-ouest : ce qui penche à gauche est plus clair.
"""
import numpy as np
from kit.canvas import outline
from kit.charter import RAMPS, VIVID
from kit.strokes import ellipse
from kit.vivid import blob, lay, ribbon
from pieces import Piece
from pieces.opal_plants import blade

FENS = [RAMPS["fen_cool"], RAMPS["fen"], RAMPS["fen_warm"]]
LIME, DEEP, GOLD, WHITE, ROSE, RED = (VIVID[name] for name in ("lime", "deep_green", "gold", "white", "rose", "red"))
FLAT = 255                            # le pied fictif d'une feuille à plat : sa hauteur ne compte pas
UP = np.array([0.0, 0.0, 1.0])


# ---------------------------------------------------------------- sur l'eau, à plat (32 × 32 points)

def lily_pad(canvas, x, y, radius, notch, ramp=LIME, curl=0.0, squash=0.66):
    """Une feuille de nénuphar vue de trois quarts : un disque aplati fendu d'une encoche dirigée vers `notch` (radians),
    ses nervures claires, son bord sombre au sud-est. `curl` relève ce bord, qui montre le dessous rouge de la feuille."""
    pad, across, down = ellipse(canvas, x, y, radius, radius * squash)
    angle, ring = np.arctan2(down, across), np.hypot(across, down)
    pad &= np.abs(np.angle(np.exp(1j * (angle - notch)))) > 0.3 - 0.12 * ring
    veins = (np.abs(np.angle(np.exp(1j * (angle - notch) * 5))) > 2.75) & (ring > 0.22) & (ring < 0.8)
    lay(canvas, FLAT, pad, ramp, 0.56 + 0.2 * veins - 0.17 * (across + down), UP)
    if curl > 0:
        canvas.paint(pad & (ring > 1 - curl) & (across + down > 0.35), RED[2], normal=np.array([0.3, 0.5, 0.8]), height=2)
    outline(canvas, pad)
    return pad


def star_flower(canvas, x, y, radius):
    """La fleur du nénuphar blanc : trois couronnes de pétales pointus, teintées de rose au bord, un cœur d'étamines."""
    for count, reach, ramp, light, turn in ((9, 1.0, ROSE, 0.62, 0.0), (8, 0.8, WHITE, 0.55, 0.4), (6, 0.52, WHITE, 0.8, 0.0)):
        for index in range(count):
            way = index * 2 * np.pi / count + turn
            tip = (x + np.cos(way) * radius * reach, y + np.sin(way) * radius * reach * 0.72 - (1 - reach) * 3)
            ribbon(canvas, y + 4, (x, y), ((x + tip[0]) / 2, (y + tip[1]) / 2 - 0.6), tip, radius * 0.5, ramp, light - 0.1 * np.cos(way))
    blob(canvas, y + 6, x, y - 1.4, radius * 0.32, radius * 0.27, GOLD, 0.62)


def white_lily(seed, flower):
    """Le nénuphar blanc : quatre ou cinq feuilles rondes, une grande fleur ouverte (a) ou un bouton (b)."""
    def draw(canvas):
        rng = np.random.default_rng(seed)
        for x, y, radius in [(8.5, 9, 6.8), (24, 8, 6), (22, 23, 7.6), (7, 24.5, 5.6), (15, 17, 6)][: 4 + (not flower)]:
            lily_pad(canvas, x + rng.uniform(-0.7, 0.7), y + rng.uniform(-0.7, 0.7), radius, rng.uniform(0, 2 * np.pi),
                     DEEP if rng.random() < 0.5 else LIME, curl=0.24 * (rng.random() < 0.4))
        if flower:
            star_flower(canvas, 15, 15.5, 8.6)
        else:
            blob(canvas, 18, 15, 13, 3.2, 4.8, WHITE, 0.62, 0.0)
            for side in (-1, 1):
                ribbon(canvas, 18, (15, 18), (15 + side * 4, 16), (15 + side * 2.4, 11), 2.4, DEEP, 0.55)
    return draw


def yellow_lily(seed, flower):
    """Le nénuphar jaune : de grandes feuilles ovales, une fleur jaune en boule dressée sur sa tige (a)."""
    def draw(canvas):
        rng = np.random.default_rng(seed)
        for x, y, radius in [(10, 10, 8.6), (23, 20, 8), (9, 25, 5.8)][: 2 + (not flower)] + [(26, 6.5, 5)]:
            lily_pad(canvas, x + rng.uniform(-0.7, 0.7), y + rng.uniform(-0.7, 0.7), radius, rng.uniform(0, 2 * np.pi),
                     LIME if rng.random() < 0.7 else DEEP, curl=0.26 * (rng.random() < 0.5), squash=0.6)
        if flower:
            ribbon(canvas, 26, (15, 26), (13.5, 21), (15, 17), 2.0, LIME, 0.5, "stem")
            for x, y in ((11.6, 13), (18.4, 13), (15, 14.6)):
                blob(canvas, 26, x, y, 3.2, 3.8, GOLD, 0.6)
            blob(canvas, 26, 15, 10.8, 3.4, 1.6, GOLD, 0.25)
    return draw


def frogbit(seed):
    """La morène : des rosettes de petites feuilles rondes serrées, deux fleurs blanches à trois pétales."""
    def draw(canvas):
        rng = np.random.default_rng(seed)
        for centre_x, centre_y in ((9, 9), (23, 11), (11, 23), (24, 24)):
            for index in range(int(rng.integers(3, 5))):
                way = index * 2.1 + rng.uniform(0, 0.8)
                lily_pad(canvas, centre_x + np.cos(way) * 3.6, centre_y + np.sin(way) * 2.6, rng.uniform(2.9, 3.8), way,
                         LIME if index % 2 else DEEP)
        for x, y in ((10, 8), (23, 22)) if rng.random() < 0.6 else ((22, 10), (11, 22)):
            for way in (-np.pi / 2, np.pi / 6, np.pi * 5 / 6):
                blob(canvas, y + 4, x + np.cos(way) * 2.4, y + np.sin(way) * 2, 2.4, 1.9, WHITE, 0.72, way, line=False, contrast=0.2)
            blob(canvas, y + 5, x, y, 1.2, 1.1, GOLD, 0.6, line=False)
    return draw


# ---------------------------------------------------------------- le brin d'herbe des objets du marais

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
