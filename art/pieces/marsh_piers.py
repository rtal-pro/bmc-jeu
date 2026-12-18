"""Les ouvrages de bois du marais audomarois (lot 4, tâche 21 ; cahier : les grands pontons, les pontons de pêche, les
ponts du marais, les barques) et la bacôve, la barque noire à fond plat des maraîchers.

Le moteur pose un ouvrage comme le ponton de la côte (src/rendu/pose.js, `pont`) : une tuile par case et, pour le pont,
son garde-corps le long des bords où l'ouvrage s'arrête. Chaque tablier existe dans les deux sens : du nord au sud (les
lames en travers, le garde-corps debout à l'est et à l'ouest) et d'est en ouest (`_eo` : la même toile retournée sur sa
diagonale, que la lumière du nord-ouest ne change pas ; le garde-corps couché au nord et au sud). Deux façons de passer
l'eau (le fossé d'un potager se passe sur une levée de terre, D24) :
- le ponton : un plancher de larges lames grises d'un seul tenant d'une case à l'autre ; un longeron verdi d'algues
  borde seulement le côté qui donne dehors (une variante par côté, choisie par le moteur selon les cases voisines ;
  D23, Rodolphe : « pourquoi il y a des triples pontons ? »), sans rambarde (D23 : « c'est pas logique d'avoir juste la
  corde et que ce soit pas tenu ») ;
- le pont : un tablier de madriers bruns, ses poutres de rive goudronnées ; un garde-corps de bois à balustres, un
  poteau à chaque bout.
Et le bout du ponton de pêche : les dernières lames, la poutre de tête, une bitte d'amarrage et l'échelle qui descend
dans l'eau.
"""
import numpy as np
from kit.canvas import fbm, noise_2d, outline, to_ramp, to_ramps
from kit.charter import CELL, RAMPS
from kit.finish import finish
from kit.house_parts import FACADE_NORMAL, UP, box, dot
from kit.strokes import bezier, ellipse, stroke
from pieces import Piece

RAIL_W, RAIL_H, RAIL_FOOT = 0.25, 1.4, 1.36      # comme la rambarde de la côte (opal_pier.py)
RAIL_EO_H, RAIL_EO_FOOT = 0.75, 0.72              # la rambarde couchée le long d'un bord nord ou sud, en cases
GREY_WOOD = ("oak", "stone", "wet_chalk")         # le chêne grisé des pontons, lavé par la pluie
BRIDGE_WOOD = ("oak", "wood", "stone")


def planks(canvas, mask, plank, seed, woods, silver_range):
    """Des lames en travers : chacune sa teinte et son usure, un jour d'un point entre deux (transparent)."""
    row = (canvas.ys // plank).astype(int)
    within = (canvas.ys % plank).astype(int)
    gap = within == plank - 1
    rng = np.random.default_rng(seed)
    count = CELL // plank
    tone, silver = rng.uniform(-0.08, 0.08, count)[row % count], rng.uniform(*silver_range, count)[row % count]
    grain = fbm(canvas, 7, 1, seed + 1) - 0.5
    value = 0.56 + tone + 0.12 * grain + 0.1 * (within == 0) - 0.14 * (within == plank - 2)
    wood = mask & ~gap
    canvas.paint(wood, to_ramps(value, [RAMPS[name] for name in woods], silver + 0.15 * grain, steps=6, substeps=5), normal=UP, height=4)
    canvas.rgba[mask & gap, 3] = 0
    return wood, value, row


def pier_deck(west=False, east=False):
    """Le plancher du ponton : quatre lames grises par case, d'un bord à l'autre, une lame mousseuse ici et là ; un
    longeron verdi sur le côté ouest et/ou est quand l'ouvrage s'arrête là (`west`, `east`)."""
    def draw(canvas):
        beams = ((canvas.xs < 3) & west) | ((canvas.xs >= CELL - 3) & east)
        wood, value, row = planks(canvas, ~beams, 8, 901, GREY_WOOD, (0.35, 0.8))
        moss = wood & (fbm(canvas, 3, 2, 903) > 0.62) & (np.abs(canvas.xs + 0.5 - CELL / 2) > 8)
        canvas.paint(moss, to_ramp(0.3 + 0.3 * noise_2d(canvas, 1, 1, 904), RAMPS["algae"]))
        for nail_x in (5, CELL - 6):                                    # les clous sur les solives, sous chaque lame
            for plank in range(4):
                dot(canvas, nail_x, plank * 8 + 3, RAMPS["iron"][1])
        canvas.paint(beams, to_ramp(0.35 - 0.18 * (canvas.xs >= CELL - 3) + 0.05 * (noise_2d(canvas, 1, 3, 905) - 0.5),
                                    RAMPS["wood"]), normal=UP, height=3)
        canvas.paint(beams & (fbm(canvas, 2, 6, 906) > 0.55), to_ramp(0.35, RAMPS["algae"]))
    return draw


def bridge_deck(canvas):
    """Le pont : des madriers bruns en travers, plus épais, entre deux poutres de rive goudronnées."""
    rims = (canvas.xs < 4) | (canvas.xs >= CELL - 4)
    planks(canvas, ~rims, 6, 921, BRIDGE_WOOD, (0.0, 0.45))
    canvas.paint(rims, to_ramp(0.35 + 0.25 * (canvas.xs == 0) - 0.15 * (canvas.xs >= CELL - 2), RAMPS["tar"]), normal=UP, height=5)
    for bolt_y in range(2, CELL, 6):
        dot(canvas, 1, bolt_y, RAMPS["iron"][2])
        dot(canvas, CELL - 3, bolt_y, RAMPS["iron"][2])


def turned(draw):
    """Le même tablier d'est en ouest : la toile retournée sur sa diagonale (couleur, normales, hauteurs)."""
    def draw_turned(canvas):
        draw(canvas)
        canvas.rgba[:] = canvas.rgba.transpose(1, 0, 2).copy()
        canvas.normal[:] = canvas.normal.transpose(1, 0, 2)[..., [1, 0, 2]].copy()
        for layer in (canvas.height, canvas.relief, canvas.occupied):
            layer[:] = layer.T.copy()
    return draw_turned


def flipped(draw):
    """Le même dessin retourné du nord au sud : la toile renversée sur son axe est-ouest (couleur, normales, hauteurs)."""
    def draw_flipped(canvas):
        draw(canvas)
        canvas.rgba[:] = canvas.rgba[::-1].copy()
        canvas.normal[:] = canvas.normal[::-1].copy()
        canvas.normal[..., 1] *= -1
        for layer in (canvas.height, canvas.relief, canvas.occupied):
            layer[:] = layer[::-1].copy()
    return draw_flipped


def pier_end(canvas):
    """Le bout du ponton de pêche, tourné au sud : le plancher d'un bord à l'autre (il est au milieu de la plate-forme,
    entre deux planchers : aucun longeron sur ses côtés, D23), la poutre de tête, une bitte d'amarrage et sa corde
    lovée, et l'échelle de fer qui descend dans l'eau au bord sud. Les trois autres sens en sont retournés
    (PIER_END_HEADINGS)."""
    end = 24
    planks(canvas, canvas.ys < end, 8, 941, GREY_WOOD, (0.35, 0.8))
    head_beam = (canvas.ys >= end) & (canvas.ys < end + 3)
    canvas.paint(head_beam, to_ramp(0.45 - 0.2 * (canvas.ys >= end + 2), RAMPS["wood"]), normal=FACADE_NORMAL, height=2)
    for rail_x in (10, 21):                                          # l'échelle : deux montants et leurs barreaux
        canvas.paint(box(canvas, rail_x, end + 3, rail_x + 1, CELL - 1), RAMPS["iron"][1], normal=FACADE_NORMAL, height=1)
    for rung_y in (end + 5, CELL - 2):
        canvas.paint(box(canvas, 11, rung_y, 20, rung_y), RAMPS["iron"][2], normal=UP, height=1)
    bollard, major, minor = ellipse(canvas, 25, 8, 3.2, 2.4)
    canvas.paint(bollard, to_ramp(0.75 - 0.4 * major, RAMPS["tar"]), normal=UP, height=8)
    coil, major, minor = ellipse(canvas, 8, 14, 4, 3)
    hole, _, _ = ellipse(canvas, 8, 14, 1.6, 1.2)
    canvas.paint(coil & ~hole, to_ramp(0.55 + 0.25 * (np.mod(np.hypot(canvas.xs - 8, canvas.ys - 14), 1.6) < 0.8) - 0.2 * major,
                                       RAMPS["straw"]), normal=UP, height=6)
    outline(canvas, bollard | (coil & ~hole))


def bridge_rail(canvas):
    """Le garde-corps du pont : une main courante brune sur des balustres serrés, deux poteaux carrés."""
    width, foot = canvas.width_px, round(RAIL_FOOT * CELL)
    across = (canvas.xs + 0.5 - width / 2) / (width / 2)
    handrail = box(canvas, 1, 2, width - 2, foot - 3)
    canvas.paint(handrail, to_ramps(0.62 - 0.32 * across, [RAMPS[name] for name in BRIDGE_WOOD], np.full(handrail.shape, 0.2), steps=6),
                 normal=FACADE_NORMAL, height=14)
    balusters = handrail & (np.mod(canvas.ys, 5) == 0)
    canvas.paint(balusters, RAMPS["wood"][1])
    posts = np.zeros(canvas.rgba.shape[:2], bool)
    for post_y in (4, 40):
        head = box(canvas, 0, post_y - 3, width - 1, post_y + 3)
        canvas.paint(head, to_ramp(0.6 - 0.3 * across, RAMPS["oak"]), normal=UP, height=16)
        posts |= head
    finish(canvas, foot)
    outline(canvas, handrail | posts)


def bridge_rail_eo(canvas):
    """Le garde-corps du pont couché le long d'un bord nord ou sud : la main courante, ses balustres, un demi-poteau
    carré à chaque bord de la case."""
    foot = round(RAIL_EO_FOOT * CELL)
    handrail = box(canvas, 0, foot - 16, CELL - 1, foot - 13)
    canvas.paint(handrail, to_ramps(0.66 - 0.3 * (canvas.ys - foot + 16) / 3, [RAMPS[name] for name in BRIDGE_WOOD],
                                     np.full(handrail.shape, 0.2), steps=6), normal=UP, height=16)
    balusters = box(canvas, 0, foot - 12, CELL - 1, foot - 1) & (np.mod(canvas.xs, 5) == 2)
    canvas.paint(balusters, to_ramp(0.45 - 0.25 * (canvas.ys - foot + 12) / 11, RAMPS["wood"]), normal=FACADE_NORMAL, height=8)
    # Un demi-poteau à chaque bord : deux cases voisines en font un poteau entier, le dernier tient le bout (D23).
    post = box(canvas, 0, foot - 19, 2, foot - 1) | box(canvas, CELL - 3, foot - 19, CELL - 1, foot - 1)
    canvas.paint(post, to_ramp(0.6 - 0.3 * (np.mod(canvas.xs + 3, CELL) / 6), RAMPS["oak"]), normal=FACADE_NORMAL, height=17)
    finish(canvas, foot)
    outline(canvas, handrail | balusters | post)


def bacove(canvas):
    """La bacôve, vue de trois quarts : une longue barque noire à fond plat aux bouts carrés ; son plat-bord de chêne
    clair, le plancher de lames dans le sens de la longueur, les tablettes des bouts, deux bancs, la perche couchée ;
    son flanc goudronné et la ligne d'eau (Rodolphe, (39, 148) : les barques « pas très belles » d'un trait plat)."""
    width, height = canvas.width_px, canvas.height_px
    foot = height - 3
    centre_x, centre_y, length, beam, flank = width / 2, 9.0, width / 2 - 3, 6.5, 5.5
    along = (canvas.xs + 0.5 - centre_x) / length
    half = beam * np.sqrt(np.clip(1 - np.abs(along) ** 7, 0, 1))          # flancs droits, bouts carrés arrondis
    above = canvas.ys + 0.5 - centre_y
    hull_top = (np.abs(along) < 1) & (np.abs(above) <= half)
    side = (np.abs(along) < 1) & (half > 0.8) & (above > half) & (above <= half + flank)
    inside = (np.abs(along) < 0.94) & (np.abs(above) <= half - 2)
    gunwale = hull_top & ~inside
    grain = fbm(canvas, 6, 1, 931) - 0.5
    depth = np.clip((above - half) / flank, 0, 1)
    canvas.paint(side, to_ramp(0.5 - 0.38 * depth + 0.08 * grain + 0.08 * (depth < 0.2), RAMPS["tar"]),
                 normal=FACADE_NORMAL, height=np.clip(foot - canvas.ys, 0, 255))
    canvas.paint(inside, to_ramp(0.36 + 0.1 * (np.mod(canvas.ys, 3) == 0) + 0.1 * grain - 0.12 * (above < -half + 4),
                                 RAMPS["wood"]), normal=UP, height=3)
    ends = inside & (np.abs(along) > 0.8)                                  # les tablettes, sous les bouts relevés
    canvas.paint(ends, to_ramp(0.55 + 0.1 * grain, RAMPS["oak"]), normal=UP, height=5)
    for bench_x in (width * 0.36, width * 0.6):
        bench = inside & (np.abs(canvas.xs + 0.5 - bench_x) < 1.6)
        canvas.paint(bench, to_ramp(0.72 - 0.25 * (above > 0), RAMPS["oak"]), normal=UP, height=6)
    canvas.paint(gunwale, to_ramp(0.62 + 0.16 * (above < 0) + 0.06 * grain, RAMPS["oak"]), normal=UP, height=7)
    pole, _ = stroke(canvas, bezier((12, centre_y - 2), (width / 2, centre_y - 0.5), (width - 10, centre_y + 2)), 1.1)
    canvas.paint(pole, to_ramp(0.7 - 0.2 * (canvas.xs > width / 2), RAMPS["oak"]), normal=UP, height=8)
    waterline = (canvas.ys >= foot - 1) & (canvas.ys <= foot) & (canvas.xs >= 4) & (canvas.xs < width - 4) & ~side
    canvas.paint(waterline, to_ramp(0.5 + 0.3 * (np.mod(canvas.xs, 4) == 0), RAMPS["wet_chalk"]))
    finish(canvas, foot)
    outline(canvas, hull_top | side | pole)


PIER_SIDES = (("", False, False), ("_w", True, False), ("_e", False, True), ("_we", True, True))
# Le bout du ponton dans chaque sens : sa tête au sud, au nord (retourné), à l'est et à l'ouest (couchés).
PIER_END_HEADINGS = (("_s", pier_end), ("_n", flipped(pier_end)), ("_e", turned(pier_end)), ("_w", turned(flipped(pier_end))))
PIER_SIDES_EO = (("", False, False), ("_n", True, False), ("_s", False, True), ("_ns", True, True))

PIECES = [
    # Le plancher et ses longerons : aucun, à l'ouest, à l'est, des deux côtés ; couché, au nord, au sud, des deux.
    *[Piece(f"marsh_pier{suffix}", 1, 1, 0, 0, True, pier_deck(west, east)) for suffix, west, east in PIER_SIDES],
    *[Piece(f"marsh_pier_eo{suffix}", 1, 1, 0, 0, True, turned(pier_deck(west, east))) for suffix, west, east in PIER_SIDES_EO],
    *[Piece(f"marsh_pier_end{suffix}", 1, 1, 0, 0, False, draw) for suffix, draw in PIER_END_HEADINGS],
    Piece("marsh_bridge", 1, 1, 0, 0, True, bridge_deck),
    Piece("marsh_bridge_eo", 1, 1, 0, 0, True, turned(bridge_deck)),
    Piece("marsh_bridge_rail", RAIL_W, RAIL_H, RAIL_W / 2, RAIL_FOOT, False, bridge_rail),
    Piece("marsh_bridge_rail_eo", 1, RAIL_EO_H, 0, RAIL_EO_FOOT, False, bridge_rail_eo),
    Piece("marsh_bacove", 3, 0.75, 0, 0.7, False, bacove),
]
