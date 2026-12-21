"""Les meubles des métiers du marais (lot 6, D31), troisième de trois fichiers : la maison du maraîcher. Les outils
de dessin sont dans pieces/marsh_interior_trades.py ; mêmes règles.
"""
import numpy as np
from kit.canvas import noise_2d, outline
from kit.charter import RAMPS
from kit.finish import finish
from kit.furniture import standing, wood
from kit.house_parts import FACADE_NORMAL, UP, box, dot
from pieces import Piece
from pieces.interior_furniture import foot_of, opaque
from pieces.interior_room import wall_hung
from pieces.marsh_interior_trades import bulge, close, ellipse, face, iron_work, rod, stroke, timber, tone


# ---------------------------------------------------------------- la maison du maraîcher


def wicker(canvas, mask, value, foot, names=("straw", "oak"), hue=0.35):
    """De l'osier tressé : des brins qui passent dessus-dessous, un rang plus sombre tous les trois points."""
    weave = ((canvas.xs // 2 + canvas.ys // 3) % 2) * 0.14 - 0.16 * (canvas.ys % 3 == 2)
    face(canvas, mask, tone(value + weave + 0.05 * (noise_2d(canvas, 1, 1, 1500) - 0.5), names, hue), foot)


def cauliflower(canvas, cx, cy, radius, foot, seed):
    """Un chou-fleur de Saint-Omer : la pomme blanc crème en bouquets serrés, ses feuilles vert-bleu nervurées qui
    l'enveloppent et remontent devant."""
    xs, ys = canvas.xs, canvas.ys
    angle = np.arctan2(ys + 0.5 - cy, xs + 0.5 - cx)
    leaves = ellipse(canvas, cx, cy + 1.2, radius + 2.6 + 0.8 * np.sin(angle * 5 + seed), radius * 0.8 + 2)
    canvas.paint(leaves, tone(0.5 - 0.25 * (xs - cx) / radius - 0.1 * (ys - cy) / radius + 0.3 * (np.abs(np.sin(angle * 2.5 + seed)) < 0.12), ("fen_cool", "leaf"), 0.5), normal=UP, height=standing(canvas, foot) + 4)
    curd = ellipse(canvas, cx, cy, radius, radius * 0.78)
    bumps = noise_2d(canvas, 1.7, 1.7, seed)
    canvas.paint(curd, tone(0.82 - 0.22 * (xs - cx) / radius - 0.2 * (ys - cy) / radius + 0.3 * (bumps - 0.5), ("linen", "whitewash", "buttercup"), 0.35 + 0.2 * (bumps > 0.7)), normal=bulge((xs - cx) / radius, (ys - cy) / radius), height=standing(canvas, foot) + 6)
    wrap = (ellipse(canvas, cx - radius * 0.75, cy + radius * 0.55, 2.4, 1.6) | ellipse(canvas, cx + radius * 0.7, cy + radius * 0.6, 2.4, 1.6)) & ~ellipse(canvas, cx, cy - 1, radius * 0.6, radius * 0.45)
    canvas.paint(wrap, tone(0.55 - 0.2 * (xs > cx), ("fen_cool", "leaf"), 0.6))
    outline(canvas, leaves | curd)


def round_head(canvas, cx, cy, rx, ry, names, hue, foot):
    """Un chou pommé : les feuilles du bord sombres, le cœur clair, les nervures qui rayonnent ; cerné."""
    dx, dy = (canvas.xs + 0.5 - cx) / rx, (canvas.ys + 0.5 - cy) / ry
    distance, angle = dx ** 2 + dy ** 2, np.arctan2(dy, dx)
    body = distance < 1
    value = 0.38 + 0.5 * (1 - distance) - 0.22 * (dx + dy) / 2 - 0.22 * ((np.abs(np.sin(angle * 2.5)) < 0.28) & (distance > 0.2))
    canvas.paint(body, tone(value, names, hue), normal=bulge(dx, dy), height=standing(canvas, foot) + 6)
    outline(canvas, body)
    return body


def leek(canvas, x0, y0, x1, y1, foot):
    """Un poireau debout : le fût blanc, le vert tendre qui monte, les feuilles vert-bleu qui s'ouvrent en éventail."""
    stalk, along = rod(canvas, x0, y0, x1, y1, 1.4, ("linen", "whitewash"), 0.85, foot, 0.4)
    canvas.paint(stalk & (along > 0.42), tone(0.8 - 0.4 * (canvas.xs + 0.5 > x1) - 0.3 * np.clip((along - 0.42) * 3, 0, 1), ("fern", "fen_cool"), np.clip((along - 0.42) * 2.5, 0, 1)))
    fan = np.zeros(canvas.xs.shape, bool)
    for tip_dx, tip_dy in ((-4, -5), (3.5, -6), (0.5, -8)):
        leaf, _ = rod(canvas, x1, y1 + 1, x1 + tip_dx, y1 + tip_dy, 1.0, ("fen_cool", "leaf"), 0.5, foot, 0.5, shine=0.1)
        fan |= leaf
    canvas.paint(box(canvas, round(x0) - 1, round(y0) + 1, round(x0) + 1, round(y0) + 1) & (canvas.xs % 2 == 0), RAMPS["straw"][2])
    outline(canvas, stalk | fan)


def carrot_root(canvas, x0, y0, x1, y1, foot):
    """Une carotte couchée : la racine orange qui s'effile, ses stries, ses fanes au collet."""
    mask, along, across, _ = stroke(canvas, x0, y0, x1, y1, 1.8)
    root = mask & (np.abs(across) < 1 - 0.75 * along)
    canvas.paint(root, tone(0.62 - 0.3 * across - 0.15 * ((along * 9) % 1 < 0.2), ("berry", "starfish"), 0.4), normal=bulge(-across * 0.6, across * 0.6), height=standing(canvas, foot) + 2)
    fronds = np.zeros(canvas.xs.shape, bool)
    for tip_dx, tip_dy in ((-3, -3), (-4, 0), (-2, -4.5)):
        frond, _ = rod(canvas, x0, y0, x0 + tip_dx, y0 + tip_dy, 0.6, ("fern", "leaf"), 0.6, foot, 0.4, shine=0)
        fronds |= frond
    outline(canvas, root | fronds)


def bulb(canvas, cx, cy, rx, ry, names, hue, foot):
    """Un oignon ou une tête d'ail : la panse veinée, le col pointu, le reflet de la pelure, les racines."""
    xs, ys = canvas.xs, canvas.ys
    body = ellipse(canvas, cx, cy, rx, ry) | ((np.abs(xs + 0.5 - cx) < 0.6 + 0.5 * (ys + 0.5 - (cy - ry - 2))) & (ys + 0.5 > cy - ry - 2) & (ys + 0.5 < cy))
    veins = 0.14 * (np.cos((xs + 0.5 - cx) / rx * 4.5) > 0.55)
    canvas.paint(body, tone(0.62 - 0.32 * (xs - cx) / rx - 0.25 * (ys - cy) / ry + veins, names, hue), normal=bulge((xs - cx) / rx, (ys - cy) / ry), height=standing(canvas, foot) + 20)
    dot(canvas, int(cx - rx * 0.45), int(cy - ry * 0.4), tone(0.95, names, hue))
    canvas.paint(box(canvas, int(cx) - 1, int(cy + ry), int(cx) + 1, int(cy + ry)) & (xs % 2 == int(cx) % 2), RAMPS["straw"][3])
    return body


def seed_cabinet(canvas):
    """Le meuble à semences : trente petits tiroirs de chêne à étiquettes émaillées et boutons de laiton, dans un
    bâti peint en vert ; deux tiroirs tirés montrent les haricots et les pois. Dessus : une caissette de sachets de
    graines illustrés, un bocal de haricots, une pelote de ficelle, la boîte rouge des semis, un plantoir."""
    foot, xs, ys = foot_of(canvas), canvas.xs, canvas.ys
    top = box(canvas, 2, 19, 61, 25)
    wood(canvas, top, 0.8 - 0.15 * (xs / 61) + 0.1 * (ys == 19), 1510, UP, foot - 19, True, ("oak", "straw"), 0.5)
    body = box(canvas, 2, 26, 61, foot - 4)
    face(canvas, body, tone(0.5 - 0.16 * (xs / 61) + 0.1 * (noise_2d(canvas, 1, 6, 1511) - 0.5), ("shutter_green", "boat_green"), 0.4), foot)
    worn = body & ((xs <= 3) | (ys == 26)) & (noise_2d(canvas, 1, 1, 1512) > 0.4)
    canvas.paint(worn, tone(0.7, ("oak", "straw"), 0.5))
    plinth = box(canvas, 1, foot - 3, 62, foot)
    face(canvas, plinth, tone(0.35 - 0.12 * (xs / 62) + 0.15 * (ys == foot - 3), ("shutter_green", "boat_green"), 0.3), foot)
    seeds = (("geranium", "shell_orange"), ("fern", "meadow"), ("buttercup", "straw"), ("ragged_robin", "thrift"), ("linen", "whitewash"), ("earth_red", "oak"))
    drawn = np.zeros(xs.shape, bool)
    for row in range(6):
        for column in range(5):
            x0, y0 = 5 + column * 11, 28 + row * 6
            pulled = 3 if (row, column) in ((1, 3), (3, 0), (4, 2)) else 0
            if pulled:
                inside = box(canvas, x0 + 1, y0, x0 + 8, y0 + 2)
                beans = noise_2d(canvas, 1.2, 1.2, 1513 + row * 5 + column)
                canvas.paint(inside, tone(0.45 + 0.45 * beans - 0.2 * (ys == y0), seeds[(row + column) % 6], 0.4), normal=UP, height=foot - y0)
                canvas.paint(box(canvas, x0, y0, x0, y0 + 2) | box(canvas, x0 + 9, y0, x0 + 9, y0 + 2), tone(0.55, ("oak", "wood"), 0.4))
            front = box(canvas, x0, y0 + pulled, x0 + 9, y0 + 4 + pulled)
            timber(canvas, front, 0.64 - 0.08 * row / 5 + 0.12 * (ys == y0 + pulled) - 0.2 * (ys == y0 + 4 + pulled), 1520 + row * 5 + column, foot, True, ("straw", "oak"), 0.5, ring=False)
            canvas.paint(box(canvas, x0 + 2, y0 + 1 + pulled, x0 + 7, y0 + 2 + pulled), tone(0.92 - 0.12 * (xs > x0 + 5), "whitewash"))
            canvas.paint(box(canvas, x0 + 3, y0 + 1 + pulled, x0 + 4, y0 + 2 + pulled), tone(0.6, seeds[(row * 2 + column) % 6], 0.4))
            canvas.paint(box(canvas, x0 + 4, y0 + 3 + pulled, x0 + 5, y0 + 3 + pulled), RAMPS["buttercup"][3])
            drawn |= front | (box(canvas, x0, y0, x0 + 9, y0 + 2) if pulled else front)
    canvas.paint(box(canvas, 5, 33, 58, 33) & ~drawn | box(canvas, 5, 39, 58, 39) & ~drawn, tone(0.2, ("shutter_green", "boat_green"), 0.4))
    outline(canvas, body | top | plinth)
    for row in range(6):
        for column in range(5):
            x0, y0 = 5 + column * 11, 28 + row * 6
            if (row, column) in ((1, 3), (3, 0), (4, 2)):
                outline(canvas, box(canvas, x0, y0, x0 + 9, y0 + 7))
    # sur le dessus
    crate_front = box(canvas, 5, 17, 25, 23)
    for index, picture in enumerate(("starfish", "geranium", "meadow", "ragged_robin", "buttercup", "fern")):
        packet_x = 6 + index * 3
        packet = box(canvas, packet_x, 9 + (index * 2) % 3, packet_x + 2, 17)
        face(canvas, packet, tone(0.9 - 0.25 * (xs == packet_x + 2), ("whitewash", "wash_ochre"), 0.2 + 0.3 * (index % 2)), foot)
        canvas.paint(box(canvas, packet_x, 12 + (index * 2) % 3, packet_x + 1, 13 + (index * 2) % 3), tone(0.65, picture))
        outline(canvas, packet)
    timber(canvas, crate_front, 0.58 - 0.15 * (xs - 5) / 20 - 0.15 * (ys % 3 == 1), 1530, foot, True, ("straw", "oak"), 0.5)
    jar_body = box(canvas, 28, 10, 35, 23)
    face(canvas, jar_body, tone(0.88 - 0.3 * (xs - 28) / 7, ("chalk_cool", "glass"), 0.25), foot, bulge((xs - 31.5) / 4, 0))
    beans = jar_body & (ys >= 13) & (xs > 28) & (xs < 35)
    canvas.paint(beans, tone(0.4 + 0.4 * (noise_2d(canvas, 1.4, 1.2, 1531) > 0.5) - 0.15 * (xs > 32), ("geranium", "linen"), 0.3 + 0.4 * ((xs + ys) % 3 == 0)))
    canvas.paint(jar_body & (xs == 29) & (ys > 10) & (ys < 22), RAMPS["glass"][-1])
    lid = box(canvas, 28, 8, 35, 9)
    canvas.paint(lid, tone(0.7 - 0.3 * (xs - 28) / 7, ("trefoil", "buttercup"), 0.4))
    outline(canvas, jar_body | lid)
    twine = ellipse(canvas, 41, 20, 3.6, 3.4)
    face(canvas, twine, tone(0.62 - 0.3 * (xs - 38) / 7 - 0.2 * (ys - 17) / 7 + 0.15 * ((xs - ys) % 3 == 0), ("meadow_warm", "straw"), 0.4), foot, bulge((xs - 41) / 3.6, (ys - 20) / 3.4))
    tail, _ = rod(canvas, 44, 22, 47, 24, 0.5, ("meadow_warm", "straw"), 0.6, foot, 0.4, shine=0)
    tin = box(canvas, 49, 13, 57, 23)
    face(canvas, tin, tone(0.66 - 0.35 * (xs - 49) / 8, ("shutter_red", "pack_red"), 0.4), foot, bulge((xs - 53) / 4.5, 0))
    canvas.paint(box(canvas, 50, 16, 56, 19), tone(0.9 - 0.15 * (xs > 53), ("whitewash", "wash_ochre"), 0.3))
    canvas.paint((np.abs(xs + 0.5 - 53) < 1.6 - 0.35 * (ys - 17)) & (ys >= 17) & (ys <= 19), tone(0.7 - 0.2 * (xs > 53), ("berry", "starfish"), 0.4))      # une carotte dessinée
    canvas.paint(box(canvas, 52, 16, 54, 16) & (xs != 53) | box(canvas, 53, 15, 53, 16), RAMPS["fern"][2])
    canvas.paint(box(canvas, 49, 12, 57, 12), tone(0.8 - 0.3 * (xs > 53), ("slate", "chalk_cool"), 0.4))
    outline(canvas, twine | tail | tin | box(canvas, 49, 12, 57, 12))
    dibber, along = rod(canvas, 38, 25, 47, 24, 0.9, ("oak", "straw"), 0.66, foot, 0.4)
    canvas.paint(dibber & (along > 0.8), tone(0.75, ("slate", "chalk_cool"), 0.4))
    outline(canvas, dibber)
    close(canvas, foot)


def vegetable_baskets(canvas):
    """Les paniers d'osier du maraîcher, débordants : des choux-fleurs dans le grand, des choux verts et un chou
    rouge dans le bas, des poireaux debout dans le haut ; devant, une cagette de chicons et une botte de carottes."""
    foot, xs, ys = foot_of(canvas), canvas.xs, canvas.ys
    tall = box(canvas, 40, 19, 60, 34) & (np.abs(xs + 0.5 - 50) < 10.5 - 0.12 * (ys - 19))       # le haut panier des poireaux
    wicker(canvas, tall, 0.58 - 0.3 * (xs - 40) / 20, foot)
    canvas.paint(ellipse(canvas, 50, 19, 10.5, 2.4), tone(0.12, ("oak", "wood"), 0.5))
    for index, (leek_x, top) in enumerate(((43, 6), (47, 3), (51, 5), (55, 2), (58, 7))):
        leek(canvas, leek_x + 0.3 * index - 0.6, 22, leek_x + (index - 2) * 0.8, top + 6, foot)
    canvas.paint(box(canvas, 39, 19, 61, 20) & (np.abs(xs + 0.5 - 50) < 11), tone(0.8 - 0.3 * (xs - 39) / 22, ("straw", "oak"), 0.3))
    outline(canvas, tall | box(canvas, 39, 19, 61, 20))
    big = box(canvas, 2, 21, 23, 35) & (np.abs(xs + 0.5 - 12.5) < 10.5 - 0.15 * (ys - 21))        # le grand panier des choux-fleurs
    wicker(canvas, big, 0.6 - 0.3 * (xs - 2) / 21, foot)
    outline(canvas, big)
    for cx, cy, radius, seed in ((7, 17, 4.6, 1540), (17, 15.5, 4.8, 1541), (12, 20.5, 4.4, 1542)):
        cauliflower(canvas, cx, cy, radius, foot, seed)
    rim = box(canvas, 1, 21, 24, 23) & (np.abs(xs + 0.5 - 12.5) < 11.5)
    canvas.paint(rim, tone(0.82 - 0.3 * (xs - 1) / 23 - 0.2 * (ys == 23), ("straw", "oak"), 0.3), normal=UP, height=foot - 21)
    outline(canvas, rim)
    low = box(canvas, 18, 29, 41, foot) & (np.abs(xs + 0.5 - 29.5) < 11.5 - 0.2 * (ys - 29))      # le panier bas des choux
    for cx, cy, rx, names, hue in ((24, 24, 4.6, ("leaf", "fen_warm"), 0.4), (34.5, 23.5, 4.6, ("thrift", "forget_me_not"), 0.45), (29, 27, 5, ("leaf", "fen_warm"), 0.6)):
        round_head(canvas, cx, cy, rx, rx * 0.86, names, hue, foot)
    wicker(canvas, low, 0.62 - 0.3 * (xs - 18) / 23, foot)
    canvas.paint(box(canvas, 17, 29, 42, 30) & (np.abs(xs + 0.5 - 29.5) < 12.5), tone(0.85 - 0.3 * (xs - 17) / 25, ("straw", "oak"), 0.3), normal=UP, height=foot - 29)
    handle = (np.abs(np.hypot(xs + 0.5 - 29.5, (ys + 0.5 - 30) * 1.6) - 10) < 0.8) & (ys < 29)
    canvas.paint(handle & ~ellipse(canvas, 29, 25, 9.5, 5), tone(0.7 - 0.3 * (xs > 30), ("straw", "oak"), 0.4))
    outline(canvas, low | box(canvas, 17, 29, 42, 30) & (np.abs(xs + 0.5 - 29.5) < 12.5))
    crate = box(canvas, 43, 33, 61, foot)                                                          # la cagette de chicons
    for row, row_y in enumerate((29.5, 31.5)):
        for column in range(5 - row):
            chicon_x = 46 + column * 3.6 + row * 1.8
            chicon = ellipse(canvas, chicon_x, row_y, 1.9, 4)
            canvas.paint(chicon, tone(0.9 - 0.35 * (xs + 0.5 > chicon_x) - 0.2 * (ys > row_y + 1), ("linen", "whitewash"), 0.5), normal=UP, height=standing(canvas, foot) + 4)
            canvas.paint(chicon & (ys + 0.5 < row_y - 1.2), tone(0.85 - 0.2 * (xs + 0.5 > chicon_x), ("buttercup", "fern"), 0.25))
            outline(canvas, chicon)
    timber(canvas, crate, 0.66 - 0.2 * (xs - 43) / 18 - 0.25 * ((ys - 33) % 3 == 2), 1543, foot, True, ("straw", "sand"), 0.5)
    for root_y, tip_x, tip_y in ((33, 15, 35.5), (35, 16, 37), (34, 13.5, 37.5)):                 # la botte de carottes
        carrot_root(canvas, 5, root_y, tip_x, tip_y, foot)
    canvas.paint(box(canvas, 7, 32, 7, 36), RAMPS["shutter_red"][2])
    close(canvas, foot)


def garden_tools_rack(canvas):
    """Le porte-outils du maraîcher : un bâti de chêne où sont rangés la bêche, la fourche-bêche, le râteau et la
    binette ; devant, l'arrosoir de zinc à long bec et sa pomme."""
    foot, xs, ys = foot_of(canvas), canvas.xs, canvas.ys
    for post_x in (2, 28):
        timber(canvas, box(canvas, post_x, 18, post_x + 1, foot), 0.55 - 0.2 * (xs - post_x) - 0.1 * (post_x > 10), 1550 + post_x, foot, False)
    kit = np.zeros(xs.shape, bool)
    handle, _ = rod(canvas, 7, 6, 7, 47, 1.0, ("oak", "straw"), 0.62, foot, 0.4)                     # la bêche et sa poignée en D
    grip = (box(canvas, 5, 1, 9, 5) & ~box(canvas, 6, 2, 8, 4))
    spade = box(canvas, 4, 47, 10, 59) & (ys < 59 - 0.4 * np.abs(xs + 0.5 - 7))
    iron_work(canvas, spade, 0.95 - 0.35 * (xs - 4) / 6 - 0.1 * (ys - 47) / 12, 1552, foot, rust=0.2, bright=True)
    timber(canvas, grip, 0.6, 1553, foot, True, ("oak", "wood"), 0.4, ring=False)
    kit |= handle | grip | spade
    fork_handle, _ = rod(canvas, 13.5, 8, 13.5, 48, 1.0, ("straw", "oak"), 0.64, foot, 0.4)          # la fourche-bêche
    tines = box(canvas, 11, 48, 16, 49) | (box(canvas, 11, 49, 16, 60) & ((xs - 11) % 2 == 0) & (xs != 16) | box(canvas, 16, 49, 16, 60))
    iron_work(canvas, tines, 0.92 - 0.3 * (xs - 11) / 5, 1554, foot, rust=0.3, bright=True)
    tee = box(canvas, 11, 6, 16, 7)
    timber(canvas, tee, 0.62, 1555, foot, True, ("oak", "wood"), 0.4, ring=False)
    kit |= fork_handle | tines | tee
    rake_handle, _ = rod(canvas, 20, 9, 20, 60, 0.9, ("sand", "path"), 0.66, foot, 0.4)              # le râteau, tête en haut
    rake = box(canvas, 15, 6, 25, 7) | (box(canvas, 15, 3, 25, 5) & ((xs - 15) % 2 == 0)) | box(canvas, 19, 7, 21, 9)
    iron_work(canvas, rake, 0.75 - 0.3 * (xs - 15) / 10, 1556, foot, rust=0.4, bright=True)
    kit |= rake_handle | rake
    hoe_handle, _ = rod(canvas, 26, 12, 26, 60, 0.9, ("oak", "straw"), 0.6, foot, 0.4)              # la binette
    hoe = box(canvas, 22, 11, 29, 14) & (ys > 10 + 0.3 * np.abs(xs + 0.5 - 25.5))
    iron_work(canvas, hoe, 0.8 - 0.35 * (xs - 22) / 7, 1557, foot, rust=0.25, bright=True)
    kit |= hoe_handle | hoe
    outline(canvas, kit)
    for rail_y in (20, 39):
        timber(canvas, box(canvas, 1, rail_y, 30, rail_y + 2), 0.72 - 0.25 * (ys - rail_y) / 2 - 0.15 * (xs / 30), 1558 + rail_y, foot, True, ("oak", "wood"), 0.45)
    # l'arrosoir de zinc
    can = box(canvas, 18, 50, 29, foot - 1) & (np.abs(xs + 0.5 - 23.5) < 5.6 - 0.06 * (ys - 50))
    face(canvas, can, tone(0.8 - 0.45 * (xs - 18) / 11 + 0.12 * (np.abs(xs + 0.5 - 20.5) < 0.7) - 0.15 * ((ys - 50) % 5 == 4), ("chalk_cool", "sandstone_blue"), 0.4), foot, bulge((xs - 23.5) / 5.6, 0))
    top = ellipse(canvas, 23.5, 50, 5.6, 1.6)
    canvas.paint(top, tone(0.85 - 0.3 * (xs > 23), ("chalk_cool", "sandstone_blue"), 0.3), normal=UP, height=foot - 50)
    canvas.paint(ellipse(canvas, 24, 50, 3, 0.9), tone(0.25, ("sandstone_blue", "slate"), 0.5))
    spout, _ = rod(canvas, 18.5, 58, 13, 47.5, 0.9, ("chalk_cool", "sandstone_blue"), 0.7, foot, 0.4)
    rose = ellipse(canvas, 12.5, 46.5, 2, 1.7)
    face(canvas, rose, tone(0.85 - 0.3 * (xs > 12), ("trefoil", "buttercup"), 0.5), foot)
    arch = (np.abs(np.hypot(xs + 0.5 - 24, (ys + 0.5 - 50) * 1.3) - 4.4) < 0.75) & (ys < 49)
    canvas.paint(arch, tone(0.75 - 0.3 * (xs > 21), ("chalk_cool", "sandstone_blue"), 0.4))
    outline(canvas, can | top | spout | rose | arch)
    close(canvas, foot)


def wheelbarrow(canvas):
    """La brouette de bois du maraîcher, chargée : la roue à rayons cerclée de fer, la caisse évasée aux coins
    ferrés, les deux bras et le pied ; dessus, des choux, un chou-fleur, des poireaux couchés, des carottes."""
    foot, xs, ys = foot_of(canvas), canvas.xs, canvas.ys
    rod(canvas, 14, 24, 62, 19, 1.1, ("oak", "wood"), 0.45, foot, 0.4, ring=True)
    for leek_x in (35, 39):
        leek(canvas, leek_x, 17, leek_x + 3, 6, foot)
    for cx, cy, rx, names, hue in ((20, 14.5, 4.4, ("leaf", "fen_warm"), 0.4), (43.5, 13.5, 4.2, ("thrift", "forget_me_not"), 0.45), (27, 12, 4.4, ("leaf", "fen_warm"), 0.7)):
        round_head(canvas, cx, cy, rx, rx * 0.86, names, hue, foot)
    cauliflower(canvas, 33, 13.5, 4.8, foot, 1560)
    for root_x, root_y, tip_x, tip_y in ((16, 17, 23, 20), (38, 17, 45, 19.5), (24, 17, 31, 19)):
        carrot_root(canvas, root_x, root_y, tip_x, tip_y, foot)
    tray_top = 0.3 * (xs - 12)
    tray = (xs >= 12) & (xs <= 47) & (ys >= 18) & (ys <= 29 - np.clip((16 - xs) * 1.5, 0, 6))
    timber(canvas, tray, 0.6 - 0.22 * (xs - 12) / 35 - 0.16 * ((ys - 18) % 4 == 3) + 0.12 * (ys == 18), 1561, foot, True, ("wash_ochre", "oak"), 0.4, ring=False)
    for corner_x in (13, 45):
        canvas.paint(tray & (np.abs(xs - corner_x) < 1.5), tone(0.55 - 0.2 * (corner_x > 20), ("slate", "chalk_cool"), 0.4))
    outline(canvas, tray)
    leg = box(canvas, 41, 29, 43, foot)
    timber(canvas, leg, 0.45 - 0.15 * (xs - 41), 1562, foot, False, ring=False)
    near_arm, _ = rod(canvas, 10, 29, 61, 25, 1.3, ("oak", "wood"), 0.6, foot, 0.4)
    grip, _ = rod(canvas, 55, 25.5, 61, 25, 1.5, ("wood", "oak"), 0.55, foot, 0.4)
    outline(canvas, leg | near_arm | grip)
    distance, angle = np.hypot(xs + 0.5 - 9, ys + 0.5 - 29.5), np.arctan2(ys + 0.5 - 29.5, xs + 0.5 - 9)
    tyre = (distance > 6.6) & (distance < 8)
    felloe = (distance > 5.2) & (distance <= 6.6)
    spokes = (distance <= 5.2) & (np.abs(np.sin(angle * 3)) * distance < 0.7)
    hub = distance < 1.6
    iron_work(canvas, tyre, 0.78 - 0.3 * (xs - 1) / 16 - 0.2 * (ys - 22) / 16, 1563, foot, rust=0.3, bright=True)
    timber(canvas, felloe | spokes | hub, 0.66 - 0.25 * (xs - 1) / 16 - 0.15 * (ys - 22) / 16 - 0.15 * hub, 1564, foot, False, ("oak", "straw"), 0.5, ring=False)
    outline(canvas, tyre | felloe | spokes | hub)
    close(canvas, foot)


def onion_braids(canvas):
    """Les tresses du grenier, pendues à un porte-manteau de chêne : des oignons jaunes, des oignons rouges, de
    l'ail rosé, chacun noué sur sa tresse de paille dont la queue pend."""
    foot, xs, ys = canvas.height_px, canvas.xs, canvas.ys
    for braid_x, names, hue, count, rx in ((6.5, ("wash_ochre", "shell_orange"), 0.5, 5, 3.4), (16, ("thrift", "forget_me_not"), 0.35, 4, 3.6), (25.5, ("linen", "thrift"), 0.25, 6, 2.6)):
        plait = box(canvas, int(braid_x) - 1, 5, int(braid_x), 37)
        canvas.paint(plait, tone(0.7 - 0.25 * ((ys + xs) % 3 == 0) - 0.15 * (xs > braid_x - 1), ("straw", "sand"), 0.4), normal=FACADE_NORMAL, height=standing(canvas, foot + 30))
        tail = (np.abs(xs + 0.5 - braid_x + 0.4 * np.sin(ys)) < 1.4 + 0.3 * (ys - 34)) & (ys >= 34) & (ys <= 38)
        canvas.paint(tail, tone(0.75 - 0.3 * (xs > braid_x) - 0.2 * ((xs + ys) % 2 == 0), ("straw", "sand"), 0.5))
        outline(canvas, plait | tail)
        for index in range(count):
            centre_y = 8 + rx * 0.6 + index * (25 - rx) / (count - 1)
            centre_x = braid_x - 0.5 + (1 if index % 2 else -1) * (rx * 0.55)
            outline(canvas, bulb(canvas, centre_x, centre_y, rx, rx * 0.88, names, hue, foot))
    rail = box(canvas, 1, 2, 30, 4)
    timber(canvas, rail, 0.7 - 0.3 * (ys - 2) / 2 - 0.15 * (xs / 30), 1570, foot + 30, True, ("oak", "wood"), 0.45, ring=False)
    for peg_x in (6, 15, 25):
        canvas.paint(box(canvas, peg_x, 4, peg_x + 1, 6), tone(0.55, ("oak", "wood"), 0.4))
    outline(canvas, rail)
    finish(canvas, foot + 2, warmth=0.05, coolness=0.06)
    outline(canvas, opaque(canvas))


def seedling_trays(canvas):
    """Le banc des semis : trois caissettes de terreau où lèvent des rangs de plants verts (cotylédons à peine
    sortis, jeunes salades, poireaux en aiguilles), une étiquette blanche piquée dans chacune ; sous le banc, une
    pile de pots de terre cuite et un transplantoir."""
    foot, xs, ys = foot_of(canvas), canvas.xs, canvas.ys
    for leg_x in (3, 58):
        timber(canvas, box(canvas, leg_x, 27, leg_x + 2, foot), 0.45 - 0.15 * (xs - leg_x), 1580 + leg_x, foot, False)
    for index, pot_x in enumerate((12, 21, 30)):                                                     # les pots empilés sous le banc
        for level in range(3 - index % 2):
            pot = box(canvas, pot_x - 3, foot - 6 - level * 3, pot_x + 3, foot - 3 - level * 3) & (np.abs(xs + 0.5 - pot_x) < 4 - 0.25 * (ys - foot + 6 + level * 3))
            face(canvas, pot, tone(0.66 - 0.35 * (xs - pot_x + 3) / 7 + 0.15 * (ys == foot - 6 - level * 3), ("roof_tile", "brick"), 0.4), foot, bulge((xs - pot_x) / 4, 0))
            outline(canvas, pot)
    trowel, along = rod(canvas, 40, foot - 2, 50, foot - 4, 1.2, ("slate", "chalk_cool"), 0.7, foot, 0.4)
    canvas.paint(trowel & (along < 0.4), tone(0.6, ("shutter_red", "pack_red"), 0.4))
    outline(canvas, trowel)
    top = box(canvas, 1, 18, 62, 23)
    wood(canvas, top, 0.76 - 0.15 * (xs / 62), 1585, UP, foot - 18, True, ("oak", "straw"), 0.5)
    edge = box(canvas, 1, 24, 62, 27)
    timber(canvas, edge, 0.5 - 0.15 * (xs / 62), 1586, foot, True, ring=False)
    outline(canvas, top | edge)
    for tray_index, (left, right) in enumerate(((3, 20), (23, 40), (43, 60))):
        soil = box(canvas, left + 1, 13, right - 1, 18)
        canvas.paint(soil, tone(0.35 + 0.25 * noise_2d(canvas, 1, 1, 1587 + tray_index) - 0.15 * (ys == 13), ("fen_earth", "mud"), 0.4), normal=UP, height=foot - 16)
        for row_y in (14, 16, 18):
            for plant_x in range(left + 2, right - 1, 3):
                stem_x = plant_x + (row_y // 2) % 2
                if tray_index == 0:
                    canvas.paint(box(canvas, stem_x, row_y - 1, stem_x + 1, row_y - 1), tone(0.8 + 0.1 * (stem_x % 2), ("fern", "buttercup"), 0.3))
                    dot(canvas, stem_x, row_y, RAMPS["fern"][1])
                elif tray_index == 1:
                    sprout = ellipse(canvas, stem_x + 0.5, row_y - 1.8, 1.6, 1.3)
                    canvas.paint(sprout, tone(0.75 - 0.3 * (xs > stem_x) - 0.15 * (ys > row_y - 2), ("fern", "meadow"), 0.4), normal=UP, height=foot - row_y + 3)
                    outline(canvas, sprout)
                else:
                    canvas.paint(box(canvas, stem_x, row_y - 4, stem_x, row_y - 1), tone(0.62 + 0.25 * (ys < row_y - 2), ("fen_cool", "fern"), 0.5))
        front = box(canvas, left, 18, right, 22)
        timber(canvas, front, 0.62 - 0.2 * (xs - left) / (right - left) + 0.15 * (ys == 18), 1590 + tray_index, foot, True, ("straw", "sand"), 0.5, ring=False)
        sides = box(canvas, left, 12, left, 17) | box(canvas, right, 12, right, 17) | box(canvas, left, 12, right, 12)
        canvas.paint(sides, tone(0.75 - 0.3 * (xs == right), ("straw", "sand"), 0.5))
        label = box(canvas, right - 4, 8, right - 3, 13)
        canvas.paint(label, tone(0.95 - 0.2 * (xs == right - 3), "whitewash"))
        canvas.paint(box(canvas, right - 4, 9, right - 4, 10), RAMPS["navy_wool"][3])
        outline(canvas, front | sides | soil | label)
    close(canvas, foot)

PIECES = [
    Piece("seed_cabinet", 2, 2.25, 0, 2.19, False, seed_cabinet),
    Piece("vegetable_baskets", 2, 1.25, 0, 1.19, False, vegetable_baskets),
    Piece("garden_tools_rack", 1, 2, 0, 1.94, False, garden_tools_rack),
    Piece("wheelbarrow", 2, 1.25, 0, 1.19, False, wheelbarrow),
    wall_hung("onion_braids", 1, 1.25, 0.9, onion_braids),
    Piece("seedling_trays", 2, 1.25, 0, 1.19, False, seedling_trays),
]
