"""Les sols bâtis du marais audomarois (lot 2 ; cahier, « La variété des surfaces planes »). Sols à parité (D20), dont
chaque pierre, brique ou planche est entière ou absente (les outils des pavés : art/pieces/marsh_paving.py).

- Les briques en épi des ruelles (posées au lot 5) : des briques rouges en chevrons, le joint de mortier gris.
- Les dalles de pierre, humeur des cours (D20) : de grandes dalles plates en rangs ; là où il n'y en a pas, la cour
  pavée posée dessous se voit.
- Les planches des pontons (posées au lot 4) : des planches d'est en ouest, le fil du bois, les clous, la fente
  sombre entre deux planches.
"""
import numpy as np
from kit.canvas import noise_2d, shift, to_ramp, to_ramps
from kit.charter import CELL, RAMPS
from kit.terrain import EDGE, interior_points, terrain_pieces
from pieces.marsh_mud import boot_print
from pieces.marsh_paving import (MARK_KINDS, MARK_SHARES, YARD_WEIGHTS, laid, paint_stones, row_layout, stone_composite,
                                stone_details, surface_mark)
from pieces.opal_ground import drifting_noise

BRICK_UNIT = 4                         # une brique fait 2 × 1 unités : 8 × 4 points
BRICK_RAMPS = [RAMPS["brick"], RAMPS["roof_tile"], RAMPS["earth_red"]]
SLAB_RAMPS = [RAMPS["cobble"], RAMPS["stone"], RAMPS["sandstone_blue"]]
WOOD_RAMPS = [RAMPS["wood"], RAMPS["oak"], RAMPS["oak"]]


def herringbone_layout(canvas, unit=BRICK_UNIT):
    """Les briques en épi : une couchée, une debout, en escaliers. Sur la grille des unités, la classe (x - y) mod 4
    dit tout : 0 et 1, les deux moitiés d'une brique couchée ; 3 et 2, les deux moitiés d'une brique debout. Le
    motif revient toutes les 8 unités dans les deux sens : 32 points, une case."""
    grid_x, grid_y = canvas.xs.astype(int) // unit, canvas.ys.astype(int) // unit
    kind = (grid_x - grid_y) % 4
    lying = kind <= 1
    start_x = np.where(kind == 1, grid_x - 1, grid_x)
    start_y = np.where(kind == 2, grid_y - 1, grid_y)
    period = CELL // unit
    stone_id = ((start_x % period) * period + start_y % period) * 2 + lying
    local_x, local_y = canvas.xs - start_x * unit, canvas.ys - start_y * unit
    length_x, length_y = np.where(lying, 2 * unit, unit), np.where(lying, unit, 2 * unit)
    stone_u = (local_x + 0.5) / length_x * 2 - 1
    stone_v = (local_y + 0.5) / length_y * 2 - 1
    joint = (local_x < 1) | (local_y < 1)
    return stone_id, stone_u, stone_v, joint


def slab_layout(canvas):
    """Les dalles : deux rangs par case, des dalles de 14 et 18 points, décalées d'un rang à l'autre."""
    return row_layout(canvas, row=16, widths=((14, 18), (18, 14)), shifts=(0, 9))


def plank_layout(canvas):
    """Les planches : quatre par case, de longueurs inégales, les bouts décalés d'une planche à l'autre."""
    return row_layout(canvas, row=8, widths=((20, 12), (12, 20), (26, 6), (9, 23)), shifts=(0, 5, 13, 22))


def draw_herringbone(canvas, mask, material):
    layout = herringbone_layout(canvas)
    bricks, inside = laid(canvas, layout, mask, seed=811)
    canvas.paint((inside > EDGE) & ~bricks, RAMPS["stone"][2], normal=(0.0, 0.0, 1.0), height=0)   # le mortier du bord
    paint_stones(canvas, layout, bricks, BRICK_RAMPS, 812, RAMPS["stone"], moss=0.82, bulge=0.6, tone_seed=813 + material)


def draw_slabs(canvas, mask, material):
    # Les dalles seules, jugées sur les poids de coins de la cour (YARD_WEIGHTS) : la cour est toujours posée dessous
    # (D20, humeur), là où une dalle manque on la voit, sans liseré ; et aucune dalle ne sort de la cour.
    layout = slab_layout(canvas)
    slabs, _ = laid(canvas, layout, mask, seed=YARD_WEIGHTS)
    paint_stones(canvas, layout, slabs, SLAB_RAMPS, 832, RAMPS["fen_earth"], moss=0.7, bulge=0.45, tone_seed=833 + material)


def paint_planks(canvas, layout, where, seed, tone_seed):
    """Des planches : le fil du bois le long de la planche, son ton, l'arête du haut au soleil et celle du bas dans
    l'ombre, les bouts plus sombres, deux clous à chaque bout ; la fente noire entre deux planches."""
    stone_id, stone_u, stone_v, joint = layout
    rng = np.random.default_rng(tone_seed)
    tones, hues = rng.uniform(-0.08, 0.08, 64), rng.uniform(0, 1, 64)
    grain = drifting_noise(canvas, 9, 1, seed) + 0.5 * drifting_noise(canvas, 4, 1, seed + 1)
    value = (0.42 + tones[stone_id % 64] + 0.18 * (grain - 0.75) + 0.12 * (stone_v < -0.55) - 0.14 * (stone_v > 0.6)
             - 0.08 * (np.abs(stone_u) > 0.86))
    canvas.paint(where & ~joint, to_ramps(value, WOOD_RAMPS, hues[stone_id % 64], steps=5, substeps=5),
                 normal=(0.0, 0.0, 1.0), height=1)
    canvas.paint(where & joint, RAMPS["mud"][0], normal=(0.0, 0.0, 1.0), height=0)
    nails = where & ~joint & (np.abs(np.abs(stone_u) - 0.8) < 0.09) & (np.abs(np.abs(stone_v) - 0.4) < 0.3)
    canvas.paint(nails, RAMPS["iron"][0])
    canvas.paint(shift(nails, -1, 0) & nails, RAMPS["iron"][2])


def draw_planks(canvas, mask, material):
    layout = plank_layout(canvas)
    planks, inside = laid(canvas, layout, mask, seed=851)
    # Sous une planche absente, la poutre sombre du ponton : le bord du carreau est celui du poids des coins, le même
    # que voit le voisin (une planche qui touche deux bords dépend de deux voisins, sa présence ne peut pas les suivre).
    beam = (inside > EDGE) & ~planks
    canvas.paint(beam, to_ramp(0.3 + 0.3 * noise_2d(canvas, 6, 2, 854), RAMPS["wood"][:3]), normal=(0.0, 0.0, 1.0), height=0)
    paint_planks(canvas, layout, planks, 852, 853 + material)


def plank_details(canvas, labels, side):
    rng = np.random.default_rng(860 + 8 * labels + side)
    where = np.ones((canvas.height_px, canvas.width_px), bool)
    x, y = interior_points(861 + 8 * labels + side, 1, margin=9)[0]
    kind = rng.choice(["moss", "boot", "knot", "rope"], p=[0.3, 0.25, 0.25, 0.2])
    if kind == "moss":                                   # la mousse dans la fente, qui déborde sur le bois
        moss = (np.hypot(canvas.xs - x, (canvas.ys - y) * 2) < 4) & (noise_2d(canvas, 1, 1, 862 + 8 * labels + side) > 0.35)
        canvas.paint(moss & where, to_ramp(noise_2d(canvas, 2, 2, 863 + side), RAMPS["fen"][2:7]), height=1)
    elif kind == "boot":                                 # une botte mouillée, plus sombre sur le bois
        boot_print(canvas, x, y, where)
    elif kind == "knot":                                 # un nœud du bois, cerné du fil qui le contourne
        ring = np.hypot((canvas.xs + 0.5 - x) / 3.2, (canvas.ys + 0.5 - y) / 1.6)
        canvas.paint((ring <= 1) & where, RAMPS["wood"][3])
        canvas.paint((ring <= 0.55) & where, RAMPS["wood"][1])
        canvas.paint((ring <= 0.25) & where, RAMPS["wood"][0])
    else:                                                # un bout de corde enroulée
        coil = np.abs(np.hypot(canvas.xs + 0.5 - x, (canvas.ys + 0.5 - y) * 1.4) - 2.5) < 0.8
        canvas.paint(coil & where, to_ramp(0.55 - 0.1 * (canvas.ys - y), RAMPS["straw"]), height=2)
        canvas.paint(shift(coil, 1, 1) & ~coil & where, RAMPS["mud"][0])


def herringbone_details(canvas, labels, side):
    stone_details(herringbone_layout, BRICK_RAMPS)(canvas, labels, side)


def slab_details(canvas, labels, side):
    """Une dalle est trop grande pour tenir au cœur du carreau : ses détails sont posés dessus — une tache de
    lichen, une fêlure, une flaque, une touffe dans le joint."""
    rng = np.random.default_rng(840 + 8 * labels + side)
    where = np.ones((canvas.height_px, canvas.width_px), bool)
    x, y = interior_points(841 + 8 * labels + side, 1, margin=10)[0]
    surface_mark(canvas, rng.choice(MARK_KINDS, p=MARK_SHARES), x, y, labels, side, rng, where)


PIECES = (terrain_pieces("marsh_herringbone", draw_herringbone, corners=True, details=herringbone_details,
                         composite=stone_composite(herringbone_layout))
          + terrain_pieces("marsh_slabs", draw_slabs, corners=True, details=slab_details, composite=stone_composite(slab_layout),
                           mood_of="marsh_yard")
          + terrain_pieces("marsh_planks", draw_planks, corners=True, details=plank_details,
                           composite=stone_composite(plank_layout)))
