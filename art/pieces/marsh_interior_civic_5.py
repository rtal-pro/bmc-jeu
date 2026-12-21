"""Les meubles des lieux publics du marais (lot 6, D31), suite : l'estaminet, le café flamand (la salle en bas, les
chambres à louer en haut). Les outils communs sont dans pieces/marsh_interior_civic.py ; mêmes règles.
"""
import numpy as np
from kit.canvas import fbm, noise_2d, outline, shift, to_ramp
from kit.charter import RAMPS
from kit.finish import finish
from kit.furniture import bottle, standing, wood
from kit.house_parts import FACADE_NORMAL, UP, box, dot
from pieces import Piece
from pieces.interior_furniture import foot_of, opaque
from pieces.interior_room import wall_hung
from pieces.marsh_interior_civic import (BRASS, cast_shadow, ellipse, paper, raised_panels, round_normal, rounded, segment, shaded, span,
                                         warm_light, write)


BAR_WOODS = ("work_brown", "wood")        # le chêne noirci de fumée de l'estaminet


def beer_mug(canvas, cx, bottom, foot, tall=11, half=3):
    """Une chope de verre pleine de bière blonde, sa mousse qui déborde, son anse ; le reflet de la vitre."""
    height = standing(canvas, foot)
    body = box(canvas, cx - half, bottom - tall, cx + half, bottom)
    position = span(canvas, cx + 0.5, half + 0.5)
    rise = (bottom - canvas.ys) / tall
    shaded(canvas, body, rounded(position, 0.45, 0.25) + 0.3 * rise, ("oilskin", "buttercup"), round_normal(position), height, 0.3 + 0.4 * rise)
    canvas.paint(body & (canvas.ys == bottom), RAMPS["glass"][4])
    canvas.paint(body & (canvas.xs == cx - 2) & (canvas.ys > bottom - tall + 2) & (canvas.ys < bottom - 1), RAMPS["buttercup"][5])
    bubbles = body & (noise_2d(canvas, 1, 1, cx * 7 + bottom) > 0.88) & (canvas.ys < bottom - 1)
    canvas.paint(bubbles, RAMPS["buttercup"][5])
    handle = (np.abs(np.hypot((canvas.xs + 0.5 - (cx + half + 1)) * 1.2, canvas.ys + 0.5 - (bottom - tall / 2)) - tall / 4.2) < 0.8) & (canvas.xs > cx + half)
    shaded(canvas, handle, 0.75 - 0.3 * (canvas.ys > bottom - tall / 2), ("glass", "chalk_cool"), FACADE_NORMAL, height, 0.6)
    foam = ellipse(canvas, cx + 0.5, bottom - tall, half + 1.2, 2.2) | (body & (canvas.ys < bottom - tall + 3) & (noise_2d(canvas, 1, 1, cx + bottom) > 0.4))
    shaded(canvas, foam, 0.95 - 0.25 * (canvas.xs > cx + 1) - 0.15 * (canvas.ys > bottom - tall), ("whitewash", "linen"), UP, height, 0.4)
    return body | handle | foam


def bar_counter(canvas):
    """Le comptoir de l'estaminet : la façade de chêne noirci à panneaux et sa plaque émaillée « BIERE », la barre de
    pied en laiton, le dessus de zinc ourlé ; le torchon et ses verres retournés, les trois pompes à bière à poignée de
    faïence, les chopes qui moussent, le genièvre en bouteille et en cruche de grès, la caisse enregistreuse de laiton."""
    foot = foot_of(canvas)
    height = standing(canvas, foot)
    front = box(canvas, 0, 47, 127, foot)
    wood(canvas, front, 0.34 - 0.1 * canvas.xs / 127, 3000, FACADE_NORMAL, height, True, BAR_WOODS)
    raised_panels(canvas, 1, 126, 51, foot - 9, 4, 3001, height, BAR_WOODS, 0.38)
    canvas.paint(box(canvas, 0, foot - 3, 127, foot), to_ramp(0.18 - 0.08 * canvas.xs / 127, RAMPS["wood"]))
    plate = ellipse(canvas, 64, 56, 13, 4.6)                                                 # la plaque émaillée
    shaded(canvas, plate, 0.6 - 0.25 * span(canvas, 64, 13) + 0.12 * (canvas.ys < 55), "pack_red", FACADE_NORMAL, height)
    canvas.paint(plate & ~ellipse(canvas, 64, 56, 12, 3.6), RAMPS["buttercup"][4])
    write(canvas, "BIERE", 55, 54, RAMPS["whitewash"][6])
    zinc = box(canvas, 0, 38, 127, 45)
    shaded(canvas, zinc, 0.7 - 0.15 * canvas.xs / 127 - 0.12 * (canvas.ys - 38) / 7 + 0.08 * (fbm(canvas, 8, 3, 3002) - 0.5)
           + 0.1 * (np.abs((canvas.xs - 2 * canvas.ys) % 40 - 20) < 2), ("chalk_cool", "slate"), UP, foot - 38, 0.3)
    canvas.paint(box(canvas, 0, 45, 127, 45), to_ramp(0.95 - 0.2 * canvas.xs / 127, RAMPS["chalk_cool"]))
    canvas.paint(box(canvas, 0, 46, 127, 46), to_ramp(0.55 - 0.2 * canvas.xs / 127, RAMPS["chalk_cool"]))
    canvas.paint(box(canvas, 0, 47, 127, 47), RAMPS["slate"][1])
    for bracket_x in (8, 63, 118):                                                          # la barre de pied
        shaded(canvas, box(canvas, bracket_x, 60, bracket_x + 1, 63), 0.6, BRASS, FACADE_NORMAL, height)
    rail = box(canvas, 2, 63, 125, 65)
    shaded(canvas, rail, 0.95 - 0.35 * (canvas.ys - 63) - 0.15 * canvas.xs / 127, BRASS, FACADE_NORMAL, height)
    things = np.zeros(canvas.xs.shape, bool)
    towel = box(canvas, 2, 38, 17, 43)                                                      # le torchon, les verres retournés
    paper(canvas, towel, 0.85 - 0.15 * (canvas.ys > 41), 3003, foot - 38, UP)
    canvas.paint(towel & ((canvas.xs - 2) % 6 < 1), RAMPS["pack_red"][3])
    for glass_x in (5, 10, 15):
        cup = box(canvas, glass_x - 2, 33, glass_x + 1, 40) & (np.abs(canvas.xs + 0.5 - glass_x) < 1.6 + 0.3 * (canvas.ys - 33) / 7)
        shaded(canvas, cup, 0.75 - 0.35 * span(canvas, glass_x, 2) + 0.1 * (canvas.ys == 40), ("glass", "chalk_cool"), FACADE_NORMAL, height, 0.6)
        dot(canvas, glass_x - 1, 35, RAMPS["whitewash"][6])
        things |= cup
    things |= towel
    tray = box(canvas, 19, 40, 47, 43)                                                      # l'égouttoir et les pompes
    shaded(canvas, tray, 0.55 - 0.25 * span(canvas, 33, 14) - 0.25 * ((canvas.xs % 3) == 0) + 0.15 * (canvas.ys == 40), BRASS, UP, foot - 40, 0.2)
    things |= tray
    for index, (pump_x, band) in enumerate(((23, "pack_red"), (33, "boat_blue"), (43, "shutter_green"))):
        base = box(canvas, pump_x - 3, 33, pump_x + 3, 39)
        shaded(canvas, base, rounded(span(canvas, pump_x + 0.5, 3.5), 0.42, 0.25) + 0.2 * (canvas.ys == 33) - 0.1 * (canvas.ys > 37), BRASS, FACADE_NORMAL, height, 0.25)
        shaft = box(canvas, pump_x - 1, 25, pump_x + 1, 32)
        shaded(canvas, shaft, 0.7 - 0.4 * (canvas.xs - pump_x + 1) / 2, BRASS, FACADE_NORMAL, height, 0.25)
        lean = index - 1
        grip = (np.abs(canvas.xs + 0.5 - (pump_x + 0.5 + lean * (23 - canvas.ys) / 16)) < 2.1) & (canvas.ys >= 7 + abs(lean)) & (canvas.ys <= 22)
        grip |= ellipse(canvas, pump_x + 0.5 + lean * 0.9, 8 + abs(lean), 2.1, 1.8)
        position = np.clip((canvas.xs + 0.5 - (pump_x + 0.5 + lean * (23 - canvas.ys) / 16)) / 2.1, -1, 1)
        shaded(canvas, grip, rounded(position, 0.75, 0.3), ("whitewash", "chalk_cool"), round_normal(position), height, 0.3)
        canvas.paint(grip & ((canvas.ys == 12) | (canvas.ys == 18)), to_ramp(0.65 - 0.3 * position, RAMPS[band]))
        ferrule = box(canvas, pump_x - 2, 23, pump_x + 2, 24)
        shaded(canvas, ferrule, 0.9 - 0.45 * span(canvas, pump_x + 0.5, 2.5), BRASS, FACADE_NORMAL, height)
        spout = segment(canvas, pump_x + 3, 36, pump_x + 5, 39, 0.7)[0]
        shaded(canvas, spout, 0.6, BRASS, FACADE_NORMAL, height)
        things |= base | shaft | grip | ferrule | spout
    for mug_x, bottom in ((55, 43), (65, 41), (75, 43)):                                    # les chopes qui moussent
        things |= beer_mug(canvas, mug_x, bottom, foot)
    for bottle_x, bottom, tall, ramp, label in ((86, 42, 19, "glass", "whitewash"), (92, 41, 17, "work_brown", "buttercup")):
        things |= bottle(canvas, bottle_x, bottom, tall, ramp, foot)
        canvas.paint(box(canvas, bottle_x - 2, bottom - 7, bottle_x + 1, bottom - 4), to_ramp(0.8 - 0.3 * (canvas.xs > bottle_x), RAMPS[label]))
        canvas.paint(box(canvas, bottle_x - 2, bottom - 6, bottle_x + 1, bottom - 6), RAMPS["pack_red"][2])
    jug = (box(canvas, 96, 30, 103, 42) & ~ellipse(canvas, 96, 30, 1.6, 1.6) & ~ellipse(canvas, 104, 30, 1.6, 1.6)) | box(canvas, 98, 26, 101, 29)   # la cruche
    position = span(canvas, 99.5, 4.2)
    shaded(canvas, jug, rounded(position, 0.6, 0.3) - 0.35 * (canvas.ys < 33), ("sand", "work_brown"), round_normal(position), height, np.clip((36 - canvas.ys) / 4, 0, 1))
    canvas.paint(np.abs(np.hypot(canvas.xs + 0.5 - 104, canvas.ys + 0.5 - 33) - 2) < 0.6, RAMPS["work_brown"][2])
    canvas.paint(jug & (np.hypot(canvas.xs + 0.5 - 99.5, canvas.ys + 0.5 - 37) < 1.6), RAMPS["shutter_blue"][2])
    things |= jug
    register = box(canvas, 106, 15, 125, 33) & (np.abs(canvas.xs + 0.5 - 115.5) < 9.5 - 2.2 * np.clip((19 - canvas.ys) / 4, 0, 1))
    wood(canvas, register, 0.5 - 0.25 * span(canvas, 115.5, 9.5) + 0.2 * (canvas.ys == 15), 3006, FACADE_NORMAL, height, True, ("pack_red", "wood"), 0.5)
    plaque = box(canvas, 109, 19, 122, 31)                                                  # la plaque de laiton repoussé
    scroll = np.sin((canvas.xs - 109) * 1.1) * np.sin((canvas.ys - 19) * 1.1) > 0.35
    shaded(canvas, plaque, 0.45 - 0.25 * span(canvas, 115.5, 6.5) + 0.25 * scroll + 0.2 * ((canvas.xs == 109) | (canvas.ys == 19)) - 0.2 * ((canvas.xs == 122) | (canvas.ys == 31)),
           BRASS, FACADE_NORMAL, height, 0.15)
    bank = box(canvas, 105, 33, 126, 39)                                                    # le clavier en pente
    shaded(canvas, bank, 0.3 + 0.1 * (canvas.ys - 33) / 6 - 0.1 * span(canvas, 115.5, 10), ("tar", "slate"), np.array([0.0, 0.6, 0.8]), foot - 33, 0.4)
    keys = bank & ((canvas.xs - 107 - (canvas.ys - 34) // 2) % 3 == 0) & ((canvas.ys - 34) % 2 == 0) & (canvas.ys < 39)
    canvas.paint(keys, to_ramp(0.95 - 0.25 * span(canvas, 115.5, 10), RAMPS["whitewash"]))
    canvas.paint(shift(keys, 0, 1) & bank, RAMPS["pack_red"][1])
    drawer = box(canvas, 105, 39, 126, 41)
    wood(canvas, drawer, 0.55, 3005, FACADE_NORMAL, height, True, BAR_WOODS)
    window = box(canvas, 109, 7, 122, 14)
    shaded(canvas, window, 0.6 - 0.3 * span(canvas, 115.5, 6.5) + 0.2 * (canvas.ys == 7), BRASS, FACADE_NORMAL, height, 0.2)
    paper(canvas, box(canvas, 111, 8, 120, 13), 0.95, 3004, height, FACADE_NORMAL)
    write(canvas, "25", 113, 8, RAMPS["pack_red"][2])
    crank = segment(canvas, 126, 24, 126, 30, 0.7)[0] | box(canvas, 125, 30, 127, 31)
    shaded(canvas, crank, 0.5, ("iron", "slate"), FACADE_NORMAL, height, 0.5)
    things |= register | window | bank | drawer
    cast_shadow(canvas, things, zinc)
    finish(canvas, foot)
    outline(canvas, opaque(canvas))


def shelf_bottle(canvas, kind, x, bottom, foot):
    """Une bouteille de l'étagère : genièvre carré à étiquette, cruche de grès, bière brune à bouchon mécanique,
    vin vert, liqueur rouge, ou un petit verre tulipe retourné ; rend son masque."""
    height = standing(canvas, foot)
    if kind == "crock":
        jug = (box(canvas, x - 2, bottom - 9, x + 3, bottom) & ~ellipse(canvas, x - 2, bottom - 9, 1.2, 1.2) & ~ellipse(canvas, x + 4, bottom - 9, 1.2, 1.2))
        jug |= box(canvas, x, bottom - 12, x + 1, bottom - 10)
        position = span(canvas, x + 0.5, 3)
        shaded(canvas, jug, rounded(position, 0.62, 0.3) - 0.3 * (canvas.ys < bottom - 7), ("sand", "work_brown"), round_normal(position), height,
               np.clip((bottom - 7 - canvas.ys) / 2, 0, 1))
        canvas.paint(jug & (canvas.ys == bottom - 4) & (np.abs(canvas.xs + 0.5 - (x + 0.5)) < 1.5), RAMPS["shutter_blue"][2])
        canvas.paint(np.abs(np.hypot(canvas.xs + 0.5 - (x + 4), canvas.ys + 0.5 - (bottom - 7)) - 1.6) < 0.55, RAMPS["work_brown"][2])
        return jug
    if kind == "tulip":
        glass = ellipse(canvas, x + 0.5, bottom - 3, 2, 2.6) & (canvas.ys > bottom - 5) | box(canvas, x, bottom - 7, x, bottom - 5) | box(canvas, x - 1, bottom - 8, x + 1, bottom - 8)
        shaded(canvas, glass, 0.8 - 0.3 * span(canvas, x + 0.5, 2), ("glass", "chalk_cool"), FACADE_NORMAL, height, 0.6)
        return glass
    ramp, tall, label = {"genever": ("chalk_cool", 15, "whitewash"), "beer": ("work_brown", 12, "buttercup"),
                         "green": ("boat_green", 16, "linen"), "liqueur": ("geranium", 11, "buttercup")}[kind]
    mask = bottle(canvas, x, bottom, tall, ramp, foot)
    if kind == "genever":
        body = box(canvas, x - 2, bottom - tall + 5, x + 1, bottom)
        shaded(canvas, body, 0.7 - 0.35 * span(canvas, x, 2), ("glass", "chalk_cool"), FACADE_NORMAL, height, 0.7)
    canvas.paint(box(canvas, x - 2, bottom - 6, x + 1, bottom - 3), to_ramp(0.85 - 0.3 * (canvas.xs > x - 1), RAMPS[label]))
    dot(canvas, x - 1, bottom - 5, RAMPS["pack_red"][3])
    if kind == "beer":
        canvas.paint(box(canvas, x - 1, bottom - tall - 1, x, bottom - tall), RAMPS["whitewash"][5])
        dot(canvas, x + 1, bottom - tall + 1, RAMPS["iron"][2])
    return mask


def bottle_shelf(canvas):
    """L'étagère à bouteilles derrière le comptoir : le fond de miroir où tout se reflète, le fronton chantourné, deux
    rayons de genièvre, de cruches de grès, de bière, de vin et de liqueur, et les petits verres tulipes."""
    bottom = canvas.height_px - 1
    height = standing(canvas, bottom)
    mirror = box(canvas, 3, 5, 60, 34)
    streak = (np.abs((canvas.xs + canvas.ys) % 23 - 6) < 2) | (np.abs((canvas.xs + canvas.ys) % 23 - 10) < 1)
    shaded(canvas, mirror, 0.35 + 0.12 * (canvas.ys < 18) + 0.25 * streak + 0.05 * (fbm(canvas, 6, 6, 3010) - 0.5), ("glazed", "glass"), FACADE_NORMAL, 4, 0.5)
    for side, tone in ((box(canvas, 0, 3, 2, bottom - 2), 0.6), (box(canvas, 61, 3, 63, bottom - 2), 0.32)):
        wood(canvas, side, tone, 3011, FACADE_NORMAL, height, False, BAR_WOODS)
    crest = box(canvas, 0, 0, 63, 5) & (canvas.ys >= 3 - 3 * np.exp(-((canvas.xs + 0.5 - 32) / 9) ** 2))
    wood(canvas, crest, 0.7 - 0.2 * (canvas.ys > 3) - 0.15 * canvas.xs / 63, 3012, FACADE_NORMAL, height, True, BAR_WOODS)
    canvas.paint(crest & ~shift(crest, 1, 0), RAMPS["oak"][4])
    dot(canvas, 32, 1, RAMPS["buttercup"][4])
    rng = np.random.default_rng(3013)
    for shelf_y, kinds in ((19, ("genever", "crock", "beer", "beer", "green", "tulip", "tulip", "genever", "crock", "liqueur", "green")),
                           (35, ("crock", "genever", "liqueur", "green", "beer", "crock", "genever", "tulip", "tulip", "tulip", "beer"))):
        left = 6
        for kind in kinds:
            if left > 58:
                break
            shelf_bottle(canvas, kind, left, shelf_y - 1, bottom)
            left += (5 if kind != "tulip" else 4) + int(rng.integers(0, 2)) + (kind == "crock")
        board = box(canvas, 1, shelf_y, 62, shelf_y + 3)
        wood(canvas, board, 0.78 - 0.4 * (canvas.ys > shelf_y + 1) - 0.12 * canvas.xs / 63, 3014 + shelf_y, UP, bottom - shelf_y, True, BAR_WOODS)
        canvas.paint(box(canvas, 1, shelf_y, 62, shelf_y), RAMPS["oak"][4])
    for bracket_x in (6, 55):
        wood(canvas, box(canvas, bracket_x, 23, bracket_x + 2, 26) & (canvas.ys - 23 <= bracket_x + 2 - canvas.xs + 1), 0.4, 3016, FACADE_NORMAL, height, True, BAR_WOODS)
    finish(canvas, bottom, warmth=0.04, coolness=0.05)
    outline(canvas, opaque(canvas))


def bentwood_chair(canvas, seat_x, seat_y, back_side, seed, foot):
    """Une chaise de bistrot en bois courbé, de trois quarts : l'assise cannée ronde, le dossier en double boucle du
    côté `back_side` (-1 : à l'ouest, 1 : à l'est), les pieds évasés."""
    height = standing(canvas, foot)
    back_x = seat_x + back_side * 5
    loops = (np.abs(np.hypot((canvas.xs + 0.5 - back_x) / 3.2, (canvas.ys + 0.5 - (seat_y - 10)) / 9.5) - 1) < 0.2)
    loops |= (np.abs(np.hypot((canvas.xs + 0.5 - back_x) / 1.8, (canvas.ys + 0.5 - (seat_y - 8)) / 6) - 1) < 0.3)
    loops &= canvas.ys < seat_y
    shaded(canvas, loops, 0.68 - 0.3 * (canvas.xs + 0.5 > back_x) - 0.15 * (canvas.ys > seat_y - 8), ("wood", "oak"), FACADE_NORMAL, height, 0.4)
    for top_x, bottom_x in ((seat_x - 5, seat_x - 7), (seat_x + 5, seat_x + 7), (seat_x - 1, seat_x - 1), (seat_x + 2, seat_x + 3)):
        leg = segment(canvas, top_x, seat_y + 1, bottom_x, foot, 0.65)[0]
        shaded(canvas, leg, 0.55 - 0.25 * (top_x > seat_x), ("wood", "oak"), FACADE_NORMAL, height, 0.4)
    ring = np.abs(np.hypot((canvas.xs + 0.5 - seat_x) / 5.8, (canvas.ys + 0.5 - (seat_y + 8)) / 1.6) - 1) < 0.25
    canvas.paint(ring & (canvas.ys > seat_y + 7), RAMPS["wood"][2])
    seat = ellipse(canvas, seat_x, seat_y, 6.8, 2.8)
    cane = ((canvas.xs + canvas.ys) % 2 == 0) * 0.1
    shaded(canvas, seat, 0.75 - 0.3 * span(canvas, seat_x, 6.8) + cane, ("straw", "sand"), UP, foot - seat_y, 0.3)
    rim = seat & ~ellipse(canvas, seat_x, seat_y - 0.3, 5.8, 2.1)
    shaded(canvas, rim, 0.6 - 0.3 * span(canvas, seat_x, 6.8), ("wood", "oak"), UP, foot - seat_y, 0.4)
    return loops | seat


def pub_table(canvas):
    """La table ronde de l'estaminet : le dessus de marbre veiné, le pied de fonte en trépied, deux chaises de bistrot
    en bois courbé, deux chopes qui moussent sur leurs sous-bocks, un jeu de cartes étalé."""
    foot = foot_of(canvas)
    height = standing(canvas, foot)
    bentwood_chair(canvas, 9, 31, -1, 3020, foot)
    bentwood_chair(canvas, 54, 31, 1, 3021, foot)
    column = box(canvas, 30, 26, 33, 41)
    shaded(canvas, column, rounded(span(canvas, 32, 2), 0.5, 0.3) + 0.15 * ((canvas.ys - 26) % 5 == 0), ("tar", "slate"), FACADE_NORMAL, height, 0.4)
    for top_x, bottom_x in ((30, 22), (33, 42), (31.5, 32)):
        foot_leg = segment(canvas, top_x, 40, bottom_x, foot, 1.1)[0]
        shaded(canvas, foot_leg, 0.55 - 0.25 * (bottom_x > 32), ("tar", "slate"), FACADE_NORMAL, height, 0.4)
    edge = ellipse(canvas, 32, 22, 15.5, 6.5) & (canvas.ys > 21)
    wood(canvas, edge, 0.3 - 0.15 * span(canvas, 32, 15), 3022, FACADE_NORMAL, height, True, BAR_WOODS)
    top = ellipse(canvas, 32, 20, 15.5, 6.2)
    sheen = 0.18 * np.exp(-((canvas.xs + 0.5 - 25) ** 2 / 40 + (canvas.ys + 0.5 - 17) ** 2 / 6))
    wood(canvas, top, 0.58 - 0.18 * span(canvas, 32, 15) - 0.1 * (canvas.ys > 22) + sheen, 3023, UP, foot - 20, True, BAR_WOODS)
    canvas.paint(top & ~ellipse(canvas, 32, 20.4, 14.5, 5.4) & (canvas.ys < 20), RAMPS["oak"][4])
    things = np.zeros(canvas.xs.shape, bool)
    for index, card_x in enumerate((27, 30, 33, 36)):                                       # le jeu de cartes étalé
        lift = (0, 1, 0, 2)[index]
        card = box(canvas, card_x, 16 + lift, card_x + 4, 22 + lift)
        paper(canvas, card, 0.97 - 0.12 * (canvas.xs > card_x + 2), 3024 + index, foot - 16)
        suit = RAMPS[("pack_red", "tar", "pack_red", "tar")[index]][2]
        dot(canvas, card_x + 1, 17 + lift, suit)
        dot(canvas, card_x + 3, 21 + lift, suit)
        canvas.paint(box(canvas, card_x + 2, 18 + lift, card_x + 2, 20 + lift), suit)
        things |= card
    for mug_x, bottom in ((22, 21), (45, 22)):
        canvas.paint(ellipse(canvas, mug_x + 0.5, bottom + 0.5, 3.6, 1.4), RAMPS["pack_red"][2])
        things |= beer_mug(canvas, mug_x, bottom, foot, 8, 2)
    cast_shadow(canvas, things, top)
    finish(canvas, foot)
    outline(canvas, opaque(canvas))


def barrel_head(canvas, cx, cy, radius, seed, foot, tap=False, chalk=""):
    """Un tonneau couché vu par son fond : les douves bombées autour, les cercles de fer, le fond de planches en
    retrait, et parfois sa cannelle de laiton et un compte à la craie."""
    height = standing(canvas, foot)
    distance = np.hypot(canvas.xs + 0.5 - cx, canvas.ys + 0.5 - cy)
    belly = distance < radius
    lit = -((canvas.xs + 0.5 - cx) + (canvas.ys + 0.5 - cy)) / (2 * radius)
    angle = np.arctan2(canvas.ys + 0.5 - cy, canvas.xs + 0.5 - cx)
    staves = 0.1 * ((np.floor(angle * 14 / np.pi) % 2) == 0)
    normal = np.stack([(canvas.xs - cx) / radius, (canvas.ys - cy) / radius + 0.6, np.full(canvas.xs.shape, 0.7)], -1)
    wood(canvas, belly, 0.5 + 0.3 * lit + staves, seed, normal, height, False, ("oak", "wood"), 0.3)
    hoop = belly & (distance > radius - 2.2) & (distance < radius - 0.8)
    shaded(canvas, hoop, 0.5 + 0.4 * lit, ("iron", "slate"), normal, height, 0.5)
    head = distance < radius - 3.4
    boards = ((canvas.xs + 0.5 - cx + radius) // 4) % 3
    wood(canvas, head, 0.45 - 0.2 * lit + 0.06 * boards - 0.2 * ((distance > radius - 5) & (lit > 0)), seed + 1, FACADE_NORMAL, height, False, ("oak", "wood"), 0.5)
    canvas.paint(head & ((canvas.xs + 0.5 - cx + radius) % 4 < 0.6), RAMPS["wood"][1])
    if chalk:
        write(canvas, chalk, int(cx - 3), int(cy - radius / 2), RAMPS["whitewash"][5])
    if tap:
        spigot = box(canvas, int(cx) - 1, int(cy) + 2, int(cx) + 1, int(cy) + 5) | box(canvas, int(cx), int(cy) + 6, int(cx), int(cy) + 7)
        shaded(canvas, spigot, 0.9 - 0.45 * span(canvas, cx, 1.5), BRASS, FACADE_NORMAL, height)
        canvas.paint(box(canvas, int(cx) - 3, int(cy) + 1, int(cx) + 3, int(cy) + 1), RAMPS["oilskin"][3])
    else:
        canvas.paint(ellipse(canvas, cx + 0.5, cy + 3, 1.2, 1.2), RAMPS["wood"][0])
    return belly


def beer_barrels(canvas):
    """Les tonneaux de bière couchés sur leur chantier : deux poutres calées, deux fûts côte à côte, un troisième
    par-dessus ; la cannelle de laiton du fût en perce, les comptes à la craie."""
    foot = foot_of(canvas)
    height = standing(canvas, foot)
    for beam_x in (4, 38):
        beam = box(canvas, beam_x, 46, beam_x + 21, foot)
        wood(canvas, beam, 0.5 - 0.2 * (canvas.ys > 48) - 0.12 * (beam_x > 30), 3030 + beam_x, FACADE_NORMAL, height, True, ("oak", "wood"))
        canvas.paint(box(canvas, beam_x, 46, beam_x + 21, 46), RAMPS["oak"][4])
    barrel_head(canvas, 32, 16, 12, 3031, foot, chalk="XII")
    barrel_head(canvas, 16, 35, 13.5, 3032, foot, tap=True)
    barrel_head(canvas, 47.5, 35, 13.5, 3033, foot, chalk="15")
    for wedge_x in (5, 27, 35, 58):
        wedge = box(canvas, wedge_x - 2, 44, wedge_x + 2, 47) & (canvas.ys >= 44 + np.abs(canvas.xs + 0.5 - wedge_x) * 0.8)
        wood(canvas, wedge, 0.7, 3034 + wedge_x, UP, height, True, ("oak", "straw"))
    finish(canvas, foot)
    outline(canvas, opaque(canvas))


def dart_board(canvas):
    """La cible du jeu de fléchettes dans son armoire ouverte : les portes à ardoise où l'on compte les points à la
    craie, la cible noire et crème à anneaux rouges et verts, trois fléchettes plantées."""
    bottom = canvas.height_px - 1
    height = standing(canvas, bottom)
    back = box(canvas, 5, 1, 26, 30)
    wood(canvas, back, 0.35 - 0.1 * canvas.xs / 31, 3040, FACADE_NORMAL, 3, False, BAR_WOODS)
    for left, right, tone in ((0, 4, 0.62), (27, 31, 0.36)):                                 # les portes ouvertes
        door = box(canvas, left, 2, right, 29)
        wood(canvas, door, tone, 3041 + left, FACADE_NORMAL, 4, False, BAR_WOODS)
        slate = box(canvas, left + 1, 4, right - 1, 27)
        shaded(canvas, slate, 0.25 + 0.1 * (fbm(canvas, 4, 4, 3042) - 0.5) + 0.08 * (tone > 0.5), ("rush", "boat_green"), FACADE_NORMAL, 4, 0.3)
        tally = slate & ((canvas.ys - 5) % 5 < 3) & ((canvas.xs - left) % 2 == 0) & (noise_2d(canvas, 1, 5, left + 1) > 0.25)
        canvas.paint(tally, RAMPS["chalk"][5 if tone > 0.5 else 4])
    cx, cy = 15.5, 15.5
    distance = np.hypot(canvas.xs + 0.5 - cx, canvas.ys + 0.5 - cy)
    angle = np.arctan2(canvas.ys + 0.5 - cy, canvas.xs + 0.5 - cx) + np.pi / 16
    sector = (np.floor(angle / (np.pi / 8)) % 2).astype(int)
    lit = 0.12 * -((canvas.xs + 0.5 - cx) + (canvas.ys + 0.5 - cy)) / 11
    board = distance < 11.5
    shaded(canvas, board, 0.3 + lit, ("tar", "slate"), FACADE_NORMAL, 5, 0.4)
    singles = (distance < 9.6) & ~((distance > 5.4) & (distance < 6.8))
    canvas.paint(singles & (sector == 0), to_ramp(0.3 + lit, RAMPS["tar"]))
    canvas.paint(singles & (sector == 1), to_ramp(0.82 + lit, RAMPS["linen"]))
    for low, high in ((5.4, 6.8), (8.4, 9.9)):
        ring = (distance >= low) & (distance < high)
        canvas.paint(ring & (sector == 0), to_ramp(0.6 + lit, RAMPS["pack_red"]))
        canvas.paint(ring & (sector == 1), to_ramp(0.6 + lit, RAMPS["shutter_green"]))
    canvas.paint(distance < 2.2, RAMPS["shutter_green"][3])
    canvas.paint(distance < 1.1, RAMPS["pack_red"][4])
    canvas.paint(board & (np.abs(distance - 10.6) < 0.4), to_ramp(0.75 + 2 * lit, RAMPS["chalk_cool"]))
    for tip_x, tip_y, flight in ((15, 12, "buttercup"), (19, 17, "pack_red"), (11, 18, "boat_blue")):
        barrel = segment(canvas, tip_x, tip_y, tip_x + 1.6, tip_y + 2, 0.55)[0]
        shaded(canvas, barrel, 0.55 - 0.2 * (canvas.ys > tip_y), ("slate", "chalk_cool"), FACADE_NORMAL, 8, 0.5)
        fin = segment(canvas, tip_x + 1.8, tip_y + 2.2, tip_x + 3.2, tip_y + 3.8, 0.9)[0] & ~barrel
        shaded(canvas, fin, 0.75 - 0.3 * (canvas.ys > tip_y + 3), flight, FACADE_NORMAL, 8)
    finish(canvas, bottom, warmth=0.04, coolness=0.05)
    outline(canvas, opaque(canvas))


def estaminet_stove(canvas):
    """Le poêle de Louvain de l'estaminet : fonte noire à côtes, bandeaux nickelés, la porte à mica où rougeoie le
    feu, la plaque de cuisson, et dessus la cafetière émaillée bleue mouchetée qui fume ; le tuyau monte au plafond."""
    foot = foot_of(canvas)
    height = standing(canvas, foot)
    iron = ("tar", "glazed")
    pipe = box(canvas, 13, 0, 17, 22)
    shaded(canvas, pipe, rounded(span(canvas, 15.5, 2.5), 0.45, 0.3) + 0.15 * (canvas.ys % 9 == 0), iron, round_normal(span(canvas, 15.5, 2.5)), height, 0.5)
    canvas.paint(box(canvas, 18, 6, 19, 6), RAMPS["chalk_cool"][4])
    for top_x, bottom_x in ((10, 7), (21, 24)):
        leg = segment(canvas, top_x, 53, bottom_x, foot - 1, 1.4)[0]
        shaded(canvas, leg, 0.45 - 0.2 * (top_x > 15), iron, FACADE_NORMAL, height, 0.4)
        canvas.paint(box(canvas, bottom_x - 1, foot - 1, bottom_x + 1, foot), RAMPS["chalk_cool"][3 + (top_x < 15)])
    ash = box(canvas, 7, 47, 24, 55)
    shaded(canvas, ash, 0.42 - 0.25 * span(canvas, 15.5, 8) + 0.1 * (canvas.ys == 47), iron, FACADE_NORMAL, height, 0.4)
    dot(canvas, 15, 50, RAMPS["chalk_cool"][5])
    rise = (canvas.ys - 26) / 21
    half = 7.5 + 1.8 * np.sin(np.pi * np.clip(rise, 0, 1))
    body = (np.abs(canvas.xs + 0.5 - 15.5) < half) & (canvas.ys >= 26) & (canvas.ys <= 46)
    position = np.clip((canvas.xs + 0.5 - 15.5) / half, -1, 1)
    ribs = 0.12 * ((canvas.xs + 1) % 3 == 0)
    shaded(canvas, body, rounded(position, 0.42, 0.28) - ribs, iron, round_normal(position), height, 0.45)
    for band_y in (26, 46):
        band = body & (np.abs(canvas.ys - band_y) < 1.5)
        shaded(canvas, band, rounded(position, 0.75, 0.3), ("chalk_cool", "whitewash"), round_normal(position), height, 0.3)
    door = box(canvas, 11, 31, 20, 43) & ~ellipse(canvas, 10.5, 30.5, 2.2, 2.2) & ~ellipse(canvas, 21.5, 30.5, 2.2, 2.2)
    shaded(canvas, door, 0.75 - 0.35 * span(canvas, 15.5, 5), ("chalk_cool", "slate"), FACADE_NORMAL, height, 0.4)
    panes = box(canvas, 13, 33, 18, 41) & ~ellipse(canvas, 12.5, 32.5, 1.6, 1.6) & ~ellipse(canvas, 19.5, 32.5, 1.6, 1.6)
    fire = 0.75 - 0.55 * (canvas.ys - 32) / 9 + 0.3 * (noise_2d(canvas, 1, 2, 3050) - 0.5)
    canvas.paint(panes, to_ramp(fire, RAMPS["lamp"]))
    canvas.paint(panes & (canvas.ys >= 39) & (noise_2d(canvas, 1, 1, 3052) > 0.55), RAMPS["shutter_red"][2])
    canvas.paint(box(canvas, 20, 37, 21, 38), RAMPS["chalk_cool"][5])
    canvas.paint(panes & (canvas.xs == 13) & (canvas.ys < 37), RAMPS["lamp"][4])
    plate = ellipse(canvas, 15.5, 24.5, 10, 3)
    shaded(canvas, plate, 0.5 - 0.3 * span(canvas, 15.5, 10) + 0.18 * (np.abs(np.hypot((canvas.xs + 0.5 - 15.5) / 3, canvas.ys + 0.5 - 24.5) - 1.4) < 0.4), iron, UP, foot - 24)
    canvas.paint(plate & ~ellipse(canvas, 15.5, 24.2, 9, 2.2) & (canvas.ys > 24), RAMPS["chalk_cool"][4])
    shaded(canvas, pipe & (canvas.ys > 18), 0.35, iron, FACADE_NORMAL, height, 0.5)
    pot_x = 9.5                                                                             # la cafetière émaillée
    pot_rise = np.clip((23 - canvas.ys) / 12, 0, 1)
    pot = (np.abs(canvas.xs + 0.5 - pot_x) < 4.6 - 1.6 * pot_rise) & (canvas.ys >= 11) & (canvas.ys <= 23)
    position = np.clip((canvas.xs + 0.5 - pot_x) / (4.6 - 1.6 * pot_rise), -1, 1)
    speckle = noise_2d(canvas, 1, 1, 3051) > 0.82
    shaded(canvas, pot, rounded(position, 0.6, 0.3) + 0.25 * speckle, ("boat_blue", "whitewash"), round_normal(position), height, 0.1 + 0.5 * speckle)
    canvas.paint(pot & ((canvas.ys == 23) | (canvas.ys == 11)), RAMPS["navy_wool"][2])
    lid = ellipse(canvas, pot_x, 10, 3.2, 1.4) | box(canvas, int(pot_x) - 1, 7, int(pot_x), 8)
    shaded(canvas, lid, 0.7 - 0.35 * span(canvas, pot_x, 3), ("boat_blue", "navy_wool"), UP, height, 0.3)
    canvas.paint(box(canvas, int(pot_x) - 1, 7, int(pot_x), 7), RAMPS["tar"][2])
    spout = segment(canvas, pot_x + 3.5, 20, pot_x + 7.5, 13, 0.8)[0]
    shaded(canvas, spout, 0.55 - 0.2 * (canvas.ys > 17), ("boat_blue", "navy_wool"), FACADE_NORMAL, height, 0.3)
    handle = (np.abs(np.hypot((canvas.xs + 0.5 - (pot_x - 4.5)) * 1.3, canvas.ys + 0.5 - 16) - 3.2) < 0.75) & (canvas.xs < pot_x - 4)
    shaded(canvas, handle, 0.55, ("boat_blue", "navy_wool"), FACADE_NORMAL, height, 0.3)
    warm_light(canvas, 15.5, 38, 13, 0.35)
    finish(canvas, foot)
    steam = np.zeros(canvas.xs.shape, bool)
    for puff_x, puff_y in ((18, 10), (20, 7), (19, 4)):
        steam |= ellipse(canvas, puff_x, puff_y, 1.4, 1.1)
    canvas.paint(steam, to_ramp(0.9 - 0.2 * (canvas.ys > 7), RAMPS["chalk_cool"]))
    outline(canvas, opaque(canvas) & ~steam & ~panes)


PIECES = [
    Piece("bar_counter", 4, 2.25, 0, 2.19, False, bar_counter),
    wall_hung("bottle_shelf", 2, 1.25, 0.7, bottle_shelf),
    Piece("pub_table", 2, 1.5, 0, 1.44, False, pub_table),
    Piece("beer_barrels", 2, 1.75, 0, 1.69, False, beer_barrels),
    wall_hung("dart_board", 1, 1, 0.55, dart_board),
    Piece("estaminet_stove", 1, 2, 0, 1.94, False, estaminet_stove, lamp=(0.5, -0.75)),
]
