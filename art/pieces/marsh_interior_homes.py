"""Les meubles des maisons du marais (lot 6, D31) : les deux escaliers qui mènent d'un niveau à l'autre, les lits,
le berceau, l'armoire normande, la table de toilette, la fenêtre au moulinet. La cuisine, la chambre d'enfant, la
couture et le refuge des bestioles sont dans pieces/marsh_interior_homes_2.py, qui reprend les outils d'ici.

Mêmes règles que pieces/interior_furniture.py : l'emprise est en bas de l'image, ce qui dépasse au-dessus se dessine
devant le mur du fond ; jamais en miroir, la lumière peinte vient du nord-ouest ; le dessus plus clair que la façade,
la gauche plus claire que la droite ; ombres violettes, lumières jaunes, aucun noir (le cerne vient d'outline).
"""
import numpy as np
from kit.canvas import darken, noise_2d, outline, shade, shift, to_ramp, to_ramps
from kit.charter import RAMPS
from kit.finish import finish
from kit.furniture import standing, wood
from kit.house_parts import FACADE_NORMAL, UP, box, dot
from pieces import Piece
from pieces.interior_furniture import foot_of, opaque

RAIL_WOODS = ("wood", "brick")            # l'acajou de la main courante, plus rouge que le chêne des marches
BRASS = "trefoil"                         # le laiton : tringles, boules, entrées de serrure


# ---------------------------------------------------------------- les outils de ce fichier


def ellipse(canvas, cx, cy, rx, ry):
    """L'ellipse de centre (cx, cy) et de demi-axes rx, ry, en points."""
    return ((canvas.xs + 0.5 - cx) / rx) ** 2 + ((canvas.ys + 0.5 - cy) / ry) ** 2 < 1


def dome(canvas, cx, cy, rx, ry):
    """Un volume bombé vu de trois quarts (coussin, panse, bestiole) : sa normale et son éclairement, de 0 à 1."""
    nx, ny = (canvas.xs + 0.5 - cx) / rx, (canvas.ys + 0.5 - cy) / ry
    nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0.05, 1))
    return np.stack([nx, ny, nz], -1), shade(nx, ny, nz)


def side(canvas, x0, x1):
    """De 0 au bord ouest (au jour) à 1 au bord est (à l'ombre)."""
    return np.clip((canvas.xs - x0) / max(x1 - x0, 1), 0, 1)


def cloth(canvas, mask, value, ramps, choice, normal, height, seed, steps=4):
    """Une étoffe : la trame se devine un point sur deux, de lentes ondulations de pli."""
    weave = 0.05 * (((canvas.xs + canvas.ys) % 2) - 0.5) + 0.08 * (noise_2d(canvas, 3, 3, seed) - 0.5)
    canvas.paint(mask, to_ramps(value + weave, [RAMPS[name] for name in ramps], choice, steps=steps, substeps=5), normal=normal, height=height)


def segment(canvas, x0, y0, x1, y1):
    """Le long d'un segment : la position (0 au premier bout, 1 au second) et la distance signée à son axe."""
    dx, dy = x1 - x0, y1 - y0
    length2 = max(dx * dx + dy * dy, 1e-6)
    px, py = canvas.xs + 0.5 - x0, canvas.ys + 0.5 - y0
    along = (px * dx + py * dy) / length2
    offset = (px * dy - py * dx) / np.sqrt(length2)
    return along, offset


def spindle(canvas, x0, y0, x1, y1, width, seed, height, ramps=("oak", "wood"), beads=2):
    """Un balustre tourné, du pied (x0, y0) à la tête (x1, y1) : son profil se gonfle en vase et en perles,
    éclairé à gauche. Rend son masque."""
    along, offset = segment(canvas, x0, y0, x1, y1)
    profile = width / 2 * (0.5 + 0.32 * np.abs(np.sin(np.pi * beads * along)) + 0.35 * (np.abs(along - 0.62) < 0.16))
    profile = np.where((along < 0.08) | (along > 0.92), width / 2 * 0.95, profile)                     # les dés du pied et de la tête
    mask = (along >= 0) & (along <= 1) & (np.abs(offset) <= profile)
    across = np.clip(offset / np.maximum(profile, 0.5), -1, 1) * np.sign(y0 - y1 + 1e-6)
    wood(canvas, mask, 0.62 - 0.32 * (across + 1) / 2, seed, FACADE_NORMAL, height, False, ramps, 0.5)
    canvas.paint(mask & (across < -0.45), to_ramp(0.92, RAMPS[ramps[0]]))                               # le reflet du tournage
    return mask


def carve(canvas, mask, ramp="oak", light=0.95, dark=0.1):
    """Une sculpture en relief sur le bois : son bord haut-gauche prend le jour, son bord bas-droit l'ombre, et
    elle porte une ombre sur le fond, en bas à droite."""
    darken(canvas, shift(mask, 1, 1) & ~mask)
    canvas.paint(mask & ~shift(mask, -1, -1), to_ramp(dark, RAMPS[ramp]))
    canvas.paint(mask & ~shift(mask, 1, 1), to_ramp(light, RAMPS[ramp]))


def recess(canvas, mask, ramp="oak", light=0.85, dark=0.08):
    """Un panneau en creux : le bord haut-gauche dans l'ombre de la moulure, le bord bas-droit au jour."""
    canvas.paint(mask & ~shift(mask, 1, 1), to_ramp(dark, RAMPS[ramp]))
    canvas.paint(mask & ~shift(mask, -1, -1), to_ramp(light, RAMPS[ramp]))


def rosette(canvas, cx, cy, radius, petals=6):
    """Une fleur sculptée vue de face : `petals` pétales arrondis autour d'un cœur ; rend la fleur et son cœur."""
    angle = np.arctan2(canvas.ys + 0.5 - cy, canvas.xs + 0.5 - cx)
    reach = np.hypot(canvas.xs + 0.5 - cx, canvas.ys + 0.5 - cy)
    flower = reach < radius * (0.72 + 0.28 * np.abs(np.cos(petals / 2 * angle)))
    return flower, reach < radius * 0.38


def heart(canvas, cx, cy, size):
    """Un cœur, pointe en bas, de demi-largeur `size` points."""
    x, y = (canvas.xs + 0.5 - cx) / size, -(canvas.ys + 0.5 - cy) / size + 0.25
    return (x * x + y * y - 1) ** 3 - x * x * y ** 3 < 0


def knob(canvas, cx, cy, radius, ramp, height, shine=True):
    """Une boule (pommeau, bouton, perle) éclairée du nord-ouest, son point de lumière."""
    normal, lit = dome(canvas, cx, cy, radius, radius)
    ball = ellipse(canvas, cx, cy, radius, radius)
    canvas.paint(ball, to_ramp(0.18 + 0.85 * lit, RAMPS[ramp]), normal=normal, height=height)
    if shine:
        canvas.paint(ball & ellipse(canvas, cx - radius * 0.35, cy - radius * 0.4, max(radius * 0.3, 0.7), max(radius * 0.25, 0.6)), RAMPS[ramp][-1])
    return ball


def lace(canvas, x0, x1, y, ramp="linen", value=0.92):
    """Un bord de dentelle festonnée qui pend sous la ligne y : des festons de 3 points, un jour au milieu."""
    phase = (canvas.xs - x0) % 3
    scallop = (canvas.xs >= x0) & (canvas.xs <= x1) & ((canvas.ys == y + 1) | ((canvas.ys == y + 2) & (phase != 2)))
    canvas.paint(scallop, to_ramp(value - 0.15 * side(canvas, x0, x1), RAMPS[ramp]))
    canvas.paint(scallop & (canvas.ys == y + 1) & (phase == 2), to_ramp(value - 0.45, RAMPS[ramp]))         # le jour entre deux festons
    return scallop


def runner(canvas, mask, value, centre, half, seed):
    """Le tapis d'escalier rouge : deux galons d'or, un liseré bleu nuit, des losanges au milieu."""
    offset = np.abs(canvas.xs + 0.5 - centre) / np.maximum(half, 1)
    border = (offset > 0.68) & (offset <= 0.8)
    edge = offset > 0.86
    motif = (np.abs(canvas.xs + 0.5 - centre) / 1.6 + np.abs((canvas.ys % 7) - 3) / 2 < 1) & (offset < 0.45)
    weave = 0.06 * (((canvas.xs + canvas.ys) % 2) - 0.5) + 0.06 * (noise_2d(canvas, 2, 2, seed) - 0.5)
    canvas.paint(mask, to_ramps(value + weave - 0.08 * offset, [RAMPS["pack_red"], RAMPS["geranium"]], 0.35 + 0.3 * noise_2d(canvas, 4, 4, seed + 1), steps=4, substeps=5))
    canvas.paint(mask & border, to_ramp(value - 0.12 + weave, RAMPS["buttercup"]))
    canvas.paint(mask & edge, to_ramp(value - 0.05 + weave, RAMPS["navy_wool"]))
    canvas.paint(mask & motif, to_ramp(value - 0.1 + weave, RAMPS["buttercup"]))
    canvas.paint(mask & motif & (np.abs(canvas.xs + 0.5 - centre) < 0.8) & (np.abs((canvas.ys % 7) - 3) < 0.5), to_ramp(value, RAMPS["navy_wool"]))


# ---------------------------------------------------------------- les escaliers


def stair_up(canvas):
    """L'escalier de bois du rez-de-chaussée : il monte du sud vers le nord, contre le mur du fond, et entre en haut
    dans la trémie sombre du plafond, sous la poutre du chevêtre. Chaque marche a son giron de chêne au jour et sa
    contremarche dans l'ombre ; un tapis rouge tenu par des tringles de laiton les couvre ; à l'est, le limon porte
    les balustres tournés et la main courante d'acajou, qui part du gros poteau de la marche de départ.

    La rangée du bas de l'emprise (les trois premières marches, la marche de départ arrondie autour du poteau) est
    celle où le héros pose le pied : la plus claire de l'escalier. Le haut s'enfonce dans la trémie : le dessus de
    l'escalier est un peu plus étroit que son pied (la perspective), et les marches y raccourcissent. La balustrade
    est vue du milieu de l'escalier : le haut de ses balustres penche vers l'est, on les voit un à un."""
    foot = foot_of(canvas)                                                                 # 118
    rows = canvas.ys
    beam_top, beam_bottom = 12, 19
    bottoms = [float(foot)]
    for step in range(15):
        bottoms.append(bottoms[-1] - (11.6 - 0.45 * step))
    bottoms = [round(value) for value in bottoms]
    rise = np.clip((foot - rows) / foot, 0, 1)
    left, right = 6 + 5 * rise, 43 - 4 * rise
    inside = (canvas.xs >= left) & (canvas.xs <= right) & (rows <= foot)
    across = np.clip((canvas.xs - left) / (right - left), 0, 1)
    height = np.clip(0.45 * (foot - rows), 0, 255)
    light = np.clip((rows - beam_bottom) / 70, 0, 1) ** 0.6                                # la trémie assombrit le haut
    treads, risers, rods, noses = (np.zeros(canvas.rgba.shape[:2], bool) for _ in range(4))
    for step in range(15):
        low, high = bottoms[step], bottoms[step + 1]
        riser_top = low - round(0.42 * (low - high))
        riser = inside & (rows > riser_top) & (rows <= low)
        tread = inside & (rows > high) & (rows <= riser_top)
        tone = (0.04, -0.03, 0.02, -0.04, 0.03, -0.01)[step % 6]
        wear = 0.07 * np.clip(1 - np.abs(across - 0.45) * 3, 0, 1)                         # l'usure au milieu des girons
        wood(canvas, tread, 0.4 + 0.5 * light + tone + wear - 0.16 * across, 900 + step, UP, height)
        paint = 0.18 + 0.38 * light + tone - 0.12 * across + 0.05 * (noise_2d(canvas, 3, 1, 930 + step) - 0.5)        # contremarche peinte à la chaux
        canvas.paint(riser, to_ramps(paint, [RAMPS["whitewash"], RAMPS["chalk_cool"]], 0.4, steps=4, substeps=5), normal=FACADE_NORMAL, height=height)
        canvas.paint(inside & (rows == riser_top), to_ramp(0.6 + 0.45 * light - 0.25 * across, RAMPS["oak"]))   # le nez, au jour
        canvas.paint(inside & (rows == riser_top + 1), to_ramp(0.05 + 0.15 * light, RAMPS["whitewash"]))     # son ombre portée
        treads |= tread
        risers |= riser
        rods |= inside & (rows == high + 1)
        noses |= inside & (rows == riser_top)

    notches = np.isin(rows, [low + 1 for low in bottoms])
    for edge_x, value, seed in ((left - 4, 0.42, 960), (right + 1, 0.3, 961)):            # les deux limons
        stringer = (canvas.xs >= edge_x) & (canvas.xs < edge_x + 4) & (rows > beam_top) & (rows <= bottoms[1])
        wood(canvas, stringer, value * (0.45 + 0.6 * light) - 0.05 * (canvas.xs - edge_x), seed, UP, height, False)
        canvas.paint(stringer & (canvas.xs == np.floor(edge_x)), to_ramp(0.35 + 0.6 * light, RAMPS["oak"]))
        canvas.paint(stringer & notches, to_ramp(0.1 + 0.2 * light, RAMPS["oak"]))                                # l'encoche de chaque marche

    centre, half = (left + right) / 2, 0.27 * (right - left)
    carpet = (np.abs(canvas.xs + 0.5 - centre) < half) & (rows > beam_top) & (rows <= foot)
    runner(canvas, carpet & treads, 0.4 + 0.45 * light, centre, half, 970)
    runner(canvas, carpet & risers, 0.12 + 0.22 * light, centre, half, 971)
    canvas.paint(carpet & noses, to_ramp(0.45 + 0.5 * light, RAMPS["geranium"]))
    rod = rods & (np.abs(canvas.xs + 0.5 - centre) < half + 1)
    canvas.paint(rod, to_ramp(0.25 + 0.5 * light - 0.25 * across, RAMPS[BRASS]))
    for sign in (-1, 1):                                                                   # les pitons des tringles
        canvas.paint(rods & (np.abs(canvas.xs + 0.5 - (centre + sign * (half + 1))) < 1), to_ramp(0.2 + 0.4 * light, RAMPS["ochre"]))

    # la balustrade : le haut des balustres penche vers l'est (on la voit du milieu de l'escalier)
    lean, tall = 8, 15
    stringer_x = lambda y: 43 - 4 * np.clip((foot - y) / foot, 0, 1) + 2.5
    rail_x = lambda y: stringer_x(y + tall) + lean
    newel_top = 84
    for step in range(1, 12):
        low, high = bottoms[step], bottoms[step + 1]
        foot_y = (low + high) / 2
        if foot_y - tall < beam_top:
            break
        spindle(canvas, stringer_x(foot_y), foot_y, rail_x(foot_y - tall), foot_y - tall, 3.4, 980 + step, height, ("oak", "wood"))
    rail = (np.abs(canvas.xs + 0.5 - rail_x(rows)) < 2.4) & (rows < newel_top + 2) & (rows > beam_top)
    rail_across = np.clip((canvas.xs + 0.5 - rail_x(rows)) / 2.4, -1, 1)
    wood(canvas, rail, (0.22 + 0.6 * (0.35 + 0.65 * light)) * (1 - 0.55 * (rail_across + 1) / 2), 990, UP, height, False, RAIL_WOODS, 0.35)
    canvas.paint(rail & (rail_across < -0.6), to_ramp(0.45 + 0.45 * light, RAMPS["oak"]))                   # le poli de la main courante

    # la marche de départ : plus large, arrondie à l'est autour du gros poteau
    low, high = bottoms[0], bottoms[1]
    riser_top = low - round(0.42 * (low - high))
    curve = ((rows - high) / (low - high) - 0.5) * 2
    start = (canvas.xs > right) & (canvas.xs <= right + 17 - 4 * curve ** 2) & (rows > high) & (rows <= low)
    wood(canvas, start & (rows <= riser_top), 0.86 - 0.22 * side(canvas, 42, 60), 995, UP, height)
    wood(canvas, start & (rows > riser_top), 0.3 - 0.1 * side(canvas, 42, 60), 996, FACADE_NORMAL, height)
    canvas.paint(start & (rows == riser_top), to_ramp(1.0, RAMPS["oak"]))
    canvas.paint(start & (rows == riser_top + 1), to_ramp(0.08, RAMPS["oak"]))

    newel_x = 50
    newel = box(canvas, newel_x, newel_top + 4, newel_x + 8, high + 2)
    wood(canvas, newel, 0.66 - 0.4 * side(canvas, newel_x, newel_x + 8), 997, FACADE_NORMAL, height, False, RAIL_WOODS, 0.35)
    panel = box(canvas, newel_x + 2, newel_top + 9, newel_x + 6, high - 3)
    canvas.paint(panel & (canvas.xs == newel_x + 2), to_ramp(0.15, RAMPS["wood"]))
    canvas.paint(panel & (rows == newel_top + 9), to_ramp(0.15, RAMPS["wood"]))
    canvas.paint(panel & (canvas.xs == newel_x + 6), to_ramp(0.8, RAMPS["oak"]))
    canvas.paint(panel & (rows == high - 3), to_ramp(0.75, RAMPS["oak"]))
    cap = box(canvas, newel_x - 1, newel_top, newel_x + 9, newel_top + 3)
    wood(canvas, cap, 0.85 - 0.4 * side(canvas, newel_x - 1, newel_x + 9) - 0.16 * (rows - newel_top), 998, UP, height, True, RAIL_WOODS, 0.35)
    ball_x, ball_y = newel_x + 4.5, newel_top - 4
    normal, lit = dome(canvas, ball_x, ball_y, 4.6, 4.6)
    ball = ellipse(canvas, ball_x, ball_y, 4.6, 4.6)
    canvas.paint(ball, to_ramp(0.2 + 0.85 * lit, RAMPS[BRASS]), normal=normal, height=height)
    canvas.paint(ball & ellipse(canvas, ball_x - 1.6, ball_y - 1.8, 1.3, 1.1), RAMPS["buttercup"][-1])
    canvas.paint(box(canvas, newel_x + 2, newel_top - 1, newel_x + 7, newel_top - 1), to_ramp(0.35, RAMPS[BRASS]))

    # la trémie : l'escalier continue dans le noir de l'étage, au-dessus de la poutre du chevêtre
    hole = box(canvas, 2, 0, 59, beam_top - 1)
    depth = np.clip(rows / beam_top, 0, 1)
    stripes = np.isin(rows, [high + 1 for high in bottoms]) & (canvas.xs >= left) & (canvas.xs <= right)
    canvas.paint(hole, to_ramps(0.1 + 0.25 * depth + 0.3 * stripes * depth, [RAMPS["cave_dark"], RAMPS["navy_wool"]], 0.25 + 0.5 * depth, steps=4, substeps=5))
    canvas.paint(hole & (rows == beam_top - 1), to_ramp(0.75, RAMPS["oak"]))                                # le bord du plancher d'en haut
    beam = box(canvas, 0, beam_top, 61, beam_bottom)
    beam_value = np.select([rows == beam_top, rows <= beam_top + 2, rows >= beam_bottom], [0.92, 0.7, 0.16], 0.46)
    wood(canvas, beam, beam_value - 0.15 * side(canvas, 0, 61), 999, FACADE_NORMAL, 90)
    dentils = beam & (rows >= beam_bottom - 2) & (rows < beam_bottom) & (canvas.xs % 5 < 3)
    canvas.paint(dentils, to_ramp(0.62 - 0.2 * side(canvas, 0, 61), RAMPS["oak"]))
    darken(canvas, (rows > beam_bottom) & (rows <= beam_bottom + 5) & ~beam)
    finish(canvas, foot, warmth=0.06, coolness=0.08)
    outline(canvas, opaque(canvas))


def stair_down(canvas):
    """La trémie de l'étage : l'ouverture rectangulaire du plancher, bordée d'un cadre de chêne ; dedans, les marches
    descendent vers le nord et s'enfoncent dans le noir, sous le plancher du fond. Une balustrade basse la garde à
    l'ouest, au nord et à l'est : au nord, on la voit de face (main courante, balustres tournés, lisse basse) ; à
    l'ouest et à l'est, en enfilade, sa main courante file d'un poteau à l'autre. Le sud est ouvert entre deux
    poteaux à boule de laiton : on y entre par là."""
    foot = foot_of(canvas)                                                                 # 78
    rows = canvas.ys
    north_rim, south_rim, west, east = 28, 70, 14, 49
    hole = box(canvas, west, north_rim, east, south_rim - 1)
    across = side(canvas, west, east)
    height = np.clip(foot - rows, 0, 255) * 0.2

    # le mur du fond de la trémie (face au sud), qui s'enfonce dans le noir
    tread_depth, tread_rise = 10, 5
    visible = tread_depth - tread_rise
    reach = (south_rim - north_rim) / tread_depth * tread_rise                            # la profondeur où les marches passent sous le plancher
    wall_bottom = north_rim + round(reach)
    back = hole & (rows < wall_bottom)
    fall = (rows - north_rim) / max(reach, 1)
    boards = 0.07 * ((canvas.xs - west) % 6 == 0)
    canvas.paint(back, to_ramps(0.34 - 0.34 * fall - boards + 0.05 * (noise_2d(canvas, 1, 4, 1001) - 0.5), [RAMPS["wood"], RAMPS["cave_dark"]], 0.45 + 0.55 * fall,
                                steps=4, substeps=5), normal=FACADE_NORMAL, height=0)
    # les marches : chacune un peu plus bas et plus au nord, une bande de giron sous chaque nez
    carpet_half = 0.22 * (east - west)
    centre = (west + east) / 2
    step = 0
    while south_rim - (step + 1) * visible >= wall_bottom - visible:
        top_row, low_row = south_rim - (step + 1) * visible, south_rim - step * visible - 1
        band = hole & (rows >= max(top_row, wall_bottom)) & (rows <= low_row)
        dim = 1.0 - 0.13 * step
        within = (rows - top_row) / visible
        wood(canvas, band, dim * (0.7 - 0.45 * within) - 0.14 * across, 1010 + step, UP, height)
        carpet = band & (np.abs(canvas.xs + 0.5 - centre) < carpet_half)
        runner(canvas, carpet, dim * (0.55 - 0.35 * within), centre, carpet_half, 1020 + step)
        nose = hole & (rows == top_row) & (rows >= wall_bottom)
        canvas.paint(nose, to_ramp(dim * 1.02 - 0.25 * across, RAMPS["oak"]))
        canvas.paint(nose & (np.abs(canvas.xs + 0.5 - centre) < carpet_half), to_ramp(dim * 0.8, RAMPS["geranium"]))
        step += 1
    darken(canvas, hole & (rows >= wall_bottom) & (rows < wall_bottom + 3))
    darken(canvas, hole & ((canvas.xs <= west + 1) | (rows < north_rim + 2)))              # l'ombre du cadre sur les bords

    # le cadre de chêne, au niveau du plancher, et le nez de laiton du palier
    frame = box(canvas, west - 4, north_rim - 4, east + 4, south_rim + 2) & ~hole
    wood(canvas, frame, 0.74 - 0.18 * side(canvas, west - 4, east + 4) - 0.12 * (rows > south_rim), 1030, UP, 2)
    canvas.paint(frame & (rows == south_rim + 2), to_ramp(0.3, RAMPS["oak"]))
    canvas.paint(frame & ((canvas.xs == west - 4) | (rows == north_rim - 4)), to_ramp(0.95, RAMPS["oak"]))
    landing = box(canvas, west, south_rim, east, south_rim)
    canvas.paint(landing, to_ramp(0.95 - 0.4 * across, RAMPS[BRASS]))
    tongue = (np.abs(canvas.xs + 0.5 - centre) < carpet_half) & (rows > south_rim) & (rows <= foot - 1)      # le tapis du palier, qui y mène
    runner(canvas, tongue, 0.72 - 0.1 * (rows - south_rim) / 8, centre, carpet_half, 1029)
    fringe = (np.abs(canvas.xs + 0.5 - centre) < carpet_half - 1) & (rows == foot) & (canvas.xs % 2 == 0)
    canvas.paint(fringe, to_ramp(0.8, RAMPS["linen"]))

    tall = 13
    # à l'ouest et à l'est, la main courante en enfilade, du poteau du fond au poteau de l'entrée
    for rail_x, seed, shade_shift in ((west - 2.5, 1060, 0.0), (east + 3.5, 1070, 0.12)):
        rail_side = (np.abs(canvas.xs + 0.5 - rail_x) < 2.3) & (rows >= north_rim - 3 - tall) & (rows <= south_rim + 1 - tall)
        offset = np.clip((canvas.xs + 0.5 - rail_x) / 2.3, -1, 1)
        wood(canvas, rail_side, 0.86 - 0.45 * (offset + 1) / 2 - shade_shift, seed, UP, tall, False, RAIL_WOODS, 0.35)
        canvas.paint(rail_side & (offset < -0.6), to_ramp(0.9 - shade_shift, RAMPS["oak"]))                   # le poli
        for y in range(north_rim + 2, south_rim - 3, 6):                                   # les têtes des balustres, sous la main courante
            head = (np.abs(canvas.xs + 0.5 - rail_x) < 1.6) & (rows == y - tall + 3)
            canvas.paint(head, to_ramp(0.25 - shade_shift, RAMPS["wood"]))
    # au nord, la balustrade de face : balustres tournés, lisse basse, main courante
    rail_foot = north_rim - 4
    for x in range(west, east + 1, 5):
        spindle(canvas, x + 1, rail_foot - 1, x + 1, rail_foot - tall + 3, 3.4, 1040 + x, standing(canvas, rail_foot))
    sill = box(canvas, west - 4, rail_foot - 2, east + 4, rail_foot)
    wood(canvas, sill, 0.58 - 0.2 * side(canvas, west, east) - 0.12 * (rows - rail_foot + 2), 1050, FACADE_NORMAL, standing(canvas, rail_foot))
    handrail = box(canvas, west - 4, rail_foot - tall, east + 4, rail_foot - tall + 3)
    wood(canvas, handrail, np.where(rows <= rail_foot - tall + 1, 0.86, 0.4) - 0.22 * side(canvas, west, east), 1051, UP, standing(canvas, rail_foot), True, RAIL_WOODS, 0.35)
    # les quatre poteaux, aux coins du cadre, chacun sa boule de laiton
    for post_x, post_foot in ((west - 6, rail_foot), (east + 1, rail_foot), (west - 6, south_rim + 2), (east + 1, south_rim + 2)):
        post_top = post_foot - tall - 2
        post = box(canvas, post_x, post_top, post_x + 5, post_foot)
        wood(canvas, post, 0.7 - 0.45 * side(canvas, post_x, post_x + 5), 1080 + post_x + post_foot, FACADE_NORMAL, standing(canvas, post_foot), False, RAIL_WOODS, 0.35)
        canvas.paint(box(canvas, post_x - 1, post_top, post_x + 6, post_top + 1), to_ramp(0.88, RAMPS["oak"]))
        canvas.paint(box(canvas, post_x - 1, post_top + 2, post_x + 6, post_top + 2), to_ramp(0.25, RAMPS["oak"]))
        canvas.paint(box(canvas, post_x + 1, post_top + 5, post_x + 1, post_foot - 3), to_ramp(0.15, RAMPS["wood"]))   # la cannelure
        normal, lit = dome(canvas, post_x + 3, post_top - 2.5, 3, 3)
        canvas.paint(ellipse(canvas, post_x + 3, post_top - 2.5, 3, 3), to_ramp(0.2 + 0.85 * lit, RAMPS[BRASS]), normal=normal, height=standing(canvas, post_foot))
        dot(canvas, post_x + 2, post_top - 4, RAMPS["buttercup"][-1])
    finish(canvas, foot, warmth=0.05, coolness=0.08)
    outline(canvas, opaque(canvas))


# ---------------------------------------------------------------- les chambres

CHERRY = ("earth_red", "oak")             # le merisier du grand lit : plus rouge, plus chaud que le chêne


def double_bed(canvas):
    """Le grand lit des parents, en merisier : un haut chevet cintré dont le panneau porte une rose sculptée, deux
    oreillers brodés au point de croix et bordés de dentelle, le drap retourné à jours, l'édredon d'indienne rouge
    à fleurs d'or, piqué en losanges et bien gonflé, un châle au crochet plié au pied ; le pied de lit, bas."""
    foot = foot_of(canvas)                                                                 # 78
    rows, cols = canvas.ys, canvas.xs
    crown = 5 + 6 * (np.abs(cols + 0.5 - 32) / 26) ** 1.6
    head = (cols >= 6) & (cols <= 57) & (rows >= crown) & (rows <= 38)
    wood(canvas, head, 0.6 - 0.22 * side(canvas, 6, 57) - 0.1 * (rows > 32), 1100, FACADE_NORMAL, standing(canvas, 44), True, CHERRY, 0.4)
    canvas.paint(head & (rows < crown + 1.5), to_ramp(0.95 - 0.3 * side(canvas, 6, 57), RAMPS["oak"]))
    canvas.paint(head & (rows >= crown + 2.5) & (rows < crown + 3.5), to_ramp(0.2, RAMPS["earth_red"]))
    panel = (cols >= 12) & (cols <= 51) & (rows >= crown + 6) & (rows <= 30)
    wood(canvas, panel, 0.45 - 0.2 * side(canvas, 12, 51), 1101, FACADE_NORMAL, standing(canvas, 44), False, CHERRY, 0.55)
    recess(canvas, panel, "earth_red", 0.85, 0.1)
    rose, rose_heart = rosette(canvas, 32, 20, 5.5)
    leaves = ellipse(canvas, 23.5, 21.5, 4.2, 1.8) | ellipse(canvas, 40.5, 21.5, 4.2, 1.8) | ellipse(canvas, 27, 26, 2.6, 1.3) | ellipse(canvas, 37, 26, 2.6, 1.3)
    wood(canvas, rose | leaves, 0.7 - 0.2 * side(canvas, 20, 44), 1102, FACADE_NORMAL, standing(canvas, 44), True, CHERRY, 0.4)
    carve(canvas, rose | leaves, "oak", 0.98, 0.12)
    canvas.paint(rose_heart, to_ramp(0.82 - 0.3 * side(canvas, 30, 34), RAMPS["oak"]))
    carve(canvas, rose_heart, "oak", 1.0, 0.2)

    # les oreillers brodés : un galon au point de croix le long du bord, un bouquet au coin, la dentelle dessous
    for centre_x, seed in ((19.5, 1110), (44.5, 1111)):
        reach = (np.abs(cols + 0.5 - centre_x) / 12.5) ** 4 + (np.abs(rows + 0.5 - 38.5) / 6) ** 4
        pillow = reach < 1
        normal, lit = dome(canvas, centre_x, 38.5, 13, 6.5)
        crease = 0.12 * np.exp(-((cols + 0.5 - centre_x) / 2.5) ** 2) * (rows < 40)
        cloth(canvas, pillow, 0.42 + 0.6 * lit - crease, ("linen", "whitewash"), 0.6, normal, 18, seed)
        band = pillow & (rows >= 41) & (rows <= 42) & (np.abs(cols + 0.5 - centre_x) < 10)
        canvas.paint(band & ((cols + rows) % 2 == 0), to_ramp(0.62, RAMPS["geranium"]))
        canvas.paint(band & ((cols + rows) % 2 == 1) & (cols % 4 == 0), to_ramp(0.55, RAMPS["shutter_blue"]))
        corner_x = centre_x - 8
        canvas.paint(box(canvas, corner_x - 1, 36, corner_x, 37), to_ramp(0.7, RAMPS["geranium"]))      # le bouquet du coin
        canvas.paint(box(canvas, corner_x + 2, 37, corner_x + 3, 38), to_ramp(0.65, RAMPS["shutter_blue"]))
        canvas.paint(box(canvas, corner_x, 38, corner_x + 1, 39), to_ramp(0.55, RAMPS["fern"]))
        lace(canvas, centre_x - 11, centre_x + 10, 43, "linen", 0.95)

    # le drap retourné, à jours
    sheet = box(canvas, 4, 46, 59, 50)
    cloth(canvas, sheet, 0.95 - 0.05 * (rows - 46) - 0.15 * side(canvas, 4, 59), ("whitewash", "linen"), 0.3, UP, 17, 1112)
    canvas.paint(sheet & (rows == 48) & (cols % 3 == 0), to_ramp(0.45, RAMPS["linen"]))
    canvas.paint(sheet & (rows == 50), to_ramp(0.55, RAMPS["shutter_blue"]))

    # l'édredon : indienne rouge à fleurs, piqué en losanges, chaque losange gonflé
    quilt = box(canvas, 2, 51, 61, 72) & ~(box(canvas, 2, 70, 3, 72) | box(canvas, 60, 70, 61, 72))
    slant_u, slant_v = (cols + rows) / 10, (cols - rows) / 10
    cell_u, cell_v = np.floor(slant_u), np.floor(slant_v)
    centre_x, centre_y = 5 * (cell_u + cell_v + 1), 5 * (cell_u - cell_v)
    puff = shade((cols + 0.5 - centre_x) / 3.5, (rows + 0.5 - centre_y) / 3.5, 0.9)
    seam = (np.abs(slant_u - np.round(slant_u)) < 0.06) | (np.abs(slant_v - np.round(slant_v)) < 0.06)
    fall = np.clip((rows - 66) / 6, 0, 1)                                                  # le bord qui tombe sur le pied du lit
    value = 0.3 + 0.55 * puff - 0.14 * side(canvas, 2, 61) - 0.25 * fall - 0.22 * seam
    cloth(canvas, quilt, value, ("pack_red", "geranium", "berry"), 0.35 + 0.25 * noise_2d(canvas, 6, 6, 1113), UP, 16, 1114)
    flower = quilt & ~seam & ((cell_u + 2 * cell_v) % 3 == 0) & (np.abs(cols + 0.5 - centre_x) + np.abs(rows + 0.5 - centre_y) < 2.1)
    canvas.paint(flower, to_ramp(0.55 + 0.4 * puff, RAMPS["buttercup"]))
    canvas.paint(quilt & ~seam & ((cell_u + 2 * cell_v) % 3 == 0) & (np.abs(cols + 0.5 - centre_x) < 0.6) & (np.abs(rows + 0.5 - centre_y) < 0.6), to_ramp(0.6, RAMPS["pack_red"]))
    sprig = quilt & ~seam & ((cell_u + 2 * cell_v) % 3 == 1) & (np.abs(cols + 0.5 - centre_x - (rows + 0.5 - centre_y)) < 0.7) & (np.abs(rows + 0.5 - centre_y) < 1.6)
    canvas.paint(sprig, to_ramp(0.45 + 0.4 * puff, RAMPS["fern"]))
    canvas.paint(quilt & (cols == 2), to_ramp(0.25, RAMPS["pack_red"]))
    # le châle au crochet, plié au pied : des carrés de couleur cerclés de crème
    shawl = box(canvas, 8, 63, 55, 68)
    square = ((cols - 8) // 6 + (rows - 62) // 6 * 3) % 4
    shawl_ramps = [RAMPS[name] for name in ("buttercup", "fern", "shutter_blue", "ragged_robin")]
    granny = to_ramps(0.7 - 0.2 * side(canvas, 8, 55) - 0.12 * (rows > 64) + 0.06 * (((cols + rows) % 2) - 0.5), shawl_ramps, square / 3, steps=1, substeps=5)
    canvas.paint(shawl, granny, normal=UP, height=17)
    canvas.paint(shawl & (((cols - 8) % 6 == 0) | (rows == 63) | (np.abs((cols - 8) % 6 - 3) + np.abs((rows - 62) % 6 - 3) < 1)), to_ramp(0.85 - 0.2 * side(canvas, 8, 55), RAMPS["linen"]))
    canvas.paint(box(canvas, 8, 69, 55, 69) & (cols % 2 == 0), to_ramp(0.6, RAMPS["linen"]))     # la frange

    # le pied de lit, bas, et les quatre montants à boule
    footboard = box(canvas, 3, 70, 60, foot)
    wood(canvas, footboard, 0.52 - 0.2 * side(canvas, 3, 60), 1115, FACADE_NORMAL, standing(canvas, foot), True, CHERRY, 0.4)
    canvas.paint(box(canvas, 3, 70, 60, 70), to_ramp(0.9, RAMPS["oak"]))
    foot_panel = box(canvas, 10, 72, 53, foot - 2)
    recess(canvas, foot_panel, "earth_red", 0.8, 0.1)
    for post_x, top, bottom, seed in ((1, 10, 44, 1120), (57, 10, 44, 1121), (1, 66, foot, 1122), (57, 66, foot, 1123)):
        post = box(canvas, post_x, top, post_x + 5, bottom)
        wood(canvas, post, 0.72 - 0.45 * side(canvas, post_x, post_x + 5) - (0.08 if post_x > 30 else 0), seed, FACADE_NORMAL, standing(canvas, bottom), False, CHERRY, 0.4)
        canvas.paint(box(canvas, post_x - 1, top, post_x + 6, top + 1), to_ramp(0.85, RAMPS["oak"]))
        knob(canvas, post_x + 2.5, top - 2.5, 3.2, "earth_red", standing(canvas, bottom))
    finish(canvas, foot)
    outline(canvas, opaque(canvas))


def teddy_bear(canvas, centre_x, top):
    """Un ours en peluche assis, de face : tête ronde, oreilles, museau clair, yeux de bouton, nœud rouge ; cerné,
    pour se détacher de l'oreiller et de la couverture."""
    head_y, body_y = top + 6, top + 14
    body = ellipse(canvas, centre_x, body_y, 5.5, 5)
    arms = ellipse(canvas, centre_x - 5.5, body_y - 0.5, 2, 3.2) | ellipse(canvas, centre_x + 5.5, body_y - 0.5, 2, 3.2)
    paws = ellipse(canvas, centre_x - 3, body_y + 4.5, 2.4, 1.8) | ellipse(canvas, centre_x + 3, body_y + 4.5, 2.4, 1.8)
    ears = ellipse(canvas, centre_x - 4.5, top + 2, 2.3, 2.3) | ellipse(canvas, centre_x + 4.5, top + 2, 2.3, 2.3)
    head = ellipse(canvas, centre_x, head_y, 5.6, 5)
    fur = 0.07 * (noise_2d(canvas, 1, 1, 1130) - 0.5)
    for part, cx, cy, rx, ry in ((body | arms | paws, centre_x, body_y, 6.5, 6), (ears | head, centre_x, head_y, 6, 5.5)):
        normal, lit = dome(canvas, cx, cy, rx, ry)
        canvas.paint(part, to_ramps(0.32 + 0.62 * lit + fur, [RAMPS["hair_brown"], RAMPS["ochre"]], 0.5, steps=4, substeps=5), normal=normal, height=20)
    canvas.paint(ellipse(canvas, centre_x - 4.5, top + 2.3, 1, 1) | ellipse(canvas, centre_x + 4.5, top + 2.3, 1, 1), to_ramp(0.7, RAMPS["shell"]))
    canvas.paint(ellipse(canvas, centre_x, body_y + 1, 3, 3), to_ramp(0.7 - 0.15 * side(canvas, centre_x - 3, centre_x + 3), RAMPS["sand"]))   # le ventre
    canvas.paint(paws, to_ramp(0.72, RAMPS["shell"]))
    muzzle = ellipse(canvas, centre_x, head_y + 2, 2.6, 1.9)
    canvas.paint(muzzle, to_ramp(0.88 - 0.2 * side(canvas, centre_x - 2, centre_x + 2), RAMPS["sand"]))
    canvas.paint(box(canvas, centre_x - 1, head_y + 1, centre_x, head_y + 1), RAMPS["eye"][0])                        # la truffe
    for eye_x in (centre_x - 3, centre_x + 2):
        canvas.paint(box(canvas, eye_x, head_y - 1, eye_x, head_y), RAMPS["eye"][0])
    dot(canvas, centre_x - 3, head_y - 1, RAMPS["eye"][2])
    bow = ellipse(canvas, centre_x - 1.6, top + 10.5, 1.6, 1.1) | ellipse(canvas, centre_x + 1.6, top + 10.5, 1.6, 1.1)
    canvas.paint(bow, to_ramp(0.7 - 0.25 * side(canvas, centre_x - 3, centre_x + 3), RAMPS["shutter_red"]))
    dot(canvas, centre_x, top + 10, RAMPS["shutter_red"][1])
    bear = body | arms | paws | ears | head
    outline(canvas, bear)
    return bear


def child_bed(canvas):
    """Le petit lit de l'enfant, peint en bleu : un cœur découpé dans le chevet, des fleurettes peintes, l'oreiller
    à ruban, la couverture en patchwork (chaque carré son tissu : pois, rayures, vichy, fleurettes) et l'ours en
    peluche assis contre l'oreiller."""
    foot = foot_of(canvas)                                                                 # 70
    rows, cols = canvas.ys, canvas.xs
    crown = 4 + 4 * ((cols + 0.5 - 16) / 12) ** 2
    head = (cols >= 4) & (cols <= 27) & (rows >= crown) & (rows <= 26)
    paint_value = 0.62 - 0.22 * side(canvas, 4, 27) + 0.05 * (noise_2d(canvas, 1, 4, 1140) - 0.5)
    canvas.paint(head, to_ramps(paint_value, [RAMPS["shutter_blue"], RAMPS["boat_blue"]], 0.4, steps=4, substeps=5), normal=FACADE_NORMAL, height=standing(canvas, 30))
    canvas.paint(head & (rows < crown + 1.5), to_ramp(0.95, RAMPS["shutter_blue"]))
    for flower_x in (8, 23):                                                               # les fleurettes peintes
        petals = (np.abs(cols + 0.5 - flower_x - 0.5) + np.abs(rows + 0.5 - 15.5) < 2.2) & ~((np.abs(cols + 0.5 - flower_x - 0.5) < 0.6) & (np.abs(rows + 0.5 - 15.5) < 0.6))
        canvas.paint(petals, to_ramp(0.9, RAMPS["whitewash"]))
        dot(canvas, flower_x, 15, RAMPS["buttercup"][3])
        canvas.paint(box(canvas, flower_x, 18, flower_x, 20), RAMPS["fern"][2])
    cut = heart(canvas, 16, 12, 3.6) & head
    canvas.rgba[cut] = 0
    canvas.relief[cut] = False
    canvas.paint(shift(cut, 1, 1) & ~cut & head, to_ramp(0.2, RAMPS["shutter_blue"]))       # l'épaisseur du bois dans la découpe

    pillow_normal, pillow_lit = dome(canvas, 16, 25, 11.5, 4.5)
    pillow = ellipse(canvas, 16, 25, 11.5, 4.5)
    cloth(canvas, pillow, 0.5 + 0.5 * pillow_lit, ("linen", "whitewash"), 0.6, pillow_normal, 14, 1141)
    lace(canvas, 6, 26, 28, "linen", 0.95)
    sheet = box(canvas, 3, 30, 28, 33)
    cloth(canvas, sheet, 0.95 - 0.06 * (rows - 30) - 0.15 * side(canvas, 3, 28), ("whitewash", "linen"), 0.3, UP, 13, 1142)

    # la couverture en patchwork
    quilt = box(canvas, 2, 34, 29, 60)
    patch_x, patch_y = (cols - 2) // 7, (rows - 34) // 7
    kind = (patch_x * 3 + patch_y * 2) % 4
    fabric = (patch_x * 5 + patch_y * 3) % 6
    local_x, local_y = (cols - 2) % 7, (rows - 34) % 7
    pattern = np.select([kind == 0, kind == 1, kind == 2],
                        [((local_x + local_y) % 4 == 0) & (local_y % 2 == 0),                 # les pois
                         local_y % 3 == 0,                                                   # les rayures
                         ((local_x // 2 + local_y // 2) % 2 == 0)],                          # le vichy
                        (np.abs(local_x - 3) + np.abs(local_y - 3) < 2) & ((local_x + local_y) % 2 == 0))  # la fleurette
    patch_ramps = [RAMPS[name] for name in ("shutter_red", "buttercup", "boat_blue", "fern", "ragged_robin", "shell_orange")]
    value = 0.62 - 0.2 * side(canvas, 2, 29) - 0.12 * np.clip((rows - 55) / 5, 0, 1) + 0.05 * (((cols + rows) % 2) - 0.5)
    canvas.paint(quilt, to_ramps(value, patch_ramps, fabric / 5, steps=1, substeps=5), normal=UP, height=12)
    canvas.paint(quilt & pattern, to_ramps(value + 0.3, [RAMPS["whitewash"], RAMPS["buttercup"]], (kind == 3) * 1.0, steps=1, substeps=5))
    seams = quilt & ((local_x == 0) | (local_y == 0)) & ((cols + rows) % 2 == 0)
    canvas.paint(seams, to_ramp(0.9 - 0.2 * side(canvas, 2, 29), RAMPS["linen"]))
    canvas.paint(quilt & ((cols == 2) | (cols == 29)), to_ramp(0.3, RAMPS["navy_wool"]))   # le biais qui borde la couverture
    teddy_bear(canvas, 11, 19)

    footboard = box(canvas, 3, 59, 28, foot)
    canvas.paint(footboard, to_ramps(0.55 - 0.22 * side(canvas, 3, 28) + 0.05 * (noise_2d(canvas, 1, 4, 1143) - 0.5), [RAMPS["shutter_blue"], RAMPS["boat_blue"]], 0.4, steps=4, substeps=5),
                 normal=FACADE_NORMAL, height=standing(canvas, foot))
    canvas.paint(box(canvas, 3, 59, 28, 59), to_ramp(0.95, RAMPS["shutter_blue"]))
    star = (np.abs(cols + 0.5 - 16) + np.abs(rows + 0.5 - 64.5) * 1.6 < 3) | (np.abs(cols + 0.5 - 16) * 1.6 + np.abs(rows + 0.5 - 64.5) < 3)
    canvas.paint(star, to_ramp(0.85, RAMPS["buttercup"]))
    for post_x, top, bottom in ((1, 8, 32), (27, 8, 32), (1, 56, foot), (27, 56, foot)):
        post = box(canvas, post_x, top, post_x + 3, bottom)
        canvas.paint(post, to_ramp(0.7 - 0.4 * side(canvas, post_x, post_x + 3) - (0.08 if post_x > 16 else 0), RAMPS["shutter_blue"]), normal=FACADE_NORMAL, height=standing(canvas, bottom))
        knob(canvas, post_x + 1.5, top - 1.5, 2.2, "whitewash", standing(canvas, bottom))
    finish(canvas, foot)
    outline(canvas, opaque(canvas))


def cradle(canvas):
    """Le berceau de bois blond, vu de côté (sa longueur d'ouest en est) : deux patins courbes, une nacelle à
    barreaux tournés qui laissent voir le linge, la couverture bleu ciel à étoiles bordée de dentelle, et à l'ouest
    la capote de lin blanc, son ruban bleu, son volant, l'oreiller à l'abri dessous."""
    foot = foot_of(canvas)                                                                 # 38
    rows, cols = canvas.ys, canvas.xs
    for centre_x, seed in ((8, 1150), (24, 1151)):                                         # les patins, en croissant
        curve = 37 - 3.2 * ((cols + 0.5 - centre_x) / 7) ** 2
        rocker = (rows <= curve) & (rows > curve - 2.6) & (np.abs(cols + 0.5 - centre_x) < 7.5)
        wood(canvas, rocker, 0.62 - 0.3 * side(canvas, centre_x - 7, centre_x + 7) - 0.15 * (rows > curve - 1), seed, FACADE_NORMAL, standing(canvas, foot))
        wood(canvas, box(canvas, centre_x - 1, 31, centre_x, 34), 0.38, seed + 2, FACADE_NORMAL, standing(canvas, foot), False)

    # la nacelle : le linge entre les barreaux, les barreaux, les deux traverses
    basket = box(canvas, 3, 21, 28, 31)
    canvas.paint(basket, to_ramps(0.85 - 0.25 * side(canvas, 3, 28) - 0.1 * (rows > 27), [RAMPS["whitewash"], RAMPS["glass"]], 0.5, steps=4, substeps=5))
    bars = basket & ((cols - 3) % 3 != 2)
    bulge = np.abs(np.sin(np.pi * (rows - 21) / 10 * 2))                                     # le tournage des barreaux
    wood(canvas, bars & ((cols - 3) % 3 == 0) | bars & (bulge > 0.5), 0.72 - 0.3 * side(canvas, 3, 28), 1155, FACADE_NORMAL, standing(canvas, foot), False)
    wood(canvas, bars & ~(((cols - 3) % 3 == 0) | (bulge > 0.5)), 0.5 - 0.3 * side(canvas, 3, 28), 1156, FACADE_NORMAL, standing(canvas, foot), False)
    bottom_rail = box(canvas, 2, 30, 29, 32)
    wood(canvas, bottom_rail, 0.5 - 0.25 * side(canvas, 2, 29) - 0.1 * (rows - 30), 1157, FACADE_NORMAL, standing(canvas, foot))
    # le dessus : la couverture bleu ciel à étoiles, sa dentelle, le bord de la nacelle
    blanket = box(canvas, 10, 15, 28, 20)
    cloth(canvas, blanket, 0.72 - 0.2 * side(canvas, 10, 28) - 0.06 * (rows - 15), ("glass", "boat_blue"), 0.65, UP, 12, 1153)
    stars = blanket & ((((cols * 3 + rows * 5) % 9) == 0) | (((cols * 3 + rows * 5) % 9 == 1) & (cols % 2 == 0)))
    canvas.paint(stars, to_ramp(0.9, RAMPS["buttercup"]))
    canvas.paint(box(canvas, 10, 15, 28, 15), to_ramp(0.97, RAMPS["whitewash"]))           # le revers du drap
    lace(canvas, 11, 28, 19, "whitewash", 0.95)
    rim = box(canvas, 2, 20, 29, 21)
    wood(canvas, rim, 0.86 - 0.3 * side(canvas, 2, 29) - 0.2 * (rows - 20), 1154, UP, 12)

    # la capote, à l'ouest : un quart de dôme de lin ouvert vers l'est, l'ombre dedans, l'oreiller
    hood_normal, hood_lit = dome(canvas, 13, 20, 12, 17)
    hood = ellipse(canvas, 13, 20, 12, 17) & (rows < 20) & (cols < 14)
    cloth(canvas, hood, 0.42 + 0.6 * hood_lit, ("linen", "whitewash"), 0.5, hood_normal, 24, 1152)
    ribs = hood & (np.abs(((np.arctan2(rows + 0.5 - 20, cols + 0.5 - 13) * 6) % np.pi) - np.pi / 2) < 0.22)
    canvas.paint(ribs, to_ramp(0.35 + 0.35 * hood_lit, RAMPS["linen"]))
    ribbon = hood & (np.abs(np.hypot((cols + 0.5 - 13) / 12, (rows + 0.5 - 20) / 17) - 0.8) < 0.06)
    canvas.paint(ribbon, to_ramp(0.45 + 0.45 * hood_lit, RAMPS["boat_blue"]))
    inside = ellipse(canvas, 13, 20, 5, 13) & (rows < 20) & (cols >= 13) & ~blanket
    canvas.paint(inside, to_ramps(0.18 + 0.22 * (rows - 7) / 13, [RAMPS["linen"], RAMPS["navy_wool"]], 0.6, steps=4, substeps=5))
    pillow = ellipse(canvas, 14, 16.5, 3.6, 2.4)
    canvas.paint(pillow, to_ramp(0.8 - 0.25 * side(canvas, 11, 17), RAMPS["whitewash"]), normal=UP, height=14)
    frill = (np.abs(np.hypot((cols + 0.5 - 13) / 12.5, (rows + 0.5 - 20) / 17.5) - 1) < 0.07) & (rows < 20) & (cols < 15) & ((cols + rows) % 3 != 0)
    frill |= (np.abs(cols + 0.5 - 13.5) < 1) & (rows >= 3) & (rows < 20) & (rows % 3 != 0)
    canvas.paint(frill, to_ramp(0.97, RAMPS["whitewash"]))
    knob(canvas, 8, 4.5, 2, "boat_blue", 26)                                                # le nœud du ruban
    canvas.paint(box(canvas, 6, 6, 6, 9) | box(canvas, 9, 6, 9, 8), to_ramp(0.5, RAMPS["boat_blue"]))
    finish(canvas, foot)
    outline(canvas, opaque(canvas))


PIECES = [
    Piece("stair_up", 2, 3.75, 0, 3.69, False, stair_up),
    Piece("stair_down", 2, 2.5, 0, 2.44, False, stair_down),
    Piece("double_bed", 2, 2.5, 0, 2.44, False, double_bed),
    Piece("child_bed", 1, 2.25, 0, 2.19, False, child_bed),
    Piece("cradle", 1, 1.25, 0, 1.19, False, cradle),
]
