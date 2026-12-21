"""Le dessus du mur de l'enceinte (D30) : un seul peintre pour tous les dessus — les colonnes du fossé et du dedans,
les dessus de l'ouest et de l'est, les coudes et les bouts.

Le dessus a un relief par point : le sol de dalles à 0, les merlons du parapet côté fossé, le muret côté ville (le
parados). Un rayon par point de l'image trouve ce qu'il voit, à la vue de trois quarts (un point relevé de `lift` se
voit `lift` rangs plus haut) : un dessus, ou une face tournée au sud. Un bord qui donne au nord est épaissi de sa hauteur :
relevé, il sortirait sinon de l'image par le haut ; dans un créneau du nord, on voit par-dessus l'appui ce qui est
derrière le mur.

Les dalles font 16 points et ne sont pas décalées d'un rang à l'autre : aucune ne chevauche le joint de deux cases.
La teinte d'une dalle peut changer d'une pièce à l'autre sans cran de couleur, ce n'est qu'une autre dalle.
"""
import numpy as np
from kit.canvas import darken, fbm, noise_2d, to_ramp
from kit.charter import CELL, RAMPS
from kit.house_parts import UP

SLAB = 16                            # une dalle, en points ; 16 divise la case
PARAPET_WIDTH = 12                   # l'épaisseur du parapet côté fossé, en points
MERLON_RISE = 12                     # un merlon au-dessus de l'appui de son créneau (comme le parapet des tours)
MERLON_PERIOD, CRENEL = 32, 10       # un merlon et son créneau le long du parapet ; un merlon par case, au milieu
PARADOS_WIDTH = 6                    # le muret côté ville : son épaisseur
PARADOS_RISE = 6                     # ... et sa hauteur, moitié de celle d'un merlon (Rodolphe : « muret bas »)
RISE = max(MERLON_RISE, PARADOS_RISE)
FAR = 10 * CELL
FLOOR, SILL, MERLON, PARADOS = range(4)
COPING_VALUES = np.array([0.92, 0.86, 0.8, 0.78, 0.76, 0.74, 0.72, 0.7, 0.66, 0.6, 0.5, 0.42])   # du chemin au fossé
PARADOS_VALUES = np.array([0.9, 0.84, 0.78, 0.72, 0.62, 0.5])                                   # du chemin à la ville


def nearest_box(px, py, boxes, north_reach=0.0):
    """La distance de Tchebychev au plus proche des rectangles `boxes` (x0, y0, x1, y1 en points), et si ce plus
    proche est de côté (à l'ouest ou à l'est) plutôt qu'au nord ou au sud. Un rectangle tout au nord (y1 <= 0) est
    allongé vers le sud de `north_reach`."""
    nearest = np.full(np.shape(px), float(FAR))
    beside = np.zeros(np.shape(px), bool)
    for x0, y0, x1, y1 in boxes:
        y1 = y1 + north_reach if y1 <= 0 else y1
        across = np.maximum(np.maximum(x0 - px, px - x1), 0)
        down = np.maximum(np.maximum(y0 - py, py - y1), 0)
        distance = np.maximum(across, down)
        closer = distance < nearest
        nearest = np.where(closer, distance, nearest)
        beside = np.where(closer, across >= down, beside)
    return nearest, beside


def structure(gx, gy, moat, town):
    """Ce qui se tient au point du dessus (gx, gy) : sa sorte (FLOOR, SILL, MERLON, PARADOS), sa hauteur au-dessus
    des dalles (-1 hors du mur), et la distance au bord qui le borde (pour l'arrondi d'un chaperon). Un bord qui donne
    au nord est reculé vers le sud de la hauteur de ce qui le borde : relevé, celui-ci tient dans l'image ; dans un
    créneau du nord, on voit alors par-dessus l'appui ce qui est derrière le mur."""
    px, py = gx + 0.5, gy + 0.5
    to_moat, beside = nearest_box(px, py, moat, MERLON_RISE)
    to_town, _ = nearest_box(px, py, town, PARADOS_RISE)
    along = np.where(beside, gy, gx)
    merlon = (along + CRENEL // 2) % MERLON_PERIOD >= CRENEL
    kind = np.full(np.shape(px), FLOOR)
    kind = np.where(to_town < PARADOS_WIDTH, PARADOS, kind)
    kind = np.where(to_moat < PARAPET_WIDTH, np.where(merlon, MERLON, SILL), kind)
    height = np.select([kind == MERLON, kind == PARADOS], [MERLON_RISE, PARADOS_RISE], 0)
    height = np.where((to_moat <= 0) | (to_town <= 0), -1, height)
    edge = np.where(kind == PARADOS, to_town, to_moat)
    return kind, height, edge


def paint_walk(canvas, rows, moat, town, face, bricks, seed):
    """Peint le dessus du mur dans les `rows` premiers rangs de `canvas`. `moat`, `town` : le fossé et la ville en
    rectangles, en points depuis le coin haut gauche du dessus ; `face` : la hauteur du dessus au-dessus du pied du
    mur, en points ; `bricks(mask, up)` peint la brique du mur sur `mask`, `up` la hauteur de chaque point au-dessus
    du pied ; `seed` tire la teinte des dalles."""
    xs, ys = canvas.xs, canvas.ys
    region = ys < rows
    found = ~region
    kind = np.full(xs.shape, FLOOR)
    gy = ys.copy()
    rise = np.zeros(xs.shape)
    height = np.zeros(xs.shape)
    edge = np.zeros(xs.shape)
    for lift in range(RISE, -1, -1):                  # du plus relevé au sol : le premier touché est devant
        lift_kind, lift_height, lift_edge = structure(xs, ys + lift, moat, town)
        hit = ~found & (lift_height >= lift)
        kind, gy, rise = np.where(hit, lift_kind, kind), np.where(hit, ys + lift, gy), np.where(hit, lift, rise)
        height, edge = np.where(hit, lift_height, height), np.where(hit, lift_edge, edge)
        found |= hit
    seen = region & found
    top = seen & (height == rise)
    side = seen & (height > rise)
    wrap = gy.astype(int) % canvas.height_px
    column = xs.astype(int)
    sample = lambda field: field[wrap, column]        # un bruit lu au point du dessus vu (périodique sur la toile)

    # Le sol : des dalles, une teinte par dalle, certaines fendues en deux ; de la mousse et des touffes aux joints.
    floor = top & (kind == FLOOR)
    gx_in, gy_in = xs % SLAB, gy % SLAB
    slab_x, slab_y = (xs // SLAB).astype(int), (gy // SLAB).astype(int)
    rng = np.random.default_rng(seed)
    tones, splits = rng.uniform(-1, 1, (8, 4)), rng.random((8, 4)) < 0.3
    tone = tones[slab_y % 8, slab_x % 4]
    joint = (gx_in == SLAB - 1) | (gy_in == SLAB - 1) | (splits[slab_y % 8, slab_x % 4] & (gx_in == SLAB // 2 - 1))
    grain = sample(noise_2d(canvas, 3, 3, seed + 3))
    wear = sample(fbm(canvas, 12, 12, seed + 5))
    value = 0.54 + 0.07 * tone + 0.08 * (grain - 0.5) + 0.06 * (wear - 0.5) - 0.22 * joint + 0.04 * (gy_in == 0)
    # L'ombre des merlons et du muret, portée par la lumière du nord-ouest.
    shadow = np.zeros(xs.shape, bool)
    for reach in range(1, RISE + 1):
        _, cast, _ = structure(np.floor(xs - 0.6 * reach), np.floor(gy - 0.8 * reach), moat, town)
        shadow |= cast >= reach
    value = np.where(shadow, value - 0.14, value)
    canvas.paint(floor, to_ramp(value, RAMPS["stone"]), normal=UP, height=face + 1)
    moss = sample(fbm(canvas, 8, 8, seed + 7))
    canvas.paint(floor & joint & (moss > 0.64) & (grain > 0.3), to_ramp(0.25 + 0.3 * moss - 0.1 * shadow, RAMPS["algae"]))
    # Une touffe : une petite motte ronde là où quatre dalles se rejoignent, quand la mousse y est épaisse.
    corner_x = np.minimum(gx_in + 1, SLAB - 1 - gx_in)
    corner_y = np.minimum(gy_in + 1, SLAB - 1 - gy_in)
    tufts = floor & (np.hypot(corner_x, corner_y) < 1.5 + 2.5 * moss) & (moss > 0.62)
    canvas.paint(tufts, to_ramp(0.5 + 0.3 * (grain - 0.5) - 0.15 * shadow, RAMPS["meadow"]))

    # Les chaperons : merlons, appuis des créneaux, muret ; arrondis, le bord extérieur plus sombre.
    rows_in = np.clip(PARAPET_WIDTH - 1 - np.floor(edge).astype(int), 0, PARAPET_WIDTH - 1)
    lichen = sample(noise_2d(canvas, 3, 3, seed + 11))
    coping_value = COPING_VALUES[rows_in] + 0.05 * (lichen - 0.5)
    coping_value = np.where(kind == SILL, coping_value - 0.12, coping_value)
    parados_rows = np.clip(PARADOS_WIDTH - 1 - np.floor(edge).astype(int), 0, PARADOS_WIDTH - 1)
    coping_value = np.where(kind == PARADOS, PARADOS_VALUES[parados_rows] + 0.05 * (lichen - 0.5), coping_value)
    copings = top & (kind != FLOOR)
    canvas.paint(copings, to_ramp(coping_value, RAMPS["stone"]), normal=UP, height=face + rise + 1)
    canvas.paint(copings & (lichen > 0.9) & (rows_in > 1) & (grain > 0.5), RAMPS["gorse"][0])          # le lichen jaune

    # Les faces tournées au sud : la brique du mur, l'ombre sous le chaperon.
    up = face + rise
    bricks(side, up)
    darken(canvas, side & (rise >= height - 2), (0.78, 0.76, 0.86))
    return kind, top, side
