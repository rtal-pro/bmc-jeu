"""Les chemins et les terres du marais audomarois (lot 2 ; cahier, « La variété des surfaces planes »). Sols à
parité (D20).

- Le chemin de terre du marais : une terre battue plus sombre et plus verte que celle de la côte, tassée par les pas
  et les roues, des cailloux rares, de la mousse ; ses pleins portent des flaques, des traces, une touffe, une
  feuille de saule. L'herbe qui le borde passe par-dessus son bord (levels/marsh/tileset.js : elle est posée après).
- Le chemin herbeux, son humeur (D20) : l'herbe reprend la terre, les ornières gardent l'eau.
- La terre noire des potagers : des sillons d'est en ouest, des semis ; coupée net à la bêche (D24) — son bord suit
  la case, droit, une lèvre de terre retournée le long de la coupe.
- La terre battue du chemin de ronde : pâle, gravillonnée de grès et de silex.
"""
import numpy as np
from kit.canvas import noise_2d, shift, to_ramp, to_ramps
from kit.charter import RAMPS
from kit.terrain import bump_normal, corner_weight, interior_points, mood_cover, stamp, terrain_pieces, varied
from pieces.marsh_meadows import FEN_RAMPS, grass_clump
from pieces.marsh_mud import bird_tracks, boot_print, pebble, puddle
from pieces.opal_ground import drifting_fbm, drifting_noise, lighting

ROUGHNESS = 0.1
PATH_REACH = 0.3                      # le chemin s'étend jusque-là sous l'herbe qui le borde
GRASS_BLADES = 0.2                     # la part de la terre du chemin herbeux où pousse un brin d'herbe
EARTH_RAMPS = [RAMPS["silt"], RAMPS["fen_earth"], RAMPS["earth"]]
EARTH_GRAINS = (("fen_earth", 0.1, 0.02), ("silt", -0.04, 0.015), ("earth_red", 0.05, 0.008), ("fen_warm", 0.06, 0.006))
FURROW = 8                            # l'écart des sillons des potagers, en points (quatre par case)
CUT_ROUGHNESS = 0.02                  # la terre bêchée : son bord ne bouge que d'un demi-point autour de la case
CUT_REACH = 0.5                       # … et s'arrête au bord de sa case, sans déborder sur l'herbe voisine
CUT_LIP = 0.14                        # la largeur de la lèvre de terre retournée, en poids de coin (un peu plus de 4 points)
GARDEN_RAMPS = [RAMPS["mud"], RAMPS["fen_earth"], RAMPS["mud"]]
GARDEN_GRAINS = (("earth", 0.1, 0.015), ("silt", 0.05, 0.015))
WALK_RAMPS = [RAMPS["fen_earth"], RAMPS["sandstone"], RAMPS["earth"]]
WALK_GRAINS = (("stone", 0.05, 0.02), ("sandstone_rust", 0.0, 0.01))


def earth_drawer(seed, ramps, base, spread, grains, reach=PATH_REACH, mood=False, overlay=None, weights=None, cut=False):
    """La recette d'une terre battue du marais : des bosses douces (les pas, les roues), le grain, la mousse dans les
    creux, des grains de couleur clairsemés (`grains` : rampe, écart de valeur, part). `mood` : une humeur du chemin
    (D20), au bord fondu dans le chemin posé dessous ; `weights` est alors la graine des poids de coins du chemin.
    `cut` : une terre bêchée (D24), au bord droit sur celui de la case, une lèvre de terre retournée le long de la
    coupe, l'ombre de la coupe au ras de l'herbe. `overlay(canvas, earth, field, value, material)` peint le reste."""
    def draw(canvas, mask, material):
        if cut:
            reach_here = CUT_REACH
            inside, _, _ = corner_weight(canvas, mask, CUT_ROUGHNESS, seed=weights or seed)
        else:
            reach_here = reach
            inside, _, _ = corner_weight(canvas, mask, ROUGHNESS, seed=weights or seed)
        earth = mood_cover(canvas, inside, seed + 9, floor=reach_here) if mood else inside > reach_here
        field = lambda make, field_seed: varied(canvas, make, field_seed, material)
        height = field(lambda grain_seed: 0.6 * drifting_fbm(canvas, 11, 11, grain_seed)
                       + 0.5 * drifting_fbm(canvas, 3, 3, grain_seed + 1), seed + 1)
        normal = bump_normal(height, 1.8)
        light = lighting(normal)
        grain = field(lambda grain_seed: drifting_noise(canvas, 1, 1, grain_seed), seed + 2)
        value = base + spread * light + 0.06 * (grain - 0.5)
        if cut:                                                                     # la coupe, puis la lèvre
            across = np.clip((inside - CUT_REACH) / CUT_LIP, 0, 1)
            value += 0.16 * np.sin(np.pi * np.clip(across * 1.6 - 0.35, 0, 1)) - 0.22 * (across < 0.22)
        elif not mood:
            value -= 0.18 * np.clip((reach + 0.1 - inside) / 0.1, 0, 1)             # la terre qui s'effrite au bord
        moss = field(lambda grain_seed: drifting_fbm(canvas, 9, 9, grain_seed), seed + 3)
        hue = 0.62 - 0.45 * (light - 0.5) - 0.5 * np.clip(moss - 0.55, 0, 1) * 2
        colours = to_ramps(value, ramps, hue, steps=6, substeps=6)
        lottery = field(lambda grain_seed: drifting_noise(canvas, 1, 1, grain_seed), seed + 4)
        floor = 0.0
        for ramp, offset, share in grains:                                          # des grains de couleur
            chosen = earth & (lottery >= floor) & (lottery < floor + share)
            colours[chosen] = to_ramp(value + offset, RAMPS[ramp], 6)[chosen]
            floor += share
        canvas.paint(earth, colours, normal=normal)
        if overlay:
            overlay(canvas, earth, field, value, material)
        # Pas de cailloux posés ici : au même endroit dans chaque carreau, ils dessinaient la grille. Ils sont dans
        # les détails des pleins, qui changent d'un carreau à l'autre (D20).
    return draw


def grass_patches(canvas, earth, field, value, material):
    """Le chemin herbeux : des brins d'herbe dressés partout dans la terre ; les touffes sont dans les détails, qui
    changent d'une case à l'autre. Une plaque d'herbe peinte dans le carreau reviendrait à chaque case et dessinerait
    la grille (test_marsh_grounds_hide_the_grid) ; tirée par la matière des coins, elle fait des carrés."""
    grass = earth & (field(lambda grain_seed: drifting_noise(canvas, 1, 3, grain_seed), 520) > 1 - GRASS_BLADES)
    tone = value + 0.12 * (field(lambda grain_seed: drifting_noise(canvas, 2, 5, grain_seed), 521) - 0.5)
    hue = field(lambda grain_seed: drifting_fbm(canvas, 9, 9, grain_seed), 522)
    canvas.paint(grass, to_ramps(tone + 0.05, FEN_RAMPS, hue, steps=4, substeps=4), normal=(0.0, 0.0, 1.0), height=1)


def furrows(canvas, earth, field, value, material):
    """La terre noire des potagers : des sillons d'est en ouest (le haut de la butte au soleil, le creux sombre) et
    des mottes émiettées. Les sillons passent d'un carreau à l'autre."""
    wobble = 1.2 * (field(lambda grain_seed: drifting_fbm(canvas, 16, 8, grain_seed), 541) - 0.5)
    ridge = np.cos((canvas.ys + 0.5 + wobble) / FURROW * 2 * np.pi)
    slope = -np.sin((canvas.ys + 0.5 + wobble) / FURROW * 2 * np.pi)
    tone = value + 0.16 * ridge - 0.08 * slope
    canvas.paint(earth, to_ramps(tone, GARDEN_RAMPS, field(lambda grain_seed: drifting_fbm(canvas, 8, 8, grain_seed), 542),
                                 steps=6, substeps=6), normal=np.stack([np.zeros_like(slope), 0.5 * slope, np.ones_like(slope)], -1))
    crumbs = earth & (field(lambda grain_seed: noise_2d(canvas, 1, 1, grain_seed), 543) > 0.9) & (ridge > -0.2)
    canvas.paint(crumbs, to_ramp(tone + 0.2, RAMPS["fen_earth"], 6), height=1)


def gravel(canvas, earth, field, value, material):
    """La terre battue du chemin de ronde : du gravier de grès et de silex tassé, chaque grain avec son ombre."""
    stones = earth & (field(lambda grain_seed: noise_2d(canvas, 1, 1, grain_seed), 561) > 0.86)
    pick = field(lambda grain_seed: noise_2d(canvas, 1, 1, grain_seed), 562)
    canvas.paint(shift(stones, 1, 1) & earth & ~stones, RAMPS["fen_earth"][2])
    canvas.paint(stones & (pick < 0.5), to_ramp(value + 0.15, RAMPS["sandstone"], 5), height=1)
    canvas.paint(stones & (pick >= 0.5), to_ramp(value, RAMPS["cobble"], 5), height=1)


PATH_SEED = 501                        # la graine du chemin de terre, et des poids de coins de son humeur
draw_path = earth_drawer(PATH_SEED, EARTH_RAMPS, 0.3, 0.45, EARTH_GRAINS)


def path_details(canvas, labels, side):
    rng = np.random.default_rng(530 + 8 * labels + side)
    where = np.ones((canvas.height_px, canvas.width_px), bool)
    x, y = interior_points(531 + 8 * labels + side, 1, margin=9)[0]
    kind = rng.choice(["puddle", "boots", "birds", "tuft", "leaf", "pebbles"], p=[0.2, 0.15, 0.1, 0.2, 0.15, 0.2])
    if kind == "puddle":
        puddle(canvas, x, y, where, width=float(rng.uniform(3.5, 6)), height=float(rng.uniform(1.8, 2.8)), seed=60 + labels)
    elif kind == "boots":
        boot_print(canvas, x - 3, y + 2, where)
        boot_print(canvas, x + 3, y - 3, where)
    elif kind == "birds":
        bird_tracks(canvas, x - 4, y + 2, where)
    elif kind == "tuft":
        grass_clump(canvas, x, y, where, rng, size=3)
    elif kind == "leaf":
        willow_leaf(canvas, x, y, where, rng)
    else:
        for offset_x, offset_y in ((0, 0), (4, 1), (2, 4)):
            pebble(canvas, x + offset_x, y + offset_y, where, RAMPS["cobble"], size=1)


def willow_leaf(canvas, x, y, where, rng):
    """Une ou deux feuilles de saule tombées : longues et fines, vert argenté dessus, la nervure claire."""
    leaf = RAMPS["scrub"]
    for count in range(1 + int(rng.integers(0, 2))):
        slope = rng.choice([-1, 1])
        for step in range(6):
            for (dx, dy), spot in stamp(canvas, x + step + 3 * count, y + (step * slope) // 3 + 2 * count, [(0, 0), (0, 1)]).items():
                canvas.paint(spot & where, leaf[4 + (dy == 0) + (step in (2, 3) and dy == 0)])


def track_details(canvas, labels, side):
    rng = np.random.default_rng(525 + 8 * labels + side)
    where = np.ones((canvas.height_px, canvas.width_px), bool)
    x, y = interior_points(526 + 8 * labels + side, 1, margin=9)[0]
    kind = rng.choice(["puddle", "hooves", "tuft", "pebbles"], p=[0.35, 0.25, 0.25, 0.15])
    if kind == "puddle":                                 # l'eau qui reste dans l'ornière, longue et étroite
        puddle(canvas, x, y, where, width=float(rng.uniform(5, 7.5)), height=float(rng.uniform(1.4, 2)), seed=70 + labels)
    elif kind == "hooves":
        for step_x, step_y in ((0, 0), (5, 2), (2, 5)):
            for (dx, dy), spot in stamp(canvas, x + step_x, y + step_y, [(0, 0), (1, 0), (0, 1), (2, 1)]).items():
                canvas.paint(spot & where, RAMPS["mud"][2 + (dy == 0)])
    elif kind == "tuft":
        grass_clump(canvas, x, y, where, rng, size=4)
    else:
        for offset_x, offset_y in ((0, 0), (3, 2)):
            pebble(canvas, x + offset_x, y + offset_y, where, RAMPS["cobble"], size=1)


def sprout(canvas, x, y, where):
    """Une jeune pousse : deux feuilles en V, vert tendre, la tige plus sombre."""
    for (dx, dy), spot in stamp(canvas, x, y, [(0, 0), (0, -1), (-1, -2), (1, -2), (-2, -2), (2, -3)]).items():
        canvas.paint(spot & where, RAMPS["fen"][3 if dy > -2 else 6 if dx < 0 else 5], height=1 - dy)


def garden_details(canvas, labels, side):
    rng = np.random.default_rng(545 + 8 * labels + side)
    where = np.ones((canvas.height_px, canvas.width_px), bool)
    x, y = interior_points(546 + 8 * labels + side, 1, margin=9)[0]
    y = y - y % FURROW + 1                               # sur le haut d'une butte
    kind = rng.choice(["row", "weed", "stone", "worm"], p=[0.5, 0.2, 0.15, 0.15])
    if kind == "row":                                    # un rang de semis, le long du sillon
        for step in range(int(rng.integers(3, 5))):
            sprout(canvas, x - 6 + 4 * step, y, where)
    elif kind == "weed":
        grass_clump(canvas, x, y, where, rng, size=3)
    elif kind == "stone":
        pebble(canvas, x, y, where, RAMPS["stone"], size=2)
        pebble(canvas, x + 4, y + 1, where, RAMPS["cobble"], size=1)
    else:                                                # un ver de terre, rose sur la terre noire
        for (dx, dy), spot in stamp(canvas, x, y, [(0, 0), (1, 0), (2, 1), (3, 1), (4, 0), (5, 0), (6, 1), (7, 1),
                                                    (0, 1), (4, 1)]).items():
            canvas.paint(spot & where, RAMPS["earth_red"][4 + (dx % 2)], height=1)


def wall_walk_details(canvas, labels, side):
    rng = np.random.default_rng(565 + 8 * labels + side)
    where = np.ones((canvas.height_px, canvas.width_px), bool)
    x, y = interior_points(566 + 8 * labels + side, 1, margin=9)[0]
    kind = rng.choice(["pebbles", "tuft", "puddle", "boots"], p=[0.35, 0.3, 0.15, 0.2])
    if kind == "pebbles":
        pebble(canvas, x, y, where, RAMPS["sandstone"], size=2)
        pebble(canvas, x + 4, y + 2, where, RAMPS["cobble"], size=1)
    elif kind == "tuft":
        grass_clump(canvas, x, y, where, rng, size=3)
    elif kind == "puddle":
        puddle(canvas, x, y, where, width=3.5, height=1.8, seed=80 + labels)
    else:
        boot_print(canvas, x - 3, y + 2, where)
        boot_print(canvas, x + 3, y - 3, where)


PIECES = (terrain_pieces("marsh_path", draw_path, corners=True, details=path_details)
          + terrain_pieces("marsh_track", earth_drawer(515, EARTH_RAMPS, 0.32, 0.42, EARTH_GRAINS, mood=True,
                                                       overlay=grass_patches, weights=PATH_SEED), corners=True, details=track_details,
                           mood_of="marsh_path")
          + terrain_pieces("marsh_garden_soil", earth_drawer(540, GARDEN_RAMPS, 0.14, 0.4, GARDEN_GRAINS, overlay=furrows, cut=True),
                           corners=True, details=garden_details)
          + terrain_pieces("marsh_wall_walk", earth_drawer(560, WALK_RAMPS, 0.42, 0.42, WALK_GRAINS, overlay=gravel),
                           corners=True, details=wall_walk_details))
