"""Les meubles des lieux publics du marais (lot 6, D31), suite : la chapelle (la nef en bas, la tribune et la cloche en
haut). Les outils communs sont dans pieces/marsh_interior_civic.py ; mêmes règles. La nef regarde l'autel, au nord :
un banc se voit de dos.
"""
import numpy as np
from kit.canvas import fbm, noise_2d, outline, shift, to_ramp
from kit.charter import RAMPS
from kit.finish import finish
from kit.furniture import standing, wood
from kit.house_parts import FACADE_NORMAL, UP, box, dot
from pieces import Piece
from pieces.interior_furniture import foot_of, opaque
from pieces.interior_room import wall_hung
from pieces.marsh_interior_civic import (BRASS, cast_shadow, ellipse, flame, paper, round_normal, rounded, scribble, segment, shaded, span,
                                         warm_light, write)

CHURCH_WOODS = ("wood", "bark")            # le chêne sombre et ciré de la chapelle
STONE = ("sandstone", "chalk_warm")        # la pierre blonde des niches, de l'autel et des remplages
BRONZE = ("earth_red", "oilskin")


def candle(canvas, x, bottom, tall, foot, lit=True):
    """Un cierge de cire blanche, une coulure sur le côté, sa flamme ; rend (le cierge, la flamme)."""
    body = box(canvas, x, bottom - tall, x + 1, bottom)
    shaded(canvas, body, 0.92 - 0.25 * (canvas.xs > x) - 0.1 * (canvas.ys > bottom - 2), ("whitewash", "linen"), FACADE_NORMAL, standing(canvas, foot), 0.5)
    dot(canvas, x, bottom - tall + 2 + tall % 3, RAMPS["linen"][4])
    return body, flame(canvas, x, bottom - tall - 1, 4) if lit else np.zeros(canvas.xs.shape, bool)


def pews(canvas):
    """Un banc d'église vu de dos, comme le voient ceux du rang suivant : les jouées sculptées en arc à trilobe, le
    dossier de planches, la tablette où sont rangés les missels et le chapelet, l'agenouilloir de velours rouge."""
    foot = foot_of(canvas)
    height = standing(canvas, foot)
    back = box(canvas, 5, 13, 90, 31)
    plank = (canvas.ys - 13) // 6
    wood(canvas, back, 0.42 - 0.12 * canvas.xs / 95 + 0.05 * (plank == 1) - 0.1 * ((canvas.ys - 13) % 6 == 5), 2400, FACADE_NORMAL, height, True, CHURCH_WOODS, 0.3)
    canvas.paint(box(canvas, 5, 32, 90, 33), to_ramp(0.2, RAMPS["wood"]))                     # le dessous de l'assise, dans l'ombre
    for peg_x in (20, 47, 75):                                                               # les taquets de l'agenouilloir
        wood(canvas, box(canvas, peg_x, 34, peg_x + 1, 37), 0.3, 2406 + peg_x, FACADE_NORMAL, height, False, CHURCH_WOODS, 0.3)
    rail = box(canvas, 4, 11, 91, 13)
    wood(canvas, rail, 0.82 - 0.15 * canvas.xs / 95 - 0.2 * (canvas.ys == 13), 2401, UP, foot - 11, True, CHURCH_WOODS, 0.3)
    ledge = box(canvas, 6, 25, 89, 27)                                                     # la tablette des missels
    wood(canvas, ledge, 0.72 - 0.15 * canvas.xs / 95 - 0.3 * (canvas.ys == 27), 2402, UP, foot - 25, True, CHURCH_WOODS, 0.3)
    canvas.paint(box(canvas, 6, 28, 89, 28), RAMPS["wood"][0])
    rng = np.random.default_rng(2403)
    things = np.zeros(canvas.xs.shape, bool)
    left = 10
    for index in range(9):
        if index in (2, 6):                                                                  # un missel couché
            book = box(canvas, left, 22, left + 8, 24)
            ramp = ("pack_red", "navy_wool")[index == 6]
            shaded(canvas, book, 0.62 - 0.3 * (canvas.ys == 24) - 0.15 * (canvas.xs - left) / 8, ramp, FACADE_NORMAL, height)
            canvas.paint(book & (canvas.ys == 23) & (canvas.xs > left), RAMPS["buttercup"][4])
            things |= book
            left += 11
            continue
        width, tall = 3, int(rng.integers(7, 10))
        ramp = ("eye", "pack_red", "navy_wool", "work_brown")[int(rng.integers(4))]
        book = box(canvas, left, 25 - tall, left + width - 1, 24)
        shaded(canvas, book, 0.55 - 0.25 * (canvas.xs - left) / 2, ramp, FACADE_NORMAL, height)
        canvas.paint(book & (canvas.ys == 25 - tall), RAMPS["buttercup"][4])                     # la tranche dorée
        canvas.paint(book & (canvas.ys == 27 - tall) & (canvas.xs == left + 1), RAMPS["buttercup"][3])
        things |= book
        left += width + int(rng.integers(0, 3)) + (index == 4) * 8
    rosary = (np.abs(canvas.ys - (28 + 3 * np.sin(np.clip((canvas.xs - 52) / 10, 0, 1) * np.pi))) < 0.6) & (canvas.xs >= 52) & (canvas.xs <= 62) & (canvas.xs % 2 == 0)
    canvas.paint(rosary, RAMPS["whitewash"][4])
    canvas.paint(box(canvas, 57, 31, 57, 33) | box(canvas, 56, 32, 58, 32), RAMPS["buttercup"][3])
    cast_shadow(canvas, things, ledge)
    kneeler = box(canvas, 7, 37, 88, 42)                                                    # l'agenouilloir
    shaded(canvas, kneeler, 0.62 - 0.25 * (canvas.ys - 37) / 5 - 0.12 * canvas.xs / 95 + 0.05 * ((canvas.xs // 3 + canvas.ys) % 2), ("pack_red", "geranium"), UP, 6, 0.3)
    canvas.paint(kneeler & (canvas.ys == 37), RAMPS["geranium"][3])
    canvas.paint(kneeler & (canvas.ys == 42) & (canvas.xs % 3 == 0), RAMPS["buttercup"][3])
    wood(canvas, box(canvas, 7, 43, 88, 44), 0.35, 2404, FACADE_NORMAL, height, True, CHURCH_WOODS)
    for end_x in (0, 90):                                                                    # les jouées sculptées
        end = box(canvas, end_x, 3, end_x + 5, foot) & (canvas.ys >= 3 + 5 * (1 - np.sqrt(np.clip(1 - ((canvas.xs + 0.5 - end_x - 3) / 3) ** 2, 0, 1))))
        tone = 0.6 - 0.22 * (end_x > 45)
        wood(canvas, end, tone - 0.2 * (canvas.xs - end_x) / 5, 2405 + end_x, FACADE_NORMAL, height, False, CHURCH_WOODS, 0.3)
        recess = box(canvas, end_x + 1, 9, end_x + 4, foot - 3) & (canvas.ys >= 9 + 2 * np.abs(canvas.xs + 0.5 - end_x - 3))   # l'arc brisé creusé
        canvas.paint(recess & ~shift(recess, 1, 0), to_ramp(tone - 0.3, RAMPS["wood"]))
        canvas.paint(recess & ~shift(recess, 0, -1) & shift(recess, 1, 0), to_ramp(tone - 0.2, RAMPS["wood"]))
        canvas.paint(recess & ~shift(recess, -1, 0), to_ramp(tone + 0.15, RAMPS["oak"]))
        canvas.paint(end & ~np.roll(end, 1, 0) & (canvas.ys < 9), RAMPS["oak"][4])
    finish(canvas, foot)
    outline(canvas, opaque(canvas))


def altar(canvas):
    """L'autel : la nappe blanche brodée d'or et frangée de dentelle, le devant d'autel rouge au monogramme doré, la
    marche de pierre ; sur le gradin, la croix dorée, quatre chandeliers aux cierges allumés, deux vases de lys."""
    foot = foot_of(canvas)
    height = standing(canvas, foot)
    gradin = box(canvas, 12, 26, 83, 35)                                                     # le gradin
    shaded(canvas, gradin, 0.7 - 0.2 * canvas.xs / 95 - 0.25 * (canvas.ys > 28) + 0.04 * (noise_2d(canvas, 1, 1, 2410) - 0.5), STONE, FACADE_NORMAL, height, 0.3)
    canvas.paint(box(canvas, 12, 26, 83, 27), to_ramp(0.9 - 0.2 * canvas.xs / 95, RAMPS["sandstone"]))
    canvas.paint(box(canvas, 12, 31, 83, 31), RAMPS["buttercup"][3])
    things = np.zeros(canvas.xs.shape, bool)
    flames = np.zeros(canvas.xs.shape, bool)
    for vase_x in (26, 69):                                                                  # les vases de lys
        vase = ellipse(canvas, vase_x, 25, 2.6, 3) | box(canvas, vase_x - 1, 20, vase_x, 22)
        shaded(canvas, vase, rounded(span(canvas, vase_x, 2.6), 0.6, 0.3), BRASS, FACADE_NORMAL, height, 0.25)
        for stem_x, stem_top in ((-3, 11), (0, 8), (3, 12)):
            canvas.paint(segment(canvas, vase_x, 20, vase_x + stem_x, stem_top + 2, 0.5)[0], RAMPS["fern"][1])
            lily = ellipse(canvas, vase_x + stem_x, stem_top, 1.8, 1.6)
            shaded(canvas, lily, 0.95 - 0.3 * (canvas.xs > vase_x + stem_x), ("whitewash", "linen"), FACADE_NORMAL, height, 0.3)
            dot(canvas, vase_x + stem_x, stem_top, RAMPS["buttercup"][4])
            things |= lily
        things |= vase
    for stick_x, tall in ((17, 9), (36, 12), (59, 12), (78, 9)):                             # les chandeliers
        stick = box(canvas, stick_x - 1, 22, stick_x + 1, 30) & (np.abs(canvas.xs + 0.5 - stick_x - 0.5) < 1.2 + 0.8 * ((canvas.ys - 22) % 4 == 0))
        stick |= ellipse(canvas, stick_x + 0.5, 30.5, 3.4, 1.4) | box(canvas, stick_x - 2, 20, stick_x + 3, 21)
        shaded(canvas, stick, 0.8 - 0.4 * span(canvas, stick_x + 0.5, 3) - 0.1 * (canvas.ys > 29), BRASS, FACADE_NORMAL, height, 0.25)
        body, light = candle(canvas, stick_x, 19, tall, foot)
        things |= stick | body
        flames |= light
    cross = box(canvas, 46, 3, 49, 24) | box(canvas, 40, 8, 55, 11)                          # la croix dorée
    for tip_x, tip_y in ((47.5, 2.5), (40, 9.5), (55, 9.5)):
        cross |= ellipse(canvas, tip_x + 0.5, tip_y + 0.5, 2, 2)
    shaded(canvas, cross, 0.75 - 0.4 * span(canvas, 47.5, 8) * 0.5 - 0.3 * ((canvas.xs > 47) & (canvas.ys > 11)) + 0.15 * (canvas.xs == 46), BRASS, FACADE_NORMAL, height, 0.3)
    canvas.paint(box(canvas, 47, 4, 47, 22) | box(canvas, 41, 9, 54, 9), RAMPS["buttercup"][5])
    pedestal = box(canvas, 43, 23, 52, 25) | box(canvas, 41, 26, 54, 28)
    shaded(canvas, pedestal, 0.65 - 0.35 * span(canvas, 47.5, 6) - 0.2 * (canvas.ys == 25), BRASS, FACADE_NORMAL, height, 0.25)
    dot(canvas, 47, 9, RAMPS["geranium"][3])
    things |= cross | pedestal
    cast_shadow(canvas, things, gradin)
    top = box(canvas, 4, 36, 91, 41)                                                         # la nappe sur la table d'autel
    paper(canvas, top, 0.92 - 0.12 * canvas.xs / 95 - 0.1 * (canvas.ys > 39), 2411, foot - 36, UP, ("whitewash", "linen"))
    cloth = box(canvas, 4, 42, 91, 50)
    folds = 0.08 * np.sin(canvas.xs * 0.6)
    paper(canvas, cloth, 0.78 + folds - 0.12 * canvas.xs / 95, 2412, height, FACADE_NORMAL, ("whitewash", "linen"))
    band = cloth & (canvas.ys >= 44) & (canvas.ys <= 46)
    embroidery = ((canvas.xs + 2 * (canvas.ys - 44)) % 6 < 2) | ((canvas.xs - 2 * (canvas.ys - 44)) % 6 < 2)
    canvas.paint(band & embroidery, to_ramp(0.75 - 0.3 * canvas.xs / 95, RAMPS["buttercup"]))
    lace = box(canvas, 4, 51, 91, 53) & (canvas.ys <= 51 + 2 * np.abs(np.sin(canvas.xs * np.pi / 6)))
    canvas.paint(lace, to_ramp(0.9 - 0.15 * canvas.xs / 95, RAMPS["whitewash"]))
    canvas.paint(lace & ((canvas.xs + canvas.ys) % 3 == 0), RAMPS["linen"][3])
    front = box(canvas, 7, 52, 88, 64) & ~lace                                               # le devant d'autel
    shaded(canvas, front, 0.5 - 0.15 * canvas.xs / 95 + 0.06 * (((canvas.xs // 3) + (canvas.ys // 3)) % 2), ("pack_red", "geranium"), FACADE_NORMAL, height, 0.2)
    canvas.paint(front & ((canvas.xs == 9) | (canvas.xs == 86) | (canvas.ys == 63)), RAMPS["buttercup"][3])
    write(canvas, "IHS", 42, 56, RAMPS["buttercup"][4])
    canvas.paint(box(canvas, 46, 54, 46, 55), RAMPS["buttercup"][4])
    for orb_x in (24, 71):
        canvas.paint(np.abs(np.hypot(canvas.xs + 0.5 - orb_x, canvas.ys + 0.5 - 58) - 3) < 0.6, RAMPS["buttercup"][3])
        dot(canvas, orb_x, 57, RAMPS["buttercup"][4])
    step = box(canvas, 2, 65, 93, foot)
    shaded(canvas, step, 0.72 - 0.15 * canvas.xs / 95 - 0.3 * (canvas.ys > 66) + 0.05 * (noise_2d(canvas, 1, 1, 2413) - 0.5), STONE, UP, 3, 0.3)
    canvas.paint(box(canvas, 2, 65, 93, 65), RAMPS["sandstone"][7])
    for light_x in (17, 36, 59, 78):
        warm_light(canvas, light_x + 0.5, 12, 14, 0.3)
    finish(canvas, foot)
    for stick_x, tall in ((17, 9), (36, 12), (59, 12), (78, 9)):
        flames |= flame(canvas, stick_x, 18 - tall, 4)
    outline(canvas, opaque(canvas) & ~flames)


def lectern(canvas):
    """Le lutrin de chêne : le pied tourné sur ses trois griffes, le pupitre en pente, le grand livre ouvert aux
    lettrines rouges, ses signets de soie qui pendent."""
    foot = foot_of(canvas)
    height = standing(canvas, foot)
    for end_x in (5, 26, 15.5):
        claw = segment(canvas, 15.5, foot - 7, end_x, foot, 1.4)[0]
        wood(canvas, claw, 0.6 - 0.25 * (end_x > 16), 2420, FACADE_NORMAL, height, False, CHURCH_WOODS, 0.3)
    column = box(canvas, 13, 27, 18, foot - 6) & (np.abs(canvas.xs + 0.5 - 15.5) < 1.6 + 1.2 * ((canvas.ys - 27) % 7 < 2))
    wood(canvas, column, 0.72 - 0.4 * span(canvas, 15.5, 3), 2421, FACADE_NORMAL, height, False, CHURCH_WOODS, 0.3)
    apron = box(canvas, 7, 24, 24, 29) & (np.abs(canvas.xs + 0.5 - 15.5) < 9 - (canvas.ys - 24) * 0.9)
    wood(canvas, apron, 0.45 - 0.2 * span(canvas, 15.5, 9), 2422, FACADE_NORMAL, height, True, CHURCH_WOODS, 0.3)
    canvas.paint(ellipse(canvas, 15.5, 26, 1.5, 1.2), RAMPS["wood"][0])
    desk = box(canvas, 2, 11, 29, 22)
    wood(canvas, desk, 0.62 - 0.15 * canvas.xs / 31, 2423, np.array([0.0, 0.5, 0.86]), foot - 16, True, CHURCH_WOODS, 0.3)
    lip = box(canvas, 2, 21, 29, 23)
    wood(canvas, lip, 0.5 - 0.15 * canvas.xs / 31 + 0.2 * (canvas.ys == 21), 2424, FACADE_NORMAL, height, True, CHURCH_WOODS, 0.3)
    pages = box(canvas, 4, 8, 27, 20) & ~((canvas.ys == 8) & ((canvas.xs < 6) | (canvas.xs > 25) | (np.abs(canvas.xs - 15.5) < 2)))
    curve = 0.15 * np.clip(1 - np.abs(canvas.xs + 0.5 - 16) / 4, 0, 1)
    paper(canvas, pages, 0.93 - 0.1 * (canvas.xs > 15) - curve, 2425, foot - 14, np.array([0.0, 0.5, 0.86]), ("whitewash", "linen"))
    canvas.paint(pages & (np.abs(canvas.xs + 0.5 - 16) < 0.6), RAMPS["linen"][1])
    canvas.paint(box(canvas, 3, 20, 28, 20), RAMPS["linen"][2])
    for page_x in (6, 18):
        text = pages & (canvas.xs >= page_x) & (canvas.xs <= page_x + 7) & (canvas.ys >= 10) & (canvas.ys <= 19)
        scribble(canvas, text, 2426 + page_x, "tar", 1, 2, 0, 0.65)
        canvas.paint(box(canvas, page_x, 10, page_x + 2, 12), RAMPS["pack_red"][3])          # la lettrine
        dot(canvas, page_x + 1, 11, RAMPS["buttercup"][4])
    for ribbon_x, ramp, length in ((14, "pack_red", 10), (16, "shutter_green", 8), (18, "buttercup", 11)):
        ribbon = box(canvas, ribbon_x, 20, ribbon_x, 20 + length)
        shaded(canvas, ribbon, 0.7 - 0.02 * (canvas.ys - 20), ramp, FACADE_NORMAL, height)
        dot(canvas, ribbon_x, 21 + length, RAMPS[ramp][1])
    finish(canvas, foot)
    outline(canvas, opaque(canvas))


def candle_stand(canvas):
    """Le présentoir des cierges : trois gradins de fer forgé couverts de cierges de toutes les tailles, allumés ou
    consumés, les coulures de cire, le tronc des offrandes à sa fente, le pied en trépied."""
    foot = foot_of(canvas)
    height = standing(canvas, foot)
    iron = ("tar", "glazed")
    for end_x in (4, 27, 15.5):
        shaded(canvas, segment(canvas, 15.5, foot - 8, end_x, foot, 1.1)[0], 0.45 - 0.2 * (end_x > 16), iron, FACADE_NORMAL, height, 0.4)
    post = box(canvas, 14, 20, 17, foot - 6)
    shaded(canvas, post, rounded(span(canvas, 15.5, 2), 0.45, 0.3), iron, round_normal(span(canvas, 15.5, 2)), height, 0.4)
    alms = box(canvas, 10, 22, 21, 30)                                                       # le tronc, entre les gradins
    wood(canvas, alms, 0.6 - 0.25 * span(canvas, 15.5, 6) + 0.15 * (canvas.ys == 22), 2430, FACADE_NORMAL, height, True, CHURCH_WOODS, 0.3)
    canvas.paint(box(canvas, 10, 24, 21, 24) | box(canvas, 10, 29, 21, 29), RAMPS["iron"][2])
    canvas.paint(box(canvas, 13, 22, 18, 22), RAMPS["cave_dark"][1])
    canvas.paint(box(canvas, 15, 26, 16, 27), RAMPS["buttercup"][3])
    dot(canvas, 15, 26, RAMPS["buttercup"][5])
    flames = np.zeros(canvas.xs.shape, bool)
    for tier_y, half, spots in ((19, 10, ((8, 8), (12, 11), (16, 6), (20, 9))),
                                (36, 14, ((4, 0), (9, 0), (14, 0), (19, 0), (24, 0)))):          # les deux gradins
        for candle_x, tall in spots:
            if tall:
                body, light = candle(canvas, candle_x, tier_y - 1, tall, foot, lit=tall != 3)
                flames |= light
            else:                                                                            # un lumignon dans son verre rouge
                cup = box(canvas, candle_x - 1, tier_y - 4, candle_x + 2, tier_y - 1)
                ramp = ("geranium", "buttercup")[(candle_x // 5) % 2]
                shaded(canvas, cup, 0.75 - 0.3 * (canvas.xs > candle_x) + 0.15 * (canvas.ys == tier_y - 4), ramp, FACADE_NORMAL, height)
                dot(canvas, candle_x - 1, tier_y - 3, RAMPS["whitewash"][6])
                flames |= flame(canvas, candle_x, tier_y - 5, 3)
        tray = box(canvas, 16 - half, tier_y, 15 + half, tier_y + 2)
        shaded(canvas, tray, 0.6 - 0.25 * span(canvas, 15.5, half) - 0.2 * (canvas.ys == tier_y + 2), iron, UP, foot - tier_y, 0.5)
        canvas.paint(tray & (canvas.ys == tier_y) & (noise_2d(canvas, 1, 1, tier_y) > 0.55), RAMPS["linen"][5])
        for drip_x, _ in spots[::2]:
            canvas.paint(box(canvas, drip_x, tier_y + 2, drip_x, tier_y + 3 + drip_x % 2), RAMPS["linen"][4])
    warm_light(canvas, 15.5, 22, 20, 0.4)
    finish(canvas, foot)
    outline(canvas, opaque(canvas) & ~flames)


def saint_niche(canvas):
    """La niche de pierre à coquille où se tient la Vierge : le fond bleu semé d'étoiles d'or, l'auréole, le voile
    blanc et le manteau bleu, les mains jointes, le socle doré, deux bouquets de roses sur la console."""
    bottom = canvas.height_px - 1
    outer = box(canvas, 1, 0, 30, 41) & (canvas.ys >= 12 - 12 * np.sqrt(np.clip(1 - ((canvas.xs + 0.5 - 16) / 15) ** 2, 0, 1)))
    shaded(canvas, outer, 0.68 - 0.2 * canvas.xs / 31 + 0.05 * (noise_2d(canvas, 1, 1, 2440) - 0.5), STONE, FACADE_NORMAL, 4, 0.3)
    hollow = box(canvas, 5, 4, 26, 39) & (canvas.ys >= 13 - 9 * np.sqrt(np.clip(1 - ((canvas.xs + 0.5 - 16) / 11) ** 2, 0, 1)))
    shell = hollow & (canvas.ys < 13)
    ribs = np.floor(np.arctan2(13 - canvas.ys, canvas.xs + 0.5 - 16) * 9 / np.pi) % 2
    shaded(canvas, shell, 0.55 + 0.15 * ribs - 0.1 * (canvas.xs > 16), STONE, FACADE_NORMAL, 2, 0.3)
    sky = hollow & ~shell
    shaded(canvas, sky, 0.3 + 0.15 * (canvas.xs < 10) + 0.06 * (fbm(canvas, 4, 4, 2441) - 0.5), ("navy_wool", "boat_blue"), FACADE_NORMAL, 1, 0.4)
    canvas.paint(sky & (noise_2d(canvas, 1, 1, 2442) > 0.9), RAMPS["buttercup"][4])
    halo = np.abs(np.hypot(canvas.xs + 0.5 - 16, canvas.ys + 0.5 - 12) - 4) < 0.8
    canvas.paint(halo, to_ramp(0.9 - 0.3 * (canvas.xs > 16), RAMPS["buttercup"]))
    rise = np.clip((canvas.ys - 15) / 21, 0, 1)
    mantle = (np.abs(canvas.xs + 0.5 - 16) < 3.5 + 3.2 * rise) & (canvas.ys >= 15) & (canvas.ys <= 36)
    folds = np.sin((canvas.xs + 0.5 - 16) * 1.4)
    shaded(canvas, mantle, 0.6 + 0.15 * folds - 0.2 * span(canvas, 16, 7), ("boat_blue", "shutter_blue"), FACADE_NORMAL, 3, 0.4)
    robe = (np.abs(canvas.xs + 0.5 - 16) < 1.5 + 1.2 * rise) & (canvas.ys >= 20) & (canvas.ys <= 36)
    shaded(canvas, robe, 0.85 - 0.25 * (canvas.xs > 16), ("whitewash", "thrift"), FACADE_NORMAL, 3, 0.3)
    canvas.paint(box(canvas, 14, 34, 18, 36) & robe, RAMPS["thrift"][2])
    veil = ellipse(canvas, 16, 13.5, 3.6, 3.8) | (box(canvas, 12, 14, 20, 19) & (np.abs(canvas.xs + 0.5 - 16) < 3 + 0.4 * (canvas.ys - 14)))
    shaded(canvas, veil, 0.92 - 0.3 * span(canvas, 16, 4), ("whitewash", "chalk_cool"), FACADE_NORMAL, 3, 0.4)
    face = ellipse(canvas, 16, 13.5, 2, 2.4)
    shaded(canvas, face, 0.75 - 0.3 * (canvas.xs > 16), "skin", FACADE_NORMAL, 3)
    for eye_x in (15, 17):
        dot(canvas, eye_x, 13, RAMPS["skin"][1])
    hands = box(canvas, 15, 22, 16, 24)
    canvas.paint(hands, to_ramp(0.8 - 0.3 * (canvas.xs > 15), RAMPS["skin"]))
    plinth = box(canvas, 9, 36, 22, 39)
    shaded(canvas, plinth, 0.7 - 0.35 * span(canvas, 15.5, 7) + 0.2 * (canvas.ys == 36), BRASS, FACADE_NORMAL, 3, 0.25)
    console = box(canvas, 0, 40, 31, 44) & (np.abs(canvas.xs + 0.5 - 16) < 16 - np.clip(canvas.ys - 42, 0, 3) * 2)
    shaded(canvas, console, 0.85 - 0.2 * canvas.xs / 31 - 0.35 * (canvas.ys > 41), STONE, UP, 4, 0.3)
    canvas.paint(box(canvas, 7, 45, 24, bottom) & (np.abs(canvas.xs + 0.5 - 16) < 9 - (canvas.ys - 45) * 2), to_ramp(0.4, RAMPS["sandstone"]))
    for vase_x in (4, 27):                                                                   # les bouquets de roses
        vase = box(canvas, vase_x - 1, 37, vase_x + 1, 40)
        shaded(canvas, vase, 0.85 - 0.4 * (canvas.xs > vase_x), ("whitewash", "chalk_cool"), FACADE_NORMAL, 5, 0.3)
        roses = ellipse(canvas, vase_x + 0.5, 35, 2.8, 2.4)
        shaded(canvas, roses, 0.6 - 0.25 * (canvas.xs > vase_x) + 0.25 * (noise_2d(canvas, 1, 1, 2443 + vase_x) > 0.6), ("thrift", "geranium"), FACADE_NORMAL, 6, 0.4)
        canvas.paint(roses & (noise_2d(canvas, 1, 1, 2444 + vase_x) > 0.75), RAMPS["fern"][2])
    finish(canvas, bottom, warmth=0.04, coolness=0.05)
    outline(canvas, opaque(canvas))


def church_bell(canvas):
    """La cloche de bronze dans son beffroi de chêne, à l'étage du clocher : les deux chevalets en A sur leurs sablières,
    le mouton qui la porte, ses anses, la frise d'inscription, la patine vert-de-gris, le battant dans la bouche ; la
    corde à la poignée tricolore descend du levier et s'enroule au plancher."""
    foot = foot_of(canvas)
    height = standing(canvas, foot)
    back_sill = box(canvas, 0, 52, 63, 56)
    wood(canvas, back_sill, 0.45 - 0.2 * (canvas.ys > 54), 2450, UP, 4, True, ("oak", "wood"), 0.4)
    for top_x, legs_x in ((8, (1, 15)), (55, (48, 62))):                                     # les chevalets en A
        for leg_x in legs_x:
            leg = segment(canvas, top_x, 10, leg_x, foot - 6, 1.8)[0]
            wood(canvas, leg, 0.62 - 0.22 * (leg_x > top_x) - 0.15 * (top_x > 30), 2451 + leg_x, FACADE_NORMAL, height, False, ("oak", "wood"), 0.4)
        brace = box(canvas, legs_x[0] + 3, 50, legs_x[1] - 3, 52)
        wood(canvas, brace, 0.5 - 0.15 * (top_x > 30), 2452 + top_x, FACADE_NORMAL, height, True, ("oak", "wood"), 0.4)
    headstock = box(canvas, 2, 6, 61, 12)
    wood(canvas, headstock, 0.68 - 0.2 * canvas.xs / 63 - 0.25 * (canvas.ys > 9), 2453, FACADE_NORMAL, height, True, ("oak", "wood"), 0.4)
    canvas.paint(box(canvas, 2, 6, 61, 6), RAMPS["oak"][5])
    for strap_x in (24, 37):
        canvas.paint(box(canvas, strap_x, 6, strap_x + 2, 13), to_ramp(0.5 - 0.2 * (canvas.xs > strap_x), RAMPS["iron"]))
    lever = segment(canvas, 58, 9, 63, 4, 1.2)[0]
    wood(canvas, lever, 0.55, 2454, FACADE_NORMAL, height, False, ("oak", "wood"))
    crown = box(canvas, 27, 13, 36, 17) & ~box(canvas, 29, 13, 34, 14)                      # les anses
    shaded(canvas, crown, 0.55 - 0.3 * span(canvas, 31.5, 4.5), BRONZE, FACADE_NORMAL, height, 0.6)
    rise = np.clip((canvas.ys - 18) / 38, 0, 1)
    half = 8 + 9 * rise ** 1.6 + 2.5 * np.clip((canvas.ys - 52) / 5, 0, 1)
    bell = (np.abs(canvas.xs + 0.5 - 31.5) < half) & (canvas.ys >= 17) & (canvas.ys <= 58)
    bell |= ellipse(canvas, 31.5, 20, 8, 4) & (canvas.ys < 21)
    position = np.clip((canvas.xs + 0.5 - 31.5) / half, -1, 1)
    patina = fbm(canvas, 4, 6, 2455)
    shaded(canvas, bell, rounded(position, 0.5, 0.35) + 0.12 * (canvas.ys < 22), BRONZE, round_normal(position), height, 0.55)
    streaks = bell & (patina > 0.55) & (noise_2d(canvas, 1, 4, 2456) > 0.45) & (canvas.ys < 50)
    shaded(canvas, streaks, 0.45 + 0.3 * (position < 0), "verdigris", round_normal(position), height)
    for band_y in (25, 27, 48, 53):
        canvas.paint(bell & (canvas.ys == band_y), to_ramp(0.82 - 0.45 * (position + 1) / 2, RAMPS["oilskin"]))
    letters = bell & (canvas.ys == 26) & ((canvas.xs % 3) != 0) & (np.abs(position) < 0.8)
    canvas.paint(letters, to_ramp(0.75 - 0.4 * (position + 1) / 2, RAMPS["oilskin"]))
    canvas.paint(bell & (np.abs(canvas.xs + 0.5 - 31.5) < 2) & (canvas.ys > 35) & (canvas.ys < 42) & ((canvas.xs + canvas.ys) % 2 == 0), RAMPS["oilskin"][4])
    mouth = ellipse(canvas, 31.5, 58.5, 18.5, 2.6) & (canvas.ys >= 58)
    canvas.paint(mouth, to_ramp(0.1 + 0.08 * (canvas.ys - 58), RAMPS["cave_dark"]))
    clapper = ellipse(canvas, 32, 60.5, 2.2, 2)
    shaded(canvas, clapper, 0.6 - 0.3 * span(canvas, 32, 2), ("iron", "slate"), FACADE_NORMAL, height, 0.4)
    lip = bell & (canvas.ys >= 56)
    canvas.paint(lip, to_ramp(0.85 - 0.45 * (position + 1) / 2, RAMPS["oilskin"]))
    front_sill = box(canvas, 0, foot - 6, 63, foot)
    wood(canvas, front_sill, 0.62 - 0.15 * canvas.xs / 63 - 0.25 * (canvas.ys > foot - 4), 2457, UP, 6, True, ("oak", "wood"), 0.4)
    canvas.paint(box(canvas, 0, foot - 6, 63, foot - 6), RAMPS["oak"][5])
    rope = box(canvas, 61, 5, 62, foot - 8)                                                  # la corde et sa poignée
    canvas.paint(rope, to_ramp(0.7 - 0.25 * (canvas.xs > 61) - 0.15 * ((canvas.ys + canvas.xs) % 3 == 0), RAMPS["straw"]))
    sally = box(canvas, 60, 58, 63, 69)
    for index, ramp in enumerate(("pack_red", "whitewash", "boat_blue")):
        shaded(canvas, sally & (((canvas.ys - 58) // 2) % 3 == index), 0.65 - 0.3 * (canvas.xs > 61) + 0.1 * (ramp == "whitewash"), ramp, FACADE_NORMAL, height)
    coil = (np.abs(np.hypot((canvas.xs + 0.5 - 55) / 7, (canvas.ys + 0.5 - (foot - 9)) / 2.4) - 1) < 0.25) | (np.abs(np.hypot((canvas.xs + 0.5 - 55) / 5, (canvas.ys + 0.5 - (foot - 9.5)) / 1.6) - 1) < 0.3)
    canvas.paint(coil, to_ramp(0.75 - 0.3 * (canvas.ys > foot - 9), RAMPS["straw"]))
    finish(canvas, foot)
    outline(canvas, opaque(canvas))


def small_organ(canvas):
    """L'harmonium à tuyaux de la tribune : les tuyaux dorés en mitre sur le buffet à fronton, le pupitre et sa
    partition, la rangée des tirants de jeux, le clavier, la façade ajourée sur la soie rouge, les deux pédales
    garnies de tapis."""
    foot = foot_of(canvas)
    height = standing(canvas, foot)
    shade_board = box(canvas, 3, 4, 60, 26)
    wood(canvas, shade_board, 0.3 - 0.06 * canvas.xs / 63, 2460, FACADE_NORMAL, height, False, CHURCH_WOODS, 0.3)
    gable = box(canvas, 1, 0, 62, 5) & (canvas.ys >= 5 - 5 * np.clip(1 - np.abs(canvas.xs + 0.5 - 32) / 31, 0, 1))
    wood(canvas, gable, 0.72 - 0.15 * canvas.xs / 63, 2461, FACADE_NORMAL, height, True, CHURCH_WOODS, 0.3)
    for index in range(13):                                                                  # les tuyaux en mitre
        pipe_x = 6 + index * 4
        top = 5 + round(abs(index - 6) * 1.6)
        pipe = box(canvas, pipe_x, top, pipe_x + 2, 23) | (box(canvas, pipe_x, 24, pipe_x + 2, 26) & (np.abs(canvas.xs + 0.5 - pipe_x - 1.5) < 1.6 - 0.5 * (canvas.ys - 23)))
        position = span(canvas, pipe_x + 1.5, 1.5)
        shaded(canvas, pipe, rounded(position, 0.6, 0.3) - 0.05 * (index % 2), BRASS if index % 2 == 0 else ("chalk_cool", "whitewash"), round_normal(position), height, 0.3)
        mouth_y = 23 - (23 - top) // 4
        canvas.paint(box(canvas, pipe_x, mouth_y, pipe_x + 2, mouth_y + 1) & (canvas.xs == pipe_x + 1) | box(canvas, pipe_x, mouth_y + 1, pipe_x + 2, mouth_y + 1), RAMPS["wood"][0])
        canvas.paint(box(canvas, pipe_x, top, pipe_x + 2, top), RAMPS["whitewash"][6])
    case = box(canvas, 3, 27, 60, foot)
    wood(canvas, case, 0.42 - 0.15 * canvas.xs / 63, 2462, FACADE_NORMAL, height, True, CHURCH_WOODS, 0.3)
    desk = box(canvas, 18, 27, 45, 35)                                                       # le pupitre et sa partition
    wood(canvas, desk, 0.55, 2463, np.array([0.0, 0.6, 0.8]), height, True, CHURCH_WOODS, 0.3)
    music = box(canvas, 20, 26, 43, 33)
    paper(canvas, music, 0.92 - 0.1 * (canvas.xs > 31), 2464, height, FACADE_NORMAL, ("whitewash", "linen"))
    staff = music & ((canvas.ys == 28) | (canvas.ys == 31)) & (np.abs(canvas.xs + 0.5 - 32) > 1)
    canvas.paint(staff, RAMPS["chalk_cool"][2])
    notes = music & (((canvas.ys == 27) | (canvas.ys == 30)) & ((canvas.xs * 7) % 5 == 1) & (np.abs(canvas.xs + 0.5 - 32) > 1))
    canvas.paint(notes, RAMPS["tar"][1])
    canvas.paint(music & (np.abs(canvas.xs + 0.5 - 32) < 0.6), RAMPS["linen"][2])
    for stop_x, ramp in zip(range(7, 59, 5), ("pack_red", "tar", "boat_blue", "tar", "pack_red", "tar", "boat_blue", "tar", "pack_red", "tar", "boat_blue")):
        if 17 < stop_x < 45:
            continue
        knob = ellipse(canvas, stop_x + 0.5, 33, 1.7, 1.5)
        canvas.paint(knob, to_ramp(0.92 - 0.3 * (canvas.xs > stop_x), RAMPS["whitewash"]))
        dot(canvas, stop_x, 33, RAMPS[ramp][2])
    keybed = box(canvas, 4, 36, 59, 42)                                                      # le clavier
    canvas.paint(keybed & (canvas.ys >= 37) & (canvas.ys <= 41), to_ramp(0.92 - 0.12 * canvas.xs / 63 - 0.2 * (canvas.ys == 41), RAMPS["whitewash"]))
    canvas.paint(keybed & (canvas.ys >= 37) & (canvas.ys <= 41) & (canvas.xs % 2 == 0), RAMPS["linen"][3])
    octave = (canvas.xs - 9) % 14
    sharps = keybed & (canvas.ys >= 37) & (canvas.ys <= 39) & np.isin(octave, (1, 3, 7, 9, 11)) & (canvas.xs > 8) & (canvas.xs < 56)
    canvas.paint(sharps, RAMPS["tar"][1])
    for cheek_x in (3, 57):
        wood(canvas, box(canvas, cheek_x, 35, cheek_x + 3, 43), 0.62 - 0.25 * (cheek_x > 30), 2465, UP, height, True, CHURCH_WOODS, 0.3)
    wood(canvas, box(canvas, 3, 43, 60, 45), 0.62 - 0.15 * canvas.xs / 63, 2466, FACADE_NORMAL, height, True, CHURCH_WOODS, 0.3)
    silk = box(canvas, 9, 48, 54, 63)                                                        # la façade ajourée
    shaded(canvas, silk, 0.45 + 0.1 * np.sin(canvas.xs * 0.8) - 0.1 * canvas.xs / 63, ("pack_red", "geranium"), FACADE_NORMAL, height, 0.2)
    tracery = silk & ((((canvas.xs - 9) + (canvas.ys - 48)) % 5 == 0) | (((canvas.xs - 9) - (canvas.ys - 48)) % 5 == 0) | ~box(canvas, 10, 49, 53, 62))
    wood(canvas, tracery, 0.5 - 0.12 * canvas.xs / 63, 2467, FACADE_NORMAL, height, True, CHURCH_WOODS, 0.3)
    for pedal_x in (17, 36):                                                                 # les pédales à tapis
        pedal = box(canvas, pedal_x, 66, pedal_x + 10, 74)
        shaded(canvas, pedal, 0.6 - 0.2 * (canvas.ys - 66) / 8 + 0.12 * (((canvas.xs + canvas.ys) // 2) % 2), ("pack_red", "wash_ochre"), np.array([0.0, 0.5, 0.86]), 6, 0.2 + 0.5 * ((canvas.xs + canvas.ys) % 4 == 0))
        canvas.paint(pedal & ((canvas.xs == pedal_x) | (canvas.xs == pedal_x + 10)), RAMPS["oilskin"][3])
    canvas.paint(box(canvas, 3, foot - 2, 60, foot), RAMPS["wood"][1])
    finish(canvas, foot)
    outline(canvas, opaque(canvas))


def stained_window(canvas):
    """Le vitrail en arc brisé : le remplage de pierre, les verres bleus, rubis, or, vert et violet sertis de plomb,
    le médaillon central à la croix fleurie, la bordure de perles ; la lumière du dehors le traverse."""
    bottom = canvas.height_px - 1
    centre = 15.5
    def arch(inset):
        """L'arc brisé, rétréci de `inset` points : deux arcs de cercle qui se croisent à la pointe."""
        radius = 26 - inset
        left_arc = np.hypot(canvas.xs + 0.5 - (centre + 26 - 14.5), canvas.ys + 0.5 - 22) < radius
        right_arc = np.hypot(canvas.xs + 0.5 - (centre - 26 + 14.5), canvas.ys + 0.5 - 22) < radius
        return (left_arc & right_arc | (canvas.ys >= 22)) & (np.abs(canvas.xs + 0.5 - centre) < 14.5 - inset) & (canvas.ys >= inset) & (canvas.ys <= 41 - inset // 2)
    frame = arch(0)
    shaded(canvas, frame, 0.7 - 0.25 * canvas.xs / 31 + 0.05 * (noise_2d(canvas, 1, 1, 2470) - 0.5), STONE, FACADE_NORMAL, 3, 0.3)
    glass = arch(3)
    cell_x = np.floor((canvas.xs + 2 * noise_2d(canvas, 4, 4, 2471)) / 4).astype(int)
    cell_y = np.floor((canvas.ys + 2 * noise_2d(canvas, 4, 4, 2472)) / 5).astype(int)
    tint = (cell_x * 7 + cell_y * 13) % 9
    palette = ("boat_blue", "boat_blue", "shutter_blue", "pack_red", "boat_blue", "buttercup", "fern", "ragged_robin", "boat_blue")
    light = 0.62 + 0.18 * (canvas.ys < 20) + 0.12 * (noise_2d(canvas, 1, 1, 2473) - 0.5)
    for index, ramp in enumerate(palette):
        canvas.paint(glass & (tint == index), to_ramp(light, RAMPS[ramp]))
    lead = glass & ((cell_x != np.roll(cell_x, 1, 1)) | (cell_y != np.roll(cell_y, 1, 0)))
    distance = np.hypot(canvas.xs + 0.5 - centre, canvas.ys + 0.5 - 22)
    medallion = distance < 7
    angle = np.arctan2(canvas.ys + 0.5 - 22, canvas.xs + 0.5 - centre)
    petal = medallion & (distance < 4 + 2.5 * np.abs(np.cos(angle * 2)))
    canvas.paint(medallion, to_ramp(0.55 + 0.25 * (canvas.ys < 22), RAMPS["shutter_blue"]))
    canvas.paint(petal, to_ramp(0.62 + 0.2 * (canvas.ys < 22), RAMPS["geranium"]))
    flower_cross = medallion & ((np.abs(canvas.xs + 0.5 - centre) < 1) | (np.abs(canvas.ys + 0.5 - 22) < 1)) & (distance < 5.5)
    canvas.paint(flower_cross, to_ramp(0.85, RAMPS["buttercup"]))
    lead = (lead & ~medallion) | (np.abs(distance - 7) < 0.6) | (medallion & (np.abs(distance - (4 + 2.5 * np.abs(np.cos(angle * 2)))) < 0.5))
    border = glass & ~arch(5)
    canvas.paint(border, to_ramp(0.75, RAMPS["buttercup"]))
    canvas.paint(border & ((canvas.xs + canvas.ys) % 4 == 0), RAMPS["pack_red"][3])
    lead |= glass & (arch(4) ^ arch(5))
    canvas.paint(lead & glass, RAMPS["tar"][2])
    canvas.paint(glass & (canvas.xs == round(centre) - 6) & (canvas.ys > 8) & (canvas.ys < 18) & ~lead, RAMPS["whitewash"][6])
    sill = box(canvas, 0, 40, 31, bottom - 2)
    shaded(canvas, sill, 0.85 - 0.2 * canvas.xs / 31 - 0.35 * (canvas.ys > 41), STONE, UP, 4, 0.3)
    canvas.paint(box(canvas, 0, 40, 31, 40), RAMPS["sandstone"][8])
    finish(canvas, bottom, warmth=0.04, coolness=0.04)
    outline(canvas, opaque(canvas))


PIECES = [
    Piece("pews", 3, 1.5, 0, 1.44, False, pews),
    Piece("altar", 3, 2.25, 0, 2.19, False, altar, lamp=(1.5, -1.65)),
    Piece("lectern", 1, 1.75, 0, 1.69, False, lectern),
    Piece("candle_stand", 1, 1.75, 0, 1.69, False, candle_stand, lamp=(0.5, -0.9)),
    wall_hung("saint_niche", 1, 1.5, 0.7, saint_niche),
    Piece("church_bell", 2, 2.75, 0, 2.69, False, church_bell),
    Piece("small_organ", 2, 2.5, 0, 2.44, False, small_organ),
    wall_hung("stained_window", 1, 1.5, 0.55, stained_window),
]
