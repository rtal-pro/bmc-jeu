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
dans l'eau. Redessinés dans le style des bestioles de combat (D57) : de grosses lames rondes en aplats francs.
"""
import numpy as np
from kit.canvas import outline
from kit.charter import CELL, VIVID
from kit.house_parts import FACADE_NORMAL, UP, box
from kit.strokes import ellipse
from kit.vivid import blob, lay
from pieces import Piece
from pieces.marsh_objects_vivid import plank, shine

RAIL_W, RAIL_H, RAIL_FOOT = 0.25, 1.4, 1.36      # comme la rambarde de la côte (opal_pier.py)
RAIL_EO_H, RAIL_EO_FOOT = 0.75, 0.72              # la rambarde couchée le long d'un bord nord ou sud, en cases
TIMBER, BROWN, STEEL, INK, GOLD, RED, LIME, WHITE, DEEP = (VIVID[name] for name in ("timber", "brown", "steel", "ink", "gold", "red", "lime", "white", "deep_green"))


def planks(canvas, mask, thick, ramp, value):
    """De grosses lames en travers : une arête claire, une face, un dessous sombre, un trait entre deux ; chacune sa clarté, un
    bout de lame et deux clous ici et là."""
    row, within = (canvas.ys // thick).astype(int), canvas.ys % thick
    count = CELL // thick
    tone = np.array([0.0, 0.1, -0.06, 0.05, -0.1, 0.06])[row % count]
    light = value + tone + 0.22 * (within == 0) - 0.18 * (within == thick - 2)
    lay(canvas, 0, mask, ramp, light, UP, line=False)
    joint = np.array([20, 10, 25, 14, 22, 9])[row % count]                       # le bout d'une lame, ses clous
    canvas.paint(mask & (within == thick - 1) | mask & (canvas.xs == joint), ramp[0])
    canvas.paint(mask & (np.abs(canvas.xs - joint) == 3) & (within == thick // 2 - 1), ramp[1])
    canvas.height[mask] = 4


def pier_deck(west=False, east=False):
    """Le plancher du ponton : quatre grosses lames blondes par case, d'un bord à l'autre ; un longeron sombre sur le côté ouest
    et/ou est quand l'ouvrage s'arrête là (`west`, `east`)."""
    def draw(canvas):
        planks(canvas, np.ones(canvas.xs.shape, bool), 8, TIMBER, 0.58)
        for present, start in ((west, 0), (east, CELL - 4)):
            if present:
                beam = (canvas.xs >= start) & (canvas.xs < start + 4)
                canvas.paint(beam, BROWN[1], normal=UP, height=3)
                canvas.paint(beam & (canvas.xs == start + 1), BROWN[2])
                canvas.paint(beam & ((canvas.xs == 0) | (canvas.xs == CELL - 1) | (canvas.xs == (3 if start == 0 else start))), BROWN[0])
    return draw


def bridge_deck(canvas):
    """Le pont : de gros madriers roux en travers, entre deux poutres de rive bleu nuit à boulons d'acier."""
    planks(canvas, np.ones(canvas.xs.shape, bool), 8, BROWN, 0.62)
    for start in (0, CELL - 5):
        beam = (canvas.xs >= start) & (canvas.xs < start + 5)
        canvas.paint(beam, INK[1], normal=UP, height=5)
        canvas.paint(beam & (canvas.xs == start + 1), INK[2])
        canvas.paint(beam & (canvas.xs == (4 if start == 0 else start)), INK[0])
        for bolt_y in (3, 11, 19, 27):
            canvas.paint(box(canvas, start + 2, bolt_y, start + 3, bolt_y + 1), STEEL[3])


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
    planks(canvas, canvas.ys < end, 8, TIMBER, 0.58)
    for rail_x in (9, 21):                                           # l'échelle : deux montants et leurs barreaux
        lay(canvas, 0, box(canvas, rail_x, end + 3, rail_x + 1, CELL - 1), STEEL, 0.5, FACADE_NORMAL)
    lay(canvas, 0, box(canvas, 11, end + 5, 20, end + 6), STEEL, 0.75, UP)
    canvas.paint((canvas.ys >= end) & (canvas.ys < end + 3), BROWN[1], normal=FACADE_NORMAL, height=2)
    canvas.paint(canvas.ys == end + 3, BROWN[0], normal=FACADE_NORMAL, height=2)
    blob(canvas, 20, 25, 10, 3.6, 3.4, INK, 0.5)                      # la bitte, son chapeau rouge
    blob(canvas, 20, 25, 6.6, 4, 2.6, RED, 0.6)
    for y, half in ((15.6, 5.6), (12.6, 4.2)):                        # la corde lovée
        blob(canvas, 20, 8.4, y, half, 2.6, GOLD, 0.58)
    outline(canvas, ellipse(canvas, 25, 8, 4, 5)[0] | ellipse(canvas, 8.4, 14.4, 5.6, 4)[0])


def bridge_rail(canvas):
    """Le garde-corps du pont, vu d'en haut le long d'un bord est ou ouest : une grosse main courante, deux poteaux à chapeau."""
    middle, foot = canvas.width_px / 2, round(RAIL_FOOT * CELL)
    plank(canvas, foot, (middle, foot - 3), (middle, 4), 4.6, BROWN, 0.62)
    for post_y in (5, foot - 5):
        blob(canvas, foot, middle, post_y, 3, 3.6, TIMBER, 0.66)
    canvas.height[canvas.rgba[..., 3] > 0] = 14
    outline(canvas, canvas.rgba[..., 3] > 0)


def bridge_rail_eo(canvas):
    """Le garde-corps du pont couché le long d'un bord nord ou sud : la main courante, trois gros balustres, un demi-poteau
    à chaque bord de la case : deux cases voisines en font un poteau entier, le dernier tient le bout (D23)."""
    foot = round(RAIL_EO_FOOT * CELL)
    for x in (9, 16, 23):
        plank(canvas, foot, (x, foot - 2), (x, foot - 12), 3, BROWN, 0.5)
    plank(canvas, foot, (-3, foot - 14), (35, foot - 14), 5, BROWN, 0.64)
    for x in (0, CELL):
        plank(canvas, foot, (x, foot - 2), (x, foot - 17), 7, TIMBER, 0.6)
    outline(canvas, canvas.rgba[..., 3] > 0)


def bacove(canvas):
    """La bacôve, vue de trois quarts : une longue barque noire à fond plat ; un gros plat-bord blond, une bande verte sur le
    flanc, le plancher de lames, deux bancs, la perche couchée, des légumes à l'avant."""
    width, foot = canvas.width_px, canvas.height_px - 3
    centre_x, centre_y, length, beam, flank = width / 2, 9.0, width / 2 - 3, 6.5, 6.0
    along = (canvas.xs + 0.5 - centre_x) / length
    half = beam * np.sqrt(np.clip(1 - np.abs(along) ** 7, 0, 1))          # flancs droits, bouts carrés arrondis
    above = canvas.ys + 0.5 - centre_y
    top = (np.abs(along) < 1) & (np.abs(above) <= half)
    side = (np.abs(along) < 1) & (half > 0.8) & (above > half) & (above <= half + flank)
    inside = (np.abs(along) < 0.94) & (np.abs(above) <= half - 2.4)
    lay(canvas, foot, side, INK, 0.62 - 0.4 * (above > half + 3.6))
    canvas.paint(side & (above > half + 1) & (above <= half + 3), DEEP[3])
    lay(canvas, foot, top, TIMBER, 0.62 + 0.2 * (above < 0))
    lay(canvas, foot, inside, BROWN, 0.5 - 0.22 * (np.mod(canvas.ys, 4) == 0) - 0.2 * (above < -half + 4.4))
    for bench_x in (width * 0.38, width * 0.62):
        plank(canvas, foot, (bench_x, centre_y + 4), (bench_x, centre_y - 4), 5, TIMBER, 0.66)
    plank(canvas, foot, (12, centre_y - 1), (width * 0.74, centre_y + 2), 2, GOLD, 0.6)
    for x, y, ramp in ((79, 7, LIME), (84, 9.6, LIME), (78, 11, RED), (84.4, 5.6, WHITE)):
        blob(canvas, foot, x, y, 3.4, 3, ramp, 0.6)
    shine(canvas, 77, 10, 0.8, 0.7)
    outline(canvas, canvas.rgba[..., 3] > 0)
    foam = (canvas.ys >= foot) & (canvas.ys <= foot + 1) & (canvas.xs >= 5) & (canvas.xs < width - 5) & (np.mod(canvas.xs + canvas.ys * 3, 9) < 6) & (canvas.rgba[..., 3] == 0)
    canvas.rgba[foam] = (190, 240, 240, 200)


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
