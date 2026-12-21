"""Les murs des intérieurs du marais (lot 6, D31) et les dessus de tous les murs d'intérieur : le lambris vert sous
l'enduit crème, le papier peint à fleurs sur lambris de chêne, l'enduit ocre, la faïence blanche et bleue, la brique
blanchie, les colombages ; chacun en trois faces et son dessus `_cap`. Les quatre murs de la Côte
(pieces/interior_room.py) reçoivent ici leur dessus. Les sols : pieces/marsh_interior_room.py.

Une face est le mur du fond d'une pièce : une case de large sur 2,5 de haut, qui se raccorde de côté à elle-même et
à ses variantes (le motif est périodique sur 32 points, le bruit `pinned_noise` a sa colonne du bord commune). En
haut, la bande du dessus du mur (BAND points) : les rangées du haut de son `_cap`, recopiées, pour qu'au coin de la
pièce le dessus du mur de côté continue la bande sans cran. Un `_cap` se raccorde de tous les côtés.
Les variantes ne portent qu'une marque du mur (une poutre, une fissure, une tache, un clou, un fil de lumière),
toujours loin des bords ; jamais un objet, qui se pose à part.
"""
import numpy as np
from kit.canvas import Canvas, darken, fbm, noise_2d, to_ramp, to_ramps
from kit.charter import CELL, RAMPS
from kit.furniture import standing
from kit.house_parts import FACADE_NORMAL, UP, box
from pieces import Piece
from pieces.marsh_interior_room import blobs, diagonal_noise, pinned_noise

WALL_CELLS = 2.5
WALL_PX = round(WALL_CELLS * CELL)          # 80 points
BAND = 7                                    # la bande du haut : l'épaisseur du mur vue d'en haut
TOP_HEIGHT = WALL_PX - BAND                 # la hauteur du dessus au-dessus du sol (le relief)
OLD_TOP_HEIGHT = 44                         # celle des murs de la Côte (1,5 case, leur poutre en haut)
SUNLIGHT = np.array([255.0, 236.0, 180.0])  # le fil de lumière d'une fenêtre, sur le mur


# ---------------------------------------------------------------- les outils des faces


def face_noise(canvas, scale_x, scale_y, seed, variant):
    """Le bruit d'une face : commun sur la colonne du bord (le raccord de côté), propre à la variante ailleurs."""
    return pinned_noise(canvas, scale_x, scale_y, seed, variant, pin_rows=False)


def face_fbm(canvas, scale_x, scale_y, seed, variant, octaves=3):
    return sum(0.5 ** octave * face_noise(canvas, scale_x / 2 ** octave, scale_y / 2 ** octave, seed + octave, variant) for octave in range(octaves)) / sum(0.5 ** octave for octave in range(octaves))


def tint(canvas, mask, amount, colour):
    """Tire ce qui est peint sous `mask` vers `colour`, de `amount` (de 0 à 1, une valeur ou une image)."""
    amount = np.broadcast_to(np.asarray(amount, float), mask.shape)[mask][:, None]
    rgb = canvas.rgba[mask, :3].astype(float)
    canvas.rgba[mask, :3] = np.round(np.clip(rgb + (np.asarray(colour, float) - rgb) * amount, 0, 255)).astype(np.uint8)


def sunbeam(canvas, variant_spot):
    """Le fil de lumière d'une fenêtre qu'on ne voit pas : une bande oblique, chaude, en trois paliers ; loin des bords."""
    x, top, bottom, width = variant_spot
    across = np.abs(canvas.xs - x - 0.55 * (canvas.ys - top))
    inside = (canvas.ys >= top) & (canvas.ys <= bottom) & (across < width)
    strength = np.clip(1 - across / width, 0, 1) * np.clip(np.minimum(canvas.ys - top, bottom - canvas.ys) / 5, 0, 1)
    strength = np.round(strength * 3 + (canvas.dither - 0.5) * 0.8) / 3
    tint(canvas, inside & (strength > 0), 0.16 * strength, SUNLIGHT)


def crack(canvas, seed, x, top, bottom, within):
    """Une fissure qui descend en zigzag de (x, top) à bottom : le trait sombre et, par endroits, sa lèvre éclairée."""
    rng = np.random.default_rng(seed)
    path = np.clip(x + np.cumsum(rng.choice([-1, 0, 0, 1], bottom - top + 1)), 4, CELL - 5)
    line = np.zeros(within.shape, bool)
    lip = np.zeros(within.shape, bool)
    for row, column in zip(range(top, bottom + 1), path):
        line[row, column] = True
        lip[row, column + 1] = rng.random() < 0.5
    darken(canvas, line & within, (0.66, 0.64, 0.74))
    tint(canvas, lip & within & ~line, 0.2, SUNLIGHT)


def damp(canvas, spots, within, seed):
    """Une tache d'humidité : des auréoles jaunies, en paliers, au bord déchiqueté, chacune cernée d'une ligne de
    marée un peu plus sombre."""
    strength = blobs(canvas, spots) * (0.55 + 0.9 * noise_2d(canvas, 3, 3, seed))
    level = np.floor(strength * 5)                                       # les auréoles successives
    tint(canvas, within & (level >= 1), np.clip(0.035 * level, 0, 0.14), (176, 146, 92))
    tide = within & (level >= 1) & (np.roll(level, 1, 0) < level) | within & (level >= 1) & (np.roll(level, -1, 1) < level)
    darken(canvas, tide & (noise_2d(canvas, 1, 1, seed + 1) > 0.35), (0.93, 0.9, 0.88))


def nail(canvas, x, y):
    """Un clou planté : sa tête, son reflet, son ombre sur le mur au sud-est."""
    darken(canvas, box(canvas, x + 1, y + 1, x + 1, y + 2) | box(canvas, x + 2, y + 2, x + 2, y + 2), (0.72, 0.7, 0.84))
    canvas.paint(box(canvas, x, y, x, y), RAMPS["iron"][1])
    canvas.paint(box(canvas, x - 1, y, x - 1, y), RAMPS["iron"][2])


def top_band(canvas, paint_top):
    """La bande du haut d'une face : les rangées du haut de son dessus, recopiées ; dessous, l'arête du mur (le
    dessus éclairé, la face à contre-jour) et l'ombre douce qu'elle porte sur la face."""
    top = Canvas(1, 1)
    paint_top(top)
    colours = np.zeros(canvas.rgba.shape[:2] + (3,), np.uint8)
    colours[:BAND] = top.rgb[:BAND]
    canvas.paint(canvas.ys < BAND, colours, normal=UP, height=TOP_HEIGHT)
    darken(canvas, canvas.ys == BAND, (0.5, 0.48, 0.62))
    darken(canvas, (canvas.ys == BAND + 1) | ((canvas.ys == BAND + 2) & (canvas.dither < 0.5)), (0.88, 0.87, 0.93))
    darken(canvas, canvas.ys == WALL_PX - 1, (0.78, 0.76, 0.86))          # le pied du mur, contre le sol


def oak(canvas, mask, value, seed, height, along_x=True, ramps=("wood", "oak"), hue=0.5, normal=FACADE_NORMAL):
    """Du chêne : le fil le long de la pièce de bois, deux essences mêlées."""
    grain = noise_2d(canvas, 8, 1.5, seed) if along_x else noise_2d(canvas, 1.5, 8, seed)
    shades = value + 0.14 * (grain - 0.5) + 0.05 * (noise_2d(canvas, 1, 1, seed + 1) - 0.5)
    canvas.paint(mask, to_ramps(shades, [RAMPS[name] for name in ramps], hue + 0.4 * (grain - 0.5), steps=4, substeps=6), normal=normal, height=height)


def moulding(rows, values):
    """Le profil d'une moulure : la valeur de chaque rangée (le haut accroche le jour, le dessous est dans l'ombre)."""
    return dict(zip(rows, values))


def profile(canvas, rows_values):
    value = np.zeros(canvas.xs.shape)
    for row, level in rows_values.items():
        value[canvas.ys == row] = level
    return value


# ---------------------------------------------------------------- les dessus des murs neufs


def plaster_top(canvas, ramps, value, seed, spread=0.8):
    """Le dessus d'un mur enduit à la chaux : l'enduit taloché en nuages, les coups de lisseuse en biais, un fil de
    fissure ; aucun grain de sable (il ferait un sol)."""
    cloud = fbm(canvas, 16, 16, seed)
    tone = value + 0.1 * (cloud - 0.5) + 0.07 * (fbm(canvas, 4, 4, seed + 1) - 0.5) + 0.05 * (noise_2d(canvas, 1, 1, seed + 2) - 0.5)
    tone += 0.03 * (diagonal_noise(canvas, 16, 2, seed + 3, True) - 0.5) + 0.02 * (diagonal_noise(canvas, 16, 2, seed + 4, False) - 0.5)
    hue = 0.1 + spread * fbm(canvas, 8, 8, seed + 5) + 0.15 * (noise_2d(canvas, 2, 2, seed + 9) - 0.5)
    canvas.paint(np.ones(cloud.shape, bool), to_ramps(tone, [RAMPS[name] for name in ramps], hue, steps=8, substeps=10), normal=UP, height=TOP_HEIGHT)
    hairline = (np.abs(np.sin(2 * np.pi * (canvas.xs + canvas.ys) / 32 + 4 * fbm(canvas, 8, 8, seed + 6))) < 0.05) & (fbm(canvas, 16, 16, seed + 7) > 0.56)
    darken(canvas, hairline, (0.86, 0.84, 0.9))
    canvas.paint(noise_2d(canvas, 1, 1, seed + 8) > 0.988, to_ramps(tone - 0.12, [RAMPS[name] for name in ramps[:2]], 0.5, steps=2, substeps=6))


def cream_plaster_top(canvas):
    """Le dessus d'un mur enduit à la chaux crème."""
    plaster_top(canvas, ("linen", "chalk_warm", "beach_pale"), 0.7, 5100, spread=0.7)


def oak_board_top(canvas):
    """Le dessus d'un mur coiffé de planches de chêne miel, cirées : un rang de planches tous les 8 points."""
    row = (canvas.ys // 8).astype(int)
    inside_y = canvas.ys % 8
    butt = canvas.xs == np.array([5, 21, 12, 28])[row % 4]
    tone = np.array([0.04, -0.05, 0.01, -0.025])[row % 4] + 0.04 * (noise_2d(canvas, 16, 8, 5113) - 0.5)
    grain = noise_2d(canvas, 8, 1, 5110)
    value = 0.56 + tone + 0.12 * (grain - 0.5) + 0.04 * (noise_2d(canvas, 1, 1, 5111) - 0.5) + 0.08 * (inside_y == 0) - 0.08 * (inside_y == 6)
    canvas.paint(np.ones(butt.shape, bool), to_ramps(value, [RAMPS["wood"], RAMPS["oak"], RAMPS["straw"]], 0.45 + 0.3 * (grain - 0.5) + 2 * tone, steps=6, substeps=6),
                 normal=UP, height=TOP_HEIGHT)
    canvas.paint((inside_y == 7) | butt, to_ramp(0.15 + 0.06 * grain, RAMPS["wood"]))
    sheen = fbm(canvas, 16, 8, 5112)
    canvas.paint((inside_y >= 1) & (inside_y <= 3) & (sheen > 0.55), to_ramps(value + 0.06 * (sheen - 0.5) * 4, [RAMPS["oak"], RAMPS["straw"]], 0.55, steps=4, substeps=6))


def ochre_plaster_top(canvas):
    """Le dessus d'un mur enduit à la chaux ocre."""
    plaster_top(canvas, ("earth", "ochre", "earth", "chalk_warm"), 0.6, 5120, spread=0.8)


def bluestone_top(canvas):
    """Le dessus d'un mur coiffé de pierre bleue (le petit granit de Flandre) : des dalles bouchardées à la marge
    ciselée, semées des points blancs de ses fossiles."""
    column = (canvas.xs // 16).astype(int)
    inside_x, inside_y = canvas.xs % 16, (canvas.ys + 8 * column) % 32
    joint = (inside_x == 15) | (inside_y == 31)
    margin = ~joint & ((inside_x == 0) | (inside_x == 14) | (inside_y == 0) | (inside_y == 30))
    tone = np.array([0.02, -0.03])[column] + 0.03 * ((canvas.ys + 8 * column) // 32 % 2)
    value = 0.46 + tone + 0.07 * (noise_2d(canvas, 1, 1, 5130) - 0.5) + 0.1 * (fbm(canvas, 8, 8, 5131) - 0.5) + 0.07 * margin
    canvas.paint(np.ones(joint.shape, bool), to_ramps(value, [RAMPS["slate"], RAMPS["sandstone_blue"], RAMPS["chalk_cool"]], 0.25 + 0.6 * fbm(canvas, 4, 4, 5132), steps=8, substeps=10),
                 normal=UP, height=TOP_HEIGHT)
    canvas.paint(~joint & ~margin & (noise_2d(canvas, 1, 1, 5133) > 0.985), to_ramp(0.66, RAMPS["chalk_cool"]))
    canvas.paint(joint, to_ramps(0.5 + 0.06 * (noise_2d(canvas, 1, 1, 5134) - 0.5), [RAMPS["chalk_warm"], RAMPS["stone"]], 0.5, steps=2, substeps=6))


def limed_brick_top(canvas):
    """Le dessus d'un mur de briques blanchies : des briques en boutisse sous la chaux, rouges là où elle s'écaille."""
    course = (canvas.ys // 4).astype(int)
    inside_x, inside_y = (canvas.xs + 4 * (course % 2)) % 8, canvas.ys % 4
    joint = (inside_x == 7) | (inside_y == 3)
    tone = (noise_2d(canvas, 8, 4, 5140) - 0.5) * 0.08
    lime = fbm(canvas, 8, 8, 5141) + 0.1 * (noise_2d(canvas, 1, 1, 5142) - 0.5)
    value = 0.76 + tone + 0.05 * (noise_2d(canvas, 1, 1, 5143) - 0.5) + 0.08 * (fbm(canvas, 16, 16, 5144) - 0.5) + 0.05 * (inside_y == 0) - 0.05 * (inside_y == 2)
    canvas.paint(np.ones(joint.shape, bool), to_ramps(value, [RAMPS["whitewash"], RAMPS["chalk_warm"], RAMPS["linen"]], 0.15 + 0.8 * lime, steps=6, substeps=6), normal=UP, height=TOP_HEIGHT)
    bare = ~joint & (lime < 0.24)
    canvas.paint(bare, to_ramps(0.64 + tone + 0.06 * (inside_y == 0), [RAMPS["brick_rose"], RAMPS["shell"]], 0.6, steps=4, substeps=6))
    canvas.paint(joint, to_ramps(0.6 + tone, [RAMPS["whitewash"], RAMPS["chalk_warm"]], 0.6, steps=4, substeps=6))


def dark_oak_top(canvas):
    """Le dessus d'un mur à colombages : la sablière de chêne sombre, ses coups de doloire, ses gerces, ses chevilles."""
    inside_y = canvas.ys % 16
    joint = inside_y == 15
    grain = noise_2d(canvas, 8, 1, 5150)
    adze = 0.05 * np.sin(2 * np.pi * (canvas.xs + 3 * (canvas.ys // 16)) / 6.4)
    value = 0.36 + 0.12 * (grain - 0.5) + adze + 0.05 * (noise_2d(canvas, 1, 1, 5151) - 0.5) + 0.06 * (fbm(canvas, 16, 8, 5153) - 0.5) + 0.07 * (inside_y == 0) - 0.06 * (inside_y == 14)
    canvas.paint(np.ones(joint.shape, bool), to_ramps(value, [RAMPS["bark"], RAMPS["wood"], RAMPS["oak"]], 0.45 + 0.4 * (grain - 0.5), steps=6, substeps=6), normal=UP, height=TOP_HEIGHT)
    check = (np.abs(inside_y - 6 - 2 * np.sin(canvas.xs / 5)) < 0.5) & (noise_2d(canvas, 8, 2, 5152) > 0.62)
    canvas.paint(check, to_ramp(0.22, RAMPS["bark"]))
    canvas.paint(joint, to_ramp(0.12, RAMPS["bark"]))
    peg = (np.hypot(canvas.xs - 9.5, inside_y - 7.5) < 1.4) & (canvas.ys < 16) | (np.hypot(canvas.xs - 25.5, inside_y - 8) < 1.4) & (canvas.ys >= 16)
    canvas.paint(peg, to_ramps(0.44 + 0.08 * (noise_2d(canvas, 1, 1, 5154) - 0.5), [RAMPS["wood"], RAMPS["oak"]], 0.6, steps=2, substeps=6))


# ---------------------------------------------------------------- les dessus des murs de la Côte


def beam_top(touch):
    """Le dessus d'un mur de la Côte : le chêne sombre de la poutre qui court en haut de sa face (la bande du haut
    de plaster_wall, faience_wall, brick_wall, stone_wall), deux pièces par case ; et la marque de son mur."""
    def paint_top(canvas):
        inside_y = canvas.ys % 16
        grain = noise_2d(canvas, 8, 1.5, 5160)
        value = 0.32 + 0.12 * (grain - 0.5) + 0.05 * (noise_2d(canvas, 1, 1, 5161) - 0.5) + 0.06 * (fbm(canvas, 16, 8, 5164) - 0.5) + 0.07 * (inside_y == 0) - 0.06 * (inside_y == 14)
        hue = 0.45 + 0.4 * (grain - 0.5) + 0.15 * (canvas.ys >= 16)
        canvas.paint(np.ones(grain.shape, bool), to_ramps(value, [RAMPS["bark"], RAMPS["wood"], RAMPS["oak"]], hue, steps=6, substeps=10), normal=UP, height=OLD_TOP_HEIGHT)
        canvas.paint(inside_y == 15, to_ramp(0.1 + 0.05 * grain, RAMPS["wood"]))
        speck = noise_2d(canvas, 1, 1, 5162)
        if touch == "lime":                                              # la poutre voilée du chaulage du mur, plus blanche par plaques
            tint(canvas, inside_y != 15, 0.1, RAMPS["whitewash"][4])
            tint(canvas, (fbm(canvas, 8, 4, 5165) > 0.6) & (inside_y != 15), 0.1, RAMPS["whitewash"][3])
        if touch == "wax":                                               # la poutre cirée : un lustre doux, dans le fil
            tint(canvas, (inside_y >= 2) & (inside_y <= 5) & (grain > 0.45), 0.12, (240, 200, 140))
        if touch == "soot":                                              # la poutre enfumée, la poussière de brique aux joints
            darken(canvas, inside_y != 15, (0.86, 0.84, 0.9))
            tint(canvas, (inside_y >= 13) & (inside_y != 15) & (speck > 0.4), 0.2, RAMPS["brick"][3])
        if touch == "silver":                                            # le vieux chêne grisé
            tint(canvas, inside_y != 15, 0.2 + 0.06 * (grain > 0.55), RAMPS["chalk_cool"][3])
    return paint_top


# ---------------------------------------------------------------- les murs neufs


def panelled_wall(variant):
    """Le lambris de bois peint en vert sur le bas (une case), la cimaise, l'enduit crème au-dessus."""
    def draw(canvas):
        height = standing(canvas, WALL_PX)
        xs, ys = canvas.xs, canvas.ys
        plaster = (ys >= BAND) & (ys <= 44)
        mottle = face_fbm(canvas, 8, 8, 5200, variant)
        value = (0.76 + 0.06 * (mottle - 0.5) + 0.04 * (face_noise(canvas, 6, 2, 5201, variant) - 0.5) + 0.03 * (noise_2d(canvas, 1, 1, 5202 + variant) - 0.5)
                 - 0.07 * np.clip(1 - (ys - BAND) / 10, 0, 1))
        canvas.paint(plaster, to_ramps(value, [RAMPS["chalk_warm"], RAMPS["linen"], RAMPS["beach_pale"]], 0.25 + 0.55 * mottle, steps=6, substeps=6),
                     normal=FACADE_NORMAL, height=height)
        green = [RAMPS["scrub"], RAMPS["marram"], RAMPS["scrub"]]
        brush_v, brush_h = noise_2d(canvas, 1, 6, 5203), noise_2d(canvas, 6, 1, 5204)
        rail = (ys >= 45) & (ys <= 47)                                   # la cimaise : un boudin qui prend le jour
        canvas.paint(rail, to_ramps(profile(canvas, {45: 0.78, 46: 0.58, 47: 0.3}) + 0.06 * (brush_h - 0.5), green, 0.4, steps=6, substeps=6), normal=FACADE_NORMAL, height=height)
        local = (xs + 2) % CELL                                          # le montant est à cheval sur le raccord
        stile = local < 4
        frame = (ys >= 48) & (ys <= 74) & (stile | (ys <= 50) | (ys >= 71))
        panel = (ys >= 51) & (ys <= 70) & ~stile
        relief = (profile(canvas, {48: 0.14, 50: -0.06, 71: 0.12, 74: -0.1, 51: -0.2, 52: 0.12, 53: 0.08, 54: 0.04, 67: -0.04, 68: -0.08, 69: -0.12, 70: -0.06})
                  + 0.1 * stile * (local == 0) - 0.08 * stile * (local == 3)
                  + panel * (-0.18 * (local == 4) + 0.08 * (local == 5) + 0.04 * (local == 6) - 0.06 * (local == 30) - 0.1 * (local == 31)))
        relief = np.where(panel & (relief == 0) & (ys > 54) & (ys < 67) & (local > 6) & (local < 30), 0.03, relief)       # le champ, un peu bombé
        scuff = blobs(canvas, [((10, 72, 5, 3, 0.8),), ((22, 73, 6, 3, 0.9),), ((14, 72, 7, 3, 0.7),)][variant])
        paint = 0.54 + relief + 0.06 * np.where(stile, brush_v - 0.5, brush_h - 0.5) + 0.03 * (noise_2d(canvas, 1, 1, 5205 + variant) - 0.5)
        hue = 0.45 + 0.3 * (face_fbm(canvas, 8, 8, 5206, variant) - 0.5) + 0.25 * scuff
        canvas.paint(frame | panel, to_ramps(paint + 0.1 * scuff, green, hue, steps=6, substeps=6), normal=FACADE_NORMAL, height=height)
        plinth = ys >= 75
        canvas.paint(plinth, to_ramps(0.32 + profile(canvas, {75: 0.2, 76: 0.06}) + 0.06 * (brush_h - 0.5), [RAMPS["scrub"], RAMPS["rush"]], 0.4, steps=6, substeps=6),
                     normal=FACADE_NORMAL, height=height)
        tint(canvas, rail | frame | panel | plinth, 0.24, (150, 154, 136))      # une peinture à l'huile passée : le vert grisé
        if variant == 0:
            crack(canvas, 5207, 21, 10, 34, plaster)
        if variant == 1:
            damp(canvas, [(12, 38, 8, 9, 0.9), (18, 43, 6, 4, 0.5)], plaster, 5208)
        if variant == 2:
            nail(canvas, 15, 21)
            sunbeam(canvas, (6, 12, 70, 4))
        top_band(canvas, cream_plaster_top)
    return draw


ROSE_SPRIG = (".rRr.", "rRWRr", ".rRr.", "g.g.g", ".gGg.", "..g..")
FORGET_ME_NOT = (".b.", "bYb", ".b.")


def stamp(canvas, rows, left, top, palette):
    """Une petite figure dessinée point par point (une lettre par couleur, « . » pour rien), repliée de côté."""
    for dy, line in enumerate(rows):
        for dx, letter in enumerate(line):
            if letter != ".":
                canvas.paint(box(canvas, (left + dx) % CELL, top + dy, (left + dx) % CELL, top + dy), palette[letter])


def wallpaper_wall(variant):
    """Le papier peint à fleurs : un fond crème à fines rayures vert sauge, des bouquets de roses en quinconce et des
    myosotis entre eux, une frise en haut ; un lambris de chêne en bas, sa cimaise, sa plinthe."""
    def draw(canvas):
        height = standing(canvas, WALL_PX)
        xs, ys = canvas.xs, canvas.ys
        paper = (ys >= 11) & (ys <= 49)
        aged = face_fbm(canvas, 8, 8, 5300, variant)
        stripe = np.isin(xs % 16, (0, 2))
        value = 0.8 + 0.04 * (aged - 0.5) + 0.03 * (noise_2d(canvas, 1, 1, 5301 + variant) - 0.5) - 0.08 * np.clip(1 - (ys - 11) / 12, 0, 1)
        canvas.paint(paper, to_ramps(value, [RAMPS["linen"], RAMPS["chalk_warm"], RAMPS["wash_ochre"]], 0.35 + 0.35 * aged, steps=6, substeps=6),
                     normal=FACADE_NORMAL, height=height)
        canvas.paint(paper & stripe, to_ramps(value - 0.1, [RAMPS["scrub"], RAMPS["marram"]], 0.3 + 0.4 * aged, steps=4, substeps=6))
        rose = {"r": RAMPS["ragged_robin"][1], "R": RAMPS["thrift"][1], "W": RAMPS["thrift"][2], "g": RAMPS["scrub"][3], "G": RAMPS["scrub"][4]}
        blue = {"b": RAMPS["forget_me_not"][2], "Y": RAMPS["buttercup"][3]}
        for row, top in enumerate(range(13, 46, 10)):
            stamp(canvas, ROSE_SPRIG, 4 + 16 * (row % 2), top, rose)
            stamp(canvas, FORGET_ME_NOT, 13 - 16 * (row % 2) + 16, top + 4, blue)
        frieze = (ys >= BAND) & (ys <= 10)                               # la frise : une torsade bordeaux et or
        canvas.paint(frieze, to_ramps(0.5 + 0.2 * ((xs + 2 * (ys - 8)) % 4 < 2) - 0.12 * (ys == 10) - 0.15 * (ys == BAND), [RAMPS["pack_red"], RAMPS["wash_ochre"]], 0.2 + 0.6 * ((xs + ys) % 4 < 1),
                                      steps=2, substeps=6), normal=FACADE_NORMAL, height=height)
        rail = (ys >= 50) & (ys <= 52)
        oak(canvas, rail, profile(canvas, {50: 0.74, 51: 0.55, 52: 0.32}), 5302, height, ramps=("oak", "straw"))
        boards = (ys >= 53) & (ys <= 74)                                 # le lambris : des lames à rainure
        groove, lip = xs % 8 == 7, xs % 8 == 0
        tone = face_noise(canvas, 8, 32, 5303, variant) - 0.5
        oak(canvas, boards, 0.5 + 0.1 * tone + 0.08 * lip - 0.14 * groove - 0.06 * (ys == 53) - 0.04 * (ys >= 72), 5304, height, along_x=False, ramps=("wood", "oak", "straw"))
        oak(canvas, ys >= 75, 0.3 + profile(canvas, {75: 0.2, 76: 0.08}), 5305, height)
        if variant == 1:
            damp(canvas, [(21, 18, 7, 9, 0.9), (24, 13, 4, 4, 0.4)], paper, 5306)
            canvas.paint(box(canvas, 15, 11, 16, 13) & (xs - 15 + ys - 11 < 3), to_ramp(0.62, RAMPS["chalk_warm"]))     # un coin décollé
        if variant == 2:                                                 # la trace claire d'un cadre décroché, son clou
            ghost = box(canvas, 8, 19, 23, 36)
            tint(canvas, ghost & ~stripe, 0.3, (255, 248, 226))
            tint(canvas, ghost & stripe, 0.18, (255, 248, 226))
            darken(canvas, box(canvas, 9, 37, 24, 37) | box(canvas, 24, 20, 24, 37), (0.9, 0.88, 0.92))
            nail(canvas, 15, 17)
        top_band(canvas, oak_board_top)
    return draw


def ochre_wall(variant):
    """L'enduit à la chaux ocre, patiné de coups de brosse croisés ; une cimaise de bois, le bas plus sombre, la
    plinthe brune."""
    def draw(canvas):
        height = standing(canvas, WALL_PX)
        xs, ys = canvas.xs, canvas.ys
        upper, lower = (ys >= BAND) & (ys <= 46), (ys >= 50) & (ys <= 74)
        cloud = face_fbm(canvas, 8, 8, 5400, variant)
        strokes = 0.5 * diagonal_noise(canvas, 8, 2, 5401, True) + 0.5 * diagonal_noise(canvas, 8, 2, 5402, False)
        value = 0.6 + 0.12 * (cloud - 0.5) + 0.07 * (strokes - 0.5) + 0.03 * (noise_2d(canvas, 1, 1, 5403 + variant) - 0.5) - 0.08 * np.clip(1 - (ys - BAND) / 10, 0, 1)
        canvas.paint(upper, to_ramps(value, [RAMPS["earth"], RAMPS["ochre"], RAMPS["earth"], RAMPS["chalk_warm"]], 0.1 + 0.6 * cloud + 0.25 * (strokes - 0.5), steps=6, substeps=6),
                     normal=FACADE_NORMAL, height=height)
        canvas.paint(lower, to_ramps(value - 0.14 + 0.03 * (ys > 70) - 0.06 * (ys == 50), [RAMPS["earth_red"], RAMPS["earth_red"], RAMPS["earth"]], 0.1 + 0.5 * cloud, steps=6, substeps=6),
                     normal=FACADE_NORMAL, height=height)
        oak(canvas, (ys >= 47) & (ys <= 49), profile(canvas, {47: 0.62, 48: 0.42, 49: 0.22}), 5404, height)
        oak(canvas, ys >= 75, 0.26 + profile(canvas, {75: 0.18, 76: 0.07}), 5405, height, ramps=("wood", "bark"))
        if variant == 0:
            crack(canvas, 5406, 11, 22, 46, upper)
        if variant == 1:                                                 # une auréole d'humidité, son salpêtre
            damp(canvas, [(16, 40, 9, 9, 0.9)], upper, 5407)
            canvas.paint(upper & (blobs(canvas, [(16, 40, 9, 9, 0.9)]) > 0.02) & (noise_2d(canvas, 1, 1, 5408) > 0.93), to_ramp(0.85, RAMPS["chalk_warm"]))
        if variant == 2:
            nail(canvas, 19, 26)
            sunbeam(canvas, (5, 14, 72, 5))
        top_band(canvas, ochre_plaster_top)
    return draw


def tiled_wall(variant):
    """Les carreaux de faïence blancs et bleus jusqu'à mi-hauteur (la boutique, le fumoir, la cuisine) : coins
    bleus qui font une étoile à la rencontre de quatre carreaux, une frise bleue, une plinthe ; l'enduit blanc au-dessus."""
    def draw(canvas):
        height = standing(canvas, WALL_PX)
        xs, ys = canvas.xs, canvas.ys
        plaster = (ys >= BAND) & (ys <= 38)
        cloud = face_fbm(canvas, 8, 8, 5500, variant)
        value = 0.8 + 0.05 * (cloud - 0.5) + 0.03 * (noise_2d(canvas, 1, 1, 5501 + variant) - 0.5) - 0.08 * np.clip(1 - (ys - BAND) / 10, 0, 1)
        canvas.paint(plaster, to_ramps(value, [RAMPS["whitewash"], RAMPS["chalk_cool"], RAMPS["chalk_warm"]], 0.2 + 0.6 * cloud, steps=6, substeps=6),
                     normal=FACADE_NORMAL, height=height)
        blue = [RAMPS["shutter_blue"], RAMPS["boat_blue"]]
        canvas.paint(ys == 39, to_ramps(0.86 - 0.04 * (noise_2d(canvas, 2, 1, 5502) - 0.5), [RAMPS["whitewash"], RAMPS["glass"]], 0.3, steps=4, substeps=6), normal=FACADE_NORMAL, height=height)
        frieze = (ys >= 40) & (ys <= 43)
        wave = (np.abs((xs % 8) - 3.5 - 1.5 * np.sin(np.pi * (ys - 40) / 3)) < 0.8) & (ys > 40) & (ys < 43)
        canvas.paint(frieze, to_ramps(0.42 + 0.1 * (ys == 40) - 0.08 * (ys == 43) + 0.04 * (noise_2d(canvas, 1, 1, 5503) - 0.5), blue, 0.4, steps=4, substeps=6),
                     normal=FACADE_NORMAL, height=height)
        canvas.paint(frieze & wave, to_ramp(0.78, RAMPS["whitewash"]))
        field = (ys >= 44) & (ys <= 75)
        tile_x, tile_y = (xs // 8).astype(int), ((ys - 44) // 8).astype(int)
        inner_x, inner_y = xs % 8, (ys - 44) % 8
        joint = (inner_x == 7) | (inner_y == 7)
        tile_tone = np.random.default_rng([5504, variant]).uniform(-0.04, 0.04, (4, 4))[np.clip(tile_y, 0, 3), tile_x]
        tile_tone = np.where((tile_x == 0) | (tile_x == 3), np.random.default_rng(5504).uniform(-0.04, 0.04, (4, 4))[np.clip(tile_y, 0, 3), tile_x], tile_tone)
        glaze = 0.86 + tile_tone - 0.12 * (inner_x / 7) * (inner_y / 7) + 0.03 * (noise_2d(canvas, 1, 1, 5505 + variant) - 0.5)
        canvas.paint(field, to_ramps(glaze, [RAMPS["whitewash"], RAMPS["chalk_cool"], RAMPS["chalk_warm"]], 0.3 + 0.4 * face_noise(canvas, 8, 8, 5506, variant), steps=6, substeps=6),
                     normal=FACADE_NORMAL, height=height)
        corner_x, corner_y = np.minimum(inner_x, 6 - inner_x), np.minimum(inner_y, 6 - inner_y)
        ornament = field & ~joint & ((corner_x + corner_y == 0) | ((tile_x + tile_y) % 2 == 0) & (inner_x == 3) & (inner_y == 3))
        canvas.paint(ornament, to_ramps(0.48 + 0.12 * (inner_x == 3), blue, 0.5, steps=4, substeps=6))
        canvas.paint(field & ~joint & (inner_x == 0) & (inner_y >= 2) & (inner_y <= 4), RAMPS["whitewash"][-1])       # le reflet de l'émail
        canvas.paint(field & joint, to_ramp(0.62, RAMPS["chalk_cool"]))
        decorated = [(1, 1), (2, 2), (1, 3)][variant]                    # un carreau peint d'une fleurette, au milieu
        flower = field & (tile_x == decorated[0]) & (tile_y == decorated[1]) & (np.abs(inner_x - 3) + np.abs(inner_y - 3) <= 1.5) & ~joint
        canvas.paint(flower, to_ramps(0.45 + 0.2 * ((inner_x == 3) & (inner_y == 3)), blue, 0.6, steps=4, substeps=6))
        plinth = ys >= 76
        canvas.paint(plinth, to_ramps(0.34 + profile(canvas, {76: 0.24, 77: 0.08}) + 0.04 * (noise_2d(canvas, 1, 1, 5507) - 0.5), blue, 0.3, steps=4, substeps=6),
                     normal=FACADE_NORMAL, height=height)
        if variant == 1:                                                 # un carreau fêlé, une tache sur l'enduit
            darken(canvas, field & (tile_x == 2) & (tile_y == 1) & (np.abs(inner_y - 1 - 0.8 * inner_x) < 0.6) & ~joint, (0.62, 0.62, 0.72))
            damp(canvas, [(10, 30, 6, 7, 0.8)], plaster, 5508)
        if variant == 2:
            nail(canvas, 12, 24)
            sunbeam(canvas, (14, 10, 74, 4))
        top_band(canvas, bluestone_top)
    return draw


def whitebrick_wall(variant):
    """La brique blanchie à la chaux sous une poutre de chêne, le soubassement goudronné noir comme aux maisons de
    pêcheurs ; la chaux s'écaille par plaques et montre la brique rouge."""
    def draw(canvas):
        height = standing(canvas, WALL_PX)
        xs, ys = canvas.xs, canvas.ys
        oak(canvas, (ys >= BAND) & (ys <= 13), profile(canvas, {7: 0.5, 8: 0.62, 9: 0.5, 10: 0.44, 11: 0.42, 12: 0.36, 13: 0.2}), 5600, height, ramps=("bark", "wood", "oak"))
        bricks = (ys >= 14) & (ys <= 73)
        course = ((ys - 14) // 4).astype(int)
        inside_x, inside_y = (xs + 8 * (course % 2)) % 16, (ys - 14) % 4
        joint = (inside_x == 15) | (inside_y == 3)
        tone = (face_noise(canvas, 16, 4, 5601, variant) - 0.5) * 0.08
        flaking = face_fbm(canvas, 8, 8, 5602, variant) + blobs(canvas, [((16, 38, 9, 8, 0.4),), (), ((10, 58, 6, 6, 0.3),)][variant])
        value = (0.78 + tone + 0.04 * (noise_2d(canvas, 1, 1, 5603 + variant) - 0.5) + 0.05 * (inside_y == 0) - 0.06 * (inside_y == 2) - 0.08 * (ys == 14)
                 - 0.05 * np.clip((ys - 60) / 12, 0, 1))
        canvas.paint(bricks, to_ramps(value, [RAMPS["whitewash"], RAMPS["chalk_warm"], RAMPS["chalk_cool"]], 0.3 + 0.4 * flaking, steps=6, substeps=6),
                     normal=FACADE_NORMAL, height=height)
        canvas.paint(bricks & joint, to_ramps(value - 0.14, [RAMPS["whitewash"], RAMPS["chalk_warm"]], 0.5, steps=4, substeps=6))
        bare = bricks & ~joint & (flaking > 0.76)
        canvas.paint(bare, to_ramps(0.56 + tone + 0.08 * (inside_y == 0) - 0.06 * (inside_y == 2), [RAMPS["brick_rose"], RAMPS["shell"]], 0.3 + 4 * tone, steps=4, substeps=6))
        canvas.paint(bricks & ~joint & ~bare & (flaking > 0.72), to_ramps(value - 0.06, [RAMPS["chalk_warm"], RAMPS["shell"]], 0.5, steps=2, substeps=6))
        tar_top = 72 - (noise_2d(canvas, 1, 80, 5604) > 0.72) + (noise_2d(canvas, 1, 80, 5604) < 0.12)     # le bord du pinceau
        tar = ys >= tar_top
        gloss = (ys == tar_top + 1) | ((ys - tar_top) % 3 == 0) & (noise_2d(canvas, 3, 1, 5605) > 0.6)
        canvas.paint(tar, to_ramps(0.4 + 0.25 * gloss + 0.05 * (noise_2d(canvas, 1, 1, 5606) - 0.5), [RAMPS["tar"], RAMPS["slate"]], 0.3 + 0.3 * gloss, steps=4, substeps=6),
                     normal=FACADE_NORMAL, height=height)
        if variant == 1:                                                 # une fissure qui suit les joints, en escalier
            step = bricks & joint & (np.abs(xs - 12 - 0.9 * (ys - 20)) < 2.5) & (ys < 52)
            darken(canvas, step, (0.55, 0.54, 0.66))
        if variant == 2:
            nail(canvas, 20, 30)
            sunbeam(canvas, (7, 16, 70, 4))
            damp(canvas, [(16, 70, 10, 6, 0.8)], bricks, 5607)
        top_band(canvas, limed_brick_top)
    return draw


def timber_wall(variant):
    """Les colombages de chêne sombre et le torchis crème entre eux : la sablière en haut, un poteau à cheval sur le
    raccord, l'entretoise, la sablière basse ; une décharge en écharpe selon la face ; le torchis bombé, ses brins de
    paille, son retrait le long des bois."""
    def draw(canvas):
        height = standing(canvas, WALL_PX)
        xs, ys = canvas.xs, canvas.ys
        local = (xs + 2) % CELL                                          # le poteau : x 30 à 1
        post = local < 5
        plate, rail, sill = (ys >= 8) & (ys <= 12), (ys >= 42) & (ys <= 46), ys >= 73
        brace_spot = [(2, 41, 29, 13), (2, 47, 29, 72), None][variant]
        brace = np.zeros(post.shape, bool)
        if brace_spot:
            x0, y0, x1, y1 = brace_spot
            slope = (y1 - y0) / (x1 - x0)
            brace = ~post & (np.abs(ys - y0 - slope * (xs - x0)) < 2.6) & (ys >= min(y0, y1)) & (ys <= max(y0, y1))
        timber = post | plate | rail | sill | brace
        daub = ~timber & (ys >= BAND)
        bulge = np.clip(1 - np.abs(local - 17) / 13, 0, 1) * 0.05
        cloud = face_fbm(canvas, 8, 8, 5700, variant)
        value = 0.76 + bulge + 0.06 * (cloud - 0.5) + 0.05 * (noise_2d(canvas, 1, 1, 5701 + variant) - 0.5) + 0.03 * (noise_2d(canvas, 2, 2, 5702) - 0.5)
        canvas.paint(daub, to_ramps(value, [RAMPS["chalk_warm"], RAMPS["linen"], RAMPS["beach_pale"]], 0.3 + 0.5 * cloud, steps=6, substeps=6), normal=FACADE_NORMAL, height=height)
        straw = daub & (noise_2d(canvas, 2, 1, 5703 + variant) > 0.93)                  # les brins de paille, couchés
        canvas.paint(straw, to_ramps(value - 0.08, [RAMPS["chalk_warm"], RAMPS["straw"]], 0.3, steps=4, substeps=6))
        gap = daub & (np.roll(timber, 1, 0) | np.roll(timber, 1, 1) | np.roll(timber, -1, 1)) & (noise_2d(canvas, 1, 1, 5705) > 0.3)
        darken(canvas, gap, (0.62, 0.6, 0.7))                            # le retrait du torchis contre le bois
        grain_v, grain_h = noise_2d(canvas, 1.5, 8, 5706), noise_2d(canvas, 8, 1.5, 5707)
        adze = 0.04 * np.sin(2 * np.pi * ys / 7.3) * post + 0.04 * np.sin(2 * np.pi * xs / 6.1) * (plate | rail | sill)
        wood_value = 0.34 + adze + 0.04 * (noise_2d(canvas, 1, 1, 5708) - 0.5)
        wood_value += np.where(post, 0.12 * (grain_v - 0.5) + 0.08 * (local == 0) - 0.06 * (local == 4), 0.12 * (grain_h - 0.5))
        wood_value += profile(canvas, {8: 0.08, 12: -0.06, 42: 0.08, 46: -0.06, 73: 0.1})
        canvas.paint(timber & ~brace, to_ramps(wood_value, [RAMPS["bark"], RAMPS["wood"], RAMPS["oak"]], 0.45 + 0.3 * (grain_v - 0.5), steps=6, substeps=6),
                     normal=FACADE_NORMAL, height=height)
        if brace_spot:
            grain_d = diagonal_noise(canvas, 8, 1, 5709, falling=brace_spot[1] < brace_spot[3])
            edge = np.abs(ys - y0 - slope * (xs - x0))
            canvas.paint(brace, to_ramps(0.32 + 0.12 * (grain_d - 0.5) + 0.06 * (ys - y0 - slope * (xs - x0) < -1.6) - 0.06 * (edge > 1.6) * (ys - y0 - slope * (xs - x0) > 0),
                                         [RAMPS["bark"], RAMPS["wood"], RAMPS["oak"]], 0.5, steps=6, substeps=6), normal=FACADE_NORMAL, height=height)
        for peg_y in (10, 44):                                           # les chevilles aux assemblages
            canvas.paint(box(canvas, 0, peg_y - 1, 0, peg_y), to_ramp(0.55, RAMPS["oak"]))
            canvas.paint(box(canvas, 31, peg_y - 1, 31, peg_y), to_ramp(0.4, RAMPS["oak"]))
        check = post & (local == 2) & (noise_2d(canvas, 1, 6, 5710) > 0.6) & (ys > 14) & (ys < 70)
        canvas.paint(check, to_ramp(0.12, RAMPS["bark"]))
        if variant == 2:                                                 # sans écharpe : une fissure du torchis, un clou
            crack(canvas, 5711, 14, 50, 70, daub)
            nail(canvas, 20, 26)
            sunbeam(canvas, (8, 15, 40, 4))
        top_band(canvas, dark_oak_top)
    return draw


WALLS = {
    "panelled_wall": (panelled_wall, cream_plaster_top),
    "wallpaper_wall": (wallpaper_wall, oak_board_top),
    "ochre_wall": (ochre_wall, ochre_plaster_top),
    "tiled_wall": (tiled_wall, bluestone_top),
    "whitebrick_wall": (whitebrick_wall, limed_brick_top),
    "timber_wall": (timber_wall, dark_oak_top),
}
OLD_WALL_TOPS = {"plaster_wall": "lime", "faience_wall": "wax", "brick_wall": "soot", "stone_wall": "silver"}

PIECES = (
    [Piece(f"{name}_{'abc'[variant]}", 1, WALL_CELLS, 0, 0, True, paint(variant)) for name, (paint, _) in WALLS.items() for variant in range(3)]
    + [Piece(f"{name}_cap", 1, 1, 0, 0, True, top) for name, (_, top) in WALLS.items()]
    + [Piece(f"{name}_cap", 1, 1, 0, 0, True, beam_top(touch)) for name, touch in OLD_WALL_TOPS.items()]
)
