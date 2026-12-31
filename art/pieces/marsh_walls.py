"""Le reste de l'enceinte du marais (lot 5, tâche 34, D27) : ce que la porte témoin (marsh_ramparts.py) ne montrait pas.

Le mur est un relief de 3 cases (WALL_FACE_CELLS). La vue de trois quarts n'en montre que deux choses : la face tournée
vers le sud, et le dessus. D'où deux sortes de pièces.

- La colonne du dedans (`marsh_curtain_inner_<ouest><est>_<tirage>`) : la face d'un mur du nord, vue de la ville. La
  même brique que la courtine du front sud, son pied sec sur le pavé (un socle de pierre, ni algues ni mousse) ; son
  dessus retourné, la couvertine du parapet au nord, côté fossé, la lèvre d'herbe au sud, au-dessus de la face.
- Le dessus seul (`marsh_wall_top_<nom>`), une case relevée de 3 cases par son motif (`haut`, src/rendu/pose.js) : les
  murs de l'ouest et de l'est, dont la face, tournée vers l'est ou l'ouest, n'a pas de largeur à l'écran, et les angles
  rentrants des redans. Chaque dessus se peint par la distance au fossé et à la ville de son voisinage : la couvertine
  le long du fossé, la lèvre d'herbe le long de la ville, le chemin de ronde à mi-chemin. Une distance de Tchebychev
  (la plus grande des deux), pour que la couvertine fasse un angle droit au coin d'un redan.
- Depuis D29 (une tour par coin), les angles saillants sans tour : les dessus de leur coin, et les deux colonnes du
  bout d'un front du fossé (`marsh_curtain_<end|turn>_<w|e>`), dont le dessus tourne le chemin de ronde.
"""
import numpy as np
from kit.canvas import darken, fbm, noise_2d, to_ramp
from kit.charter import CELL, RAMPS
from kit.finish import WARM, finish
from kit.house_parts import FACADE_NORMAL, UP
from pieces import Piece
from pieces.marsh_gates import gate_lantern, lantern_lamp
from pieces.marsh_ramparts import (BOND, COLUMN_CELLS, COURSE, DETAIL_SPAN, DETAILS, FACE, JOINT_SEEDS, PLINTH_TOP,
                                   CRACK, STRING_LOW, TOP, ivy, paint_bricks, paint_face, seam_weight, stair_crack,
                                   stone_band)
from pieces.marsh_wall_walk import FAR, paint_walk

SOCLE_TOP = 10                       # le socle de pierre sèche au pied d'une face du dedans, en points


def paint_inner_face(canvas, west, east, weight):
    """La face d'un mur vue de la ville : le socle de pierre sèche sur le pavé, la brique jusqu'à la lèvre d'herbe du
    dessus (le parapet et son cordon sont de l'autre côté, sur le fossé) ; la poussière du pavé sur les premiers rangs,
    les coulures du haut."""
    up = canvas.height_px - 1 - canvas.ys
    xs = canvas.xs
    face = up < FACE
    socle = face & (up < SOCLE_TOP)
    socle_values = [0.44, 0.52, 0.58, 0.62, 0.64, 0.66, 0.68, 0.52, 0.84, 0.92]     # arrondi en haut, son ombre dessous
    stone_band(canvas, socle, up, socle_values, socle & ((xs + 4) % BOND == BOND - 1) & (up < SOCLE_TOP - 3),
               west, east, weight)
    bricks = face & (up >= SOCLE_TOP)
    paint_bricks(canvas, bricks, up, west, east, SOCLE_TOP, weight, [RAMPS["brick_yellow"], RAMPS["brick_rose"]])
    dust = fbm(canvas, 10, 12, JOINT_SEEDS[west] + 41)
    darken(canvas, bricks & (up < SOCLE_TOP + 3 * COURSE) & (dust * 14 > up - SOCLE_TOP), (0.92, 0.9, 0.88))
    streaks = fbm(canvas, 6, 48, JOINT_SEEDS[east] + 13, octaves=3)
    darken(canvas, bricks & (up > SOCLE_TOP + 12) & (up < FACE - 2) & (streaks > 0.62), (0.9, 0.88, 0.94))
    return face, up


def paint_top_reversed(canvas, west, east, weight, seed):
    """Le dessus d'un mur du nord vu de la ville (D30) : le parapet crénelé au nord, sur le fossé, les dalles, le muret
    au sud, au-dessus de la face, dont il prolonge la brique."""
    bricks = lambda mask, up: paint_bricks(canvas, mask, up, west, east, SOCLE_TOP, weight,
                                           [RAMPS["brick_yellow"], RAMPS["brick_rose"]])
    paint_walk(canvas, TOP, [(-FAR, -FAR, FAR, 0)], [(-FAR, TOP, FAR, FAR)], FACE, bricks, seed)


def repair(canvas, up, rng):
    """Un rapiéçage : 3 à 5 rangs de briques refaites, plus claires, en escalier d'un rang à l'autre (le cahier : « les
    briques plus claires des réparations ») — le quatrième tirage du côté ville, qui n'a ni fente de tir ni anneau."""
    low, high = DETAIL_SPAN
    first = SOCLE_TOP + COURSE * int(rng.integers(4, 9))
    courses = int(rng.integers(3, 6))
    step = 2 * (((up - first) // COURSE) % 2)
    patch = ((up >= first) & (up < first + courses * COURSE) & (canvas.xs >= low + step) & (canvas.xs < high - 2 + step)
             & (canvas.ys >= TOP) & (canvas.rgba[..., 3] > 0))
    canvas.rgba[patch, :3] = np.clip(canvas.rgba[patch, :3].astype(float) * (1.22, 1.15, 1.04), 0, 255).astype(np.uint8)


INNER_DETAILS = DETAILS[:3] + (repair,)   # pas de fente de tir ni d'anneau d'amarrage côté ville : un rapiéçage


def inner_curtain(west, east, draw):
    """La colonne du dedans pour un joint ouest `west`, un joint est `east` (0 ou 1) et le tirage `draw`."""
    def paint(canvas):
        weight = seam_weight(canvas.xs)
        face, up = paint_inner_face(canvas, west, east, weight)
        paint_top_reversed(canvas, west, east, weight, 700 + 10 * draw + 4 * west + 2 * east)
        if INNER_DETAILS[draw]:
            INNER_DETAILS[draw](canvas, up, np.random.default_rng(700 + 10 * draw + 4 * west + 2 * east))
        finish(canvas, canvas.height_px, warmth=0.06, coolness=0.1, contact=2)
    return paint


def paint_wall_top(canvas, moat, town, seed=JOINT_SEEDS[0]):
    """Un dessus de mur, dont le voisinage met le fossé dans les rectangles `moat` et la ville dans `town` (D30)."""
    weight = seam_weight(canvas.xs)
    bricks = lambda mask, up: paint_bricks(canvas, mask, up, 0, 0, PLINTH_TOP, weight,
                                           [RAMPS["brick_yellow"], RAMPS["brick_rose"]])
    paint_walk(canvas, canvas.height_px, moat, town, FACE, bricks, seed)


def wall_top(moat, town):
    """Un dessus de mur d'une case. La chaleur du haut d'un objet (kit.finish), uniforme : le dégradé de finish(),
    repris à chaque case d'une file de dessus, y peindrait des bandes. Celle du dessus d'une colonne de courtine, à 9
    dixièmes de sa hauteur."""
    def paint(canvas):
        paint_wall_top(canvas, moat, town)
        opaque = canvas.rgba[..., 3] > 0
        rgb = canvas.rgba[opaque, :3].astype(float)
        canvas.rgba[opaque, :3] = np.round(np.clip(rgb + (WARM - rgb) * 0.054, 0, 255)).astype(np.uint8)
    return paint


def inner_elbow(moat, town):
    """La colonne du dedans au coude d'un redan, où le mur de l'ouest ou de l'est tombe sur la face d'un mur du nord :
    sa face est celle de la colonne ordinaire aux joints de matière 0, sans détail ; son dessus, peint comme un dessus
    de mur sur ses deux cases, continue le chemin de ronde qui arrive du nord."""
    def paint(canvas):
        paint_inner_face(canvas, 0, 0, seam_weight(canvas.xs))
        flat = type(canvas)(canvas.width_px / CELL, TOP / CELL)
        paint_wall_top(flat, moat, town)
        for layer in ("rgba", "normal", "height", "relief", "occupied"):
            getattr(canvas, layer)[:TOP] = getattr(flat, layer)
        finish(canvas, canvas.height_px, warmth=0.06, coolness=0.1, contact=2)
    return paint


# La porte du nord vue de la ville (tâche 35), en points depuis le milieu de son pied : une arche surbaissée sur les 2
# cases du passage, cerclée de pierre.
NORTH_ARCH_HALF, NORTH_ARCH_SPRING, NORTH_ARCH_RISE = 25, 36, 16     # demi-portée, naissance, flèche
NORTH_VOUSSOIR = 6                   # l'épaisseur de l'arc de pierre
NORTH_VOUSSOIRS = 6                  # les claveaux d'un quart d'arc, la clé comprise
NORTH_LANTERN = (22, 73)             # sa lanterne (lot 8, D33) : le cœur de la vitre depuis le milieu du pied, à droite de
                                     # l'arche, entre la fissure et la tour de l'est, à laquelle tient sa potence


def gate_north(canvas):
    """La porte du nord vue de la ville : la face du dedans aux joints de matière 0 sur les 2 cases du passage, son
    dessus qui continue le chemin de ronde, une arche surbaissée cerclée de pierre. L'arche est vide : le sol du
    passage, assombri par l'ombre de sa voûte (un tapis, art/maps/ramparts.py), et le héros qui la passe s'y voient. En
    trois quarts, tout ce que l'on voit par l'arche du mur sud d'une voûte est son sol."""
    weight = np.zeros(canvas.xs.shape)
    face, up = paint_inner_face(canvas, 0, 0, weight)
    paint_top_reversed(canvas, 0, 0, weight, 761)
    across = np.abs(canvas.xs + 0.5 - canvas.width_px / 2)

    def inside(grow):
        half, rise = NORTH_ARCH_HALF + grow, NORTH_ARCH_RISE + grow
        return face & (across < half) & (up < NORTH_ARCH_SPRING + rise * np.sqrt(np.clip(1 - (across / half) ** 2, 0, 1)))
    opening = inside(0)
    ring = inside(NORTH_VOUSSOIR) & ~opening
    turn = np.arctan2(np.maximum(up - NORTH_ARCH_SPRING, 0) * NORTH_ARCH_HALF / NORTH_ARCH_RISE, across) / (np.pi / 2)
    on_curve = up >= NORTH_ARCH_SPRING
    joint = np.where(on_curve, (turn * (NORTH_VOUSSOIRS - 0.5)) % 1 < 0.14, up % 8 == 7)
    grain = noise_2d(canvas, 3, 3, JOINT_SEEDS[0] + 37)
    value = 0.66 + 0.06 * (grain - 0.5) - 0.2 * joint + 0.1 * (on_curve & (turn > 1 - 0.5 / NORTH_VOUSSOIRS))   # la clé
    value = np.where(inside(1.5) & ~opening, 0.3, value)                    # le cerne de l'intrados
    canvas.paint(ring, to_ramp(value, RAMPS["stone"]), normal=FACADE_NORMAL, height=up + 1)
    # D30 : la patine de la porte du nord, au pied sec sur le pavé : du lierre qui pend du muret sur le côté ouest de
    # l'arche, une fissure en escalier au-dessus de son côté est.
    patina = np.random.default_rng(769)
    ivy(canvas, up, patina)
    crack = stair_crack(canvas.xs, up, 47.0, int((NORTH_ARCH_SPRING + NORTH_ARCH_RISE + NORTH_VOUSSOIR + 2) // COURSE), 6, patina)
    canvas.paint(face & crack & ~ring, np.array(CRACK), normal=FACADE_NORMAL, height=up + 1)
    gate_lantern(canvas, canvas.width_px // 2 + NORTH_LANTERN[0], canvas.height_px - NORTH_LANTERN[1], canvas.height_px, side=1)
    finish(canvas, canvas.height_px, warmth=0.06, coolness=0.1, contact=2)
    canvas.rgba[opening] = 0
    canvas.normal[opening], canvas.height[opening] = 0, 0
    canvas.relief[opening] = canvas.occupied[opening] = False


# Les dessus, en points depuis le coin haut gauche de la case. Un mur a 2 cases d'épaisseur : le bord opposé au fossé
# donne sur la ville deux cases plus loin, et inversement. Les dessus de l'est et les angles du sud-est en sont les
# miroirs (le motif les retourne, levels/marsh/tileset.js).
INF = float(FAR)
TOPS = {
    "moat": ([(-INF, -INF, 0, INF)], [(2 * CELL, -INF, INF, INF)]),                       # mur de l'ouest, côté fossé
    "town": ([(2 * CELL, -INF, INF, INF)], [(-INF, -INF, 0, INF)]),                       # mur de l'est, côté ville
    "town_n": ([(CELL, 2 * CELL, INF, INF)], [(-INF, -INF, INF, 0), (-INF, -INF, -CELL, INF)]),   # angle rentrant, rang nord
    "town_nw": ([(2 * CELL, 2 * CELL, INF, INF)], [(-INF, -INF, INF, 0), (-INF, -INF, 0, INF)]),  # angle rentrant, coin de ville
    "moat_corner": ([(-INF, CELL, 0, INF)], [(-INF, -INF, INF, -CELL), (2 * CELL, -INF, INF, INF)]),  # angle rentrant, coin du fossé
    # Les angles saillants sans tour (D29), au bout nord d'un mur : le coin du fossé (celui de l'ouest), sa voisine du
    # rang nord et celle du rang suivant, qui ne touche la ville que par un coin. Ces deux-là, côté ville du mur,
    # sont peintes pour le mur de l'est, à l'endroit comme son côté ville ; à l'ouest, retournées comme lui.
    "moat_nw": ([(-INF, -INF, INF, 0), (-INF, -INF, 0, INF)], [(2 * CELL, 2 * CELL, INF, INF)]),
    "moat_n": ([(-INF, -INF, INF, 0), (2 * CELL, -INF, INF, INF)], [(-INF, 2 * CELL, 0, INF)]),
    "town_corner": ([(-INF, -INF, INF, -CELL), (2 * CELL, -INF, INF, INF)], [(-INF, CELL, 0, INF)]),
}

# Les coudes, en points depuis le coin haut gauche du dessus de la colonne (ses deux cases) : la ville au sud, sous la
# face, et sur le côté où elle touche le mur qui arrive du nord ; le fossé au coin nord, de l'autre côté de ce mur.
ELBOWS = {
    "corner_nw": ([(-INF, -INF, 0, 0)], [(2 * CELL, -INF, INF, INF), (-INF, 2 * CELL, INF, INF)]),
    "corner_ne": ([(CELL, -INF, INF, 0)], [(-INF, -INF, -CELL, INF), (-INF, 2 * CELL, INF, INF)]),
    "lip_e": ([(-INF, -INF, -CELL, 0)], [(CELL, -INF, INF, INF), (-INF, 2 * CELL, INF, INF)]),
    "lip_w": ([(2 * CELL, -INF, INF, 0)], [(-INF, -INF, 0, INF), (-INF, 2 * CELL, INF, INF)]),
}

# Les bouts d'un front du fossé à un angle saillant sans tour (D29), en points depuis le coin haut gauche du dessus de
# la colonne (ses deux cases) : le fossé au sud, sous la face, et du côté du bout ; la ville au nord, au-delà du mur
# qui monte de l'angle. Le bout (end) a le fossé sur son côté ; le coude (turn) est sa voisine. Une colonne sous un
# dessus retourné (le côté est d'un mur, levels/marsh/tileset.js) a son dessus peint retourné lui aussi : à chaque
# raccord, les deux côtés lisent la même colonne du bruit (kit.canvas.noise_2d, périodique sur la case).
END_TOP = ([(-INF, -INF, 0, INF), (-INF, 2 * CELL, INF, INF)], [(2 * CELL, -INF, INF, 0)])    # le fossé à l'ouest
TURN_TOP = ([(2 * CELL, -INF, INF, INF), (-INF, 2 * CELL, INF, INF)], [(-INF, -INF, 0, 0)])   # la ville au nord-ouest
OUTER_ENDS = {"end_w": (END_TOP, False), "turn_w": (TURN_TOP, True), "turn_e": (TURN_TOP, False), "end_e": (END_TOP, True)}
QUOIN_WIDTHS = (11, 6)               # les pierres d'angle, longues et courtes tour à tour, deux rangs de briques de haut


def paint_quoins(canvas, up, east):
    """Les pierres d'angle sur l'arête d'un bout de front, entre le cordon du pied et celui du parapet : des blocs de
    pierre claire, chacun cerné de son joint, le haut un rien plus clair."""
    rise = up - PLINTH_TOP
    block = np.floor(rise / (2 * COURSE)).astype(int)
    from_edge = canvas.width_px - 1 - canvas.xs if east else canvas.xs
    width = np.where(block % 2 == 0, *QUOIN_WIDTHS)
    quoin = (rise >= 0) & (up < STRING_LOW) & (from_edge < width)
    joint = (rise % (2 * COURSE) == 2 * COURSE - 1) | (from_edge == width - 1)
    grain = noise_2d(canvas, 4, 4, JOINT_SEEDS[0] + 41)
    value = 0.66 + 0.08 * (grain - 0.5) + 0.06 * (rise % (2 * COURSE) == 2 * COURSE - 2) - 0.2 * joint
    canvas.paint(quoin, to_ramp(value, RAMPS["stone"]), normal=FACADE_NORMAL, height=up + 1)


def outer_end(name, top, mirrored):
    """Une colonne du bout d'un front du fossé : la face de la colonne ordinaire aux joints de matière 0, sans détail,
    les pierres d'angle sur l'arête du bout ; son dessus peint comme un dessus de mur sur ses deux cases, qui tourne
    le chemin de ronde vers le mur qui monte au nord."""
    def paint(canvas):
        _, up = paint_face(canvas, 0, 0, seam_weight(canvas.xs))
        if name.startswith("end_"):
            paint_quoins(canvas, up, name.endswith("_e"))
        flat = type(canvas)(canvas.width_px / CELL, TOP / CELL)
        paint_wall_top(flat, *top)
        if mirrored:
            flat.normal[..., 0] *= -1
        for layer in ("rgba", "normal", "height", "relief", "occupied"):
            getattr(canvas, layer)[:TOP] = getattr(flat, layer)[:, ::-1] if mirrored else getattr(flat, layer)
        finish(canvas, canvas.height_px, warmth=0.06, coolness=0.1, contact=3)
    return paint


PIECES = [Piece(f"marsh_curtain_inner_{west}{east}_{draw}", 1, COLUMN_CELLS, 0.5, COLUMN_CELLS, False,
                inner_curtain(west, east, draw))
          for west in (0, 1) for east in (0, 1) for draw in range(len(INNER_DETAILS))] + [
    Piece(f"marsh_wall_top_{name}", 1, 1, 0.5, 1, False, wall_top(moat, town)) for name, (moat, town) in TOPS.items()] + [
    Piece(f"marsh_curtain_inner_{name}", 1, COLUMN_CELLS, 0.5, COLUMN_CELLS, False, inner_elbow(moat, town))
    for name, (moat, town) in ELBOWS.items()] + [
    Piece(f"marsh_curtain_{name}", 1, COLUMN_CELLS, 0.5, COLUMN_CELLS, False, outer_end(name, top, mirrored))
    for name, (top, mirrored) in OUTER_ENDS.items()] + [
    Piece("marsh_gate_north", 2, COLUMN_CELLS, 1, COLUMN_CELLS, False, gate_north, lamp=lantern_lamp(NORTH_LANTERN))]
