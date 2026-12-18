"""Les sols humides du marais audomarois (lot 2 ; cahier, « La variété des surfaces planes »). Sols à parité (D20).

- Le sol de roselière : la vase noire au pied des roseaux, jonchée de tiges couchées couleur paille, des pousses.
- Le sous-bois de saules : une terre sombre sous une litière de feuilles étroites, vert d'argent, jaunes et brunes.
- La gadoue sèche craquelée, humeur de la gadoue (D20) : des plaques pâles qui se recourbent, séparées de fentes
  sombres ; une plaque est entière ou absente (le tracé des pavés de art/pieces/marsh_paving.py), et là où il n'y en
  a pas, la gadoue posée dessous se voit : la boue sèche par taches.
"""
import numpy as np
from kit.canvas import noise_2d, shift, to_ramp, to_ramps
from kit.charter import RAMPS
from kit.terrain import EDGE, FULL, corner_weight, interior_points, stamp, terrain_pieces, varied
from pieces.marsh_earth import willow_leaf
from pieces.marsh_meadows import grass_clump, speckles
from pieces.marsh_mud import ROUGHNESS as MUD_ROUGHNESS
from pieces.marsh_mud import MUD_WEIGHTS, bird_tracks, boot_print, glossy_ground, pebble, root, sheen, stubble
from pieces.marsh_paving import laid, paint_stones, stone_composite, voronoi_layout
from pieces.opal_ground import drifting_fbm, drifting_noise, soft_shadow

ROUGHNESS = 0.12
REED_RAMPS = [RAMPS["mud"], RAMPS["silt"], RAMPS["fen_earth"]]
LITTER_RAMPS = (("scrub", 0.35), ("fen_warm", 0.3), ("earth", 0.2), ("oak", 0.15))
DRY_MUD = [RAMPS["fen_earth"], RAMPS["fen_earth"], RAMPS["sandstone"]]


def plate_layout(canvas):
    """Les plaques de boue sèche : un tracé de Voronoï plus serré et aux fentes plus larges que les cours pavées."""
    return voronoi_layout(canvas, count=16, seed=711, joint_width=1.0)


def draw_reed_ground(canvas, mask, material):
    inside, _, _ = corner_weight(canvas, mask, ROUGHNESS, seed=701)
    ground = inside > EDGE
    field = lambda make, field_seed: varied(canvas, make, field_seed, material)
    _, normal, light = glossy_ground(canvas, field, 702, 0.0, 1.0, 0.6)
    value = 0.08 + 0.5 * light
    hue = 0.35 + 0.5 * (field(lambda grain_seed: drifting_fbm(canvas, 8, 8, grain_seed), 703) - 0.5)
    canvas.paint(ground, to_ramps(value, REED_RAMPS, hue, steps=6, substeps=6), normal=normal)
    # Les tiges couchées : des traits fins, cassés, couchés d'est en ouest par le vent ; paille ternie par la vase,
    # leur ombre d'un point dessous.
    lying = ground & (field(lambda grain_seed: drifting_noise(canvas, 6, 1, grain_seed), 704) > 0.9)
    lying &= field(lambda grain_seed: noise_2d(canvas, 2, 1, grain_seed), 705) > 0.3
    canvas.paint(shift(lying, 1, 0) & ground & ~lying, RAMPS["mud"][1])
    stem = to_ramps(0.1 + 0.4 * light, [RAMPS["straw"], RAMPS["fen_earth"][3:]], 0.3 + 0.5 * noise_2d(canvas, 4, 1, 708),
                    steps=4, substeps=4)
    canvas.paint(lying, stem, height=1)
    shoots = ground & ~lying & speckles(canvas, field, 706, 0.03)
    canvas.paint(shoots, to_ramp(0.2 + 0.5 * light, RAMPS["fen_cool"][2:], substeps=4), height=1)
    sheen(canvas, field, light, ground & ~lying, 707, threshold=0.72)
    if mask != FULL:
        soft_shadow(canvas, shift(ground, 1, 0) & ~ground)


def cattail_head(canvas, x, y, where):
    """Un épi de massette tombé : un cylindre brun velouté, le reflet au-dessus, la tige paille qui dépasse."""
    for (dx, dy), spot in stamp(canvas, x, y, [(ox, oy) for ox in range(5) for oy in range(2)]).items():
        canvas.paint(spot & where, RAMPS["oak"][1 + 2 * (dy == 0) + (dx == 1)], height=2)
    for spot in stamp(canvas, x + 5, y, [(0, 0), (1, 0), (2, 1), (3, 1)]).values():
        canvas.paint(spot & where, RAMPS["straw"][3], height=1)


def snail_shell(canvas, x, y, where):
    """Une coquille d'escargot vide : la spirale claire et sombre, le reflet."""
    shell = {(0, 0): 2, (1, 0): 3, (-1, 0): 1, (0, -1): 3, (1, -1): 4, (-1, -1): 2, (0, 1): 1, (1, 1): 2}
    for (dx, dy), spot in stamp(canvas, x, y, shell).items():
        canvas.paint(spot & where, RAMPS["shell"][shell[(dx, dy)]], height=2)


def reed_ground_details(canvas, labels, side):
    rng = np.random.default_rng(720 + 8 * labels + side)
    where = np.ones((canvas.height_px, canvas.width_px), bool)
    x, y = interior_points(721 + 8 * labels + side, 1, margin=10)[0]
    kind = rng.choice(["stubble", "cattail", "shell", "birds"], p=[0.4, 0.25, 0.15, 0.2])
    if kind == "stubble":
        stubble(canvas, x, y, where, rng, count=5)
    elif kind == "cattail":
        cattail_head(canvas, x - 4, y, where)
    elif kind == "shell":
        snail_shell(canvas, x, y, where)
    else:
        bird_tracks(canvas, x - 4, y + 2, where)


def draw_willow_floor(canvas, mask, material):
    inside, _, _ = corner_weight(canvas, mask, ROUGHNESS, seed=731)
    ground = inside > EDGE
    field = lambda make, field_seed: varied(canvas, make, field_seed, material)
    _, normal, light = glossy_ground(canvas, field, 732, 0.0, 1.0, 0.8)
    value = 0.1 + 0.45 * light
    hue = field(lambda grain_seed: drifting_fbm(canvas, 9, 9, grain_seed), 733)
    canvas.paint(ground, to_ramps(value, [RAMPS["mud"], RAMPS["fen_earth"], RAMPS["silt"]], hue, steps=6, substeps=5),
                 normal=normal)
    moss = ground & (field(lambda grain_seed: drifting_fbm(canvas, 9, 9, grain_seed), 734) > 0.66)
    canvas.paint(moss, to_ramp(0.15 + 0.45 * light, RAMPS["fen"][1:5], substeps=5))
    # La litière : des feuilles de deux points couchées d'est en ouest, chacune avec son ombre ; leur couleur suit un
    # bruit large (un tas de feuilles jaunes, un autre de feuilles brunes), pas un tirage point par point.
    leaves = ground & speckles(canvas, field, 735, 0.07)
    leaves |= ground & shift(leaves, 0, 1)
    canvas.paint(shift(leaves, 1, 0) & ground & ~leaves, RAMPS["mud"][1])
    pick = field(lambda grain_seed: drifting_fbm(canvas, 8, 8, grain_seed), 737)
    pick = np.clip((pick - pick.min()) / max(float(np.ptp(pick)), 1e-6), 0, 0.999)
    floor = 0.0
    for ramp_name, share in LITTER_RAMPS:
        chosen = leaves & (pick >= floor) & (pick < floor + share)
        canvas.paint(chosen, to_ramp(0.25 + 0.5 * light, RAMPS[ramp_name], substeps=5), height=1)
        floor += share
    if mask != FULL:
        soft_shadow(canvas, shift(ground, 1, 0) & ~ground)


def mushrooms(canvas, x, y, where, rng):
    """Deux ou trois petits champignons : le chapeau crème éclairé, l'ombre sous le chapeau, le pied pâle."""
    for index in range(int(rng.integers(2, 4))):
        cap_x, cap_y = x + 3 * index, y + int(rng.integers(-1, 2))
        for spot in stamp(canvas, cap_x, cap_y + 1, [(0, 0)]).values():
            canvas.paint(spot & where, RAMPS["shell"][3], height=1)
        for (dx, dy), spot in stamp(canvas, cap_x, cap_y, [(-1, 0), (0, 0), (1, 0), (0, -1)]).items():
            canvas.paint(spot & where, RAMPS["oak"][4 + (dy < 0) + (dx < 0)], height=2)


def willow_floor_details(canvas, labels, side):
    rng = np.random.default_rng(740 + 8 * labels + side)
    where = np.ones((canvas.height_px, canvas.width_px), bool)
    x, y = interior_points(741 + 8 * labels + side, 1, margin=10)[0]
    kind = rng.choice(["leaves", "mushrooms", "root", "fern"], p=[0.35, 0.2, 0.25, 0.2])
    if kind == "leaves":
        willow_leaf(canvas, x - 3, y, where, rng)
    elif kind == "mushrooms":
        mushrooms(canvas, x - 3, y, where, rng)
    elif kind == "root":
        root(canvas, x - 5, y, where, rng)
    else:
        grass_clump(canvas, x, y, where, rng, size=5)


def draw_cracked_mud(canvas, mask, material):
    # Les plaques seules, jugées sur les poids de coins de la gadoue (MUD_WEIGHTS) : la gadoue est toujours posée
    # dessous (D20, humeur), là où une plaque manque on la voit, sans liseré ; et aucune plaque ne sort de la gadoue.
    layout = plate_layout(canvas)
    plates, _ = laid(canvas, layout, mask, roughness=MUD_ROUGHNESS, seed=MUD_WEIGHTS)
    # Des plaques plates (un léger bombé) et des fentes brun sombre, pas noires : de la terre, pas des pavés.
    value = paint_stones(canvas, layout, plates, DRY_MUD, 713, RAMPS["fen_earth"], moss=0.86, bulge=0.3,
                         tone_seed=714 + material)
    # En séchant, la plaque se recourbe : son bord nord-ouest relevé prend la lumière, le sud-est retombe dans l'ombre.
    joint = layout[3]
    lit_rim = plates & ~joint & (shift(joint, 1, 0) | shift(joint, 0, 1))
    canvas.paint(lit_rim, to_ramp(np.clip(value + 0.1, 0, 1), RAMPS["fen_earth"][3:], substeps=6), height=2)
    # La poussière pâle déposée sur les plaques, par points.
    dust = plates & ~joint & (noise_2d(canvas, 1, 1, 715 + material) > 0.9)
    canvas.paint(dust, to_ramp(np.clip(value + 0.05, 0, 1), RAMPS["sandstone"][4:8], substeps=4))
    dark_rim = plates & ~joint & ~lit_rim & (shift(joint, -1, 0) | shift(joint, 0, -1))
    canvas.paint(dark_rim, to_ramp(np.clip(value - 0.2, 0, 1), RAMPS["fen_earth"][1:6], substeps=5))


def cracked_mud_details(canvas, labels, side):
    rng = np.random.default_rng(750 + 8 * labels + side)
    where = np.ones((canvas.height_px, canvas.width_px), bool)
    x, y = interior_points(751 + 8 * labels + side, 1, margin=10)[0]
    kind = rng.choice(["boot", "birds", "sprout", "pebble"], p=[0.3, 0.25, 0.3, 0.15])
    if kind == "boot":
        boot_print(canvas, x, y, where)
    elif kind == "birds":
        bird_tracks(canvas, x - 4, y + 2, where)
    elif kind == "sprout":                               # une herbe qui sort d'une fente
        grass_clump(canvas, x, y, where, rng, size=3)
    else:
        pebble(canvas, x, y, where, RAMPS["cobble"], size=1)


PIECES = (terrain_pieces("marsh_reed_ground", draw_reed_ground, corners=True, details=reed_ground_details)
          + terrain_pieces("marsh_willow_floor", draw_willow_floor, corners=True, details=willow_floor_details)
          + terrain_pieces("marsh_cracked_mud", draw_cracked_mud, corners=True, details=cracked_mud_details,
                           composite=stone_composite(plate_layout), mood_of="marsh_mud"))
