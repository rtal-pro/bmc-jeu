"""Les sols du jeu de tuiles Côte d'Opale (D15) : le sable de la plage et des dunes, le chemin de terre, l'herbe
du plateau. Des sols à coins (art/piece_index.py) : le moteur mêle de case en case deux matières, la 0 et la 1,
et ses 16 carreaux pleins ne dessinent plus la grille (Rodolphe, 17/12 : « c'est trop répété »).

Les deux matières d'un sol sont deux tirages du même dessin : même recette, mêmes couleurs, seules les graines
changent (Rodolphe, 17/12 : « il n'y a que deux types de sable […] un beaucoup plus clair que l'autre »). On ne
voit donc ni deux sols ni de frontière, seulement un motif qui ne revient jamais pareil.

Ce qui fait leur richesse (Rodolphe, 17/12 : « au moins 60 couleurs ou 90 », « plus vivide ») :
- la lumière : un relief doux éclairé du nord-ouest, et la teinte qui suit la lumière (creux chauds, bosses pâles) ;
- le grain de la matière : rides de vent du sable, touffes en V de l'herbe, cailloux du chemin, en contraste bas ;
- les objets semés au hasard par le moteur (coquillages, fleurs : opal_shore.py, opal_plants.py), qui portent
  le contraste fort, puisqu'eux ne reviennent pas à la même place d'un carreau à l'autre.

Un sol recouvre le bord de ceux d'avant (src/tilesets/opal_coast.js) : le chemin s'étend sous le liseré de
l'herbe (seuil plus bas), pour qu'aucun jour ne s'ouvre entre eux. Les bords sont toujours en matière 0.
"""
import numpy as np
from kit.canvas import fbm, grow, noise_2d, shade, shift, to_ramp, to_ramps
from kit.charter import CELL, RAMPS
from kit.terrain import EDGE, FULL, bump_normal, corner_weight, stamp, terrain_pieces, varied, varied_points

ROUGHNESS = 0.1                       # bruit des bords, en poids : assez bas pour que les seuils ne s'ouvrent pas
PATH_REACH = 0.28                     # le chemin s'étend jusque-là sous l'herbe qui le borde
SHADOW_ALPHA = 86                     # l'ombre douce portée par un bord sur le sol voisin


def drifting_noise(canvas, scale_x, scale_y, seed):
    """La grille du bruit suit la graine (kit/canvas), sauf au point près : décalé, ce bruit-là serait interpolé
    entre deux points et ne tirerait plus ses valeurs extrêmes (les grains rares)."""
    return noise_2d(canvas, scale_x, scale_y, seed, drift=min(scale_x, scale_y) > 1)


def drifting_fbm(canvas, scale_x, scale_y, seed, octaves=4):
    return fbm(canvas, scale_x, scale_y, seed, octaves, drift=True)


def soft_shadow(canvas, mask):
    """Une ombre transparente là où rien n'est peint (elle assombrit le sol d'en dessous dans le moteur)."""
    free = mask & (canvas.rgba[..., 3] == 0)
    canvas.rgba[free, :3] = (24, 30, 52)
    canvas.rgba[free, 3] = SHADOW_ALPHA


def lighting(normal):
    return shade(normal[..., 0], normal[..., 1], normal[..., 2])


# ---------------------------------------------------------------- le sable
SAND_RAMPS = [RAMPS["beach_warm"], RAMPS["beach"], RAMPS["beach_pale"]]
# Les grains de couleur, clairsemés : (rampe, écart de valeur, part des points). Le sable de la Côte d'Opale mêle
# le quartz pâle et les débris de coquilles roses et orangés. Tous proches de la valeur du sable : un détail isolé
# à fort contraste reviendrait à la même place de case en case et dessinerait la grille (les bords sont tous en
# matière 0) ; le contraste fort, ce sont les objets semés au hasard par le moteur.
SAND_GRAINS = (("beach_pale", 0.1, 0.02), ("shell", 0.12, 0.012), ("shell_orange", 0.2, 0.006), ("beach_warm", -0.08, 0.012))


def sprinkle(canvas, colours, value, grains, mask, field):
    """Les grains de couleur : un point sur cent environ par sorte, sa teinte prise sur la valeur du lieu."""
    lottery = field(lambda seed: drifting_noise(canvas, 1, 1, seed), 290)
    floor = 0.0
    for ramp, offset, share in grains:
        chosen = mask & (lottery >= floor) & (lottery < floor + share)
        colours[chosen] = to_ramp(value + offset, RAMPS[ramp], 6)[chosen]
        floor += share


def draw_sand(canvas, mask, material):
    inside, _, _ = corner_weight(canvas, mask, ROUGHNESS, seed=211)
    sand = inside > EDGE
    field = lambda make, seed: varied(canvas, make, seed, material)
    # Le relief : de larges bosses, de petites ondulations, et des rides de vent là où le vent a soufflé.
    swell = field(lambda seed: drifting_fbm(canvas, 16, 16, seed, octaves=2), 213)
    dunelets = field(lambda seed: drifting_fbm(canvas, 8, 8, seed, octaves=2), 214)
    wind = np.clip((field(lambda seed: drifting_fbm(canvas, 16, 16, seed, octaves=2), 219) - 0.55) / 0.12, 0, 1)
    bend = field(lambda seed: drifting_noise(canvas, 16, 8, seed), 212)
    phase = 2 * np.pi * (4 * canvas.ys + canvas.xs) / CELL + 3.0 * (bend - 0.5)
    height = 0.9 * swell + 0.7 * dunelets + 0.12 * wind * np.sin(phase)
    normal = bump_normal(height, 1.0)
    light = lighting(normal)
    grains = field(lambda seed: drifting_noise(canvas, 1, 1, seed), 215)
    value = 0.3 + 0.62 * light + 0.06 * (grains - 0.5)
    # La teinte suit la lumière : les creux tirent vers le chaud, les bosses vers le pâle (jamais de taches).
    hue = 0.5 + 0.9 * (light - 0.5) + 0.25 * (field(lambda seed: drifting_fbm(canvas, 10, 10, seed), 216) - 0.5)
    colours = to_ramps(value, SAND_RAMPS, hue, steps=9, substeps=9)   # des paliers fins : un dégradé, pas des taches
    sprinkle(canvas, colours, value, SAND_GRAINS, sand, field)
    colours = colours.astype(float)
    # Le sable mouillé au bord de l'eau : une bande plus sombre et plus froide, avec des reflets du ciel.
    if mask != FULL:
        wet = np.clip((EDGE + 0.2 - inside) / 0.2, 0, 1)
        wet_level = np.round(np.clip(wet + (canvas.dither - 0.5) * 0.3, 0, 1) * 3) / 3
        wet_colours = to_ramp(value * 0.85, RAMPS["wet_beach"]).astype(float)
        colours = colours * (1 - wet_level[..., None]) + wet_colours * wet_level[..., None]
        glint = (wet_level > 0.6) & (drifting_noise(canvas, 1, 1, 217) > 0.9)
        colours[glint] = RAMPS["chalk_cool"][-2]
    canvas.paint(sand, np.round(colours).astype(np.uint8), normal=normal)


# ---------------------------------------------------------------- le chemin de terre
PATH_RAMPS = [RAMPS["beach_warm"], RAMPS["path"], RAMPS["earth"]]
PEBBLE_SHAPES = [((0, 0), (1, 0), (0, 1), (1, 1)), ((0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 1)), ((0, 0), (1, 0), (0, 1))]
PEBBLE_RAMPS = ("cobble", "chalk_warm", "stone")
PATH_GRAINS = (("chalk_warm", 0.08, 0.012), ("earth_red", 0.04, 0.006), ("beach_pale", 0.06, 0.01), ("earth", -0.05, 0.01),
               ("meadow_warm", 0.08, 0.004))           # des brins d'herbe sèche tombés sur le chemin


def draw_path(canvas, mask, material):
    inside, _, _ = corner_weight(canvas, mask, ROUGHNESS, seed=231)
    path = inside > PATH_REACH
    field = lambda make, seed: varied(canvas, make, seed, material)
    # La terre battue : de petites bosses (les pas, les roues), une ornière douce, du grain.
    height = field(lambda seed: 0.5 * drifting_fbm(canvas, 10, 10, seed) + 0.6 * drifting_fbm(canvas, 3, 3, seed + 1), 232)
    normal = bump_normal(height, 1.6)
    light = lighting(normal)
    grains = field(lambda seed: drifting_noise(canvas, 1, 1, seed), 235)
    value = 0.4 + 0.42 * light + 0.06 * (grains - 0.5)
    # Le bord du chemin, là où l'herbe le borde : la terre tassée s'effrite en plus sombre.
    value -= 0.2 * np.clip((PATH_REACH + 0.08 - inside) / 0.08, 0, 1)
    hue = 0.62 - 0.5 * (light - 0.5) + 0.3 * (field(lambda seed: drifting_fbm(canvas, 8, 8, seed), 236) - 0.5)
    colours = to_ramps(value, PATH_RAMPS, hue, steps=9, substeps=6)
    sprinkle(canvas, colours, value, PATH_GRAINS, path, field)
    canvas.paint(path, colours, normal=normal)
    # Les cailloux : chacun éclairé au nord-ouest, son ombre au sud-est.
    rng = np.random.default_rng(237 + material)
    for index, (x, y) in enumerate(varied_points(238, 5, material)):
        shape = PEBBLE_SHAPES[index % len(PEBBLE_SHAPES)]
        ramp = RAMPS[PEBBLE_RAMPS[index % len(PEBBLE_RAMPS)]]
        base = 0.4 + 0.25 * rng.random()
        bottom = max(offset[1] for offset in shape)
        for (dx, dy), spot in stamp(canvas, x, y, shape + ((1, bottom + 1),)).items():
            if (dx, dy) == (1, bottom + 1):
                canvas.paint(spot & path, to_ramp(value * 0.85, RAMPS["earth"]))         # l'ombre du caillou
                continue
            light_offset = 0.22 if (dx, dy) == (0, 0) else -0.14 if dy == bottom else 0.04
            canvas.paint(spot & path, to_ramp(np.full(spot.shape, base + light_offset), ramp))


# ---------------------------------------------------------------- l'herbe
GRASS_RAMPS = [RAMPS["meadow_cool"], RAMPS["meadow"], RAMPS["meadow_warm"]]
# Une touffe en V : la pointe claire, les côtés moyens, le pied sombre (décalage de valeur par point).
TUFT = {(0, 0): 0.3, (-1, 1): 0.2, (1, 1): 0.2, (0, 1): 0.12, (-1, 2): -0.1, (1, 2): -0.1, (0, 2): -0.24}
HOLLOW = {(0, 0): -0.26, (-1, -1): -0.16, (1, -1): -0.16}       # un creux sombre entre les touffes


def draw_grass(canvas, mask, material):
    inside, _, _ = corner_weight(canvas, mask, ROUGHNESS, seed=251)
    # Le bord : des brins qui dépassent (un bruit étiré en hauteur), un liseré plus sombre à l'intérieur.
    blades = drifting_noise(canvas, 2.5, 8, 252) > 0.5
    grass = inside > EDGE - 0.07 * blades
    rim = grass & grow(~grass) if mask != FULL else np.zeros_like(grass)
    field = lambda make, seed: varied(canvas, make, seed, material)
    swell = field(lambda seed: drifting_fbm(canvas, 16, 16, seed), 253)
    value = 0.46 + 0.08 * swell + 0.12 * (field(lambda seed: drifting_fbm(canvas, 4, 4, seed), 254) - 0.5)
    hue = 0.5 + 0.15 * (swell - 0.5) + 0.12 * (field(lambda seed: drifting_fbm(canvas, 6, 6, seed), 257) - 0.5)
    rng = np.random.default_rng(259 + material)
    for x, y in varied_points(255, 46, material):
        tuft_hue = rng.uniform(-0.3, 0.3)                  # chaque touffe sa teinte, autour de celle du lieu
        for (dx, dy), spot in stamp(canvas, x, y, TUFT).items():
            value = value + TUFT[(dx, dy)] * spot
            hue = hue + tuft_hue * spot
    for x, y in varied_points(256, 18, material):
        for (dx, dy), spot in stamp(canvas, x, y, HOLLOW).items():
            value = value + HOLLOW[(dx, dy)] * spot
    value = value - 0.3 * rim
    normal = bump_normal(value, 1.2)
    canvas.paint(grass, to_ramps(value, GRASS_RAMPS, hue), normal=normal)
    for x, y in varied_points(258, 4, material):         # la rosée : quelques points de pleine lumière
        for spot in stamp(canvas, x, y, [(0, 0)]).values():
            canvas.paint(spot & grass & ~rim, RAMPS["meadow"][-1])
    if mask != FULL:                                     # l'herbe porte une ombre douce sur ce qui est en dessous
        soft_shadow(canvas, (shift(grass, 1, 0) | shift(grass, 2, 1)) & ~grass)


PIECES = (terrain_pieces("opal_sand", draw_sand, corners=True) + terrain_pieces("opal_path", draw_path, corners=True)
          + terrain_pieces("opal_grass", draw_grass, corners=True))
