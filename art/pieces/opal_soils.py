"""Les sols de la Côte d'Opale, zone 2 (D131, jalon 2), en plus de ceux du premier village (opal_ground.py). Des sols à parité (D20) : 32 carreaux pleins,
jamais deux pareils côte à côte.

- La pelouse rase des falaises, humeur de l'herbe : broutée par le vent et le sel, piquée de thym et de lotier, des éclats de craie.
- La craie à nu, humeur de l'herbe : là où le bord du plateau s'use, le sol blanc perce, avec ses silex.
- Le sable mouillé, humeur du sable : ce que la mer vient de quitter, ses rides, ses flaques, ses tortillons de vers.
- Les galets, au pied de la craie : des silex roulés gris, blonds et blancs, serrés les uns contre les autres.
- Le labour, limon brun en sillons ; le chaume, blé coupé en rangs. Les deux sont coupés net : ce sont des parcelles.
"""
import numpy as np
from kit.canvas import shift, to_ramp, to_ramps
from kit.charter import CELL, RAMPS
from kit.terrain import EDGE, FULL, bump_normal, corner_weight, interior_points, mood_cover, stamp, terrain_pieces, varied
from pieces.marsh_mud import bird_tracks, pebble, puddle
from pieces.opal_ground import ROUGHNESS, drifting_fbm, drifting_noise, lighting, soft_shadow, sprinkle

GRASS_WEIGHTS, SAND_WEIGHTS = 251, 211                # les graines des bords de l'herbe et du sable (opal_ground.py), que leurs humeurs suivent
TURF_RAMPS = [RAMPS["meadow_cool"], RAMPS["meadow"], RAMPS["meadow_warm"]]
CHALK_RAMPS = [RAMPS["chalk_cool"], RAMPS["chalk"], RAMPS["chalk_warm"]]
WET_RAMPS = [RAMPS["wet_beach"], RAMPS["beach_warm"], RAMPS["beach"]]
PLOUGH_RAMPS = [RAMPS["fen_earth"], RAMPS["earth"], RAMPS["earth_red"]]
STUBBLE_RAMPS = [RAMPS["earth"], RAMPS["straw"], RAMPS["beach"]]
SHINGLE_RAMPS = ("cobble", "chalk_warm", "chalk_cool", "sandstone", "chalk_warm", "chalk", "shell")
FIELD_ROUGHNESS = 0.03                # une parcelle : son bord ne bouge que d'un point ou deux
FURROW = 8                            # l'écart des sillons et des rangs de chaume, en points (quatre par case)


def surface(canvas, material, seed, coarse, fine, bump):
    """Le relief d'un sol : de larges bosses, du grain ; rend (champ à graine, normale, lumière, grain)."""
    field = lambda make, field_seed: varied(canvas, make, field_seed, material)
    height = field(lambda one: coarse * drifting_fbm(canvas, 14, 14, one) + fine * drifting_fbm(canvas, 3, 3, one + 1), seed + 1)
    normal = bump_normal(height, bump)
    return field, normal, lighting(normal), field(lambda one: drifting_noise(canvas, 1, 1, one), seed + 2)


def everywhere(canvas):
    return np.ones((canvas.height_px, canvas.width_px), bool)


# ---------------------------------------------------------------- la pelouse rase
def draw_turf(canvas, mask, material):
    inside, _, _ = corner_weight(canvas, mask, ROUGHNESS, seed=GRASS_WEIGHTS)
    turf = mood_cover(canvas, inside, 609)
    field, normal, light, grain = surface(canvas, material, 600, 0.5, 0.5, 1.2)
    blades = field(lambda one: drifting_noise(canvas, 1, 2, one), 604)
    value = 0.6 + 0.16 * (light - 0.5) + 0.18 * (blades - 0.5) + 0.06 * (grain - 0.5)
    hue = 0.7 + 0.3 * (blades - 0.5) + 0.2 * (field(lambda one: drifting_fbm(canvas, 9, 9, one), 605) - 0.5)
    colours = to_ramps(value, TURF_RAMPS, hue, steps=6, substeps=6)
    sprinkle(canvas, colours, value, (("straw", 0.18, 0.03), ("meadow_cool", -0.1, 0.03), ("chalk_warm", 0.2, 0.006)), turf, field)
    canvas.paint(turf, colours, normal=normal)


def flower_spray(canvas, x, y, where, rng, ramp, count):
    """Un coussin de petites fleurs rases : le vert sombre dessous, des points de couleur dessus."""
    for _ in range(count):
        flower_x, flower_y = x + int(rng.integers(-4, 5)), y + int(rng.integers(-3, 4))
        for (_, dy), spot in stamp(canvas, flower_x, flower_y, [(0, 0), (0, 1)]).items():
            canvas.paint(spot & where, RAMPS["meadow"][1] if dy else ramp[int(rng.integers(len(ramp) - 2, len(ramp)))])


def turf_details(canvas, labels, side):
    rng, where = np.random.default_rng(610 + 32 * labels + side), everywhere(canvas)
    for x, y in interior_points(611 + 32 * labels + side, 2, margin=8):
        kind = rng.choice(["thyme", "trefoil", "chalk", "straw"], p=[0.3, 0.25, 0.2, 0.25])
        if kind == "thyme":
            flower_spray(canvas, x, y, where, rng, RAMPS["thrift"], 7)
        elif kind == "trefoil":
            flower_spray(canvas, x, y, where, rng, RAMPS["buttercup"], 5)
        elif kind == "chalk":
            pebble(canvas, x, y, where, RAMPS["chalk_warm"], size=1)
        else:
            flower_spray(canvas, x, y, where, rng, RAMPS["straw"], 8)


# ---------------------------------------------------------------- la craie à nu
def draw_bare_chalk(canvas, mask, material):
    inside, _, _ = corner_weight(canvas, mask, ROUGHNESS, seed=GRASS_WEIGHTS)
    bare = mood_cover(canvas, inside, 629)
    field, normal, light, grain = surface(canvas, material, 620, 0.8, 0.9, 1.7)
    value = 0.5 + 0.5 * (light - 0.25) + 0.08 * (grain - 0.5)
    hue = 0.72 - 0.4 * (light - 0.5) + 0.3 * (field(lambda one: drifting_fbm(canvas, 8, 8, one), 625) - 0.5)
    colours = to_ramps(value, CHALK_RAMPS, hue, steps=9, substeps=9)
    sprinkle(canvas, colours, value, (("ochre", 0.0, 0.01), ("flint", 0.1, 0.006), ("meadow_warm", -0.1, 0.03)), bare, field)
    canvas.paint(bare, colours, normal=normal)


def chalk_details(canvas, labels, side):
    rng, where = np.random.default_rng(630 + 32 * labels + side), everywhere(canvas)
    for x, y in interior_points(631 + 32 * labels + side, 3, margin=7):
        kind = rng.choice(["grass", "flint", "block"], p=[0.5, 0.25, 0.25])
        if kind == "grass":
            flower_spray(canvas, x, y, where, rng, RAMPS["meadow_warm"], 11)
        else:
            pebble(canvas, x, y, where, RAMPS["flint" if kind == "flint" else "chalk"], size=1 + int(kind == "block"))


# ---------------------------------------------------------------- le sable mouillé
def draw_wet_sand(canvas, mask, material):
    inside, _, _ = corner_weight(canvas, mask, ROUGHNESS, seed=SAND_WEIGHTS)
    wet = mood_cover(canvas, inside, 649)
    field, _, _, grain = surface(canvas, material, 640, 1, 0, 1)
    swell = field(lambda one: drifting_fbm(canvas, 16, 16, one, octaves=2), 643)
    bend = field(lambda one: drifting_noise(canvas, 16, 8, one), 644)
    ripples = np.sin(2 * np.pi * (5 * canvas.ys - canvas.xs) / CELL + 3.4 * (bend - 0.5))          # les rides laissées par la vague
    normal = bump_normal(0.8 * swell + 0.24 * ripples, 1.3)
    value = 0.34 + 0.5 * lighting(normal) + 0.05 * (grain - 0.5)
    hue = 0.3 + 0.3 * (swell - 0.5) + 0.1 * ripples
    colours = to_ramps(value, WET_RAMPS, hue, steps=8, substeps=7)
    sprinkle(canvas, colours, value, (("fall", 0.3, 0.012), ("shell", 0.1, 0.01), ("wrack_brown", 0.1, 0.006)), wet, field)
    canvas.paint(wet, colours, normal=normal)


def wet_sand_details(canvas, labels, side):
    rng, where = np.random.default_rng(650 + 32 * labels + side), everywhere(canvas)
    x, y = interior_points(651 + 32 * labels + side, 1, margin=11)[0]
    kind = rng.choice(["pool", "worm", "birds", "shell"], p=[0.24, 0.3, 0.2, 0.26])
    if kind == "pool":
        puddle(canvas, x, y, where, width=float(rng.uniform(5, 8)), height=float(rng.uniform(2.4, 3.6)), seed=70 + labels)
    elif kind == "worm":                                 # un tortillon d'arénicole : le petit tas de sable enroulé, et son trou
        for index, (dx, dy) in enumerate(((0, 0), (1, 0), (2, 0), (2, 1), (1, 1), (0, 1), (-1, 1), (0, 2), (1, 2))):
            for spot in stamp(canvas, x + dx, y + dy, [(0, 0)]).values():
                canvas.paint(spot & where, RAMPS["wet_beach"][1 + (index * 2) % 4])
        for spot in stamp(canvas, x + 6, y + 2, [(0, 0), (1, 0)]).values():
            canvas.paint(spot & where, RAMPS["wet_beach"][0])
    elif kind == "birds":
        bird_tracks(canvas, x - 4, y + 2, where)
    else:                                                # deux coquillages, jamais à la même place
        for shell_x, shell_y in ((x, y), *interior_points(652 + 32 * labels + side, 1, margin=8)):
            pebble(canvas, shell_x, shell_y, where, RAMPS[rng.choice(["mussel", "shell", "shell_orange"])], size=1)


# ---------------------------------------------------------------- les galets
def draw_shingle(canvas, mask, material):
    """Des galets serrés : chaque point est au galet dont le centre est le plus proche (les centres se replient sur le carreau, les mêmes pour les
    deux matières : leurs bords se raccordent) ; ce sont les couleurs qui changent d'une matière à l'autre."""
    inside, _, _ = corner_weight(canvas, mask, ROUGHNESS, seed=661)
    placed = np.random.default_rng(662)
    side, step = 6, CELL / 6
    centres = [((slot % side + 0.2 + 0.6 * placed.random()) * step, (slot // side + 0.2 + 0.6 * placed.random()) * step, 0.8 + 0.45 * placed.random())
               for slot in range(side * side)]
    nearest, second = np.full((CELL, CELL), 99.0), np.full((CELL, CELL), 99.0)
    owner, across, down = np.zeros((CELL, CELL), int), np.zeros((CELL, CELL)), np.zeros((CELL, CELL))
    for index, (x, y, size) in enumerate(centres):
        dx = (canvas.xs + 0.5 - x + CELL / 2) % CELL - CELL / 2
        dy = ((canvas.ys + 0.5 - y + CELL / 2) % CELL - CELL / 2) * 1.2          # vus de haut en biais, un peu aplatis
        distance = np.hypot(dx, dy) / size
        closer = distance < nearest
        second = np.where(closer, nearest, np.minimum(second, distance))
        owner, across, down = np.where(closer, index, owner), np.where(closer, dx, across), np.where(closer, dy, down)
        nearest = np.minimum(nearest, distance)
    joint = second - nearest < 0.75
    ground = inside > EDGE
    tint = np.random.default_rng(663 + material)
    ramps, tones = tint.integers(0, len(SHINGLE_RAMPS), len(centres)), tint.uniform(-0.1, 0.12, len(centres))
    grain = varied(canvas, lambda one: drifting_noise(canvas, 1, 1, one), 664, material)
    value = 0.64 + tones[owner] - 0.075 * across - 0.085 * down + 0.05 * (grain - 0.5)
    normal = np.stack([across * 0.16, down * 0.16, np.ones_like(across)], -1)
    colours = np.zeros((CELL, CELL, 3), np.uint8)
    for index, name in enumerate(SHINGLE_RAMPS):
        here = ramps[owner] == index
        colours[here] = to_ramp(value, RAMPS[name], 6)[here]
    colours[joint] = to_ramp(0.25 + 0.3 * grain, RAMPS["wet_beach"], 6)[joint]
    canvas.paint(ground, colours, normal=normal / np.linalg.norm(normal, axis=-1, keepdims=True), height=1)
    if mask != FULL:
        soft_shadow(canvas, shift(ground, 1, 0) & ~ground)


def shingle_details(canvas, labels, side):
    rng, where = np.random.default_rng(670 + 32 * labels + side), everywhere(canvas)
    for x, y in interior_points(671 + 32 * labels + side, 4, margin=7):
        pebble(canvas, x, y, where, RAMPS[rng.choice(["cobble", "chalk_cool", "flint", "chalk_warm", "sandstone_rust"])], size=int(rng.integers(2, 4)))


# ---------------------------------------------------------------- les champs
def rows_of_field(canvas, field, seed):
    """Les rangs d'une parcelle, d'est en ouest : leur hauteur (-1 à 1) et leur pente vers le sud."""
    phase = (canvas.ys + 0.5 + 1.4 * (field(lambda one: drifting_fbm(canvas, 16, 8, one), seed) - 0.5)) / FURROW * 2 * np.pi
    return np.cos(phase), -np.sin(phase)


def parcel(canvas, mask, seed):
    """Les points d'une parcelle, et l'ourlet sombre où elle touche l'herbe."""
    inside, _, _ = corner_weight(canvas, mask, FIELD_ROUGHNESS, seed=seed)
    return inside > EDGE, np.clip((EDGE + 0.09 - inside) / 0.09, 0, 1) if mask != FULL else 0


def draw_plough(canvas, mask, material):
    earth, hem = parcel(canvas, mask, 681)
    field, _, light, grain = surface(canvas, material, 680, 0.5, 1.0, 2.0)
    ridge, slope = rows_of_field(canvas, field, 684)
    value = 0.3 + 0.3 * light + 0.15 * ridge - 0.1 * slope + 0.08 * (grain - 0.5) - 0.18 * hem
    hue = 0.5 + 0.5 * (light - 0.5) + 0.2 * ridge
    colours = to_ramps(value, PLOUGH_RAMPS, hue, steps=6, substeps=6)
    sprinkle(canvas, colours, value, (("earth", 0.16, 0.04), ("chalk_warm", 0.1, 0.008), ("straw", 0.05, 0.01)), earth, field)
    canvas.paint(earth, colours, normal=np.stack([np.zeros_like(slope), 0.45 * slope, np.ones_like(slope)], -1))


def plough_details(canvas, labels, side):
    rng, where = np.random.default_rng(690 + 32 * labels + side), everywhere(canvas)
    for x, y in interior_points(691 + 32 * labels + side, 3, margin=7):
        pebble(canvas, x, y, where, RAMPS[rng.choice(["earth", "fen_earth", "chalk_warm"], p=[0.45, 0.35, 0.2])], size=int(rng.integers(1, 3)))


def draw_stubble(canvas, mask, material):
    ground, hem = parcel(canvas, mask, 701)
    field, normal, light, grain = surface(canvas, material, 700, 0.5, 0.7, 1.4)
    ridge, _ = rows_of_field(canvas, field, 704)
    stalks = (field(lambda one: drifting_noise(canvas, 1, 3, one), 705) > 0.5) & (ridge > -0.1)      # les tiges coupées, debout dans le rang
    value = 0.46 + 0.22 * light + 0.1 * ridge + 0.2 * stalks + 0.08 * (grain - 0.5) - 0.16 * hem
    hue = 0.5 + 0.35 * stalks + 0.2 * (light - 0.5) + 0.1 * ridge
    colours = to_ramps(value, STUBBLE_RAMPS, hue, steps=7, substeps=6)
    sprinkle(canvas, colours, value, (("straw", 0.25, 0.03), ("earth", -0.1, 0.02), ("meadow_warm", 0.05, 0.012)), ground, field)
    canvas.paint(ground, colours, normal=normal)


def stubble_details(canvas, labels, side):
    rng, where = np.random.default_rng(710 + 32 * labels + side), everywhere(canvas)
    for x, y in interior_points(711 + 32 * labels + side, 2, margin=8):
        if rng.random() < 0.6:                           # une poignée de paille tombée en travers
            for straw in range(5):
                for step in range(5):
                    for spot in stamp(canvas, x + step, y + straw - step // 3, [(0, 0)]).values():
                        canvas.paint(spot & where, RAMPS["straw"][2 + (straw + step) % 3])
        else:
            flower_spray(canvas, x, y, where, rng, RAMPS["meadow"], 8)


PIECES = (terrain_pieces("opal_turf", draw_turf, corners=True, details=turf_details, mood_of="opal_grass")
          + terrain_pieces("opal_bare_chalk", draw_bare_chalk, corners=True, details=chalk_details, mood_of="opal_grass")
          + terrain_pieces("opal_wet_sand", draw_wet_sand, corners=True, details=wet_sand_details, mood_of="opal_sand")
          + terrain_pieces("opal_shingle", draw_shingle, corners=True, details=shingle_details)
          + terrain_pieces("opal_plough", draw_plough, corners=True, details=plough_details)
          + terrain_pieces("opal_stubble", draw_stubble, corners=True, details=stubble_details))
