"""Les meubles de l'atelier des récupérateurs et du refuge des bestioles (lot 4, D15) : l'établi, le tas de
ferraille, l'enclume ; les paniers des bestioles, le baquet d'eau de mer, la botte de paille, l'armoire à remèdes.
Mêmes règles que pieces/interior_furniture.py : emprise en bas de l'image, jamais en miroir.
"""
import numpy as np
from kit.canvas import fbm, noise_2d, outline, to_ramp, to_ramps
from kit.charter import RAMPS
from kit.finish import finish
from kit.furniture import bottle, jar, legs, standing, tin, wood
from kit.house_parts import FACADE_NORMAL, UP, box, dot
from pieces import Piece
from pieces.interior_furniture import foot_of, opaque


# ---------------------------------------------------------------- l'atelier des récupérateurs


def workbench(canvas):
    """L'établi : un plateau épais taché d'huile, un étau, des copeaux, une boîte de boulons, un rabot ; dessous,
    une caisse de pièces."""
    foot = foot_of(canvas)
    top = box(canvas, 1, 22, 94, 31)
    wood(canvas, top, 0.68 - 0.12 * (canvas.xs / 94), 700, UP, foot - 22)
    oil = top & (fbm(canvas, 6, 3, 701) > 0.62)
    canvas.paint(oil, to_ramp(0.35 + 0.1 * noise_2d(canvas, 1, 1, 702), RAMPS["oak"]))
    edge = box(canvas, 1, 32, 94, 37)
    wood(canvas, edge, 0.42, 703, FACADE_NORMAL, standing(canvas, foot))
    legs(canvas, (4, 87), 38, foot, 704, 5)
    stretcher = box(canvas, 9, foot - 10, 86, foot - 8)
    wood(canvas, stretcher, 0.38, 705, FACADE_NORMAL, standing(canvas, foot))
    crate = box(canvas, 34, 42, 60, foot)
    wood(canvas, crate, 0.48 - 0.12 * ((canvas.ys - 42) % 7 == 0), 706, FACADE_NORMAL, standing(canvas, foot))
    canvas.paint(box(canvas, 36, 40, 58, 42) & (noise_2d(canvas, 1, 1, 707) > 0.3), to_ramp(0.6 + 0.3 * noise_2d(canvas, 1, 1, 708), RAMPS["slate"]))
    vise_body = box(canvas, 8, 14, 20, 23)
    canvas.paint(vise_body, to_ramp(0.62 - 0.4 * (canvas.xs - 8) / 12, RAMPS["boat_blue"]), normal=FACADE_NORMAL, height=standing(canvas, foot))
    canvas.paint(box(canvas, 6, 12, 22, 14), to_ramp(0.7 - 0.3 * (canvas.xs > 14), RAMPS["iron"]), normal=UP, height=foot - 12)
    canvas.paint(box(canvas, 13, 24, 15, 33), RAMPS["iron"][2])
    canvas.paint(box(canvas, 9, 33, 19, 34), RAMPS["iron"][1])
    shavings = top & (canvas.xs > 64) & (canvas.xs < 84) & (noise_2d(canvas, 1, 1, 709) > 0.55)
    canvas.paint(shavings, to_ramp(0.85 + 0.1 * noise_2d(canvas, 1, 1, 710), RAMPS["straw"]))
    plane = box(canvas, 68, 17, 82, 22)
    wood(canvas, plane, 0.6 - 0.25 * (canvas.ys > 19), 711, FACADE_NORMAL, standing(canvas, foot))
    canvas.paint(box(canvas, 73, 14, 75, 17), RAMPS["shutter_red"][2])
    tin(canvas, 40, 25, 5, 8, "wash_ochre", foot)
    for bolt_x, bolt_y in ((48, 26), (52, 27), (55, 25), (58, 28)):
        dot(canvas, bolt_x, bolt_y, RAMPS["slate"][4])
        dot(canvas, bolt_x + 1, bolt_y, RAMPS["slate"][2])
    finish(canvas, foot)
    outline(canvas, opaque(canvas))


def scrap_pile(canvas):
    """Le tas de ferraille récupérée : une roue dentée, des tuyaux, une chaîne, une hélice de barque, rouille et
    métal nu mêlés."""
    foot = foot_of(canvas)
    heap = (((canvas.xs + 0.5 - 32) / 30) ** 2 + ((canvas.ys + 0.5 - foot) / 26) ** 2 < 1) & (canvas.ys <= foot)
    rust = fbm(canvas, 5, 5, 720)
    canvas.paint(heap, to_ramps(0.25 + 0.4 * rust + 0.2 * (noise_2d(canvas, 1, 1, 721) > 0.7) - 0.2 * (canvas.ys > foot - 4),
                                [RAMPS["iron"], RAMPS["earth_red"], RAMPS["slate"]], np.clip(rust * 1.2, 0, 1), steps=4, substeps=5),
                 normal=np.stack([(canvas.xs - 32) / 30, (canvas.ys - foot) / 26 + 0.8, np.full(canvas.xs.shape, 0.6)], -1), height=standing(canvas, foot))
    radius = np.hypot(canvas.xs + 0.5 - 22, canvas.ys + 0.5 - 20)
    angle = np.arctan2(canvas.ys + 0.5 - 20, canvas.xs + 0.5 - 22)
    gear = (radius < 9 + 2 * (np.cos(angle * 10) > 0)) & (radius > 3)
    canvas.paint(gear, to_ramp(0.7 - 0.35 * (canvas.xs - 13) / 18 - 0.15 * (radius > 9), RAMPS["slate"]), normal=FACADE_NORMAL, height=standing(canvas, foot))
    canvas.paint(gear & (radius > 8.5) & (radius < 9.5), RAMPS["earth_red"][2])
    for pipe_y, left, right in ((30, 30, 60), (37, 36, 63)):
        pipe = box(canvas, left, pipe_y, right, pipe_y + 3)
        canvas.paint(pipe, to_ramp(0.75 - 0.15 * (canvas.ys - pipe_y), RAMPS["verdigris"]), normal=FACADE_NORMAL, height=standing(canvas, foot))
        canvas.paint(box(canvas, right - 1, pipe_y, right, pipe_y + 3), RAMPS["tar"][1])
    links = np.zeros(canvas.rgba.shape[:2], bool)
    for index in range(7):
        centre_x, centre_y = 6 + index * 4, foot - 6 - 2 * np.sin(index)
        links |= (np.abs(np.hypot((canvas.xs + 0.5 - centre_x) * (1 if index % 2 else 0.6), canvas.ys + 0.5 - centre_y) - 1.8) < 0.7)
    canvas.paint(links, to_ramp(0.55, RAMPS["iron"]))
    blade = (((canvas.xs + 0.5 - 48) / 7) ** 2 + ((canvas.ys + 0.5 - 18) / 3) ** 2 < 1) | (((canvas.xs + 0.5 - 52) / 3) ** 2 + ((canvas.ys + 0.5 - 23) / 6) ** 2 < 1)
    canvas.paint(blade, to_ramp(0.8 - 0.3 * (canvas.xs > 49), RAMPS["trefoil"]), normal=FACADE_NORMAL, height=standing(canvas, foot))
    finish(canvas, foot)
    outline(canvas, opaque(canvas))


def anvil(canvas):
    """L'enclume sur sa bille de chêne, un marteau posé contre."""
    foot = foot_of(canvas)
    stump = box(canvas, 7, 22, 24, foot)
    wood(canvas, stump, 0.45 - 0.2 * (canvas.xs - 7) / 17, 730, FACADE_NORMAL, standing(canvas, foot), False)
    ring = (((canvas.xs + 0.5 - 15.5) / 9) ** 2 + ((canvas.ys + 0.5 - 22) / 2.5) ** 2) < 1
    canvas.paint(ring, to_ramp(0.75 - 0.15 * (np.hypot(canvas.xs - 15.5, (canvas.ys - 22) * 3) % 3 < 1), RAMPS["oak"]), normal=UP, height=foot - 22)
    face = box(canvas, 3, 8, 26, 11) | ((canvas.xs >= 26) & (canvas.xs <= 31) & (np.abs(canvas.ys - 9.5) <= 1.5 - 0.3 * (canvas.xs - 26)))
    canvas.paint(face, to_ramp(0.85 - 0.3 * (canvas.xs > 20), RAMPS["slate"]), normal=UP, height=foot - 8)
    body = box(canvas, 5, 12, 24, 15) | box(canvas, 10, 16, 20, 21) | box(canvas, 7, 20, 23, 21)
    canvas.paint(body, to_ramp(0.5 - 0.3 * (canvas.xs - 5) / 19, RAMPS["iron"]), normal=FACADE_NORMAL, height=standing(canvas, foot))
    handle = (np.abs(canvas.xs - (27 - 0.35 * (canvas.ys - 14))) < 1) & (canvas.ys >= 14) & (canvas.ys <= foot)
    wood(canvas, handle, 0.65, 731, FACADE_NORMAL, standing(canvas, foot), False)
    canvas.paint(box(canvas, 25, 12, 30, 15), to_ramp(0.55, RAMPS["iron"]))
    finish(canvas, foot)
    outline(canvas, opaque(canvas))


# ---------------------------------------------------------------- le refuge des bestioles


def creature_basket(canvas):
    """Un panier d'osier tressé où dort une bestiole : une couverture à carreaux, un creux tiède."""
    foot = foot_of(canvas)
    rim = (((canvas.xs + 0.5 - 16) / 14) ** 2 + ((canvas.ys + 0.5 - 13) / 5) ** 2) < 1
    body = box(canvas, 2, 13, 29, foot - 2) & ((np.abs(canvas.xs + 0.5 - 16) < 14 - 0.15 * (canvas.ys - 13)))
    weave = ((canvas.xs // 2 + canvas.ys // 2) % 2) * 0.12
    canvas.paint(body, to_ramps(0.62 - 0.3 * (canvas.xs - 2) / 27 + weave - 0.15 * (canvas.ys > foot - 5), [RAMPS["straw"], RAMPS["oak"]], 0.35, steps=4, substeps=5),
                 normal=FACADE_NORMAL, height=standing(canvas, foot))
    canvas.paint(rim, to_ramp(0.7 - 0.25 * (canvas.xs > 16), RAMPS["straw"]), normal=UP, height=foot - 12)
    inside = (((canvas.xs + 0.5 - 16) / 11.5) ** 2 + ((canvas.ys + 0.5 - 13) / 3.6) ** 2) < 1
    check = ((canvas.xs // 3 + canvas.ys // 2) % 2) == 0
    canvas.paint(inside, to_ramps(0.6 + 0.1 * check - 0.2 * (canvas.ys < 12), [RAMPS["shutter_blue"], RAMPS["whitewash"]], 0.2 + 0.5 * check, steps=4, substeps=4),
                 normal=UP, height=foot - 14)
    blanket = box(canvas, 20, 13, 26, 22) & (canvas.xs - 20 < (canvas.ys - 11) * 0.8)
    canvas.paint(blanket, to_ramp(0.55 + 0.15 * check, RAMPS["shutter_blue"]), normal=FACADE_NORMAL, height=standing(canvas, foot))
    finish(canvas, foot)
    outline(canvas, opaque(canvas))


def water_tub(canvas):
    """Le baquet d'eau de mer où les bestioles se baignent : douves cerclées, l'eau verte et ses reflets, un
    seau et un filet à crevettes."""
    foot = foot_of(canvas)
    across = np.clip((canvas.xs + 0.5 - 30) / 27, -1, 1)
    staves = box(canvas, 3, 16, 57, foot) & (np.abs(canvas.xs + 0.5 - 30) < 27 - 0.12 * (canvas.ys - 16))
    wood(canvas, staves, 0.58 - 0.3 * (across + 1) / 2 - 0.1 * ((canvas.xs % 5) == 0), 740, FACADE_NORMAL, standing(canvas, foot), False)
    for hoop_y in (21, foot - 5):
        canvas.paint(staves & (np.abs(canvas.ys - hoop_y) < 1), to_ramp(0.6 - 0.35 * (across + 1) / 2, RAMPS["iron"]))
    rim = (((canvas.xs + 0.5 - 30) / 27) ** 2 + ((canvas.ys + 0.5 - 15) / 6) ** 2) < 1
    water = (((canvas.xs + 0.5 - 30) / 24) ** 2 + ((canvas.ys + 0.5 - 15) / 4.6) ** 2) < 1
    canvas.paint(rim, to_ramp(0.75 - 0.25 * (canvas.xs > 30), RAMPS["oak"]), normal=UP, height=foot - 12)
    canvas.paint(water, to_ramps(0.45 + 0.25 * noise_2d(canvas, 6, 2, 741), [RAMPS["sea"], RAMPS["verdigris"]], 0.4, steps=4, substeps=5), normal=UP, height=foot - 13)
    canvas.paint(water & (np.sin(canvas.xs * 0.7 + canvas.ys * 2.3) > 0.93), RAMPS["glass"][-1])
    pole = (np.abs(canvas.xs - (50 + 0.5 * (canvas.ys - 2))) < 0.8) & (canvas.ys >= 0) & (canvas.ys <= 16)
    wood(canvas, pole, 0.7, 742, FACADE_NORMAL, standing(canvas, foot), False)
    net = (np.hypot(canvas.xs + 0.5 - 50, (canvas.ys + 0.5 - 2) * 1.4) < 5) & (((canvas.xs + canvas.ys) % 2) == 0)
    canvas.paint(net, RAMPS["chalk"][4])
    finish(canvas, foot)
    outline(canvas, opaque(canvas))


def hay_bale(canvas):
    """Une botte de paille liée de deux ficelles, des brins qui s'échappent."""
    foot = foot_of(canvas)
    bale = box(canvas, 2, 10, 29, foot)
    straw = noise_2d(canvas, 1, 4, 750)
    top = bale & (canvas.ys <= 15)
    canvas.paint(bale, to_ramps(0.58 - 0.25 * (canvas.xs - 2) / 27 + 0.2 * (straw - 0.5), [RAMPS["straw"], RAMPS["buttercup"]], 0.3 + 0.3 * straw, steps=4, substeps=5),
                 normal=FACADE_NORMAL, height=standing(canvas, foot))
    canvas.paint(top, to_ramps(0.82 - 0.2 * (canvas.xs > 20) + 0.15 * (straw - 0.5), [RAMPS["straw"], RAMPS["buttercup"]], 0.5, steps=4, substeps=5),
                 normal=UP, height=foot - 10)
    for twine_x in (10, 21):
        canvas.paint(bale & (np.abs(canvas.xs - twine_x) < 0.6), RAMPS["oak"][2])
    strands = (noise_2d(canvas, 1, 1, 751) > 0.85) & (canvas.ys >= 6) & (canvas.ys < 10) & (canvas.xs > 3) & (canvas.xs < 28)
    canvas.paint(strands, RAMPS["straw"][4])
    finish(canvas, foot)
    outline(canvas, opaque(canvas))


def medicine_cabinet(canvas):
    """L'armoire à remèdes du refuge : une porte vitrée sur des flacons et des pots, deux tiroirs étiquetés."""
    foot = foot_of(canvas)
    body = box(canvas, 2, 4, 29, foot)
    wood(canvas, body, 0.5 - 0.2 * (canvas.xs - 2) / 27, 760, FACADE_NORMAL, standing(canvas, foot), False)
    cornice = box(canvas, 1, 1, 30, 5)
    wood(canvas, cornice, 0.75 - 0.08 * (canvas.ys - 1), 761, FACADE_NORMAL, standing(canvas, foot))
    glass = box(canvas, 5, 8, 26, 44)
    canvas.paint(glass, to_ramp(0.22 + 0.06 * (canvas.ys % 12 == 0), RAMPS["cave_dark"]))
    for shelf_y in (19, 31, 43):
        canvas.paint(box(canvas, 5, shelf_y, 26, shelf_y), RAMPS["oak"][3])
    for left, shelf_y, ramp in ((7, 18, "boat_green"), (12, 18, "geranium"), (18, 18, "glazed"), (8, 30, "glazed"), (15, 30, "boat_green"), (21, 30, "berry")):
        bottle(canvas, left + 2, shelf_y, 9, ramp, foot)
    jar(canvas, 10, 42, 3, 8, "whitewash", foot)
    jar(canvas, 19, 42, 3, 7, "fern", foot)
    canvas.paint(glass & (np.abs(canvas.xs - canvas.ys * 0.5 - 2) < 1.2), RAMPS["glass"][-1])        # le reflet de la vitre
    canvas.paint(box(canvas, 4, 7, 27, 7) | box(canvas, 4, 45, 27, 45) | box(canvas, 4, 7, 4, 45) | box(canvas, 27, 7, 27, 45), RAMPS["oak"][4])
    for drawer_y in (48, 57):
        drawer = box(canvas, 5, drawer_y, 26, drawer_y + 7)
        wood(canvas, drawer, 0.6, 762 + drawer_y, FACADE_NORMAL, standing(canvas, foot))
        canvas.paint(box(canvas, 11, drawer_y + 2, 20, drawer_y + 4), RAMPS["whitewash"][-2])
        dot(canvas, 15, drawer_y + 6, RAMPS["trefoil"][1])
    finish(canvas, foot)
    outline(canvas, opaque(canvas))


PIECES = [
    Piece("workbench", 3, 1.75, 0, 1.69, False, workbench),
    Piece("scrap_pile", 2, 1.5, 0, 1.44, False, scrap_pile),
    Piece("anvil", 1, 1, 0, 0.94, False, anvil),
    Piece("creature_basket", 1, 1, 0, 0.94, False, creature_basket),
    Piece("water_tub", 2, 1.25, 0, 1.19, False, water_tub),
    Piece("hay_bale", 1, 1, 0, 0.94, False, hay_bale),
    Piece("medicine_cabinet", 1, 2.25, 0, 2.19, False, medicine_cabinet),
]


# ---------------------------------------------------------------- pour toutes les salles


def oval_rug(canvas):
    """Un tapis ovale de chiffons tressés, en anneaux de couleurs, posé à plat (genre « tapis » : on marche dessus)."""
    centre_x, centre_y = canvas.width_px / 2, canvas.height_px / 2
    distance = np.hypot((canvas.xs + 0.5 - centre_x) / (centre_x - 2), (canvas.ys + 0.5 - centre_y) / (centre_y - 3))
    rug = distance < 1
    ring = (distance * 9).astype(int)
    ramps = [RAMPS[name] for name in ("shutter_red", "wash_ochre", "shutter_blue", "shutter_green", "shutter_red", "chalk_warm", "shutter_blue", "wash_ochre", "shutter_red")]
    braid = 0.1 * (np.sin(np.arctan2(canvas.ys - centre_y, canvas.xs - centre_x) * 40 + ring) > 0)
    light = 0.15 * (1 - distance) - 0.1 * (canvas.ys + 0.5 - centre_y) / centre_y                       # le tapis bombé, éclairé du nord
    canvas.paint(rug, to_ramps(0.52 + braid + light + 0.1 * (noise_2d(canvas, 1, 1, 770) - 0.5), ramps,
                               np.clip(ring, 0, 8) / 8, steps=1, substeps=6), normal=UP, height=1)
    outline(canvas, rug)


def runner_rug(canvas):
    """Un chemin de couloir à rayures, franges aux deux bouts (genre « tapis »)."""
    rug = box(canvas, 4, 2, canvas.width_px - 5, canvas.height_px - 3)
    stripe = ((canvas.ys // 6) % 3).astype(int)
    ramps = [RAMPS["shutter_red"], RAMPS["wash_ochre"], RAMPS["shutter_blue"]]
    across = (canvas.xs - 4) / max(canvas.width_px - 9, 1)
    canvas.paint(rug, to_ramps(0.56 + 0.06 * ((canvas.xs + canvas.ys) % 2) - 0.1 * (np.abs(across - 0.5) > 0.4) + 0.12 * (noise_2d(canvas, 1, 1, 771) - 0.5)
                               - 0.1 * (canvas.ys / canvas.height_px), ramps, stripe / 2, steps=1, substeps=6),
                 normal=UP, height=1)
    fringe = (box(canvas, 5, 0, canvas.width_px - 6, 1) | box(canvas, 5, canvas.height_px - 2, canvas.width_px - 6, canvas.height_px - 1)) & (canvas.xs % 2 == 0)
    canvas.paint(fringe, RAMPS["chalk_warm"][5])
    outline(canvas, rug)


def stool(canvas):
    """Un tabouret de traite à trois pieds."""
    foot = foot_of(canvas)
    seat = (((canvas.xs + 0.5 - 16) / 9) ** 2 + ((canvas.ys + 0.5 - 15) / 3.5) ** 2) < 1
    wood(canvas, seat, 0.78 - 0.25 * (canvas.xs > 18), 780, UP, foot - 15)
    canvas.paint(box(canvas, 7, 15, 25, 17) & ~seat, to_ramp(0.4, RAMPS["oak"]))
    legs(canvas, (8, 15, 22), 18, foot, 781, 2)
    finish(canvas, foot)
    outline(canvas, opaque(canvas))


def crate_stack(canvas):
    """Deux caisses de bois clouées l'une sur l'autre, la plus haute marquée au pochoir."""
    foot = foot_of(canvas)
    for left, top, bottom in ((3, 17, foot), (6, 2, 16)):
        lid = box(canvas, left, top, left + 22, top + 3)
        side = box(canvas, left, top + 4, left + 22, bottom)
        wood(canvas, lid, 0.75, 790 + top, UP, foot - top)
        wood(canvas, side, 0.48 - 0.12 * ((canvas.ys - top) % 5 == 0) - 0.1 * (canvas.xs > left + 15), 791 + top, FACADE_NORMAL, standing(canvas, foot))
        canvas.paint(side & ((canvas.xs == left) | (canvas.xs == left + 22)), RAMPS["oak"][1])
    stencil = box(canvas, 12, 8, 21, 12) & (((canvas.xs - 12) % 3 != 2))
    canvas.paint(stencil, RAMPS["tar"][1])
    finish(canvas, foot)
    outline(canvas, opaque(canvas))


def potted_hydrangea(canvas):
    """Un hortensia bleu en pot de grès : des boules de fleurs sur un feuillage sombre."""
    foot = foot_of(canvas)
    pot = box(canvas, 9, 24, 23, foot) & (np.abs(canvas.xs + 0.5 - 16) < 7.5 - 0.12 * (canvas.ys - 24))
    canvas.paint(pot, to_ramp(0.7 - 0.4 * (canvas.xs - 9) / 14, RAMPS["ochre"]), normal=FACADE_NORMAL, height=standing(canvas, foot))
    canvas.paint(box(canvas, 8, 23, 24, 25), to_ramp(0.85 - 0.3 * (canvas.xs > 16), RAMPS["ochre"]))
    leaves = (((canvas.xs + 0.5 - 16) / 13) ** 2 + ((canvas.ys + 0.5 - 15) / 10) ** 2 < 1) & (noise_2d(canvas, 2, 2, 800) > 0.25)
    canvas.paint(leaves, to_ramp(0.3 + 0.4 * noise_2d(canvas, 1, 1, 801) - 0.2 * (canvas.xs > 18), RAMPS["leaf"]), normal=UP, height=foot - 14)
    rng = np.random.default_rng(802)
    for centre_x, centre_y in ((10, 11), (19, 8), (22, 15), (14, 16), (16, 5)):
        ball = np.hypot(canvas.xs + 0.5 - centre_x, canvas.ys + 0.5 - centre_y) < 4.2 + rng.uniform(-0.5, 0.5)
        florets = (noise_2d(canvas, 1, 1, 803) > 0.3)
        canvas.paint(ball, to_ramps(0.4 + 0.5 * florets - 0.25 * (canvas.xs + 0.5 - centre_x) / 4 - 0.2 * (canvas.ys + 0.5 - centre_y) / 4,
                                    [RAMPS["shutter_blue"], RAMPS["thrift"]], 0.25, steps=4, substeps=5), normal=UP, height=foot - 12)
    finish(canvas, foot)
    outline(canvas, opaque(canvas))


PIECES += [
    Piece("oval_rug", 3, 2, 0, 0, False, oval_rug),
    Piece("runner_rug", 1, 3, 0, 0, False, runner_rug),
    Piece("stool", 1, 1, 0, 0.94, False, stool),
    Piece("crate_stack", 1, 1.5, 0, 1.44, False, crate_stack),
    Piece("potted_hydrangea", 1, 1.25, 0, 1.19, False, potted_hydrangea),
]
