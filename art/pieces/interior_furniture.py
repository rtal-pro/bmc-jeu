"""Les meubles de l'épicerie, de la maison du chef et du vieux phare (lot 4, D15). Chacun est posé comme meuble
sur la carte de sa salle (src/biomes/opal_coast.js) et décrit dans le catalogue src/tilesets/house_interior.js ;
jamais en miroir : la lumière peinte vient du nord-ouest. Son emprise est la rangée du bas de son image (ou les
deux, pour un lit ou un escalier) ; ce qui dépasse au-dessus se dessine devant le mur du fond.
"""
import numpy as np
from kit.canvas import noise_2d, outline, to_ramp, to_ramps
from kit.charter import CELL, RAMPS
from kit.finish import finish
from kit.furniture import block, books, bottle, glow, jar, legs, plate, sack, standing, tin, wood
from kit.house_parts import FACADE_NORMAL, UP, box, dot
from pieces import Piece


def foot_of(canvas):
    """Le pied d'un meuble dans son image : 0,06 case au-dessus du bas (le moteur le pose en y + h - 0,06)."""
    return canvas.height_px - 2


def opaque(canvas):
    return canvas.rgba[..., 3] > 0


# ---------------------------------------------------------------- l'épicerie


def shop_counter(canvas):
    """Le comptoir de l'épicière : façade à panneaux, plateau ciré, une balance de cuivre, deux bocaux de
    bonbons, le registre ouvert et la sonnette."""
    foot = foot_of(canvas)
    block(canvas, 1, 32, 94, foot, 9, 600, panels=4, front=0.42)
    scale_pan = (np.abs(canvas.xs + 0.5 - 18) < 7) & (np.abs(canvas.ys - 24) < 1.5)
    canvas.paint(box(canvas, 17, 24, 18, 33), to_ramp(0.7, RAMPS["trefoil"]), normal=FACADE_NORMAL, height=standing(canvas, foot))
    canvas.paint(box(canvas, 9, 21, 27, 22), to_ramp(0.8 - 0.4 * (canvas.xs > 18), RAMPS["trefoil"]))
    for centre in (11, 25):
        pan = (np.abs(canvas.xs + 0.5 - centre) < 5) & (canvas.ys >= 26) & (canvas.ys <= 28)
        canvas.paint(pan, to_ramp(0.85 - 0.5 * (canvas.xs + 0.5 - centre + 5) / 10, RAMPS["trefoil"]), normal=UP, height=foot - 26)
        canvas.paint((np.abs(canvas.xs + 0.5 - centre) < 0.6) & (canvas.ys > 22) & (canvas.ys < 26), RAMPS["iron"][2])
    goods = jar(canvas, 40, 33, 4, 11, "berry", foot) | jar(canvas, 50, 33, 4, 9, "clover_flower", foot)
    ledger = box(canvas, 60, 30, 79, 35)
    canvas.paint(ledger, to_ramp(0.92 - 0.2 * (canvas.xs > 69), RAMPS["whitewash"]), normal=UP, height=foot - 30)
    canvas.paint(ledger & (canvas.ys % 2 == 0) & (np.abs(canvas.xs - 69.5) > 2), RAMPS["chalk_cool"][3])
    canvas.paint(ledger & (np.abs(canvas.xs - 69.5) < 0.6), RAMPS["oak"][2])
    bell = (np.hypot(canvas.xs + 0.5 - 87, (canvas.ys - 33) * 1.6) < 4) & (canvas.ys <= 33)
    canvas.paint(bell, to_ramp(0.9 - 0.5 * (canvas.xs - 83) / 8, RAMPS["trefoil"]), normal=UP, height=foot - 30)
    finish(canvas, foot)
    outline(canvas, opaque(canvas))


def shop_shelves(seed):
    """La grande étagère de l'épicerie : trois rayons de boîtes, de bocaux, de bouteilles et de paquets, sous
    une corniche ; une variante par graine."""
    def draw(canvas):
        foot = foot_of(canvas)
        rng = np.random.default_rng(seed)
        frame = box(canvas, 1, 6, 62, foot)
        wood(canvas, frame, 0.3, seed, FACADE_NORMAL, standing(canvas, foot), False)                       # le fond, dans l'ombre
        cornice = box(canvas, 0, 2, 63, 7)
        wood(canvas, cornice, 0.75 - 0.08 * (canvas.ys - 2), seed + 1, FACADE_NORMAL, standing(canvas, foot))
        for side in (box(canvas, 1, 6, 4, foot), box(canvas, 59, 6, 62, foot)):
            wood(canvas, side, 0.6 - 0.3 * (canvas.xs > 30), seed + 2, FACADE_NORMAL, standing(canvas, foot), False)
        labels = ("shutter_red", "shutter_blue", "shutter_green", "wash_ochre", "boat_blue")
        for shelf_y in (28, 50, 72):
            wood(canvas, box(canvas, 4, shelf_y, 58, shelf_y + 2), 0.72, seed + shelf_y, UP, foot - shelf_y)
            left = 6
            while left < 54:
                kind = rng.integers(4)
                if kind == 0:
                    tin(canvas, left + 3, shelf_y - 1, 3, int(rng.integers(8, 12)), labels[int(rng.integers(len(labels)))], foot)
                    left += 7
                elif kind == 1:
                    jar(canvas, left + 3, shelf_y - 1, 3, int(rng.integers(9, 14)), ("berry", "buttercup", "fern", "clover_flower")[int(rng.integers(4))], foot)
                    left += 7
                elif kind == 2:
                    bottle(canvas, left + 2, shelf_y - 1, int(rng.integers(12, 17)), ("glazed", "boat_green", "geranium")[int(rng.integers(3))], foot)
                    left += 5
                else:
                    packet = box(canvas, left, shelf_y - int(rng.integers(7, 11)), left + 6, shelf_y - 1)
                    canvas.paint(packet, to_ramp(0.75 - 0.35 * (canvas.xs - left) / 6, RAMPS[labels[int(rng.integers(len(labels)))]]),
                                 normal=FACADE_NORMAL, height=standing(canvas, foot))
                    canvas.paint(packet & (canvas.ys == shelf_y - 4), RAMPS["whitewash"][-2])
                    left += 8
        finish(canvas, foot)
        outline(canvas, opaque(canvas))
    return draw


def grain_sacks(canvas):
    """Deux sacs de grain contre le mur, un troisième couché devant, une pelle de bois plantée dedans."""
    foot = foot_of(canvas)
    sack(canvas, 10, foot - 5, 8, 24, 610)
    sack(canvas, 22, foot - 4, 8, 22, 611)
    lying = (((canvas.xs + 0.5 - 16) / 13) ** 2 + ((canvas.ys + 0.5 - (foot - 5)) / 5.5) ** 2) < 1
    canvas.paint(lying, to_ramps(0.66 - 0.3 * (canvas.ys - foot + 10) / 10 + 0.06 * (((canvas.xs + canvas.ys) % 2) - 0.5),
                                  [RAMPS["straw"], RAMPS["sand"]], 0.5, steps=4, substeps=5), normal=FACADE_NORMAL, height=standing(canvas, foot))
    scoop = box(canvas, 21, 3, 22, 14) | box(canvas, 19, 14, 24, 17)
    wood(canvas, scoop, 0.7, 612, FACADE_NORMAL, standing(canvas, foot), False)
    grain = box(canvas, 4, 8, 26, 11) & (noise_2d(canvas, 1, 1, 613) > 0.45) & ~scoop
    canvas.paint(grain, to_ramp(0.8 + 0.15 * noise_2d(canvas, 1, 1, 614), RAMPS["buttercup"]))
    finish(canvas, foot)
    outline(canvas, opaque(canvas))


# ---------------------------------------------------------------- la maison du chef


def fireplace(canvas):
    """La cheminée flamande : jambages de brique, manteau de chêne, le feu dans l'âtre, la crémaillère et sa
    marmite, deux chandeliers et une pendule sur la tablette."""
    foot = foot_of(canvas)
    hood = box(canvas, 6, 4, 57, 26)                                                       # la hotte blanchie
    canvas.paint(hood, to_ramps(0.72 - 0.15 * (canvas.xs > 32) + 0.06 * (noise_2d(canvas, 4, 4, 620) - 0.5), [RAMPS["whitewash"], RAMPS["chalk_warm"]], 0.4, steps=4, substeps=4),
                 normal=FACADE_NORMAL, height=standing(canvas, foot))
    soot = hood & (canvas.ys > 16) & (np.abs(canvas.xs - 32) < 14) & (noise_2d(canvas, 2, 3, 621) > 0.4)
    canvas.paint(soot, to_ramp(0.35 + 0.15 * noise_2d(canvas, 1, 1, 622), RAMPS["slate"]))
    mantel = box(canvas, 2, 27, 61, 32)
    wood(canvas, mantel, 0.62 - 0.25 * (canvas.ys - 27) / 5, 623, UP, foot - 27)
    jambs = box(canvas, 4, 33, 15, foot) | box(canvas, 48, 33, 59, foot)
    course = (canvas.ys // 4).astype(int)
    mortar = (canvas.ys % 4 == 3) | ((canvas.xs + 4 * (course % 2)) % 8 == 7)
    canvas.paint(jambs, to_ramp(0.5 - 0.15 * (canvas.xs > 32) - 0.25 * mortar + 0.08 * (noise_2d(canvas, 1, 1, 624) - 0.5), RAMPS["brick"]),
                 normal=FACADE_NORMAL, height=standing(canvas, foot))
    hearth = box(canvas, 16, 33, 47, foot)
    depth = np.clip((canvas.ys - 33) / (foot - 33), 0, 1)
    canvas.paint(hearth, to_ramp(0.12 + 0.18 * depth, RAMPS["cave_dark"]))
    fire = glow(canvas, 31.5, foot - 6, 9)
    for tongue_x, tall in ((26, 10), (31, 15), (36, 11)):                                   # les langues de flamme
        tongue = (np.abs(canvas.xs + 0.5 - tongue_x) < 2.6 * (canvas.ys - (foot - 4 - tall)) / tall) & (canvas.ys > foot - 4 - tall) & (canvas.ys < foot - 3)
        canvas.paint(tongue & hearth, to_ramp(0.45 + 0.6 * (canvas.ys - (foot - 4 - tall)) / tall, RAMPS["lamp"]))
    logs = box(canvas, 22, foot - 3, 41, foot - 1)
    wood(canvas, logs, 0.25, 625, FACADE_NORMAL, 2)
    canvas.paint(logs & (canvas.ys == foot - 3), RAMPS["lamp"][1])
    pot = (np.hypot(canvas.xs + 0.5 - 31.5, (canvas.ys + 0.5 - 44) * 1.3) < 6) & (canvas.ys >= 41)
    canvas.paint(pot, to_ramp(0.55 - 0.35 * (canvas.xs - 25) / 13, RAMPS["iron"]), normal=FACADE_NORMAL, height=standing(canvas, foot))
    canvas.paint(box(canvas, 31, 33, 31, 40), RAMPS["iron"][1])
    for stick_x in (8, 54):                                                                 # les chandeliers
        canvas.paint(box(canvas, stick_x - 1, 22, stick_x + 1, 26), to_ramp(0.8, RAMPS["trefoil"]))
        canvas.paint(box(canvas, stick_x, 17, stick_x, 21), RAMPS["whitewash"][-1])
        glow(canvas, stick_x + 0.5, 15.5, 2)
    clock = (np.hypot(canvas.xs + 0.5 - 32, canvas.ys + 0.5 - 20) < 5) | box(canvas, 27, 20, 37, 26)
    wood(canvas, clock, 0.55, 626, FACADE_NORMAL, standing(canvas, foot))
    face = np.hypot(canvas.xs + 0.5 - 32, canvas.ys + 0.5 - 20) < 3.5
    canvas.paint(face, to_ramp(0.9 - 0.1 * (canvas.xs > 32), RAMPS["whitewash"]))
    canvas.paint(face & ((canvas.xs == 32) & (canvas.ys < 20) | (canvas.ys == 20) & (canvas.xs >= 32) & (canvas.xs < 35)), RAMPS["tar"][0])
    finish(canvas, foot, warmth=0.1)
    outline(canvas, opaque(canvas) & ~fire)


def dining_table(canvas):
    """La grande table du chef : nappe à carreaux, quatre chaises, des papiers, un pot à lait et une chandelle."""
    foot = foot_of(canvas)
    for chair_x in (12, 70):                                                                # les chaises du fond
        back = box(canvas, chair_x, 4, chair_x + 13, 22)
        wood(canvas, back, 0.55 - 0.2 * (canvas.ys > 12), 630 + chair_x, FACADE_NORMAL, standing(canvas, foot))
        canvas.paint(box(canvas, chair_x + 3, 7, chair_x + 10, 17), to_ramp(0.35, RAMPS["oak"]))
    cloth = box(canvas, 2, 20, 93, 38)
    check = (((canvas.xs // 4) + (canvas.ys // 4)) % 2 == 0)
    canvas.paint(cloth, to_ramps(0.78 - 0.18 * (canvas.ys > 33) - 0.12 * check, [RAMPS["whitewash"], RAMPS["shutter_red"]], 0.15 + 0.5 * check, steps=4, substeps=4),
                 normal=UP, height=foot - 20)
    hem = box(canvas, 2, 34, 93, 40)
    canvas.paint(hem, to_ramps(0.6 - 0.1 * (canvas.ys - 34) / 6 - 0.12 * check, [RAMPS["whitewash"], RAMPS["shutter_red"]], 0.2 + 0.5 * check, steps=4, substeps=4),
                 normal=FACADE_NORMAL, height=standing(canvas, foot))
    legs(canvas, (8, 86), 41, foot - 1, 633, 3)
    for chair_x in (20, 62):                                                                # les chaises de devant
        seat = box(canvas, chair_x, 40, chair_x + 13, 44)
        wood(canvas, seat, 0.7, 634 + chair_x, UP, 12)
        legs(canvas, (chair_x + 1, chair_x + 11), 45, foot, 635 + chair_x)
    papers = box(canvas, 30, 23, 44, 30) | box(canvas, 36, 25, 50, 31)
    canvas.paint(papers, to_ramp(0.95 - 0.15 * (canvas.xs > 44), RAMPS["whitewash"]), normal=UP, height=foot - 23)
    canvas.paint(papers & (canvas.ys % 2 == 0) & (canvas.xs % 7 != 0), RAMPS["chalk_cool"][4])
    jar(canvas, 62, 31, 3, 9, "whitewash", foot)
    canvas.paint(box(canvas, 77, 22, 79, 30), to_ramp(0.95, RAMPS["whitewash"]))
    canvas.paint(box(canvas, 76, 30, 80, 31), to_ramp(0.75, RAMPS["trefoil"]))
    glow(canvas, 78.5, 20, 2)
    finish(canvas, foot)
    outline(canvas, opaque(canvas))


def dresser(canvas):
    """Le vaisselier : un bas à deux portes, un haut à rayons où les assiettes bleues et rouges sont dressées,
    des pichets, une soupière."""
    foot = foot_of(canvas)
    block(canvas, 1, 44, 62, foot, 6, 640, panels=2, front=0.45)
    for knob_x in (30, 34):
        dot(canvas, knob_x, 62, RAMPS["trefoil"][1])
    back = box(canvas, 4, 6, 59, 43)
    wood(canvas, back, 0.32, 641, FACADE_NORMAL, standing(canvas, foot), False)
    cornice = box(canvas, 2, 2, 61, 6)
    wood(canvas, cornice, 0.72 - 0.08 * (canvas.ys - 2), 642, FACADE_NORMAL, standing(canvas, foot))
    for side in (box(canvas, 2, 6, 5, 43), box(canvas, 58, 6, 61, 43)):
        wood(canvas, side, 0.58 - 0.25 * (canvas.xs > 30), 643, FACADE_NORMAL, standing(canvas, foot), False)
    for shelf_y, rims in ((24, ("shutter_blue", "shutter_red", "shutter_blue", "shutter_red")), (42, ("shutter_red", "shutter_blue", "shutter_blue", "shutter_red"))):
        wood(canvas, box(canvas, 5, shelf_y, 57, shelf_y + 1), 0.72, 644 + shelf_y, UP, foot - shelf_y)
        canvas.paint(box(canvas, 5, shelf_y - 4, 57, shelf_y - 4), to_ramp(0.5, RAMPS["oak"]))                # la baguette qui retient les assiettes
        for index, rim in enumerate(rims):
            plate(canvas, 12 + index * 13, shelf_y - 8, 6, rim, foot)
    finish(canvas, foot)
    outline(canvas, opaque(canvas))


def quilt_bed(canvas):
    """Un lit clos ouvert : bois de chêne, oreiller blanc, édredon en patchwork."""
    foot = foot_of(canvas)
    headboard = box(canvas, 2, 4, 29, 18)
    wood(canvas, headboard, 0.55 - 0.15 * (canvas.ys > 10), 650, FACADE_NORMAL, standing(canvas, foot))
    canvas.paint(box(canvas, 5, 7, 26, 15), to_ramp(0.3, RAMPS["oak"]))
    frame = box(canvas, 2, 18, 29, foot)
    wood(canvas, frame, 0.42, 651, FACADE_NORMAL, standing(canvas, foot), False)
    sheet = box(canvas, 4, 17, 27, foot - 6)
    canvas.paint(sheet, to_ramp(0.9 - 0.1 * (canvas.xs > 20), RAMPS["whitewash"]), normal=UP, height=14)
    pillow = (((canvas.xs + 0.5 - 15.5) / 10) ** 2 + ((canvas.ys + 0.5 - 22) / 4) ** 2) < 1
    canvas.paint(pillow, to_ramp(1.0 - 0.3 * (canvas.ys - 19) / 6 - 0.1 * (canvas.xs > 20), RAMPS["whitewash"]), normal=UP, height=16)
    quilt = box(canvas, 3, 29, 28, foot - 4)
    patch = ((canvas.xs // 6) * 3 + (canvas.ys // 6) * 5) % 4
    ramps = [RAMPS[name] for name in ("shutter_blue", "shutter_red", "wash_ochre", "shutter_green")]
    canvas.paint(quilt, to_ramps(0.62 - 0.2 * (canvas.xs > 22) + 0.05 * (noise_2d(canvas, 1, 1, 652) - 0.5), ramps, patch / 3, steps=1, substeps=5),
                 normal=UP, height=15)
    canvas.paint(quilt & ((canvas.xs % 6 == 0) | (canvas.ys % 6 == 0)), RAMPS["whitewash"][3])
    fold = box(canvas, 3, 29, 28, 31)
    canvas.paint(fold, to_ramp(0.92 - 0.1 * (canvas.ys - 29), RAMPS["whitewash"]), normal=UP, height=15)
    footboard = box(canvas, 2, foot - 5, 29, foot)
    wood(canvas, footboard, 0.62 - 0.2 * (canvas.ys - foot + 5) / 5, 653, FACADE_NORMAL, standing(canvas, foot))
    finish(canvas, foot)
    outline(canvas, opaque(canvas))


# ---------------------------------------------------------------- le vieux phare


def stone_stair(canvas):
    """L'escalier de pierre du phare : il monte de gauche à droite le long du mur rond jusqu'à la trappe du
    plafond (la lanterne est au-dessus). Chaque marche a son dessus éclairé et sa contremarche dans l'ombre ;
    le mur d'échiffre la porte, la rampe de fer la suit."""
    foot = foot_of(canvas)
    steps, tread_w, rise, depth = 10, 6, 10, 4
    hatch = box(canvas, 40, 0, 63, 6)
    canvas.paint(hatch, to_ramp(0.1 + 0.15 * (canvas.ys > 4), RAMPS["cave_dark"]))
    canvas.paint(box(canvas, 38, 7, 63, 8), to_ramp(0.5, RAMPS["oak"]))
    stringer = np.zeros(canvas.rgba.shape[:2], bool)
    for index in range(steps):
        left = 2 + index * tread_w
        top = foot - (index + 1) * rise
        block_mask = box(canvas, left, top, 63, foot) & ~stringer
        riser = box(canvas, left, top + depth, left + tread_w - 1, top + rise + depth - 1) & (canvas.ys <= foot)
        tread = box(canvas, left, top, 63, top + depth - 1)
        tone = 0.04 * ((index * 7) % 3)
        canvas.paint(tread, to_ramps(0.74 + tone - 0.2 * (canvas.xs - left) / 62 + 0.05 * (noise_2d(canvas, 1, 1, 655 + index) - 0.5),
                                     [RAMPS["stone"], RAMPS["chalk_warm"]], 0.4, steps=4, substeps=5), normal=UP, height=np.clip(foot - top, 0, 255))
        canvas.paint(riser, to_ramps(0.42 + tone + 0.06 * (noise_2d(canvas, 1, 1, 656 + index) - 0.5), [RAMPS["stone"], RAMPS["flint"]], 0.4, steps=4, substeps=5),
                     normal=FACADE_NORMAL, height=standing(canvas, foot))
        canvas.paint(box(canvas, left, top, left + tread_w - 1, top), RAMPS["chalk"][-1])                   # le nez de la marche, au jour
        stringer |= tread | riser
    wall = box(canvas, 2, 0, 63, foot) & ~stringer & (canvas.ys > foot - 1 - (canvas.xs - 2 + tread_w) / tread_w * rise + rise)
    canvas.paint(wall, to_ramps(0.3 + 0.06 * (noise_2d(canvas, 2, 2, 657) - 0.5) + 0.08 * ((canvas.ys % 10) == 0), [RAMPS["stone"], RAMPS["flint"]], 0.6, steps=4, substeps=5),
                 normal=FACADE_NORMAL, height=standing(canvas, foot))
    rail = np.zeros(canvas.rgba.shape[:2], bool)
    rail_y = lambda x: foot - 16 - (x - 2) / tread_w * rise
    rail |= (np.abs(canvas.ys - rail_y(canvas.xs)) < 1) & (canvas.xs >= 3) & (canvas.xs <= 60)
    for post in range(1, steps, 2):
        x = 4 + post * tread_w
        rail |= box(canvas, x, round(rail_y(x)), x, round(foot - (post + 1) * rise - 1))
    canvas.paint(rail & (canvas.ys >= 0), to_ramp(0.55 + 0.15 * (canvas.xs < 30), RAMPS["iron"]))
    finish(canvas, foot)
    outline(canvas, opaque(canvas) & ~hatch)


def logbook_desk(canvas):
    """Le bureau du gardien : le livre de bord ouvert, la lampe à pétrole allumée, l'encrier, la longue-vue."""
    foot = foot_of(canvas)
    block(canvas, 1, 26, 62, foot, 8, 660, panels=0, front=0.45)
    legs(canvas, (3, 57), 34, foot, 661, 4)
    drawer = box(canvas, 16, 36, 47, 42)
    wood(canvas, drawer, 0.5, 662, FACADE_NORMAL, standing(canvas, foot))
    dot(canvas, 31, 39, RAMPS["trefoil"][1])
    canvas.paint(box(canvas, 5, 43, 58, foot) & ~box(canvas, 3, 43, 6, foot) & ~box(canvas, 57, 43, 60, foot), to_ramp(0.15, RAMPS["cave_dark"]))
    book = box(canvas, 18, 25, 41, 31)
    canvas.paint(book, to_ramp(0.94 - 0.12 * (canvas.xs > 29) - 0.08 * (canvas.ys == 25), RAMPS["whitewash"]), normal=UP, height=foot - 25)
    canvas.paint(book & (canvas.ys % 2 == 1) & (np.abs(canvas.xs - 29.5) > 2) & (canvas.xs % 9 != 0), RAMPS["tar"][1])
    canvas.paint(box(canvas, 29, 25, 30, 31), RAMPS["shutter_red"][1])
    lamp_glass = (np.hypot(canvas.xs + 0.5 - 52, (canvas.ys + 0.5 - 16) * 0.8) < 4.5)
    canvas.paint(box(canvas, 49, 22, 55, 29), to_ramp(0.75 - 0.4 * (canvas.xs - 49) / 6, RAMPS["trefoil"]), normal=FACADE_NORMAL, height=standing(canvas, foot))
    glow(canvas, 52, 16, 5)
    canvas.paint(lamp_glass & ~glow(canvas, 52, 17, 3), to_ramp(0.75, RAMPS["lamp"]))
    canvas.paint(box(canvas, 50, 9, 54, 10), RAMPS["iron"][1])
    ink = (np.hypot(canvas.xs + 0.5 - 10, (canvas.ys + 0.5 - 27) * 1.3) < 3)
    canvas.paint(ink, to_ramp(0.5, RAMPS["tar"]), normal=UP, height=foot - 24)
    canvas.paint(box(canvas, 11, 18, 11, 25), RAMPS["whitewash"][-1])
    scope = (np.abs(canvas.ys - (31 - 0.12 * (canvas.xs - 44))) < 1.6) & (canvas.xs >= 44) & (canvas.xs <= 61)
    canvas.paint(scope, to_ramp(0.8 - 0.3 * (canvas.xs > 52), RAMPS["trefoil"]), normal=FACADE_NORMAL, height=standing(canvas, foot))
    finish(canvas, foot)
    outline(canvas, opaque(canvas) & ~lamp_glass)


def oil_cans(canvas):
    """Les bidons de pétrole de la lanterne et l'entonnoir."""
    foot = foot_of(canvas)
    for left, top, ramp in ((3, 10, "shutter_red"), (15, 15, "boat_green")):
        can = box(canvas, left, top, left + 11, foot - (2 if left == 3 else 0))
        canvas.paint(can, to_ramp(0.75 - 0.45 * (canvas.xs - left) / 11 + 0.05 * (noise_2d(canvas, 1, 1, 670 + left) - 0.5), RAMPS[ramp]),
                     normal=FACADE_NORMAL, height=standing(canvas, foot))
        canvas.paint(can & (canvas.ys == top + 4), RAMPS[ramp][0])
        canvas.paint(box(canvas, left + 2, top - 3, left + 4, top - 1), RAMPS["iron"][2])                   # le bouchon
        handle = (np.abs(np.hypot(canvas.xs + 0.5 - (left + 8), canvas.ys + 0.5 - top) - 3) < 0.7) & (canvas.ys < top)
        canvas.paint(handle, RAMPS["iron"][1])
    funnel = (np.abs(canvas.xs + 0.5 - 26) < 4 - 0.5 * (canvas.ys - 4)) & (canvas.ys >= 4) & (canvas.ys <= 11)
    funnel |= box(canvas, 25, 12, 26, 14)
    canvas.paint(funnel, to_ramp(0.8 - 0.3 * (canvas.xs > 26), RAMPS["slate"]), normal=FACADE_NORMAL, height=standing(canvas, foot))
    finish(canvas, foot)
    outline(canvas, opaque(canvas))


def cot(canvas):
    """Le lit de camp du gardien : fer peint, couverture grise, un oreiller plat."""
    foot = foot_of(canvas)
    frame = box(canvas, 3, 8, 28, foot) & ~box(canvas, 5, 10, 26, foot)
    canvas.paint(frame, to_ramp(0.6 - 0.3 * (canvas.xs > 16), RAMPS["iron"]), normal=FACADE_NORMAL, height=standing(canvas, foot))
    mattress = box(canvas, 5, 12, 26, foot - 6)
    canvas.paint(mattress, to_ramp(0.85, RAMPS["whitewash"]), normal=UP, height=10)
    pillow = box(canvas, 7, 13, 24, 19)
    canvas.paint(pillow, to_ramp(1.0 - 0.06 * (canvas.ys - 13) - 0.1 * (canvas.xs > 20), RAMPS["whitewash"]), normal=UP, height=12)
    blanket = box(canvas, 4, 24, 27, foot - 4)
    canvas.paint(blanket, to_ramps(0.55 - 0.2 * (canvas.xs > 22) + 0.08 * (noise_2d(canvas, 2, 2, 680) - 0.5), [RAMPS["slate"], RAMPS["chalk_cool"]], 0.4, steps=4, substeps=5),
                 normal=UP, height=11)
    canvas.paint(blanket & ((canvas.ys == 30) | (canvas.ys == 33)), RAMPS["shutter_red"][2])
    finish(canvas, foot)
    outline(canvas, opaque(canvas))


PIECES = [
    Piece("shop_counter", 3, 2, 0, 1.94, False, shop_counter),
    Piece("shop_shelves_a", 2, 2.5, 0, 2.44, False, shop_shelves(601)),
    Piece("shop_shelves_b", 2, 2.5, 0, 2.44, False, shop_shelves(602)),
    Piece("grain_sacks", 1, 1, 0, 0.94, False, grain_sacks),
    Piece("fireplace", 2, 2.5, 0, 2.44, False, fireplace, lamp=(1.0, -0.3)),
    Piece("dining_table", 3, 1.75, 0, 1.69, False, dining_table),
    Piece("dresser", 2, 2.25, 0, 2.19, False, dresser),
    Piece("quilt_bed", 1, 2.25, 0, 2.19, False, quilt_bed),
    Piece("stone_stair", 2, 3.5, 0, 3.44, False, stone_stair),
    Piece("logbook_desk", 2, 1.75, 0, 1.69, False, logbook_desk),
    Piece("oil_cans", 1, 1, 0, 0.94, False, oil_cans),
    Piece("cot", 1, 2, 0, 1.94, False, cot),
]
