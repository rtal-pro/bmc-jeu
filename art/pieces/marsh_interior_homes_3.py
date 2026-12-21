"""Les meubles des maisons du marais, suite (lot 6, D31) : la machine à coudre, le coffre à linge, l'étendoir ; le
fauteuil à bascule, le coffre à jouets, le cheval à bascule. Les outils sont ceux de pieces/marsh_interior_homes.py
et de pieces/marsh_interior_homes_2.py ; le refuge des bestioles est dans pieces/marsh_interior_homes_4.py.

Mêmes règles que pieces/interior_furniture.py : l'emprise en bas de l'image, jamais en miroir, la lumière peinte
du nord-ouest, le dessus plus clair que la façade, ombres violettes et lumières jaunes, le cerne d'outline.
"""
import numpy as np
from kit.canvas import grow, noise_2d, outline, to_ramp, to_ramps
from kit.charter import RAMPS
from kit.finish import finish
from kit.furniture import standing, wood
from kit.house_parts import FACADE_NORMAL, UP, box, dot
from pieces import Piece
from pieces.interior_furniture import foot_of, opaque
from pieces.marsh_interior_homes import BRASS, cloth, dome, ellipse, knob, lace, recess, segment, side
from pieces.marsh_interior_homes_2 import folds, gingham, triangle

IRON = ("navy_wool", "rubber")            # la fonte peinte : bleu nuit, jamais noire


def rod(canvas, x0, y0, x1, y1, width):
    """Un barreau droit d'une extrémité à l'autre : son masque et sa position en travers (de -1 à 1)."""
    along, offset = segment(canvas, x0, y0, x1, y1)
    mask = (along >= 0) & (along <= 1) & (np.abs(offset) <= width / 2)
    return mask, np.clip(offset / max(width / 2, 0.5), -1, 1)


# ---------------------------------------------------------------- la couture et le linge


def sewing_table(canvas):
    """La machine à coudre à pédale : le bâti de fonte ajouré, la grande roue et la pédale en treillis ; sur la
    table de noyer, la tête de machine bleu nuit à décors d'or, son volant de nickel, sa bobine de fil rouge ; un
    coupon de tissu bleu à fleurettes sous l'aiguille, qui tombe de la table ; la pelote à épingles en tomate, trois
    bobines de couleur et les ciseaux."""
    foot = foot_of(canvas)                                                                 # 54
    rows, cols = canvas.ys, canvas.xs
    height = standing(canvas, foot)
    iron_ramps = [RAMPS[name] for name in IRON]
    # le bâti : deux pieds ajourés, la roue, la pédale, la bielle
    for left in (3, 51):
        leg = box(canvas, left, 36, left + 9, foot)
        holes = ellipse(canvas, left + 4.5, 41.5, 2.5, 3) | ellipse(canvas, left + 4.5, 48.5, 2.5, 2.5) | box(canvas, left + 2, foot - 1, left + 7, foot)
        leg &= ~holes
        canvas.paint(leg, to_ramps(0.5 - 0.3 * side(canvas, left, left + 9), iron_ramps, 0.4, steps=4, substeps=5), normal=FACADE_NORMAL, height=height)
        canvas.paint(grow(holes) & ~holes & leg & (cols <= left + 4), to_ramp(0.6, RAMPS[BRASS]))     # le filet d'or des volutes
    wheel = np.abs(np.hypot(cols + 0.5 - 44, rows + 0.5 - 44.5) - 6.5) < 1.1
    spokes = (np.hypot(cols + 0.5 - 44, rows + 0.5 - 44.5) < 6) & (np.abs(((np.arctan2(rows + 0.5 - 44.5, cols + 0.5 - 44) * 5 / np.pi) % 2) - 1) < 0.25)
    canvas.paint(wheel | spokes, to_ramp(0.62 - 0.35 * side(canvas, 37, 51) - 0.2 * (rows > 45), RAMPS["navy_wool"]), normal=FACADE_NORMAL, height=height)
    knob(canvas, 44, 44.5, 1.5, "chalk_cool", height, shine=False)
    treadle = box(canvas, 12, 49, 46, 52) & ((cols + rows) % 3 != 0)
    canvas.paint(treadle, to_ramp(0.62 - 0.3 * side(canvas, 12, 46), RAMPS["navy_wool"]), normal=UP, height=3)
    pitman, _ = rod(canvas, 40, 50, 43, 39, 1.4)
    canvas.paint(pitman, to_ramp(0.7, RAMPS["chalk_cool"]))
    # la table de noyer et son tiroir
    walnut = ("wood", "oak")
    top = box(canvas, 1, 25, 62, 31)
    wood(canvas, top, 0.74 - 0.2 * side(canvas, 1, 62), 1400, UP, foot - 25, True, walnut, 0.5)
    edge = box(canvas, 1, 32, 62, 35)
    wood(canvas, edge, 0.45 - 0.2 * side(canvas, 1, 62), 1401, FACADE_NORMAL, height, True, walnut, 0.5)
    drawer = box(canvas, 3, 35, 16, 40)
    wood(canvas, drawer, 0.5 - 0.2 * side(canvas, 3, 16), 1402, FACADE_NORMAL, height, True, walnut, 0.5)
    recess(canvas, box(canvas, 4, 36, 15, 39), "oak", 0.8, 0.12)
    knob(canvas, 9.5, 37.5, 1.1, BRASS, height, shine=False)
    # le coupon de tissu sous l'aiguille, qui tombe de la table
    fabric = (box(canvas, 9, 27, 31, 31) | (box(canvas, 9, 32, 31, 43) & (rows <= 41 + 2 * np.sin(cols * 0.8))))
    cloth(canvas, fabric, 0.62 - 0.2 * side(canvas, 9, 31) + folds(canvas, 9, 31, 4.5) * (rows > 31) - 0.12 * (rows > 31), ("boat_blue", "shutter_blue"), 0.4,
          FACADE_NORMAL, height, 1403)
    canvas.paint(fabric & (((cols * 2 + rows * 3) % 7) == 0), to_ramp(0.95, RAMPS["whitewash"]))
    canvas.paint(fabric & (((cols * 2 + rows * 3) % 7) == 3) & (cols % 2 == 0), to_ramp(0.85, RAMPS["buttercup"]))
    # la tête de machine : le plateau, la colonne, le bras, la tête, le volant
    enamel = [RAMPS["navy_wool"], RAMPS["boat_blue"]]
    bed = box(canvas, 13, 27, 50, 31)
    canvas.paint(bed, to_ramps(0.55 - 0.25 * side(canvas, 13, 50), enamel, 0.2, steps=4, substeps=5), normal=UP, height=foot - 27)
    canvas.paint(box(canvas, 13, 27, 50, 27) | box(canvas, 13, 31, 50, 31), to_ramp(0.6, RAMPS[BRASS]))
    pillar = box(canvas, 41, 12, 48, 27)
    arm = box(canvas, 16, 8, 48, 14) & ~((cols > 46) & (rows < 9 + (cols - 46)))
    head = box(canvas, 12, 8, 20, 25)
    body = pillar | arm | head
    canvas.paint(body, to_ramps(0.52 - 0.22 * side(canvas, 12, 48) + 0.25 * (rows < 10), enamel, 0.25, steps=4, substeps=5), normal=FACADE_NORMAL, height=height)
    canvas.paint(arm & (rows == 8) | head & (rows == 8), to_ramp(0.85, RAMPS["boat_blue"]))
    canvas.paint(box(canvas, 12, 9, 13, 25), to_ramp(0.85 - 0.3 * (cols == 13), RAMPS["chalk_cool"]))      # la plaque de nickel
    scroll = arm & (rows == 11) & (np.abs(np.sin(cols * 0.9)) > 0.5) | pillar & (np.abs(np.hypot(cols + 0.5 - 44.5, rows + 0.5 - 19) - 2.4) < 0.5)
    canvas.paint(scroll, to_ramp(0.8, RAMPS[BRASS]))
    canvas.paint(box(canvas, 22, 12, 38, 12) & (cols % 2 == 0), to_ramp(0.95, RAMPS["buttercup"]))   # les lettres d'or
    needle = box(canvas, 15, 25, 16, 28)
    canvas.paint(needle, to_ramp(0.85 - 0.3 * (cols == 16), RAMPS["chalk_cool"]))
    canvas.paint(box(canvas, 13, 28, 18, 28), to_ramp(0.7, RAMPS["chalk_cool"]))
    handwheel = ellipse(canvas, 50.5, 13, 2.4, 6)
    canvas.paint(handwheel, to_ramp(0.9 - 0.5 * side(canvas, 48, 53), RAMPS["chalk_cool"]), normal=FACADE_NORMAL, height=height)
    canvas.paint(handwheel & ellipse(canvas, 50.5, 13, 1, 3.5), to_ramp(0.35, RAMPS["navy_wool"]))
    spool = box(canvas, 28, 3, 32, 7)
    canvas.paint(spool, to_ramp(0.75 - 0.35 * side(canvas, 28, 32), RAMPS["shutter_red"]), normal=FACADE_NORMAL, height=height)
    canvas.paint(box(canvas, 27, 3, 33, 3) | box(canvas, 27, 7, 33, 7), to_ramp(0.7, RAMPS["oak"]))
    thread, _ = rod(canvas, 28, 5, 17, 9, 0.9)
    canvas.paint(thread & (rows < 8), to_ramp(0.6, RAMPS["shutter_red"]))
    # la pelote, les bobines, les ciseaux
    cushion_normal, cushion_lit = dome(canvas, 6, 25.5, 4, 3)
    cushion = ellipse(canvas, 6, 25.5, 4, 3)
    canvas.paint(cushion, to_ramp(0.25 + 0.8 * cushion_lit, RAMPS["geranium"]), normal=cushion_normal, height=foot - 22)
    canvas.paint(cushion & (np.abs(cols + 0.5 - 6) < 0.6), to_ramp(0.3, RAMPS["geranium"]))
    canvas.paint(box(canvas, 5, 22, 7, 22) | box(canvas, 6, 21, 6, 23), to_ramp(0.6, RAMPS["fern"]))
    for pin_x, pin_y, ramp in ((4, 24, "buttercup"), (8, 25, "boat_blue"), (5, 27, "whitewash")):
        dot(canvas, pin_x, pin_y, RAMPS[ramp][-2])
    for spool_x, ramp in ((53, "buttercup"), (56, "fern"), (59, "ragged_robin")):
        thread_mask = box(canvas, spool_x, 21, spool_x + 2, 26)
        canvas.paint(thread_mask, to_ramp(0.8 - 0.35 * side(canvas, spool_x, spool_x + 2), RAMPS[ramp]), normal=FACADE_NORMAL, height=height)
        canvas.paint(box(canvas, spool_x - 1, 20, spool_x + 3, 20) | box(canvas, spool_x - 1, 27, spool_x + 3, 27), to_ramp(0.75 - 0.3 * side(canvas, spool_x - 1, spool_x + 3), RAMPS["oak"]))
    for blade_y0, blade_y1 in ((28, 31), (31, 28)):
        blade, _ = rod(canvas, 51, blade_y0, 60, blade_y1, 1)
        canvas.paint(blade, to_ramp(0.9 - 0.3 * side(canvas, 51, 60), RAMPS["chalk_cool"]))
    canvas.paint(ellipse(canvas, 50, 28, 1.5, 1.2) | ellipse(canvas, 50, 31, 1.5, 1.2), to_ramp(0.6, RAMPS["shutter_red"]))
    finish(canvas, foot)
    outline(canvas, opaque(canvas))


def linen_chest(canvas):
    """Le coffre à linge peint en vert d'eau, deux panneaux à bouquets de roses, l'entrée de serrure de laiton, les
    pieds à volute ; sur le couvercle, la pile de linge plié (un drap brodé d'un chiffre rouge et bordé de dentelle,
    un torchon rayé de bleu) et un sachet de lavande."""
    foot = foot_of(canvas)                                                                 # 38
    rows, cols = canvas.ys, canvas.xs
    height = standing(canvas, foot)
    paint_ramps = [RAMPS["shutter_green"], RAMPS["verdigris"]]
    brush = 0.05 * (noise_2d(canvas, 6, 1, 1410) - 0.5)                                    # les traînées du pinceau
    lid = box(canvas, 1, 13, 62, 18)
    canvas.paint(lid, to_ramps(0.8 - 0.2 * side(canvas, 1, 62) - 0.05 * (rows - 13) + brush, paint_ramps, 0.4, steps=4, substeps=5), normal=UP, height=foot - 13)
    canvas.paint(box(canvas, 1, 19, 62, 20), to_ramp(0.6 - 0.3 * side(canvas, 1, 62), RAMPS["ochre"]), normal=FACADE_NORMAL, height=height)
    body = box(canvas, 2, 21, 61, 33)
    canvas.paint(body, to_ramps(0.56 - 0.24 * side(canvas, 2, 61) + brush, paint_ramps, 0.4, steps=4, substeps=5), normal=FACADE_NORMAL, height=height)
    for left in (6, 35):
        panel = box(canvas, left, 22, left + 22, 32)
        canvas.paint(panel & ~box(canvas, left + 1, 23, left + 21, 31), to_ramp(0.75 - 0.2 * side(canvas, left, left + 22), RAMPS["ochre"]))   # le filet d'ocre
        canvas.paint(box(canvas, left + 1, 23, left + 21, 31), to_ramps(0.74 - 0.15 * side(canvas, left, left + 22) + brush, [RAMPS["linen"], RAMPS["chalk_warm"]], 0.5, steps=4, substeps=5))
        centre = left + 11
        for dx, dy, ramp in ((-4, 1, "geranium"), (0, -1, "ragged_robin"), (4, 1, "geranium"), (-1, 3, "forget_me_not"), (2, 3, "buttercup")):
            bloom = ellipse(canvas, centre + dx, 27 + dy, 1.9, 1.6)
            canvas.paint(bloom, to_ramp(0.6, RAMPS[ramp]))
            dot(canvas, centre + dx - 0.5, 26.5 + dy, RAMPS[ramp][-1])
        for dx in (-7, -6, 6, 7):
            canvas.paint(ellipse(canvas, centre + dx, 28 + (dx % 2), 1.6, 0.9), to_ramp(0.5, RAMPS["leaf"]))
    lock = box(canvas, 30, 22, 33, 28)
    canvas.paint(lock, to_ramp(0.9 - 0.5 * side(canvas, 30, 33), RAMPS[BRASS]), normal=FACADE_NORMAL, height=height)
    canvas.paint(box(canvas, 31, 24, 32, 26), to_ramp(0.1, RAMPS["oak"]))
    plinth = box(canvas, 1, 33, 62, 35)
    canvas.paint(plinth, to_ramp(np.where(rows == 33, 0.75, 0.42) - 0.25 * side(canvas, 1, 62), RAMPS["shutter_green"]), normal=FACADE_NORMAL, height=height)
    for foot_x in (2, 55):
        leg = box(canvas, foot_x, 36, foot_x + 6, foot) & ~((cols > foot_x + 1) & (cols < foot_x + 5) & (rows == foot))
        canvas.paint(leg, to_ramp(0.55 - 0.3 * side(canvas, foot_x, foot_x + 6), RAMPS["shutter_green"]), normal=FACADE_NORMAL, height=height)
    # la pile de linge et la lavande
    layers = ((8, 34, 9, 12, ("whitewash", "linen"), 0.3), (10, 32, 6, 8, ("whitewash", "linen"), 0.5), (11, 30, 3, 5, ("whitewash", "glass"), 0.2))
    for left, right, top, bottom, ramps, choice in layers:
        fold_top = box(canvas, left, top, right, top + 1)
        fold_front = box(canvas, left, top + 2, right, bottom + 1)
        cloth(canvas, fold_top, 0.96 - 0.15 * side(canvas, left, right), ramps, choice, UP, foot - top, 1411 + top)
        cloth(canvas, fold_front, 0.75 - 0.2 * side(canvas, left, right) - 0.06 * (rows - top), ramps, choice, FACADE_NORMAL, height, 1412 + top)
    canvas.paint(box(canvas, 11, 3, 30, 5) & ((rows == 4) | (rows == 5)) & ~box(canvas, 11, 3, 30, 3), to_ramp(0.55, RAMPS["shutter_blue"]))   # les rayures du torchon
    canvas.paint(box(canvas, 27, 10, 29, 11), to_ramp(0.6, RAMPS["shutter_red"]))          # le chiffre brodé
    canvas.paint(box(canvas, 28, 9, 28, 12), to_ramp(0.5, RAMPS["shutter_red"]))
    lace(canvas, 8, 34, 12, "whitewash", 0.95)
    sachet_normal, sachet_lit = dome(canvas, 47, 11.5, 5, 3.2)
    sachet = ellipse(canvas, 47, 11.5, 5, 3.2)
    canvas.paint(sachet, to_ramps(0.3 + 0.7 * sachet_lit, [RAMPS["clover_flower"], RAMPS["ragged_robin"]], 0.3, steps=4, substeps=5), normal=sachet_normal, height=foot - 9)
    canvas.paint(sachet & ((cols + rows) % 3 == 0), to_ramp(0.5, RAMPS["ragged_robin"]))
    canvas.paint(box(canvas, 46, 7, 47, 8), to_ramp(0.7, RAMPS["fern"]))
    canvas.paint(ellipse(canvas, 45, 8, 1.6, 1) | ellipse(canvas, 49, 8, 1.6, 1), to_ramp(0.65, RAMPS["thrift"]))   # le ruban
    finish(canvas, foot)
    outline(canvas, opaque(canvas))


def clothes_horse(canvas):
    """L'étendoir de bois à trois barres, et le linge qui sèche : une chemise blanche boutonnée, une paire de
    chaussettes rayées pincées, un tablier de vichy bleu, un mouchoir de dentelle, une serviette à liteaux rouges."""
    foot = foot_of(canvas)                                                                 # 54
    rows, cols = canvas.ys, canvas.xs
    height = standing(canvas, foot)
    for post_x, seed in ((2, 1420), (28, 1421)):
        post = box(canvas, post_x, 4, post_x + 1, foot - 2)
        wood(canvas, post, 0.72 - 0.3 * (cols > post_x) - (0.08 if post_x > 16 else 0), seed, FACADE_NORMAL, height, False)
        knob(canvas, post_x + 1, 3, 1.4, "oak", height, shine=False)
        base = box(canvas, post_x - 2, foot - 2, post_x + 3, foot)
        wood(canvas, base, 0.5 - 0.2 * side(canvas, post_x - 2, post_x + 3), seed + 1, FACADE_NORMAL, height)
    for bar_y in (7, 23, 39):
        bar = box(canvas, 2, bar_y, 29, bar_y + 1)
        wood(canvas, bar, np.where(rows == bar_y, 0.85, 0.45) - 0.15 * side(canvas, 2, 29), 1422 + bar_y, UP, foot - bar_y)
    # la chemise blanche
    shirt = (box(canvas, 4, 8, 16, 26) & (rows <= 25 + (cols % 3 == 0))) | box(canvas, 3, 8, 4, 20)
    cloth(canvas, shirt, 0.92 - 0.25 * side(canvas, 3, 16) + folds(canvas, 4, 16, 4) * 0.7, ("whitewash", "linen"), 0.4, FACADE_NORMAL, height, 1423)
    canvas.paint(box(canvas, 9, 10, 9, 24) & (rows % 4 == 1), to_ramp(0.6, RAMPS["chalk_cool"]))    # les boutons
    canvas.paint(box(canvas, 7, 8, 11, 9), to_ramp(0.98, RAMPS["whitewash"]))              # le col
    canvas.paint(box(canvas, 7, 10, 7, 12) | box(canvas, 11, 10, 11, 12), to_ramp(0.55, RAMPS["linen"]))
    # les chaussettes rayées et leurs pinces
    for left in (18, 23):
        sock = box(canvas, left, 9, left + 3, 19) | box(canvas, left + 1, 19, left + 5, 21)
        stripes = ((rows - 9) // 2) % 2 == 0
        canvas.paint(sock, to_ramps(0.72 - 0.25 * side(canvas, left, left + 5), [RAMPS["whitewash"], RAMPS["shutter_red"]], stripes * 1.0, steps=1, substeps=5),
                     normal=FACADE_NORMAL, height=height)
        canvas.paint(box(canvas, left + 1, 19, left + 5, 21) & (cols >= left + 4), to_ramp(0.5, RAMPS["shutter_red"]))   # le talon
        peg = box(canvas, left + 1, 5, left + 2, 10)
        wood(canvas, peg, 0.8 - 0.3 * (cols == left + 2), 1424 + left, FACADE_NORMAL, height, False)
    # le tablier de vichy et le mouchoir de dentelle
    apron = box(canvas, 4, 24, 19, 37) & (rows <= 36 + (cols % 4 == 1))
    gingham(canvas, apron, 0.85 + folds(canvas, 4, 19, 5) - 0.15 * side(canvas, 4, 19), "boat_blue", 2, FACADE_NORMAL, height)
    canvas.paint(box(canvas, 8, 24, 15, 25), to_ramp(0.5, RAMPS["boat_blue"]))
    hanky = box(canvas, 21, 24, 27, 30)
    cloth(canvas, hanky, 0.95 - 0.15 * side(canvas, 21, 27), ("whitewash", "linen"), 0.3, FACADE_NORMAL, height, 1425)
    lace(canvas, 21, 27, 30, "whitewash", 0.92)
    canvas.paint(box(canvas, 23, 26, 24, 27), to_ramp(0.65, RAMPS["thrift"]))
    # la serviette à liteaux
    towel = box(canvas, 5, 40, 26, 50)
    cloth(canvas, towel, 0.9 - 0.22 * side(canvas, 5, 26) + folds(canvas, 5, 26, 6) * 0.6, ("whitewash", "linen"), 0.3, FACADE_NORMAL, height, 1426)
    canvas.paint(towel & ((rows == 43) | (rows == 44) | (rows == 47)), to_ramp(0.58 - 0.2 * side(canvas, 5, 26), RAMPS["shutter_red"]))
    canvas.paint(box(canvas, 5, 51, 26, 51) & (cols % 2 == 0), to_ramp(0.7, RAMPS["linen"]))
    finish(canvas, foot)
    outline(canvas, opaque(canvas))


# ---------------------------------------------------------------- la chambre d'enfant


def rocking_chair(canvas):
    """Le fauteuil à bascule, de trois quarts (il regarde vers l'est) : deux patins courbes, le haut dossier à
    barreaux qui penche en arrière, les accoudoirs, un coussin rouge brodé de fleurs sur l'assise, et le plaid
    écossais jeté sur le haut du dossier, ses franges qui pendent."""
    foot = foot_of(canvas)                                                                 # 54
    rows, cols = canvas.ys, canvas.xs
    height = standing(canvas, foot)
    far_x, far_y = 4, -3                                                                   # le côté du fond : un peu à droite, un peu plus haut

    def frame(dx, dy, value, seed):
        """Un côté du fauteuil : patin, pieds, montant du dossier, accoudoir."""
        curve = 52 + dy - 5 * ((cols + 0.5 - 15 - dx) / 14) ** 2
        rocker = (rows <= curve) & (rows > curve - 2.6) & (cols >= 1 + dx) & (cols <= 29 + dx)
        wood(canvas, rocker, value + 0.05 - 0.2 * (rows > curve - 1), seed, FACADE_NORMAL, height)
        for x0, y0, x1, y1, width in ((8, 49, 8.5, 35, 2.4), (22, 50, 22, 35, 2.4), (8.5, 35, 3.5, 6, 2.6), (22, 35, 22.5, 26, 2), (5.5, 24, 24, 26, 2.2)):
            part, across = rod(canvas, x0 + dx, y0 + dy, x1 + dx, y1 + dy, width)
            wood(canvas, part, value - 0.18 * (across + 1) / 2, seed + 1, FACADE_NORMAL, height, False)
        knob(canvas, 3.5 + dx, 5 + dy, 1.8, "oak", height)

    frame(far_x, far_y, 0.36, 1431)
    for slat_y in (10, 15, 20):                                                            # les barreaux du dossier, entre les deux montants
        near_x = 8.5 - 5 * (35 - slat_y) / 29
        slat, _ = rod(canvas, near_x, slat_y, near_x + far_x, slat_y + far_y, 1.8)
        wood(canvas, slat, 0.6, 1433 + slat_y, FACADE_NORMAL, height)
    crest, _ = rod(canvas, 3.5, 7, 3.5 + far_x, 7 + far_y, 2.4)
    wood(canvas, crest, 0.72, 1435, UP, height)
    seat = triangle(canvas, (8, 33), (26, 33), (26 + far_x, 33 + far_y)) | triangle(canvas, (8, 33), (8 + far_x, 33 + far_y), (26 + far_x, 33 + far_y))
    wood(canvas, seat, 0.78 - 0.2 * side(canvas, 8, 30), 1436, UP, foot - 31)
    frame(0, 0, 0.68, 1432)
    apron = box(canvas, 8, 34, 23, 36)
    wood(canvas, apron, np.where(rows == 34, 0.85, 0.5) - 0.15 * side(canvas, 8, 23), 1434, FACADE_NORMAL, height)
    # le coussin brodé
    cushion_normal, cushion_lit = dome(canvas, 17, 30.5, 9, 3.6)
    cushion = ellipse(canvas, 17, 30.5, 9, 3.6)
    canvas.paint(cushion, to_ramps(0.25 + 0.75 * cushion_lit, [RAMPS["shutter_red"], RAMPS["geranium"]], 0.4, steps=4, substeps=5), normal=cushion_normal, height=foot - 26)
    for flower_x in (12, 17, 22):
        canvas.paint(ellipse(canvas, flower_x, 30, 1.3, 1.1), to_ramp(0.85, RAMPS["buttercup"]))
        dot(canvas, flower_x, 30, RAMPS["whitewash"][-1])
    canvas.paint(box(canvas, 8, 31, 8, 33) | box(canvas, 26, 31, 26, 33), to_ramp(0.75, RAMPS["buttercup"]))   # les glands
    # le plaid plié sur le haut du dossier : il pend devant et derrière la traverse, ses franges en bas
    drape = (rows >= 3) & (rows <= 13 + (cols % 3 == 0)) & (cols >= 0.18 * (rows - 3)) & (cols <= 12 + 0.18 * (rows - 3))
    tartan_x, tartan_y = (cols % 5 < 2), (rows % 5 < 2)
    value = 0.66 - 0.24 * side(canvas, 0, 14) + folds(canvas, 0, 14, 4) * 0.5 - 0.15 * (tartan_x & tartan_y) + 0.12 * (rows < 5)
    canvas.paint(drape, to_ramps(value, [RAMPS["boat_blue"], RAMPS["shutter_red"]], (tartan_x | tartan_y) * 1.0, steps=1, substeps=5), normal=FACADE_NORMAL, height=height)
    canvas.paint(drape & ((cols % 5 == 3) | (rows % 5 == 3)) & ((cols + rows) % 2 == 0), to_ramp(0.85, RAMPS["buttercup"]))
    fringe = (rows >= 14) & (rows <= 15) & (cols >= 2) & (cols <= 14) & (cols % 2 == 1) & ~drape
    canvas.paint(fringe, to_ramp(0.6, RAMPS["boat_blue"]))
    finish(canvas, foot)
    outline(canvas, opaque(canvas))


def toy_chest(canvas):
    """Le coffre à jouets peint en rouge, étoiles d'or et galon bleu, son couvercle ouvert où sourit un soleil ;
    dedans, la poupée aux boucles blondes en robe bleue, le bateau à voile blanche, la balle à quartiers."""
    foot = foot_of(canvas)                                                                 # 46
    rows, cols = canvas.ys, canvas.xs
    height = standing(canvas, foot)
    # le couvercle ouvert, contre le mur : sa face intérieure peinte
    lid = box(canvas, 3, 5, 28, 21)
    canvas.paint(lid, to_ramps(0.62 - 0.2 * side(canvas, 3, 28) + 0.04 * (noise_2d(canvas, 1, 4, 1440) - 0.5), [RAMPS["boat_blue"], RAMPS["shutter_blue"]], 0.4, steps=4, substeps=5),
                 normal=FACADE_NORMAL, height=height)
    canvas.paint(lid & ~box(canvas, 5, 7, 26, 19), to_ramp(0.62 - 0.25 * side(canvas, 3, 28), RAMPS["shutter_red"]))
    sun = ellipse(canvas, 15.5, 12, 3.4, 3.4)
    rays = (np.hypot(cols + 0.5 - 15.5, rows + 0.5 - 12) < 6) & (np.abs(((np.arctan2(rows + 0.5 - 12, cols + 0.5 - 15.5) * 8 / np.pi) % 2) - 1) < 0.35)
    canvas.paint((sun | rays) & lid, to_ramp(0.85 - 0.2 * side(canvas, 10, 21), RAMPS["buttercup"]))
    canvas.paint(box(canvas, 14, 13, 17, 13), to_ramp(0.4, RAMPS["shell_orange"]))       # son sourire
    # l'ombre du dedans, entre le couvercle et la façade
    inside = box(canvas, 3, 21, 28, 26)
    canvas.paint(inside, to_ramp(0.12 + 0.12 * side(canvas, 3, 28), RAMPS["wood"]))
    # la poupée
    dress = ellipse(canvas, 9, 25, 4.6, 5) & (rows <= 26)
    cloth(canvas, dress, 0.68 - 0.3 * side(canvas, 4, 14), ("boat_blue", "shutter_blue"), 0.5, FACADE_NORMAL, height, 1441)
    canvas.paint(dress & (rows == 21) & (np.abs(cols + 0.5 - 9) < 3), to_ramp(0.95, RAMPS["whitewash"]))
    arms = ellipse(canvas, 4.5, 23, 1.2, 2.2) | ellipse(canvas, 13.5, 23, 1.2, 2.2)
    canvas.paint(arms, to_ramp(0.75, RAMPS["skin"]))
    face_normal, face_lit = dome(canvas, 9, 16.5, 4, 4)
    face = ellipse(canvas, 9, 16.5, 4, 4)
    canvas.paint(face, to_ramp(0.45 + 0.55 * face_lit, RAMPS["skin"]), normal=face_normal, height=height)
    curls = (ellipse(canvas, 9, 14, 5, 3.4) & (rows <= 14)) | ellipse(canvas, 4.5, 17.5, 1.7, 3) | ellipse(canvas, 13.5, 17.5, 1.7, 3)
    canvas.paint(curls, to_ramp(0.62 + 0.3 * ((cols + rows) % 3 == 0) - 0.25 * side(canvas, 4, 14), RAMPS["buttercup"]))
    for eye_x in (7, 10):
        canvas.paint(box(canvas, eye_x, 16, eye_x, 17), RAMPS["boat_blue"][1])
        dot(canvas, eye_x, 16, RAMPS["boat_blue"][4])
    canvas.paint(box(canvas, 6, 18, 6, 18) | box(canvas, 11, 18, 11, 18), RAMPS["blush"][1])
    canvas.paint(box(canvas, 8, 19, 9, 19), RAMPS["shutter_red"][3])
    # le bateau à voile
    hull = (rows >= 22) & (rows <= 25) & (np.abs(cols + 0.5 - 18.5) < 5 - (rows - 22) * 0.8)
    canvas.paint(hull, to_ramp(0.66 - 0.3 * side(canvas, 13, 24), RAMPS["shutter_red"]), normal=FACADE_NORMAL, height=height)
    canvas.paint(hull & (rows == 22), to_ramp(0.95, RAMPS["whitewash"]))
    mast, _ = rod(canvas, 18, 22, 18.5, 6, 1)
    wood(canvas, mast, 0.7, 1442, FACADE_NORMAL, height, False)
    sail = triangle(canvas, (19.2, 7), (19.2, 20.5), (24.5, 19.5))
    canvas.paint(sail, to_ramp(0.97 - 0.3 * side(canvas, 19, 25) - 0.08 * (rows > 15), RAMPS["whitewash"]), normal=FACADE_NORMAL, height=height)
    canvas.paint(triangle(canvas, (17.5, 9), (17.5, 19), (14.5, 18)), to_ramp(0.8, RAMPS["whitewash"]), normal=FACADE_NORMAL, height=height)
    canvas.paint(box(canvas, 19, 5, 21, 6), to_ramp(0.7, RAMPS["boat_blue"]))
    # la balle à quartiers
    ball_normal, ball_lit = dome(canvas, 25, 21.5, 4.4, 4.4)
    ball = ellipse(canvas, 25, 21.5, 4.4, 4.4)
    quarter = (((np.arctan2(rows + 0.5 - 21.5, (cols + 0.5 - 25) * 1.6) + np.pi) / (np.pi / 3)).astype(int)) % 3
    for index, ramp in enumerate(("shutter_red", "whitewash", "buttercup")):
        canvas.paint(ball & (quarter == index), to_ramp(0.2 + 0.8 * ball_lit, RAMPS[ramp]), normal=ball_normal, height=height)
    dot(canvas, 23.5, 19.5, RAMPS["whitewash"][-1])
    # la façade peinte
    body = box(canvas, 2, 26, 29, 43)
    canvas.paint(body, to_ramps(0.62 - 0.25 * side(canvas, 2, 29) + 0.04 * (noise_2d(canvas, 1, 4, 1443) - 0.5), [RAMPS["shutter_red"], RAMPS["geranium"]], 0.3, steps=4, substeps=5),
                 normal=FACADE_NORMAL, height=height)
    canvas.paint(box(canvas, 2, 26, 29, 27), to_ramp(0.9 - 0.3 * side(canvas, 2, 29), RAMPS["shutter_red"]))
    canvas.paint(box(canvas, 2, 29, 29, 29) | box(canvas, 2, 40, 29, 40), to_ramp(0.62 - 0.2 * side(canvas, 2, 29), RAMPS["boat_blue"]))
    for star_x, star_y in ((8, 34.5), (16, 34.5), (24, 34.5)):
        star = (np.abs(cols + 0.5 - star_x) + np.abs(rows + 0.5 - star_y) * 1.7 < 3.2) | (np.abs(cols + 0.5 - star_x) * 1.7 + np.abs(rows + 0.5 - star_y) < 3.2)
        canvas.paint(star, to_ramp(0.85 - 0.25 * side(canvas, 2, 29), RAMPS["buttercup"]))
    plinth = box(canvas, 1, 43, 30, foot)
    wood(canvas, plinth, 0.45 - 0.2 * side(canvas, 1, 30), 1444, FACADE_NORMAL, height)
    canvas.paint(box(canvas, 1, 43, 30, 43), to_ramp(0.8, RAMPS["oak"]))
    finish(canvas, foot)
    outline(canvas, opaque(canvas))


def rocking_horse(canvas):
    """Le cheval à bascule, de profil (il regarde vers l'ouest) : la robe gris pommelé, la crinière et la queue
    sombres, la selle rouge galonnée d'or et son étrier, la bride rouge ; les patins rouges filetés d'or."""
    foot = foot_of(canvas)                                                                 # 46
    rows, cols = canvas.ys, canvas.xs
    height = standing(canvas, foot)
    coat = [RAMPS["whitewash"], RAMPS["chalk_cool"]]
    curve = 45 - 5 * ((cols + 0.5 - 16) / 15) ** 2
    rocker = (rows <= curve) & (rows > curve - 3) & (cols >= 1) & (cols <= 30)
    canvas.paint(rocker, to_ramp(0.66 - 0.25 * side(canvas, 1, 30) - 0.2 * (rows > curve - 1), RAMPS["shutter_red"]), normal=FACADE_NORMAL, height=height)
    canvas.paint(rocker & (np.abs(rows - (curve - 1.5)) < 0.5), to_ramp(0.8, RAMPS["buttercup"]))
    # les jambes : celles du fond, plus sombres, puis celles de devant
    for x0, y0, x1, y1, value in ((12, 28, 9, 41, 0.35), (24, 28, 27, 40, 0.35), (10, 28, 6, 42, 0.62), (22, 28, 25, 41, 0.62)):
        leg, across = rod(canvas, x0, y0, x1, y1, 2.6)
        canvas.paint(leg, to_ramps(value - 0.15 * (across + 1) / 2, coat, 0.5, steps=4, substeps=5), normal=FACADE_NORMAL, height=height)
        canvas.paint(leg & (np.abs(rows - (y1 - 0.5)) < 1), to_ramp(0.4, RAMPS["hair_black"]))     # le sabot
    # le corps, l'encolure, la tête
    body_normal, body_lit = dome(canvas, 16, 25, 9.5, 5.5)
    body = ellipse(canvas, 16, 25, 9.5, 5.5)
    neck, _ = rod(canvas, 10, 23, 6, 12, 5.5)
    head, _ = rod(canvas, 7, 10, 2.5, 17, 3.6)
    horse = body | neck | head
    dapple = (noise_2d(canvas, 3, 3, 1450) > 0.58) & ~(noise_2d(canvas, 3, 3, 1450) > 0.7)
    value = np.where(body, 0.3 + 0.6 * body_lit, 0.72 - 0.2 * side(canvas, 2, 12)) + 0.12 * dapple
    canvas.paint(horse, to_ramps(value, coat, 0.35 + 0.3 * dapple, steps=4, substeps=5), normal=FACADE_NORMAL, height=height)
    canvas.paint(horse & (noise_2d(canvas, 3, 3, 1450) < 0.3), to_ramp(0.42, RAMPS["chalk_cool"]))    # le réseau gris entre les pommelures
    muzzle = ellipse(canvas, 3, 16.5, 2, 1.6)
    canvas.paint(muzzle, to_ramp(0.42, RAMPS["chalk_cool"]))
    dot(canvas, 2, 16, RAMPS["eye"][1])
    dot(canvas, 5, 11, RAMPS["eye"][0])
    dot(canvas, 5, 10, RAMPS["whitewash"][-1])
    ear = triangle(canvas, (6.5, 9), (8.5, 8.5), (8, 4.5))
    canvas.paint(ear, to_ramp(0.6, RAMPS["chalk_cool"]))
    mane = (np.abs(cols + 0.5 - (9 + 0.38 * (rows - 6))) < 1.8 + 0.6 * np.sin(rows * 1.7)) & (rows >= 6) & (rows <= 21)
    canvas.paint(mane, to_ramp(0.35 + 0.3 * ((rows % 3) == 0), RAMPS["hair_black"]))
    tail = (np.abs(cols + 0.5 - (26 + 0.35 * (rows - 22))) < 1.6 + 0.6 * np.sin(rows * 1.3)) & (rows >= 22) & (rows <= 36)
    canvas.paint(tail, to_ramp(0.35 + 0.3 * ((rows % 3) == 1), RAMPS["hair_black"]))
    # la bride, la selle, l'étrier
    canvas.paint(head & (np.abs(cols + 0.5 - 5.2 - 0.0 * rows) < 0.6), to_ramp(0.55, RAMPS["shutter_red"]))
    rein, _ = rod(canvas, 4, 15, 13, 21, 0.9)
    canvas.paint(rein, to_ramp(0.55, RAMPS["shutter_red"]))
    saddle = ellipse(canvas, 16, 20.5, 5, 2.2) | box(canvas, 13, 21, 19, 26)
    canvas.paint(saddle, to_ramp(0.66 - 0.25 * side(canvas, 11, 21) - 0.15 * (rows > 22), RAMPS["pack_red"]), normal=FACADE_NORMAL, height=height)
    canvas.paint(saddle & ((rows == 26) | (cols == 13) | (cols == 19)) & (rows > 21), to_ramp(0.8, RAMPS["buttercup"]))
    canvas.paint(box(canvas, 16, 27, 16, 29), to_ramp(0.4, RAMPS["oak"]))
    canvas.paint(box(canvas, 15, 30, 17, 30) | box(canvas, 15, 29, 15, 30) | box(canvas, 17, 29, 17, 30), to_ramp(0.85, RAMPS[BRASS]))
    finish(canvas, foot)
    outline(canvas, opaque(canvas))


PIECES = [
    Piece("sewing_table", 2, 1.75, 0, 1.69, False, sewing_table),
    Piece("linen_chest", 2, 1.25, 0, 1.19, False, linen_chest),
    Piece("clothes_horse", 1, 1.75, 0, 1.69, False, clothes_horse),
    Piece("rocking_chair", 1, 1.75, 0, 1.69, False, rocking_chair),
    Piece("toy_chest", 1, 1.5, 0, 1.44, False, toy_chest),
    Piece("rocking_horse", 1, 1.5, 0, 1.44, False, rocking_horse),
]
