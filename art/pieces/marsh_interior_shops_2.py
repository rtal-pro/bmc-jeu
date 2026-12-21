"""Les meubles des boutiques du marais, suite (lot 6, D31) : le four, le pétrin et les sacs de farine de la boulangerie,
le fumoir à anguilles, l'herboristerie et la poste. Outils et règles de lumière : ceux de marsh_interior_shops.py.
"""
import numpy as np
from kit.canvas import fbm, grow, noise_2d, outline, to_ramp
from kit.charter import RAMPS
from kit.finish import finish
from kit.furniture import glow, standing, wood
from kit.house_parts import FACADE_NORMAL, UP, box, dot
from kit.strokes import dome_normal, ellipse
from pieces.interior_furniture import opaque
from pieces.interior_room import wall_hung
from pieces.marsh_interior_shops import (BRASS, COPPER, FLOUR, KRAFT, SOFT, ball, basket, begin, bricks, close, cylinder, furniture, loaf,
                                         painted_panels, path, tone, tube, wicker)

GLYPHS = {"P": "XX.X.XXX.X..X..", "O": ".X.X.XX.XX.X.X.", "S": ".XXX...X...XXX.", "T": "XXX.X..X..X..X.", "E": "XXXX..XX.X..XXX"}   # 3 × 5, ligne à ligne
HERBS = (("lavender", ("ragged_robin", "forget_me_not")), ("thyme", ("scrub",)), ("chamomile", ("whitewash",)),
         ("sage", ("scrub", "marram")), ("lavender", ("ragged_robin", "forget_me_not")), ("rosemary", ("rush", "fen_cool")))


def letters(canvas, text, left, top, colour):
    """Un mot en capitales de trois points sur cinq (la plaque et l'affiche des Postes)."""
    for index, letter in enumerate(text):
        for cell, mark in enumerate(GLYPHS[letter]):
            if mark == "X":
                dot(canvas, left + 4 * index + cell % 3, top + cell // 3, colour)


def cushion(canvas, cx, cy, rx, ry, names, foot, hue=0.5, lift=0.0, power=3.0):
    """Un volume rebondi aux coins arrondis (un sac couché, un pain de pâte) : rend (masque, travers, hauteur)."""
    across, down = (canvas.xs + 0.5 - cx) / rx, (canvas.ys + 0.5 - cy) / ry
    edge = np.abs(across) ** power + np.abs(down) ** power
    mask = edge < 1
    value = lift + 0.66 - 0.2 * across - 0.3 * down - 0.22 * edge ** 2 + 0.05 * (noise_2d(canvas, 2, 2, int(cx * 5 + cy)) - 0.5)
    canvas.paint(mask, tone(canvas, value, names, hue), normal=dome_normal(np.clip(across, -1, 1), np.clip(down, -1, 1)), height=standing(canvas, foot))
    return mask, across, down


def blend(canvas, mask, colour, strength):
    """Pose un voile (la fumée, la vapeur) : mêlé à ce qui est peint, ou seul et à demi transparent sur le vide."""
    painted = mask & (canvas.rgba[..., 3] > 0)
    canvas.rgba[painted, :3] = np.round(canvas.rgba[painted, :3] * (1 - strength[painted, None]) + np.array(colour, float) * strength[painted, None]).astype(np.uint8)
    empty = mask & (canvas.rgba[..., 3] == 0)
    canvas.rgba[empty, :3], canvas.rgba[empty, 3] = colour, np.round(255 * strength[empty]).astype(np.uint8)


# ---------------------------------------------------------------- la boulangerie (suite)
def bread_oven(canvas):
    """Le four à pain de briques : la gueule en arc où brûle le feu poussé à gauche, deux pains qui cuisent à droite,
    la tablette de grès, les bûches rangées dessous, la cheminée ; la pelle à enfourner appuyée contre."""
    foot, across, up = begin(canvas)
    bricks(canvas, box(canvas, 21, 0, 42, 12), 0.5 - 0.15 * (canvas.xs > 32), foot, 980)
    canvas.paint(box(canvas, 19, 0, 44, 1), tone(canvas, 0.8 - 0.3 * (canvas.xs > 32), ("sandstone",)), normal=UP, height=foot)
    canvas.paint(box(canvas, 3, 12, 60, 16), tone(canvas, 0.62 - 0.2 * across + 0.08 * (noise_2d(canvas, 2, 1, 981) - 0.5), ("brick", "brick_rose"), 0.6), normal=UP, height=foot - 12)
    mouth_x, mouth_y = canvas.xs + 0.5 - 32, canvas.ys + 0.5 - 40
    heat = np.exp(-np.hypot(mouth_x, mouth_y * 1.3) / 12)
    bricks(canvas, box(canvas, 3, 17, 60, foot), 0.5 - 0.18 * across + 0.25 * heat - 0.2 * ((canvas.ys < 30) & (np.abs(mouth_x) < 12)), foot, 982)
    arch = ((np.abs(mouth_x) <= 11) & (canvas.ys >= 40) & (canvas.ys <= 56)) | (np.hypot(mouth_x, mouth_y) <= 11)
    voussoir = ((np.hypot(mouth_x, mouth_y) <= 14.5) & ~arch & (canvas.ys < 41)) | (box(canvas, 18, 40, 46, 56) & ~arch)
    spokes = (np.abs(np.sin(np.arctan2(mouth_y, mouth_x) * 7)) < 0.18) | (canvas.ys % 4 == 3)
    canvas.paint(voussoir, tone(canvas, 0.66 - 0.2 * (mouth_x > 0) - 0.3 * spokes, ("brick_rose", "brick_yellow"), 0.5), normal=FACADE_NORMAL, height=up)
    depth = np.clip((canvas.ys - 29) / 27, 0, 1)
    canvas.paint(arch, tone(canvas, 0.08 + 0.3 * depth * np.exp(-np.abs(mouth_x + 4) / 9), ("brick", "berry"), 0.3 * depth))
    canvas.paint(ellipse(canvas, 32, 53, 10, 2.5)[0] & arch, tone(canvas, 0.55 - 0.3 * (canvas.xs > 34), ("berry", "brick"), 0.4))    # la sole rougeoyante
    for cx in (37, 42):
        loaf(canvas, cx, 50.5, 3.6, 2.5, foot)
    fire = glow(canvas, 26, 49, 6.5)
    for tongue_x, tall in ((23, 9), (26.5, 13), (30, 8)):
        tongue = (np.abs(canvas.xs + 0.5 - tongue_x) < 2.4 * (canvas.ys - (54 - tall)) / tall) & (canvas.ys > 54 - tall) & (canvas.ys < 54) & arch
        canvas.paint(tongue, to_ramp(0.4 + 0.6 * (canvas.ys - (54 - tall)) / tall, RAMPS["lamp"]))
    canvas.paint(box(canvas, 21, 53, 31, 54) & arch, RAMPS["lamp"][1])
    canvas.paint(box(canvas, 16, 57, 48, 60), tone(canvas, 0.85 - 0.3 * (canvas.ys > 57) - 0.2 * (canvas.xs > 40), ("sandstone", "sandstone_rust"), 0.4), normal=UP, height=foot - 57)
    niche = ((np.hypot(canvas.xs + 0.5 - 32, (canvas.ys + 0.5 - 68) * 1.2) <= 10) & (canvas.ys >= 64)) | box(canvas, 22, 68, 42, foot)
    canvas.paint(niche, tone(canvas, 0.12, ("brick",)))
    for index, (cx, cy) in enumerate(((26, 74.5), (31, 74.5), (36, 74.5), (38.5, 70), (28.5, 70), (33.5, 70), (31, 66))):     # les bûches, vues par le bout
        end = ellipse(canvas, cx, cy, 2.5, 2.3)[0] & niche
        canvas.paint(end, tone(canvas, 0.85 - 0.25 * (np.hypot(canvas.xs + 0.5 - cx, canvas.ys + 0.5 - cy) > 1.3) - 0.15 * (canvas.xs > cx), ("oak", "straw"), 0.4 + 0.1 * (index % 3)))
        outline(canvas, end, SOFT)
    peel = box(canvas, 7, 18, 8, foot) | (ellipse(canvas, 7.5, 10, 5, 8)[0] & (canvas.ys <= 17))
    wood(canvas, peel, 0.68 - 0.25 * (canvas.xs > 8), 983, FACADE_NORMAL, up, False, hue=0.7)
    canvas.paint(ellipse(canvas, 7.5, 10, 3.5, 5.5)[0], tone(canvas, 0.45 + 0.1 * noise_2d(canvas, 1, 2, 984), ("oak",)))      # la pelle, roussie
    outline(canvas, peel, SOFT)
    finish(canvas, foot)
    canvas.paint(fire, to_ramp(1.05 - np.hypot(canvas.xs + 0.5 - 26, (canvas.ys + 0.5 - 49) * 1.2) / 6.5, RAMPS["lamp"]))     # le feu, après la finition
    outline(canvas, opaque(canvas))


def kneading_trough(canvas):
    """Le pétrin de chêne sur ses pieds écartés : le couvercle relevé contre le mur, la pâte blonde qui lève, le coup
    de poing dedans, la farine semée sur le bord, la corne à racler."""
    foot, across, up = begin(canvas)
    lid = box(canvas, 5, 0, 58, 9)
    wood(canvas, lid, 0.4 - 0.12 * across + 0.35 * (canvas.ys == 0), 990, FACADE_NORMAL, up)
    for left, lean, shade in ((11, 0, 0.25), (50, 0, 0.2), (5, -0.14, 0.5), (56, 0.14, 0.35)):
        leg = (np.abs(canvas.xs + 0.5 - left - 1.5 - lean * (canvas.ys - 30)) < 1.6) & (canvas.ys >= 30) & (canvas.ys <= foot - 2 * (shade < 0.3))
        wood(canvas, leg, shade - 0.1 * (canvas.xs > left + 1), 992 + left, FACADE_NORMAL, up, False)
    wood(canvas, box(canvas, 8, 39, 55, 40), 0.35 - 0.1 * across, 996, FACADE_NORMAL, up)
    front = (canvas.ys >= 20) & (canvas.ys <= 33) & (np.abs(canvas.xs + 0.5 - 32) < 30.5 - (canvas.ys - 20) * 0.35)
    wood(canvas, front, 0.58 - 0.22 * across - 0.14 * ((canvas.ys - 20) % 5 == 4), 997, FACADE_NORMAL, up)
    straps = front & (np.abs(np.abs(canvas.xs + 0.5 - 32) - 27 + (canvas.ys - 20) * 0.35) < 1.5)
    canvas.paint(straps, tone(canvas, 0.55 - 0.3 * (canvas.xs > 32), ("iron",)))
    rim = box(canvas, 1, 10, 62, 19)
    wood(canvas, rim, 0.82 - 0.15 * across - 0.25 * (canvas.ys > 17), 998, UP, foot - 10)
    canvas.paint(box(canvas, 4, 12, 59, 17), tone(canvas, 0.2, ("oak",)))
    dough = ((ellipse(canvas, 20, 14, 15, 5.5)[0] | ellipse(canvas, 43, 14.5, 14, 5)[0]) & (canvas.ys <= 17)) & (np.abs(canvas.xs + 0.5 - 31.5) < 28)
    rise = 0.68 - 0.22 * (canvas.xs - 32) / 28 - 0.3 * (canvas.ys - 13) / 4 + 0.05 * (noise_2d(canvas, 3, 2, 999) - 0.5)
    canvas.paint(dough, tone(canvas, rise, ("linen", "buttercup"), 0.35), normal=UP, height=foot - 12)
    canvas.paint(ellipse(canvas, 24, 13, 3.4, 1.6)[0], tone(canvas, 0.38 + 0.45 * (canvas.ys > 13), ("linen", "buttercup"), 0.55))
    outline(canvas, dough, SOFT)
    canvas.paint((rim | dough) & (noise_2d(canvas, 1, 1, 1000) > 0.93), tone(canvas, 0.97, FLOUR))      # la farine semée
    scraper = ellipse(canvas, 55, 19, 4, 2.5)[0] & (canvas.ys <= 19)
    canvas.paint(scraper, tone(canvas, 0.75 - 0.3 * (canvas.xs > 55), ("ochre", "straw"), 0.4), normal=UP, height=foot - 18)
    outline(canvas, lid | front | rim | scraper, SOFT)
    close(canvas, foot)


def flour_sacks(canvas):
    """Les sacs de la minoterie : deux couchés l'un sur l'autre, rayés de bleu et marqués de l'épi rouge ; devant, un
    sac ouvert, la farine en dôme et la pelle de fer-blanc ; la farine tombée au sol."""
    foot, across, up = begin(canvas)
    for cx, cy, rx, ry in ((13, 30, 12.5, 6.5), (12, 19.5, 11, 6)):
        sack, side, down = cushion(canvas, cx, cy, rx, ry, FLOUR, foot, 0.3, 0.1)
        canvas.paint(sack & (np.abs(np.abs(side) - 0.66) < 0.05 + 0.04 * (np.abs(side) < 0.66)), tone(canvas, 0.5 - 0.2 * side, ("shutter_blue",)))
        ear = sack & (np.abs(canvas.xs + 0.5 - cx) < 0.6) & (np.abs(down) < 0.55) | (sack & (np.abs(np.abs(canvas.xs + 0.5 - cx) - 1.5) < 0.6) & (((canvas.ys + 0.5 - cy) % 2) < 1) & (np.abs(down) < 0.45))
        canvas.paint(ear, tone(canvas, 0.55, ("geranium",)))
        outline(canvas, sack, SOFT)
    rise = np.clip((foot - canvas.ys) / 14, 0, 1)
    open_sack = (np.abs(canvas.xs + 0.5 - 24) <= 6.5 + 1.2 * np.sin(np.pi * rise)) & (canvas.ys >= 24) & (canvas.ys <= foot - 1)
    canvas.paint(open_sack, tone(canvas, 0.72 - 0.4 * (canvas.xs - 17) / 14 - 0.25 * (canvas.ys == 27), FLOUR, 0.3), normal=FACADE_NORMAL, height=up)
    canvas.paint(open_sack & (canvas.ys >= 31) & (canvas.ys <= 32), tone(canvas, 0.5 - 0.2 * (canvas.xs > 24), ("geranium",)))
    heap = ellipse(canvas, 24, 23.5, 6, 3)[0]
    canvas.paint(heap, tone(canvas, 0.98 - 0.25 * (canvas.xs > 25) - 0.15 * (canvas.ys > 24), ("whitewash", "linen"), 0.4), normal=UP, height=foot - 22)
    scoop = box(canvas, 25, 17, 30, 22) & (canvas.ys - 17 >= (canvas.xs - 25) * 0.4)
    canvas.paint(scoop, tone(canvas, 0.85 - 0.3 * (canvas.xs - 25) / 5, ("chalk_cool",)), normal=FACADE_NORMAL, height=up)
    canvas.paint(box(canvas, 28, 13, 29, 17), tone(canvas, 0.6, ("oak",)))
    outline(canvas, open_sack | heap | scoop | box(canvas, 28, 13, 29, 17), SOFT)
    canvas.paint(box(canvas, 0, foot - 1, 31, foot) & (noise_2d(canvas, 1, 1, 1010) > 0.55), tone(canvas, 0.9, FLOUR))
    close(canvas, foot)


# ---------------------------------------------------------------- le fumoir à anguilles
def fish(canvas, x0, x1, cy, depth, back, belly, fins, foot, seed, bars=0, spots=False):
    """Un poisson couché de profil, la tête à gauche : le dos coloré, le ventre clair, les écailles, l'œil et
    l'opercule, la nageoire du dos, la queue en fourche ; des barres (la perche) ou des taches (le brochet)."""
    along = (canvas.xs + 0.5 - x0) / (x1 - x0)
    half = depth * np.sin(np.pi * np.clip(along / 0.84, 0, 1) ** 0.75) * (1 - 0.35 * along)
    side = (canvas.ys + 0.5 - cy) / np.maximum(half, 0.5)
    body = (along >= 0) & (along <= 0.84) & (np.abs(side) <= 1)
    tail = (along > 0.8) & (along <= 1) & (np.abs(canvas.ys + 0.5 - cy) <= 0.5 + (along - 0.8) * depth * 5) & (np.abs(canvas.ys + 0.5 - cy) >= (along - 0.88) * depth * 7)
    fin = (along > 0.35) & (along < 0.6) & (canvas.ys + 0.5 < cy - half) & (canvas.ys + 0.5 > cy - half - 2.2 * (0.6 - along) / 0.25)
    canvas.paint(tail | fin, tone(canvas, 0.55 - 0.15 * (canvas.ys > cy), fins, 0.5), normal=FACADE_NORMAL, height=standing(canvas, foot))
    scales = 0.08 * ((((canvas.xs + 2 * ((canvas.ys // 2) % 2)) % 4) == 0))
    canvas.paint(body, np.where((side > 0.25)[..., None], tone(canvas, 0.82 - 0.2 * side - 0.1 * along, belly, 0.4), tone(canvas, 0.62 + 0.15 * side - 0.12 * along + scales, back, 0.4)),
                 normal=dome_normal(np.clip(along * 2 - 1, -1, 1), np.clip(side, -1, 1)), height=standing(canvas, foot))
    if bars:
        canvas.paint(body & (np.sin(along * np.pi * bars * 2) > 0.55) & (side < 0.4) & (along > 0.2), tone(canvas, 0.25, back, 0.0))
    if spots:
        canvas.paint(body & (noise_2d(canvas, 1, 1, seed) > 0.72) & (side < 0.3), tone(canvas, 0.9, ("buttercup",)))
    canvas.paint(body & (np.abs(along - 0.2) < 0.012 + 0.5 / (x1 - x0)) & (np.abs(side) < 0.75), tone(canvas, 0.3, back))     # l'opercule
    eye_x, eye_y = int(x0 + 0.1 * (x1 - x0)), int(cy - depth * 0.25)
    dot(canvas, eye_x, eye_y, RAMPS["whitewash"][-1])
    dot(canvas, eye_x + 1, eye_y, RAMPS["tar"][1])
    outline(canvas, body | tail | fin, SOFT)


def fish_counter(canvas):
    """L'étal du poissonnier : façade de faïence blanche à frise bleue, rebord de zinc ; sur le lit de glace pilée, le
    brochet tacheté, la carpe de bronze, la perche barrée aux nageoires rouges, l'anguille, entre citrons et persil."""
    foot, across, up = begin(canvas)
    tiles = box(canvas, 1, 33, 94, foot)
    cell_x, cell_y = canvas.xs % 8, (canvas.ys - 33) % 8
    canvas.paint(tiles, tone(canvas, 0.85 - 0.15 * across - 0.2 * (cell_x / 7) * (cell_y / 7) + 0.06 * (noise_2d(canvas, 1, 1, 1020) - 0.5), ("whitewash", "chalk_cool"), 0.4),
                 normal=FACADE_NORMAL, height=up)
    canvas.paint(tiles & (((cell_x == 7) | (cell_y == 7)) | ((canvas.ys >= 36) & (canvas.ys <= 39) & ((canvas.xs + canvas.ys) % 4 < 2))), tone(canvas, 0.45 - 0.15 * across, ("shutter_blue",)))
    canvas.paint(box(canvas, 1, foot - 3, 94, foot), tone(canvas, 0.3 - 0.1 * across, ("shutter_blue",)))
    wood(canvas, box(canvas, 0, 2, 95, 7), 0.45 - 0.15 * across + 0.3 * (canvas.ys == 2), 1021, FACADE_NORMAL, up)
    ice = box(canvas, 1, 7, 94, 29)
    crush = noise_2d(canvas, 1.5, 1.5, 1022)
    canvas.paint(ice, tone(canvas, 0.55 + 0.45 * crush - 0.1 * across, ("chalk_cool", "glass"), 0.3 + 0.4 * (crush < 0.4)), normal=np.array([0, 0.5, 0.86]), height=foot - 20)
    canvas.paint(box(canvas, 0, 29, 95, 32), tone(canvas, 0.85 - 0.25 * across - 0.25 * (canvas.ys > 29), ("chalk_cool", "slate"), 0.6), normal=UP, height=foot - 29)
    fish(canvas, 6, 48, 12.5, 3.6, ("fen", "fen_warm"), ("buttercup", "linen"), ("fen_warm",), foot, 1023, spots=True)          # le brochet
    fish(canvas, 52, 82, 14, 6, ("ochre", "wash_ochre"), ("buttercup",), ("berry", "ochre"), foot, 1024)                         # la carpe
    fish(canvas, 9, 31, 22, 4.5, ("fen_warm", "buttercup"), ("linen", "buttercup"), ("geranium",), foot, 1025, bars=4)            # la perche
    eel, along, light, normal = tube(canvas, path((36, 23), (88, 22), 1, 60, wave=1.8, waves=2), 3.6, 1.6)
    canvas.paint(eel, tone(canvas, light - 0.05 + 0.25 * (light > 0.75), ("rush", "mud"), 0.4), normal=normal, height=up)
    dot(canvas, 37, 22, RAMPS["buttercup"][4])
    outline(canvas, eel, SOFT)
    for cx, cy in ((88, 11), (91, 17), (4, 27)):                                                    # les citrons et le persil
        lemon = ball(canvas, cx, cy, 3, 2.4, ("buttercup", "gorse"), foot, 0.4, 0.1, ring=False)
        dot(canvas, int(cx + 2.5), int(cy), RAMPS["fern"][2])
        outline(canvas, lemon, SOFT)
    parsley = (noise_2d(canvas, 1.2, 1.2, 1026) > 0.55) & (ellipse(canvas, 49, 22, 4, 3)[0] | ellipse(canvas, 85, 25, 5, 3)[0] | ellipse(canvas, 34, 13, 3, 2.5)[0])
    canvas.paint(parsley, tone(canvas, 0.45 + 0.4 * noise_2d(canvas, 1, 1, 1027), ("fern",)), normal=UP, height=foot - 22)
    close(canvas, foot)


def eel_tank(canvas):
    """Le bac de zinc riveté sur son bâti de chêne : l'eau verte où ondulent les anguilles vivantes, l'une sort la tête."""
    foot, across, up = begin(canvas)
    wood(canvas, box(canvas, 3, 33, 7, foot) | box(canvas, 56, 33, 60, foot) | box(canvas, 3, foot - 6, 60, foot - 4), 0.45 - 0.2 * across, 1030, FACADE_NORMAL, up, False)
    tank = box(canvas, 1, 15, 62, 33)
    canvas.paint(tank, tone(canvas, 0.68 - 0.28 * across + 0.08 * ((canvas.xs % 15) == 0) - 0.12 * ((canvas.xs % 15) == 1) + 0.06 * (fbm(canvas, 6, 4, 1031) - 0.5), ("chalk_cool", "slate"), 0.5),
                 normal=FACADE_NORMAL, height=up)
    canvas.paint(tank & ((canvas.ys == 17) | (canvas.ys == 31)) & ((canvas.xs % 4) == 1), RAMPS["whitewash"][5])           # les rivets
    rim = box(canvas, 0, 4, 63, 15)
    canvas.paint(rim, tone(canvas, 0.88 - 0.25 * across - 0.2 * (canvas.ys > 13), ("chalk_cool", "slate"), 0.3), normal=UP, height=foot - 6)
    water = box(canvas, 2, 5, 61, 13)
    canvas.paint(water, tone(canvas, 0.5 + 0.2 * noise_2d(canvas, 8, 2, 1032) - 0.2 * (canvas.ys < 7), ("verdigris", "fen_cool"), 0.5), normal=UP, height=foot - 12)
    for start, end, wave in (((6, 10), (30, 8), 1.4), ((22, 11.5), (56, 10.5), 1.2), ((38, 7), (59, 7.5), 0.9)):
        eel, along, light, normal = tube(canvas, path(start, end, 0, 40, wave, 1.5), 3.6, 1.6)
        canvas.paint(eel & water, tone(canvas, light - 0.12, ("fen", "mud"), 0.6), normal=normal, height=foot - 12)
        water &= ~eel
    canvas.paint(water & (noise_2d(canvas, 5, 1, 1034) > 0.8) & ((canvas.ys % 2) == 0), RAMPS["glass"][-1])               # les rides
    head, along, light, normal = tube(canvas, path((14, 11), (10, 2), 1.5), 3.2, 2.4)
    canvas.paint(head, tone(canvas, light - 0.05, ("fen", "mud"), 0.6), normal=normal, height=up)
    dot(canvas, 10, 3, RAMPS["buttercup"][4])
    outline(canvas, tank | rim | head, SOFT)
    close(canvas, foot)


def smoked_eels(canvas):
    """La tringle de fer aux anguilles fumées : pendues par la tête à leurs crochets, dorées et luisantes de graisse,
    la peau brunie de fumée vers la queue."""
    foot, high = canvas.height_px, standing(canvas, canvas.height_px + 40)
    rod, along, light, normal = tube(canvas, path((1, 3), (62, 3), count=64), 2.4)
    canvas.paint(rod | box(canvas, 1, 0, 2, 3) | box(canvas, 61, 0, 62, 3), tone(canvas, light, ("iron", "slate"), 0.6), normal=FACADE_NORMAL, height=high)
    outline(canvas, rod)
    rng = np.random.default_rng(1040)
    for x in range(6, 60, 7):
        canvas.paint(box(canvas, x, 3, x, 6), RAMPS["slate"][3])
        length = rng.uniform(20, 27)
        points = path((x + 0.5, 7), (x + rng.uniform(-2, 2), 7 + length), rng.uniform(-1.5, 1.5), 40, 0.7, 1.3)
        eel, along, light, normal = tube(canvas, points, 3.2, 2.6)
        tail = tube(canvas, points[32:] + [(points[-1][0] + 0.5, points[-1][1] + 3)], 2.6, 0.8)
        smoke = 0.3 * np.clip(canvas.ys / foot, 0, 1) + 0.12 * (noise_2d(canvas, 2, 3, x) - 0.5)
        canvas.paint(eel | tail[0], tone(canvas, np.where(tail[0], tail[2], light) - smoke + 0.25 * (light > 0.82), ("buttercup", "ochre", "wood"), 0.15 + 0.7 * smoke), normal=normal, height=high)
        outline(canvas, eel | tail[0], SOFT)
    close(canvas, foot, warmth=0.05, coolness=0.06)


def smoking_cabinet(canvas):
    """L'armoire à fumer, noircie par la fumée : sa porte entrouverte montre les harengs et les anguilles dorés sur
    leurs tringles et la sciure qui rougeoie en bas ; la fumée s'échappe par le tuyau et par la fente."""
    foot, across, up = begin(canvas)
    body = box(canvas, 2, 18, 27, foot)
    soot = 0.12 * (fbm(canvas, 4, 6, 1050) - 0.5) - 0.12 * (canvas.ys < 30)
    wood(canvas, body, 0.34 - 0.12 * across + soot, 1051, FACADE_NORMAL, up, False, ("wood", "oak"), 0.3)
    wood(canvas, box(canvas, 1, 15, 28, 18), 0.6 - 0.1 * across + 0.3 * (canvas.ys == 15), 1052, UP, foot - 15)
    canvas.paint(box(canvas, 11, 6, 15, 14), tone(canvas, 0.6 - 0.3 * (canvas.xs > 13), ("iron", "slate"), 0.5), normal=FACADE_NORMAL, height=up)
    inside = box(canvas, 4, 21, 19, foot - 4)
    canvas.paint(inside, tone(canvas, 0.12 + 0.1 * (canvas.ys > foot - 14), ("wood", "brick"), 0.5))
    for rod_y, kind in ((24, "herring"), (40, "eel"), (55, "herring")):
        canvas.paint(box(canvas, 4, rod_y, 19, rod_y), RAMPS["iron"][2])
        for x in range(6, 19, 3 if kind == "herring" else 4):
            hung, along, light, normal = tube(canvas, path((x + 0.5, rod_y + 1), (x + 0.5, rod_y + (9 if kind == "herring" else 13)), 0.4), 2.6 if kind == "herring" else 2.2, 1.0)
            canvas.paint(hung, tone(canvas, light - 0.2 * along, ("buttercup", "berry") if kind == "herring" else ("berry", "ochre"), 0.4), normal=normal, height=up)
            outline(canvas, hung, SOFT)
    canvas.paint(box(canvas, 5, foot - 9, 18, foot - 5), tone(canvas, 0.25 + 0.6 * noise_2d(canvas, 1, 1, 1053), ("brick", "lamp"), 0.6))
    door = box(canvas, 20, 19, 29, foot - 1) & (canvas.ys >= 19 + (canvas.xs - 20) * 0.4) & (canvas.ys <= foot - 1 - (canvas.xs - 20) * 0.3)
    wood(canvas, door, 0.5 - 0.25 * (canvas.xs - 20) / 9 - 0.1 * ((canvas.xs % 3) == 0), 1054, FACADE_NORMAL, up, False)
    for hinge_y in (26, foot - 12):
        canvas.paint(door & (np.abs(canvas.ys - hinge_y - (canvas.xs - 20) * 0.1) < 1), RAMPS["iron"][1])
    outline(canvas, body | door | box(canvas, 1, 15, 28, 18) | box(canvas, 11, 6, 15, 14), SOFT)
    close(canvas, foot)
    wisp = (np.abs(canvas.xs + 0.5 - 13 - 3 * np.sin(canvas.ys * 0.45) - (6 - canvas.ys) * 0.5) < 2 + (6 - canvas.ys) * 0.25) & (canvas.ys < 7)
    wisp |= (np.abs(canvas.xs + 0.5 - 21 - (30 - canvas.ys) * 0.25 - 1.5 * np.sin(canvas.ys * 0.6)) < 1.5) & (canvas.ys > 18) & (canvas.ys < 34)
    blend(canvas, wisp, RAMPS["chalk_cool"][4], np.clip(0.55 - 0.03 * np.abs(canvas.ys - 10) + 0.2 * (noise_2d(canvas, 2, 2, 1055) - 0.5), 0.2, 0.6))


def fish_baskets(canvas):
    """Les bourriches d'osier du pêcheur, l'une fermée et ficelée, l'autre ouverte sur ses poissons d'argent couchés
    dans la fougère ; derrière, la nasse à anguilles, longue cage d'osier à cerceaux et à goulet."""
    foot, across, up = begin(canvas)
    cone = (canvas.xs + 0.5 - 3) / 27                                                               # la nasse : 0 au goulet, 1 au bout
    round_off = (canvas.ys + 0.5 - 10 - 4 * cone) / (6.5 - 4.5 * cone)
    trap = (cone >= 0) & (cone <= 1) & (np.abs(round_off) <= 1)
    weave = (np.abs(((round_off + 1) * 3.5) % 1 - 0.5) > 0.27) | (np.abs(((cone * 4.5) % 1) - 0.5) > 0.38)
    canvas.paint(trap, tone(canvas, 0.1 + 0.15 * cone + 0.1 * (round_off > 0), ("oak",)))
    canvas.paint(trap & weave, tone(canvas, 0.85 - 0.3 * round_off - 0.25 * cone, ("straw", "oak"), 0.3), normal=FACADE_NORMAL, height=up)
    mouth = np.abs(np.hypot((canvas.xs + 0.5 - 3.5) / 2.2, (canvas.ys + 0.5 - 10) / 6.5) - 0.85) < 0.2
    canvas.paint(mouth, tone(canvas, 0.9 - 0.35 * (canvas.ys > 10), ("straw",)))
    outline(canvas, trap | mouth, SOFT)
    lid = box(canvas, 1, 21, 15, 24)
    wicker(canvas, box(canvas, 1, 25, 15, foot - 1), 0.62 - 0.3 * across, foot)
    canvas.paint(lid, tone(canvas, 0.85 - 0.3 * across + 0.1 * (((canvas.xs + canvas.ys) % 2) == 0), ("straw", "oak"), 0.3), normal=UP, height=foot - 21)
    canvas.paint(box(canvas, 7, 21, 8, foot - 1), RAMPS["shutter_red"][2])
    outline(canvas, lid | box(canvas, 1, 25, 15, foot - 1), SOFT)
    for x, tilt in ((19, -2), (23, 1), (27, -1)):
        fern, f_along, f_light, f_normal = tube(canvas, path((x, 27), (x + tilt * 2, 19)), 2.6, 1)
        canvas.paint(fern, tone(canvas, f_light, ("fern", "leaf"), 0.4), normal=f_normal, height=up)
    for start, end in (((17, 25), (27, 22)), ((19, 27), (30, 25.5))):
        silver, along, light, normal = tube(canvas, path(start, end, 0.5), 3, 1.2)
        canvas.paint(silver, tone(canvas, light + 0.1, ("chalk_cool", "mussel"), 0.3), normal=normal, height=up)
        dot(canvas, int(start[0]) + 1, int(start[1]) - 1, RAMPS["tar"][1])
        outline(canvas, silver, SOFT)
    basket(canvas, 16, 31, 27, foot - 1, foot, 0.1)
    close(canvas, foot)


# ---------------------------------------------------------------- l'herboristerie
def drawers(canvas, x0, x1, top, bottom, columns, rows, foot, seed):
    """Une façade de petits tiroirs de chêne, chacun avec son étiquette blanche et son bouton de laiton."""
    width, height = (x1 - x0 + 1) / columns, (bottom - top + 1) / rows
    rng = np.random.default_rng(seed)
    for column in range(columns):
        for row in range(rows):
            left, upper = round(x0 + column * width), round(top + row * height)
            right, lower = round(x0 + (column + 1) * width) - 2, round(top + (row + 1) * height) - 2
            wood(canvas, box(canvas, left, upper, right, lower), 0.58 - 0.2 * (canvas.xs - x0) / (x1 - x0) + rng.uniform(-0.06, 0.06), seed + column * 7 + row, FACADE_NORMAL, standing(canvas, foot))
            centre = (left + right) // 2
            canvas.paint(box(canvas, centre - 2, upper + 1, centre + 2, upper + 2), tone(canvas, 0.95 - 0.1 * (canvas.xs > centre), ("whitewash",)))
            dot(canvas, centre + rng.integers(-1, 2), upper + 1, RAMPS["tar"][2])
            dot(canvas, centre, lower - 1, RAMPS["buttercup"][4])
            canvas.paint(box(canvas, left, lower + 1, right + 1, lower + 1) | box(canvas, right + 1, upper, right + 1, lower + 1), tone(canvas, 0.12, ("oak",)))


def herb_counter(canvas):
    """Le comptoir de l'herboriste : une façade de petits tiroirs étiquetés ; dessus, le mortier de marbre et son
    pilon, la balance de laiton à fléau, les sachets de papier ficelés, la cloche de verre sur un bouquet séché."""
    foot, across, up = begin(canvas)
    wood(canvas, box(canvas, 1, 36, 94, foot), 0.3 - 0.1 * across, 1060, FACADE_NORMAL, up)
    drawers(canvas, 4, 91, 39, foot - 5, 8, 3, foot, 1061)
    wood(canvas, box(canvas, 0, 30, 95, 36), 0.78 - 0.15 * across - 0.35 * (canvas.ys > 34), 1062, UP, foot - 30)
    pestle, along, light, normal = tube(canvas, path((17, 14), (11, 26)), 2.6, 3.4)
    wood(canvas, pestle, light, 1063, normal, up, ramps=("wood", "oak"))
    mortar = box(canvas, 4, 21, 19, 32) & (np.abs(canvas.xs + 0.5 - 11.5) < 7.5 - 0.25 * (canvas.ys - 21))
    canvas.paint(mortar, tone(canvas, 0.82 - 0.35 * (canvas.xs - 4) / 15, ("whitewash", "chalk_warm"), 0.4), normal=FACADE_NORMAL, height=up)
    canvas.paint(ellipse(canvas, 11.5, 21, 7.5, 2)[0], tone(canvas, 0.95, ("whitewash",)))
    canvas.paint(ellipse(canvas, 11.5, 21.3, 5.5, 1.2)[0], tone(canvas, 0.35, ("ochre", "fen_warm"), 0.6))
    outline(canvas, mortar | pestle | ellipse(canvas, 11.5, 21, 7.5, 2)[0], SOFT)
    scale = box(canvas, 26, 27, 44, 31) | box(canvas, 34, 9, 35, 27) | box(canvas, 24, 9, 45, 10)
    canvas.paint(scale, tone(canvas, 0.85 - 0.35 * (canvas.xs - 24) / 21 - 0.2 * (canvas.ys > 27), BRASS, 0.3), normal=FACADE_NORMAL, height=up)
    for beam_x, pan_x in ((24.5, 26), (44.5, 43)):
        canvas.paint((np.abs(canvas.xs + 0.5 - beam_x - (pan_x + 0.5 - beam_x) * (canvas.ys - 10) / 10) < 0.6) & (canvas.ys > 10) & (canvas.ys < 20), RAMPS["iron"][2])
        pan = ellipse(canvas, pan_x + 0.5, 21, 4.5, 1.5)[0]
        canvas.paint(pan, tone(canvas, 0.9 - 0.3 * (canvas.xs > pan_x), BRASS, 0.2), normal=UP, height=foot - 21)
        scale |= pan
    canvas.paint(ellipse(canvas, 26.5, 19.5, 2.5, 1.2)[0], tone(canvas, 0.6, ("thrift",)))
    outline(canvas, scale, SOFT)
    for left, top, names in ((49, 22, KRAFT), (55, 19, ("whitewash",)), (61, 23, KRAFT), (66, 21, ("chalk_warm",))):
        sachet = box(canvas, left, top, left + 5, 32) & ~((canvas.ys == top) & ((canvas.xs % 2) == 0))
        canvas.paint(sachet, tone(canvas, 0.8 - 0.35 * (canvas.xs - left) / 5 - 0.2 * (canvas.ys == top + 2), names, 0.4), normal=FACADE_NORMAL, height=up)
        canvas.paint(box(canvas, left, top + 2, left + 5, top + 2), RAMPS["shutter_red"][2])
        canvas.paint(box(canvas, left + 1, top + 5, left + 4, top + 7), RAMPS["fern"][1 + (left % 3)])
        outline(canvas, sachet, SOFT)
    base = ellipse(canvas, 82, 31, 10, 2.4)[0]
    wood(canvas, base, 0.6 - 0.2 * (canvas.xs > 82), 1064, UP, foot - 30)
    bell, bell_x, bell_y = ellipse(canvas, 82, 20, 8.5, 11)
    bell &= canvas.ys <= 30
    for stem_x, ramp in ((78, "ragged_robin"), (81, "buttercup"), (84, "forget_me_not"), (86, "thrift")):
        canvas.paint(box(canvas, stem_x, 19, stem_x, 29), RAMPS["fen"][3])
        canvas.paint(ellipse(canvas, stem_x + 0.5, 17 + (stem_x % 3), 1.8, 2.4)[0], tone(canvas, 0.65 - 0.2 * (canvas.ys > 18), (ramp,)))
    blend(canvas, bell, RAMPS["glass"][4], 0.2 + 0.25 * (canvas.rgba[..., 3] == 0))                  # le verre, sur le bouquet et sur le mur
    canvas.paint(bell & (np.abs(np.hypot(bell_x + 0.35, bell_y + 0.1) - 0.45) < 0.08) & (bell_x < 0), RAMPS["glass"][-1])
    canvas.paint(ellipse(canvas, 82, 8.5, 1.8, 1.4)[0], tone(canvas, 0.9, ("glass",)))
    outline(canvas, bell | base, SOFT)
    close(canvas, foot)


def apothecary_wall(canvas):
    """Le grand meuble de l'herboriste : en haut, deux rayons de pots de porcelaine blanche à bandes bleues et
    cartouche, et des flacons ambrés et verts ; en bas, trente petits tiroirs étiquetés ; la corniche moulurée."""
    foot, across, up = begin(canvas)
    wood(canvas, box(canvas, 2, 5, 61, 44), 0.22 - 0.08 * across, 1070, FACADE_NORMAL, up)
    wood(canvas, box(canvas, 0, 0, 63, 5), 0.82 - 0.08 * canvas.ys - 0.12 * across - 0.3 * (canvas.ys == 3), 1071, FACADE_NORMAL, up)
    for shelf_y, kinds in ((23, "pbpbp"), (43, "bpbpp")):
        wood(canvas, box(canvas, 2, shelf_y, 61, shelf_y + 2), 0.78 - 0.1 * across - 0.3 * (canvas.ys > shelf_y), 1072 + shelf_y, UP, foot - shelf_y)
        for index, kind in enumerate(kinds):
            cx = 8 + index * 11.5
            if kind == "p":                                                                          # un pot de porcelaine
                pot, lid = cylinder(canvas, cx, shelf_y - 14, shelf_y - 2, 4.5, ("whitewash", "chalk_cool"), foot, 0.3, 0.12, lid=1.5)
                waist = np.abs(canvas.ys - (shelf_y - 8)) < 3
                canvas.paint(pot & ~lid & ((np.abs(canvas.ys - (shelf_y - 12)) < 1) | (np.abs(canvas.ys - (shelf_y - 4)) < 1)), tone(canvas, 0.55 - 0.3 * (canvas.xs > cx), ("shutter_blue",)))
                canvas.paint(pot & waist & (np.abs(canvas.xs + 0.5 - cx) < 3) & (np.abs(canvas.ys - (shelf_y - 8)) < 2), tone(canvas, 0.95, ("whitewash", "buttercup"), 0.3))
                canvas.paint(pot & waist & (np.abs(canvas.xs + 0.5 - cx) < 2) & (canvas.ys == shelf_y - 8), RAMPS["shutter_blue"][1])
                knob = ellipse(canvas, cx, shelf_y - 16, 1.6, 1.3)[0]
                canvas.paint(knob, tone(canvas, 0.6, ("shutter_blue",)))
                outline(canvas, pot | knob, SOFT)
            else:                                                                                    # un flacon ambré ou vert
                names = ("berry", "ochre") if index % 2 else ("boat_green", "fen_cool")
                flask = ball(canvas, cx, shelf_y - 5, 4, 3.8, names, foot, 0.4, -0.05, ring=False) | box(canvas, int(cx) - 1, shelf_y - 13, int(cx), shelf_y - 8)
                canvas.paint(box(canvas, int(cx) - 1, shelf_y - 13, int(cx), shelf_y - 8), tone(canvas, 0.6 - 0.3 * (canvas.xs > cx - 1), names, 0.4))
                canvas.paint(box(canvas, int(cx) - 1, shelf_y - 15, int(cx), shelf_y - 14), tone(canvas, 0.6, ("oak",)))
                canvas.paint(box(canvas, int(cx) - 2, shelf_y - 6, int(cx) + 1, shelf_y - 4), tone(canvas, 0.95, ("whitewash",)))
                outline(canvas, flask | box(canvas, int(cx) - 1, shelf_y - 15, int(cx), shelf_y - 14), SOFT)
    wood(canvas, box(canvas, 2, 46, 61, foot), 0.3, 1075, FACADE_NORMAL, up)
    drawers(canvas, 4, 59, 47, foot - 4, 6, 5, foot, 1076)
    wood(canvas, box(canvas, 0, foot - 3, 63, foot) | box(canvas, 0, 5, 2, foot) | box(canvas, 61, 5, 63, foot), 0.5 - 0.25 * (canvas.xs > 32), 1077, FACADE_NORMAL, up, False)
    close(canvas, foot)


def drying_herbs(canvas):
    """La ficelle du séchoir tendue entre deux clous, et ses bouquets pendus tête en bas, liés de raphia : la lavande en
    épis violets, le thym gris-vert, la camomille aux fleurs blanches à cœur jaune, la sauge, le romarin."""
    foot, high = canvas.height_px, standing(canvas, canvas.height_px + 40)
    canvas.paint(np.abs(canvas.ys + 0.5 - 3 - 2.5 * np.sin(np.pi * np.clip(canvas.xs / 63, 0, 1))) < 0.6, RAMPS["linen"][3])      # la ficelle
    for nail_x in (1, 62):
        dot(canvas, nail_x, 3, RAMPS["iron"][2])
    rng = np.random.default_rng(1080)
    for index, (kind, names) in enumerate(HERBS):
        x = 6 + index * 10.4
        top = 3 + 2.5 * np.sin(np.pi * x / 63)
        bunch = np.zeros(canvas.xs.shape, bool)
        for stem in range(7):
            end = (x + (stem - 3) * 1.4 + rng.uniform(-0.5, 0.5), top + 17 + rng.uniform(-3, 4))
            twig, along, light, normal = tube(canvas, path((x + 0.5, top + 3), end, rng.uniform(-1, 1)), 1.1)
            canvas.paint(twig, tone(canvas, 0.35 + 0.2 * (stem < 3), ("fen", "scrub"), 0.6), normal=normal, height=high)
            bunch |= twig
            if kind == "lavender":
                head = tube(canvas, path((end[0], end[1] - 5), end), 2.2, 1.6)[0]
                canvas.paint(head, tone(canvas, 0.55 + 0.3 * (((canvas.ys + stem) % 2) == 0) - 0.15 * (canvas.xs > end[0]), names, 0.3), normal=UP, height=high)
            elif kind == "chamomile":
                head = ellipse(canvas, end[0], end[1], 2, 1.6)[0]
                canvas.paint(head, tone(canvas, 0.95 - 0.2 * (canvas.xs > end[0]), names))
                dot(canvas, int(end[0]), int(end[1]), RAMPS["buttercup"][3])
            else:
                head = grow(twig, 2 if kind == "sage" else 1) & (along > 0.3) & (((canvas.xs + canvas.ys + stem) % (3 if kind == "sage" else 2)) == 0)
                canvas.paint(head, tone(canvas, 0.5 + 0.3 * (canvas.xs < end[0]), names, 0.4), normal=UP, height=high)
            bunch |= head
        tie = box(canvas, int(x) - 1, int(top) + 2, int(x) + 2, int(top) + 4)
        canvas.paint(tie, tone(canvas, 0.8 - 0.3 * (canvas.ys > top + 3), ("straw",)))
        outline(canvas, bunch | tie, SOFT)
    close(canvas, foot, warmth=0.05, coolness=0.06)


def alembic(canvas):
    """L'alambic de cuivre de l'herboriste : la cucurbite ronde sur son fourneau de briques où brûle la flamme, le
    chapiteau en dôme, le col de cygne qui descend vers le flacon où goutte l'essence verte."""
    foot, across, up = begin(canvas)
    stove = box(canvas, 2, 42, 23, foot)
    bricks(canvas, stove, 0.5 - 0.2 * (canvas.xs > 12), foot, 1090)
    door = (np.hypot(canvas.xs + 0.5 - 12.5, canvas.ys + 0.5 - 53) <= 5) & (canvas.ys <= 58) | box(canvas, 8, 53, 17, 58)
    canvas.paint(door, tone(canvas, 0.1, ("brick",)))
    outline(canvas, stove, SOFT)
    pot = ball(canvas, 12.5, 35, 9.5, 7.5, COPPER, foot, 0.35, 0.05, ring=False)
    canvas.paint(pot & (np.abs(canvas.ys - 37) < 0.6) & (((canvas.xs) % 3) == 0), RAMPS["buttercup"][4])                           # les rivets
    neck = box(canvas, 10, 24, 15, 29)
    canvas.paint(neck, tone(canvas, 0.65 - 0.35 * (canvas.xs - 10) / 5, COPPER, 0.4), normal=FACADE_NORMAL, height=up)
    helmet = ball(canvas, 12.5, 20, 6, 5, COPPER, foot, 0.5, 0.08, ring=False)
    knob = ball(canvas, 12, 14, 1.6, 1.4, BRASS, foot, ring=False)
    swan, along, light, normal = tube(canvas, path((17, 19), (27, 44), -5), 2.6, 1.8)
    canvas.paint(swan, tone(canvas, light + 0.05, COPPER, 0.5), normal=normal, height=up)
    outline(canvas, pot | neck | helmet | knob | swan, SOFT)
    flask = ball(canvas, 26.5, 54, 4.5, 5.5, ("glass",), foot, lift=0.15, ring=False) | box(canvas, 25, 45, 27, 49)
    canvas.paint(flask & (canvas.ys > 53), tone(canvas, 0.6 - 0.3 * (canvas.xs > 27), ("boat_green", "fern"), 0.5))
    canvas.paint(box(canvas, 25, 45, 27, 49), tone(canvas, 0.8 - 0.3 * (canvas.xs > 25), ("glass",)))
    dot(canvas, 27, 50, RAMPS["fern"][3])
    outline(canvas, flask, SOFT)
    finish(canvas, foot)
    canvas.paint(glow(canvas, 12.5, 55, 4.5), to_ramp(1.05 - np.hypot(canvas.xs + 0.5 - 12.5, (canvas.ys + 0.5 - 55) * 1.2) / 4.5, RAMPS["lamp"]))
    outline(canvas, opaque(canvas))


# ---------------------------------------------------------------- la poste
def post_counter(canvas):
    """Le guichet de la poste : comptoir bleu des Postes à filets jaunes, grille de laiton au guichet en arc sous la plaque
    POSTES ; les tampons sur leur râtelier, le tampon encreur, le pèse-lettres, les lettres timbrées."""
    foot, across, up = begin(canvas)
    wood(canvas, box(canvas, 1, 46, 94, foot), 0.45 - 0.15 * across, 1100, FACADE_NORMAL, up)
    painted_panels(canvas, 3, 92, 49, foot - 6, 4, ("shutter_blue", "boat_blue"), foot, 1101, "buttercup")
    wood(canvas, box(canvas, 1, foot - 4, 94, foot), 0.24 - 0.1 * across + 0.4 * (canvas.ys == foot - 4), 1102, FACADE_NORMAL, up)
    wood(canvas, box(canvas, 0, 38, 95, 45), 0.8 - 0.15 * across - 0.35 * (canvas.ys > 43), 1103, UP, foot - 38)
    screen = box(canvas, 31, 10, 92, 38)
    canvas.paint(screen, tone(canvas, 0.2 + 0.08 * (noise_2d(canvas, 4, 4, 1104) - 0.5), ("oak", "wood"), 0.5))
    window = ((np.abs(canvas.xs + 0.5 - 61.5) <= 9) & (canvas.ys >= 22) & (canvas.ys <= 38)) | (np.hypot(canvas.xs + 0.5 - 61.5, canvas.ys + 0.5 - 22) <= 9)
    bars = screen & ~window & ((canvas.xs % 3) == 0)
    frame = box(canvas, 30, 9, 93, 11) | box(canvas, 30, 9, 32, 38) | box(canvas, 91, 9, 93, 38) | (screen & ~window & grow(window, 2))
    canvas.paint(bars | frame, tone(canvas, 0.85 - 0.35 * across - 0.2 * bars, BRASS, 0.3), normal=FACADE_NORMAL, height=up)
    plate = box(canvas, 47, 1, 76, 8)
    canvas.paint(plate, tone(canvas, 0.9 - 0.25 * (canvas.xs > 70) - 0.2 * (canvas.ys == 8), ("buttercup", "gorse"), 0.5), normal=FACADE_NORMAL, height=up)
    letters(canvas, "POSTES", 51, 2, RAMPS["shutter_blue"][1])
    outline(canvas, plate | frame, SOFT)
    for index, (left, top) in enumerate(((55, 34), (59, 33), (63, 35))):                         # les lettres, au guichet
        letter = box(canvas, left, top, left + 7, top + 4)
        canvas.paint(letter, tone(canvas, 0.95 - 0.15 * (canvas.ys > top + 2), ("whitewash", "chalk_warm"), 0.3 * index), normal=UP, height=foot - top)
        canvas.paint(box(canvas, left + 5, top + 1, left + 6, top + 2), RAMPS["shutter_red" if index != 1 else "shutter_blue"][2])
        outline(canvas, letter, SOFT)
    rack = box(canvas, 3, 31, 17, 33) | box(canvas, 3, 25, 4, 33) | box(canvas, 16, 25, 17, 33)            # le râtelier et ses tampons
    wood(canvas, rack, 0.6 - 0.2 * (canvas.xs > 10), 1105, FACADE_NORMAL, up)
    for stamp_x in (6, 9, 12, 15):
        handle = ball(canvas, stamp_x, 22, 1.6, 1.6, ("oak", "straw"), foot, 0.4, 0.2, ring=False) | box(canvas, stamp_x - 1, 23, stamp_x - 1, 29)
        canvas.paint(box(canvas, stamp_x - 2, 29, stamp_x, 30), RAMPS["tar"][2])
        canvas.paint(box(canvas, stamp_x - 1, 23, stamp_x - 1, 28), RAMPS["oak"][5])
        outline(canvas, handle | box(canvas, stamp_x - 2, 29, stamp_x, 30), SOFT)
    pad = box(canvas, 5, 36, 15, 40)
    canvas.paint(pad, tone(canvas, 0.6 - 0.3 * (canvas.xs > 10) + 0.25 * (canvas.ys == 36), ("slate",)), normal=UP, height=foot - 36)
    canvas.paint(box(canvas, 6, 37, 14, 38), tone(canvas, 0.3, ("ragged_robin",)))
    weigher = box(canvas, 19, 37, 27, 40) | box(canvas, 22, 27, 24, 36) | box(canvas, 18, 25, 28, 26)
    canvas.paint(weigher, tone(canvas, 0.85 - 0.35 * (canvas.xs - 18) / 10, BRASS, 0.3), normal=FACADE_NORMAL, height=up)
    canvas.paint(box(canvas, 19, 22, 26, 24), tone(canvas, 0.95, ("whitewash",)))
    outline(canvas, pad | weigher | box(canvas, 19, 22, 26, 24), SOFT)
    close(canvas, foot)


def pigeonholes(canvas):
    """Le casier de tri du facteur : six rangées de sept cases où dépassent les lettres blanches, crème, bleues et
    roses, une étiquette sous chaque rangée ; dessous, la tablette de tri et deux tiroirs."""
    foot, across, up = begin(canvas)
    wood(canvas, box(canvas, 0, 1, 63, foot), 0.55 - 0.2 * across, 1110, FACADE_NORMAL, up, False, ("oak", "straw"), 0.4)
    rng = np.random.default_rng(1111)
    for row in range(6):
        for column in range(7):
            left, top = 4 + column * 8, 5 + row * 8
            canvas.paint(box(canvas, left, top, left + 6, top + 5), tone(canvas, 0.12 + 0.12 * (canvas.ys > top + 2), ("oak", "wood"), 0.6))
            for index in range(int(rng.integers(0, 4))):
                names = (("whitewash",), ("chalk_warm",), ("forget_me_not",), ("thrift",), ("whitewash",))[int(rng.integers(5))]
                letter = box(canvas, left + 1 + index, top + 2 - index % 2 + int(rng.integers(0, 2)), left + 5, top + 5)
                canvas.paint(letter, tone(canvas, 0.9 - 0.25 * (canvas.xs > left + 3) - 0.1 * index, names, 0.3))
                if rng.random() < 0.4:
                    dot(canvas, left + 4, top + 3 - index % 2, RAMPS["shutter_red"][2])
            canvas.paint(box(canvas, left + 2, top + 6, left + 4, top + 6), tone(canvas, 0.95, ("whitewash",)))
    canvas.paint(box(canvas, 0, 0, 63, 1), tone(canvas, 0.85 - 0.2 * across, ("oak",)))
    shelf = box(canvas, 0, 53, 63, 57)
    wood(canvas, shelf, 0.8 - 0.15 * across - 0.35 * (canvas.ys > 55), 1112, UP, foot - 53)
    canvas.paint(box(canvas, 20, 53, 30, 55), tone(canvas, 0.95 - 0.1 * (canvas.xs > 26), ("whitewash",)), normal=UP, height=foot - 53)
    for left in (4, 33):
        drawer = box(canvas, left, 60, left + 26, foot - 4)
        wood(canvas, drawer, 0.55 - 0.2 * (canvas.xs - left) / 26, 1113 + left, FACADE_NORMAL, up)
        canvas.paint(box(canvas, left + 10, 64, left + 16, 65), tone(canvas, 0.85 - 0.3 * (canvas.xs > left + 13), BRASS))
        outline(canvas, drawer, SOFT)
    close(canvas, foot)


def parcel(canvas, x0, x1, top, depth, bottom, foot, seed, names=KRAFT):
    """Un colis de papier kraft : son dessus, sa face, la ficelle en croix, l'étiquette et le cachet de cire rouge."""
    lid, front = box(canvas, x0, top, x1, top + depth - 1), box(canvas, x0, top + depth, x1, bottom)
    middle = (x0 + x1) // 2
    canvas.paint(lid, tone(canvas, 0.86 - 0.25 * (canvas.xs - x0) / (x1 - x0) + 0.05 * (noise_2d(canvas, 2, 1, seed) - 0.5), names, 0.4), normal=UP, height=foot - top)
    canvas.paint(front, tone(canvas, 0.6 - 0.3 * (canvas.xs - x0) / (x1 - x0) + 0.05 * (noise_2d(canvas, 2, 1, seed + 1) - 0.5), names, 0.6), normal=FACADE_NORMAL, height=standing(canvas, foot))
    canvas.paint((lid | front) & ((canvas.xs == middle) | (canvas.ys == top + depth // 2)), tone(canvas, 0.85 - 0.3 * (canvas.ys > top + depth), ("linen",)))
    canvas.paint(box(canvas, x0 + 2, top + depth + 2, middle - 2, bottom - 2), tone(canvas, 0.95, ("whitewash",)))
    canvas.paint(box(canvas, x0 + 3, top + depth + 3, middle - 3, top + depth + 3) & ((canvas.xs % 2) == 0), RAMPS["shutter_blue"][1])
    canvas.paint(ellipse(canvas, middle + 0.5, top + depth // 2 + 0.5, 1.6, 1.2)[0], RAMPS["shutter_red"][2])
    outline(canvas, lid | front, SOFT)


def parcel_pile(canvas):
    """La pile de colis du bureau de poste, ficelés en croix, étiquetés, scellés de cire rouge, timbrés."""
    foot, across, up = begin(canvas)
    for x0, x1, top, depth, bottom, seed, names in ((1, 18, 21, 5, foot, 1120, KRAFT), (19, 30, 26, 4, foot, 1121, ("sand", "straw")),
                                                    (4, 16, 11, 4, 20, 1122, ("straw", "oak")), (18, 27, 17, 3, 25, 1123, KRAFT)):
        parcel(canvas, x0, x1, top, depth, bottom, foot, seed, names)
    dot(canvas, 25, 29, RAMPS["shutter_blue"][2])
    close(canvas, foot)


def mail_sacks(canvas):
    """Deux sacs postaux de grosse toile grise, l'un debout, l'autre couché, marqués PTT au pochoir bleu ; la corde du
    col et son étiquette de laiton."""
    foot, across, up = begin(canvas)
    lying, side, down = cushion(canvas, 19, 31, 12, 6.5, ("linen", "chalk_cool"), foot, 0.5, power=2.6)
    canvas.paint(lying & (np.abs(side - 0.3) < 0.08), tone(canvas, 0.45, ("shutter_blue",)))
    outline(canvas, lying, SOFT)
    standing_sack, side, down = cushion(canvas, 10, 22, 8.5, 13, ("linen", "chalk_cool"), foot, 0.35, power=2.4)
    neck = box(canvas, 7, 6, 12, 10) & (np.abs(canvas.xs + 0.5 - 9.5) < 1.5 + (10 - canvas.ys) * 0.5)
    canvas.paint(neck, tone(canvas, 0.75 - 0.3 * (canvas.xs > 10) + 0.1 * ((canvas.xs % 2) == 0), ("linen", "chalk_cool"), 0.4), normal=FACADE_NORMAL, height=up)
    canvas.paint(box(canvas, 7, 10, 12, 11), tone(canvas, 0.5 + 0.2 * (canvas.xs < 9), ("straw", "oak"), 0.4))
    letters(canvas, "PTT", 4, 20, RAMPS["shutter_blue"][1])
    canvas.paint(standing_sack & (canvas.ys >= 27) & (canvas.ys <= 28), tone(canvas, 0.5, ("shutter_blue",)))
    tag = box(canvas, 13, 12, 16, 15)
    canvas.paint(box(canvas, 12, 11, 13, 12), RAMPS["straw"][1])
    canvas.paint(tag, tone(canvas, 0.85 - 0.3 * (canvas.xs > 14), BRASS))
    outline(canvas, standing_sack | neck | tag, SOFT)
    close(canvas, foot)


def post_poster(canvas):
    """L'affiche des Postes punaisée au mur : fond jaune, bandeau bleu marqué POSTES, le timbre rouge dentelé, la lettre,
    les lignes d'horaires ; le coin du bas qui rebique."""
    foot, high = canvas.height_px, standing(canvas, canvas.height_px + 40)
    sheet = box(canvas, 3, 2, 28, 29) & ~((canvas.xs + canvas.ys > 53) & (canvas.xs > 24))
    canvas.paint(sheet, tone(canvas, 0.78 - 0.15 * (canvas.xs > 16) + 0.06 * (noise_2d(canvas, 2, 2, 1130) - 0.5), ("buttercup", "gorse"), 0.4), normal=FACADE_NORMAL, height=high)
    canvas.paint(sheet & (canvas.ys <= 9), tone(canvas, 0.5 - 0.15 * (canvas.xs > 16), ("shutter_blue", "boat_blue"), 0.4))
    letters(canvas, "POSTES", 4, 3, RAMPS["buttercup"][4])
    stamp = box(canvas, 18, 11, 25, 19)
    canvas.paint(stamp & ~(((canvas.xs + canvas.ys) % 2 == 0) & ((canvas.xs == 18) | (canvas.xs == 25) | (canvas.ys == 11) | (canvas.ys == 19))), tone(canvas, 0.95, ("whitewash",)))
    canvas.paint(box(canvas, 19, 12, 24, 18), tone(canvas, 0.45 + 0.3 * (canvas.ys < 15), ("shutter_red", "geranium"), 0.4))
    canvas.paint(ellipse(canvas, 21.5, 15.5, 1.6, 2)[0], tone(canvas, 0.9, ("whitewash",)))
    envelope = box(canvas, 9, 20, 18, 24)
    canvas.paint(envelope, tone(canvas, 0.95 - 0.1 * (canvas.xs > 14), ("whitewash",)))
    canvas.paint(envelope & (np.abs(canvas.ys - 20 - (4.5 - np.abs(canvas.xs - 13.5)) * 0.6) < 0.6), RAMPS["chalk_cool"][3])
    canvas.paint(box(canvas, 6, 12, 15, 13) | box(canvas, 6, 15, 13, 16), RAMPS["shutter_blue"][1])
    canvas.paint((box(canvas, 5, 19, 8, 21) | box(canvas, 19, 19, 22, 21)) & (((canvas.xs + canvas.ys) % 2) == 0), RAMPS["whitewash"][-1])
    canvas.paint(sheet & (canvas.ys >= 26) & (canvas.ys <= 28) & ((canvas.ys % 2) == 0) & (canvas.xs > 5) & (canvas.xs < 24) & ((canvas.xs % 5) != 0), RAMPS["shutter_blue"][1])
    curl = box(canvas, 22, 24, 28, 29) & (canvas.xs + canvas.ys > 51) & (canvas.xs + canvas.ys <= 53)
    canvas.paint(curl, tone(canvas, 0.95, ("buttercup",)))
    for pin_x, pin_y in ((4, 3), (27, 3), (4, 28)):
        dot(canvas, pin_x, pin_y, RAMPS["shutter_red"][3])
    close(canvas, foot, warmth=0.04, coolness=0.05)


PIECES = [
    furniture("bread_oven", 2, 2.5, bread_oven, lamp=(0.8, -0.9)), furniture("kneading_trough", 2, 1.5, kneading_trough), furniture("flour_sacks", 1, 1.25, flour_sacks),
    furniture("fish_counter", 3, 1.75, fish_counter), furniture("eel_tank", 2, 1.5, eel_tank), wall_hung("smoked_eels", 2, 1, 0.55, smoked_eels),
    furniture("smoking_cabinet", 1, 2.5, smoking_cabinet), furniture("fish_baskets", 1, 1.25, fish_baskets),
    furniture("herb_counter", 3, 2, herb_counter), furniture("apothecary_wall", 2, 2.5, apothecary_wall),
    wall_hung("drying_herbs", 2, 1, 0.5, drying_herbs), furniture("alembic", 1, 2, alembic, lamp=(0.4, -0.25)),
    furniture("post_counter", 3, 2.25, post_counter), furniture("pigeonholes", 2, 2.5, pigeonholes),
    furniture("parcel_pile", 1, 1.25, parcel_pile), furniture("mail_sacks", 1, 1.25, mail_sacks), wall_hung("post_poster", 1, 1, 0.6, post_poster),
]
