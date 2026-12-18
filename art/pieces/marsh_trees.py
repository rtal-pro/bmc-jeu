"""Les arbres du marais audomarois (lot 4, tâche 18 ; cahier, « La faune et la flore », les trois arbres) : ils
bloquent et bougent au vent (src/tilesets/marsh.js).

- Le saule blanc têtard : un tronc court et trapu, creusé, coiffé d'une tête noueuse d'où partent des rejets droits
  (on le taille tous les quelques ans) ; un feuillage étroit vert-gris, au revers argenté. Il borde les canaux.
- L'aulne glutineux : un tronc droit et sombre, un houppier ovale vert foncé et luisant, de petits cônes noirs.
- Le saule cendré : un buisson à plusieurs tiges, rond, gris-vert, plus bas qu'un homme et demi.

Le houppier est celui des arbres de la côte (opal_trees.crown), avec les feuillages du marais.
"""
import numpy as np
from kit.canvas import fbm, noise_2d, outline, to_ramp
from kit.charter import CELL, RAMPS
from kit.strokes import bezier, contact_shadow, segment, ellipse, stroke
from pieces import Piece
from pieces.opal_trees import crown

WILLOW_W, WILLOW_H, WILLOW_FOOT = 2, 3, 2.85       # en cases : le saule têtard, son pied
ALDER_W, ALDER_H, ALDER_FOOT = 2, 3.5, 3.35
SALLOW_W, SALLOW_H, SALLOW_FOOT = 2, 2, 1.85
WILLOW_LEAVES = ("marram", "scrub", "fen_cool")     # le vert-gris des saules : une feuille étroite, argentée dessous
ALDER_LEAVES = ("leaf", "fen_cool", "rush")         # le vert sombre et luisant de l'aulne
SALLOW_LEAVES = ("scrub", "marram", "fen_warm")


def bark_paint(canvas, mask, foot_x, width, seed, ramp="bark"):
    """L'écorce : éclairée à gauche (le nord-ouest), fissurée en long."""
    across = np.clip((canvas.xs + 0.5 - foot_x) / max(width, 1), -1, 1)
    fissure = noise_2d(canvas, 1, 4, seed) > 0.6
    value = 0.62 - 0.38 * across - 0.25 * fissure + 0.08 * (fbm(canvas, 3, 6, seed + 1) - 0.5)
    canvas.paint(mask, to_ramp(value, RAMPS[ramp]), normal=np.array([0.0, 1.0, 0.0]), height=np.clip(canvas.height_px - canvas.ys, 0, 255))


def pollard_willow(seed, lean):
    """Le saule têtard : tronc trapu, tête noueuse, rejets droits en éventail, feuillage vert-gris."""
    def draw(canvas):
        rng = np.random.default_rng(seed)
        foot_x, foot_y = WILLOW_W * CELL / 2, WILLOW_FOOT * CELL
        head_y = foot_y - 24
        contact_shadow(canvas, ellipse(canvas, foot_x + 2, foot_y, 14, 3.5)[0], alpha=110)
        body, _ = stroke(canvas, bezier((foot_x, foot_y), (foot_x - 2, foot_y - 12), (foot_x + lean * 0.3, head_y)), 14, 10)
        head, _, _ = ellipse(canvas, foot_x + lean * 0.3, head_y - 2, 12, 6)
        wood = body | head
        bark_paint(canvas, wood, foot_x, 7, seed)
        hollow = ellipse(canvas, foot_x + 2, foot_y - 12, 2.2, 4)[0]                 # le creux du vieux tronc
        canvas.paint(hollow, RAMPS["bark"][0])
        knots = wood & (noise_2d(canvas, 2, 2, seed + 5) > 0.8)
        canvas.paint(knots, RAMPS["bark"][1])
        rods = np.zeros(canvas.rgba.shape[:2], bool)
        for index in range(11):                                                     # les rejets, droits, en éventail
            spread = (index - 5) / 5
            start = (foot_x + lean * 0.3 + spread * 7, head_y - 4)
            end = (start[0] + spread * 24 + lean * 0.5 + rng.uniform(-3, 3), head_y - rng.uniform(30, 50))
            rod, _ = stroke(canvas, segment(start, end), 1.6, 0.8)
            rods |= rod
        canvas.paint(rods, to_ramp(0.55 - 0.2 * (canvas.xs > foot_x), RAMPS["oak"]))
        canopy = crown(canvas, foot_x + lean * 0.5, head_y - 36, 28, 17, 14, seed + 10, lean * 0.3, 0.0, WILLOW_LEAVES, WILLOW_FOOT)
        silver = canopy & (noise_2d(canvas, 3, 1, seed + 7) > 0.8) & (noise_2d(canvas, 1, 1, seed + 8) > 0.45)   # des feuilles retournées
        canvas.paint(silver, to_ramp(0.55 + 0.25 * (canvas.ys < head_y - 40), RAMPS["chalk_cool"][1:5]))
        outline(canvas, canopy | wood)
    return draw


def alder(seed, lean):
    """L'aulne glutineux : tronc droit et sombre, houppier ovale vert foncé, de petits cônes noirs dans les branches."""
    def draw(canvas):
        rng = np.random.default_rng(seed)
        foot_x, foot_y = ALDER_W * CELL / 2, ALDER_FOOT * CELL
        contact_shadow(canvas, ellipse(canvas, foot_x + 3, foot_y, 13, 3.2)[0], alpha=110)
        trunk, _ = stroke(canvas, bezier((foot_x, foot_y), (foot_x, foot_y - 30), (foot_x + lean * 0.3, foot_y - 62)), 6.5, 3.5)
        bark_paint(canvas, trunk, foot_x, 4, seed, "tar")
        for side in (-1, 1):                                                        # deux branches basses sous le houppier
            branch, _ = stroke(canvas, bezier((foot_x, foot_y - 40), (foot_x + side * 6, foot_y - 46), (foot_x + side * 12, foot_y - 54)), 2.4, 1.2)
            bark_paint(canvas, branch, foot_x, 4, seed + side, "tar")
        canopy = crown(canvas, foot_x + lean * 0.4, foot_y - 66, 26, 36, 19, seed + 10, lean * 0.3, -0.1, ALDER_LEAVES, ALDER_FOOT)
        for _ in range(9):                                                          # les cônes de l'an passé
            x, y = foot_x + rng.uniform(-18, 18), foot_y - rng.uniform(52, 96)
            cone = ellipse(canvas, x, y, 1.3, 1.7)[0] & canopy
            canvas.paint(cone, RAMPS["tar"][1])
            canvas.paint(cone & (canvas.ys + 0.5 < y), RAMPS["bark"][2])
        outline(canvas, canopy | trunk)
    return draw


def grey_willow(seed):
    """Le saule cendré : un buisson rond, gris-vert, sur plusieurs tiges qui se voient au pied."""
    def draw(canvas):
        foot_x, foot_y = SALLOW_W * CELL / 2, SALLOW_FOOT * CELL
        contact_shadow(canvas, ellipse(canvas, foot_x + 2, foot_y, 16, 3.2)[0], alpha=110)
        stems = np.zeros(canvas.rgba.shape[:2], bool)
        for offset in (-7, -2, 3, 8):
            stem, _ = stroke(canvas, segment((foot_x + offset * 0.5, foot_y), (foot_x + offset * 1.6, foot_y - 20)), 2.4, 1.4)
            stems |= stem
        bark_paint(canvas, stems, foot_x, 9, seed, "wood")
        canopy = crown(canvas, foot_x, foot_y - 25, 28, 17, 15, seed + 10, 2, 0.1, SALLOW_LEAVES, SALLOW_FOOT)
        outline(canvas, canopy | stems)
    return draw


PIECES = [
    Piece("marsh_pollard_willow_a", WILLOW_W, WILLOW_H, WILLOW_W / 2, WILLOW_FOOT, False, pollard_willow(701, 4)),
    Piece("marsh_pollard_willow_b", WILLOW_W, WILLOW_H, WILLOW_W / 2, WILLOW_FOOT, False, pollard_willow(709, -3)),
    Piece("marsh_alder_a", ALDER_W, ALDER_H, ALDER_W / 2, ALDER_FOOT, False, alder(721, 3)),
    Piece("marsh_alder_b", ALDER_W, ALDER_H, ALDER_W / 2, ALDER_FOOT, False, alder(727, -2)),
    Piece("marsh_grey_willow_a", SALLOW_W, SALLOW_H, SALLOW_W / 2, SALLOW_FOOT, False, grey_willow(741)),
    Piece("marsh_grey_willow_b", SALLOW_W, SALLOW_H, SALLOW_W / 2, SALLOW_FOOT, False, grey_willow(747)),
]
