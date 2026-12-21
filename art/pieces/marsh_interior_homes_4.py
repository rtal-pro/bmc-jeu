"""Les meubles du refuge des bestioles du marais (lot 6, D31), fin des maisons : les casiers-nids, la table de
soins, les bacs de nourriture, l'enclos où dort une bestiole. Les outils sont ceux de pieces/marsh_interior_homes.py,
_2 et _3 (la règle des 600 lignes).

Mêmes règles que pieces/interior_furniture.py : l'emprise en bas de l'image, jamais en miroir, la lumière peinte
du nord-ouest, le dessus plus clair que la façade, ombres violettes et lumières jaunes, le cerne d'outline.
"""
import numpy as np
from kit.canvas import grow, noise_2d, outline, to_ramp, to_ramps
from kit.charter import RAMPS
from kit.finish import finish
from kit.furniture import jar, standing, wood
from kit.house_parts import FACADE_NORMAL, UP, box, dot
from pieces import Piece
from pieces.interior_furniture import foot_of, opaque
from pieces.marsh_interior_homes import BRASS, cloth, dome, ellipse, heart, knob, segment, side, spindle
from pieces.marsh_interior_homes_2 import folds, gingham, triangle, vessel
from pieces.marsh_interior_homes_3 import rod


def straw(canvas, mask, value, seed, height=2):
    """De la paille : des brins clairs couchés en tous sens sur un fond plus sombre."""
    strands = noise_2d(canvas, 1, 3, seed) * 0.6 + noise_2d(canvas, 3, 1, seed + 1) * 0.4
    canvas.paint(mask, to_ramps(value + 0.35 * (strands - 0.5), [RAMPS["straw"], RAMPS["buttercup"]], 0.25 + 0.4 * strands, steps=4, substeps=5), normal=UP, height=height)
    canvas.paint(mask & (strands > 0.72), to_ramp(value + 0.25, RAMPS["straw"]))


def fish(canvas, head, tail_base, girth, height):
    """Un poisson d'argent, de la tête (son œil) à la naissance de sa queue fourchue : le dos bleu tacheté, le
    ventre d'argent, la ligne qui brille ; cerné, pour se détacher de ses voisins."""
    along, offset = segment(canvas, head[0], head[1], tail_base[0], tail_base[1])
    width = girth * np.sin(np.pi * np.clip(0.18 + along * 0.82, 0, 1)) ** 0.5
    body = (along >= -0.04) & (along <= 1) & (np.abs(offset) <= width)
    back = offset < 0 if tail_base[0] >= head[0] else offset > 0
    spots = (noise_2d(canvas, 1, 1, int(head[0] * 7 + head[1])) > 0.7) & back
    canvas.paint(body, to_ramps(np.where(back, 0.5 - 0.15 * spots, 0.88) - 0.1 * along, [RAMPS["mussel"], RAMPS["glass"]], np.where(back, 0.2, 0.9), steps=2, substeps=5),
                 normal=FACADE_NORMAL, height=height)
    canvas.paint(body & (np.abs(offset) < 0.5) & (along > 0.25), to_ramp(0.98, RAMPS["glass"]))
    direction = np.array([tail_base[0] - head[0], tail_base[1] - head[1]], float)
    direction /= np.hypot(*direction)
    across_dir = np.array([-direction[1], direction[0]])
    base = np.array(tail_base, float)
    tail = triangle(canvas, tuple(base - direction), tuple(base + direction * 3.5 + across_dir * 2.8), tuple(base + direction * 3.5 - across_dir * 2.8))
    canvas.paint(tail & ~body, to_ramp(0.55, RAMPS["mussel"]), normal=FACADE_NORMAL, height=height)
    eye_x, eye_y = head[0] + direction[0] * 2, head[1] + direction[1] * 2 + (-0.6 if back is not None else 0)
    dot(canvas, round(eye_x), round(eye_y) - 1, RAMPS["eye"][0])
    outline(canvas, body | tail)
    return body | tail


# ---------------------------------------------------------------- le refuge des bestioles


def nest_boxes(canvas):
    """Les casiers-nids du refuge : neuf cases de planches, chacune sa paille et son bord peint d'une autre couleur ;
    certaines fermées d'une planchette percée (un rond, un cœur), une couverture ici, un œuf moucheté là, une plume ;
    et dans le noir d'une case, une paire d'yeux qui brillent. En haut, une enseigne à cœur."""
    foot = foot_of(canvas)                                                                 # 78
    rows, cols = canvas.ys, canvas.xs
    height = standing(canvas, foot)
    frame = box(canvas, 2, 10, 61, 75)
    wood(canvas, frame, 0.55 - 0.22 * side(canvas, 2, 61), 1460, FACADE_NORMAL, height, False)
    columns, levels = ((5, 20), (24, 39), (43, 58)), ((13, 29), (34, 50), (55, 71))
    lips = ("glass", "buttercup", "fern", "thrift", "boat_blue", "shell_orange", "verdigris", "ragged_robin", "buttercup")
    for row, (top, bottom) in enumerate(levels):
        for column, (left, right) in enumerate(columns):
            index = row * 3 + column
            cubby = box(canvas, left, top, right, bottom)
            depth = np.clip((rows - top) / (bottom - top), 0, 1)
            canvas.paint(cubby, to_ramps(0.08 + 0.2 * depth - 0.05 * side(canvas, left, right), [RAMPS["wood"], RAMPS["cave_dark"]], 0.3, steps=4, substeps=5))
            canvas.paint(box(canvas, left, top, right, top + 1), to_ramp(0.05, RAMPS["cave_dark"]))
            bedding = cubby & (rows >= bottom - 4 - 1.2 * np.sin(cols * 0.9) * (index != 4))
            straw(canvas, bedding, 0.55 - 0.15 * side(canvas, left, right), 1461 + index)
            lip = box(canvas, left - 1, bottom + 1, right + 1, bottom + 3)
            canvas.paint(lip, to_ramp(np.where(rows == bottom + 1, 0.9, 0.55) - 0.25 * side(canvas, left, right), RAMPS[lips[index]]), normal=UP, height=foot - bottom)
            centre = (left + right + 1) / 2
            if index in (1, 3, 7):                                                         # une planchette percée
                board = box(canvas, left, top + 2, right, bottom - 2)
                canvas.paint(board, to_ramps(0.66 - 0.25 * side(canvas, left, right) + 0.04 * (noise_2d(canvas, 1, 4, 1470 + index) - 0.5), [RAMPS[lips[index]], RAMPS["linen"]], 0.25,
                                             steps=4, substeps=5), normal=FACADE_NORMAL, height=height)
                hole = heart(canvas, centre, (top + bottom) / 2, 4.2) if index == 7 else ellipse(canvas, centre, (top + bottom) / 2 - 1, 4, 4)
                canvas.paint(hole, to_ramp(0.1, RAMPS["cave_dark"]))
                canvas.paint(grow(hole) & ~hole & board & (rows < (top + bottom) / 2), to_ramp(0.2, RAMPS[lips[index]]))
                peg = box(canvas, centre - 0.5, bottom - 5, centre + 0.5, bottom - 4)
                wood(canvas, peg, 0.8, 1471, FACADE_NORMAL, height)
            if index == 4:                                                                 # les yeux qui brillent dans le noir
                canvas.paint(cubby, to_ramp(0.08 + 0.1 * depth, RAMPS["cave_dark"]))
                for eye_x in (centre - 4, centre + 2):
                    eye = ellipse(canvas, eye_x + 0.5, 40.5, 1.8, 1.5)
                    canvas.paint(eye, to_ramp(0.8, RAMPS["glow"]))
                    dot(canvas, eye_x, 40, RAMPS["glow"][-1])
                    dot(canvas, eye_x + 1, 41, RAMPS["glow"][1])
                    canvas.paint(grow(eye) & ~eye & cubby, to_ramp(0.25, RAMPS["glow"]))
            if index == 0:                                                                 # une couverture pliée
                blanket = box(canvas, left + 2, bottom - 7, right - 4, bottom - 3)
                gingham(canvas, blanket, 0.8 - 0.2 * side(canvas, left, right), "boat_blue", 2, UP, 4)
            if index == 5:                                                                 # un œuf moucheté
                egg_normal, egg_lit = dome(canvas, centre, bottom - 5, 3, 3.6)
                egg = ellipse(canvas, centre, bottom - 5, 3, 3.6)
                canvas.paint(egg, to_ramp(0.35 + 0.65 * egg_lit, RAMPS["shell"]), normal=egg_normal, height=8)
                canvas.paint(egg & ((cols * 5 + rows * 3) % 7 == 0), to_ramp(0.4, RAMPS["earth"]))
            if index == 2:                                                                 # une plume
                quill, _ = rod(canvas, left + 4, bottom - 3, right - 3, top + 5, 1)
                vane = (np.abs(segment(canvas, left + 4, bottom - 3, right - 3, top + 5)[1]) < 2.4) & (segment(canvas, left + 4, bottom - 3, right - 3, top + 5)[0] > 0.3) & \
                       (segment(canvas, left + 4, bottom - 3, right - 3, top + 5)[0] < 1)
                canvas.paint(vane, to_ramp(0.7 + 0.2 * ((cols + rows) % 2), RAMPS["glass"]))
                canvas.paint(quill, to_ramp(0.95, RAMPS["whitewash"]))
            if index == 8:                                                                 # une écuelle d'eau
                dish = ellipse(canvas, centre, bottom - 4, 5, 2)
                canvas.paint(dish, to_ramp(0.8 - 0.3 * side(canvas, left, right), RAMPS["whitewash"]), normal=UP, height=6)
                canvas.paint(ellipse(canvas, centre, bottom - 4.3, 3.8, 1.2), to_ramp(0.6, RAMPS["fall"]))
    for label_x, label_y in ((9, 31), (47, 52)):                                            # les étiquettes punaisées
        label = box(canvas, label_x, label_y, label_x + 7, label_y + 2)
        canvas.paint(label, to_ramp(0.95, RAMPS["whitewash"]))
        canvas.paint(label & (rows == label_y + 1) & (cols % 2 == 1) & (cols < label_x + 6), to_ramp(0.45, RAMPS["navy_wool"]))
    # la corniche et l'enseigne au cœur
    cornice = box(canvas, 0, 6, 63, 9)
    wood(canvas, cornice, np.where(rows == 6, 0.92, 0.5 - 0.06 * (rows - 6)) - 0.2 * side(canvas, 0, 63), 1480, UP, foot - 6)
    sign = box(canvas, 22, 0, 41, 6)
    wood(canvas, sign, 0.75 - 0.25 * side(canvas, 22, 41), 1481, FACADE_NORMAL, height)
    canvas.paint(heart(canvas, 31.5, 3, 2.4), to_ramp(0.62, RAMPS["shutter_red"]))
    canvas.paint(box(canvas, 25, 3, 28, 3) | box(canvas, 35, 3, 38, 3), to_ramp(0.35, RAMPS["oak"]))
    for foot_x in (2, 57):
        canvas.paint(box(canvas, foot_x, 76, foot_x + 4, foot), to_ramp(0.4 - 0.2 * side(canvas, foot_x, foot_x + 4), RAMPS["oak"]), normal=FACADE_NORMAL, height=height)
    finish(canvas, foot)
    outline(canvas, opaque(canvas))


def exam_table(canvas):
    """La table de soins du refuge, couverte d'une serviette blanche à liteaux bleus : la cuvette émaillée, la
    boîte à pansements à croix verte, deux rouleaux de bande, les ciseaux, la loupe de laiton ; au fond, trois flacons (ambre, vert, bleu) étiquetés et le
    bocal de coton ; dessous, l'étagère des serviettes pliées et un panier."""
    foot = foot_of(canvas)                                                                 # 54
    rows, cols = canvas.ys, canvas.xs
    height = standing(canvas, foot)
    # les flacons et le bocal, au fond
    for centre, ramp, label in ((42, "ochre", "whitewash"), (49, "boat_green", "linen"), (56, "shutter_blue", "whitewash")):
        flask, across = vessel(canvas, centre, 15, 28, lambda depth: np.where(depth < 0.3, 1.6, 3.2), ramp, foot, 0.8, 0.5)
        canvas.paint(flask & (rows >= 21) & (rows <= 24), to_ramp(0.92 - 0.2 * (across + 1) / 2, RAMPS[label]))
        canvas.paint(flask & (rows == 22) & (np.abs(across) < 0.6) & (cols % 2 == 0), to_ramp(0.4, RAMPS["navy_wool"]))
        canvas.paint(box(canvas, centre - 1, 12, centre, 14), to_ramp(0.6, RAMPS["oak"]))
    jar(canvas, 33, 28, 4, 10, "whitewash", foot)
    canvas.paint(ellipse(canvas, 32.5, 18, 3.5, 1.6), to_ramp(0.95, RAMPS["whitewash"]))   # le coton qui dépasse
    # la serviette sur le plateau, qui tombe devant
    towel_top = box(canvas, 2, 26, 61, 33)
    cloth(canvas, towel_top, 0.92 - 0.15 * side(canvas, 2, 61), ("whitewash", "linen"), 0.3, UP, foot - 26, 1490)
    towel_front = box(canvas, 2, 34, 61, 39) & (rows <= 38 + (cols % 5 == 2))
    cloth(canvas, towel_front, 0.74 - 0.2 * side(canvas, 2, 61) + folds(canvas, 2, 61, 6) * 0.5, ("whitewash", "linen"), 0.3, FACADE_NORMAL, height, 1491)
    canvas.paint(towel_front & ((rows == 36) | (rows == 37)), to_ramp(0.58 - 0.2 * side(canvas, 2, 61), RAMPS["shutter_blue"]))
    canvas.paint(box(canvas, 2, 26, 61, 26), to_ramp(0.98, RAMPS["whitewash"]))
    # la cuvette, les bandes, les ciseaux, la loupe
    basin = ellipse(canvas, 13, 29.5, 8, 3.2)
    canvas.paint(basin, to_ramp(0.92 - 0.25 * side(canvas, 5, 21), RAMPS["whitewash"]), normal=UP, height=foot - 27)
    canvas.paint(basin & ~ellipse(canvas, 13, 29.5, 6.8, 2.4), to_ramp(0.55, RAMPS["shutter_blue"]))
    canvas.paint(ellipse(canvas, 13, 29.8, 6, 1.8), to_ramp(0.6 + 0.15 * (cols < 11), RAMPS["fall"]))
    for roll_x, roll_y in ((25, 29.5), (30, 31)):
        roll_normal, roll_lit = dome(canvas, roll_x, roll_y, 2.6, 2.6)
        roll = ellipse(canvas, roll_x, roll_y, 2.6, 2.6)
        canvas.paint(roll, to_ramp(0.45 + 0.55 * roll_lit, RAMPS["linen"]), normal=roll_normal, height=foot - 27)
        canvas.paint(roll & (np.abs(np.hypot(cols + 0.5 - roll_x, rows + 0.5 - roll_y) - 1.3) < 0.4), to_ramp(0.5, RAMPS["linen"]))
    canvas.paint(box(canvas, 32, 31, 37, 31), to_ramp(0.85, RAMPS["linen"]))               # la bande qui se déroule
    for blade_y0, blade_y1 in ((28, 31), (31, 28)):
        blade, _ = rod(canvas, 39, blade_y0, 46, blade_y1, 1)
        canvas.paint(blade, to_ramp(0.9 - 0.3 * side(canvas, 39, 46), RAMPS["chalk_cool"]))
    canvas.paint(ellipse(canvas, 47.5, 28, 1.4, 1.1) | ellipse(canvas, 47.5, 31, 1.4, 1.1), to_ramp(0.6, RAMPS["boat_green"]))
    lens = ellipse(canvas, 54, 29, 3.6, 2.4)
    canvas.paint(lens, to_ramp(0.85, RAMPS[BRASS]), normal=UP, height=foot - 27)
    canvas.paint(ellipse(canvas, 54, 29, 2.6, 1.5), to_ramp(0.75 + 0.2 * (cols < 54), RAMPS["glass"]))
    handle, _ = rod(canvas, 57, 31, 61, 33, 1.4)
    canvas.paint(handle, to_ramp(0.5, RAMPS["wood"]))
    # la boîte à pansements de fer-blanc, sa croix verte de pharmacie
    tin_box = box(canvas, 20, 18, 29, 26)
    canvas.paint(tin_box, to_ramp(0.92 - 0.3 * side(canvas, 20, 29), RAMPS["whitewash"]), normal=FACADE_NORMAL, height=height)
    canvas.paint(box(canvas, 20, 18, 29, 19), to_ramp(0.98, RAMPS["whitewash"]), normal=UP, height=foot - 18)
    cross = box(canvas, 24, 20, 25, 25) | box(canvas, 22, 22, 27, 23)
    canvas.paint(cross, to_ramp(0.62 - 0.15 * side(canvas, 22, 27), RAMPS["fern"]))
    # le bâti, l'étagère, les serviettes, le panier
    for leg_x in (3, 57):
        spindle(canvas, leg_x + 2, foot, leg_x + 2, 40, 3.6, 1492 + leg_x, height, ("oak", "wood"), beads=2)
    shelf = box(canvas, 4, 47, 59, 49)
    wood(canvas, shelf, np.where(rows == 47, 0.8, 0.45) - 0.2 * side(canvas, 4, 59), 1494, UP, 6)
    for left, ramp in ((9, "glass"), (18, "thrift")):
        stack = box(canvas, left, 41, left + 7, 46)
        cloth(canvas, stack, 0.82 - 0.25 * side(canvas, left, left + 7) - 0.1 * ((rows - 41) % 2), ("whitewash", ramp), 0.6, FACADE_NORMAL, height, 1495 + left)
    basket = box(canvas, 36, 41, 52, 46) & (np.abs(cols + 0.5 - 44) < 8 - 0.3 * (46 - rows))
    weave = ((cols // 2 + rows // 2) % 2) * 0.12
    canvas.paint(basket, to_ramps(0.6 - 0.3 * side(canvas, 36, 52) + weave, [RAMPS["straw"], RAMPS["oak"]], 0.35, steps=4, substeps=5), normal=FACADE_NORMAL, height=height)
    canvas.paint(ellipse(canvas, 41, 41, 2, 1.4) | ellipse(canvas, 46, 41, 2, 1.4), to_ramp(0.9, RAMPS["linen"]))
    finish(canvas, foot)
    outline(canvas, opaque(canvas))


def feed_bins(canvas):
    """Les bacs de nourriture du refuge : la caisse de grain d'or et sa pelle de fer-blanc, l'étiquette à l'épi ;
    devant, le seau de zinc d'où dépassent trois poissons d'argent, la queue en l'air ; quelques grains tombés."""
    foot = foot_of(canvas)                                                                 # 46
    rows, cols = canvas.ys, canvas.xs
    height = standing(canvas, foot)
    crate_front = box(canvas, 2, 22, 20, 43)
    wood(canvas, crate_front, 0.55 - 0.22 * side(canvas, 2, 20) - 0.12 * ((rows - 22) % 7 == 0), 1500, FACADE_NORMAL, height)
    canvas.paint(box(canvas, 2, 22, 20, 22), to_ramp(0.9, RAMPS["oak"]))
    grain_normal, grain_lit = dome(canvas, 11, 20, 9.5, 4)
    grain = (ellipse(canvas, 11, 20, 9.5, 4) & (rows <= 21)) | box(canvas, 2, 18, 20, 21)
    seeds = noise_2d(canvas, 1, 1, 1501)
    canvas.paint(grain, to_ramps(0.35 + 0.55 * grain_lit + 0.18 * (seeds - 0.5), [RAMPS["buttercup"], RAMPS["straw"]], 0.3 + 0.4 * seeds, steps=4, substeps=5),
                 normal=grain_normal, height=foot - 18)
    label = box(canvas, 5, 27, 15, 36)
    canvas.paint(label, to_ramp(0.92 - 0.15 * side(canvas, 5, 15), RAMPS["linen"]))
    canvas.paint(box(canvas, 10, 29, 10, 35), to_ramp(0.45, RAMPS["ochre"]))               # l'épi peint
    for grain_y in (29, 31, 33):
        canvas.paint(box(canvas, 8, grain_y, 9, grain_y) | box(canvas, 11, grain_y + 1, 12, grain_y + 1), to_ramp(0.65, RAMPS["buttercup"]))
    scoop_handle, _ = rod(canvas, 13, 17, 18, 9, 1.5)
    canvas.paint(scoop_handle, to_ramp(0.8, RAMPS["chalk_cool"]))
    scoop = ellipse(canvas, 12, 18, 3.2, 1.8)
    canvas.paint(scoop, to_ramp(0.9 - 0.4 * side(canvas, 9, 15), RAMPS["chalk_cool"]), normal=UP, height=foot - 17)
    # le seau de zinc, et les poissons d'argent entassés dessus
    bucket, across = vessel(canvas, 22.5, 29, 45, lambda depth: 7.5 - 1.4 * depth, "chalk_cool", foot, 0.82, 0.5)
    canvas.paint(bucket & ((rows == 32) | (rows == 41)), to_ramp(0.95 - 0.5 * (across + 1) / 2, RAMPS["chalk_cool"]))
    canvas.paint(bucket & (rows >= 33) & (rows <= 40) & ((cols + rows) % 5 == 0), to_ramp(0.5, RAMPS["chalk_cool"]))   # la tôle martelée
    rim = ellipse(canvas, 22.5, 29, 7.5, 2) & ~ellipse(canvas, 22.5, 29.3, 6.3, 1.2)
    canvas.paint(ellipse(canvas, 22.5, 29, 7.5, 2), to_ramp(0.25, RAMPS["slate"]))
    canvas.paint(rim, to_ramp(0.95 - 0.4 * side(canvas, 15, 30), RAMPS["chalk_cool"]), normal=UP, height=foot - 28)
    bail = (np.abs(np.hypot((cols + 0.5 - 22.5) / 7.5, (rows + 0.5 - 29) / 9) - 1) < 0.09) & (rows < 29)
    canvas.paint(bail, to_ramp(0.55, RAMPS["slate"]))
    for head, tail_base, girth in (((25, 15), (21, 26), 2.4), ((14, 25), (26, 22), 2.8), ((19, 28.5), (30.5, 27.5), 2.6)):
        fish(canvas, head, tail_base, girth, height)
    for spill_x, spill_y in ((3, 45), (6, 44), (9, 45), (13, 45)):
        dot(canvas, spill_x, spill_y, RAMPS["buttercup"][3])
    finish(canvas, foot)
    outline(canvas, opaque(canvas))


def creature_pen(canvas):
    """L'enclos bas des petits : quatre côtés de planches et leurs poteaux ronds, la litière de paille, une écuelle
    d'eau, une pelote de laine ; au milieu, sur un coussin de vichy bleu, une bestiole ronde et douce qui dort, roulée
    en boule : un blanchon (un bébé phoque) tout blanc, les yeux fermés, le nez rose, les joues roses."""
    foot = foot_of(canvas)                                                                 # 46
    rows, cols = canvas.ys, canvas.xs
    height = standing(canvas, foot)
    fence_tall = 9
    north, south, west, east = 15, 44, 5, 58
    bedding = box(canvas, west + 1, north - 1, east - 1, south - 2)
    straw(canvas, bedding, 0.62 - 0.15 * side(canvas, west, east), 1510)
    # la rambarde du nord, vue de face
    for y_rail in (north - fence_tall + 1, north - 4):
        rail = box(canvas, west, y_rail, east, y_rail + 1)
        wood(canvas, rail, np.where(rows == y_rail, 0.85, 0.5) - 0.2 * side(canvas, west, east), 1511 + y_rail, FACADE_NORMAL, height)
    # le coussin, la bestiole
    cushion = ellipse(canvas, 31, 30, 15, 6.5)
    gingham(canvas, cushion, 0.9 - 0.2 * side(canvas, 16, 46) - 0.12 * (rows > 32), "boat_blue", 2, UP, 4)
    canvas.paint(cushion & ~ellipse(canvas, 31, 30, 13.8, 5.4), to_ramp(0.55 - 0.2 * side(canvas, 16, 46), RAMPS["boat_blue"]))   # le passepoil
    fur = 0.06 * (noise_2d(canvas, 1, 1, 1512) - 0.5) + 0.05 * (noise_2d(canvas, 2, 2, 1513) - 0.5)
    pup_normal, pup_lit = dome(canvas, 31, 25, 11.5, 7.5)
    pup = ellipse(canvas, 31, 25, 11.5, 7.5) | ellipse(canvas, 22, 23.5, 7, 6.5)
    canvas.paint(pup, to_ramps(0.3 + 0.7 * pup_lit + fur, [RAMPS["whitewash"], RAMPS["clover_flower"]], 0.25 + 0.3 * (1 - pup_lit), steps=4, substeps=5), normal=pup_normal, height=12)
    head_normal, head_lit = dome(canvas, 22, 23.5, 7, 6.5)
    head = ellipse(canvas, 22, 23.5, 7, 6.5)
    canvas.paint(head, to_ramps(0.35 + 0.65 * head_lit + fur, [RAMPS["whitewash"], RAMPS["clover_flower"]], 0.2 + 0.3 * (1 - head_lit), steps=4, substeps=5), normal=head_normal, height=14)
    flipper = triangle(canvas, (41, 26), (46, 22.5), (46.5, 28.5))
    canvas.paint(flipper, to_ramp(0.62 - 0.15 * side(canvas, 41, 47), RAMPS["clover_flower"]), normal=UP, height=10)
    canvas.paint(ellipse(canvas, 27, 30, 3.5, 1.4), to_ramp(0.6, RAMPS["clover_flower"]))   # la nageoire repliée
    for eye_x in (18.5, 23.5):                                                             # les yeux fermés, deux petits arcs
        canvas.paint(box(canvas, eye_x - 1, 23, eye_x + 1, 23) & ~box(canvas, eye_x, 23, eye_x, 23) | box(canvas, eye_x, 24, eye_x, 24), RAMPS["eye"][1])
    canvas.paint(box(canvas, 20, 25, 21, 26), to_ramp(0.55, RAMPS["thrift"]))              # le nez
    canvas.paint(box(canvas, 16, 25, 17, 25) | box(canvas, 25, 25, 26, 25), to_ramp(0.75, RAMPS["thrift"]))   # les joues
    for whisker_x, whisker_y in ((17, 27), (24, 27), (18, 28)):
        dot(canvas, whisker_x, whisker_y, RAMPS["clover_flower"][0])
    # l'écuelle, la pelote
    bowl = ellipse(canvas, 50, 20, 4.5, 2.2)
    canvas.paint(bowl, to_ramp(0.75 - 0.3 * side(canvas, 45, 55), RAMPS["boat_blue"]), normal=UP, height=4)
    canvas.paint(ellipse(canvas, 50, 19.8, 3.3, 1.3), to_ramp(0.65, RAMPS["fall"]))
    yarn_normal, yarn_lit = dome(canvas, 10, 22, 3.2, 3)
    yarn = ellipse(canvas, 10, 22, 3.2, 3)
    canvas.paint(yarn, to_ramp(0.3 + 0.7 * yarn_lit - 0.12 * ((cols + 2 * rows) % 3 == 0), RAMPS["geranium"]), normal=yarn_normal, height=5)
    strand, _ = rod(canvas, 12, 24, 15, 30, 0.9)
    canvas.paint(strand, to_ramp(0.6, RAMPS["geranium"]))
    # les côtés en enfilade et la rambarde du sud, devant
    for side_x, shade_shift in ((west, 0.0), (east - 1, 0.12)):
        side_rail = box(canvas, side_x, north - fence_tall + 1, side_x + 1, south - fence_tall + 1)
        wood(canvas, side_rail, 0.8 - 0.3 * (cols > side_x) - shade_shift, 1514 + side_x, UP, fence_tall, False)
    for y_rail in (south - fence_tall + 1, south - 4):
        rail = box(canvas, west, y_rail, east, y_rail + 1)
        wood(canvas, rail, np.where(rows == y_rail, 0.9, 0.52) - 0.2 * side(canvas, west, east), 1515 + y_rail, FACADE_NORMAL, height)
    for post_x in (west - 1, 31, east - 2):
        for post_foot in (north, south + 1):
            post = box(canvas, post_x, post_foot - fence_tall - 1, post_x + 2, post_foot)
            wood(canvas, post, 0.72 - 0.35 * side(canvas, post_x, post_x + 2), 1516 + post_x + post_foot, FACADE_NORMAL, height, False)
            knob(canvas, post_x + 1.5, post_foot - fence_tall - 1.5, 1.8, "oak", height, shine=False)
    finish(canvas, foot)
    outline(canvas, opaque(canvas))


PIECES = [
    Piece("nest_boxes", 2, 2.5, 0, 2.44, False, nest_boxes),
    Piece("exam_table", 2, 1.75, 0, 1.69, False, exam_table),
    Piece("feed_bins", 1, 1.5, 0, 1.44, False, feed_bins),
    Piece("creature_pen", 2, 1.5, 0, 1.44, False, creature_pen),
]
