"""Les seize bâtiments du marais (lot 6, D31), peints par kit/marsh_house.py. L'emprise et la porte de chacun sont
celles du plan (art/maps/marsh_plan.py, BUILDINGS) ; ici, l'aspect et le métier. Deux voisins ne se ressemblent
jamais : pignon à gradins, pignon chantourné, gouttière sur rue ; brique rouge, jaune ou rose, badigeon blanc ou
ocre, colombage, bardage goudronné, pierre blanche ; tuile, ardoise, tuile vernissée, chaume, carton bitumé.
"""
from functools import partial
import numpy as np
from kit import house_parts as parts
from kit import marsh_house_extras as extras
from kit import marsh_house_parts as bits
from kit.canvas import darken, outline, to_ramp
from kit.charter import CELL, RAMPS
from kit.marsh_house import MarshHouse, anchor_y, draw_marsh_house, image_cells, smoke_vents
from maps.marsh_plan import BUILDINGS
from pieces import Piece

box = parts.box


def centre(cells):
    return int(cells * CELL)


def posed(pose, name):
    """Ce que la pose dit d'une partie qui bouge (D33) : les réglages de l'image à peindre (des arguments de son
    peintre), ou None quand elle est ôtée — la pièce fixe, dont les images portent la partie. Sans pose, tout est au
    repos, comme avant."""
    return {} if pose is None else pose.get(name)


def sign(canvas, pose, x, y, icon, **looks):
    """L'enseigne en potence, qui se balance (D33)."""
    swing = posed(pose, "sign")
    if swing is not None:
        extras.icon_sign(canvas, x, y, icon, **looks, **swing)


def bar_goods(canvas, x0, x1, top, bottom, rng):
    """La vitre de l'estaminet : le comptoir, ses chopes mousseuses, des bouteilles de genièvre au mur."""
    for bottle_x in range(x0 + 2, x1 - 2, 4):
        ramp = RAMPS[("fen_cool", "shell_orange", "glass", "berry")[(bottle_x // 4) % 4]]
        canvas.paint(box(canvas, bottle_x, top, bottle_x + 2, top + 6), to_ramp(0.6 - 0.2 * (canvas.xs - bottle_x) / 2, ramp))
        canvas.paint(box(canvas, bottle_x + 1, top - 3, bottle_x + 1, top - 1), ramp[2])
    canvas.paint(box(canvas, x0, top + 8, x1, top + 8), RAMPS["oak"][4])
    counter = box(canvas, x0, bottom - 7, x1, bottom)
    canvas.paint(counter, to_ramp(0.55 - 0.2 * (canvas.ys - bottom + 7) / 7, RAMPS["oak"]))
    for mug_x in range(x0 + 3, x1 - 4, 8):
        mug = box(canvas, mug_x, bottom - 13, mug_x + 3, bottom - 8)
        canvas.paint(mug, to_ramp(0.75 - 0.25 * (canvas.xs - mug_x) / 3, RAMPS["buttercup"]))
        canvas.paint(box(canvas, mug_x, bottom - 15, mug_x + 3, bottom - 14), RAMPS["whitewash"][6])
        canvas.paint(box(canvas, mug_x + 4, bottom - 12, mug_x + 4, bottom - 10), RAMPS["glass"][3])


def front_scene(canvas, geo, rng, things):
    """Ce qui est posé au pied de la façade, sur le pavé : cageots, tonneaux, pots de fleurs, botte de paille…"""
    foot = geo.foot + 6
    for kind, at, *more in things:
        x = centre(at)
        if kind == "crate":
            bits.crate(canvas, x, foot, more[0], rng)
        elif kind == "barrel":
            bits.barrel(canvas, x, foot, 6, 14)
        elif kind == "pot":
            bits.pot_plant(canvas, x, foot, more[0], rng)
        elif kind == "bench":
            bits.bench(canvas, x, x + more[0], foot)
        elif kind == "bale":
            extras.bale(canvas, x, foot)
        elif kind == "ladder":
            extras.ladder(canvas, x, geo.floor - 10, foot - 2)


def mairie_extra(canvas, geo, rng, pose=None):
    door_x = geo.door
    extras.belfry(canvas, geo, door_x, 4, 21, rng)
    bits.panel_door(canvas, door_x, geo.foot, "oak", double=True, steps=2)
    parts.plaque(canvas, "MAIRIE", door_x, geo.foot - 62)
    for side in (-1, 1):
        extras.lantern(canvas, door_x + side * 17 + (1 if side > 0 else 0), geo.foot - 44)
    flag = posed(pose, "flag")
    if flag is not None:
        parts.flag(canvas, door_x - 22, geo.foot - 70, **flag)
    front_scene(canvas, geo, rng, [("pot", 3.9, "geranium"), ("pot", 7.1, "geranium")])


def epicerie_extra(canvas, geo, rng, pose=None):
    awning = posed(pose, "awning")
    if awning is not None:
        bits.awning(canvas, 4, centre(4.5), geo.foot - 60, 11, ("fen", "whitewash"), rng, **awning)
    extras.lantern(canvas, centre(5.5) + 17, geo.foot - 44)
    front_scene(canvas, geo, rng, [("crate", 0.25, "apple"), ("crate", 0.8, "green_apple"), ("crate", 1.45, "cauliflower"),
                                   ("crate", 2.1, "leek"), ("crate", 2.75, "carrot"), ("crate", 3.4, "pear")])


def estaminet_extra(canvas, geo, rng, pose=None):
    sign(canvas, pose, centre(2.5) + 13, geo.foot - 60, "mug", field="buttercup")
    extras.lantern(canvas, centre(2.5) - 16, geo.foot - 44)
    front_scene(canvas, geo, rng, [("bench", 3.7, 40), ("barrel", 5.5), ("barrel", 6.1), ("pot", 7.4, "geranium")])


def poste_extra(canvas, geo, rng, pose=None):
    extras.letterbox(canvas, centre(4.5) + 15, geo.foot - 34)
    sign(canvas, pose, centre(4.5) - 30, geo.foot - 64, "letter", board="shutter_blue", field="buttercup")
    bits.clock_face(canvas, centre(3.0), geo.eave - 20, 8, hour=4, minute=5)        # l'horloge dans sa lucarne
    front_scene(canvas, geo, rng, [("pot", 0.5, "forget_me_not")])


def herboristerie_extra(canvas, geo, rng, pose=None):
    sign(canvas, pose, centre(3.5) + 12, geo.foot - 62, "mortar", board="shutter_green", field="linen")
    for hang_x in range(geo.x0 + 8, centre(2.5), 9):                            # les bouquets qui sèchent sous l'auvent
        for stem in range(4):
            canvas.paint(box(canvas, hang_x + stem, geo.foot - 58, hang_x + stem, geo.foot - 50 - stem % 2), RAMPS["fen_warm"][2 + stem % 3])
        canvas.paint(box(canvas, hang_x, geo.foot - 51, hang_x + 3, geo.foot - 49), RAMPS["clover_flower" if hang_x % 2 else "buttercup"][2])
    front_scene(canvas, geo, rng, [("pot", 0.3, "clover_flower"), ("pot", 0.75, "fen"), ("pot", 4.5, "buttercup")])


def minot_extra(canvas, geo, rng, pose=None):
    pinwheel = posed(pose, "pinwheel")
    if pinwheel is not None:
        extras.pinwheel(canvas, centre(4.4) + 3, geo.floor - 16, rng, **pinwheel)
    ball_x, ball_y = centre(5.3), geo.foot + 2                                     # le ballon rouge du Minot
    extras.ball(canvas, ball_x, ball_y, 3.2, RAMPS["geranium"], height=3)
    canvas.paint(box(canvas, ball_x - 3, ball_y - 1, ball_x + 3, ball_y - 1) & (canvas.rgba[..., 3] > 0), RAMPS["whitewash"][5])
    front_scene(canvas, geo, rng, [("bench", 0.2, 30)])


def habitant_extra(canvas, geo, rng, pose=None):
    bits.climber(canvas, "wisteria", geo.wall, centre(6.4), geo.foot, 90, 18, rng)
    front_scene(canvas, geo, rng, [("pot", 0.4, "clover_flower"), ("pot", 2.6, "geranium")])


def quinquin_extra(canvas, geo, rng, pose=None):
    bits.climber(canvas, "rose", geo.wall, centre(7.5), geo.foot, 92, 14, rng)
    front_scene(canvas, geo, rng, [("bench", 2.2, 36), ("pot", 5.4, "geranium"), ("pot", 5.9, "thrift")])


def atelier_extra(canvas, geo, rng, pose=None):
    sign(canvas, pose, centre(4.5) + 30, geo.foot - 62, "wrench", board="oak", field="linen")
    for scrap in range(14):                                                     # la ferraille en tas contre le mur
        x, y = centre(6.6) + int(rng.integers(0, 40)), geo.foot + 4 - int(rng.integers(0, 12))
        kind = RAMPS[("iron", "rubber", "sandstone_rust", "iron")[scrap % 4]]
        canvas.paint(box(canvas, x, y, x + int(rng.integers(3, 9)), y + int(rng.integers(1, 3))), kind[int(rng.integers(1, len(kind)))])
    wheel = np.abs(np.hypot(canvas.xs + 0.5 - centre(7.2), canvas.ys + 0.5 - (geo.foot - 4)) - 6) < 0.8
    canvas.paint(wheel, RAMPS["iron"][1])
    front_scene(canvas, geo, rng, [("barrel", 0.5), ("ladder", 8.3)])


def refuge_extra(canvas, geo, rng, pose=None):
    sign(canvas, pose, centre(4.5) + 12, geo.foot - 60, "seal", board="shutter_green", field="sea")
    nest = box(canvas, centre(1.6) - 6, geo.floor - 22, centre(1.6) + 5, geo.floor - 12)           # le nichoir
    canvas.paint(nest, to_ramp(0.6 - 0.2 * (canvas.xs > centre(1.6)), RAMPS["wood"]), normal=parts.FACADE_NORMAL)
    canvas.paint(np.hypot(canvas.xs + 0.5 - centre(1.6), canvas.ys + 0.5 - (geo.floor - 17)) < 2, RAMPS["cave_dark"][1])
    outline(canvas, nest)
    red_cross(canvas, int(geo.mid), geo.ridge + 28)
    front_scene(canvas, geo, rng, [("bale", 6.2), ("pot", 0.5, "thrift")])


def red_cross(canvas, centre_x, centre_y, arm=8, half_thickness=2):
    """La croix rouge peinte sur le pignon blanc du refuge, pour qu'on y reconnaisse l'infirmerie (Rodolphe, 21/12) :
    branches de 17 points sur 5, le bord du bas et de droite un ton plus sombre."""
    across, down = np.abs(canvas.xs - centre_x), np.abs(canvas.ys - centre_y)
    cross = (across <= half_thickness) & (down <= arm) | (down <= half_thickness) & (across <= arm)
    canvas.paint(cross, RAMPS["geranium"][2], normal=parts.FACADE_NORMAL)
    canvas.paint(cross & ~(np.roll(cross, -1, axis=0) & np.roll(cross, -1, axis=1)), RAMPS["geranium"][1])


def fumoir_extra(canvas, geo, rng, pose=None):
    sign(canvas, pose, centre(2.5) - 30, geo.foot - 62, "fish", board="tar", field="sea")
    extras.eel_rack(canvas, centre(0.2), centre(1.7), geo.foot + 6)
    darken(canvas, geo.roof & (canvas.ys < geo.ridge + 30) & (np.abs(canvas.xs - centre(1.2)) < 18) | geo.roof & (canvas.ys < geo.ridge + 30) & (np.abs(canvas.xs - centre(5.7)) < 18),
           (0.82, 0.8, 0.82))
    front_scene(canvas, geo, rng, [("crate", 5.7, "fish")])


def maraicher_extra(canvas, geo, rng, pose=None):
    sign(canvas, pose, centre(3.5) + 12, geo.foot - 62, "carrot", board="oak", field="fen_warm")
    front_scene(canvas, geo, rng, [("crate", 0.1, "cauliflower"), ("crate", 0.65, "cabbage"), ("crate", 4.6, "leek"),
                                   ("crate", 5.15, "carrot"), ("crate", 5.7, "potato")])


def chantier_extra(canvas, geo, rng, pose=None):
    extras.boat_shed(canvas, geo, centre(1.4), centre(6.6), rng)
    loft = centre(4.0)                                                           # l'axe de la porte du grenier
    hatch = box(canvas, loft - 12, geo.eave + 6, loft + 11, geo.floor - 8)
    canvas.paint(hatch, to_ramp(0.5 - 0.2 * (canvas.xs > loft) - 0.1 * ((canvas.xs % 5) == 0), RAMPS["oak"]), normal=parts.FACADE_NORMAL)
    outline(canvas, hatch)
    canvas.paint(box(canvas, loft - 1, geo.eave - 2, loft, geo.eave + 4) | box(canvas, loft - 1, geo.eave - 2, loft + 14, geo.eave - 1), RAMPS["oak"][2])
    canvas.paint(box(canvas, loft + 13, geo.eave, loft + 13, geo.eave + 20), RAMPS["sand"][3])   # la corde du palan
    sign(canvas, pose, centre(7.4), geo.foot - 62, "boat", board="tar", field="wash_ochre")
    for oar in range(3):                                                         # les rames contre le mur
        x = centre(7.1) + oar * 5
        canvas.paint(box(canvas, x, geo.floor - 4, x, geo.foot), RAMPS["wood"][4])
        canvas.paint(box(canvas, x - 1, geo.foot - 10, x + 1, geo.foot - 2), RAMPS["wood"][3])
    front_scene(canvas, geo, rng, [("barrel", 0.6)])


def chapelle_extra(canvas, geo, rng):
    door_x = geo.door
    extras.chapel_tower(canvas, geo, door_x, 26, 4, rng)
    pointed = box(canvas, door_x - 10, geo.foot - 44, door_x + 9, geo.foot - 1) & (
        (canvas.ys >= geo.foot - 32) | (np.hypot(np.abs(canvas.xs + 0.5 - door_x) + 7, canvas.ys + 0.5 - (geo.foot - 32)) <= 17))
    canvas.paint(pointed, to_ramp(0.82 - 0.3 * (canvas.xs > door_x), RAMPS["chalk_warm"]), normal=parts.FACADE_NORMAL)
    leaf = box(canvas, door_x - 7, geo.foot - 40, door_x + 6, geo.foot - 1) & (
        (canvas.ys >= geo.foot - 30) | (np.hypot(np.abs(canvas.xs + 0.5 - door_x) + 5, canvas.ys + 0.5 - (geo.foot - 30)) <= 12))
    canvas.paint(leaf, to_ramp(0.5 - 0.2 * (canvas.xs > door_x) - 0.12 * ((canvas.xs - door_x) % 4 == 0), RAMPS["oak"]))
    canvas.paint(leaf & ((canvas.ys == geo.foot - 12) | (canvas.ys == geo.foot - 26)), RAMPS["iron"][1])
    outline(canvas, pointed)
    extras.stained_rose(canvas, door_x, geo.foot - 62, 9)
    for side in (centre(1.3), centre(5.7)):
        extras.lancet(canvas, side, geo.foot - 64, geo.foot - 18, 5)
    for buttress in (geo.x0, centre(2.3) - 3, centre(4.7) - 2, geo.x1 - 5):      # les contreforts, de part et d'autre du clocher
        body = box(canvas, buttress, geo.foot - 52, buttress + 5, geo.foot - 1)
        canvas.paint(body, to_ramp(0.8 - 0.35 * ((canvas.xs - buttress) / 5), RAMPS["chalk_warm"]), normal=parts.FACADE_NORMAL)
        canvas.paint(box(canvas, buttress, geo.foot - 54, buttress + 5, geo.foot - 52), RAMPS["chalk"][6], normal=parts.UP)
        outline(canvas, body)
    front_scene(canvas, geo, rng, [("pot", 0.5, "linen"), ("pot", 6.4, "clover_flower")])


def ecole_extra(canvas, geo, rng, pose=None):
    bell = posed(pose, "bell")
    if bell is not None:
        extras.bell_cote(canvas, centre(3.0), geo.ridge + 4, rng, **bell)
    bits.fascia(canvas, "ECOLE", geo.door - 28, geo.door + 27, geo.foot - 64, "shutter_blue", ink="whitewash")
    front_scene(canvas, geo, rng, [("bench", 0.2, 30), ("bench", 4.6, 34)])


def boulangerie_extra(canvas, geo, rng, pose=None):
    awning = posed(pose, "awning")
    if awning is not None:
        bits.awning(canvas, 4, centre(2.8), geo.foot - 60, 10, ("shutter_red", "whitewash"), rng, **awning)
    sign(canvas, pose, centre(4.3) + 4, geo.foot - 62, "bread", board="oak", field="wash_ochre")
    front_scene(canvas, geo, rng, [("crate", 4.3, "bread")])


HOUSES = {
    # La mairie, sur la place : brique rouge et ardoise, le beffroi en avant-corps, le drapeau, le perron.
    "mairie": dict(front="eaves", roof="slate", wall="brick", shutters="", door="oak", curtain="shutter_red",
                   ground=(("window", 1.4), ("window", 3.2), ("window", 7.8), ("window", 9.6)),
                   upper=(("window", 1.4), ("window", 3.2), ("window", 7.8), ("window", 9.6)),
                   chimneys=(1.1, 10.0), dormers=(2.3, 8.7), skylights=(1.2, 9.6), seed=101, extra=mairie_extra),
    # L'épicerie : pignon à gradins badigeonné, volets verts, devanture et store rayé, les cageots sur le pavé.
    "epicerie": dict(front="gable", roof="slate", wall="whitewash", shutters="shutter_green", flowers="geranium", door="shutter_green",
                     ground=(("shop", 0.15, 4.4, {"goods": extras.GOODS["fruit"], "text": "EPICERIE"}), ("door",)),
                     upper=(("window", 1.6), ("window", 5.3), ("attic", 3.5)), chimneys=(1.6,), seed=102, extra=epicerie_extra),
    # L'estaminet du Poney Fringant : brique rose, tuile flamande, la grande vitre du comptoir, la chope en enseigne, le banc dehors.
    "estaminet": dict(front="eaves", roof="roof_tile", wall="brick_rose", shutters="shutter_green", flowers="geranium", door="shutter_red",
                      ground=(("window", 0.9), ("door",), ("shop", 3.35, 7.75, {"goods": bar_goods, "text": "LE PONEY FRINGANT", "ramp": "shutter_red"})),
                      upper=(("window", 0.9), ("window", 2.7), ("window", 5.0), ("window", 6.9)), chimneys=(1.2, 6.8), dormers=(4.0,), skylights=(2.0,),
                      seed=103, extra=estaminet_extra),
    # La poste : brique jaune, ardoise, boiseries bleues, l'horloge de la lucarne, la boîte aux lettres jaune.
    "poste": dict(front="eaves", roof="slate", wall="brick_yellow", shutters="shutter_blue", flowers="", door="shutter_blue",
                  ground=(("shop", 0.15, 3.6, {"goods": extras.GOODS["letters"], "text": "POSTES"}), ("door",)),
                  upper=(("window", 1.3), ("window", 4.6)), chimneys=(5.2,), dormers=(3.0,), seed=104, extra=poste_extra),
    # L'herboristerie : petit pignon à gradins, colombage à l'étage, tuile vernissée, les bouquets qui sèchent.
    "herboristerie": dict(front="gable", roof="glazed", wall="brick", upper_wall="timber", shutters="", flowers="forget_me_not",
                          door="shutter_green", ground=(("shop", 0.15, 2.65, {"goods": extras.GOODS["jars"], "text": "HERBES"}), ("door",)),
                          upper=(("window", 2.5), ("attic", 2.5)), seed=105, extra=herboristerie_extra),
    # La maison du Minot : badigeon ocre, pignon à gradins, volets rouges, le moulinet à la fenêtre.
    "minot": dict(front="gable", roof="roof_tile", wall="wash_ochre", shutters="shutter_red", flowers="geranium", door="shutter_red",
                  ground=(("window", 1.4), ("door",), ("window", 5.2)), upper=(("window", 1.6), ("window", 4.4), ("attic", 3.0)),
                  chimneys=(4.6,), seed=106, extra=minot_extra),
    # La maison d'habitant : brique jaune, tuile, volets rouges, la glycine ; les fleurs des jardinières au vent.
    "habitant": dict(front="eaves", roof="roof_tile", wall="brick_yellow", shutters="shutter_red", flowers="thrift", door="shutter_red",
                     ground=(("window", 1.3, {"sway": "flowers_low"}), ("door",), ("window", 5.4, {"sway": "flowers_low"})),
                     upper=(("window", 1.3, {"sway": "flowers_up"}), ("window", 3.5, {"sway": "flowers_up"}), ("window", 5.4, {"sway": "flowers_up"})),
                     chimneys=(5.6,), seed=107, extra=habitant_extra),
    # La maison de Quinquin : badigeon blanc, tuile vernissée sombre, volets bleus, géraniums, le rosier ; un volet qui bat.
    "quinquin": dict(front="eaves", roof="glazed", wall="whitewash", shutters="shutter_blue", flowers="geranium", door="shutter_blue",
                     ground=(("window", 1.5), ("door",), ("window", 6.4)), upper=(("window", 1.5), ("window", 3.4, {"loose": "right"}), ("window", 5.6)),
                     chimneys=(1.3,), dormers=(4.5,), skylights=(6.6,), seed=108, extra=quinquin_extra),
    # L'atelier : brique, ardoise, porte charretière, la haute souche de la forge, la ferraille.
    "atelier": dict(front="eaves", roof="slate", wall="brick", shutters="shutter_green", door="oak",
                    ground=(("window", 1.1), ("carriage",), ("window", 7.9)),
                    upper=(("window", 1.3), ("window", 3.2), ("window", 5.8), ("window", 7.7)), chimneys=(7.6, 1.4), skylights=(3.0, 6.0), seed=109, extra=atelier_extra),
    # Le refuge des bestioles : pignon chantourné badigeonné, tuile, volets verts, le nichoir, la paille.
    "refuge": dict(front="curved", roof="roof_tile", wall="whitewash", shutters="shutter_green", flowers="thrift", door="shutter_green",
                   ground=(("window", 1.6), ("door",), ("window", 6.9)), upper=(("window", 2.3), ("window", 6.2), ("oculus", 4.0)),
                   seed=110, extra=refuge_extra),
    # Le fumoir à anguilles : brique en bas, bardage goudronné en haut, deux souches noircies, le séchoir.
    "fumoir": dict(front="eaves", roof="roof_tile", wall="brick", upper_wall="planks", shutters="", door="tar",
                   ground=(("door",), ("shop", 3.45, 6.75, {"goods": extras.GOODS["fish"], "text": "ANGUILLES", "ramp": "tar"})),
                   upper=(("small", 1.0), ("small", 3.8), ("small", 5.8)), chimneys=(1.2, 5.7), seed=111, extra=fumoir_extra),
    # La maison du maraîcher : badigeon blanc, chaume, volets verts, les cageots de la récolte.
    "maraicher": dict(front="eaves", roof="thatch", wall="whitewash", shutters="shutter_green", flowers="buttercup", door="shutter_green",
                      ground=(("window", 1.6), ("door",), ("window", 5.5)), upper=(("small", 1.7), ("small", 5.3)),
                      chimneys=(6.0,), dormers=(3.5,), seed=112, extra=maraicher_extra),
    # Le chantier des bacôves : bardage goudronné, carton bitumé, le grand portail ouvert sur la barque.
    "chantier": dict(front="eaves", roof="tarred", wall="planks", shutters="", door="oak", ground=(), upper=(("small", 7.7),), skylights=(2.2, 6.2),
                     seed=113, extra=chantier_extra),
    # La chapelle : pierre blanche, ardoise, pignon pointu, le clocher-porche, la rose et les lancettes.
    "chapelle": dict(front="pointed", roof="slate", wall="chalk", storeys=1, wall_height=86, ground=(), upper=(), seed=114,
                     extra=chapelle_extra),
    # L'école : brique, ardoise, hautes fenêtres, le clocheton sur le faîtage.
    "ecole": dict(front="eaves", roof="slate", wall="brick", shutters="", curtain="", door="shutter_blue",
                  ground=(("window", 1.0), ("door",), ("window", 4.0), ("window", 5.2)),
                  upper=(("window", 0.8), ("window", 2.0), ("window", 3.2), ("window", 4.4), ("window", 5.4)), chimneys=(5.4,), skylights=(1.2, 4.6), seed=115,
                  extra=ecole_extra),
    # La boulangerie : pignon chantourné ocre, tuile, store rouge et blanc, la souche du four.
    "boulangerie": dict(front="curved", roof="roof_tile", wall="wash_ochre", shutters="shutter_red", flowers="geranium", door="shutter_red",
                        ground=(("shop", 0.15, 2.75, {"goods": extras.GOODS["bread"], "text": "PAIN", "ramp": "shutter_red"}), ("door",)),
                        upper=(("window", 1.2), ("window", 3.8), ("oculus", 2.5)), chimneys=(1.0,), seed=116, extra=boulangerie_extra),
}

LAMPS = {"mairie": (5.5 * CELL + 18, -44), "epicerie": (5.5 * CELL + 17, -44), "estaminet": (2.5 * CELL - 16, -44)}

# Ce qui bouge (D33), maison par maison : (nom, cadence, boîte, poses). La cadence : les images du jeu que dure une
# image ; la boîte, en points de la toile de la maison (x0, y0, x1, y1, bornes comprises), porte toutes les images ;
# une pose par image, les réglages de la partie à cette image. pieces/marsh_house_moves.py peint les images.
FLAG = tuple({"phase": round(np.pi * image / 3, 4)} for image in range(6))                    # une vague par tour
AWNING = tuple({"wave": round(1.6 * np.sin(np.pi * image / 8), 3), "phase": round(0.9 * image, 3)} for image in range(8))   # un coup de vent
SWING = tuple({"swing": swing} for swing in (0, 1, 2, 1, 0, -1, -2, -1))                     # deux points de chaque côté
PINWHEEL = tuple({"turn": -30 * image} for image in range(12))
BELL = tuple({"swing": angle} for angle in (0, 9, 16, 9, 0, -9, -16, -9))
FLOWERS_LOW = tuple({"sway": sways} for sways in ((0, 0), (1, 0), (1, 1), (0, 1), (0, 0), (0, 0)))    # le coup de vent passe
FLOWERS_UP = tuple({"sway": sways} for sways in ((0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 1), (0, 0, 1), (0, 0, 0)))  # d'ouest en est
SHUTTER = tuple({"angle": angle} for angle in (0,) * 12 + (22, 44, 56, 40, 14, 0, 9, 0))    # en degrés : il bat, rebondit, se tait
SPARKS = tuple({"burst": beat[0], "age": beat[1]} if beat else {} for beat in                # deux coups de marteau, un silence
               (None,) * 6 + tuple((1, age) for age in range(4)) + (None,) * 2 + tuple((2, age) for age in range(4)))
PIGEONS = tuple({"west": west, "east": east} for west, east in (
    ("rest", "rest"), ("rest", "rest"), ("peck", "rest"), ("rest", "rest"), ("rest", "look"),
    ("rest", "look"), ("look", "rest"), ("look", "peck"), ("rest", "rest"), ("peck", "rest")))
MOVES = {
    "mairie": (("flag", 7, (124, 257, 155, 275), FLAG),),
    "epicerie": (("awning", 6, (2, 250, 147, 272), AWNING),),
    "estaminet": (("sign", 10, (93, 247, 111, 272), SWING),),
    "poste": (("sign", 14, (114, 211, 133, 235), SWING),),
    "herboristerie": (("sign", 12, (124, 149, 142, 174), SWING),),
    "minot": (("pinwheel", 4, (137, 140, 149, 158), PINWHEEL),),
    "habitant": (("flowers_low", 9, (30, 198, 185, 202), FLOWERS_LOW), ("flowers_up", 11, (32, 153, 182, 157), FLOWERS_UP)),
    "quinquin": (("shutter", 7, (117, 157, 127, 193), SHUTTER),),
    "atelier": (("sign", 17, (174, 245, 193, 271), SWING), ("sparks", 5, (126, 289, 159, 309), SPARKS)),
    "refuge": (("sign", 15, (156, 151, 175, 175), SWING), ("pigeons", 11, (93, 10, 129, 20), PIGEONS)),
    "fumoir": (("sign", 18, (50, 149, 70, 172), SWING),),
    "maraicher": (("sign", 11, (124, 149, 142, 173), SWING),),
    "chantier": (("sign", 16, (236, 149, 255, 173), SWING),),
    "ecole": (("bell", 14, (86, 0, 105, 32), BELL),),
    "boulangerie": (("awning", 6, (2, 154, 92, 175), AWNING), ("sign", 13, (141, 149, 159, 174), SWING)),
}


def posed_windows(items, pose):
    """Les baies d'un étage dans la pose voulue (D33). Une fenêtre dont les fleurs bougent porte {"sway": nom du
    mouvement} : elle prend son balancement dans la pose (un par fenêtre de ce mouvement, dans l'ordre), ou perd ses
    fleurs dans la pièce fixe. Le volet qui bat ({"loose": côté}) n'est peint que sans pose : ses images le portent."""
    ranks, posed_items = {}, []
    for item in items:
        if item[0] != "window" or len(item) < 3:
            posed_items.append(item)
            continue
        options = {}
        if "sway" in item[2]:
            rank = ranks[item[2]["sway"]] = ranks.get(item[2]["sway"], -1) + 1
            sways = posed(pose, item[2]["sway"])
            options["sway"] = None if sways is None else sways["sway"][rank] if sways else 0
        if "loose" in item[2] and pose is not None:
            options["loose"] = item[2]["loose"]
        posed_items.append(item[:2] + (options,))
    return tuple(posed_items)


def spec_of(house_id, pose=None):
    """Les réglages d'un bâtiment. `pose` (D33) : {nom d'un mouvement : ses réglages} pour peindre une image de ce qui
    bouge ; {} pour la pièce fixe, sans rien de ce qui bouge ; None, tout au repos, comme avant."""
    building = next(building for building in BUILDINGS if building[0] == house_id)
    _, _, _, _, width, depth, door_col = building
    looks = dict(HOUSES[house_id], ground=posed_windows(HOUSES[house_id].get("ground", ()), pose),
                 upper=posed_windows(HOUSES[house_id].get("upper", ()), pose))
    if pose is not None:
        looks["extra"] = partial(looks["extra"], pose=pose)
    spec = MarshHouse(width, depth, door_col, **looks)
    if house_id in LAMPS:
        lamp_x, lamp_up = LAMPS[house_id]
        spec = spec._replace(lamp=(lamp_x / CELL, lamp_up / CELL))
    return spec


def house_piece(house_id):
    """La pièce fixe d'un bâtiment : sans ce qui bouge, que ses images portent (D33), posées sur leur boîte."""
    moving = MOVES.get(house_id, ())
    spec = spec_of(house_id, {} if moving else None)
    width, height = image_cells(spec)
    moves = tuple({"name": name, "images": len(poses), "x": box[0] / CELL, "y": box[1] / CELL - anchor_y(spec), "cadence": cadence}
                  for name, cadence, box, poses in moving)
    return Piece(f"marsh_house_{house_id}", width, height, 0, anchor_y(spec), False, lambda canvas: draw_marsh_house(canvas, spec), lamp=spec.lamp,
                 smoke=smoke_vents(spec) or None, moves=moves or None)


PIECES = [house_piece(house_id) for house_id in HOUSES]
