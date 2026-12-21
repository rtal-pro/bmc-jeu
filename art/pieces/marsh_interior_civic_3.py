"""Les meubles des lieux publics du marais (lot 6, D31), suite : l'école (la classe en bas, la bibliothèque en haut).
Les outils communs sont dans pieces/marsh_interior_civic.py ; mêmes règles.
"""
import numpy as np
from kit.canvas import fbm, noise_2d, outline, to_ramp
from kit.charter import RAMPS
from kit.finish import finish
from kit.furniture import block, standing, wood
from kit.house_parts import FACADE_NORMAL, UP, box, dot
from pieces import Piece
from pieces.interior_furniture import foot_of, opaque
from pieces.interior_room import wall_hung
from pieces.marsh_interior_civic import (BRASS, DARK_WOODS, cast_shadow, chair_back, ellipse, inkwell, paper, raised_panels, round_normal,
                                         rounded, segment, shaded, span, warm_light, write)

SCHOOL_WOODS = ("oak", "straw")            # le chêne blond et ciré des meubles de classe
SLOPE_NORMAL = np.array([0.0, 0.55, 0.83])  # un pupitre en pente, tourné vers l'élève (le sud) et vers le ciel
IRON = ("tar", "glazed")                    # la fonte noire, à reflets bleus
CHALK = RAMPS["chalk"][6]


def slate_board(canvas, x0, y0, x1, y1, text, foot):
    """Une ardoise d'écolier dans son cadre de bois blanc, écrite à la craie."""
    frame = box(canvas, x0, y0, x1, y1)
    wood(canvas, frame, 0.82 - 0.2 * (canvas.xs - x0) / max(x1 - x0, 1), x0 * 7, SLOPE_NORMAL, standing(canvas, foot), True, SCHOOL_WOODS, 0.3)
    inner = box(canvas, x0 + 1, y0 + 1, x1 - 1, y1 - 1)
    shaded(canvas, inner, 0.3 + 0.08 * (fbm(canvas, 3, 3, x0) - 0.5) - 0.06 * (canvas.xs - x0) / max(x1 - x0, 1), ("slate", "glazed"), SLOPE_NORMAL, standing(canvas, foot), 0.3)
    write(canvas, text, x0 + 2, y0 + 1, RAMPS["chalk"][5])
    return frame


def school_desks(canvas):
    """Le pupitre double à banc : le plat aux deux encriers de porcelaine et la rainure du porte-plume, la pente
    cirée où sont posées deux ardoises écrites et leur éponge, le casier aux cahiers, le banc, la fonte des côtés."""
    foot = foot_of(canvas)
    height = standing(canvas, foot)
    for side_x in (2, 58):                                                                   # les côtés de fonte
        frame = box(canvas, side_x, 22, side_x + 3, foot) & ~(box(canvas, side_x + 1, 27, side_x + 2, 31) | box(canvas, side_x + 1, 40, side_x + 2, foot - 2))
        frame |= segment(canvas, side_x + 1.5, 31, side_x + 1.5, 39, 0.7)[0]
        shaded(canvas, frame, 0.45 - 0.2 * (canvas.xs > side_x + 1) - 0.15 * (side_x > 30), IRON, FACADE_NORMAL, height, 0.4)
    flat = box(canvas, 3, 7, 60, 10)
    wood(canvas, flat, 0.88 - 0.15 * canvas.xs / 63, 2200, UP, foot - 7, True, SCHOOL_WOODS)
    canvas.paint(box(canvas, 3, 10, 60, 10), to_ramp(0.3 - 0.1 * canvas.xs / 63, RAMPS["oak"]))     # la charnière du pupitre
    canvas.paint(box(canvas, 22, 9, 41, 9), RAMPS["oak"][2])                                 # la rainure du porte-plume
    canvas.paint(box(canvas, 24, 8, 33, 8), RAMPS["tar"][2])
    dot(canvas, 34, 8, RAMPS["oilskin"][4])
    for well_x in (13, 50):                                                                  # les encriers de porcelaine
        canvas.paint(ellipse(canvas, well_x, 8.5, 2.4, 1.5), to_ramp(0.9, RAMPS["whitewash"]))
        canvas.paint(ellipse(canvas, well_x, 8.6, 1.3, 0.8), RAMPS["navy_wool"][1])
    slope = box(canvas, 3, 11, 60, 21)
    wood(canvas, slope, 0.62 - 0.14 * (canvas.ys - 11) / 10 - 0.12 * canvas.xs / 63, 2201, SLOPE_NORMAL, foot - 15, True, ("oak", "wood"), 0.3)
    ink_stain = slope & (np.hypot(canvas.xs - 44, (canvas.ys - 19) * 1.5) < 2.2) & (noise_2d(canvas, 1, 1, 2202) > 0.3)
    canvas.paint(ink_stain, RAMPS["navy_wool"][2])
    things = slate_board(canvas, 7, 12, 22, 19, "2+3", foot) | slate_board(canvas, 31, 13, 46, 20, "ABC", foot)
    pencil = segment(canvas, 50, 18, 57, 13, 0.6)[0]
    canvas.paint(pencil, to_ramp(0.6, RAMPS["shutter_red"]))
    dot(canvas, 57, 13, RAMPS["sand"][3])
    things |= pencil
    cast_shadow(canvas, things, slope)
    lip = box(canvas, 3, 22, 60, 24)
    wood(canvas, lip, 0.5 - 0.2 * (canvas.ys - 22) / 2 - 0.1 * canvas.xs / 63, 2204, FACADE_NORMAL, height, True, SCHOOL_WOODS)
    cubby = box(canvas, 6, 25, 57, 29)                                                       # le casier aux cahiers
    canvas.paint(cubby, to_ramp(0.15 + 0.1 * (canvas.ys - 25) / 4, RAMPS["cave_dark"]))
    for left, ramp in ((8, "shutter_blue"), (14, "shell"), (20, "fern"), (34, "pack_red"), (40, "linen"), (46, "shutter_blue")):
        book = box(canvas, left, 27, left + 4, 29)
        shaded(canvas, book, 0.65 - 0.25 * (canvas.ys > 27), ramp, FACADE_NORMAL, height)
        canvas.paint(book & (canvas.ys == 28) & (canvas.xs > left), RAMPS["linen"][5])
    canvas.paint(box(canvas, 31, 25, 32, 29), RAMPS["oak"][2])
    canvas.paint(segment(canvas, 9, 19, 10, 25, 0.5)[0], RAMPS["linen"][4])                      # l'éponge pendue à l'ardoise
    sponge = ellipse(canvas, 10.5, 27, 2.4, 2)
    shaded(canvas, sponge, 0.8 - 0.3 * (canvas.xs > 10) - 0.2 * (noise_2d(canvas, 1, 1, 2203) > 0.6), ("buttercup", "straw"), FACADE_NORMAL, height, 0.4)
    seat = box(canvas, 4, 32, 59, 35)                                                        # le banc
    wood(canvas, seat, 0.8 - 0.1 * (canvas.ys - 32) / 3 - 0.12 * canvas.xs / 63, 2205, UP, foot - 32, True, SCHOOL_WOODS)
    canvas.paint(box(canvas, 4, 32, 59, 32), RAMPS["straw"][4])
    edge = box(canvas, 4, 36, 59, 38)
    wood(canvas, edge, 0.45 - 0.15 * (canvas.ys - 36) / 2 - 0.1 * canvas.xs / 63, 2206, FACADE_NORMAL, height, True, SCHOOL_WOODS)
    rail = box(canvas, 5, foot - 3, 58, foot - 2)
    shaded(canvas, rail, 0.4 - 0.15 * span(canvas, 31, 27), IRON, FACADE_NORMAL, height, 0.4)
    finish(canvas, foot)
    outline(canvas, opaque(canvas))


def teacher_desk(canvas):
    """Le bureau du maître sur son estrade : la chaise derrière, le bureau à tiroir et panneaux, la pile de livres,
    la cloche de laiton à manche de bois, l'encrier, la règle, et la pomme rouge d'un élève."""
    foot = foot_of(canvas)
    height = standing(canvas, foot)
    chair_back(canvas, 24, 39, 10, 28, 2210, foot, pad="", ramps=SCHOOL_WOODS)
    platform = box(canvas, 0, 46, 63, 54)                                                    # l'estrade
    wood(canvas, platform, 0.62 - 0.12 * canvas.xs / 63 + 0.06 * ((canvas.ys - 46) % 3 == 0), 2211, UP, 8, True, ("oak", "wood"))
    riser = box(canvas, 0, 55, 63, foot)
    wood(canvas, riser, 0.4 - 0.12 * canvas.xs / 63 - 0.12 * ((canvas.xs % 8) == 0), 2212, FACADE_NORMAL, height, False, ("oak", "wood"))
    canvas.paint(box(canvas, 0, 55, 63, 55), to_ramp(0.9 - 0.2 * canvas.xs / 63, RAMPS["oak"]))
    desk = block(canvas, 5, 26, 58, 51, 7, 2213, ramps=DARK_WOODS, front=0.4, lid=0.74)
    raised_panels(canvas, 6, 57, 37, 48, 3, 2214, height, DARK_WOODS, 0.42)
    drawer = box(canvas, 7, 33, 56, 35)
    wood(canvas, drawer, 0.5, 2215, FACADE_NORMAL, height, True, DARK_WOODS)
    canvas.paint(box(canvas, 29, 34, 34, 34), to_ramp(0.8 - 0.4 * span(canvas, 31.5, 3), RAMPS["oilskin"]))
    things = np.zeros(canvas.xs.shape, bool)
    for index, (ramp, inset) in enumerate((("shutter_green", 0), ("pack_red", 1), ("shutter_blue", 0), ("wash_ochre", 2))):
        bottom = 30 - index * 3                                                              # la pile de livres
        book = box(canvas, 7 + inset, bottom - 2, 20 - inset + (index == 3), bottom)
        shaded(canvas, book, 0.7 - 0.3 * (canvas.ys == bottom) - 0.2 * span(canvas, 13.5, 7), ramp, FACADE_NORMAL, height)
        canvas.paint(book & (canvas.ys == bottom - 1) & (canvas.xs > 8 + inset) & (canvas.xs < 19 - inset), RAMPS["linen"][5])
        canvas.paint(book & (canvas.xs == 9 + inset), RAMPS["oilskin"][4])
        things |= book
    handle = box(canvas, 26, 14, 27, 21) | ellipse(canvas, 26.5, 13.5, 1.8, 1.6)              # la cloche
    wood(canvas, handle, 0.7 - 0.3 * (canvas.xs > 26), 2216, FACADE_NORMAL, height, False, ("wood", "oak"))
    bell = (np.abs(canvas.xs + 0.5 - 27) < 2 + 3 * np.clip((canvas.ys - 22) / 8, 0, 1) ** 1.5) & (canvas.ys >= 22) & (canvas.ys <= 30)
    position = np.clip((canvas.xs + 0.5 - 27) / (2 + 3 * np.clip((canvas.ys - 22) / 8, 0, 1) ** 1.5), -1, 1)
    shaded(canvas, bell, rounded(position, 0.55, 0.35), BRASS, round_normal(position), height, 0.25)
    canvas.paint(bell & (canvas.ys == 30), RAMPS["oilskin"][1])
    things |= handle | bell
    things |= inkwell(canvas, 38, 30, foot)
    ruler = box(canvas, 36, 31, 55, 31)
    canvas.paint(ruler, to_ramp(0.85, RAMPS["straw"]))
    canvas.paint(ruler & (canvas.xs % 2 == 0), RAMPS["oak"][2])
    things |= ruler
    apple = ellipse(canvas, 48.5, 26.5, 3.4, 3.1) & ~ellipse(canvas, 48.5, 23.2, 1, 0.8)
    position = span(canvas, 48.5, 3.4)
    shaded(canvas, apple, rounded(position, 0.6, 0.35) - 0.15 * (canvas.ys > 27), ("pack_red", "geranium"), round_normal(position), height, 0.5)
    dot(canvas, 47, 25, RAMPS["buttercup"][5])
    canvas.paint(box(canvas, 48, 21, 48, 23), RAMPS["bark"][1])
    canvas.paint(box(canvas, 49, 21, 50, 21) | box(canvas, 50, 20, 51, 20), RAMPS["fern"][2])
    things |= apple
    cast_shadow(canvas, things, desk & (canvas.ys <= 32))
    finish(canvas, foot)
    outline(canvas, opaque(canvas))


def blackboard(canvas):
    """Le tableau noir : le cadre de chêne, l'ardoise verte où traînent les coups d'éponge, la date, une phrase en
    écriture liée, une addition posée et sa barre, une maison dessinée ; sur l'auget, les craies et l'éponge."""
    bottom = canvas.height_px - 1
    frame = box(canvas, 0, 0, 63, 31)
    wood(canvas, frame, 0.7 - 0.25 * canvas.xs / 63 - 0.15 * (canvas.ys > 28), 2220, FACADE_NORMAL, 6, True, SCHOOL_WOODS)
    canvas.paint(box(canvas, 0, 0, 63, 0), RAMPS["straw"][4])
    board = box(canvas, 3, 3, 60, 29)
    smudge = fbm(canvas, 10, 6, 2221)
    shaded(canvas, board, 0.28 + 0.22 * np.clip(smudge - 0.45, 0, 1) - 0.06 * canvas.xs / 63 - 0.08 * (canvas.ys < 5), ("rush", "boat_green"), FACADE_NORMAL, 5, 0.35)
    write(canvas, "LUNDI", 6, 5, RAMPS["chalk"][5])
    for line_y, right in ((13, 34), (18, 29)):                                               # l'écriture liée
        cursive = board & (np.abs(canvas.ys - line_y - np.round(1.2 * np.sin(canvas.xs * 1.4))) < 0.6) & (canvas.xs >= 6) & (canvas.xs <= right)
        cursive &= noise_2d(canvas, 4, 1, line_y) > 0.25
        canvas.paint(cursive, RAMPS["chalk"][5])
        canvas.paint(cursive & (canvas.xs % 5 == 0), CHALK)
    write(canvas, "125", 44, 5, CHALK)                                                       # l'addition posée
    write(canvas, "+", 39, 11, CHALK)
    write(canvas, "37", 48, 11, CHALK)
    canvas.paint(box(canvas, 39, 17, 56, 17), RAMPS["chalk"][5])
    write(canvas, "162", 44, 19, RAMPS["buttercup"][4])
    house = segment(canvas, 8, 25.5, 13, 21.5, 0.5)[0] | segment(canvas, 13, 21.5, 18, 25.5, 0.5)[0]
    house |= (box(canvas, 9, 25, 17, 28) & ~box(canvas, 10, 26, 16, 27)) | box(canvas, 12, 27, 13, 28)
    canvas.paint(house & board, RAMPS["chalk"][5])
    sun = np.abs(np.hypot(canvas.xs + 0.5 - 23, canvas.ys + 0.5 - 23) - 1.8) < 0.6
    canvas.paint(sun, RAMPS["buttercup"][4])
    ledge = box(canvas, 1, 31, 62, 33)                                                       # l'auget
    wood(canvas, ledge, 0.85 - 0.2 * canvas.xs / 63, 2222, UP, 5, True, SCHOOL_WOODS)
    lip = box(canvas, 1, 34, 62, 36)
    wood(canvas, lip, 0.45 - 0.15 * canvas.xs / 63, 2223, FACADE_NORMAL, 4, True, SCHOOL_WOODS)
    for bracket_x in (5, 56):
        wood(canvas, box(canvas, bracket_x, 37, bracket_x + 2, bottom) & (canvas.ys - 37 <= bracket_x + 2 - canvas.xs + 1), 0.35, 2224, FACADE_NORMAL, 3, True, SCHOOL_WOODS)
    for left, length, ramp in ((10, 5, "whitewash"), (17, 3, "whitewash"), (22, 4, "buttercup"), (28, 3, "thrift")):
        chalk_stick = box(canvas, left, 32, left + length - 1, 33)
        shaded(canvas, chalk_stick, 0.9 - 0.25 * (canvas.ys == 33), ramp, UP, 6)
    canvas.paint(box(canvas, 8, 33, 34, 33) & (noise_2d(canvas, 1, 1, 2225) > 0.7), RAMPS["chalk"][4])
    sponge = box(canvas, 44, 29, 53, 33)
    shaded(canvas, sponge, 0.72 - 0.25 * span(canvas, 48.5, 5) - 0.2 * (noise_2d(canvas, 1, 1, 2226) > 0.65) + 0.15 * (canvas.ys == 29), ("buttercup", "straw"), UP, 7, 0.4)
    canvas.paint(box(canvas, 44, 32, 53, 33), RAMPS["oak"][2])
    finish(canvas, bottom, warmth=0.04, coolness=0.05)
    outline(canvas, opaque(canvas))


# La France de la carte murale, en fraction du cadre de la carte (x vers l'est, y vers le sud), de Dunkerque, dans le
# sens des aiguilles d'une montre ; ses fleuves, de la source à l'embouchure ; ses montagnes (centre, rayon, force).
FRANCE = ((0.52, 0.0), (0.62, 0.06), (0.75, 0.12), (0.88, 0.18), (0.96, 0.24), (0.92, 0.4), (0.86, 0.48), (0.9, 0.6), (0.88, 0.72),
          (0.97, 0.82), (0.86, 0.86), (0.74, 0.88), (0.62, 0.86), (0.56, 0.92), (0.55, 1.0), (0.4, 0.97), (0.26, 0.93), (0.22, 0.88),
          (0.27, 0.72), (0.26, 0.62), (0.2, 0.55), (0.18, 0.47), (0.08, 0.42), (0.0, 0.36), (0.06, 0.3), (0.2, 0.28), (0.26, 0.3),
          (0.28, 0.2), (0.31, 0.18), (0.36, 0.22), (0.44, 0.16), (0.46, 0.08))
RIVERS = (((0.6, 0.4), (0.53, 0.3), (0.36, 0.22)), ((0.62, 0.68), (0.57, 0.45), (0.4, 0.46), (0.18, 0.47)),
          ((0.86, 0.5), (0.74, 0.58), (0.73, 0.87)), ((0.52, 0.7), (0.4, 0.75), (0.27, 0.66)))
MOUNTAINS = (((0.88, 0.68), 0.12, 1.0), ((0.4, 0.95), 0.12, 0.9), ((0.55, 0.65), 0.12, 0.6), ((0.86, 0.38), 0.08, 0.5))


def inside(canvas, polygon, left, top, size):
    """Les points de la toile dans le polygone (en fraction d'un carré de `size` points en left, top) : le compte des
    croisements d'une demi-droite."""
    unit_x, unit_y = (canvas.xs + 0.5 - left) / size, (canvas.ys + 0.5 - top) / size
    crossings = np.zeros(canvas.xs.shape, bool)
    for (u0, v0), (u1, v1) in zip(polygon, polygon[1:] + polygon[:1]):
        straddles = (v0 > unit_y) != (v1 > unit_y)
        crossings ^= straddles & (unit_x < u0 + (unit_y - v0) * (u1 - u0) / (v1 - v0 + 1e-9))
    return crossings


def school_map(canvas):
    """La carte de France pendue au mur par sa cordelette : la baguette du haut et celle du bas, le titre, la mer bleue,
    les plaines vertes, les montagnes brunes (Alpes, Pyrénées, Massif central), les fleuves, Paris en rouge, la Corse."""
    bottom = canvas.height_px - 1
    canvas.paint(segment(canvas, 16, 0.5, 3, 3.5, 0.5)[0] | segment(canvas, 16, 0.5, 29, 3.5, 0.5)[0], RAMPS["oak"][2])
    dot(canvas, 15, 0, RAMPS["iron"][2])
    sheet = box(canvas, 2, 6, 29, 34)
    paper(canvas, sheet, 0.86 - 0.1 * canvas.xs / 31 - 0.05 * (canvas.ys - 6) / 28, 2230, 3, FACADE_NORMAL, ("linen", "whitewash"), 0.4)
    write(canvas, "FRANCE", 4, 7, RAMPS["navy_wool"][2], step=1)
    sea = box(canvas, 3, 13, 28, 33)
    shaded(canvas, sea, 0.7 + 0.06 * (noise_2d(canvas, 3, 3, 2231) - 0.5) - 0.1 * canvas.xs / 31, ("fall", "glass"), FACADE_NORMAL, 3, 0.4)
    left, top, size = 6, 13, 20
    land = inside(canvas, FRANCE, left, top, size) | ellipse(canvas, left + 0.99 * size, top + 0.93 * size, 0.9, 1.5)
    unit_x, unit_y = (canvas.xs + 0.5 - left) / size, (canvas.ys + 0.5 - top) / size
    relief = np.max([force * np.clip(1 - np.hypot(unit_x - cu, unit_y - cv) / radius, 0, 1) for (cu, cv), radius, force in MOUNTAINS], axis=0)
    shaded(canvas, land, 0.75 - 0.35 * relief + 0.05 * (noise_2d(canvas, 1, 1, 2232) - 0.5), ("meadow_warm", "wash_ochre", "earth"), FACADE_NORMAL, 3, np.clip(relief * 1.3, 0, 1))
    coast = land & ~(np.roll(land, 1, 0) & np.roll(land, -1, 0) & np.roll(land, 1, 1) & np.roll(land, -1, 1))
    canvas.paint(coast, RAMPS["fen_warm"][3])
    for river in RIVERS:
        for (u0, v0), (u1, v1) in zip(river, river[1:]):
            canvas.paint(segment(canvas, left + u0 * size, top + v0 * size, left + u1 * size, top + v1 * size, 0.5)[0] & land, RAMPS["shutter_blue"][2])
    dot(canvas, left + round(0.53 * size), top + round(0.3 * size), RAMPS["pack_red"][3])
    for rod_y in (3, 35):                                                                    # les deux baguettes
        rod = box(canvas, 1, rod_y, 30, rod_y + 2)
        wood(canvas, rod, 0.8 - 0.35 * (canvas.ys - rod_y) / 2 - 0.12 * canvas.xs / 31, 2233 + rod_y, FACADE_NORMAL, 4, True, ("wood", "oak"))
        for knob_x in (0, 31):
            canvas.paint(box(canvas, knob_x, rod_y, knob_x, rod_y + 2), to_ramp(0.6 - 0.2 * (knob_x > 0), RAMPS["shutter_red"]))
    finish(canvas, bottom, warmth=0.04, coolness=0.05)
    outline(canvas, opaque(canvas))


# Les continents du globe : (longitude, latitude) du centre en radians, demi-largeur, demi-hauteur.
CONTINENTS = (((0.35, 0.1), 0.45, 0.55), ((0.25, -0.45), 0.3, 0.35), ((0.3, 0.85), 0.45, 0.25), ((-1.05, -0.35), 0.32, 0.55),
              ((-1.5, 0.75), 0.5, 0.35), ((1.3, 0.75), 0.6, 0.3), ((0.75, 0.45), 0.25, 0.2))


def globe(canvas):
    """Le globe terrestre sur son pied tourné : la mer bleue, les continents verts et ocre (l'Afrique, l'Europe, les
    Amériques au bord), les méridiens et l'équateur, le méridien de laiton qui le tient, le reflet de la fenêtre."""
    foot = foot_of(canvas)
    height = standing(canvas, foot)
    base = ellipse(canvas, 16, foot - 3, 9, 3.2)
    wood(canvas, base, 0.7 - 0.35 * span(canvas, 16, 9) - 0.2 * (canvas.ys > foot - 3), 2240, UP, 4, True, ("wood", "oak"))
    column = box(canvas, 14, 30, 17, foot - 5) & (np.abs(canvas.xs + 0.5 - 16) < 1.4 + 0.9 * ((canvas.ys - 30) % 6 < 2))
    wood(canvas, column, 0.7 - 0.35 * span(canvas, 16, 2), 2241, FACADE_NORMAL, height, False, ("wood", "oak"))
    cx, cy, radius = 15.5, 17, 11
    meridian = (np.abs(np.hypot(canvas.xs + 0.5 - cx, canvas.ys + 0.5 - cy) - (radius + 1.6)) < 0.9) & (canvas.xs + 0.5 > cx - 4 + 0.3 * (canvas.ys - cy))
    shaded(canvas, meridian, 0.75 - 0.3 * (canvas.ys > cy) - 0.15 * (canvas.xs > cx + 8), BRASS, FACADE_NORMAL, height, 0.25)
    nx, ny = (canvas.xs + 0.5 - cx) / radius, (canvas.ys + 0.5 - cy) / radius
    sphere = nx ** 2 + ny ** 2 < 1
    nz = np.sqrt(np.clip(1 - nx ** 2 - ny ** 2, 0, 1))
    tilt = 0.4                                                                               # l'axe penché de 23 degrés
    ax, ay = nx * np.cos(tilt) - ny * np.sin(tilt), nx * np.sin(tilt) + ny * np.cos(tilt)
    longitude, latitude = np.arctan2(ax, nz) + 0.2, -np.arcsin(np.clip(ay, -1, 1))
    lit = np.clip(-0.55 * nx - 0.6 * ny + 0.55 * nz, 0, 1)
    land = np.zeros(canvas.xs.shape, bool)
    for (lon, lat), half_lon, half_lat in CONTINENTS:
        land |= ((longitude - lon) / half_lon) ** 2 + ((latitude - lat) / half_lat) ** 2 < 1 + 0.5 * (noise_2d(canvas, 2, 2, int(lon * 10) + 50) - 0.5)
    normal = np.stack([nx, ny, nz], -1)
    shaded(canvas, sphere, 0.2 + 0.7 * lit, ("boat_blue", "sea"), normal, height, 0.2)
    desert = (latitude > 0.05) & (latitude < 0.5) & (np.abs(longitude - 0.4) < 0.4)
    shaded(canvas, sphere & land, 0.25 + 0.65 * lit, ("meadow_warm", "wash_ochre"), normal, height, 0.15 + 0.7 * desert)
    grid = sphere & ~land & ((np.abs(latitude) < 0.04) | (np.abs(((longitude + 0.2) % 0.52) - 0.26) < 0.02))
    canvas.paint(grid, to_ramp(0.55 + 0.3 * lit, RAMPS["boat_blue"]))
    canvas.paint(ellipse(canvas, 11, 11.5, 1.8, 1.2), RAMPS["glass"][5])
    dot(canvas, 10, 11, RAMPS["whitewash"][6])
    for pin_y in (cy - radius - 2, cy + radius + 1):
        canvas.paint(box(canvas, int(cx) - 1 + (pin_y > cy) * 2, pin_y, int(cx) + (pin_y > cy) * 2, pin_y + 1), RAMPS["buttercup"][4])
    finish(canvas, foot)
    outline(canvas, opaque(canvas))


def coat_rack(canvas):
    """Le portemanteau de la classe : le fût tourné sur ses pieds, les patères ; une pèlerine bleue doublée de rouge
    pendue par sa capuche, un cartable de cuir à boucles pendu par sa courroie, un béret sur le pommeau, un second
    cartable posé par terre."""
    foot = foot_of(canvas)
    height = standing(canvas, foot)
    for end_x in (4, 27, 15.5):                                                              # les pieds
        leg = segment(canvas, 15.5, foot - 9, end_x, foot, 1.3)[0]
        wood(canvas, leg, 0.6 - 0.25 * (end_x > 16), 2250, FACADE_NORMAL, height, False, ("wood", "oak"))
    pole = box(canvas, 14, 6, 17, foot - 6)
    turned = 0.15 * ((canvas.ys % 14) < 2)
    wood(canvas, pole, 0.72 - 0.35 * (canvas.xs - 14) / 3 + turned, 2251, FACADE_NORMAL, height, False, ("wood", "oak"))
    for start, end in (((14, 10), (9, 8)), ((17, 10), (23, 8)), ((14, 16), (10, 14)), ((17, 16), (21, 14))):
        hook = segment(canvas, *start, *end, 0.7)[0] | segment(canvas, *end, end[0], end[1] - 2, 0.6)[0]
        shaded(canvas, hook, 0.8 - 0.3 * (end[0] > 15), BRASS, FACADE_NORMAL, height, 0.25)
    flare = np.clip((canvas.ys - 11) / 28, 0, 1)                                             # la pèlerine
    cape = (canvas.xs + 0.5 >= 9.5 - 8.5 * flare) & (canvas.xs + 0.5 <= 12 + 3.5 * flare) & (canvas.ys >= 9) & (canvas.ys <= 39 + 1.5 * np.sin(canvas.xs * 1.2))
    folds = np.sin((canvas.xs + 0.5 - 9.5 + 8.5 * flare) * 1.3)
    shaded(canvas, cape, 0.48 + 0.18 * folds - 0.15 * (canvas.ys - 9) / 30 - 0.1 * (canvas.xs > 9), ("navy_wool", "boat_blue"), np.stack([0.4 * folds, np.ones_like(folds), np.zeros_like(folds)], -1), height, 0.35)
    hood = ellipse(canvas, 10.5, 11, 3.2, 3)
    shaded(canvas, hood, 0.6 - 0.25 * span(canvas, 10.5, 3), ("navy_wool", "boat_blue"), FACADE_NORMAL, height, 0.35)
    canvas.paint(hood & (canvas.ys >= 12) & ~ellipse(canvas, 10, 11, 2.4, 2.2), RAMPS["pack_red"][3])
    for button_y in (18, 23, 28):
        dot(canvas, 12, button_y, RAMPS["buttercup"][4])
    strap = segment(canvas, 23, 7, 19.5, 24, 0.6)[0] | segment(canvas, 23, 7, 28.5, 24, 0.6)[0]       # le cartable pendu
    canvas.paint(strap, RAMPS["work_brown"][2])
    satchel = box(canvas, 18, 24, 30, 37)
    shaded(canvas, satchel, 0.55 - 0.25 * span(canvas, 24, 6) + 0.04 * (noise_2d(canvas, 1, 1, 2252) - 0.5), ("work_brown", "oak"), FACADE_NORMAL, height, 0.5)
    flap = box(canvas, 18, 24, 30, 31) & ~((canvas.ys == 31) & ((canvas.xs == 18) | (canvas.xs == 30)))
    shaded(canvas, flap, 0.7 - 0.3 * span(canvas, 24, 6) - 0.12 * (canvas.ys == 31), ("work_brown", "oak"), FACADE_NORMAL, height, 0.55)
    canvas.paint(flap & ((canvas.ys == 25) | (canvas.xs == 19) | (canvas.xs == 29)) & ((canvas.xs + canvas.ys) % 2 == 0), RAMPS["linen"][3])
    for buckle_x in (21, 26):
        canvas.paint(box(canvas, buckle_x, 30, buckle_x + 1, 33) & ~box(canvas, buckle_x + 1, 31, buckle_x + 1, 32), RAMPS["buttercup"][4])
    beret = ellipse(canvas, 15.5, 4.5, 5, 2.2)
    shaded(canvas, beret, 0.6 - 0.3 * span(canvas, 15.5, 5) - 0.15 * (canvas.ys > 4), ("navy_wool", "eye"), UP, height, 0.3)
    canvas.paint(box(canvas, 15, 1, 15, 2), RAMPS["navy_wool"][2])
    floor_bag = box(canvas, 19, 51, 31, foot)                                                # le cartable par terre
    shaded(canvas, floor_bag, 0.55 - 0.25 * span(canvas, 25, 6) - 0.1 * (canvas.ys > foot - 3), ("pack_red", "work_brown"), FACADE_NORMAL, height, 0.5)
    lid = box(canvas, 19, 51, 31, 55)
    shaded(canvas, lid, 0.7 - 0.3 * span(canvas, 25, 6), ("pack_red", "work_brown"), FACADE_NORMAL, height, 0.45)
    canvas.paint(box(canvas, 24, 55, 26, 57) & ~box(canvas, 25, 56, 25, 56), RAMPS["buttercup"][4])
    canvas.paint(box(canvas, 22, 49, 28, 50) & ~box(canvas, 23, 50, 27, 50), RAMPS["work_brown"][2])
    finish(canvas, foot)
    outline(canvas, opaque(canvas))


def school_stove(canvas):
    """Le poêle de la classe : un haut poêle à ailettes émaillé vert, ses bandeaux nickelés, le dôme et sa pomme, la
    porte à mica où rougeoie le charbon, le tuyau qui monte ; à côté, le seau à charbon et sa pelle."""
    foot = foot_of(canvas)
    height = standing(canvas, foot)
    enamel = ("rush", "boat_green")
    pipe = box(canvas, 13, 0, 17, 14)
    shaded(canvas, pipe, rounded(span(canvas, 15.5, 2.5), 0.42, 0.3) + 0.15 * (canvas.ys % 7 == 0), IRON, round_normal(span(canvas, 15.5, 2.5)), height, 0.5)
    for top_x, bottom_x in ((9, 6), (21, 23)):
        shaded(canvas, segment(canvas, top_x, 53, bottom_x, foot, 1.3)[0], 0.45 - 0.2 * (top_x > 15), IRON, FACADE_NORMAL, height, 0.4)
    body = box(canvas, 6, 20, 24, 52)
    position = span(canvas, 15.5, 9.5)
    fins = (canvas.ys >= 23) & (canvas.ys <= 33)
    shaded(canvas, body, rounded(position, 0.5, 0.3) - 0.18 * (fins & ((canvas.xs % 2) == 1)) + 0.08 * (fins & ((canvas.xs % 2) == 0)), enamel, round_normal(position), height, 0.6)
    for band_y in (21, 34, 50):
        shaded(canvas, body & (np.abs(canvas.ys - band_y) < 1.2), rounded(position, 0.78, 0.3), ("chalk_cool", "whitewash"), round_normal(position), height, 0.3)
    dome = ellipse(canvas, 15.5, 19.5, 10, 5) & (canvas.ys < 20)
    shaded(canvas, dome, 0.62 - 0.35 * span(canvas, 15.5, 10) - 0.15 * (canvas.ys > 17), enamel, UP, height, 0.6)
    knob = ellipse(canvas, 15.5, 13.5, 2.2, 1.8)
    shaded(canvas, knob, 0.85 - 0.45 * span(canvas, 15.5, 2.2), ("chalk_cool", "whitewash"), UP, height, 0.3)
    door = box(canvas, 10, 37, 21, 47)
    shaded(canvas, door, 0.72 - 0.35 * span(canvas, 15.5, 6), ("chalk_cool", "slate"), FACADE_NORMAL, height, 0.4)
    mica = box(canvas, 12, 39, 19, 45) & ~((canvas.ys == 39) & ((canvas.xs == 12) | (canvas.xs == 19)))
    canvas.paint(mica, to_ramp(0.8 - 0.55 * (canvas.ys - 39) / 6 + 0.25 * (noise_2d(canvas, 1, 2, 2260) - 0.5), RAMPS["lamp"]))
    canvas.paint(mica & (canvas.ys >= 43) & (noise_2d(canvas, 1, 1, 2261) > 0.5), RAMPS["shutter_red"][1])
    canvas.paint(box(canvas, 21, 41, 22, 42), RAMPS["chalk_cool"][5])
    warm_light(canvas, 15.5, 44, 12, 0.3)
    scuttle = box(canvas, 23, 50, 31, foot) & (canvas.xs + 0.5 >= 23 + 0.25 * (foot - canvas.ys))       # le seau à charbon
    scuttle |= box(canvas, 22, 50, 31, 52) & (canvas.ys >= 50 + 0.4 * (31 - canvas.xs) - 2)
    shaded(canvas, scuttle, 0.45 - 0.25 * span(canvas, 27, 4) + 0.15 * (canvas.ys == 50), IRON, FACADE_NORMAL, height, 0.4)
    coal = ellipse(canvas, 27, 49.5, 4.2, 1.8) & (noise_2d(canvas, 1, 1, 2262) > 0.2)
    canvas.paint(coal, to_ramp(0.2 + 0.4 * (noise_2d(canvas, 1, 1, 2263) > 0.7), RAMPS["glazed"]))
    shovel = segment(canvas, 29, 50, 30.5, 40, 0.6)[0]
    wood(canvas, shovel, 0.6, 2264, FACADE_NORMAL, height, False, ("wood", "oak"))
    canvas.paint(box(canvas, 30, 38, 31, 39), RAMPS["oak"][4])
    finish(canvas, foot)
    outline(canvas, opaque(canvas) & ~mica)


BOOK_COVERS = ("pack_red", "shutter_blue", "shutter_green", "wash_ochre", "navy_wool", "work_brown", "boat_green", "thrift", "linen")


def library_shelves(canvas):
    """La bibliothèque de l'école : la corniche à plaque de laiton, trois rayons pleins de livres reliés à titres dorés,
    certains penchés, d'autres couchés en pile, et en bas l'armoire à deux portes."""
    foot = foot_of(canvas)
    height = standing(canvas, foot)
    rng = np.random.default_rng(2270)
    back = box(canvas, 3, 7, 60, foot)
    wood(canvas, back, 0.22 + 0.05 * (canvas.xs % 8 == 0), 2271, FACADE_NORMAL, height, False, DARK_WOODS)
    for low, high in ((9, 24), (29, 44), (49, 64)):
        left = 5
        while left < 57:
            if left == 5 + 20 * (low // 20 % 2) + 12 * (low > 40):                         # une pile couchée par rayon
                for layer in range(int(rng.integers(3, 5))):
                    ramp = BOOK_COVERS[int(rng.integers(len(BOOK_COVERS)))]
                    width = int(rng.integers(8, 11))
                    book = box(canvas, left + layer % 2, high - layer * 3 - 2, left + width - layer % 2, high - layer * 3)
                    shaded(canvas, book, 0.68 - 0.3 * (canvas.ys == high - layer * 3) - 0.2 * (canvas.xs - left) / 10, ramp, FACADE_NORMAL, height)
                    canvas.paint(book & (canvas.ys == high - layer * 3 - 1) & (canvas.xs > left + 1 + layer % 2), RAMPS["linen"][3])
                left += 12
                continue
            width, tall = int(rng.integers(2, 4)), int(rng.integers(11, high - low + 1))
            ramp = BOOK_COVERS[int(rng.integers(len(BOOK_COVERS)))]
            lean = rng.random() < 0.1 and left > 8
            if lean:                                                                         # un livre penché
                spine = (np.abs(canvas.xs + 0.5 - (left + 1.5 + 0.35 * (canvas.ys - high))) < width / 2 + 0.3) & (canvas.ys <= high) & (canvas.ys > high - tall)
            else:
                spine = box(canvas, left, high - tall + 1, left + width - 1, high)
            across = (canvas.xs - left) / max(width - 1, 1)
            shaded(canvas, spine, rounded(np.clip(across * 2 - 1, -1, 1), 0.52, 0.22), ramp, FACADE_NORMAL, height)
            for band in (high - tall + 3, high - 3):
                canvas.paint(spine & (canvas.ys == band), to_ramp(0.9 - 0.4 * across, RAMPS["oilskin"]))
            canvas.paint(spine & (canvas.ys == high - tall + 6) & (across > 0) & (across < 1), RAMPS["buttercup"][4])
            left += width + (2 if lean else 0)
        board = box(canvas, 2, high + 1, 61, high + 4)
        wood(canvas, board, 0.78 - 0.35 * (canvas.ys - high - 1) / 3, 2272 + high, UP, foot - high, True, DARK_WOODS)
    raised_panels(canvas, 3, 60, 70, foot - 3, 2, 2273, height, DARK_WOODS, 0.45)
    for knob_x in (30, 33):
        dot(canvas, knob_x, 72, RAMPS["buttercup"][4])
    for side, value in ((box(canvas, 0, 4, 3, foot), 0.62), (box(canvas, 60, 4, 63, foot), 0.36)):
        wood(canvas, side, value, 2274, FACADE_NORMAL, height, False, DARK_WOODS)
    cornice = box(canvas, 0, 0, 63, 6)
    wood(canvas, cornice, 0.82 - 0.1 * canvas.ys - 0.12 * canvas.xs / 63, 2275, FACADE_NORMAL, height, True, DARK_WOODS)
    canvas.paint(box(canvas, 0, 0, 63, 0), RAMPS["oak"][5])
    plate = box(canvas, 18, 0, 45, 6)
    shaded(canvas, plate, 0.6 - 0.3 * span(canvas, 31.5, 13.5) + 0.2 * (canvas.ys == 0), BRASS, FACADE_NORMAL, height, 0.25)
    write(canvas, "LIVRES", 21, 1, RAMPS["oilskin"][1])
    canvas.paint(box(canvas, 0, foot - 1, 63, foot), RAMPS["wood"][1])
    finish(canvas, foot)
    outline(canvas, opaque(canvas))


PIECES = [
    Piece("school_desks", 2, 1.5, 0, 1.44, False, school_desks),
    Piece("teacher_desk", 2, 2, 0, 1.94, False, teacher_desk),
    wall_hung("blackboard", 2, 1.25, 0.65, blackboard),
    wall_hung("school_map", 1, 1.25, 0.6, school_map),
    Piece("globe", 1, 1.5, 0, 1.44, False, globe),
    Piece("coat_rack", 1, 2, 0, 1.94, False, coat_rack),
    Piece("school_stove", 1, 2, 0, 1.94, False, school_stove, lamp=(0.48, -0.6)),
    Piece("library_shelves", 2, 2.5, 0, 2.44, False, library_shelves),
]
