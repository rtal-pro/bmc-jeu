"""Les portes de la ville du marais et leurs ponts (lot 5, D25) : chacune dessinée d'une pièce, d'après une vraie
porte des villes voisines (cahier, « Quatre portes toutes différentes »).

La porte du Marais, au sud : une porte de brique entre deux tours rondes (Bergues). Une arche de pierre en anse de
panier sur le passage de 4 cases, une herse relevée sous la clé, des armoiries, et, comme les maisons du village,
un pignon à gradins tourné vers la rue, son toit d'ardoise derrière. Le passage est vide dans la pièce : le héros
y passe, et le haut de la porte se dessine par-dessus lui (cahier). L'ombre de la voûte est une pièce à part, posée
avant le héros : elle assombrit le sol du passage sans le cacher.
"""
import numpy as np
from kit.canvas import fbm, noise_2d, outline, shade, to_ramp
from kit.charter import CELL, RAMPS
from kit.finish import finish
from kit.house_parts import FACADE_NORMAL, UP, box
from kit.volume import march
from pieces import Piece
from pieces.marsh_ramparts import (BOND, COURSE, CRACK, PLINTH_TOP, SILT_GRAIN, SILT_LOW, SILT_RISE, STRETCHER, WET_FOOT,
                                   climbing_ivy, paint_leaves, silt_and_tide, stair_crack)

GATE_CELLS = 5                       # la largeur de la façade, entre les deux tours (elles en couvrent les bords)
PASSAGE_CELLS = 4                    # le passage, celui du plan (art/maps/terrain.py)
GATE_DEPTH = 2 * CELL                # l'épaisseur du mur
GATE_WALL = 120                      # le haut des murs de la porte, en points : sous le haut des tours
GABLE_STEP_WIDTH, GABLE_STEP_RISE, GABLE_STEPS = 12, 11, 6
GABLE_DEPTH = 9                      # l'épaisseur du pignon
ROOF_SLOPE = 0.62
ARCH_HALF, ARCH_SPRING, ARCH_RISE = 58, 58, 30     # l'anse de panier : demi-portée, naissance, flèche (points)
VOUSSOIR = 9                         # l'épaisseur de l'arc de pierre
MARGIN = 4
# La lanterne de la porte (lot 8, D33 ; le plan du lot 5 en promettait) : le cœur de sa vitre, en points depuis le milieu
# du pied de la façade (à droite, au-dessus). Entre l'écu et la fissure, au-dessus de l'épaule droite de l'arche : à
# gauche pend le lierre, les bords de la façade sont sous les tours.
SOUTH_LANTERN = (30, 102)


def gate_frame():
    """La taille de l'image (cases), le milieu de la façade au pied (points) et l'ancre (cases)."""
    width = GATE_CELLS * CELL + 2 * MARGIN
    tallest = GATE_WALL + GABLE_STEP_RISE * GABLE_STEPS + 10
    facade_y = MARGIN + tallest + GATE_DEPTH
    height = facade_y + MARGIN
    return width / CELL, height / CELL, (width / 2, facade_y), (width / 2 / CELL, facade_y / CELL)


def arch_floor(across):
    """Le dessous de la voûte au-dessus du passage, en points, à `across` points du milieu (0 hors du passage)."""
    inside = np.abs(across) < ARCH_HALF
    return np.where(inside, ARCH_SPRING + ARCH_RISE * np.sqrt(np.clip(1 - (across / ARCH_HALF) ** 2, 0, 1)), 0.0)


def gate_lantern(canvas, x, y, foot, side=-1):
    """Une lanterne de porte sur sa potence, le cœur de sa vitre au point (x, y) de l'image : une cage de fer à toit en
    pointe sur sa vitre allumée, la potence qui la tient du mur à l'ouest (`side` -1) ou à l'est (1), son bras en
    biseau. `foot` : la ligne du pied de la façade, sous son premier rang de points (le relief compte la hauteur depuis
    lui). La pièce déclare là sa lampe : lantern_lamp."""
    iron, flame = RAMPS["iron"], RAMPS["lamp"]
    relief = dict(normal=FACADE_NORMAL, height=np.clip(foot - canvas.ys, 0, 255))
    glass = box(canvas, x - 2, y - 4, x + 2, y + 3)
    sides = box(canvas, x - 3, y - 4, x - 3, y + 3) | box(canvas, x + 3, y - 4, x + 3, y + 3)
    cap = (box(canvas, x - 3, y - 5, x + 3, y - 5) | box(canvas, x - 2, y - 6, x + 2, y - 6)
           | box(canvas, x - 1, y - 7, x + 1, y - 7))
    base = box(canvas, x - 3, y + 4, x + 3, y + 4) | box(canvas, x - 1, y + 5, x + 1, y + 5) | box(canvas, x, y + 6, x, y + 6)
    cage = sides | cap | base
    near, far = sorted((x + side, x + 8 * side))
    plate = box(canvas, x + 9 * side, y - 11, x + 9 * side, y - 6)                    # la plaque scellée au mur
    arm = box(canvas, near, y - 9, far, y - 9) | box(canvas, x, y - 9, x, y - 8)      # le bras, le crochet
    console = box(canvas, x + 8 * side, y - 7, x + 8 * side, y - 7) | box(canvas, x + 7 * side, y - 8, x + 7 * side, y - 8)
    bracket = plate | arm | console
    canvas.paint(glass, to_ramp(0.72 + 0.28 * (canvas.xs == x - 1) - 0.25 * (canvas.ys == y + 3), flame), **relief)
    canvas.paint(cage | bracket, to_ramp(0.3 + 0.6 * (canvas.xs < x) - 0.3 * (canvas.ys > y + 3), iron), **relief)
    outline(canvas, glass | cage | bracket)


def lantern_lamp(lantern):
    """La lampe d'une lanterne de porte posée à `lantern` (points : sa vitre depuis le milieu du pied de la façade, vers
    la droite et vers le haut), en cases depuis l'ancre de la pièce (le milieu de ce pied), négatif au-dessus : comme
    le moteur pose celle d'un bâtiment depuis son ancre, son bord ouest (src/rendu/pose.js)."""
    return (lantern[0] + 0.5) / CELL, (0.5 - lantern[1]) / CELL


def gate_south(canvas):
    _, _, (centre_x, facade_y), _ = gate_frame()
    half = GATE_CELLS * CELL / 2

    def height_at(world_x, world_y):
        across = np.abs(world_x - centre_x)
        block = (across < half) & (world_y >= facade_y - GATE_DEPTH) & (world_y < facade_y)
        level = np.clip(np.floor((half - across) / GABLE_STEP_WIDTH), 0, GABLE_STEPS)
        gable = GATE_WALL + GABLE_STEP_RISE * level + np.where(across < 2, 10, 0)     # la flèche de fer au sommet
        roof = GATE_WALL + ROOF_SLOPE * (half - across)
        return np.where(block, np.where(world_y >= facade_y - GABLE_DEPTH, gable, roof), 0.0)

    def floor_at(world_x, world_y):
        return arch_floor(world_x - centre_x)

    top_height = GATE_WALL + GABLE_STEP_RISE * GABLE_STEPS + 10
    hit = march(canvas, height_at, top_height, floor_at)
    light = shade(hit.normal[..., 0], hit.normal[..., 1], hit.normal[..., 2])
    across, z = hit.x - centre_x, hit.z
    facade = hit.side & (hit.normal[..., 1] > 0.9)
    rng = np.random.default_rng(961)
    # La brique rose, à contre-jour mais claire (charte), en appareil flamand.
    course = np.floor(z / COURSE).astype(int)
    pos = (hit.x + 8 * (course % 2)) % BOND
    header = pos >= STRETCHER
    brick_id = course * 64 + np.floor((hit.x + 8 * (course % 2)) / BOND).astype(int) * 2 + header
    tone = rng.uniform(-1, 1, 8192)[brick_id % 8192]
    mortar = (z % COURSE >= 3) | (pos == STRETCHER - 1) | (pos == BOND - 1)
    value = np.where(mortar, 0.46, 0.6 + 0.07 * tone - 0.03 * header + 0.05 * (z % COURSE == 2))
    canvas.paint(facade, to_ramp(value, RAMPS["brick_rose"]), normal=FACADE_NORMAL, height=np.minimum(z + 1, 255))
    # La pierre : le soubassement, les piédroits harpés, l'arc et sa clé, la corniche sous le pignon.
    stone = np.zeros(z.shape, bool)
    plinth = facade & (z < PLINTH_TOP)
    jamb = facade & (np.abs(across) >= ARCH_HALF) & (np.abs(across) < ARCH_HALF + 8 + 6 * ((z // 10) % 2)) & (z < ARCH_SPRING)
    outer = np.sqrt((across / (ARCH_HALF + VOUSSOIR)) ** 2 + (np.maximum(z - ARCH_SPRING, 0) / (ARCH_RISE + VOUSSOIR)) ** 2)
    voussoirs = facade & (z >= ARCH_SPRING - 2) & (outer < 1) & (np.abs(across) < ARCH_HALF + VOUSSOIR)
    keystone = facade & (np.abs(across) < 6) & (z >= ARCH_SPRING + ARCH_RISE - 2) & (z < ARCH_SPRING + ARCH_RISE + VOUSSOIR + 5)
    cornice = facade & (z >= GATE_WALL - 6) & (z < GATE_WALL)
    stone |= plinth | jamb | voussoirs | keystone | cornice
    angle = np.arctan2(np.maximum(z - ARCH_SPRING, 0) / ARCH_RISE, across / ARCH_HALF)
    radial_joint = voussoirs & ~keystone & ((angle * 180 / np.pi) % 11 < 1.2)
    stone_value = 0.72 + 0.06 * (noise_2d(canvas, 4, 4, 963) - 0.5) - 0.2 * radial_joint - 0.14 * (jamb & (z % 10 == 0))
    stone_value = stone_value + 0.12 * (cornice & (z == GATE_WALL - 1)) - 0.22 * (cornice & (z == GATE_WALL - 6)) \
        - 0.2 * (plinth & (z < WET_FOOT)) + 0.14 * (plinth & (z >= PLINTH_TOP - 2))
    canvas.paint(stone, to_ramp(stone_value, RAMPS["stone"]), normal=FACADE_NORMAL, height=np.minimum(z + 1, 255))
    canvas.paint(plinth & (z < 3), to_ramp(np.full(z.shape, 0.5), RAMPS["algae"]))
    # Les armoiries au-dessus de la clé : un écu d'or au chevron de sable, sur un cartouche de pierre.
    shield_low, shield_high = ARCH_SPRING + ARCH_RISE + VOUSSOIR + 6, ARCH_SPRING + ARCH_RISE + VOUSSOIR + 22
    cartouche = facade & (np.abs(across) < 11) & (z >= shield_low - 2) & (z < shield_high + 2)
    canvas.paint(cartouche, to_ramp(0.78 - 0.1 * (np.abs(across) > 9), RAMPS["stone"]))
    rounded = np.hypot(across / 7, np.maximum(shield_low + 6 - z, 0) / 6) <= 1
    shield = facade & (np.abs(across) < 7) & (z >= shield_low) & (z < shield_high) & rounded
    canvas.paint(shield, to_ramp(0.55 + 0.2 * (across < 0), RAMPS["gorse"]))
    chevron = shield & (np.abs(z - (shield_low + 4 + 0.9 * (7 - np.abs(across)))) < 1.8)
    canvas.paint(chevron, to_ramp(0.25 + 0.2 * (across < 0), RAMPS["iron"]))
    # Le pignon : un œil-de-bœuf, les gradins couverts de pierre, le toit d'ardoise derrière.
    oculus_z = GATE_WALL + 30
    ring = facade & (np.abs(np.hypot(across, z - oculus_z) - 7) < 2.2)
    canvas.paint(ring, to_ramp(0.72 + 0.1 * (across < 0), RAMPS["stone"]))
    glass = facade & (np.hypot(across, z - oculus_z) < 5)
    canvas.paint(glass, to_ramp(0.25 + 0.4 * ((across < 0) & (z > oculus_z)), RAMPS["glazed"]))
    steps_top = hit.top & (hit.y >= facade_y - GABLE_DEPTH)
    canvas.paint(steps_top, to_ramp(0.86 + 0.06 * (hit.y < facade_y - 5), RAMPS["stone"]), normal=UP, height=np.minimum(z, 255))
    roof = hit.top & (hit.y < facade_y - GABLE_DEPTH)
    rows = np.floor((facade_y - hit.y) / 5)
    slate_tone = rng.uniform(-1, 1, 4096)[((rows * 31 + np.floor((np.abs(across) + 3 * (rows % 2)) / 7)) % 4096).astype(int)]
    slate = 0.36 + 0.6 * (light - 0.35) + 0.05 * slate_tone - 0.1 * ((facade_y - hit.y) % 5 < 1)
    canvas.paint(roof, to_ramp(slate, RAMPS["slate"]), normal=hit.normal, height=np.minimum(z, 255))
    canvas.paint(hit.solid & (np.abs(across) < 2) & (z > GATE_WALL + GABLE_STEP_RISE * GABLE_STEPS + 1), RAMPS["iron"][2])
    # D30 : la patine. Le pied dans l'eau du fossé, de part et d'autre du passage : la vase, la laisse claire ; du
    # lierre qui pend de la corniche à gauche de l'écu ; une fissure en escalier dans la brique, au-dessus de l'épaule
    # droite de l'arche.
    sides = facade & (np.abs(across) >= ARCH_HALF + 8)
    silt_and_tide(canvas, sides, z, SILT_LOW + SILT_RISE * noise_2d(canvas, SILT_GRAIN, canvas.height_px, 965))
    patina = np.random.default_rng(967)
    hanging = GATE_WALL - 6 - z                                   # le lierre pend : sa « hauteur » se compte vers le bas
    leaves, stems = climbing_ivy(across, hanging, -patina.uniform(24, 50, 3), 0, patina)
    paint_leaves(canvas, across, hanging, leaves, stems, facade & ~stone & (hanging >= 0))
    crack = stair_crack(across, z, 50.0, int((ARCH_SPRING + 28) // COURSE), 6, patina)
    canvas.paint(facade & crack & ~stone, np.array(CRACK), normal=FACADE_NORMAL, height=np.minimum(z + 1, 255))
    # La herse relevée : ses dents de fer dépassent sous la voûte, dans le jour du passage.
    screen_z = facade_y - canvas.ys
    teeth_band = (np.abs(canvas.xs - centre_x) < ARCH_HALF - 3) & (screen_z < arch_floor(canvas.xs - centre_x)) \
        & (screen_z >= arch_floor(canvas.xs - centre_x) - 11) & ~hit.solid
    bars = teeth_band & (((canvas.xs - centre_x) % 9 < 2) | (np.abs(screen_z - (arch_floor(canvas.xs - centre_x) - 5)) < 1))
    canvas.paint(bars, to_ramp(0.3 + 0.5 * ((canvas.xs - centre_x) % 9 < 1), RAMPS["iron"]))
    canvas.paint(teeth_band & ~bars & (screen_z >= arch_floor(canvas.xs - centre_x) - 3), RAMPS["iron"][0])
    gate_lantern(canvas, round(centre_x) + SOUTH_LANTERN[0], round(facade_y) - SOUTH_LANTERN[1], facade_y + 1)
    finish(canvas, round(facade_y), warmth=0.06, coolness=0.1, contact=3)
    outline(canvas, canvas.rgba[..., 3] > 0)


VAULT_ALPHA = 0.55                   # l'ombre du passage : elle assombrit le sol de plus de moitié


def gate_vault(canvas):
    """L'ombre sous la voûte, sur le sol du passage (4 × 2 cases), plus dense au milieu et contre les piédroits ;
    posée avant le héros, elle ne le cache pas. Une couleur prémultipliée par sa transparence (le moteur)."""
    across = (canvas.xs + 0.5 - canvas.width_px / 2) / (canvas.width_px / 2)
    depth = (canvas.ys + 0.5) / canvas.height_px                 # 0 au nord, 1 à l'entrée sud
    alpha = VAULT_ALPHA * (0.75 + 0.25 * np.abs(across) ** 3) * (1 - 0.35 * depth ** 2)
    shadow = np.array([30.0, 26.0, 58.0])
    canvas.rgba[..., :3] = np.round(shadow[None, None] * alpha[..., None]).astype(np.uint8)
    canvas.rgba[..., 3] = np.round(alpha * 255).astype(np.uint8)


# Le pont de pierre des portes : un tablier de pavés de grès en rangs, et un parapet bas de pierre sur chaque bord
# qui donne sur l'eau (src/rendu/pose.js, la rambarde d'un ouvrage).
PARAPET_HEIGHT = 14                  # en points
PARAPET_WIDTH = 8


def stone_bridge(canvas):
    ys, xs = canvas.ys, canvas.xs
    row = np.floor(ys / 6).astype(int)
    pos = (xs + 4 * (row % 2)) % 8
    joint = (ys % 6 == 5) | (pos == 7)
    tone = np.random.default_rng(971).uniform(-1, 1, 64)[((row % 8) * 8 + np.floor((xs + 4 * (row % 2)) / 8) % 8).astype(int)]
    wear = fbm(canvas, 16, 16, 973)
    value = np.where(joint, 0.38, 0.62 + 0.08 * tone + 0.1 * (wear - 0.5) + 0.06 * (ys % 6 == 0) - 0.05 * (pos == 0))
    canvas.paint(np.ones(xs.shape, bool), to_ramp(value, RAMPS["cobble"]), normal=UP, height=0)
    moss = joint & (noise_2d(canvas, 5, 5, 977) > 0.7)
    canvas.paint(moss, to_ramp(np.full(xs.shape, 0.5), RAMPS["algae"]))


def stone_bridge_rail(canvas):
    """Un pan de parapet d'une case : sa couvertine vue d'en haut, et sa face sud (cachée par le pan suivant)."""
    ys, xs = canvas.ys, canvas.xs
    foot = canvas.height_px
    face = ys >= foot - PARAPET_HEIGHT
    across = (xs + 0.5) / canvas.width_px
    top_value = 0.84 - 0.18 * across + 0.04 * (noise_2d(canvas, 3, 6, 981) - 0.5) - 0.2 * (ys % 16 == 15)
    canvas.paint(~face, to_ramp(top_value, RAMPS["stone"]), normal=UP, height=PARAPET_HEIGHT)
    up = foot - 1 - ys
    face_value = 0.6 - 0.12 * across - 0.16 * (up % 7 == 6) + 0.1 * (up == PARAPET_HEIGHT - 1) - 0.12 * (up < 3)
    canvas.paint(face, to_ramp(face_value, RAMPS["stone"]), normal=FACADE_NORMAL, height=up + 1)
    outline(canvas, canvas.rgba[..., 3] > 0)


RAIL_CELLS_W = (PARAPET_WIDTH + 2) / CELL
RAIL_CELLS_H = (CELL + PARAPET_HEIGHT) / CELL
GATE_W, GATE_H, _, (GATE_ANCHOR_X, GATE_ANCHOR_Y) = gate_frame()

PIECES = [
    Piece("marsh_gate_south", GATE_W, GATE_H, GATE_ANCHOR_X, GATE_ANCHOR_Y, False, gate_south,
          lamp=lantern_lamp(SOUTH_LANTERN)),
    Piece("marsh_gate_south_vault", PASSAGE_CELLS, 2, PASSAGE_CELLS / 2, 0, False, gate_vault),
    Piece("marsh_stone_bridge", 1, 1, 0, 0, True, stone_bridge),
    Piece("marsh_stone_bridge_rail", RAIL_CELLS_W, RAIL_CELLS_H, RAIL_CELLS_W / 2, RAIL_CELLS_H, False, stone_bridge_rail),
]
