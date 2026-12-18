"""Les arbres de la Côte d'Opale (D15) : des feuillus couchés par le vent du large, et l'argousier des dunes,
gris-vert à baies orange. Un arbre mesure 2 × 2,75 cases, pied en (1 ; 2,6) ; ils remplissent aussi le pourtour des
cartes (le `hors` du biome, src/biomes/opal_coast.js).

Un houppier est fait de touffes : chacune est une demi-sphère éclairée depuis le nord-ouest (charte), au bord
déchiqueté par un bruit fin, peinte de l'arrière (en haut) vers l'avant (en bas). Le vent pousse le houppier vers
l'est : ses touffes sont décalées vers la droite et aplaties du côté de la mer.
"""
import numpy as np
from kit.canvas import fbm, noise_2d, outline, shade, to_ramp, to_ramps
from kit.charter import CELL, RAMPS
from kit.strokes import bezier, stroke
from pieces import Piece

TREE_W, TREE_H, TREE_FOOT = 2, 2.75, 2.6          # comme arbre_a du moteur (src/da/motifs.js)
LEAF_RAMPS = ("leaf", "grass", "scrub")


def trunk(canvas, foot_x, foot_y, top_x, top_y, width, seed):
    """Le tronc et deux branches : écorce à fissures verticales, éclairée à gauche."""
    rng = np.random.default_rng(seed)
    mask, along = stroke(canvas, bezier((foot_x, foot_y), (foot_x - 1, (foot_y + top_y) / 2), (top_x, top_y)), width, width * 0.55)
    for side in (-1, 1):
        start = (foot_x + (top_x - foot_x) * 0.55, foot_y + (top_y - foot_y) * 0.55)
        end = (start[0] + side * rng.uniform(9, 14) + 4, start[1] - rng.uniform(10, 16))
        branch, _ = stroke(canvas, bezier(start, (start[0] + side * 4, start[1] - 8), end), width * 0.45, 1.2)
        mask |= branch
    across = (canvas.xs - foot_x) / max(width, 1)
    fissure = noise_2d(canvas, 1, 4, seed + 1) > 0.62
    value = 0.62 - 0.35 * np.clip(across, -1, 1) - 0.25 * fissure + 0.06 * (fbm(canvas, 3, 6, seed + 2) - 0.5)
    canvas.paint(mask, to_ramp(value, RAMPS["bark"]), normal=np.array([0.0, 1.0, 0.0]), height=np.clip(foot_y - canvas.ys, 0, 255))
    return mask


def crown(canvas, centre_x, centre_y, radius_x, radius_y, clumps, seed, lean, hue_shift=0.0, ramps=LEAF_RAMPS, foot=TREE_FOOT):
    """Le houppier : `clumps` touffes tirées dans l'ellipse (centre, rayons), poussées vers l'est de `lean`. Les
    arbres du marais (marsh_trees.py) le prennent avec leurs feuillages (`ramps`) et leur pied (`foot`, en cases)."""
    rng = np.random.default_rng(seed)
    angles = rng.uniform(0, 2 * np.pi, clumps)
    distances = np.sqrt(rng.uniform(0, 1, clumps))
    centres = [(centre_x + lean * (0.5 + 0.5 * np.cos(angle)) + radius_x * distance * np.cos(angle) * 0.75,
                centre_y + radius_y * distance * np.sin(angle) * 0.7) for angle, distance in zip(angles, distances)]
    sizes = rng.uniform(0.75, 1.0, clumps) * min(radius_x, radius_y) * 0.62
    margin = 3                                                            # aucune touffe ne sort de l'image
    centres = [(float(np.clip(x, size * 1.2 + margin, canvas.width_px - size * 1.2 - margin)), float(max(y, size * 1.1 + margin)))
               for (x, y), size in zip(centres, sizes)]
    hues = np.clip(0.35 + hue_shift + rng.uniform(-0.25, 0.25, clumps), 0, 1)
    fringe = noise_2d(canvas, 1.5, 1.5, seed + 3)
    grain = noise_2d(canvas, 1, 1, seed + 4)
    canopy = np.zeros(canvas.rgba.shape[:2], bool)
    for index in np.argsort([centre[1] for centre in centres]):          # du fond (en haut) vers l'avant
        (clump_x, clump_y), size = centres[index], sizes[index]
        dx, dy = (canvas.xs + 0.5 - clump_x) / size, (canvas.ys + 0.5 - clump_y) / (size * 0.9)
        distance = np.sqrt(dx * dx + dy * dy)
        inside = distance < 1 + 0.32 * (fringe - 0.5) - 0.12 * (dx < -0.6)   # le côté du vent est plus ras
        lift = np.sqrt(np.clip(1 - distance ** 2, 0.02, 1))
        light = shade(dx, dy, lift)
        depth = np.clip((canvas.ys - (centre_y - radius_y)) / (2 * radius_y), 0, 1)   # le bas du houppier, plus sombre
        value = 0.14 + 0.74 * light - 0.14 * depth + 0.1 * (grain - 0.5) * (light > 0.25)
        hue = hues[index] + 0.25 * (light - 0.5)
        canvas.paint(inside, to_ramps(value, [RAMPS[name] for name in ramps], hue, steps=4, substeps=4),
                     normal=np.stack([dx, dy, lift], -1), height=np.clip(foot * CELL - canvas.ys, 0, 255))
        sparkle = inside & (light > 0.8) & (grain > 0.82)                 # les feuilles qui prennent le soleil
        canvas.paint(sparkle, RAMPS[ramps[0]][-1])
        canopy |= inside
    return canopy


def tree(seed, lean, crown_shift, hue_shift):
    def draw(canvas):
        foot_x, foot_y = TREE_W * CELL / 2, TREE_FOOT * CELL
        top_x, top_y = foot_x + crown_shift * 0.8, foot_y - 36                # le tronc penche avec le houppier
        wood = trunk(canvas, foot_x, foot_y, top_x, top_y, 5.5, seed)
        roots = (np.abs(canvas.xs + 0.5 - foot_x) < 6 - (foot_y - canvas.ys)) & (canvas.ys <= foot_y) & (canvas.ys > foot_y - 4)
        canvas.paint(roots, to_ramp(0.45 - 0.2 * (canvas.xs > foot_x), RAMPS["bark"]))
        canopy = crown(canvas, foot_x + crown_shift, 39, 23, 21, 13, seed + 10, lean, hue_shift)
        outline(canvas, canopy | wood | roots)
    return draw


def buckthorn(canvas):
    """L'argousier : un buisson épineux de feuilles fines gris-vert, chargé de baies orange serrées."""
    rng = np.random.default_rng(57)
    foot_x, foot_y = CELL / 2, 1.2 * CELL
    bush = np.zeros(canvas.rgba.shape[:2], bool)
    for _ in range(46):                                                   # les rameaux, du pied vers le haut
        angle = rng.uniform(-1.25, 1.25)
        length = rng.uniform(12, 24)
        start = (foot_x + rng.uniform(-4, 4), foot_y - rng.uniform(0, 4))
        end = (start[0] + np.sin(angle) * length, start[1] - np.cos(angle) * length * 0.85)
        twig, along = stroke(canvas, bezier(start, ((start[0] + end[0]) / 2 + rng.uniform(-3, 3), (start[1] + end[1]) / 2), end), 2.2, 0.8)
        light = 0.35 + 0.45 * along - 0.25 * (np.sin(angle) > 0.3)
        canvas.paint(twig, to_ramps(light + 0.1 * (noise_2d(canvas, 1, 1, 58) - 0.5), [RAMPS["scrub"], RAMPS["grass"]], 0.2 + 0.2 * along, steps=4, substeps=4),
                     normal=np.array([0.0, 0.5, 0.86]), height=np.clip(foot_y - canvas.ys, 0, 255))
        bush |= twig
    berries = bush & (noise_2d(canvas, 1.5, 1.5, 59) > 0.74) & (noise_2d(canvas, 1, 1, 61) > 0.35) & (canvas.ys < foot_y - 6)   # en grappes
    canvas.paint(berries, RAMPS["berry"][1])
    lit_berries = berries & (noise_2d(canvas, 1, 1, 60) > 0.6)
    canvas.paint(lit_berries, RAMPS["berry"][2])
    outline(canvas, bush)


PIECES = [
    Piece("opal_tree_a", TREE_W, TREE_H, TREE_W / 2, TREE_FOOT, False, tree(seed=301, lean=10, crown_shift=6, hue_shift=0.0)),
    Piece("opal_tree_b", TREE_W, TREE_H, TREE_W / 2, TREE_FOOT, False, tree(seed=317, lean=13, crown_shift=8, hue_shift=0.25)),
    Piece("opal_tree_c", TREE_W, TREE_H, TREE_W / 2, TREE_FOOT, False, tree(seed=331, lean=8, crown_shift=5, hue_shift=-0.15)),
    Piece("opal_buckthorn", 1, 1.25, 0.5, 1.2, False, buckthorn),
]
