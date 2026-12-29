"""Les vannes à volant du marais (lot 7, D32), redessinées dans le style des bestioles de combat (D57).

Une vanne barre un canal de berge à berge : SLUICE_SPAN cases, le canal et une case de berge de chaque côté (le plan,
art/maps/marsh_plan.py). Le même ouvrage dans les deux sens :
- marsh_sluice_ns, en travers d'un canal qui coule du nord au sud : il court d'ouest en est, on voit sa face aval (sud) ;
- marsh_sluice_we, en travers d'un canal qui coule d'ouest en est : il court du sud au nord, on le voit par le bout, sa
  passerelle monte vers le haut de l'image, le volant de profil, le panneau de chant.

Deux gros poteaux à chapeau bleu sur les berges ; entre eux, une passerelle blonde et son garde-corps ; au milieu, le
panneau vert de la vanne dans son cadre d'acier, sa crémaillère et son grand volant rouge ; de part et d'autre, les potrelles
basses. Le moteur dessine l'eau et le bouillon de la chute (WEIRS) : ici, seulement l'écume sous le panneau.
"""
import numpy as np
from kit.canvas import outline
from kit.charter import CELL, VIVID
from kit.strokes import ellipse
from kit.vivid import blob, lay
from maps.marsh_plan import SLUICE_PIECES, SLUICE_SPAN
from pieces import Piece
from pieces.marsh_objects_vivid import plank, tufts

TIMBER, BROWN, STEEL, INK, GOLD, RED, DEEP, BLUE, WHITE = (VIVID[name] for name in (
    "timber", "brown", "steel", "ink", "gold", "red", "deep_green", "blue", "white"))
SPAN = SLUICE_SPAN * CELL                    # la portée, en points
MIDDLE = SPAN / 2                            # l'axe du canal et de la vanne
POST = 18                                    # le côté d'un gros poteau, au milieu de sa case de berge
POST_INSET = (CELL - POST) // 2
# Les images : marsh_sluice_ns a la portée en largeur ; marsh_sluice_we, la portée et la hauteur de l'ouvrage en hauteur.
# Le pied de chacune (son ancre) est à FOOT_MARGIN points du bas de l'image.
NS_ROWS, WE_COLUMNS, WE_RISE = 5, 3, 3
FOOT_MARGIN = CELL / 2


def slab(canvas, foot, x0, y0, x1, y1, ramp, value=0.55, board=0, upright=False):
    """Un pan de bois ou de fer : l'arête claire en haut (ou à gauche), l'ombre en bas (ou à droite), des lames de `board` points."""
    mask = (canvas.xs >= x0) & (canvas.xs < x1) & (canvas.ys >= y0) & (canvas.ys < y1)
    place, start, end = (canvas.xs, x0, x1) if upright else (canvas.ys, y0, y1)
    light = value + 0.24 * (place < start + 2) - 0.22 * (place >= end - 2)
    if board:
        light = light - 0.3 * (np.mod(place - start, board) == board - 1)
    lay(canvas, foot, mask, ramp, light)
    return mask


def big_post(canvas, foot, x, top, bottom):
    """Un gros poteau : son chapeau bleu, son fût roux, sa frette d'or, son pied noir."""
    slab(canvas, foot, x, top + 14, x + POST, bottom, BROWN, 0.58, 9, upright=True)
    slab(canvas, foot, x, bottom - 13, x + POST, bottom, INK, 0.5)
    slab(canvas, foot, x - 1, top + 25, x + POST + 1, top + 30, GOLD, 0.56)
    slab(canvas, foot, x - 2, top + 12, x + POST + 2, top + 18, BLUE, 0.42)
    slab(canvas, foot, x - 2, top, x + POST + 2, top + 13, BLUE, 0.7)


def foam(canvas, spots):
    """L'écume sous le panneau : de grosses bulles blanches et bleues."""
    for x, y, radius in spots:
        blob(canvas, int(y), x, y, radius, radius * 0.8, WHITE, 0.72, contrast=0.3)


def hand_wheel(canvas, foot, x, y, radius):
    """Le volant : une couronne rouge, six rayons, un moyeu d'or, une poignée."""
    ring = np.hypot(canvas.xs + 0.5 - x, canvas.ys + 0.5 - y)
    for way in np.arange(3) * np.pi / 3 + 0.26:
        dx, dy = np.cos(way) * (radius - 2), np.sin(way) * (radius - 2)
        plank(canvas, foot, (x - dx, y - dy), (x + dx, y + dy), 2.4, STEEL, 0.55)
    lay(canvas, foot, (ring <= radius) & (ring > radius - 3.6), RED, 0.6 - 0.025 * (canvas.xs - x + canvas.ys - y))
    blob(canvas, foot, x, y, 3.6, 3.6, GOLD, 0.62)
    blob(canvas, foot, x + radius * 0.75, y - radius * 0.62, 2.8, 2.8, GOLD, 0.7)


def sluice_ns(canvas):
    foot = canvas.height_px - int(FOOT_MARGIN)
    west, east = POST_INSET + POST, SPAN - POST_INSET - POST
    for y in (foot - 102, foot - 91):                                                    # le garde-corps, derrière la passerelle
        plank(canvas, foot, (west, y), (east, y), 4, TIMBER, 0.6)
    for part in (0.3, 0.7):
        plank(canvas, foot, (SPAN * part, foot - 82), (SPAN * part, foot - 105), 5, BROWN, 0.6)
    slab(canvas, foot, west - 1, foot - 24, east + 1, foot, TIMBER, 0.42, 8)                  # les potrelles basses
    for side in (-1, 1):                                                                 # les jambes de force
        edge = west if side < 0 else east
        plank(canvas, foot, (edge, foot - 34), (edge - side * 24, foot - 58), 6, BROWN, 0.5)
    slab(canvas, foot, west - 1, foot - 70, east + 1, foot - 58, BROWN, 0.55)                  # le chapeau, la passerelle dessus
    deck = slab(canvas, foot, west - 1, foot - 85, east + 1, foot - 69, TIMBER, 0.62)
    canvas.paint(deck & (np.mod(canvas.xs, 14) == 3), TIMBER[1])
    slab(canvas, foot, MIDDLE - 15, foot - 40, MIDDLE + 15, foot - 6, DEEP, 0.55, 9)           # le panneau vert, ses ferrures
    for x in (MIDDLE - 8, MIDDLE + 8):
        slab(canvas, foot, x - 1.5, foot - 40, x + 1.5, foot - 6, STEEL, 0.5, upright=True)
    for side in (-1, 1):                                                                 # les coulisses ; l'échelle de crue à l'ouest
        slab(canvas, foot, MIDDLE + side * 18 - 4, foot - 60, MIDDLE + side * 18 + 4, foot + 2, BROWN, 0.6, upright=True)
    gauge = slab(canvas, foot, MIDDLE - 21, foot - 36, MIDDLE - 15, foot, WHITE, 0.7, upright=True)
    canvas.paint(gauge & (np.mod(canvas.ys, 8) < 3), RED[2])
    slab(canvas, foot, MIDDLE - 23, foot - 48, MIDDLE + 23, foot - 41, STEEL, 0.5)
    slab(canvas, foot, MIDDLE + 3, foot - 108, MIDDLE + 8, foot - 41, STEEL, 0.55, 4)            # la crémaillère
    hand_wheel(canvas, foot, MIDDLE, foot - 77, 14)
    for x in (POST_INSET, SPAN - POST_INSET - POST):
        big_post(canvas, foot, x, foot - 107, foot + 1)
    for y in (foot - 20, foot - 34, foot - 48, foot - 62):                                  # les taquets, pour monter
        plank(canvas, foot, (POST_INSET + 4, y), (POST_INSET + 14, y), 4, TIMBER, 0.66)
    foam(canvas, [(MIDDLE - 12, foot + 1, 5), (MIDDLE + 12, foot + 1, 5), (MIDDLE - 5, foot + 3, 5.6), (MIDDLE + 5, foot + 4, 5.6), (MIDDLE - 9, foot + 8, 3), (MIDDLE + 8, foot + 9, 2.6)])
    tufts(canvas, foot, ((5, 11), (28, 10), (SPAN - 28, 10), (SPAN - 5, 11)))
    outline(canvas, canvas.rgba[..., 3] > 0)


def sluice_we(canvas):
    bottom = canvas.height_px - int(FOOT_MARGIN)                  # le pied du poteau sud ; le poteau nord est au bout, en haut
    west, east = 38, 38 + POST
    north, gate = bottom - 297, bottom - 107                     # le haut du poteau nord ; la ligne d'eau du panneau
    plank(canvas, bottom, (west + 2, north + 20), (west + 2, bottom - 92), 5, BROWN, 0.6)           # le garde-corps, à l'amont
    big_post(canvas, bottom, west, north, north + 60)
    slab(canvas, bottom, east - 2, north + 26, east + 4, bottom - 88, BROWN, 0.4, upright=True)    # le chapeau, à l'aval
    deck = slab(canvas, bottom, west + 3, north + 34, east - 1, bottom - 92, TIMBER, 0.62, upright=True)
    canvas.paint(deck & (np.mod(canvas.ys, 14) == 3), TIMBER[1])
    plank(canvas, bottom, (west + 1, north + 34), (west + 1, bottom - 96), 4, BROWN, 0.66)
    panel = slab(canvas, bottom, east + 3, gate - 34, east + 9, gate + 4, DEEP, 0.55, upright=True)  # le panneau, vu de chant
    canvas.paint(panel & (np.mod(canvas.ys, 9) == 0), DEEP[0])
    gauge = slab(canvas, bottom, east + 4, gate + 2, east + 9, gate + 26, WHITE, 0.7, upright=True)
    canvas.paint(gauge & (np.mod(canvas.ys, 8) < 3), RED[2])
    slab(canvas, bottom, east - 3, gate - 118, east + 2, gate - 26, STEEL, 0.55, upright=True)    # la crémaillère
    slab(canvas, bottom, west + 6, gate - 92, east - 2, gate - 64, INK, 0.6)                     # la chaise de fonte
    slab(canvas, bottom, east - 4, gate - 81, east + 12, gate - 75, STEEL, 0.55)                 # l'arbre du volant
    rim = ellipse(canvas, east + 13, gate - 78, 5, 17)[0]
    lay(canvas, bottom, rim, RED, 0.62 - 0.014 * (canvas.ys - gate + 78) - 0.05 * (canvas.xs - east - 13))
    lay(canvas, bottom, ellipse(canvas, east + 13, gate - 78, 1.8, 11)[0], RED, 0.14, line=False)
    blob(canvas, bottom, east + 14, gate - 78, 3, 3.4, GOLD, 0.62)
    blob(canvas, bottom, east + 15, gate - 94, 3, 2.8, GOLD, 0.7)
    foam(canvas, [(east + 14, gate - 4, 5), (east + 14, gate + 10, 5.6), (east + 13, gate + 21, 4), (east + 20, gate + 4, 3), (east + 20, gate + 15, 2.6)])
    big_post(canvas, bottom, west, bottom - 107, bottom)
    for y in (bottom - 20, bottom - 36, bottom - 52, bottom - 66):
        plank(canvas, bottom, (west + 4, y), (west + 14, y), 4, TIMBER, 0.66)
    tufts(canvas, bottom, ((west - 3, 11), (east + 4, 11)))
    outline(canvas, canvas.rgba[..., 3] > 0)


# L'ancre de marsh_sluice_we : le bas de la dernière case d'eau au sud, où le générateur la pose (art/maps/waters.py,
# sluices, D32) ; le bout sud de l'ouvrage (POST_INSET points sous le pied du poteau) est au bas de la case de berge,
# une case plus bas.
WE_ANCHOR_Y = SLUICE_SPAN + WE_RISE - FOOT_MARGIN / CELL + POST_INSET / CELL - 1

PIECES = [
    Piece(SLUICE_PIECES["ns"], SLUICE_SPAN, NS_ROWS, SLUICE_SPAN / 2, NS_ROWS - FOOT_MARGIN / CELL, False, sluice_ns),
    Piece(SLUICE_PIECES["we"], WE_COLUMNS, SLUICE_SPAN + WE_RISE, WE_COLUMNS / 2, WE_ANCHOR_Y, False, sluice_we),
]
