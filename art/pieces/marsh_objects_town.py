"""Les objets de la petite ville du marais et les trouvailles des îlots secrets (lot 8). Saint-Omer vers 1900 : chêne,
fonte, toile, paille, fer ; ni moteur ni plastique.

La ville, contre les façades et sur la place pavée : deux tonneaux de chêne (l'un debout, l'autre couché sur son
chantier), la charrette à bras et ses deux sacs, le banc à pieds de fonte, la jardinière verte aux géraniums et au
lierre, les caisses empilées et leur sac de jute.
Les îlots secrets, sur l'herbe fleurie (chaque trouvaille unique sur la carte) : la ruche de paille sur son banc, le
grand nid de roseaux et ses quatre œufs bleu pâle, le vieux coffre moussu entrouvert, la barque retournée dans les
herbes hautes.

Chaque objet tient sur une case (son pied) ; la charrette et la barque débordent d'un tiers de case de chaque côté
(deux cases d'image, ancre au milieu). Vue de trois quarts depuis le sud : une case de profondeur au sol monte d'une
case dans l'image, un point à z points au-dessus du sol monte de z. Lumière du nord-ouest (charte), chaque objet cerné
(D14), son ombre de contact au sol, sa hauteur sur chaque point peint. Les aides déjà peintes sont importées, jamais
recopiées : le tonneau debout (kit/marsh_house_parts), la rame (marsh_cabins_3), la planche des ruches, la ruche, les
abeilles et le feuillage (marsh_landmarks_more), les brins d'herbe (marsh_plants). Tout bloque, sauf le nid.
"""
import numpy as np
from kit.canvas import darken, fbm, noise_2d, outline, shade, shift, to_ramp
from kit.charter import CELL, RAMPS
from kit.finish import finish
from kit.house_parts import FACADE_NORMAL, UP, box, dot
from kit.marsh_house_parts import barrel
from kit.strokes import bezier, contact_shadow, dome_normal, ellipse, stroke
from pieces import Piece
from pieces.marsh_cabins import rod
from pieces.marsh_cabins_3 import oar
from pieces.marsh_landmarks import paint_ramps, standing
from pieces.marsh_landmarks_more import bees, hive_stand, leafage, skep
from pieces.marsh_plants import leaf_blade

FOOT_MARGIN = 4                                  # le pied d'un objet, en points au-dessus du bas de l'image (l'arrosoir)
WEATHERED = ("wood", "sandstone")                # le vieux chêne grisé par la pluie
MOSS = ("fen", "fen_warm")                       # la mousse, vert vif au soleil


def foot_row(canvas):
    """La ligne du pied dans l'image, en points depuis le haut."""
    return canvas.height_px - FOOT_MARGIN


def object_piece(name, cells_w, cells_h, draw):
    """La pièce d'un objet : son ancre au milieu de sa case de pied, sur la ligne du pied."""
    return Piece(name, cells_w, cells_h, cells_w / 2, cells_h - FOOT_MARGIN / CELL, False, draw)


def grass_blades(canvas, x0, x1, foot, count, tall, rng, value=0.1):
    """Des brins d'herbe plantés sur la ligne `foot`, de x0 à x1 : du pied sombre à la pointe claire, sans cerne."""
    for _ in range(count):
        leaf_blade(canvas, rng.uniform(x0, x1), foot + rng.uniform(-1, 1), rng.uniform(-3, 3), rng.uniform(tall * 0.5, tall),
                   rng.uniform(-1.5, 1.5), rng.uniform(1.4, 2.0), value + rng.uniform(-0.05, 0.08), rng.uniform(0, 1))


def weave(canvas):
    """Le grain d'une toile : une trame d'un point sur deux, de -0,5 à 0,5."""
    return ((canvas.xs + canvas.ys) % 2) - 0.5


# ---------------------------------------------------------------- la ville

def lying_barrel(canvas, x0, x1, bottom, radius, ground):
    """Un tonneau couché, l'axe est-ouest : ses douelles en long, bombé au milieu, quatre cercles de fer, la bonde sur le
    dessus ; son fond de l'ouest se montre, tourné vers la lumière, cerclé de fer. Rend son masque."""
    length = x1 - x0
    along = np.clip((canvas.xs + 0.5 - x0) / length, 0, 1)
    half = radius * (0.84 + 0.16 * np.sin(np.pi * along))
    centre_y = bottom - radius
    across = (canvas.ys + 0.5 - centre_y) / half                       # -1 au sommet, 1 dessous
    body = (canvas.xs >= x0) & (canvas.xs < x1) & (np.abs(across) <= 1)
    turn = (np.arcsin(np.clip(across, -1, 1)) / np.pi + 0.5) * 6
    seam = (turn % 1 < 0.22) & (np.abs(across) < 0.9)
    value = 0.72 - 0.34 * across - 0.12 * seam + 0.05 * (np.floor(turn) % 2) - 0.1 * (along > 0.6)
    angle = across * 1.2
    normal = np.stack([(along - 0.5) * 0.6, np.sin(angle), np.cos(angle)], -1)
    canvas.paint(body, to_ramp(value, RAMPS["oak"]), normal=normal, height=standing(canvas, ground))
    for hoop in (0.08, 0.3, 0.7, 0.92):
        band = body & (np.abs(along - hoop) * length < 0.9)
        canvas.paint(band, to_ramp(0.8 - 0.45 * (across + 1) / 2, RAMPS["iron"]))
    bung_x = int((x0 + x1) / 2)
    canvas.paint(box(canvas, bung_x - 1, int(centre_y - radius) + 1, bung_x, int(centre_y - radius) + 1), RAMPS["wood"][1])     # la bonde
    head, major, minor = ellipse(canvas, x0 + 0.5, centre_y, 3.2, radius * 0.84)
    boards = (canvas.ys + 0.5 - centre_y) % 3.5 < 1
    canvas.paint(head, to_ramp(0.85 - 0.22 * minor - 0.18 * boards, RAMPS["sand"]), normal=np.array([-0.8, 0.3, 0.5]), height=standing(canvas, ground))
    canvas.paint(head & (np.hypot(major, minor) > 0.76), to_ramp(0.9 - 0.5 * (minor > 0), RAMPS["iron"]))       # le jable cerclé
    outline(canvas, body | head)
    return body | head


def barrels(canvas):
    """Deux tonneaux de chêne cerclés de fer : l'un debout contre le mur, l'autre couché devant sur son chantier."""
    foot = foot_row(canvas)
    contact_shadow(canvas, ellipse(canvas, 22.5, foot - 9, 7.5, 2)[0], alpha=100)
    contact_shadow(canvas, ellipse(canvas, 17.5, foot - 0.5, 14, 2.4)[0], alpha=100)
    barrel(canvas, 22, foot - 9, 6.5, 20)
    lying_barrel(canvas, 8, 29, foot - 4, 6.2, foot)
    beam = box(canvas, 6, foot - 4, 30, foot - 1)                                          # le chantier : une poutre en long
    canvas.paint(beam, to_ramp(0.5 - 0.18 * (canvas.xs > 18) + 0.2 * (canvas.ys == foot - 4) + 0.1 * (fbm(canvas, 6, 1, 81) - 0.5),
                               RAMPS["wood"]), normal=FACADE_NORMAL, height=standing(canvas, foot))
    canvas.paint(box(canvas, 6, foot - 4, 7, foot - 1), to_ramp(0.75 - 0.2 * (canvas.ys > foot - 3), RAMPS["oak"]))       # son bois de bout
    wedges = np.zeros(canvas.xs.shape, bool)
    for wedge_x in (11, 25):                                                                 # les cales sous le ventre
        wedges |= box(canvas, wedge_x, foot - 6, wedge_x + 2, foot - 5) & ~((canvas.xs == wedge_x + 2) & (canvas.ys == foot - 6))
    canvas.paint(wedges, to_ramp(0.75 - 0.3 * (canvas.ys == foot - 5), RAMPS["oak"]), normal=UP, height=4)
    outline(canvas, beam | wedges)
    finish(canvas, foot)


def cart_wheel(canvas, centre_x, centre_y, radius, ground):
    """Une grande roue de bois cerclée de fer, vue de face : la bande, les jantes, dix rais, le moyeu. Rend son masque."""
    dx, dy = canvas.xs + 0.5 - centre_x, canvas.ys + 0.5 - centre_y
    distance, angle = np.hypot(dx, dy), np.arctan2(dy, dx)
    light = 0.7 - 0.35 * (dx + dy) / (2 * radius)
    tyre = (distance <= radius) & (distance > radius - 1.4)
    felloe = (distance <= radius - 1.4) & (distance > radius - 3.4)
    spoke_gap = np.abs((angle / (2 * np.pi) * 10 + 0.5) % 1 - 0.5) * 2 * np.pi * distance / 10
    spokes = (distance <= radius - 3.4) & (distance > 2.2) & (spoke_gap < 0.75)
    hub = distance <= 2.6
    height = standing(canvas, ground)
    canvas.paint(tyre, to_ramp(light, RAMPS["slate"]), normal=FACADE_NORMAL, height=height)
    canvas.paint(felloe, to_ramp(light - 0.05 - 0.15 * (distance < radius - 2.6), RAMPS["wood"]), normal=FACADE_NORMAL, height=height)
    canvas.paint(spokes, to_ramp(light + 0.05, RAMPS["wood"]), normal=FACADE_NORMAL, height=height)
    canvas.paint(hub, to_ramp(light + 0.1 - 0.4 * (distance > 1.6), RAMPS["iron"]), normal=FACADE_NORMAL, height=height)
    wheel = tyre | felloe | spokes | hub
    outline(canvas, wheel)
    return wheel


def sack(canvas, centre_x, centre_y, radius_x, radius_y, ramp_names, neck, ground, seed):
    """Un sac de toile plein, couché : bombé, deux plis, sa gueule nouée d'une ficelle au bout `neck` (-1 : à l'ouest)."""
    body, major, minor = ellipse(canvas, centre_x, centre_y, radius_x, radius_y)
    body &= ~((minor > 0.55) & (noise_2d(canvas, 2, 1, seed) > 0.75))
    creases = (np.abs(major + 0.25 * minor - 0.2 * neck) < 0.07) | (np.abs(major - 0.45 * neck + 0.3 * minor) < 0.06)
    value = 0.6 - 0.36 * (major + minor) / 2 - 0.18 * creases * (minor > -0.6) + 0.06 * weave(canvas)
    paint_ramps(canvas, body, value, ramp_names, 0.4, normal=dome_normal(major, minor), height=standing(canvas, ground))
    tie_x = centre_x + neck * (radius_x + 1.5)
    throat, along = stroke(canvas, bezier((centre_x + neck * radius_x * 0.8, centre_y), (tie_x, centre_y - 0.5), (tie_x + neck * 2, centre_y - 2.5), 12), 3.4, 2.6)
    paint_ramps(canvas, throat, 0.6 - 0.25 * along * (neck > 0) + 0.06 * weave(canvas), ramp_names, 0.4, normal=UP, height=standing(canvas, ground))
    string = throat & (np.abs(canvas.xs + 0.5 - tie_x) < 1.0)
    canvas.paint(string, RAMPS["work_brown"][1])
    outline(canvas, body | throat)
    return body | throat


def handcart(canvas):
    """La charrette à bras du marchand : deux grandes roues cerclées, une caisse de planches peinte d'un bleu passé, ses
    deux sacs de toile, les brancards posés au sol et leur traverse."""
    foot = foot_row(canvas)
    axle_x, radius, west, east = 36, 10, 21, 51
    near_y, far_y = foot - radius, foot - radius - 13
    rim_near, rim_far, floor_near, floor_far = foot - 19, foot - 30, foot - 12, foot - 23
    contact_shadow(canvas, ellipse(canvas, axle_x + 2, foot - 0.5, 12, 2.4)[0], alpha=100)
    contact_shadow(canvas, ellipse(canvas, 8, foot - 1, 4, 1.6)[0], alpha=90)
    cart_wheel(canvas, axle_x, far_y, radius, foot - 13)
    far_shaft = rod(canvas, (6, foot - 13), (west + 1, floor_far), 2, "oak", 0.5)
    paint_wood = ("boat_blue", "sandstone")
    inner = box(canvas, west, rim_far, east, floor_far)                                     # le flanc du fond, vu de dedans
    paint_ramps(canvas, inner, 0.32 - 0.12 * ((canvas.ys - rim_far) % 4 == 3), ("wood",), normal=FACADE_NORMAL, height=18)
    floor = box(canvas, west, floor_far + 1, east, rim_near)
    paint_ramps(canvas, floor, 0.18, ("wood",), normal=UP, height=11)
    ends = box(canvas, west, rim_far, west + 1, rim_near) | box(canvas, east - 1, rim_far, east, rim_near)
    paint_ramps(canvas, ends, 0.7 - 0.3 * (canvas.xs > axle_x), ("oak",), normal=UP, height=18)
    rims = box(canvas, west, rim_far, east, rim_far)
    paint_ramps(canvas, rims, 0.66 - 0.2 * (canvas.xs > axle_x), ("oak",), normal=UP, height=18)
    sacks = sack(canvas, 30, rim_near - 7, 6.5, 5.5, ("sand", "straw"), -1, foot - 6, 1101)
    sacks |= sack(canvas, 42, rim_near - 7.5, 6.5, 5.8, ("linen", "sand"), 1, foot - 6, 1102)
    side = box(canvas, west, rim_near, east, floor_near)
    across = (canvas.xs - west) / (east - west)
    plank = (canvas.ys - rim_near) % 4
    value = 0.6 - 0.22 * across + 0.18 * (plank == 0) - 0.14 * (plank == 3) + 0.08 * (fbm(canvas, 8, 1, 1103) - 0.5)
    paint_ramps(canvas, side, value, paint_wood, 0.4 + 0.25 * (noise_2d(canvas, 3, 2, 1104) > 0.7), normal=FACADE_NORMAL, height=standing(canvas, foot))
    for corner in (west, east - 1):                                                         # les équerres de fer
        canvas.paint(box(canvas, corner, rim_near, corner + 1, floor_near), RAMPS["iron"][2])
    beam = box(canvas, west, floor_near + 1, east, floor_near + 2)
    canvas.paint(beam, to_ramp(0.45 - 0.2 * across, RAMPS["oak"]), normal=FACADE_NORMAL, height=10)
    near_shaft = rod(canvas, (5, foot - 1), (west + 1, floor_near + 1), 2, "oak", 0.66)
    crossbar = rod(canvas, (6, foot - 2), (6, foot - 12), 2, "oak", 0.62, height=2)
    outline(canvas, far_shaft | inner | floor | ends | rims | side | beam | near_shaft | crossbar)
    cart_wheel(canvas, axle_x, near_y, radius, foot)
    finish(canvas, foot)


def iron_end(canvas, x, seat_front, top, foot, side):
    """Le flanc de fonte d'un banc, vu de face : le pied qui s'évase en volute, la crosse de l'accoudoir, le montant du
    dossier et sa volute ; `side` : -1 à l'ouest, 1 à l'est. Rend son masque."""
    iron = np.zeros(canvas.xs.shape, bool)
    for points in (bezier((x + side * 2, foot), (x, foot - 4), (x, seat_front)), bezier((x, seat_front), (x, top + 10), (x, top + 2))):
        iron |= stroke(canvas, points, 2.2)[0]
    for curl_x, curl_y, radius in ((x + side * 2.5, foot - 1.5, 1.6), (x + side * 1.2, seat_front - 7, 1.7), (x - side * 1.0, top + 1.5, 1.5)):
        distance = np.hypot(canvas.xs + 0.5 - curl_x, canvas.ys + 0.5 - curl_y)
        iron |= (distance <= radius + 0.6) & (distance >= radius - 0.6)
    lit = 0.6 - 0.5 * side * (canvas.xs + 0.5 - x) / 2 + 0.25 * (canvas.ys < seat_front - 6)
    canvas.paint(iron, to_ramp(lit, RAMPS["iron"]), normal=FACADE_NORMAL, height=standing(canvas, foot))
    return iron


def bench(canvas):
    """Le banc public contre un mur : trois lattes de chêne pour l'assise, deux au dossier, ses deux flancs de fonte
    noire à volutes. (Le banc de chêne de marsh_landmarks_more n'a pas de fonte : il n'a pas été repris.)"""
    foot = foot_row(canvas)
    x0, x1, seat_back, seat_front = 2, 29, foot - 16, foot - 9
    contact_shadow(canvas, box(canvas, x0 + 2, seat_front + 2, x1 - 2, foot), alpha=120)
    contact_shadow(canvas, ellipse(canvas, 16, foot - 0.5, 15, 2)[0], alpha=90)
    across = (canvas.xs - x0) / (x1 - x0)
    grain = 0.1 * (fbm(canvas, 9, 1, 1201) - 0.5)
    back = box(canvas, x0 + 1, foot - 29, x1 - 1, foot - 27) | box(canvas, x0 + 1, foot - 24, x1 - 1, foot - 22)
    row = (canvas.ys - (foot - 29)) % 5
    canvas.paint(back, to_ramp(0.48 - 0.18 * across + 0.22 * (row == 0) - 0.1 * (row == 2) + grain, RAMPS["oak"]), normal=FACADE_NORMAL,
                 height=standing(canvas, seat_back + 8))
    seat = box(canvas, x0, seat_back, x1, seat_front)
    slat = (canvas.ys - seat_back) % 3
    canvas.paint(seat, to_ramp(0.74 - 0.16 * across + grain - 0.3 * (slat == 2) + 0.08 * (slat == 0), RAMPS["oak"]), normal=UP, height=9)
    edge = box(canvas, x0, seat_front + 1, x1, seat_front + 1)
    canvas.paint(edge, to_ramp(0.4 - 0.15 * across, RAMPS["oak"]), normal=FACADE_NORMAL, height=8)
    for nail_x in (x0 + 3, x1 - 3):
        for nail_y in (seat_back + 1, seat_back + 4):
            dot(canvas, nail_x, nail_y, RAMPS["oak"][1])
    ends = iron_end(canvas, x0 + 2, seat_front + 1, foot - 31, foot - 1, -1) | iron_end(canvas, x1 - 2, seat_front + 1, foot - 31, foot - 1, 1)
    outline(canvas, back | seat | edge | ends)
    finish(canvas, foot)


def trailing_ivy(canvas, x, top, length, sway, rng):
    """Un brin de lierre qui retombe du bord : sa tige brune, ses feuilles en cœur vert sombre de part et d'autre.
    Rend les feuilles."""
    stem, _ = stroke(canvas, bezier((x, top), (x + sway, top + length * 0.5), (x + sway * 0.4, top + length), 20), 1.0)
    canvas.paint(stem, RAMPS["bark"][2])
    leaves = np.zeros(canvas.xs.shape, bool)
    for index, drop in enumerate(np.arange(1.0, length, 2.4)):
        side = 1 if index % 2 else -1
        leaf_x = x + sway * np.sin(np.pi * drop / length * 0.9) + side * 1.4
        leaf, major, minor = ellipse(canvas, leaf_x, top + drop, 1.7, 1.4, side * 0.5)
        canvas.paint(leaf, to_ramp(0.62 - 0.25 * (major + minor) / 2 - 0.12 * (side > 0) + 0.08 * rng.uniform(-1, 1), RAMPS["leaf"]), normal=FACADE_NORMAL)
        leaves |= leaf
    outline(canvas, leaves)
    return leaves | stem


def geranium_head(canvas, x, y, height):
    """Une ombelle de géranium : une boule de petites fleurs rouges serrées, éclairée au nord-ouest. Rend son masque."""
    head, major, minor = ellipse(canvas, x, y, 2.1, 1.8)
    florets = ((canvas.xs + canvas.ys * 2) % 3 == 0)
    canvas.paint(head, to_ramp(0.8 - 0.4 * (major + minor) / 2 - 0.22 * florets, RAMPS["geranium"]), normal=dome_normal(major, minor), height=height)
    return head


def flower_tub(canvas):
    """La jardinière de bois peinte en vert sur ses quatre pieds : ses planches, ses poteaux d'angle coiffés, la
    peinture écaillée ; dedans, les géraniums rouges sur leur touffe de feuilles rondes ; le lierre qui retombe."""
    rng = np.random.default_rng(1301)
    foot = foot_row(canvas)
    x0, x1, front_top, back_top = 4, 27, foot - 11, foot - 21
    contact_shadow(canvas, ellipse(canvas, 16.5, foot - 0.5, 14, 2.2)[0], alpha=100)
    contact_shadow(canvas, box(canvas, x0 + 2, foot - 2, x1 - 2, foot), alpha=130)
    inside = box(canvas, x0 + 2, back_top + 1, x1 - 2, front_top - 1)
    canvas.paint(inside, to_ramp(0.25 + 0.1 * (noise_2d(canvas, 2, 2, 1302) - 0.5), RAMPS["fen_earth"]), normal=UP, height=10)
    rims = box(canvas, x0, back_top, x1, back_top + 1) | box(canvas, x0, back_top, x0 + 1, front_top) | box(canvas, x1 - 1, back_top, x1, front_top)
    paint_ramps(canvas, rims, 0.75 - 0.2 * (canvas.xs > 16), ("boat_green",), normal=UP, height=11)
    front = box(canvas, x0, front_top, x1, foot - 3)
    across = (canvas.xs - x0) / (x1 - x0)
    plank = (canvas.ys - front_top) % 3
    chipped = front & (noise_2d(canvas, 1, 1, 1303) > 0.88)
    paint_ramps(canvas, front, 0.62 - 0.22 * across + 0.14 * (plank == 0) - 0.16 * (plank == 2), ("boat_green",), normal=FACADE_NORMAL,
                height=standing(canvas, foot))
    paint_ramps(canvas, chipped, 0.5 - 0.2 * across, WEATHERED, 0.7, normal=FACADE_NORMAL, height=standing(canvas, foot))
    posts = (box(canvas, x0, front_top - 1, x0 + 2, foot - 1) | box(canvas, x1 - 2, front_top - 1, x1, foot - 1))
    posts &= ~((canvas.ys > foot - 3) & ((canvas.xs == x0) | (canvas.xs == x1)))
    paint_ramps(canvas, posts, 0.78 - 0.32 * (canvas.xs > np.where(canvas.xs < 16, x0 + 1, x1 - 1)) - 0.2 * across, ("boat_green",),
                normal=FACADE_NORMAL, height=standing(canvas, foot))
    caps = box(canvas, x0, front_top - 2, x0 + 2, front_top - 2) | box(canvas, x1 - 2, front_top - 2, x1, front_top - 2)
    canvas.paint(caps, RAMPS["boat_green"][4], normal=UP, height=12)
    outline(canvas, rims | front | posts | caps)
    dome = ellipse(canvas, 15.5, front_top - 5, 12.5, 6.5)[0] & (fbm(canvas, 4, 4, 1304) > 0.3)
    dome &= canvas.ys < front_top
    foliage = leafage(canvas, dome, 0.56 - 0.16 * (canvas.xs > 18), 1305, ("leaf", "fen_warm"), standing(canvas, foot), (2.8, 2.4))
    heads = np.zeros(canvas.xs.shape, bool)
    outline(canvas, foliage)
    for head_x, head_y in ((7, front_top - 8), (12, front_top - 12), (18, front_top - 13), (23, front_top - 10), (26, front_top - 5),
                           (10, front_top - 4), (15, front_top - 7), (20, front_top - 4)):
        canvas.paint(box(canvas, head_x, head_y + 2, head_x, head_y + 3), RAMPS["fen"][3], normal=UP, height=16)
        head = geranium_head(canvas, head_x + 0.5, head_y + 0.5, standing(canvas, foot) + 2)
        outline(canvas, head)
        heads |= head
    for root_x, length, sway in ((7, 6, -1.0), (17, 8, 1.0), (24, 5, 1.0)):
        trailing_ivy(canvas, root_x, front_top, length, sway, rng)
    finish(canvas, foot)


def crate(canvas, x0, x1, front_bottom, rise, depth, base_z, seed, mark=False):
    """Une caisse de sapin clouée : trois planches en façade, deux tasseaux d'angle, le couvercle de planches en long et
    ses clous ; `mark` : un losange passé au pochoir. Rend son masque."""
    front_top = front_bottom - rise + 1
    tone = 0.08 * (np.random.default_rng(seed).uniform() - 0.5)
    across = (canvas.xs - x0) / (x1 - x0)
    grain = 0.12 * (fbm(canvas, 7, 1, seed) - 0.5)
    front = box(canvas, x0, front_top, x1, front_bottom)
    plank = (canvas.ys - front_top) % 3
    value = 0.62 + tone - 0.2 * across + grain + 0.1 * (plank == 0) - 0.22 * (plank == 2)
    height = np.clip(front_bottom - canvas.ys + base_z, 0, 255)
    paint_ramps(canvas, front, value, ("oak", "sandstone"), 0.25, normal=FACADE_NORMAL, height=height)
    battens = front & ((canvas.xs <= x0 + 1) | (canvas.xs >= x1 - 1))
    paint_ramps(canvas, battens, 0.5 + tone - 0.25 * (canvas.xs >= x1 - 1) + 0.15 * (canvas.xs == x0), ("oak",), normal=FACADE_NORMAL, height=height)
    lid = box(canvas, x0, front_top - depth, x1, front_top - 1)
    board = (canvas.ys - front_top + depth) % 3
    paint_ramps(canvas, lid, 0.8 + tone - 0.14 * across + grain - 0.2 * (board == 2), ("oak", "sandstone"), 0.2, normal=UP, height=base_z + rise)
    for nail_x in (x0 + 1, x1 - 1):
        for nail_y in (front_top + 1, front_bottom - 1, front_top - depth + 1, front_top - 2):
            dot(canvas, nail_x, nail_y, RAMPS["iron"][2])
    if mark:                                                                                 # le pochoir : un losange, son point
        centre_x, centre_y = (x0 + x1) / 2, (front_top + front_bottom) / 2
        ring = np.abs(canvas.xs + 0.5 - centre_x) + np.abs(canvas.ys + 0.5 - centre_y)
        stencil = ((np.abs(ring - 3.2) < 0.55) & (np.abs(canvas.ys + 0.5 - centre_y) > 0.6)) | (ring < 0.8)
        canvas.paint(stencil & front, RAMPS["shutter_red"][1])
    outline(canvas, front | lid)
    return front | lid


def crates_stack(canvas):
    """Des caisses empilées contre une façade : deux au sol, une par-dessus marquée au pochoir, et un sac de jute plein
    qui s'affaisse contre elles."""
    foot = foot_row(canvas)
    contact_shadow(canvas, ellipse(canvas, 16, foot - 1, 15, 2.6)[0], alpha=100)
    crate(canvas, 15, 28, foot - 3, 9, 9, 0, 1402)
    crate(canvas, 2, 14, foot - 1, 9, 9, 0, 1403)
    crate(canvas, 7, 20, foot - 11, 9, 9, 9, 1404, mark=True)
    body, major, minor = ellipse(canvas, 25, foot - 6.5, 5.5, 7)
    body &= canvas.ys <= foot
    value = 0.62 - 0.28 * (major + minor) / 2 + 0.07 * weave(canvas) - 0.15 * (np.abs(major - 0.35 * minor + 0.1) < 0.08)
    paint_ramps(canvas, body, value, ("straw", "ochre"), 0.5, normal=dome_normal(major, minor), height=standing(canvas, foot))
    flap, major, minor = ellipse(canvas, 24, foot - 13.5, 4.5, 2.6, -0.3)
    paint_ramps(canvas, flap, 0.75 - 0.3 * minor + 0.07 * weave(canvas), ("straw", "ochre"), 0.5, normal=UP, height=14)
    canvas.paint(flap & (minor > 0.55), RAMPS["work_brown"][2])
    outline(canvas, body | flap)
    finish(canvas, foot)


# ---------------------------------------------------------------- les trouvailles des îlots secrets

def skep_hive(canvas):
    """La ruche de paille tressée en cloche, coiffée de son capuchon, sur sa petite planche à deux piquets dans l'herbe ;
    ses abeilles autour."""
    rng = np.random.default_rng(1501)
    foot = foot_row(canvas)
    plank_top = hive_stand(canvas, 6, 26, foot - 1)
    skep(canvas, 16, plank_top, 7.6, 18, 1502, hackle=True)
    grass_blades(canvas, 3, 29, foot, 9, 7, rng)
    finish(canvas, foot)
    flight = [(5, plank_top - 9), (27, plank_top - 14), (22, plank_top - 27), (9, plank_top - 22), (28, plank_top - 2), (3, plank_top - 1)]
    bees(canvas, rng, flight, len(flight))


def big_nest(canvas):
    """Un grand nid de cygne au sol, dans l'herbe : une couronne de roseaux secs entrelacés, des brins qui dépassent, le
    creux garni de duvet, quatre œufs bleu pâle et une plume blanche sur le bord."""
    rng = np.random.default_rng(1601)
    foot = foot_row(canvas)
    centre_x, centre_y = 16, foot - 7
    grass_blades(canvas, 3, 29, foot - 12, 8, 6, rng, 0.0)                                  # l'herbe derrière le nid
    contact_shadow(canvas, ellipse(canvas, centre_x + 1, centre_y + 1.5, 14.5, 6.5)[0], alpha=110)
    outer, major, minor = ellipse(canvas, centre_x, centre_y, 13.5, 6.5)
    radial = np.hypot(major, minor)
    rim = outer & (radial > 0.5)
    band = np.clip((radial - 0.5) / 0.5, 0, 1)
    bulge = (band - 0.5) * 2
    direction_x, direction_y = major / np.maximum(radial, 0.01), minor / np.maximum(radial, 0.01)
    lit = shade(bulge * direction_x, bulge * direction_y, np.sqrt(np.clip(1 - bulge ** 2, 0.05, 1)))
    angle = np.arctan2(minor, major)
    twist = np.sin(angle * 22 + radial * 9 + 3 * noise_2d(canvas, 3, 3, 1602))
    value = 0.2 + 0.6 * lit + 0.14 * twist + 0.06 * (noise_2d(canvas, 1, 1, 1603) - 0.5)
    normal = np.stack([bulge * direction_x, bulge * direction_y, np.sqrt(np.clip(1 - bulge ** 2, 0.05, 1))], -1)
    paint_ramps(canvas, rim, value, ("straw", "fen_warm"), 0.25 + 0.4 * (noise_2d(canvas, 2, 2, 1604) > 0.6), normal=normal,
                height=np.clip(4 - 4 * np.abs(bulge), 1, 4))
    cup, major, minor = ellipse(canvas, centre_x, centre_y - 0.5, 7.4, 3.8)
    paint_ramps(canvas, cup, 0.18 + 0.22 * (minor > 0.2) * (major > -0.5) + 0.1 * (noise_2d(canvas, 1, 1, 1605) - 0.5), ("fen_earth",), normal=UP, height=1)
    fluff = cup & (noise_2d(canvas, 1, 1, 1606) > 0.72)                                    # le duvet qui garnit le creux
    canvas.paint(fluff, to_ramp(0.55 + 0.25 * (minor > 0), RAMPS["linen"]))
    straws = np.zeros(canvas.xs.shape, bool)
    for _ in range(11):                                                                     # les brins qui dépassent
        turn = rng.uniform(0, 2 * np.pi)
        start = (centre_x + np.cos(turn) * 10, centre_y + np.sin(turn) * 4.6)
        reach = rng.uniform(4, 7)
        end = (start[0] + np.cos(turn + rng.uniform(-0.6, 0.6)) * reach, start[1] + np.sin(turn) * reach * 0.5 - rng.uniform(0, 1.5))
        straw, along = stroke(canvas, bezier(start, ((start[0] + end[0]) / 2, (start[1] + end[1]) / 2 - 0.5), end, 12), 1.0)
        canvas.paint(straw, to_ramp(0.75 - 0.3 * along - 0.25 * (np.sin(turn) > 0.3), RAMPS["straw"]), normal=UP, height=3)
        straws |= straw
    eggs = np.zeros(canvas.xs.shape, bool)
    for egg_x, egg_y, tilt in ((14, centre_y - 2.2, -0.3), (19.2, centre_y - 1.8, 0.3), (11.5, centre_y + 0.2, 0.2), (16.8, centre_y + 0.8, -0.2)):
        egg, major, minor = ellipse(canvas, egg_x, egg_y, 2.5, 1.9, tilt)                   # de derrière vers devant
        value = 0.78 - 0.36 * (major + minor) / 2
        paint_ramps(canvas, egg, value, ("chalk_cool", "fall"), 0.7, normal=dome_normal(major, minor), height=4)
        dot(canvas, int(egg_x - 1), int(egg_y - 1), RAMPS["chalk_cool"][6])
        outline(canvas, egg)
        eggs |= egg
    path = bezier((20.5, centre_y + 5), (25, centre_y + 4), (29, centre_y - 0.5), 24)
    vane, vane_along = stroke(canvas, path[4:], 3.8, 1.2)
    quill, along = stroke(canvas, path, 1.0)
    barbs = (canvas.xs - canvas.ys) % 2 == 0
    canvas.paint(vane, to_ramp(0.92 - 0.3 * (canvas.ys > centre_y + 3 - (canvas.xs - 21) * 0.6) - 0.08 * barbs, RAMPS["whitewash"]), normal=UP, height=4)
    canvas.paint(quill & (along < 0.9), RAMPS["chalk_warm"][2], normal=UP, height=4)
    outline(canvas, outer | straws | vane | quill)
    grass_blades(canvas, 4, 28, foot, 7, 5, rng, 0.08)                                      # et devant
    finish(canvas, foot)


def mossy_chest(canvas):
    """Le vieux coffre de chêne ferré, oublié sur l'îlot : couvercle bombé couvert de mousse, entrouvert ; dans la fente,
    une lueur dorée ; ses pentures, ses équerres, sa serrure et son moraillon qui pend."""
    rng = np.random.default_rng(1701)
    foot = foot_row(canvas)
    x0, x1 = 5, 26
    box_top, gap_top, lid_front, lid_top = foot - 11, foot - 14, foot - 18, foot - 29
    contact_shadow(canvas, ellipse(canvas, 16.5, foot - 0.5, 14, 2.4)[0], alpha=110)
    across = (canvas.xs - x0) / (x1 - x0)
    grain = 0.12 * (fbm(canvas, 9, 1, 1702) - 0.5)
    front = box(canvas, x0, box_top, x1, foot - 1)
    plank = (canvas.ys - box_top) % 4
    paint_ramps(canvas, front, 0.5 - 0.2 * across + grain + 0.1 * (plank == 0) - 0.2 * (plank == 3), WEATHERED, 0.35,
                normal=FACADE_NORMAL, height=standing(canvas, foot))
    gap = box(canvas, x0 + 1, gap_top + 1, x1 - 1, box_top - 1)
    glow = 1 - np.abs(canvas.xs + 0.5 - 16) / 11
    canvas.paint(gap, to_ramp(0.45 + 0.6 * glow - 0.2 * (canvas.ys == gap_top + 1), RAMPS["lamp"]))
    lid_face = box(canvas, x0 - 1, lid_front, x1 + 1, gap_top)
    paint_ramps(canvas, lid_face, 0.42 - 0.18 * across + grain, WEATHERED, 0.35, normal=FACADE_NORMAL, height=15)
    lid = box(canvas, x0 - 1, lid_top, x1 + 1, lid_front - 1)
    slope = (canvas.ys - lid_top) / (lid_front - lid_top)                                   # 0 au faîte, 1 au bord de devant
    curve = np.sqrt(np.clip(1 - (canvas.xs + 0.5 - 15.5) ** 2 / 12.5 ** 2, 0, 1))
    lid &= ~(((canvas.ys < lid_top + 1) & (curve < 0.62)) | ((canvas.ys < lid_top + 2) & (curve < 0.4)))
    paint_ramps(canvas, lid, 0.74 - 0.3 * slope - 0.16 * across + grain - 0.14 * ((canvas.ys - lid_top) % 3 == 2), WEATHERED, 0.3,
                normal=np.stack([np.zeros_like(slope), slope * 0.8, 1 - slope * 0.4], -1), height=np.clip(16 + 3 * (1 - slope), 0, 255))
    warm = (lid_face & (canvas.ys == gap_top)) | (front & (canvas.ys == box_top))         # la lueur sur les bords de la fente
    canvas.paint(warm & (glow > 0.25), to_ramp(0.25 + 0.5 * glow, RAMPS["lamp"]))
    straps = ((canvas.xs >= x0 + 3) & (canvas.xs <= x0 + 4)) | ((canvas.xs >= x1 - 4) & (canvas.xs <= x1 - 3))
    iron = straps & (front | lid_face | lid)
    iron |= box(canvas, x0, foot - 3, x0 + 2, foot - 1) | box(canvas, x1 - 2, foot - 3, x1, foot - 1)
    canvas.paint(iron, to_ramp(0.75 - 0.3 * across - 0.3 * (canvas.ys > box_top) + 0.2 * (canvas.ys < lid_front), RAMPS["iron"]))
    canvas.paint(iron & ((canvas.ys - lid_top) % 3 == 1) & (canvas.xs % 2 == 0), RAMPS["slate"][4])         # les rivets
    lock = box(canvas, 14, box_top + 1, 17, box_top + 4)
    canvas.paint(lock, to_ramp(0.7 - 0.3 * (canvas.xs > 15), RAMPS["slate"]))
    dot(canvas, 15, box_top + 3, RAMPS["cave_dark"][0])
    hasp = box(canvas, 15, gap_top - 1, 16, box_top - 1)
    canvas.paint(hasp, to_ramp(0.6 - 0.3 * (canvas.xs == 16), RAMPS["slate"]))
    chest = front | lid_face | lid | gap
    moss = chest & ~gap & (((fbm(canvas, 6, 4, 1703) > 0.56) & (canvas.ys < lid_front + 1)) | ((fbm(canvas, 5, 3, 1704) > 0.58) & (canvas.ys > foot - 5)))
    moss |= lid & (canvas.ys < lid_top + 3) & (fbm(canvas, 4, 2, 1705) > 0.5)
    moss &= ~(iron & (fbm(canvas, 3, 3, 1707) < 0.6))
    speckle = ((canvas.xs * 3 + canvas.ys * 5) % 4 == 0)
    paint_ramps(canvas, moss, 0.55 - 0.2 * across - 0.15 * (canvas.ys > box_top) + 0.12 * speckle, MOSS, noise_2d(canvas, 2, 2, 1706),
                normal=UP, height=standing(canvas, foot) + 1)
    darken(canvas, shift(moss, 1, 0) & ~moss & chest & ~gap)
    outline(canvas, chest | hasp)
    for glint_x in (11, 20):                                                                 # deux éclats d'or dans la fente
        dot(canvas, glint_x, box_top - 2, RAMPS["lamp"][4])
    grass_blades(canvas, 3, 8, foot, 2, 5, rng, 0.08)
    grass_blades(canvas, 24, 29, foot, 3, 5, rng, 0.08)
    finish(canvas, foot)


def upturned_boat(canvas):
    """Une vieille barque à fond plat retournée dans les herbes hautes : son fond de planches en long, goudronné, qui
    s'écaille sur le bois gris ; son flanc à clins ; ses bouts relevés la font reposer sur eux, et sous son plat-bord de
    chêne, au milieu, on voit le noir du dedans. Une rame posée contre elle."""
    rng = np.random.default_rng(1801)
    foot = foot_row(canvas)
    centre_x, half_length, ground_y = 32, 25.5, foot - 8                                   # l'axe de la barque au sol
    grass_blades(canvas, 4, 60, ground_y - 6, 26, 14, rng, 0.02)                            # l'herbe derrière
    along = (canvas.xs + 0.5 - centre_x) / half_length
    rounded = np.sqrt(np.clip(1 - np.abs(along) ** 12, 0, 1))
    lift = 8 * (1 - 0.35 * np.abs(along) ** 4) * rounded                                    # le fond relevé vers les bouts
    half_wide = 7.5 * (1 - 0.38 * np.abs(along) ** 2.5) * rounded                           # plus large au milieu
    half_bottom = np.maximum(half_wide - 2, 0)
    inside = np.abs(along) < 1
    sheer = 2.6 * np.clip(1 - along ** 2, 0, 1)                                           # le tonture : le milieu levé du sol
    top_edge, chine = ground_y - half_bottom - lift - sheer, ground_y + half_bottom - lift - sheer
    gunwale, ground = ground_y + half_wide - sheer, ground_y + half_wide
    bottom = inside & (canvas.ys >= top_edge) & (canvas.ys < chine)
    flank = inside & (canvas.ys >= chine) & (canvas.ys <= gunwale)
    under = inside & (canvas.ys > gunwale) & (canvas.ys <= ground) & (np.abs(along) < 0.9)
    contact_shadow(canvas, ellipse(canvas, centre_x + 2, ground_y + 6, 27, 3)[0], alpha=110)
    canvas.paint(under, to_ramp(0.2 + 0.3 * (canvas.ys > ground - 1), RAMPS["cave_dark"]))
    flaked = noise_2d(canvas, 7, 1.5, 1802) + 0.35 * (noise_2d(canvas, 2, 1, 1803) - 0.5) > 0.64
    planks = (canvas.ys - top_edge) % 3 < 1
    value = 0.62 - 0.12 * along - 0.3 * planks + 0.22 * (canvas.ys < top_edge + 1.5)
    paint_ramps(canvas, bottom, value, ("tar",), normal=UP, height=np.clip(lift, 1, 255))
    paint_ramps(canvas, bottom & flaked, value + 0.1, ("sandstone", "wood"), 0.3, normal=UP, height=np.clip(lift, 1, 255))
    transoms = bottom & (np.abs(along) > 0.93)                                             # les tablettes des bouts carrés
    paint_ramps(canvas, transoms, 0.6 - 0.2 * (along > 0) - 0.15 * planks, WEATHERED, 0.5, normal=UP, height=np.clip(lift, 1, 255))
    depth = (canvas.ys - chine) / np.maximum(gunwale - chine, 1)
    strake = (canvas.ys - chine) % 3.5 < 1
    value = 0.34 - 0.2 * depth - 0.16 * strake - 0.1 * along + 0.3 * (canvas.ys < chine + 1)
    paint_ramps(canvas, flank, value, ("tar",), normal=FACADE_NORMAL, height=standing(canvas, ground))
    paint_ramps(canvas, flank & flaked & ~strake, value + 0.12, ("wood", "sandstone"), 0.4, normal=FACADE_NORMAL, height=standing(canvas, ground))
    rail = flank & (canvas.ys > gunwale - 2)
    paint_ramps(canvas, rail, 0.74 - 0.18 * along - 0.2 * (canvas.ys > gunwale - 1), ("oak",), normal=FACADE_NORMAL, height=standing(canvas, ground))
    canvas.paint(bottom & (canvas.ys < top_edge + 1) & (noise_2d(canvas, 1, 1, 1804) > 0.4) & ~flaked, RAMPS["slate"][4])   # le goudron qui luit
    outline(canvas, bottom | flank | under)
    oar(canvas, (16, foot + 2), (47, foot - 15), "boat_blue")
    grass_blades(canvas, 3, 24, foot + 2, 11, 10, rng, 0.1)                                # et devant, qui cachent ses bouts
    grass_blades(canvas, 40, 61, foot + 2, 11, 10, rng, 0.1)
    grass_blades(canvas, 24, 40, foot + 2, 4, 6, rng, 0.1)
    finish(canvas, foot)


PIECES = [
    object_piece("marsh_barrels", 1, 2, barrels),
    object_piece("marsh_handcart", 2, 2, handcart),
    object_piece("marsh_bench", 1, 2, bench),
    object_piece("marsh_flower_tub", 1, 2, flower_tub),
    object_piece("marsh_crates_stack", 1, 2, crates_stack),
    object_piece("marsh_skep_hive", 1, 2, skep_hive),
    object_piece("marsh_big_nest", 1, 1, big_nest),
    object_piece("marsh_mossy_chest", 1, 2, mossy_chest),
    object_piece("marsh_upturned_boat", 2, 2, upturned_boat),
]
