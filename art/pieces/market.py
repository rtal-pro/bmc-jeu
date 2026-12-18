"""Les étals et les objets de la place du marché (lot 2, tâche 2.4) : trois étals différents, un réverbère,
des cageots de poisson, des tonneaux, un banc, une pompe à bras. Chacun est posé comme meuble sur la carte
(src/biomes/opal_coast.js), jamais en miroir : la lumière peinte vient d'en haut à gauche.
Les faces qui se dressent sont tournées vers le sud et leur hauteur se compte depuis le pied ; les dessus
regardent le ciel ; les fûts (poteau, tonneau, pompe) sont des cylindres.
"""
import numpy as np
from kit.canvas import darken, noise_2d, outline, to_ramp
from kit.charter import RAMPS
from kit.finish import finish
from kit.house_parts import AWNING_NORMAL, FACADE_NORMAL, UP, box, dot
from pieces import Piece

STALL_FOOT = 62                 # le pied d'un étal dans son image de 64 points (ancre à 1,94 case)
COUNTER_TOP = 38                # le dessus du comptoir, où se pose la marchandise
STREET_LAMP_FOOT = 94
STREET_LAMP_HEAD = (0.5, (13 - STREET_LAMP_FOOT) / 32)   # le cœur de la lanterne, en cases depuis le bord ouest et le pied


def standing(canvas, foot):
    """La hauteur au-dessus du sol d'une face qui se dresse depuis la ligne de pied."""
    return np.clip(foot - canvas.ys, 0, 255)


def cylinder(canvas, centre, radius):
    """La normale d'un fût vertical d'axe `centre`, et la position de chaque point sur son tour (-1 à 1)."""
    across = np.clip((canvas.xs + 0.5 - centre) / radius, -1, 1)
    normal = np.stack([across, np.sqrt(1 - across ** 2), np.full_like(across, 0.2)], -1)
    return normal / np.linalg.norm(normal, axis=-1, keepdims=True), across


def planks(canvas, mask, ramp, foot, vertical=True, pitch=6, normal=FACADE_NORMAL, base=0.5):
    """Des planches, un joint sombre tous les `pitch` points, du grain dans le sens du bois."""
    along = canvas.xs if vertical else canvas.ys
    grain = noise_2d(canvas, 2, 8, 61) if vertical else noise_2d(canvas, 8, 2, 62)
    value = base + 0.3 * (grain - 0.5) - 0.1 * ((along // pitch) % 2)
    canvas.paint(mask, to_ramp(value, ramp), normal=normal, height=standing(canvas, foot))
    canvas.paint(mask & (along % pitch == 0), ramp[1])


def ellipse(canvas, centre_x, centre_y, half_width, half_height):
    return ((canvas.xs + 0.5 - centre_x) / half_width) ** 2 + ((canvas.ys + 0.5 - centre_y) / half_height) ** 2 < 1


# ---------------------------------------------------------------- les étals

def stall(canvas, stripes, goods):
    """Un étal : deux poteaux, une bâche à rayures festonnée, un comptoir de planches. `stripes` : les deux
    rampes des rayures ; `goods(canvas)` peint la marchandise posée sur le comptoir."""
    wood, foot = RAMPS["wood"], STALL_FOOT
    canvas.paint(box(canvas, 6, 20, 57, COUNTER_TOP - 1), to_ramp(0.22 + 0.08 * (canvas.ys > 30), stripes[0]),
                 normal=FACADE_NORMAL, height=standing(canvas, foot))                      # la toile du fond, à l'ombre
    for post_x in (4, 56):                                                                # les poteaux
        post = box(canvas, post_x, 14, post_x + 3, foot - 1)
        canvas.paint(post, wood[3], normal=FACADE_NORMAL, height=standing(canvas, foot))
        canvas.paint(post & (canvas.xs == post_x), wood[4])
        canvas.paint(post & (canvas.xs == post_x + 3), wood[1])
    stripe = ((canvas.xs - 1) // 8) % 2
    shade_value = 0.82 - 0.018 * (canvas.ys - 4)
    colours = np.where(stripe[..., None] == 0, to_ramp(shade_value, stripes[0]), to_ramp(shade_value, stripes[1]))
    awning = box(canvas, 1, 4, 62, 19)
    scallop = np.zeros_like(awning)
    for left in range(1, 62, 8):                                                          # le feston, une dent par rayure
        scallop |= ellipse(canvas, left + 4, 19.5, 4.2, 4) & (canvas.ys >= 20)
    canvas.paint(awning | scallop, colours, normal=AWNING_NORMAL, height=standing(canvas, foot))
    canvas.paint(box(canvas, 1, 4, 62, 4), to_ramp(0.95, stripes[1]))                    # l'arête de la bâche
    darken(canvas, scallop & (canvas.ys >= 22))
    darken(canvas, box(canvas, 6, 20, 57, 26) & ~scallop)                                  # l'ombre de la bâche
    goods(canvas)
    canvas.paint(box(canvas, 2, COUNTER_TOP, 61, COUNTER_TOP + 3), to_ramp(0.75 + 0.15 * (noise_2d(canvas, 8, 2, 63) - 0.5), wood),
                 normal=UP, height=foot - COUNTER_TOP - 4)                                 # le dessus du comptoir
    canvas.paint(box(canvas, 2, COUNTER_TOP + 3, 61, COUNTER_TOP + 3), wood[4])
    planks(canvas, box(canvas, 3, COUNTER_TOP + 4, 60, foot), wood, foot, base=0.48)       # la façade du comptoir
    valance = box(canvas, 3, COUNTER_TOP + 4, 60, COUNTER_TOP + 8)                         # la toile sous le comptoir
    for left in range(3, 60, 8):
        valance |= ellipse(canvas, left + 4, COUNTER_TOP + 8.5, 4.2, 3) & (canvas.ys > COUNTER_TOP + 8)
    valance &= box(canvas, 3, 0, 60, foot)
    canvas.paint(valance, np.where(stripe[..., None] == 0, to_ramp(0.6, stripes[0]), to_ramp(0.6, stripes[1])),
                 normal=FACADE_NORMAL, height=standing(canvas, foot))
    canvas.paint(box(canvas, 3, COUNTER_TOP + 4, 60, COUNTER_TOP + 4), wood[0])
    darken(canvas, box(canvas, 3, COUNTER_TOP + 10, 60, COUNTER_TOP + 11) & ~valance)
    outline(canvas, canvas.rgba[..., 3] > 0)


def fish_goods(canvas):
    """Un lit de glace pilée, des maquereaux, des rougets, une plie ; une ardoise au poteau."""
    ice = box(canvas, 7, 32, 56, COUNTER_TOP - 1)
    canvas.paint(ice, to_ramp(0.45 + 0.55 * noise_2d(canvas, 2, 2, 71), RAMPS["fall"][3:]), normal=UP, height=26)
    fishes = [(13, 31, 6, "mackerel"), (25, 33, 6, "mullet"), (38, 31, 6, "mackerel"), (49, 33, 6, "mullet"),
              (19, 35, 6, "mullet"), (31, 36, 7, "plaice"), (45, 36, 6, "mackerel")]
    for centre_x, centre_y, half_length, kind in fishes:
        body = ellipse(canvas, centre_x, centre_y, half_length, 2.2 if kind != "plaice" else 3)
        tail = (canvas.ys >= centre_y - 2) & (canvas.ys <= centre_y + 1) & (canvas.xs >= centre_x + half_length - 1) \
            & (canvas.xs <= centre_x + half_length + 2) & (np.abs(canvas.ys + 0.5 - centre_y) <= canvas.xs - centre_x - half_length + 2)
        ramp = {"mackerel": RAMPS["glass"], "mullet": RAMPS["shutter_red"], "plaice": RAMPS["sand"]}[kind]
        value = 0.75 - 0.35 * (canvas.ys + 0.5 > centre_y) + 0.1 * (canvas.xs < centre_x)
        canvas.paint(body | tail, to_ramp(value, ramp), normal=UP, height=27)
        if kind == "mackerel":                                                            # les zébrures du dos
            canvas.paint(body & (canvas.ys + 0.5 < centre_y) & ((canvas.xs + canvas.ys) % 3 == 0), RAMPS["shutter_green"][0])
        if kind == "plaice":                                                              # les taches orange
            canvas.paint(body & ((canvas.xs * 7 + canvas.ys * 5) % 11 == 0), RAMPS["berry"][1])
        dot(canvas, centre_x - half_length + 2, centre_y - 1, RAMPS["tar"][0])            # l'œil
    slate = box(canvas, 8, 21, 17, 28)                                                    # l'ardoise de la criée
    canvas.paint(slate, RAMPS["tar"][2], normal=FACADE_NORMAL, height=36)
    canvas.paint(slate & ((canvas.ys == 23) | (canvas.ys == 26)) & (canvas.xs > 9) & (canvas.xs < 15 + (canvas.ys == 23) * 1), RAMPS["whitewash"][5])


def grocery_goods(canvas):
    """Trois cageots : carottes, choux, pommes ; une citrouille au bout du comptoir."""
    wood = RAMPS["wood"]
    contents = [(8, RAMPS["berry"], "carrot"), (24, RAMPS["leaf"], "cabbage"), (40, RAMPS["geranium"], "apple")]
    for left, ramp, kind in contents:
        crate = box(canvas, left, 31, left + 13, COUNTER_TOP - 1)
        planks(canvas, crate, wood, STALL_FOOT, vertical=False, pitch=3, base=0.55)
        heap = ellipse(canvas, left + 7, 30.5, 7.5, 3.5) & (canvas.ys <= 31)
        if kind == "carrot":
            value = 0.55 + 0.3 * (((canvas.xs - canvas.ys) % 4) < 2)
        elif kind == "cabbage":
            value = 0.35 + 0.45 * (ellipse(canvas, left + 4, 29, 3, 2.5) | ellipse(canvas, left + 10, 29.5, 3, 2.5))
        else:
            value = 0.45 + 0.4 * (((canvas.xs // 3 + canvas.ys // 2) % 2) == 0)
        canvas.paint(heap, to_ramp(value, ramp), normal=UP, height=30)
        if kind == "carrot":                                                              # les fanes
            canvas.paint(heap & (canvas.ys <= 28) & (canvas.xs % 3 == 0), RAMPS["fern"][2])
    pumpkin = ellipse(canvas, 57, 34.5, 5, 4)
    canvas.paint(pumpkin, to_ramp(0.75 - 0.08 * (canvas.xs - 52) + 0.15 * ((canvas.xs - 57) % 3 == 0), RAMPS["roof_tile"]),
                 normal=FACADE_NORMAL, height=26)
    canvas.paint(box(canvas, 57, 29, 57, 30), RAMPS["fern"][1])


def basket_goods(canvas):
    """Des paniers d'osier sur le comptoir et deux suspendus sous la bâche, un rouleau de cordage."""
    osier = RAMPS["path"]
    weave = (((canvas.xs + canvas.ys) % 4) < 2) ^ (((canvas.xs - canvas.ys) % 4) < 2)
    baskets = [(14, 33, 7, 4.5), (30, 32, 8, 5.5), (46, 34, 6, 3.5)]
    for centre_x, centre_y, half_width, half_height in baskets:
        basket = ellipse(canvas, centre_x, centre_y, half_width, half_height) & (canvas.ys + 0.5 >= centre_y - half_height * 0.3)
        canvas.paint(basket, to_ramp(0.45 + 0.3 * weave - 0.1 * (canvas.xs > centre_x), osier), normal=FACADE_NORMAL, height=28)
        rim = basket & (canvas.ys == int(centre_y - half_height * 0.3))
        canvas.paint(rim, osier[4])
        handle = ellipse(canvas, centre_x, centre_y - half_height * 0.3, half_width * 0.7, half_height * 1.2) \
            & ~ellipse(canvas, centre_x, centre_y - half_height * 0.3, half_width * 0.7 - 1.2, half_height * 1.2 - 1.2) \
            & (canvas.ys + 0.5 < centre_y - half_height * 0.3)
        canvas.paint(handle, osier[2], normal=FACADE_NORMAL, height=34)
    for centre_x in (22, 41):                                                             # sous la bâche
        hanging = ellipse(canvas, centre_x, 25, 4, 3) & (canvas.ys >= 24)
        canvas.paint(hanging, to_ramp(0.4 + 0.3 * weave, osier), normal=FACADE_NORMAL, height=40)
        canvas.paint(box(canvas, centre_x, 20, centre_x, 23), RAMPS["bark"][1])
    rope = ellipse(canvas, 55, 34, 4, 3) & ~ellipse(canvas, 55, 34, 1.6, 1.2)
    canvas.paint(rope, to_ramp(0.5 + 0.35 * (((canvas.xs + canvas.ys * 2) % 3) == 0), RAMPS["sand"]), normal=UP, height=26)


# ---------------------------------------------------------------- les objets

def street_lamp(canvas):
    """Un réverbère de fonte : socle de pierre, fût cannelé, lanterne à quatre vitres, chapeau et pointe."""
    iron, stone, foot = RAMPS["iron"], RAMPS["stone"], STREET_LAMP_FOOT
    plinth = box(canvas, 9, 86, 22, foot)
    canvas.paint(plinth, to_ramp(0.55 - 0.03 * (canvas.xs - 9), stone), normal=FACADE_NORMAL, height=standing(canvas, foot))
    canvas.paint(box(canvas, 9, 86, 22, 86), stone[6], normal=UP, height=8)
    for top, bottom, centre, radius in ((22, 85, 16, 2.5), (76, 85, 16, 4.5), (58, 60, 16, 3.5), (19, 21, 16, 6.5)):
        normal, across = cylinder(canvas, centre, radius)
        shaft = box(canvas, round(centre - radius), top, round(centre + radius) - 1, bottom)
        canvas.paint(shaft, to_ramp(0.7 - 0.55 * (across + 1) / 2, iron), normal=normal, height=standing(canvas, foot))
        canvas.paint(shaft & (np.abs(across + 0.45) < 0.2), RAMPS["slate"][3])            # le reflet du fût
    head = box(canvas, 10, 8, 21, 18)                                                     # la lanterne
    canvas.paint(head, iron[1], normal=FACADE_NORMAL, height=standing(canvas, foot))
    glass = box(canvas, 11, 9, 20, 17) & (canvas.xs != 15) & (canvas.xs != 16)
    canvas.paint(glass, to_ramp(0.55 + 0.45 * (canvas.ys < 12) + 0.2 * (canvas.xs < 15), RAMPS["trefoil"]))  # sans relief : elle brille
    cap = (canvas.ys >= 3) & (canvas.ys <= 7) & (np.abs(canvas.xs + 0.5 - 16) <= 3 + (canvas.ys - 3) * 1.4)
    canvas.paint(cap, to_ramp(0.65 - 0.5 * (canvas.xs > 15), iron), normal=AWNING_NORMAL, height=standing(canvas, foot))
    canvas.paint(box(canvas, 15, 0, 16, 2), iron[2], normal=FACADE_NORMAL, height=standing(canvas, foot))
    canvas.paint(box(canvas, 9, 18, 22, 18), iron[2])
    finish(canvas, foot)
    outline(canvas, canvas.rgba[..., 3] > 0)


def fish_crates(canvas):
    """Deux cageots de poisson l'un derrière l'autre, de la glace et des queues qui dépassent."""
    wood, foot = RAMPS["wood"], 30
    for left, top, right, bottom in ((9, 6, 30, 19), (1, 14, 24, 29)):                    # le cageot du fond d'abord
        front = box(canvas, left, top + 5, right, bottom)
        planks(canvas, front, wood, foot, vertical=False, pitch=3, base=0.5 if left == 1 else 0.38)
        rim = box(canvas, left, top, right, top + 4)
        canvas.paint(rim, to_ramp(0.5 + 0.45 * noise_2d(canvas, 2, 2, 72), RAMPS["fall"][3:]), normal=UP, height=foot - top)
        for centre_x in range(left + 4, right - 2, 6):
            fish = ellipse(canvas, centre_x, top + 2, 2.5, 1.6)
            canvas.paint(fish, to_ramp(0.8 - 0.4 * (canvas.ys > top + 2), RAMPS["glass"]), normal=UP, height=foot - top)
        canvas.paint(box(canvas, left, top + 5, right, top + 5), wood[4])
        canvas.paint(box(canvas, left, top + 5, left, bottom) | box(canvas, right, top + 5, right, bottom), wood[1])
    finish(canvas, foot)
    outline(canvas, canvas.rgba[..., 3] > 0)


def barrels(canvas):
    """Un tonneau cerclé de fer, son couvercle, et un seau à côté."""
    wood, iron, foot = RAMPS["wood"], RAMPS["iron"], 38
    normal, across = cylinder(canvas, 13, 9.5)
    bulge = 9.5 - 1.6 * ((canvas.ys - 24) / 13) ** 2                                       # le ventre du tonneau
    barrel = (np.abs(canvas.xs + 0.5 - 13) <= bulge) & (canvas.ys >= 10) & (canvas.ys <= 37)
    value = 0.68 - 0.4 * (across + 1) / 2 + 0.08 * ((canvas.xs // 3) % 2)
    canvas.paint(barrel, to_ramp(value, wood), normal=normal, height=standing(canvas, foot))
    for hoop_y in (13, 23, 34):
        canvas.paint(barrel & (np.abs(canvas.ys - hoop_y) <= 0.5), to_ramp(0.6 - 0.4 * (across + 1) / 2, iron))
    lid = ellipse(canvas, 13, 9.5, 8, 2.8)
    canvas.paint(lid, to_ramp(0.75 - 0.03 * (canvas.xs - 5), wood), normal=UP, height=foot - 10)
    canvas.paint(lid & (canvas.ys == 9), wood[2])
    pail_normal, pail_across = cylinder(canvas, 27, 4)
    pail = box(canvas, 23, 29, 30, 37)
    canvas.paint(pail, to_ramp(0.65 - 0.35 * (pail_across + 1) / 2, RAMPS["slate"]), normal=pail_normal, height=standing(canvas, foot))
    canvas.paint(ellipse(canvas, 26.5, 29, 4, 1.5), RAMPS["fall"][2], normal=UP, height=9)
    canvas.paint(pail & (canvas.ys == 32), iron[1])
    finish(canvas, foot)
    outline(canvas, canvas.rgba[..., 3] > 0)


def bench(canvas):
    """Un banc de planches sur deux pieds de fonte à accoudoirs."""
    wood, iron, foot = RAMPS["wood"], RAMPS["iron"], 30
    for top in (5, 10):                                                                   # le dossier
        planks(canvas, box(canvas, 5, top, 58, top + 3), wood, foot, vertical=False, pitch=4, base=0.55)
        canvas.paint(box(canvas, 5, top, 58, top), wood[4])
    seat = box(canvas, 3, 17, 60, 20)
    canvas.paint(seat, to_ramp(0.78 + 0.2 * (noise_2d(canvas, 8, 2, 64) - 0.5), wood), normal=UP, height=foot - 21)
    canvas.paint(box(canvas, 3, 21, 60, 22), wood[1], normal=FACADE_NORMAL, height=standing(canvas, foot))
    for leg_x in (7, 54):                                                                 # les pieds et accoudoirs
        frame = box(canvas, leg_x, 4, leg_x + 2, foot) | box(canvas, leg_x - 3, 14, leg_x + 2, 15)
        frame |= box(canvas, leg_x - 3, 23, leg_x - 2, foot) & (canvas.ys > 24)
        canvas.paint(frame, iron[1], normal=FACADE_NORMAL, height=standing(canvas, foot))
        canvas.paint(frame & (canvas.xs == leg_x), iron[2])
    finish(canvas, foot)
    outline(canvas, canvas.rgba[..., 3] > 0)


def hand_pump(canvas):
    """Une pompe à bras peinte en vert sur une auge de pierre, son bras, son bec, un filet d'eau."""
    paint, stone, foot = RAMPS["shutter_green"], RAMPS["stone"], 54
    trough = box(canvas, 2, 43, 29, 53)
    canvas.paint(trough, to_ramp(0.55 - 0.02 * (canvas.xs - 2) + 0.15 * (noise_2d(canvas, 3, 3, 73) - 0.5), stone),
                 normal=FACADE_NORMAL, height=standing(canvas, foot))
    canvas.paint(box(canvas, 2, 40, 29, 42), stone[6], normal=UP, height=foot - 43)
    canvas.paint(box(canvas, 4, 41, 27, 42), RAMPS["fall"][2], normal=UP, height=foot - 44)    # l'eau de l'auge
    canvas.paint(box(canvas, 5, 41, 12, 41), RAMPS["fall"][4])
    normal, across = cylinder(canvas, 16, 4)
    body = box(canvas, 12, 12, 19, 40)
    canvas.paint(body, to_ramp(0.75 - 0.55 * (across + 1) / 2, paint), normal=normal, height=standing(canvas, foot))
    for ring_y in (12, 21, 38):
        canvas.paint(body & (canvas.ys >= ring_y) & (canvas.ys <= ring_y + 1), to_ramp(0.85 - 0.5 * (across + 1) / 2, paint))
    canvas.paint(ellipse(canvas, 16, 10.5, 5, 2.5), paint[4], normal=UP, height=foot - 11)    # le chapeau
    spout = box(canvas, 20, 22, 25, 24) | box(canvas, 24, 25, 25, 26)
    canvas.paint(spout, paint[2], normal=FACADE_NORMAL, height=standing(canvas, foot))
    canvas.paint(box(canvas, 24, 27, 25, 40) & (canvas.ys % 3 != 1), RAMPS["fall"][4])        # le filet d'eau
    lever = (np.abs(canvas.ys + 0.5 - (6 + 0.45 * (canvas.xs - 2))) <= 1) & (canvas.xs >= 2) & (canvas.xs <= 15)
    canvas.paint(lever, RAMPS["iron"][1], normal=FACADE_NORMAL, height=standing(canvas, foot))
    dot(canvas, 2, 6, RAMPS["iron"][2])
    finish(canvas, foot)
    outline(canvas, canvas.rgba[..., 3] > 0)


PIECES = [
    Piece("stall_fish", 2, 2, 0, 1.94, False,
          lambda canvas: stall(canvas, (RAMPS["shutter_blue"], RAMPS["whitewash"]), fish_goods)),
    Piece("stall_grocery", 2, 2, 0, 1.94, False,
          lambda canvas: stall(canvas, (RAMPS["shutter_green"], RAMPS["whitewash"]), grocery_goods)),
    Piece("stall_baskets", 2, 2, 0, 1.94, False,
          lambda canvas: stall(canvas, (RAMPS["shutter_red"], RAMPS["sand"]), basket_goods)),
    Piece("street_lamp", 1, 3, 0, 2.94, False, street_lamp, lamp=STREET_LAMP_HEAD),
    Piece("fish_crates", 1, 1, 0, 0.94, False, fish_crates),
    Piece("barrels", 1, 1.25, 0, 1.19, False, barrels),
    Piece("bench", 2, 1, 0, 0.94, False, bench),
    Piece("hand_pump", 1, 1.75, 0, 1.69, False, hand_pump),
]
