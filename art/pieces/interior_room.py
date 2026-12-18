"""Les sols et les murs des intérieurs (lot 4, D15), réutilisables par toutes les maisons du chapitre 1 : le
parquet de chêne, les carreaux de terre cuite, les dalles de pierre, leurs paillassons ; le mur blanchi à la chaux
sur lambris, le mur de faïence, le mur de briques, le mur de pierre ; les fenêtres, étagères, cartes et tableaux
qu'on accroche au mur. Le catalogue src/tilesets/house_interior.js dit lesquels vont ensemble.

Un sol est un carreau d'une case qui se raccorde à lui-même et à ses variantes : une lame ou une dalle qui passe
d'un carreau à l'autre garde le ton de sa rangée, commun à toutes les variantes ; seules celles qui restent dans
le carreau prennent un ton à elles. Un mur est la face du fond d'une pièce : une case de large, une case et demie
de haut (le moteur la pose de -0,5 à 1 sur la première rangée, src/rendu/pose.js) ; il se raccorde de côté.
"""
import numpy as np
from kit.canvas import fbm, noise_2d, outline, to_ramp, to_ramps
from kit.charter import CELL, RAMPS
from kit.finish import finish
from kit.furniture import jar, plate, standing, wood
from kit.house_parts import FACADE_NORMAL, UP, box, dot
from pieces import Piece

PLANK = 8                                  # la largeur d'une lame de parquet, d'un carreau, d'une brique
ROW_TONES = (0.0, 0.07, -0.05, 0.03)       # le ton de chaque rangée, commun à toutes les variantes d'un sol
WALL_H = 1.5                               # la hauteur d'un mur, en cases
WALL_FOOT = 0.94                           # le pied d'un meuble posé sur la rangée du mur (src/rendu/pose.js)


def segments(rng, row_height, joints_per_row):
    """Pour chaque rangée, les points où une lame (une dalle) s'arrête dans le carreau, et le ton de ce qui est
    entre deux arrêts ; ce qui touche les bords garde le ton de la rangée (ROW_TONES)."""
    tone = np.zeros((CELL, CELL))
    joint = np.zeros((CELL, CELL), bool)
    for row in range(CELL // row_height):
        rows = slice(row * row_height, (row + 1) * row_height)
        tone[rows] = ROW_TONES[row % len(ROW_TONES)]
        count = joints_per_row[row % len(joints_per_row)]
        if count == 0:
            continue
        stops = np.sort(rng.choice(np.arange(4, CELL - 4), count, replace=False))
        for left, right in zip(stops[:-1], stops[1:]):
            tone[rows, left:right] = rng.uniform(-0.1, 0.1)
        joint[rows, stops] = True
    return tone, joint


def oak_floor(variant):
    def draw(canvas):
        rng = np.random.default_rng(400 + variant)
        tone, joint = segments(rng, PLANK, [(2, 0, 1, 2), (0, 2, 2, 1), (1, 2, 0, 2), (2, 1, 2, 0)][variant])
        within = (canvas.ys % PLANK).astype(int)
        grain = noise_2d(canvas, 16, 1.5, 410)                         # le même fil pour toutes les variantes
        fine = noise_2d(canvas, 1, 1, 411 + variant)
        value = 0.55 + tone + 0.26 * (grain - 0.5) + 0.1 * (fine - 0.5)
        value += 0.1 * (within == 0) - 0.12 * (within == PLANK - 2)
        wear = 0.06 * (fbm(canvas, 16, 16, 412 + variant) - 0.5)       # l'usure des passages
        canvas.paint(np.ones(joint.shape, bool), to_ramps(value + wear, [RAMPS["oak"], RAMPS["wood"]], 0.2 + 0.6 * grain + 0.25 * (noise_2d(canvas, 2, 2, 413) - 0.5), steps=6, substeps=6), normal=UP, height=1)
        seam = (within == PLANK - 1) | joint
        canvas.paint(seam, to_ramp(0.12 + 0.08 * grain, RAMPS["oak"]))
    return draw


def terracotta_floor(variant):
    def draw(canvas):
        rng = np.random.default_rng(420 + variant)
        size = 2 * PLANK                                                                   # une tomette : une demi-case
        tile_x, tile_y = (canvas.xs // size).astype(int), (canvas.ys // size).astype(int)
        tone = rng.uniform(-0.09, 0.09, (2, 2))[tile_y, tile_x]
        hue = rng.uniform(0.2, 0.8, (2, 2))[tile_y, tile_x]
        inside_x, inside_y = canvas.xs % size, canvas.ys % size
        dome = 0.07 * (1 - (np.abs(inside_x - 7) + np.abs(inside_y - 7)) / 14)          # le carreau ciré au centre
        value = 0.42 + tone + dome + 0.1 * (fbm(canvas, 4, 4, 421 + variant) - 0.5) + 0.08 * (noise_2d(canvas, 1, 1, 423 + variant) - 0.5)
        value -= 0.1 * ((inside_x == size - 2) | (inside_y == size - 2))
        hue = hue + 0.35 * (fbm(canvas, 4, 4, 424 + variant) - 0.5)
        canvas.paint(np.ones(tone.shape, bool), to_ramps(value, [RAMPS["roof_tile"], RAMPS["earth_red"], RAMPS["brick"]], hue, steps=6, substeps=6), normal=UP, height=1)
        grout = (inside_x == size - 1) | (inside_y == size - 1)
        canvas.paint(grout, to_ramp(0.42 + 0.1 * noise_2d(canvas, 1, 1, 422), RAMPS["chalk_warm"]))
        canvas.paint(~grout & ((inside_x == 0) | (inside_y == 0)), to_ramp(0.6 + tone, RAMPS["roof_tile"]))   # l'arête au jour
    return draw


def flagstone_floor(variant):
    def draw(canvas):
        rng = np.random.default_rng(440 + variant)
        tone, joint = segments(rng, 2 * PLANK, [(1, 2), (2, 1), (2, 2), (1, 1)][variant])
        within = (canvas.ys % (2 * PLANK)).astype(int)
        hue = 0.5 + 0.6 * tone + 0.3 * (fbm(canvas, 8, 8, 441) - 0.5)
        value = 0.46 + tone + 0.12 * (fbm(canvas, 4, 4, 442 + variant) - 0.5) + 0.08 * (noise_2d(canvas, 1, 1, 445 + variant) - 0.5)
        value += 0.07 * (within <= 1) - 0.09 * (within >= 2 * PLANK - 3)
        hue = hue + 0.25 * (noise_2d(canvas, 2, 2, 446 + variant) - 0.5)
        canvas.paint(np.ones(joint.shape, bool), to_ramps(value, [RAMPS["stone"], RAMPS["chalk_warm"], RAMPS["flint"]], hue, steps=6, substeps=6), normal=UP, height=1)
        seam = (within == 2 * PLANK - 1) | joint
        canvas.paint(seam, to_ramp(0.18 + 0.1 * noise_2d(canvas, 1, 1, 443), RAMPS["flint"]))
        chip = ~seam & (noise_2d(canvas, 1, 1, 444 + variant) > 0.97)                        # quelques éclats de la pierre
        canvas.paint(chip, to_ramp(0.66 + tone, RAMPS["chalk_warm"]))
    return draw


def doormat(floor):
    def draw(canvas):
        floor(canvas)
        mat = box(canvas, 3, 8, 28, 27)
        weave = 0.1 * (((canvas.xs // 2 + canvas.ys // 2) % 2) - 0.5) + 0.08 * (noise_2d(canvas, 1, 1, 450) - 0.5)
        canvas.paint(mat, to_ramps(0.6 + weave - 0.12 * (canvas.ys > 24), [RAMPS["straw"], RAMPS["oak"]], 0.15 + 0.5 * noise_2d(canvas, 3, 3, 451), steps=6, substeps=6),
                     normal=UP, height=2)
        border = mat & ~box(canvas, 5, 10, 26, 25)
        canvas.paint(border, to_ramp(0.35 + 0.15 * (canvas.ys < 12), RAMPS["shutter_red"]))
        outline(canvas, mat)
    return draw


# ---------------------------------------------------------------- les murs


def wall_base(canvas, seed):
    """La poutre du plafond, en haut de chaque mur."""
    beam = box(canvas, 0, 0, CELL - 1, 3)
    wood(canvas, beam, 0.3 - 0.06 * canvas.ys, seed, FACADE_NORMAL, 60)
    canvas.paint(box(canvas, 0, 4, CELL - 1, 4), to_ramp(0.12 + 0.05 * noise_2d(canvas, 2, 1, seed), RAMPS["oak"]))


def stains(canvas, seed, strength=0.08):
    """Les taches d'humidité et de fumée d'un vieux mur."""
    return strength * (fbm(canvas, 8, 10, seed) - 0.5) - 0.1 * np.clip(1 - canvas.ys / 14, 0, 1)        # la fumée sous le plafond


def plaster_wall(variant):
    def draw(canvas):
        height = standing(canvas, round(WALL_H * CELL))
        plaster = box(canvas, 0, 5, CELL - 1, 31)
        value = 0.72 + stains(canvas, 460 + variant) + 0.04 * (noise_2d(canvas, 1, 1, 461) - 0.5)
        canvas.paint(plaster, to_ramps(value, [RAMPS["whitewash"], RAMPS["chalk_warm"]], 0.15 + 0.6 * fbm(canvas, 8, 8, 462 + variant), steps=6, substeps=6),
                     normal=FACADE_NORMAL, height=height)
        rail = box(canvas, 0, 32, CELL - 1, 33)
        wood(canvas, rail, 0.7 - 0.3 * (canvas.ys - 32), 463, FACADE_NORMAL, height)
        panelling = box(canvas, 0, 34, CELL - 1, 45)
        wood(canvas, panelling, 0.46 - 0.12 * ((canvas.xs % PLANK) == 0) + 0.06 * ((canvas.xs % PLANK) == 1), 464, FACADE_NORMAL, height, False)
        wood(canvas, box(canvas, 0, 46, CELL - 1, 47), 0.22, 465, FACADE_NORMAL, height)                    # la plinthe
        if variant == 1:                                                                                    # une coulure d'humidité
            drip = plaster & (np.abs(canvas.xs - 21) < 2.5 - (canvas.ys - 5) / 14) & (noise_2d(canvas, 1, 3, 467) > 0.35)
            canvas.paint(drip, to_ramp(0.55 + 0.1 * noise_2d(canvas, 1, 1, 468), RAMPS["whitewash"]))
        if variant == 2:                                                                                    # un clou, son ombre
            dot(canvas, 12, 14, RAMPS["iron"][1])
            dot(canvas, 13, 15, RAMPS["whitewash"][2])
        wall_base(canvas, 466 + variant)
    return draw


def faience_wall(variant):
    def draw(canvas):
        height = standing(canvas, round(WALL_H * CELL))
        plaster = box(canvas, 0, 5, CELL - 1, 22)
        canvas.paint(plaster, to_ramps(0.74 + stains(canvas, 470 + variant) + 0.05 * (noise_2d(canvas, 1, 1, 475) - 0.5), [RAMPS["whitewash"], RAMPS["chalk_warm"]],
                                       0.15 + 0.6 * fbm(canvas, 8, 8, 476 + variant), steps=6, substeps=6),
                     normal=FACADE_NORMAL, height=height)
        tiles = box(canvas, 0, 23, CELL - 1, 45)
        cell_x, cell_y = canvas.xs % 8, (canvas.ys - 23) % 8
        motif = (np.abs(cell_x - 3.5) + np.abs(cell_y - 3.5) < 2.2) & ((canvas.xs // 8 + (canvas.ys - 23) // 8) % 2 == 0)
        value = 0.85 - 0.25 * (cell_x / 7) * (cell_y / 7) + 0.09 * (noise_2d(canvas, 1, 1, 471 + variant) - 0.5)
        canvas.paint(tiles, to_ramps(value, [RAMPS["whitewash"], RAMPS["chalk_cool"]], 0.3 + 0.5 * noise_2d(canvas, 8, 8, 474 + variant), steps=6, substeps=6),
                     normal=FACADE_NORMAL, height=height)
        canvas.paint(tiles & motif, to_ramp(0.55 + 0.25 * (cell_x < 4) + 0.1 * (noise_2d(canvas, 1, 1, 477) - 0.5), RAMPS["shutter_blue"]))           # le décor bleu
        canvas.paint(tiles & ((cell_x == 7) | (cell_y == 7)), to_ramp(0.5, RAMPS["chalk_cool"]))
        canvas.paint(tiles & (cell_x == 0) & (cell_y < 7), RAMPS["whitewash"][-1])                        # le reflet de l'émail
        rail = box(canvas, 0, 21, CELL - 1, 22)
        canvas.paint(rail, to_ramp(0.6 - 0.25 * (canvas.ys - 21), RAMPS["shutter_blue"]), normal=FACADE_NORMAL, height=height)
        wood(canvas, box(canvas, 0, 46, CELL - 1, 47), 0.22, 472, FACADE_NORMAL, height)
        wall_base(canvas, 473 + variant)
    return draw


def brick_wall(variant):
    def draw(canvas):
        height = standing(canvas, round(WALL_H * CELL))
        rng = np.random.default_rng(480 + variant)
        course = ((canvas.ys - 5) // 4).astype(int)
        column = ((canvas.xs + 4 * (course % 2)) // 8).astype(int) % 4
        tone = rng.uniform(-0.12, 0.12, (11, 4))[np.clip(course, 0, 10), column]
        bricks = box(canvas, 0, 5, CELL - 1, 47)
        mortar = (((canvas.ys - 5) % 4) == 3) | (((canvas.xs + 4 * (course % 2)) % 8) == 7)
        value = 0.52 + tone + stains(canvas, 481 + variant, 0.12) + 0.06 * (noise_2d(canvas, 1, 1, 482) - 0.5)
        canvas.paint(bricks & ~mortar, to_ramps(value, [RAMPS["brick"], RAMPS["roof_tile"], RAMPS["earth_red"]], 0.5 + 2.5 * tone + 0.2 * (noise_2d(canvas, 2, 2, 485) - 0.5), steps=6, substeps=6), normal=FACADE_NORMAL, height=height)
        canvas.paint(bricks & mortar, to_ramp(0.45 + 0.1 * noise_2d(canvas, 1, 1, 483) + stains(canvas, 481 + variant), RAMPS["chalk_warm"]))
        canvas.paint(bricks & ~mortar & (((canvas.ys - 5) % 4) == 0), to_ramp(0.75 + tone, RAMPS["brick"]))    # l'arête au jour
        if variant == 2:                                                                                    # un anneau scellé
            ring = (np.abs(np.hypot(canvas.xs - 16, canvas.ys - 20) - 2.5) < 0.8)
            canvas.paint(ring, RAMPS["iron"][2])
        wall_base(canvas, 484 + variant)
    return draw


def stone_wall(variant):
    def draw(canvas):
        height = standing(canvas, round(WALL_H * CELL))
        rng = np.random.default_rng(490 + variant)
        course = ((canvas.ys - 5) // 10).astype(int)
        column = ((canvas.xs + 8 * (course % 2)) // 16).astype(int) % 2
        tone = rng.uniform(-0.12, 0.12, (5, 2))[np.clip(course, 0, 4), column]
        stones = box(canvas, 0, 5, CELL - 1, 47)
        inside_y, inside_x = (canvas.ys - 5) % 10, (canvas.xs + 8 * (course % 2)) % 16
        joint = (inside_y == 9) | (inside_x == 15)
        bump = 0.1 * np.sin(np.pi * inside_y / 9) * np.sin(np.pi * inside_x / 15)
        limed = fbm(canvas, 6, 6, 491 + variant) > 0.48                                                     # la chaux, par plaques
        value = 0.5 + tone + bump + stains(canvas, 492 + variant) + 0.05 * (noise_2d(canvas, 1, 1, 493) - 0.5)
        canvas.paint(stones & ~joint, to_ramps(value + 0.15 * limed, [RAMPS["stone"], RAMPS["chalk"]], 0.2 + 0.6 * limed, steps=4, substeps=5),
                     normal=FACADE_NORMAL, height=height)
        canvas.paint(stones & joint, to_ramp(0.25 + 0.1 * noise_2d(canvas, 1, 1, 494), RAMPS["flint"]))
        damp = stones & (canvas.ys > 40) & (noise_2d(canvas, 2, 2, 495 + variant) > 0.55)                   # le pied verdi
        canvas.paint(damp & ~joint, to_ramp(0.4 + 0.2 * noise_2d(canvas, 1, 1, 496), RAMPS["algae"]))
        wall_base(canvas, 497 + variant)
    return draw


# ---------------------------------------------------------------- ce qu'on accroche au mur


def wall_window(canvas):
    """Une fenêtre à petits bois : le ciel du dehors, un rideau à carreaux tiré à droite, l'appui de chêne."""
    foot = canvas.height_px
    frame = box(canvas, 4, 1, 27, 27)
    canvas.paint(frame, to_ramp(0.82 - 0.25 * (canvas.xs > 16), RAMPS["whitewash"]), normal=FACADE_NORMAL, height=standing(canvas, foot + 24))
    glass = box(canvas, 7, 4, 24, 24)
    sky = 0.35 + 0.6 * (canvas.ys - 4) / 20 + 0.08 * (noise_2d(canvas, 6, 2, 500) - 0.5)
    canvas.paint(glass, to_ramps(sky, [RAMPS["glass"], RAMPS["sea"]], 0.3, steps=4, substeps=5))
    canvas.paint(glass & (canvas.ys > 19), to_ramp(0.55 + 0.1 * noise_2d(canvas, 3, 1, 501), RAMPS["sea"]))     # la mer au loin
    canvas.paint(glass & ((canvas.xs + canvas.ys) % 9 == 0) & (canvas.ys < 14), RAMPS["glass"][-1])           # le reflet
    canvas.paint(glass & ((canvas.xs == 15) | (canvas.xs == 16) | (canvas.ys == 13) | (canvas.ys == 14)), to_ramp(0.75 - 0.3 * (canvas.xs > 15), RAMPS["whitewash"]))
    curtain = box(canvas, 19, 2, 26, 26) & (canvas.xs >= 19 + 2 * np.sin(canvas.ys / 4))
    check = ((canvas.xs // 2 + canvas.ys // 2) % 2) == 0
    canvas.paint(curtain, to_ramp(0.62 - 0.3 * (canvas.xs - 19) / 7 + 0.15 * check, RAMPS["shutter_red"]), normal=FACADE_NORMAL, height=standing(canvas, foot + 24))
    sill = box(canvas, 2, 27, 29, 30)
    wood(canvas, sill, 0.72 - 0.25 * (canvas.ys - 27) / 3, 502, UP, 26)
    pot = box(canvas, 6, 23, 11, 27)
    canvas.paint(pot, to_ramp(0.6 - 0.3 * (canvas.xs - 6) / 5, RAMPS["roof_tile"]))
    canvas.paint(box(canvas, 5, 19, 12, 22) & (noise_2d(canvas, 1, 1, 503) > 0.3), to_ramp(0.5 + 0.4 * noise_2d(canvas, 1, 1, 504), RAMPS["geranium"]))
    finish(canvas, foot, warmth=0.05, coolness=0.06)
    outline(canvas, frame | sill | curtain | pot)


def wall_shelf(canvas):
    """Une étagère sur deux consoles : bocaux, un pot de grès, deux assiettes dressées."""
    foot = canvas.height_px
    board = box(canvas, 1, 17, 62, 19)
    wood(canvas, board, 0.7 - 0.2 * (canvas.ys - 17) / 2, 510, UP, 20)
    for bracket_x in (8, 52):
        wood(canvas, box(canvas, bracket_x, 20, bracket_x + 2, 23) & (canvas.ys - 20 <= bracket_x + 2 - canvas.xs + 1), 0.35, 511, FACADE_NORMAL, 18)
    things = jar(canvas, 8, 16, 3, 9, "berry", foot) | jar(canvas, 16, 16, 3, 7, "buttercup", foot) | jar(canvas, 23, 16, 3, 10, "fern", foot)
    things |= plate(canvas, 35, 10, 6, "shutter_blue", foot) | plate(canvas, 47, 11, 5, "shutter_red", foot)
    crock = box(canvas, 54, 9, 60, 16)
    canvas.paint(crock, to_ramp(0.7 - 0.35 * (canvas.xs - 54) / 6, RAMPS["ochre"]), normal=FACADE_NORMAL, height=20)
    finish(canvas, 23)
    outline(canvas, board | things | crock | box(canvas, 8, 20, 10, 23) | box(canvas, 52, 20, 54, 23))


def wall_chart(canvas):
    """Une carte marine punaisée : la côte d'Opale en ocre, la mer en bleu, trois zones entourées de rouge."""
    sheet = box(canvas, 2, 2, 29, 21) & ~(box(canvas, 28, 2, 29, 3))
    sea = 0.5 + 0.2 * noise_2d(canvas, 6, 6, 520)
    land = (canvas.xs + 3 * np.sin(canvas.ys / 3)) < 13
    canvas.paint(sheet, to_ramp(sea, RAMPS["chalk_cool"]))
    canvas.paint(sheet & land, to_ramp(0.62 + 0.15 * noise_2d(canvas, 3, 3, 521), RAMPS["wash_ochre"]))
    canvas.paint(sheet & (np.abs(canvas.xs + 3 * np.sin(canvas.ys / 3) - 13) < 0.7), RAMPS["oak"][1])
    for centre_x, centre_y, radius in ((18, 7, 2.5), (23, 15, 3), (14, 17, 2)):
        ring = np.abs(np.hypot(canvas.xs - centre_x, canvas.ys - centre_y) - radius) < 0.5
        canvas.paint(sheet & ring, RAMPS["shutter_red"][2])
    canvas.paint(sheet & ((canvas.xs % 7 == 0) | (canvas.ys % 7 == 0)), RAMPS["chalk_cool"][2])
    for pin_x, pin_y in ((3, 3), (27, 4), (3, 20), (28, 20)):
        dot(canvas, pin_x, pin_y, RAMPS["shutter_red"][3])
    finish(canvas, 22, warmth=0.04, coolness=0.05)
    outline(canvas, sheet)


def wall_painting(canvas):
    """Un tableau dans son cadre doré : la falaise de craie au soleil, la mer, une barque."""
    frame = box(canvas, 3, 1, 28, 22)
    canvas.paint(frame, to_ramp(0.75 - 0.3 * ((canvas.xs > 15) | (canvas.ys > 12)) + 0.1 * noise_2d(canvas, 1, 1, 530), RAMPS["trefoil"]))
    canvas_area = box(canvas, 6, 4, 25, 19)
    sky = canvas_area & (canvas.ys < 10)
    canvas.paint(canvas_area, to_ramp(0.5 + 0.2 * noise_2d(canvas, 3, 2, 531), RAMPS["sea"]))
    canvas.paint(sky, to_ramp(0.8 - 0.04 * (canvas.ys - 4), RAMPS["glass"]))
    cliff = canvas_area & (canvas.xs < 15 - 0.6 * (canvas.ys - 8)) & (canvas.ys >= 7)
    canvas.paint(cliff, to_ramp(0.85 - 0.3 * (canvas.xs > 9), RAMPS["chalk"]))
    canvas.paint(canvas_area & (canvas.ys == 7) & (canvas.xs < 15), RAMPS["grass"][3])
    canvas.paint(box(canvas, 18, 13, 21, 14), RAMPS["boat_blue"][2])
    finish(canvas, 23, warmth=0.04, coolness=0.05)
    outline(canvas, frame)


def wall_tools(canvas):
    """Un panneau à outils : deux clés à molette, un marteau, une scie, des pinces, accrochés à leurs clous."""
    board = box(canvas, 2, 2, 61, 27)
    wood(canvas, board, 0.5 - 0.1 * ((canvas.xs % 10) == 0), 540, FACADE_NORMAL, 30, False)
    iron = RAMPS["iron"]
    shapes = []
    for left, size in ((7, 14), (16, 10)):                                                            # les clés à molette
        handle = box(canvas, left, 8, left + 2, 8 + size)
        jaw = box(canvas, left - 2, 5, left + 4, 8) & ~box(canvas, left, 5, left + 2, 6)
        shapes.append(handle | jaw)
    hammer = box(canvas, 26, 6, 32, 9) | box(canvas, 28, 9, 29, 22)
    saw = (canvas.xs >= 36) & (canvas.xs <= 52) & (canvas.ys >= 8) & (canvas.ys <= 8 + (52 - canvas.xs) * 0.6) & (canvas.ys <= 16)
    pliers = (np.abs(canvas.xs - 57 + 0.25 * (canvas.ys - 6)) < 1) & (canvas.ys >= 6) & (canvas.ys <= 22)
    pliers |= (np.abs(canvas.xs - 57 - 0.25 * (canvas.ys - 6)) < 1) & (canvas.ys >= 6) & (canvas.ys <= 22)
    for shape in shapes + [hammer & (canvas.ys < 10), saw]:
        canvas.paint(shape, to_ramp(0.75 - 0.5 * (canvas.xs % 8) / 8 + 0.1 * noise_2d(canvas, 1, 1, 541), RAMPS["slate"]), normal=FACADE_NORMAL, height=32)
    canvas.paint(hammer & (canvas.ys >= 10), to_ramp(0.6, RAMPS["oak"]))
    canvas.paint(box(canvas, 48, 10, 53, 16) & saw, to_ramp(0.55, RAMPS["oak"]))
    canvas.paint(pliers, to_ramp(0.5 + 0.2 * (canvas.ys > 14), RAMPS["shutter_red"]))
    for nail_x in (8, 17, 29, 44, 57):
        dot(canvas, nail_x, 4, iron[2])
    finish(canvas, 30)
    outline(canvas, board)


FLOORS = {"oak_floor": oak_floor, "terracotta_floor": terracotta_floor, "flagstone_floor": flagstone_floor}
WALLS = {"plaster_wall": plaster_wall, "faience_wall": faience_wall, "brick_wall": brick_wall, "stone_wall": stone_wall}
VARIANTS = "abcd"


def wall_hung(name, cells_w, cells_h, bottom, draw):
    """Un objet accroché au mur, posé comme meuble sur la rangée du mur : son bas à `bottom` case du haut de la
    rangée (son pied, pour le moteur, reste WALL_FOOT)."""
    return Piece(name, cells_w, cells_h, 0, WALL_FOOT + cells_h - bottom, False, draw)


PIECES = (
    [Piece(f"{name}_{VARIANTS[variant]}", 1, 1, 0, 0, True, paint(variant)) for name, paint in FLOORS.items() for variant in range(4)]
    + [Piece(f"{name}_mat", 1, 1, 0, 0, True, doormat(paint(0))) for name, paint in FLOORS.items()]
    + [Piece(f"{name}_{VARIANTS[variant]}", 1, WALL_H, 0, 0, True, paint(variant)) for name, paint in WALLS.items() for variant in range(3)]
    + [wall_hung("wall_window", 1, 1, 0.72, wall_window), wall_hung("wall_shelf", 2, 0.75, 0.55, wall_shelf),
       wall_hung("wall_chart", 1, 0.75, 0.6, wall_chart), wall_hung("wall_painting", 1, 0.75, 0.55, wall_painting),
       wall_hung("wall_tools", 2, 1, 0.75, wall_tools)]
)
