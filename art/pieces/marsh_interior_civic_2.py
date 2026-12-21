"""Les meubles des lieux publics du marais (lot 6, D31), suite : l'étage de la mairie (la salle du conseil et des
mariages, les archives). Les outils communs sont dans pieces/marsh_interior_civic.py ; mêmes règles.
"""
import numpy as np
from kit.canvas import fbm, noise_2d, outline, shift, to_ramp
from kit.charter import RAMPS
from kit.finish import finish
from kit.furniture import legs, standing, wood
from kit.house_parts import FACADE_NORMAL, UP, box, dot
from pieces import Piece
from pieces.interior_furniture import foot_of, opaque
from pieces.interior_room import wall_hung
from pieces.marsh_interior_civic import (BRASS, DARK_WOODS, TRICOLOUR, cast_shadow, chair_back, chair_from_behind, ellipse, inkwell,
                                         paper, round_normal, rounded, scribble, segment, shaded, span)


# ---------------------------------------------------------------- la mairie, l'étage


ARCHIVE_BOXES = ("sand", "shutter_green", "wash_ochre", "slate", "earth", "moss_wool")
LEDGERS = ("pack_red", "work_brown", "shutter_green", "navy_wool", "oak")


def archive_shelves(canvas):
    """Les rayonnages des archives : les grands registres reliés à nerfs et coins de cuir, les boîtes d'archives
    étiquetées à trou de prise, une liasse ficelée, les registres couchés en tas."""
    foot = foot_of(canvas)
    height = standing(canvas, foot)
    rng = np.random.default_rng(2050)
    back = box(canvas, 3, 6, 60, foot)
    wood(canvas, back, 0.22 + 0.05 * (canvas.ys % 16 == 0), 2051, FACADE_NORMAL, height, False, DARK_WOODS)
    shelves = (25, 45, 65)
    for shelf_index, (low, high) in enumerate(((8, 24), (28, 44), (48, 64))):
        left = 5
        while left < 57:
            kind = (0, 1, 0, 1, 2, 1, 0, 1, 2)[int(rng.integers(9))] if shelf_index != 1 else 1
            if kind == 0 and left < 50:                                                    # trois registres debout
                for _ in range(3):
                    width, tall = int(rng.integers(4, 6)), int(rng.integers(13, 17))
                    spine = box(canvas, left, high - tall + 1, left + width - 1, high)
                    across = (canvas.xs - left) / max(width - 1, 1)
                    ramp = LEDGERS[int(rng.integers(len(LEDGERS)))]
                    shaded(canvas, spine, rounded(across * 2 - 1, 0.5, 0.25), ramp, FACADE_NORMAL, height)
                    for band in (high - tall + 3, high - tall + 9, high - 3):                # les nerfs dorés
                        canvas.paint(spine & (canvas.ys == band), to_ramp(0.9 - 0.45 * across, RAMPS["oilskin"]))
                    label = spine & (canvas.ys >= high - tall + 5) & (canvas.ys <= high - tall + 7)
                    canvas.paint(label, to_ramp(0.55 - 0.3 * across, RAMPS["tar" if ramp != "navy_wool" else "pack_red"]))
                    canvas.paint(label & (canvas.ys == high - tall + 6) & (across > 0.2) & (across < 0.8), RAMPS["buttercup"][4])
                    canvas.paint(spine & (canvas.ys >= high - 1), to_ramp(0.4 - 0.2 * across, RAMPS["work_brown"]))
                    left += width
                left += 1
            elif kind == 1:                                                                 # une boîte d'archives
                width, tall = int(rng.integers(8, 11)), int(rng.integers(12, 16))
                face = box(canvas, left, high - tall + 1, left + width - 1, high)
                ramp = ARCHIVE_BOXES[int(rng.integers(len(ARCHIVE_BOXES)))]
                shaded(canvas, face, 0.62 - 0.25 * (canvas.xs - left) / width + 0.05 * (noise_2d(canvas, 1, 1, left) - 0.5), ramp, FACADE_NORMAL, height)
                canvas.paint(box(canvas, left, high - tall + 1, left + width - 1, high - tall + 1), to_ramp(0.85, RAMPS[ramp]))
                tag = box(canvas, left + 1, high - tall + 3, left + width - 2, high - tall + 9)
                paper(canvas, tag, 0.9 - 0.12 * (canvas.xs > left + width / 2), left, height, FACADE_NORMAL, ("linen", "whitewash"))
                scribble(canvas, tag & (canvas.xs > left + 1) & (canvas.xs < left + width - 2) & (canvas.ys > high - tall + 3), left * 3, "navy_wool", 2, 2, high - tall, 0.75)
                canvas.paint(face & (canvas.ys == high - 1), to_ramp(0.3, RAMPS[ramp]))
                left += width + 1
            else:                                                                           # une liasse ficelée, couchée
                width = int(rng.integers(10, 13))
                for layer in range(int(rng.integers(3, 5))):
                    sheet = box(canvas, left + layer % 2, high - 2 * layer - 1, left + width - 1 - (layer % 2), high - 2 * layer)
                    paper(canvas, sheet, 0.78 - 0.18 * (canvas.ys == high - 2 * layer) + 0.04 * layer, left + layer, height, FACADE_NORMAL, ("whitewash", "wash_ochre"), 0.2 * layer)
                    canvas.paint(sheet & (canvas.xs == left + width // 2), RAMPS["oak"][2])
                left += width + 1
    for stack in range(3):                                                                  # en bas, les registres couchés
        for layer in range(3):
            left, bottom = 5 + stack * 18, 73 - layer * 3
            cover = box(canvas, left + (layer % 2), bottom - 2, left + 15 - (layer % 2), bottom)
            ramp = LEDGERS[(stack + layer) % len(LEDGERS)]
            shaded(canvas, cover, 0.62 - 0.3 * (canvas.xs - left) / 15 - 0.2 * (canvas.ys == bottom), ramp, FACADE_NORMAL, height)
            canvas.paint(cover & (canvas.ys == bottom - 1) & (canvas.xs > left + 1) & (canvas.xs < left + 14 - (layer % 2)), RAMPS["linen"][4])
            canvas.paint(cover & ((canvas.xs == left + (layer % 2)) | (canvas.xs == left + 15 - (layer % 2))), RAMPS["oilskin"][2])
    for board_y in shelves + (74,):
        board = box(canvas, 2, board_y, 61, board_y + 3)
        wood(canvas, board, 0.75 - 0.3 * (canvas.ys - board_y) / 3, 2052 + board_y, UP, foot - board_y, True, DARK_WOODS)
    for side, value in ((box(canvas, 0, 3, 3, foot), 0.62), (box(canvas, 60, 3, 63, foot), 0.38)):
        wood(canvas, side, value - 0.08 * (canvas.xs % 4 == 3), 2053, FACADE_NORMAL, height, False, DARK_WOODS)
    crown = box(canvas, 0, 0, 63, 5)
    wood(canvas, crown, 0.8 - 0.12 * canvas.ys - 0.1 * (canvas.xs / 63), 2054, FACADE_NORMAL, height, True, DARK_WOODS)
    canvas.paint(box(canvas, 0, 0, 63, 0), RAMPS["oak"][5])
    canvas.paint(box(canvas, 0, foot - 1, 63, foot), RAMPS["wood"][1])
    finish(canvas, foot)
    outline(canvas, opaque(canvas))


def council_table(canvas):
    """La salle du conseil : la longue table au tapis vert à franges d'or, huit chaises autour, les papiers devant
    chaque place, l'écritoire double, la carafe d'eau et ses verres, la sonnette du maire."""
    foot = foot_of(canvas)
    height = standing(canvas, foot)
    for index, chair_x in enumerate((14, 40, 72, 98)):                                      # les chaises du fond, de face
        chair_back(canvas, chair_x, chair_x + 15, 3, 22, 2060 + index, foot, pad="pack_red")
    cloth = box(canvas, 6, 19, 121, 41)
    across = canvas.xs / 127
    nap = 0.07 * (noise_2d(canvas, 2, 1, 2061) - 0.5) + 0.04 * (noise_2d(canvas, 1, 1, 2062) - 0.5)
    shaded(canvas, cloth, 0.62 - 0.12 * across - 0.1 * (canvas.ys - 19) / 22 + nap, ("shutter_green", "boat_green", "fen"), UP, foot - 19, 0.35 + 0.3 * fbm(canvas, 16, 8, 2063))
    canvas.paint(box(canvas, 6, 19, 121, 19), RAMPS["shutter_green"][4])
    braid = cloth & ((canvas.ys == 21) | (canvas.ys == 39) | (canvas.xs == 9) | (canvas.xs == 118)) & (canvas.ys >= 21) & (canvas.ys <= 39) & (canvas.xs >= 9) & (canvas.xs <= 118)
    canvas.paint(braid, to_ramp(0.75 - 0.3 * across + 0.15 * ((canvas.xs + canvas.ys) % 2), RAMPS["oilskin"]))
    fall = box(canvas, 6, 42, 121, 49)
    folds = 0.1 * np.sin((canvas.xs - 6) * 0.55)
    shaded(canvas, fall, 0.42 - 0.12 * across - 0.15 * (canvas.ys - 42) / 7 + folds + nap, ("shutter_green", "boat_green", "fen"), FACADE_NORMAL, height, 0.4)
    fringe = box(canvas, 6, 50, 121, 51) & ((canvas.xs + (canvas.ys == 51)) % 2 == 0)
    canvas.paint(box(canvas, 6, 49, 121, 49), to_ramp(0.9 - 0.3 * across, RAMPS["buttercup"]))
    canvas.paint(fringe, to_ramp(0.7 - 0.3 * across, RAMPS["oilskin"]))
    legs(canvas, (9, 116), 52, foot, 2064, 4)
    for end_x, facing in ((0, 1), (121, -1)):                                               # les chaises des bouts, de profil
        post_x = end_x if facing == 1 else end_x + 5
        pad_x = post_x + facing * 2
        wood(canvas, box(canvas, post_x, 13, post_x + 1, foot), 0.62 - 0.2 * (facing < 0), 2065 + end_x, FACADE_NORMAL, height, False, DARK_WOODS)
        canvas.paint(box(canvas, post_x, 12, post_x + 1, 12), RAMPS["oak"][4])
        cushion = box(canvas, min(pad_x, pad_x + facing), 16, max(pad_x, pad_x + facing), 31)
        shaded(canvas, cushion, 0.62 - 0.25 * (canvas.ys - 16) / 15 - 0.1 * (facing < 0), "pack_red", FACADE_NORMAL, height)
        seat = box(canvas, end_x, 36, end_x + 6, 38)
        shaded(canvas, seat, 0.7 - 0.25 * (canvas.ys > 36), "pack_red", UP, height)
        wood(canvas, box(canvas, end_x, 39, end_x + 6, 40), 0.45, 2066 + end_x, FACADE_NORMAL, height, True, DARK_WOODS)
        front_x = end_x + 5 if facing == 1 else end_x
        wood(canvas, box(canvas, front_x, 41, front_x + 1, foot), 0.42, 2067, FACADE_NORMAL, height, False, DARK_WOODS)
    on_table = np.zeros(canvas.xs.shape, bool)
    for index, sheet_x in enumerate((16, 43, 75, 101)):                                     # les papiers devant chaque place
        sheet = box(canvas, sheet_x, 23 + index % 2, sheet_x + 10, 30 + index % 2)
        paper(canvas, sheet, 0.95 - 0.1 * (canvas.xs > sheet_x + 7), 2068 + index, foot - 23)
        scribble(canvas, sheet & (canvas.xs > sheet_x) & (canvas.xs < sheet_x + 10) & (canvas.ys > 23 + index % 2), 2069 + index, "navy_wool", 1, 2, index % 2)
        on_table |= sheet
    for index, sheet_x in enumerate((28, 62, 92)):                                          # et du côté de la salle
        sheet = box(canvas, sheet_x, 33, sheet_x + 9, 39)
        paper(canvas, sheet, 0.9 - 0.1 * (canvas.xs > sheet_x + 6), 2073 + index, foot - 33)
        scribble(canvas, sheet & (canvas.xs > sheet_x) & (canvas.xs < sheet_x + 9) & (canvas.ys > 33), 2074 + index, "tar", 2, 2, 1)
        on_table |= sheet
    tray = box(canvas, 54, 25, 70, 30)                                                      # l'écritoire double
    shaded(canvas, tray, 0.75 - 0.35 * span(canvas, 62, 8) - 0.2 * (canvas.ys > 28), BRASS, UP, foot - 25)
    on_table |= tray | inkwell(canvas, 58, 27, foot) | inkwell(canvas, 66, 27, foot)
    on_table |= segment(canvas, 59, 23, 64, 16, 0.6)[0]
    canvas.paint(segment(canvas, 59, 23, 64, 16, 0.6)[0], RAMPS["tar"][2])
    carafe_x = 87                                                                           # la carafe et ses verres
    body = ellipse(canvas, carafe_x, 30, 4.2, 4.5) | box(canvas, carafe_x - 1, 20, carafe_x, 27)
    position = span(canvas, carafe_x, 4.2)
    shaded(canvas, body, rounded(position, 0.62, 0.3), ("glass", "fall"), round_normal(position), height, 0.5)
    canvas.paint(body & (canvas.ys > 30) & (canvas.ys < 34), to_ramp(0.75 - 0.3 * position, RAMPS["fall"]))
    canvas.paint(body & (canvas.xs == carafe_x - 3) & (canvas.ys > 27) & (canvas.ys < 32), RAMPS["glass"][5])
    canvas.paint(box(canvas, carafe_x - 2, 19, carafe_x + 1, 20), RAMPS["glass"][4])
    on_table |= body
    for glass_x in (94, 81):
        cup = box(canvas, glass_x - 1, 28, glass_x + 1, 33)
        shaded(canvas, cup, 0.7 - 0.25 * (canvas.xs - glass_x), ("glass", "fall"), FACADE_NORMAL, height, 0.6)
        dot(canvas, glass_x - 1, 29, RAMPS["glass"][5])
        on_table |= cup
    bell = ellipse(canvas, 34, 31, 3.2, 2.6) & (canvas.ys < 32)                             # la sonnette du maire
    shaded(canvas, bell, 0.85 - 0.45 * span(canvas, 34, 3.2), BRASS, UP, foot - 28)
    canvas.paint(box(canvas, 31, 32, 37, 33), to_ramp(0.5 - 0.3 * span(canvas, 34, 3), RAMPS["oak"]))
    dot(canvas, 34, 27, RAMPS["buttercup"][5])
    on_table |= bell
    cast_shadow(canvas, on_table, cloth)
    for index, chair_x in enumerate((26, 57, 88)):                                          # les chaises de devant, de dos
        chair_from_behind(canvas, chair_x, chair_x + 14, 35, 52, 2080 + index * 4, foot)
    finish(canvas, foot)
    outline(canvas, opaque(canvas))


def flag_stand(canvas):
    """Le drapeau de la salle des mariages : la hampe de chêne sur son pied de laiton, la pique dorée, la cravate
    tricolore à glands d'or, le drapeau tombé en plis, frangé d'or."""
    foot = foot_of(canvas)
    height = standing(canvas, foot)
    base = ellipse(canvas, 10.5, foot - 3, 9, 3)
    shaded(canvas, base, 0.75 - 0.4 * span(canvas, 10.5, 9) - 0.15 * (canvas.ys > foot - 3), ("wood", "oak"), UP, 3)
    ring = ellipse(canvas, 10.5, foot - 5, 5, 2)
    shaded(canvas, ring, 0.85 - 0.45 * span(canvas, 10.5, 5), BRASS, UP, 5)
    pole = box(canvas, 9, 8, 11, foot - 5)
    wood(canvas, pole, 0.75 - 0.3 * (canvas.xs - 9) / 2, 2090, FACADE_NORMAL, height, False, ("oak", "wood"), 0.2)
    for ferrule_y in (8, foot - 8):
        shaded(canvas, box(canvas, 8, ferrule_y, 12, ferrule_y + 2), 0.85 - 0.4 * span(canvas, 10.5, 2.5), BRASS, FACADE_NORMAL, height)
    tip = (np.abs(canvas.xs + 0.5 - 10.5) < 2.6 * np.clip((canvas.ys - 0.5) / 4, 0, 1)) & (canvas.ys <= 5)
    tip |= ellipse(canvas, 10.5, 6.5, 2, 1.5)
    shaded(canvas, tip, 0.9 - 0.5 * span(canvas, 10.5, 2.5), BRASS, FACADE_NORMAL, height)
    stripe_x = np.clip((canvas.xs - 12) / 6, 0, 2.99).astype(int)
    drop = 0.04 * (canvas.xs - 12) ** 2 / 3                                                 # le battant tombe
    cloth = (canvas.xs >= 12) & (canvas.xs <= 30) & (canvas.ys >= 10 + drop * 0.6) & (canvas.ys <= 50 + 2.5 * np.sin(canvas.xs * 0.9) - drop)
    folds = np.sin((canvas.xs - 12) * 0.95)
    light = 0.62 + 0.22 * folds - 0.1 * (canvas.ys - 10) / 40
    for index, ramp in enumerate(TRICOLOUR):
        part = cloth & (stripe_x == index)
        shaded(canvas, part, light + 0.12 * (ramp == "whitewash") - 0.05 * index, ramp, np.stack([0.5 * folds, np.ones_like(folds), np.zeros_like(folds)], -1), height)
    edge = cloth & ~shift(cloth, -1, 0)
    canvas.paint(edge | (cloth & (canvas.xs == 30)), to_ramp(0.75 + 0.2 * folds, RAMPS["buttercup"]))
    bow = ellipse(canvas, 8, 10, 2.6, 1.8) | ellipse(canvas, 13, 10, 2.2, 1.6)               # le nœud tricolore
    for index, ramp in enumerate(TRICOLOUR):
        shaded(canvas, bow & (np.clip((canvas.ys - 8) * 3 // 4, 0, 2) == index), 0.62 + 0.15 * (ramp == "whitewash") - 0.15 * (canvas.xs > 10), ramp, FACADE_NORMAL, height)
    cord = np.zeros(canvas.xs.shape, bool)
    for end_x, end_y in ((5, 34), (8, 41)):                                                 # la cordelière et ses glands
        strand, along = segment(canvas, 9, 11, end_x, end_y, 0.55)
        cord |= strand
        tassel = (np.abs(canvas.xs + 0.5 - end_x) < 0.8 + 1.4 * np.clip((canvas.ys - end_y) / 5, 0, 1)) & (canvas.ys > end_y) & (canvas.ys <= end_y + 6)
        shaded(canvas, tassel, 0.85 - 0.35 * span(canvas, end_x, 2.2) - 0.1 * ((canvas.xs + 1) % 2), BRASS, FACADE_NORMAL, height)
        dot(canvas, end_x, end_y + 1, RAMPS["oilskin"][1])
    canvas.paint(cord, to_ramp(0.8 - 0.3 * ((canvas.ys % 2) == 0), RAMPS["oilskin"]))
    finish(canvas, foot)
    outline(canvas, opaque(canvas))


def mayor_portrait(canvas):
    """Le portrait de M. le maire dans son cadre doré à perles : le fond brun du peintre, le visage éclairé de
    gauche, les favoris blancs et la moustache, l'habit noir, l'écharpe tricolore en travers ; un cartel en bas."""
    bottom = canvas.height_px - 1
    frame = box(canvas, 1, 1, 30, bottom - 1)
    rim = np.minimum.reduce([canvas.xs - 1, 30 - canvas.xs, canvas.ys - 1, bottom - 1 - canvas.ys])
    beads = ((canvas.xs + canvas.ys) % 3 == 0) & (rim == 2)
    gold = 0.72 - 0.3 * ((canvas.xs > 26) | (canvas.ys > bottom - 5)) + 0.18 * ((canvas.xs < 5) | (canvas.ys < 5)) + 0.18 * beads - 0.25 * (rim == 3)
    shaded(canvas, frame, gold + 0.08 * (noise_2d(canvas, 1, 1, 2100) - 0.5), ("oilskin", "buttercup"), FACADE_NORMAL, 3, 0.4 + 0.3 * (rim == 1))
    painting = box(canvas, 5, 5, 26, bottom - 5)
    backdrop = 0.25 + 0.3 * np.clip(1 - np.hypot(canvas.xs - 12, canvas.ys - 12) / 18, 0, 1) + 0.06 * (fbm(canvas, 4, 4, 2101) - 0.5)
    shaded(canvas, painting, backdrop, ("work_brown", "felt"), FACADE_NORMAL, 2, 0.4)
    coat = painting & (ellipse(canvas, 15.5, bottom - 3, 10, 13))
    shaded(canvas, coat, 0.38 - 0.2 * span(canvas, 15.5, 10) + 0.05 * (noise_2d(canvas, 1, 1, 2102) - 0.5), ("navy_wool", "eye"), FACADE_NORMAL, 2, 0.5)
    shirt = painting & (np.abs(canvas.xs + 0.5 - 15.5) < 3 - 0.3 * (canvas.ys - 22)) & (canvas.ys >= 21) & (canvas.ys <= 27)
    shaded(canvas, shirt, 0.85 - 0.2 * (canvas.xs > 15), "whitewash", FACADE_NORMAL, 2)
    canvas.paint(box(canvas, 15, 22, 16, 23), RAMPS["tar"][1])
    sash = painting & (np.abs((canvas.ys - 22) - (canvas.xs - 7) * 0.9) < 2.4) & (canvas.ys >= 21)
    band = np.clip(((canvas.ys - 22) - (canvas.xs - 7) * 0.9 + 2.4) / 4.8 * 3, 0, 2.99).astype(int)
    for index, ramp in enumerate(TRICOLOUR):
        shaded(canvas, sash & coat & (band == index), 0.66 - 0.2 * span(canvas, 15.5, 10) + 0.12 * (ramp == "whitewash"), ramp, FACADE_NORMAL, 2)
    head = ellipse(canvas, 15.5, 14.5, 4.6, 5.6)
    shaded(canvas, head, 0.7 - 0.35 * span(canvas, 15, 4.6) - 0.15 * (canvas.ys > 17), "skin", FACADE_NORMAL, 2)
    hair = head & (np.abs(canvas.xs + 0.5 - 15.5) > 3) & (canvas.ys >= 11)                  # les favoris blancs
    hair |= ellipse(canvas, 15.5, 19, 3.4, 2.2) & (canvas.ys >= 19)
    shaded(canvas, hair, 0.78 - 0.35 * span(canvas, 15.5, 5), "hair_white", FACADE_NORMAL, 2)
    canvas.paint(head & (canvas.ys == 10) & (np.abs(canvas.xs + 0.5 - 14) < 2), RAMPS["skin"][5])    # le crâne qui luit
    moustache = box(canvas, 13, 17, 18, 17) | box(canvas, 12, 18, 13, 18) | box(canvas, 18, 18, 19, 18)
    canvas.paint(moustache, to_ramp(0.8 - 0.35 * (canvas.xs > 15), RAMPS["hair_white"]))
    for eye_x in (14, 17):
        dot(canvas, eye_x, 14, RAMPS["eye"][1])
    dot(canvas, 15, 16, RAMPS["skin"][1])
    canvas.paint(box(canvas, 13, 12, 14, 12) | box(canvas, 17, 12, 18, 12), RAMPS["hair_white"][2])
    cartel = box(canvas, 11, bottom - 4, 20, bottom - 2)
    shaded(canvas, cartel, 0.85 - 0.4 * span(canvas, 15.5, 5), BRASS, FACADE_NORMAL, 3)
    canvas.paint(cartel & (canvas.ys == bottom - 3) & (canvas.xs % 2 == 1) & (canvas.xs > 11) & (canvas.xs < 20), RAMPS["oilskin"][1])
    canvas.paint(segment(canvas, 15.5, 0, 6, 2, 0.5)[0] | segment(canvas, 15.5, 0, 25, 2, 0.5)[0], RAMPS["oilskin"][2])
    finish(canvas, bottom, warmth=0.04, coolness=0.05)
    outline(canvas, opaque(canvas))


PIECES = [
    Piece("archive_shelves", 2, 2.5, 0, 2.44, False, archive_shelves),
    Piece("council_table", 4, 2, 0, 1.94, False, council_table),
    Piece("flag_stand", 1, 2.75, 0, 2.69, False, flag_stand),
    wall_hung("mayor_portrait", 1, 1.25, 0.6, mayor_portrait),
]
