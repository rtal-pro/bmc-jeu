"""Les meubles des maisons du marais, suite (lot 6, D31) : l'armoire normande, la table de toilette, la fenêtre au
moulinet ; la cuisinière de fonte, l'évier de grès et sa pompe, la table de cuisine ; la machine à coudre, le coffre
à linge, l'étendoir. Les outils (ellipse, dome, side, cloth, carve…) sont ceux de pieces/marsh_interior_homes.py.

Mêmes règles que pieces/interior_furniture.py : l'emprise en bas de l'image, jamais en miroir, la lumière peinte
du nord-ouest, le dessus plus clair que la façade, ombres violettes et lumières jaunes, le cerne d'outline.
"""
import numpy as np
from kit.canvas import darken, fbm, noise_2d, outline, to_ramp, to_ramps
from kit.charter import RAMPS
from kit.finish import finish
from kit.furniture import glow, plate, standing, wood
from kit.house_parts import FACADE_NORMAL, UP, box, dot
from pieces import Piece
from pieces.interior_furniture import foot_of, opaque
from pieces.interior_room import wall_hung
from pieces.marsh_interior_homes import BRASS, carve, cloth, dome, ellipse, knob, lace, recess, rosette, segment, side, spindle


def vessel(canvas, centre, top, bottom, profile, ramp, foot, value=0.74, contrast=0.5):
    """Un pot tourné vu de face (pichet, broc, bouilloire, seau) : `profile(depth)` donne sa demi-largeur de depth = 0 (en
    haut) à 1 (en bas). Éclairé à gauche, un reflet vertical au tiers gauche. Rend son masque et sa position en
    travers (de -1 à gauche à 1 à droite)."""
    depth = np.clip((canvas.ys + 0.5 - top) / max(bottom - top, 1), 0, 1)
    half = profile(depth)
    across = (canvas.xs + 0.5 - centre) / np.maximum(half, 0.5)
    mask = (np.abs(across) <= 1) & (canvas.ys >= top) & (canvas.ys <= bottom)
    normal = np.stack([across * 0.8, np.full_like(across, 0.6), np.zeros_like(across)], -1)
    canvas.paint(mask, to_ramp(value - contrast * (across + 1) / 2, RAMPS[ramp]), normal=normal, height=standing(canvas, foot))
    canvas.paint(mask & (np.abs(across + 0.5) < 0.16) & (depth > 0.1) & (depth < 0.85), RAMPS[ramp][-1])
    return mask, across


def gingham(canvas, mask, value, ramp, size=2, normal=FACADE_NORMAL, height=0):
    """Un vichy : des bandes de `size` points croisées ; là où deux bandes se croisent, la couleur franche."""
    across, down = (canvas.xs // size) % 2, (canvas.ys // size) % 2
    strength = (across + down) / 2
    canvas.paint(mask, to_ramps(value - 0.32 * strength, [RAMPS["whitewash"], RAMPS[ramp]], 0.35 + 0.65 * np.minimum(across + down, 1), steps=2, substeps=5),
                 normal=normal, height=height)


def triangle(canvas, first, second, third):
    """Le triangle de sommets (x, y) donnés, en points, bords compris."""
    def edge(start, end):
        return (canvas.xs + 0.5 - start[0]) * (end[1] - start[1]) - (canvas.ys + 0.5 - start[1]) * (end[0] - start[0])
    sides = edge(first, second), edge(second, third), edge(third, first)
    return np.all([value >= 0 for value in sides], 0) | np.all([value <= 0 for value in sides], 0)


def folds(canvas, x0, x1, period=4.0):
    """Les plis verticaux d'une étoffe qui pend : un creux tous les `period` points, plus sombre à droite du pli."""
    return 0.12 * np.sin((canvas.xs - x0) * 2 * np.pi / period) * np.clip((canvas.xs - x0) / max(x1 - x0, 1) * 4, 0, 1)


# ---------------------------------------------------------------- la chambre


def wardrobe(canvas):
    """L'armoire normande en chêne ciré : la corniche cintrée en chapeau de gendarme, une corbeille de fleurs
    sculptée au fronton, deux portes à panneaux (le haut cintré, une branche de roses sculptée ; le bas, un losange
    à rosace), la longue entrée de serrure en laiton ajouré, les fiches des gonds, la traverse du bas chantournée
    et ses pieds en escargot."""
    foot = foot_of(canvas)                                                                 # 86
    rows, cols = canvas.ys, canvas.xs
    height = standing(canvas, foot)
    sheen = 0.06 * (fbm(canvas, 10, 14, 1201) - 0.5)                                       # le ciré, par plaques
    body = box(canvas, 3, 14, 60, 80)
    wood(canvas, body, 0.5 - 0.22 * side(canvas, 3, 60) + sheen, 1200, FACADE_NORMAL, height, False)
    # la corniche cintrée : ses moulures suivent le cintre
    arch = 2 + 7 * (np.abs(cols + 0.5 - 32) / 32) ** 1.4
    cornice = (rows >= arch) & (rows <= 15)
    offset = rows - arch
    profile = np.select([offset < 1.5, offset < 3, offset < 4, offset < 6, offset < 7], [0.95, 0.6, 0.18, 0.74, 0.22], 0.5)
    wood(canvas, cornice, profile - 0.2 * side(canvas, 0, 63) + sheen, 1202, FACADE_NORMAL, height)
    basket = ellipse(canvas, 32, 12, 5, 3) & (rows >= 12)
    flowers = ellipse(canvas, 28.5, 10.5, 1.9, 1.9) | ellipse(canvas, 32, 9.5, 2.1, 2.1) | ellipse(canvas, 35.5, 10.5, 1.9, 1.9)
    leaves = ellipse(canvas, 24.5, 12, 2.8, 1.2) | ellipse(canvas, 39.5, 12, 2.8, 1.2)
    motif = (basket | flowers | leaves) & (rows > arch + 6)
    wood(canvas, motif, 0.66 - 0.15 * side(canvas, 22, 42), 1203, FACADE_NORMAL, height)
    canvas.paint(basket & ((cols + rows) % 2 == 0) & (rows > 12), to_ramp(0.35, RAMPS["oak"]))   # la vannerie
    carve(canvas, motif, "oak", 0.98, 0.12)

    # les deux portes
    for left, right, seed in ((6, 30, 1210), (33, 57, 1220)):
        door = box(canvas, left, 18, right, 72)
        wood(canvas, door, 0.58 - 0.2 * side(canvas, left, right) + sheen, seed, FACADE_NORMAL, height, False)
        canvas.paint(box(canvas, left, 18, right, 18) | box(canvas, left, 18, left, 72), to_ramp(0.9, RAMPS["oak"]))
        canvas.paint(box(canvas, right, 18, right, 72) | box(canvas, left, 72, right, 72), to_ramp(0.15, RAMPS["oak"]))
        centre = (left + right + 1) / 2
        top_curve = 23 + 4 * ((cols + 0.5 - centre) / 9) ** 2
        upper = (np.abs(cols + 0.5 - centre) <= 9) & (rows >= top_curve) & (rows <= 45)
        lower = box(canvas, left + 3, 50, right - 3, 68) & ~((np.abs(cols + 0.5 - centre) > 8.5) & ((rows < 52) | (rows > 66)))
        for panel in (upper, lower):
            wood(canvas, panel, 0.44 - 0.18 * side(canvas, left, right) + sheen, seed + 1, FACADE_NORMAL, height, False)
            recess(canvas, panel, "oak", 0.85, 0.1)
        flower, flower_heart = rosette(canvas, centre, 32, 5.2)                            # en haut, une rose et ses feuilles
        sprigs = ellipse(canvas, centre - 3.5, 40, 2.6, 1.3) | ellipse(canvas, centre + 3.5, 40, 2.6, 1.3) | box(canvas, centre - 0.5, 37, centre + 0.5, 43)
        diamond = np.abs(cols + 0.5 - centre) / 6.5 + np.abs(rows + 0.5 - 59) / 7.5 < 1       # en bas, un losange plein à rosace
        carving = flower | sprigs | diamond
        wood(canvas, carving, 0.66 - 0.16 * side(canvas, left, right), seed + 2, FACADE_NORMAL, height)
        carve(canvas, carving, "oak", 0.98, 0.12)
        small, small_heart = rosette(canvas, centre, 59, 3.2, 4)
        canvas.paint(small, to_ramp(0.5, RAMPS["oak"]))
        carve(canvas, small, "oak", 0.15, 0.95)
        canvas.paint(flower_heart | small_heart, to_ramp(0.85, RAMPS["oak"]))
        carve(canvas, flower_heart, "oak", 1.0, 0.2)
        hinge_x = left - 2 if left < 32 else right + 1                                      # les fiches de laiton
        for hinge_y in (23, 64):
            canvas.paint(box(canvas, hinge_x, hinge_y, hinge_x + 1, hinge_y + 4), to_ramp(0.85 - 0.4 * (cols > hinge_x), RAMPS[BRASS]))
            dot(canvas, hinge_x, hinge_y - 1, RAMPS[BRASS][1])
    # l'entrée de serrure, longue et ajourée
    plate_mask = (np.abs(cols + 0.5 - 32) < 2.6 - 1.6 * np.clip(np.abs(rows + 0.5 - 44) - 9, 0, 3) / 3) & (np.abs(rows + 0.5 - 44) < 12)
    canvas.paint(plate_mask, to_ramp(0.92 - 0.5 * side(canvas, 29, 34) - 0.1 * (np.abs(rows - 44) > 6), RAMPS[BRASS]), normal=FACADE_NORMAL, height=height)
    canvas.paint(plate_mask & (np.abs(cols + 0.5 - 32) < 0.8) & (((rows - 34) % 4 == 0) & (np.abs(rows - 44) > 3)), to_ramp(0.1, RAMPS["oak"]))
    canvas.paint(box(canvas, 31, 42, 32, 46) & ~box(canvas, 31, 44, 31, 46), to_ramp(0.05, RAMPS["oak"]))    # le trou de la clé
    knob(canvas, 32, 51.5, 1.4, BRASS, height)

    # la traverse chantournée, le socle et les pieds en escargot
    plinth = box(canvas, 2, 73, 61, 75)
    wood(canvas, plinth, np.where(rows == 73, 0.9, 0.42) - 0.2 * side(canvas, 2, 61), 1230, FACADE_NORMAL, height)
    scallop = 80 - 2.5 * np.abs(np.sin(np.pi * (cols - 3) / 9.5))
    apron = (cols >= 3) & (cols <= 60) & (rows > 75) & (rows <= scallop)
    wood(canvas, apron, 0.5 - 0.2 * side(canvas, 3, 60), 1231, FACADE_NORMAL, height)
    shell = (np.hypot(cols + 0.5 - 32, rows + 0.5 - 79) < 4.5) & (rows <= 79) & (rows >= 75)
    wood(canvas, shell, 0.72, 1232, FACADE_NORMAL, height)
    canvas.paint(shell & (np.abs(np.arctan2(rows + 0.5 - 79, cols + 0.5 - 32) * 3 % 1) < 0.25), to_ramp(0.25, RAMPS["oak"]))
    for foot_x in (3, 54):
        leg = box(canvas, foot_x, 76, foot_x + 6, foot)
        wood(canvas, leg, 0.55 - 0.3 * side(canvas, foot_x, foot_x + 6), 1233 + foot_x, FACADE_NORMAL, height, False)
        curl = np.abs(np.hypot(cols + 0.5 - foot_x - 3.5, rows + 0.5 - (foot - 3)) - 2) < 0.7
        canvas.paint(curl & leg, to_ramp(0.9, RAMPS["oak"]))
    darken(canvas, box(canvas, 3, 14, 60, 15))
    finish(canvas, foot)
    outline(canvas, opaque(canvas))


def washstand(canvas):
    """La table de toilette en noyer, dessus de marbre veiné : la cuvette de faïence et son broc à fleurs bleues,
    le porte-savon et son savon rose, le miroir ovale qui bascule entre deux montants tournés, un tiroir, une
    serviette rayée de rouge pendue à la barre."""
    foot = foot_of(canvas)                                                                 # 62
    rows, cols = canvas.ys, canvas.xs
    height = standing(canvas, foot)
    walnut = ("wood", "oak")
    # le miroir et ses montants
    for post_x, seed in ((3, 1240), (27, 1241)):
        spindle(canvas, post_x + 1, 33, post_x + 1, 8, 2.6, seed, height, walnut, beads=3)
        knob(canvas, post_x + 1, 6.5, 1.6, "oak", height)
    frame = ellipse(canvas, 16, 18, 10, 12.5)
    wood(canvas, frame, 0.6 - 0.3 * side(canvas, 6, 26), 1242, FACADE_NORMAL, height, False, walnut, 0.5)
    glass = ellipse(canvas, 16, 18, 8, 10.5)
    reflection = 0.4 + 0.45 * (1 - (rows - 8) / 21) + 0.1 * (noise_2d(canvas, 4, 4, 1243) - 0.5)
    canvas.paint(glass, to_ramps(reflection, [RAMPS["glass"], RAMPS["chalk_cool"]], 0.4, steps=4, substeps=5), normal=FACADE_NORMAL, height=height)
    for streak in (0, 4):
        canvas.paint(glass & (np.abs(cols + rows * 0.7 - 24 - streak) < 0.8 - 0.3 * streak / 4), RAMPS["whitewash"][-1])
    canvas.paint(box(canvas, 4, 17, 6, 18) | box(canvas, 26, 17, 28, 18), to_ramp(0.8, RAMPS[BRASS]))             # les pivots
    # le dessus de marbre, son bord
    marble = box(canvas, 1, 33, 30, 39)
    veins = np.abs(fbm(canvas, 6, 3, 1244) - 0.5) < 0.035
    canvas.paint(marble, to_ramps(0.86 - 0.2 * side(canvas, 1, 30) - 0.2 * veins, [RAMPS["whitewash"], RAMPS["chalk_cool"]], 0.5 + 0.3 * veins, steps=4, substeps=5),
                 normal=UP, height=foot - 33)
    edge = box(canvas, 1, 40, 30, 41)
    canvas.paint(edge, to_ramp(np.where(rows == 40, 0.92, 0.55) - 0.25 * side(canvas, 1, 30), RAMPS["chalk_cool"]), normal=FACADE_NORMAL, height=height)
    # la cuvette, le broc dedans
    basin = ellipse(canvas, 12, 37, 9, 3.6)
    canvas.paint(basin, to_ramp(0.95 - 0.25 * side(canvas, 3, 21), RAMPS["whitewash"]), normal=UP, height=foot - 33)
    canvas.paint(basin & ~ellipse(canvas, 12, 37, 7.8, 2.8), to_ramp(0.6, RAMPS["shutter_blue"]))
    canvas.paint(ellipse(canvas, 12, 37.5, 7, 2.2), to_ramp(0.55 + 0.1 * (cols < 10), RAMPS["glass"]))
    jug, across = vessel(canvas, 12, 22, 37, lambda depth: 2.6 + 2.8 * np.sin(np.pi * np.clip(depth * 1.15, 0.12, 1)) ** 0.8, "whitewash", foot, 0.98, 0.4)
    spout = (np.abs(rows + 0.5 - 22.5 - 0.5 * (cols + 0.5 - 8)) < 1) & (cols >= 6) & (cols <= 9)
    canvas.paint(spout, to_ramp(0.9, RAMPS["whitewash"]), normal=FACADE_NORMAL, height=height)
    handle = (np.abs(np.hypot((cols + 0.5 - 16.5) / 2.6, (rows + 0.5 - 28.5) / 4.2) - 1) < 0.28) & (cols >= 16)
    canvas.paint(handle, to_ramp(0.62, RAMPS["whitewash"]), normal=FACADE_NORMAL, height=height)
    band = jug & (rows >= 29) & (rows <= 31)
    canvas.paint(band, to_ramp(0.62 - 0.3 * (across + 1) / 2, RAMPS["shutter_blue"]))
    canvas.paint(band & (rows == 30) & ((cols % 3) == 0), to_ramp(0.95, RAMPS["whitewash"]))   # les fleurettes
    canvas.paint(jug & (rows == 23), to_ramp(0.55, RAMPS["shutter_blue"]))
    # le porte-savon
    dish = ellipse(canvas, 25, 36.5, 3.6, 1.6)
    canvas.paint(dish, to_ramp(0.8 - 0.2 * side(canvas, 22, 28), RAMPS["whitewash"]), normal=UP, height=foot - 34)
    soap = ellipse(canvas, 24.8, 35.6, 2, 1.1)
    canvas.paint(soap, to_ramp(0.85 - 0.3 * side(canvas, 23, 27), RAMPS["thrift"]), normal=UP, height=foot - 33)
    # le meuble : un tiroir, l'étagère ouverte, la serviette, les pieds
    cabinet = box(canvas, 2, 42, 29, 55)
    wood(canvas, cabinet, 0.48 - 0.22 * side(canvas, 2, 29), 1245, FACADE_NORMAL, height, True, walnut, 0.5)
    drawer = box(canvas, 4, 43, 27, 47)
    wood(canvas, drawer, 0.6 - 0.2 * side(canvas, 4, 27), 1246, FACADE_NORMAL, height, True, walnut, 0.5)
    recess(canvas, drawer, "oak", 0.85, 0.12)
    for knob_x in (10, 21):
        knob(canvas, knob_x, 45, 1.2, BRASS, height, shine=False)
    shelf = box(canvas, 4, 49, 27, 54)
    canvas.paint(shelf, to_ramp(0.12 + 0.05 * side(canvas, 4, 27), RAMPS["wood"]))
    towels = box(canvas, 6, 51, 18, 54)
    cloth(canvas, towels, 0.75 - 0.1 * (rows - 51) - 0.25 * side(canvas, 6, 18), ("whitewash", "linen"), 0.4, FACADE_NORMAL, height, 1247)
    canvas.paint(towels & (rows == 52), to_ramp(0.5, RAMPS["shutter_blue"]))
    for leg_x in (2, 26):
        spindle(canvas, leg_x + 1.5, foot, leg_x + 1.5, 56, 3, 1248 + leg_x, height, walnut, beads=1)
    towel = box(canvas, 24, 41, 31, 57) & ~((cols == 31) & (rows > 54))
    cloth(canvas, towel, 0.82 - 0.25 * side(canvas, 24, 31) + folds(canvas, 24, 31, 3.5), ("whitewash", "linen"), 0.3, FACADE_NORMAL, height, 1249)
    canvas.paint(towel & ((rows == 49) | (rows == 51)), to_ramp(0.55 - 0.15 * side(canvas, 24, 31), RAMPS["shutter_red"]))
    canvas.paint(towel & (rows == 57) & (cols % 2 == 0), to_ramp(0.7, RAMPS["linen"]))
    canvas.paint(box(canvas, 23, 41, 31, 42), to_ramp(0.75, RAMPS[BRASS]))                 # la barre
    finish(canvas, foot)
    outline(canvas, opaque(canvas))


def pinwheel_window(canvas):
    """La fenêtre de l'enfant : le marais derrière la vitre (le ciel, les saules, l'eau d'un watergang, les roseaux),
    un lambrequin de dentelle, et sur l'appui, planté dans un pot, un moulinet aux quatre ailes rouge, jaune, bleue
    et verte ; à côté, un petit pot de géranium."""
    foot = canvas.height_px                                                                # 40
    rows, cols = canvas.ys, canvas.xs
    height = standing(canvas, foot + 20)
    frame = box(canvas, 2, 1, 29, 30)
    canvas.paint(frame, to_ramp(0.85 - 0.28 * side(canvas, 2, 29) + 0.04 * (noise_2d(canvas, 1, 3, 1260) - 0.5), RAMPS["whitewash"]), normal=FACADE_NORMAL, height=height)
    glass = box(canvas, 5, 4, 26, 28)
    sky = 0.45 + 0.5 * (rows - 4) / 12
    canvas.paint(glass, to_ramps(sky, [RAMPS["glass"], RAMPS["fall"]], 0.5, steps=4, substeps=5))
    cloud = (ellipse(canvas, 10, 9, 4, 1.6) | ellipse(canvas, 13, 8, 3, 1.8) | ellipse(canvas, 21, 12, 3.5, 1.3)) & glass
    canvas.paint(cloud, to_ramp(0.92 - 0.15 * (rows > 9), RAMPS["whitewash"]))
    willows = glass & (rows >= 15 - 2.5 * np.abs(np.sin(cols * 0.55)) - 1.5 * (noise_2d(canvas, 2, 2, 1261) > 0.6)) & (rows < 20)
    canvas.paint(willows, to_ramps(0.4 + 0.3 * noise_2d(canvas, 1, 1, 1262), [RAMPS["fen"], RAMPS["fen_cool"]], 0.5, steps=4, substeps=5))
    water = glass & (rows >= 20) & (rows < 23)
    canvas.paint(water, to_ramp(0.55 + 0.3 * ((cols + rows) % 5 == 0), RAMPS["fall"]))
    meadow = glass & (rows >= 23)
    canvas.paint(meadow, to_ramps(0.55 + 0.2 * noise_2d(canvas, 1, 1, 1263), [RAMPS["fen"], RAMPS["fen_warm"]], 0.6, steps=4, substeps=5))
    canvas.paint(meadow & (cols % 3 == 1) & (rows < 25) | water & (cols % 4 == 0) & (rows == 20), to_ramp(0.35, RAMPS["rush"]))
    canvas.paint(glass & (np.abs(cols - rows * 0.6 - 4) < 0.7) & (rows < 14), RAMPS["whitewash"][-1])               # le reflet
    mullion = glass & ((cols == 15) | (cols == 16) | (rows == 15))
    canvas.paint(mullion, to_ramp(0.82 - 0.25 * (cols == 16), RAMPS["whitewash"]))
    canvas.paint(glass & (rows == 16) & (cols != 15) & (cols != 16), to_ramp(0.5, RAMPS["whitewash"]))
    valance = box(canvas, 4, 3, 27, 6)
    cloth(canvas, valance, 0.9 - 0.1 * side(canvas, 4, 27), ("whitewash", "linen"), 0.3, FACADE_NORMAL, height, 1264)
    lace(canvas, 4, 27, 6, "whitewash", 0.95)
    canvas.paint(valance & (rows == 5) & (cols % 2 == 0), to_ramp(0.55, RAMPS["linen"]))
    sill = box(canvas, 0, 31, 31, 34)
    wood(canvas, sill, np.where(rows == 31, 0.88, 0.55 - 0.1 * (rows - 31)) - 0.2 * side(canvas, 0, 31), 1265, UP, 22)
    darken(canvas, box(canvas, 1, 35, 31, 35))
    # le petit géranium
    pot = box(canvas, 4, 26, 9, 30) & (np.abs(cols + 0.5 - 6.5) < 2.8 - 0.15 * (30 - rows))
    canvas.paint(pot, to_ramp(0.68 - 0.35 * side(canvas, 4, 9), RAMPS["roof_tile"]), normal=FACADE_NORMAL, height=height)
    leaves = ellipse(canvas, 6.5, 24.5, 3.6, 2.2)
    canvas.paint(leaves, to_ramp(0.45 + 0.3 * (noise_2d(canvas, 1, 1, 1266) > 0.5) - 0.15 * side(canvas, 3, 10), RAMPS["leaf"]), normal=UP, height=26)
    for bloom_x, bloom_y in ((5, 22), (8, 21), (7, 23)):
        canvas.paint(box(canvas, bloom_x, bloom_y, bloom_x + 1, bloom_y + 1), to_ramp(0.7, RAMPS["geranium"]))
        dot(canvas, bloom_x, bloom_y, RAMPS["geranium"][-1])
    # le moulinet, planté dans son pot
    pot = box(canvas, 18, 27, 24, 30)
    canvas.paint(pot, to_ramp(0.7 - 0.35 * side(canvas, 18, 24), RAMPS["boat_blue"]), normal=FACADE_NORMAL, height=height)
    canvas.paint(box(canvas, 18, 27, 24, 27), to_ramp(0.9, RAMPS["boat_blue"]))
    stick = box(canvas, 21, 13, 21, 27)
    wood(canvas, stick, 0.7, 1267, FACADE_NORMAL, height, False)
    centre_x, centre_y, reach = 21.5, 12.5, 7.5
    for index, name in enumerate(("shutter_red", "buttercup", "boat_blue", "fern")):     # quatre ailes pliées vers le centre
        angle = np.radians(-75 + 90 * index)
        tip = (centre_x + reach * np.cos(angle), centre_y + reach * np.sin(angle))
        back = (centre_x + 0.7 * reach * np.cos(angle - np.radians(80)), centre_y + 0.7 * reach * np.sin(angle - np.radians(80)))
        wing = triangle(canvas, (centre_x, centre_y), tip, back)
        fold_along, fold_offset = segment(canvas, centre_x, centre_y, *tip)
        lit = fold_offset < 0
        canvas.paint(wing, to_ramp(np.where(lit, 0.85, 0.45) - 0.08 * index, RAMPS[name]), normal=FACADE_NORMAL, height=height)
    knob(canvas, 21.5, 12.5, 1.4, BRASS, height)
    finish(canvas, foot, warmth=0.05, coolness=0.06)
    outline(canvas, opaque(canvas))


# ---------------------------------------------------------------- la cuisine


def kitchen_range(canvas):
    """La cuisinière de fonte : le corps bleu nuit à filets de nickel, la porte du foyer où le feu rougeoie entre
    les barreaux (la lampe), le cendrier, la porte du four émaillée bleue et son thermomètre, la barre de laiton où
    sèche un torchon à carreaux ; sur la plaque, la bouilloire de cuivre qui fume et la casserole à long manche ;
    derrière, la crédence de faïence, la louche, l'écumoire et la petite casserole pendues, le tuyau qui monte dans
    la hotte blanchie, son lambrequin rouge et la tablette où attendent le moulin à café et la boîte à sucre."""
    foot = foot_of(canvas)                                                                 # 78
    rows, cols = canvas.ys, canvas.xs
    height = standing(canvas, foot)
    # la hotte, sa tablette, son lambrequin
    hood = (rows <= 12) & (np.abs(cols + 0.5 - 32) < 22 + 0.5 * rows)
    canvas.paint(hood, to_ramps(0.7 - 0.2 * side(canvas, 8, 56) + 0.06 * (noise_2d(canvas, 3, 3, 1300) - 0.5) - 0.2 * np.clip((rows - 6) / 6, 0, 1) * (np.abs(cols - 52) < 6),
                                [RAMPS["whitewash"], RAMPS["chalk_warm"]], 0.4, steps=4, substeps=5), normal=FACADE_NORMAL, height=height)
    mantel = box(canvas, 2, 12, 61, 15)
    wood(canvas, mantel, np.where(rows == 12, 0.9, 0.5) - 0.2 * side(canvas, 2, 61), 1301, UP, foot - 12)
    valance = box(canvas, 2, 16, 61, 18) | ((rows == 19) & ((cols % 4) < 2) & (cols >= 2) & (cols <= 61))
    canvas.paint(valance, to_ramp(0.62 - 0.22 * side(canvas, 2, 61) - 0.1 * (rows > 17), RAMPS["shutter_red"]), normal=FACADE_NORMAL, height=height)
    canvas.paint(valance & (rows == 17) & (cols % 2 == 0), to_ramp(0.95, RAMPS["whitewash"]))
    grinder = box(canvas, 8, 6, 14, 11)
    wood(canvas, grinder, 0.66 - 0.3 * side(canvas, 8, 14), 1302, FACADE_NORMAL, height)
    canvas.paint(box(canvas, 9, 4, 13, 5), to_ramp(0.8 - 0.4 * side(canvas, 9, 13), RAMPS[BRASS]))
    canvas.paint(box(canvas, 11, 1, 11, 3) | box(canvas, 11, 1, 15, 1), to_ramp(0.4, RAMPS["iron"]))
    knob(canvas, 15.5, 1.5, 1.2, "oak", height, shine=False)
    sugar, across = vessel(canvas, 46, 5, 11, lambda depth: 3.2 + 0 * depth, "shutter_red", foot, 0.78, 0.45)
    canvas.paint(sugar & (rows >= 7) & (rows <= 9), to_ramp(0.92 - 0.3 * (across + 1) / 2, RAMPS["whitewash"]))
    canvas.paint(box(canvas, 43, 4, 49, 4), to_ramp(0.7, RAMPS["shutter_red"]))
    # la crédence de faïence
    splash = box(canvas, 3, 20, 60, 40)
    cell_x, cell_y = (cols - 3) % 7, (rows - 20) % 7
    tile = 0.86 - 0.2 * side(canvas, 3, 60) - 0.12 * (cell_x / 6) * (cell_y / 6) + 0.05 * (noise_2d(canvas, 1, 1, 1303) - 0.5)
    canvas.paint(splash, to_ramps(tile, [RAMPS["whitewash"], RAMPS["chalk_cool"]], 0.4, steps=4, substeps=5), normal=FACADE_NORMAL, height=height)
    motif = splash & (np.abs(cell_x - 3) + np.abs(cell_y - 3) < 2.2) & ((np.abs(cell_x - 3) + np.abs(cell_y - 3)) % 2 < 1)
    canvas.paint(motif, to_ramp(0.55 - 0.15 * side(canvas, 3, 60), RAMPS["shutter_blue"]))
    canvas.paint(splash & ((cell_x == 6) | (cell_y == 6)), to_ramp(0.5, RAMPS["chalk_cool"]))
    darken(canvas, box(canvas, 3, 20, 60, 21))
    # les ustensiles pendus à la tringle
    canvas.paint(box(canvas, 5, 22, 41, 22), to_ramp(0.85 - 0.4 * side(canvas, 5, 41), RAMPS[BRASS]))
    copper = ("shell_orange", "starfish")
    ladle = box(canvas, 9, 23, 9, 31) | ellipse(canvas, 9.5, 33, 2.6, 2)
    canvas.paint(ladle, to_ramps(0.75 - 0.3 * side(canvas, 7, 12), [RAMPS[name] for name in copper], 0.3, steps=4, substeps=5), normal=FACADE_NORMAL, height=height)
    skimmer = box(canvas, 16, 23, 16, 29) | ellipse(canvas, 16.5, 32, 3.2, 3)
    canvas.paint(skimmer, to_ramp(0.8 - 0.4 * side(canvas, 13, 20), RAMPS["chalk_cool"]), normal=FACADE_NORMAL, height=height)
    canvas.paint(ellipse(canvas, 16.5, 32, 2.4, 2.2) & ((cols + rows) % 2 == 0), to_ramp(0.35, RAMPS["chalk_cool"]))
    pan_handle = box(canvas, 28, 23, 29, 28)
    canvas.paint(pan_handle, to_ramp(0.5, RAMPS["iron"]))
    pan = ellipse(canvas, 28.5, 33, 5, 4.4)
    canvas.paint(pan, to_ramps(0.75 - 0.45 * side(canvas, 23, 34) + 0.1 * (rows < 31), [RAMPS[name] for name in copper], 0.4, steps=4, substeps=5), normal=FACADE_NORMAL, height=height)
    canvas.paint(pan & ellipse(canvas, 26.5, 31.5, 1.3, 1.6), RAMPS["shell_orange"][-1])
    whisk = (np.abs(np.abs(cols + 0.5 - 36.5) - 1.6 * np.clip((rows - 25) / 8, 0, 1) * np.abs(np.sin((rows - 25) / 3))) < 0.6) & (rows >= 23) & (rows <= 33)
    canvas.paint(whisk, to_ramp(0.75, RAMPS["chalk_cool"]))
    for hook_x in (9, 16, 28, 36):
        dot(canvas, hook_x, 22, RAMPS["iron"][2])
    # le tuyau qui monte dans la hotte
    pipe = box(canvas, 50, 15, 55, 40)
    canvas.paint(pipe, to_ramp(0.62 - 0.45 * side(canvas, 50, 55) + 0.1 * (rows % 9 == 0), RAMPS["navy_wool"]), normal=FACADE_NORMAL, height=height)
    canvas.paint(box(canvas, 49, 27, 56, 28), to_ramp(0.75 - 0.4 * side(canvas, 49, 56), RAMPS["chalk_cool"]))
    knob(canvas, 57.5, 27.5, 1.3, BRASS, height, shine=False)

    # la plaque de cuisson, vue d'en haut : deux foyers à rondelles
    top = box(canvas, 2, 40, 61, 47)
    canvas.paint(top, to_ramps(0.42 - 0.18 * side(canvas, 2, 61) + 0.06 * (noise_2d(canvas, 2, 1, 1304) - 0.5), [RAMPS["navy_wool"], RAMPS["rubber"]], 0.4, steps=4, substeps=5),
                 normal=UP, height=foot - 40)
    for ring_x in (16, 37):                                                                # les deux foyers et leurs rondelles
        disc = ellipse(canvas, ring_x, 44, 8, 3.2)
        reach = np.hypot((cols + 0.5 - ring_x) / 8, (rows + 0.5 - 44) / 3.2)
        canvas.paint(disc, to_ramp(0.62 - 0.25 * side(canvas, ring_x - 8, ring_x + 8) - 0.25 * (np.abs(reach - 0.6) < 0.12), RAMPS["navy_wool"]), normal=UP, height=foot - 40)
    canvas.paint(box(canvas, 2, 40, 61, 40), to_ramp(0.75, RAMPS["chalk_cool"]))
    # la bouilloire de cuivre et sa vapeur
    kettle, across = vessel(canvas, 16, 32, 44, lambda depth: 3 + 4.4 * np.sin(np.pi * np.clip(0.35 + depth * 0.65, 0, 1)) ** 0.6, "shell_orange", foot, 0.85, 0.55)
    spout_along, spout_offset = segment(canvas, 10.5, 40, 5.5, 34)
    spout = (spout_along >= 0) & (spout_along <= 1) & (np.abs(spout_offset) < 1.4 - 0.5 * spout_along)
    canvas.paint(spout, to_ramp(0.78 - 0.3 * (spout_offset > 0), RAMPS["shell_orange"]), normal=FACADE_NORMAL, height=height)
    dot(canvas, 5, 33, RAMPS["shell_orange"][1])
    bail = (np.abs(np.hypot((cols + 0.5 - 16) / 5.5, (rows + 0.5 - 33) / 5) - 1) < 0.13) & (rows < 33)
    canvas.paint(bail, to_ramp(0.55 - 0.25 * side(canvas, 10, 22), RAMPS["iron"]))
    knob(canvas, 16, 31, 1.4, "wood", height, shine=False)
    steam = ((np.abs(cols + 0.5 - (5 + 1.6 * np.sin(rows / 2.2))) < 0.7) & (rows >= 21) & (rows <= 31)) | ((np.abs(cols + 0.5 - (8 + 1.2 * np.sin(rows / 2 + 1))) < 0.6) & (rows >= 23) & (rows <= 29))
    canvas.paint(steam & ((rows % 3) != 0), to_ramp(0.8 + 0.15 * (rows > 27), RAMPS["chalk_cool"]))
    # la casserole à long manche
    pot, across = vessel(canvas, 36.5, 36, 44, lambda depth: 6.5 + 0 * depth, "starfish", foot, 0.86, 0.55)
    rim = ellipse(canvas, 36.5, 36, 6.5, 1.6)
    canvas.paint(rim, to_ramp(0.95 - 0.4 * side(canvas, 30, 43), RAMPS["shell_orange"]), normal=UP, height=foot - 34)
    canvas.paint(ellipse(canvas, 36.5, 36.2, 5.2, 1), to_ramp(0.35, RAMPS["sand"]))
    handle = (np.abs(rows + 0.5 - (38.5 - 0.18 * (cols - 43))) < 0.9) & (cols >= 43) & (cols <= 58)
    canvas.paint(handle, to_ramp(0.55 - 0.2 * side(canvas, 43, 58), RAMPS["iron"]), normal=FACADE_NORMAL, height=height)

    # le corps de fonte, ses portes, la barre de laiton
    body = box(canvas, 2, 48, 61, 73)
    canvas.paint(body, to_ramps(0.4 - 0.2 * side(canvas, 2, 61) + 0.05 * (noise_2d(canvas, 1, 2, 1305) - 0.5), [RAMPS["navy_wool"], RAMPS["rubber"]], 0.4, steps=4, substeps=5),
                 normal=FACADE_NORMAL, height=height)
    rail = box(canvas, 1, 48, 62, 49)
    canvas.paint(rail, to_ramp(np.where(rows == 48, 0.95, 0.55) - 0.35 * side(canvas, 1, 62), RAMPS[BRASS]), normal=FACADE_NORMAL, height=height)
    firebox = box(canvas, 5, 52, 21, 64)
    canvas.paint(firebox, to_ramp(0.82 - 0.4 * side(canvas, 5, 21), RAMPS["chalk_cool"]), normal=FACADE_NORMAL, height=height)
    grate = box(canvas, 7, 54, 19, 62)
    canvas.paint(grate, to_ramp(0.1, RAMPS["cave_dark"]))
    fire = glow(canvas, 13, 59.5, 7, 0.95) & grate
    slots = grate & ((rows - 54) % 3 == 2)
    canvas.paint(slots, to_ramp(0.35 - 0.15 * side(canvas, 7, 19), RAMPS["navy_wool"]))
    ash = box(canvas, 5, 66, 21, 71)
    canvas.paint(ash, to_ramp(0.55 - 0.3 * side(canvas, 5, 21), RAMPS["navy_wool"]), normal=FACADE_NORMAL, height=height)
    recess(canvas, ash, "chalk_cool", 0.8, 0.2)
    knob(canvas, 13, 68.5, 1.3, BRASS, height, shine=False)
    oven = box(canvas, 25, 52, 58, 71)
    canvas.paint(oven, to_ramp(0.85 - 0.35 * side(canvas, 25, 58), RAMPS["chalk_cool"]), normal=FACADE_NORMAL, height=height)
    enamel = box(canvas, 27, 54, 56, 69)
    canvas.paint(enamel, to_ramps(0.62 - 0.25 * side(canvas, 27, 56) + 0.05 * (noise_2d(canvas, 2, 2, 1306) - 0.5), [RAMPS["boat_blue"], RAMPS["shutter_blue"]], 0.5, steps=4, substeps=5))
    canvas.paint(enamel & (np.abs(cols - rows * 0.4 - 12) < 0.6), RAMPS["boat_blue"][-1])
    canvas.paint(box(canvas, 31, 55, 52, 56), to_ramp(0.92 - 0.4 * side(canvas, 31, 52), RAMPS[BRASS]))
    dial = ellipse(canvas, 41.5, 63, 3.6, 3.6)
    canvas.paint(dial, to_ramp(0.95 - 0.2 * side(canvas, 38, 45), RAMPS["whitewash"]))
    canvas.paint(dial & ~ellipse(canvas, 41.5, 63, 2.8, 2.8), to_ramp(0.8, RAMPS[BRASS]))
    canvas.paint(box(canvas, 41, 61, 41, 63) | box(canvas, 42, 63, 43, 63), to_ramp(0.6, RAMPS["shutter_red"]))
    # le torchon à carreaux sur la barre
    towel = box(canvas, 45, 49, 53, 62) & ~((cols == 53) & (rows > 59))
    gingham(canvas, towel, 0.86 - 0.2 * side(canvas, 45, 53) + folds(canvas, 45, 53, 3), "shutter_red", 2, FACADE_NORMAL, height)
    canvas.paint(towel & (rows == 49), to_ramp(0.95, RAMPS["whitewash"]))
    for foot_x in (3, 56):
        leg = box(canvas, foot_x, 74, foot_x + 4, foot) & ~((cols == foot_x + 4) & (rows > foot - 2))
        canvas.paint(leg, to_ramp(0.45 - 0.25 * side(canvas, foot_x, foot_x + 4), RAMPS["navy_wool"]), normal=FACADE_NORMAL, height=height)
    canvas.paint(box(canvas, 2, 73, 61, 73), to_ramp(0.65, RAMPS["chalk_cool"]))
    finish(canvas, foot, warmth=0.06)
    outline(canvas, opaque(canvas) & ~steam)


def stone_sink(canvas):
    """L'évier de grès sur ses deux piliers de brique : la cuve où l'eau luit, l'égouttoir rainuré où sèchent trois
    assiettes dans leur râtelier, la pompe à bras de fonte verte dont le bec laisse tomber un filet d'eau, et sous
    l'évier le rideau de vichy rouge froncé sur sa tringle."""
    foot = foot_of(canvas)                                                                 # 62
    rows, cols = canvas.ys, canvas.xs
    height = standing(canvas, foot)
    # les piliers de brique et le rideau
    for left in (3, 53):
        pier = box(canvas, left, 50, left + 7, foot)
        course = ((rows - 50) // 3).astype(int)
        mortar = ((rows - 50) % 3 == 2) | ((cols - left + 2 * (course % 2)) % 5 == 4)
        canvas.paint(pier, to_ramp(0.55 - 0.25 * side(canvas, left, left + 7) - 0.28 * mortar + 0.08 * (noise_2d(canvas, 1, 1, 1310 + left) - 0.5), RAMPS["brick"]),
                     normal=FACADE_NORMAL, height=height)
    curtain = box(canvas, 11, 50, 52, foot)
    gingham(canvas, curtain, 0.84 + folds(canvas, 11, 52, 4) - 0.15 * side(canvas, 11, 52), "shutter_red", 2, FACADE_NORMAL, height)
    canvas.paint(box(canvas, 11, 50, 52, 50) & (cols % 2 == 0), to_ramp(0.4, RAMPS["shutter_red"]))   # les fronces
    # la dalle de grès : le dessus, la cuve, l'égouttoir, le bord
    slab = box(canvas, 1, 30, 62, 44)
    grain = 0.06 * (noise_2d(canvas, 1, 1, 1311) - 0.5) + 0.05 * (fbm(canvas, 6, 6, 1312) - 0.5)
    canvas.paint(slab, to_ramps(0.74 - 0.2 * side(canvas, 1, 62) + grain, [RAMPS["sandstone"], RAMPS["sandstone_rust"]], 0.3, steps=4, substeps=5), normal=UP, height=foot - 30)
    basin = box(canvas, 9, 32, 41, 42)
    inner_wall = basin & (rows <= 34)
    canvas.paint(basin, to_ramps(0.42 - 0.12 * side(canvas, 9, 41) + grain, [RAMPS["sandstone"], RAMPS["sandstone_blue"]], 0.5, steps=4, substeps=5), normal=UP, height=foot - 42)
    canvas.paint(inner_wall, to_ramps(0.3 + grain, [RAMPS["sandstone"], RAMPS["sandstone_blue"]], 0.6, steps=4, substeps=5), normal=FACADE_NORMAL, height=height)
    water = box(canvas, 10, 37, 40, 41)
    canvas.paint(water, to_ramps(0.45 + 0.2 * noise_2d(canvas, 5, 1, 1313), [RAMPS["glass"], RAMPS["fall"]], 0.5, steps=4, substeps=5))
    canvas.paint(water & (np.sin(cols * 0.9 + rows * 2.1) > 0.92), RAMPS["fall"][-1])
    canvas.paint(box(canvas, 9, 32, 41, 32) | box(canvas, 9, 32, 9, 42), to_ramp(0.2, RAMPS["sandstone"]))
    canvas.paint(box(canvas, 41, 33, 41, 42) | box(canvas, 9, 43, 41, 43), to_ramp(0.95, RAMPS["sandstone"]))
    drainboard = box(canvas, 44, 32, 60, 42)
    canvas.paint(drainboard & ((cols - rows) % 4 == 0), to_ramp(0.5, RAMPS["sandstone"]))
    lip = box(canvas, 1, 45, 62, 49)
    canvas.paint(lip, to_ramps(np.where(rows == 45, 0.95, 0.6 - 0.06 * (rows - 45)) - 0.25 * side(canvas, 1, 62) + grain, [RAMPS["sandstone"], RAMPS["sandstone_rust"]], 0.35,
                               steps=4, substeps=5), normal=FACADE_NORMAL, height=height)
    canvas.paint(lip & (rows > 45) & ((cols * 7 + rows * 3) % 11 == 0), to_ramp(0.4, RAMPS["sandstone"]))       # les coups de ciseau
    # le râtelier et ses assiettes, un bol retourné
    for plate_x, rim in ((48, "shutter_blue"), (53, "shutter_red"), (58, "shutter_blue")):
        plate(canvas, plate_x, 31, 5, rim, foot)
    rack = box(canvas, 44, 33, 61, 35)
    wood(canvas, rack, 0.62 - 0.25 * side(canvas, 44, 61), 1314, FACADE_NORMAL, height)
    canvas.paint(rack & (cols % 5 == 0), to_ramp(0.3, RAMPS["oak"]))
    bowl = ellipse(canvas, 30, 38, 5, 3.4) & (rows <= 39)
    canvas.paint(bowl, to_ramp(0.92 - 0.35 * side(canvas, 25, 35), RAMPS["whitewash"]), normal=UP, height=foot - 36)
    canvas.paint(bowl & (rows == 38), to_ramp(0.55, RAMPS["shutter_blue"]))
    brush = box(canvas, 13, 35, 19, 37)
    wood(canvas, brush, 0.7, 1315, UP, foot - 35)
    canvas.paint(box(canvas, 13, 38, 19, 38) & (cols % 2 == 0), to_ramp(0.75, RAMPS["straw"]))
    # la pompe à bras
    pump_body = box(canvas, 4, 9, 10, 36)
    canvas.paint(pump_body, to_ramps(0.66 - 0.45 * side(canvas, 4, 10) + 0.04 * (noise_2d(canvas, 1, 2, 1316) - 0.5), [RAMPS["shutter_green"], RAMPS["boat_green"]], 0.4,
                                     steps=4, substeps=5), normal=FACADE_NORMAL, height=height)
    for band_y in (9, 20, 33):
        canvas.paint(box(canvas, 3, band_y, 11, band_y + 1), to_ramp(0.75 - 0.45 * side(canvas, 3, 11), RAMPS["shutter_green"]))
    cap = ellipse(canvas, 7, 8, 4, 2.2)
    canvas.paint(cap, to_ramp(0.85 - 0.4 * side(canvas, 3, 11), RAMPS["shutter_green"]), normal=UP, height=foot - 8)
    spout = box(canvas, 10, 15, 18, 17) | box(canvas, 16, 17, 18, 20)
    canvas.paint(spout, to_ramp(0.7 - 0.3 * (rows > 16), RAMPS["shutter_green"]), normal=FACADE_NORMAL, height=height)
    stream = box(canvas, 17, 21, 17, 36) & (((rows // 2) % 3) != 2)
    canvas.paint(stream, to_ramp(0.9, RAMPS["fall"]))
    splash = ellipse(canvas, 17.5, 38, 2.5, 0.8)
    canvas.paint(splash, to_ramp(0.95, RAMPS["fall"]))
    lever_along, lever_offset = segment(canvas, 7, 6, 26, 1)
    lever = (lever_along >= 0) & (lever_along <= 1) & (np.abs(lever_offset) < 1)
    canvas.paint(lever, to_ramp(0.62 - 0.2 * (lever_offset > 0), RAMPS["shutter_green"]), normal=FACADE_NORMAL, height=height)
    knob(canvas, 26.5, 1.8, 1.6, "oak", height)
    dot(canvas, 7, 6, RAMPS[BRASS][2])
    finish(canvas, foot)
    outline(canvas, opaque(canvas))


def kitchen_table(canvas):
    """La table de cuisine de bois blond récuré : la miche de campagne fendue et farinée, une tranche coupée et son
    couteau, le bol de faïence où fume le café au lait, la cruche de grès gris à décor bleu, le fromage sur sa
    planche ; derrière, deux chaises à barreaux et à pommeaux."""
    foot = foot_of(canvas)                                                                 # 54
    rows, cols = canvas.ys, canvas.xs
    height = standing(canvas, foot)
    scrubbed = ("oak", "sand")
    for chair_x, seed in ((12, 1320), (66, 1321)):                                         # les chaises du fond
        for post_x in (chair_x, chair_x + 15):
            post = box(canvas, post_x, 4, post_x + 1, 22)
            wood(canvas, post, 0.62 - 0.25 * (post_x > chair_x), seed + post_x, FACADE_NORMAL, height, False)
            knob(canvas, post_x + 1, 3, 1.5, "oak", height)
        for slat_y in (7, 12, 17):
            slat = (cols > chair_x + 1) & (cols < chair_x + 15) & (np.abs(rows + 0.5 - slat_y - 0.8 * ((cols + 0.5 - chair_x - 8) / 7) ** 2) < 1.2)
            wood(canvas, slat, 0.7 - 0.25 * side(canvas, chair_x, chair_x + 15), seed + slat_y, FACADE_NORMAL, height)
    # le plateau, ses planches
    top = box(canvas, 2, 21, 93, 35)
    wood(canvas, top, 0.76 - 0.14 * side(canvas, 2, 93) - 0.12 * ((rows == 26) | (rows == 31)), 1322, UP, foot - 21, True, scrubbed, 0.45)
    canvas.paint(box(canvas, 2, 21, 93, 21), to_ramp(0.95, RAMPS["sand"]))
    canvas.paint(top & (((cols * 5 + rows * 13) % 47) == 0), to_ramp(0.45, RAMPS["oak"]))   # les marques de couteau
    edge = box(canvas, 2, 36, 93, 42)
    wood(canvas, edge, 0.45 - 0.15 * side(canvas, 2, 93), 1323, FACADE_NORMAL, height, True, scrubbed, 0.45)
    canvas.paint(box(canvas, 2, 36, 93, 36), to_ramp(0.85, RAMPS["sand"]))
    drawer = box(canvas, 38, 38, 57, 41)
    recess(canvas, drawer, "oak", 0.85, 0.15)
    knob(canvas, 47.5, 39.5, 1.2, "oak", height, shine=False)
    for leg_x in (5, 88):
        spindle(canvas, leg_x + 1.5, foot, leg_x + 1.5, 43, 4.4, 1324 + leg_x, height, scrubbed, beads=2)
    stretcher = box(canvas, 8, 49, 87, 50)
    wood(canvas, stretcher, 0.4, 1326, FACADE_NORMAL, height, True, scrubbed, 0.45)
    # la miche, la tranche, le couteau
    bread_normal, bread_lit = dome(canvas, 17, 27.5, 9.5, 6)
    bread = ellipse(canvas, 17, 27.5, 9.5, 6)
    crust = 0.25 + 0.7 * bread_lit + 0.05 * (noise_2d(canvas, 1, 1, 1327) - 0.5)
    canvas.paint(bread, to_ramps(crust, [RAMPS["ochre"], RAMPS["buttercup"]], 0.25 + 0.3 * bread_lit, steps=4, substeps=5), normal=bread_normal, height=foot - 20)
    for offset in (-4, 0, 4):
        slash = bread & (np.abs(cols + 0.5 - 17 - offset - 0.6 * (rows + 0.5 - 27.5)) < 0.8) & (np.abs(rows + 0.5 - 27.5) < 3.5)
        canvas.paint(slash, to_ramp(0.85, RAMPS["straw"]))
    canvas.paint(bread & (noise_2d(canvas, 1, 1, 1328) > 0.8) & (bread_lit > 0.5), to_ramp(0.95, RAMPS["whitewash"]))   # la farine
    slice_mask = ellipse(canvas, 31, 31, 4, 3)
    canvas.paint(slice_mask, to_ramp(0.55, RAMPS["ochre"]), normal=UP, height=foot - 22)
    canvas.paint(ellipse(canvas, 31, 30.8, 3, 2.1), to_ramp(0.9 - 0.2 * side(canvas, 28, 34), RAMPS["straw"]))
    canvas.paint((np.abs(rows + 0.5 - (25.5 - 0.15 * (cols - 30))) < 0.8) & (cols >= 30) & (cols <= 39), to_ramp(0.85 - 0.3 * side(canvas, 30, 39), RAMPS["chalk_cool"]))
    canvas.paint((np.abs(rows + 0.5 - (24 - 0.15 * (cols - 40))) < 1) & (cols >= 40) & (cols <= 45), to_ramp(0.45, RAMPS["wood"]))
    # le bol de café au lait
    bowl, across = vessel(canvas, 51, 26, 32, lambda depth: 6 - 1.8 * depth ** 2, "whitewash", foot, 0.98, 0.4)
    canvas.paint(bowl & (rows == 29), to_ramp(0.6 - 0.2 * (across + 1) / 2, RAMPS["shutter_blue"]))
    rim = ellipse(canvas, 51, 26, 6, 1.8)
    canvas.paint(rim, to_ramp(0.95, RAMPS["whitewash"]), normal=UP, height=foot - 24)
    canvas.paint(ellipse(canvas, 51, 26.2, 4.8, 1.1), to_ramp(0.62 - 0.15 * side(canvas, 46, 56), RAMPS["earth"]))
    canvas.paint(box(canvas, 49, 26, 50, 26), to_ramp(0.95, RAMPS["sand"]))
    steam = ((np.abs(cols + 0.5 - (51 + 1.5 * np.sin(rows / 1.8))) < 0.6) & (rows >= 18) & (rows <= 23)) & (rows % 3 != 0)
    canvas.paint(steam, to_ramp(0.98, RAMPS["whitewash"]))
    # la cruche de grès
    jug, across = vessel(canvas, 66, 12, 31, lambda depth: 2.6 + 3.6 * np.sin(np.pi * np.clip(0.15 + depth * 0.9, 0, 1)) ** 0.7, "sandstone", foot, 0.92, 0.5)
    canvas.paint(jug & (rows >= 20) & (rows <= 26) & ((np.abs(across * 4 + (rows - 23) * 0.6) % 2) < 0.8), to_ramp(0.55 - 0.2 * (across + 1) / 2, RAMPS["shutter_blue"]))
    canvas.paint(jug & ((rows == 18) | (rows == 28)), to_ramp(0.5, RAMPS["shutter_blue"]))
    beak = (np.abs(rows + 0.5 - (12.5 - 0.6 * (63 - cols))) < 0.9) & (cols >= 61) & (cols <= 64)
    canvas.paint(beak, to_ramp(0.85, RAMPS["sandstone"]), normal=FACADE_NORMAL, height=height)
    handle = (np.abs(np.hypot((cols + 0.5 - 71) / 2.6, (rows + 0.5 - 19) / 5) - 1) < 0.25) & (cols >= 71)
    canvas.paint(handle, to_ramp(0.55, RAMPS["sandstone"]), normal=FACADE_NORMAL, height=height)
    # le fromage sur sa planche
    board = ellipse(canvas, 83, 30, 8, 3.4)
    wood(canvas, board, 0.62 - 0.25 * side(canvas, 75, 91), 1329, UP, foot - 28)
    canvas.paint(box(canvas, 82, 33, 84, 34), to_ramp(0.35, RAMPS["oak"]))
    wedge = (rows >= 25) & (rows <= 30) & (cols >= 79) & (cols <= 88) & (cols - 79 <= (rows - 25) * 2 + 1)
    canvas.paint(wedge, to_ramp(0.85 - 0.2 * (rows > 27), RAMPS["buttercup"]), normal=UP, height=foot - 26)
    canvas.paint(wedge & (rows >= 28), to_ramp(0.6, RAMPS["buttercup"]))
    canvas.paint(wedge & (((cols * 3 + rows * 7) % 9) == 0), to_ramp(0.45, RAMPS["buttercup"]))    # les trous
    canvas.paint(wedge & (cols - 79 >= (rows - 25) * 2), to_ramp(0.55, RAMPS["ochre"]))           # la croûte
    finish(canvas, foot)
    outline(canvas, opaque(canvas) & ~steam)


PIECES = [
    Piece("wardrobe", 2, 2.75, 0, 2.69, False, wardrobe),
    Piece("washstand", 1, 2, 0, 1.94, False, washstand),
    wall_hung("pinwheel_window", 1, 1.25, 0.6, pinwheel_window),
    Piece("kitchen_range", 2, 2.5, 0, 2.44, False, kitchen_range, lamp=(0.41, -0.58)),
    Piece("stone_sink", 2, 2, 0, 1.94, False, stone_sink),
    Piece("kitchen_table", 3, 1.75, 0, 1.69, False, kitchen_table),
]
