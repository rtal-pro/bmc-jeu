"""La place pavée, en terrain peint (lot 2, tâche 2.3) : les 18 carreaux que le moteur pose en grille décalée
(src/rendu/pose.js), comme les carreaux de ses terrains dessinés. Masque à 4 coins et
variantes : voir kit/terrain.py.

Le bord est irrégulier : des pavés entiers, une bordure de terre, de l'herbe qui mord. Deux carreaux qui se
touchent ont les mêmes coins le long de leur bord commun ; tout ce qui décide de ce bord n'en dépend que :
le poids des coins (une moyenne des quatre coins, pondérée par la distance), un bruit périodique sur la case,
et, pour un pavé coupé par le bord (à cheval sur deux carreaux), son poids pris sur le bord lui-même.
"""
import numpy as np
from kit.canvas import fbm, noise_2d, to_ramp
from kit.charter import CELL, RAMPS
from kit.terrain import corner_weight, terrain_pieces
from pieces.ground_cobble import STONES, TONE_SEED, paint_cobbles, stone_layout, stone_tones

EDGE = 0.5              # poids des coins au-delà duquel le point est sur la place
STONE_INSIDE = 0.7      # poids qu'un pavé doit dépasser partout pour être posé : il est entier, ou absent
ROUGHNESS = 0.15        # amplitude du bruit du bord, en poids
GRASS_BAND = 0.08       # largeur de la frange où l'herbe mord la bordure, en poids
RIM = 0.03              # le liseré de terre sombre tout au bord
MISSING_STONE = 9       # le pavé arraché de la variante 15c (rang 1, deuxième pavé : il ne touche aucun bord)


def laid_stones(canvas, layout, mask):
    """Les points des pavés posés : un pavé l'est si son poids dépasse STONE_INSIDE partout. Un pavé coupé par
    le bord vertical est jugé sur ce bord, pour que les deux carreaux qui le portent en décident pareil."""
    inside, left_edge, right_edge = corner_weight(canvas, mask, ROUGHNESS)
    stone_id = layout.stone_id
    crosses_edge = np.zeros(STONES, bool)
    crosses_edge[np.intersect1d(stone_id[:, 0], stone_id[:, -1])] = True
    on_left = crosses_edge[stone_id] & (canvas.xs < CELL / 2)
    on_right = crosses_edge[stone_id] & (canvas.xs >= CELL / 2)
    judged = np.where(on_left, left_edge, np.where(on_right, right_edge, inside))
    piece = stone_id + STONES * on_left                     # les deux morceaux d'un pavé coupé sont jugés à part
    lowest = np.full(2 * STONES, np.inf)
    np.minimum.at(lowest, piece.ravel(), judged.ravel())
    return (lowest[piece] > STONE_INSIDE) & (inside > EDGE), inside, crosses_edge


def draw_tile(canvas, mask, variant):
    grass, path = RAMPS["grass"], RAMPS["path"]
    layout = stone_layout(canvas)
    laid, inside, crosses_edge = laid_stones(canvas, layout, mask)
    area = inside > EDGE
    # les tons : ceux du carreau d'origine, sauf, dans une variante, ceux des pavés qui ne touchent aucun bord
    tones, warm = stone_tones()
    if variant:
        variant_tones, variant_warm = stone_tones(TONE_SEED + variant)
        tones, warm = np.where(crosses_edge, tones, variant_tones), np.where(crosses_edge, warm, variant_warm)
    if variant == 2:
        laid &= layout.stone_id != MISSING_STONE
    # la terre de la bordure (et du pavé arraché), puis les pavés par-dessus
    earth = area & ~laid
    canvas.paint(earth, to_ramp(0.35 + 0.35 * fbm(canvas, 6, 6, 43), path), normal=(0.0, 0.0, 1.0), height=0)
    canvas.paint(earth & (noise_2d(canvas, 3, 3, 44) > 0.72), path[3])                # des grains clairs
    paint_cobbles(canvas, layout, laid, tones, warm)
    # l'herbe qui mord : une frange en touffes au bord, quelques brins plus loin dans la terre
    fringe = earth & (inside < EDGE + GRASS_BAND + 0.06 * (noise_2d(canvas, 4, 4, 45) - 0.5) * 2)
    tufts = fringe & (noise_2d(canvas, 3, 3, 46) > 0.38)
    blades = earth & ~fringe & (noise_2d(canvas, 2, 2, 47) > 0.8)
    canvas.paint(tufts | blades, to_ramp(0.25 + 0.6 * noise_2d(canvas, 2, 2, 48), grass), normal=(0.0, 0.0, 1.0), height=1)
    canvas.paint(area & (inside < EDGE + RIM) & ~tufts, path[0], normal=(0.0, 0.0, 1.0), height=0)   # le liseré


PIECES = terrain_pieces("cobble_square", draw_tile)
