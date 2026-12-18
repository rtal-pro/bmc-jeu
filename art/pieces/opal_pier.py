"""Le ponton de la Côte d'Opale (lot 3, D15) : une estacade de planches délavées sur deux longerons, et sa
rambarde. Le moteur la pose comme ses ponts verticaux (src/rendu/pose.js, `pont`) : une planche par case, la
rambarde le long de chaque bord. Mêmes mesures que pont_v et pont_rambarde_v (src/biomes/registre.js).

La planche se raccorde à elle-même du haut vers le bas : 4 lames de PLANK points par case. Entre deux lames, un
jour d'un point laisse voir l'eau (transparent).
"""
import numpy as np
from kit.canvas import fbm, noise_2d, outline, to_ramp, to_ramps
from kit.charter import CELL, RAMPS
from kit.finish import finish
from kit.house_parts import FACADE_NORMAL, UP, box, dot
from pieces import Piece

PLANK = 8                     # hauteur d'une lame, jour compris
BEAM = 3                      # largeur d'un longeron, en points
RAIL_W, RAIL_H, RAIL_FOOT = 0.25, 1.4, 1.36      # comme pont_rambarde_v
WEATHERED = ("oak", "stone", "chalk_cool")       # du chêne neuf au bois gris argenté


def deck(canvas):
    """Les lames : chacune sa teinte (plus ou moins délavée), son fil, deux clous à chaque bout, le bord mouillé."""
    row = (canvas.ys // PLANK).astype(int)
    within = (canvas.ys % PLANK).astype(int)
    gap = within == PLANK - 1
    rng = np.random.default_rng(611)
    tone, silver = rng.uniform(-0.08, 0.08, 4)[row % 4], rng.uniform(0.3, 0.75, 4)[row % 4]
    beams = (canvas.xs < BEAM) | (canvas.xs >= CELL - BEAM)
    planks = ~beams & ~gap
    grain = fbm(canvas, 7, 1, 612) - 0.5
    value = 0.58 + tone + 0.12 * grain + 0.1 * (within == 0) - 0.14 * (within == PLANK - 2)    # l'arête au soleil, l'arête à l'ombre
    value = value - 0.12 * (np.abs(canvas.xs + 0.5 - CELL / 2) > CELL / 2 - 7)      # le bois mouillé près des bords
    canvas.paint(planks, to_ramps(value, [RAMPS[name] for name in WEATHERED], silver + 0.15 * grain, steps=6, substeps=5), normal=UP, height=4)
    knot = planks & (noise_2d(canvas, 3, 1, 613) > 0.93)                              # quelques nœuds du bois
    canvas.paint(knot, to_ramps(value - 0.15, [RAMPS[name] for name in WEATHERED], silver, steps=6, substeps=5))
    for nail_x in (BEAM + 2, CELL - BEAM - 3):
        for plank in range(CELL // PLANK):
            dot(canvas, nail_x, plank * PLANK + 2, RAMPS["iron"][1])
            dot(canvas, nail_x, plank * PLANK + 4, RAMPS["iron"][1])
            dot(canvas, nail_x - 1, plank * PLANK + 2, RAMPS["wet_chalk"][2])                    # la coulure de rouille lavée
    beam_value = 0.4 - 0.2 * (canvas.xs >= CELL - BEAM) + 0.08 * (canvas.xs % (CELL - BEAM) == 0) + 0.05 * (noise_2d(canvas, 1, 3, 614) - 0.5)
    canvas.paint(beams, to_ramp(beam_value, RAMPS["oak"]), normal=UP, height=3)
    slime = beams & (fbm(canvas, 2, 6, 615) > 0.6)                                      # les algues sur les longerons
    canvas.paint(slime, to_ramp(0.35 + 0.2 * noise_2d(canvas, 1, 1, 616), RAMPS["algae"]))
    canvas.rgba[gap & ~beams, 3] = 0                                                     # le jour entre deux lames


def rail(canvas):
    """La rambarde vue d'en haut : une lisse qui court le long du bord, trois poteaux à tête plate."""
    width, foot = canvas.width_px, round(RAIL_FOOT * CELL)
    bar = box(canvas, 2, 3, width - 3, foot - 2)
    across = (canvas.xs - 2) / max(width - 5, 1)
    canvas.paint(bar, to_ramps(0.66 - 0.36 * across + 0.08 * (noise_2d(canvas, 1, 4, 621) - 0.5), [RAMPS[name] for name in WEATHERED],
                               0.55 + 0.1 * (noise_2d(canvas, 1, 6, 622) - 0.5), steps=6, substeps=5), normal=FACADE_NORMAL, height=12)
    posts = np.zeros(canvas.rgba.shape[:2], bool)
    for post_y in (7, 23, 39):
        head = box(canvas, 1, post_y - 3, width - 2, post_y + 1)
        face = box(canvas, 1, post_y + 2, width - 2, post_y + 4)
        canvas.paint(head, to_ramps(0.72 - 0.3 * across, [RAMPS["oak"], RAMPS["stone"]], 0.4), normal=UP, height=14)   # tête de poteau délavée
        canvas.paint(face, to_ramp(0.38 - 0.15 * across, RAMPS["oak"]), normal=FACADE_NORMAL, height=12)
        dot(canvas, width // 2 - 1, post_y - 1, RAMPS["iron"][2])
        posts |= head | face
    rope = box(canvas, width - 3, 9, width - 2, 20) & ((canvas.ys % 3) != 0)              # un bout d'amarre enroulé
    canvas.paint(rope, RAMPS["straw"][3])
    finish(canvas, foot)
    outline(canvas, bar | posts | rope)


PIECES = [
    Piece("opal_pier", 1, 1, 0, 0, True, deck),
    Piece("opal_pier_rail", RAIL_W, RAIL_H, RAIL_W / 2, RAIL_FOOT, False, rail),
]
