"""Les repères neufs du marais (lot 7 ; conception : docs/conception/2026-12-21-marais-lot7-lieux-constructions.md ;
formes : projet-l/recherche/2026-12-18-constructions-objets-marais-audomarois.md, sections 2 et 3).

- `marsh_observatory` : l'observatoire de la roselière (coin E), comme ceux du Romelaëre : une cabane de planches de
  chêne grisées sur pilotis courts, un toit d'une seule pente très débordant (haut à l'est, bas à l'ouest : la pente se
  lit sur la façade), une rangée de trappes d'observation ouvertes, un petit escalier de planches devant la porte, et
  la roselière tout autour, qui monte contre les pilotis.
- `marsh_washhouse` : le vieux lavoir (coin H), près d'une source claire (marsh_landmarks_2.py).
- `marsh_great_tree` : le grand arbre de Bourrasque (lieu D), un saule têtard géant (marsh_great_tree.py, D58).

Vue du jeu (charte) : le sol n'est pas raccourci ; un point à `z` points au-dessus du sol monte à l'écran de `z`. Les
emprises viennent du plan (CONSTRUCTION_PIECES, seule source) ; l'emprise est centrée en largeur au bas de l'image, son
bord sud à FOOT points du bas (comme les maisons). On aborde chaque repère par le sud, au milieu de son emprise.
Lumière du nord-ouest : ce qui regarde l'ouest est clair ; une façade sud est peinte claire à la main (charte).
Les aides de ce module (emprise, trait local, peinture par rampes, galets, roseau, planches grisées, poteau) servent
aux trois repères et à d'autres modules du lot 7 qui les importent (marsh_landmarks_more.py) : garder leurs signatures.
"""
import numpy as np
from kit.canvas import darken, fbm, noise_2d, outline, shift, to_ramp, to_ramps
from kit.charter import CELL, RAMPS
from kit.house_parts import FACADE_NORMAL, UP, box, dot
from kit.strokes import bezier, contact_shadow, ellipse, segment
from maps.marsh_plan import CONSTRUCTION_PIECES
from pieces import Piece

FOOT = 8                                           # le pied de l'emprise, en points au-dessus du bas de l'image
RELIEF_TOP = 255                                   # la plus grande hauteur que porte le relief (kit/canvas.py)
SILVER_WOOD = ("sandstone", "chalk_cool", "wet_chalk")   # le chêne grisé argent, lavé par la pluie
REED_GREENS = ("marram", "fen_cool", "fen_warm")


def footprint(canvas, name):
    """L'emprise d'une pièce dans son image, en points : (ouest, est, nord, pied)."""
    width, depth = CONSTRUCTION_PIECES[name]
    west = (canvas.width_px - width * CELL) / 2
    foot = canvas.height_px - FOOT
    return west, west + width * CELL, foot - depth * CELL, foot


def landmark_piece(name, cells_w, cells_h, draw):
    """La pièce d'un repère : l'ancre est le bord ouest de l'emprise centrée, au pied (FOOT points du bas)."""
    width, _ = CONSTRUCTION_PIECES[name]
    return Piece(name, cells_w, cells_h, (cells_w - width) / 2, cells_h - FOOT / CELL, False, draw)


def ramps_of(names):
    return [RAMPS[name] for name in names]


def local_stroke(canvas, points, width_start, width_end=None, across=False):
    """Comme kit.strokes.stroke, mais calculé dans la seule boîte du trait (un grand arbre en pose des centaines) :
    (masque, fraction de 0 au début à 1 à la fin) ; avec `across`, aussi l'écart de chaque point à l'axe du trait (en x,
    en y, rapporté au rayon : de -1 à 1), pour l'éclairer comme un cylindre."""
    width_end = width_start if width_end is None else width_end
    points = np.asarray(points, float)
    pad = max(width_start, width_end) / 2 + 1
    left, right = int(max(np.floor(points[:, 0].min() - pad), 0)), int(min(np.ceil(points[:, 0].max() + pad) + 1, canvas.width_px))
    top, bottom = int(max(np.floor(points[:, 1].min() - pad), 0)), int(min(np.ceil(points[:, 1].max() + pad) + 1, canvas.height_px))
    mask, along = np.zeros(canvas.xs.shape, bool), np.zeros(canvas.xs.shape)
    offset_x, offset_y = np.zeros(canvas.xs.shape), np.zeros(canvas.xs.shape)
    if left < right and top < bottom:
        xs, ys = canvas.xs[top:bottom, left:right] + 0.5, canvas.ys[top:bottom, left:right] + 0.5
        best = np.full(xs.shape, np.inf)
        inside_all, along_local = np.zeros(xs.shape, bool), np.zeros(xs.shape)
        local_x, local_y = np.zeros(xs.shape), np.zeros(xs.shape)
        count = len(points)
        for index, (x, y) in enumerate(points):
            fraction = index / max(count - 1, 1)
            radius = max((width_start + (width_end - width_start) * fraction) / 2, 0.5)
            distance = (xs - x) ** 2 + (ys - y) ** 2
            inside = distance <= radius * radius
            closer = inside & (distance < best)
            along_local[closer], best[closer] = fraction, distance[closer]
            if across:
                local_x[closer], local_y[closer] = (xs - x)[closer] / radius, (ys - y)[closer] / radius
            inside_all |= inside
        mask[top:bottom, left:right], along[top:bottom, left:right] = inside_all, along_local
        offset_x[top:bottom, left:right], offset_y[top:bottom, left:right] = local_x, local_y
    if across:
        return mask, along, np.clip(offset_x, -1, 1), np.clip(offset_y, -1, 1)
    return mask, along


def paint_ramps(canvas, mask, value, ramp_names, choice=0.5, normal=None, height=None, steps=4, substeps=4):
    """Peint `mask` dans les rampes nommées, en ne calculant la couleur que sous le masque."""
    colours = np.zeros(canvas.rgb.shape, np.uint8)
    value = np.broadcast_to(value, mask.shape)[mask]
    choice = np.broadcast_to(choice, mask.shape)[mask]
    if len(ramp_names) == 1:
        colours[mask] = to_ramp(value, RAMPS[ramp_names[0]], substeps)
    else:
        colours[mask] = to_ramps(value[None], ramps_of(ramp_names), choice[None], steps, substeps)[0]
    canvas.paint(mask, colours, normal=normal, height=height)


def pebbles(canvas, size_x, size_y, seed, fill=(0.38, 0.62)):
    """Des galets serrés, un par cellule d'une grille décalée au hasard : (dedans, teinte de -1 à 1, dx, dy) où dx, dy
    vont de -1 à 1 dans le galet (pour l'éclairer du nord-ouest). `fill` : le rayon des galets, en part de la cellule."""
    rng = np.random.default_rng(seed)
    count = 64
    jitter_x, jitter_y = rng.uniform(0.25, 0.75, (count, count)), rng.uniform(0.25, 0.75, (count, count))
    radius, tones = rng.uniform(*fill, (count, count)), rng.uniform(-1, 1, (count, count))
    cell_x, cell_y = np.floor(canvas.xs / size_x).astype(int), np.floor(canvas.ys / size_y).astype(int)
    best = np.full(canvas.xs.shape, np.inf)
    tone, dx, dy = np.zeros(best.shape), np.zeros(best.shape), np.zeros(best.shape)
    for step_y in (-1, 0, 1):
        for step_x in (-1, 0, 1):
            column, row = (cell_x + step_x) % count, (cell_y + step_y) % count
            centre_x = (cell_x + step_x + jitter_x[row, column]) * size_x
            centre_y = (cell_y + step_y + jitter_y[row, column]) * size_y
            along_x = (canvas.xs + 0.5 - centre_x) / (size_x * radius[row, column])
            along_y = (canvas.ys + 0.5 - centre_y) / (size_y * radius[row, column])
            distance = np.hypot(along_x, along_y)
            closer = distance < best
            best[closer], tone[closer], dx[closer], dy[closer] = distance[closer], tones[row, column][closer], along_x[closer], along_y[closer]
    return best < 1, tone, dx, dy


def standing(canvas, foot_y, lift=0):
    """La hauteur d'un brin dressé au-dessus du sol : ce qui monte à l'écran depuis son pied, plus `lift`."""
    return np.clip(foot_y - canvas.ys + lift, 0, RELIEF_TOP)


def reed_clump(canvas, foot_x, foot_y, count, tall, spread, rng, plumes=0.7, lift=0, lean_bias=1.5):
    """Une touffe de roseau commun, comme ceux de la roselière (pieces/marsh_plants.reed) : des tiges fines et raides,
    de longues feuilles glauques qui partent en biais et retombent, les plumeaux soyeux violacés qui penchent avec le
    vent (vers l'est). `lift` : la hauteur du pied au-dessus du sol. Rend le masque de la touffe."""
    clump = np.zeros(canvas.xs.shape, bool)
    for _ in range(count):
        x = foot_x + rng.uniform(-spread, spread)
        height = tall * rng.uniform(0.62, 1.0)
        lean = rng.uniform(-0.1, 0.16) * height + lean_bias
        tip = (x + lean, foot_y - height)
        points = bezier((x, foot_y), (x + lean * 0.25 + rng.uniform(-2, 2), foot_y - height * 0.55), tip, max(12, int(height)))
        stem, along = local_stroke(canvas, points, 1.6, 0.8)
        hue = rng.uniform(0, 1)
        paint_ramps(canvas, stem, 0.12 + 0.55 * along + 0.08 * (canvas.xs < x), REED_GREENS, hue, normal=UP, height=standing(canvas, foot_y, lift))
        clump |= stem
        for _ in range(int(rng.integers(2, 5))):                       # les feuilles en ruban
            at = rng.uniform(0.12, 0.72)
            base = points[int(at * (len(points) - 1))]
            side = rng.choice([-1, 1])
            reach = rng.uniform(8, 15)
            control = (base[0] + side * reach * 0.45, base[1] - reach * 0.6)
            end = (base[0] + side * reach, base[1] - reach * 0.15 + rng.uniform(0, 5))
            leaf, leaf_along = local_stroke(canvas, bezier(base, control, end, 14), 2.2, 0.6)
            leaf &= ~stem
            value = 0.3 + 0.35 * (1 - leaf_along) * (side < 0) + 0.25 * (side < 0) + 0.1 * at
            paint_ramps(canvas, leaf, value, REED_GREENS, np.clip(hue + 0.2, 0, 1), normal=UP, height=standing(canvas, foot_y, lift))
            clump |= leaf
        if rng.uniform() < plumes:                                         # le plumeau, en mèches fines
            arch = rng.uniform(1.5, 3.5)
            for strand in range(7):
                reach = rng.uniform(5, 9) - 0.4 * strand
                start = (tip[0] - 0.5 + 0.3 * strand, tip[1] + strand * 1.4)
                end = (start[0] + reach, start[1] + rng.uniform(5, 10))
                hair, hair_along = local_stroke(canvas, bezier(start, (start[0] + reach * 0.55, start[1] - arch), end, 12), 1.1, 0.9)
                hair &= ~clump
                value = 0.62 - 0.3 * hair_along + 0.2 * (strand < 2) - 0.07 * strand
                paint_ramps(canvas, hair, value, ("felt", "clover_flower"), 0.2 + 0.5 * (strand < 2) * (hair_along < 0.5), normal=UP,
                            height=standing(canvas, foot_y, lift), steps=3)
                clump |= hair
    return clump


def silver_boards(canvas, mask, bottom, x0, x1, seed, board=6, height=None):
    """Des planches à recouvrement couchées, en chêne grisé argent : chaque planche sa teinte, son fil et son usure ;
    sous la lèvre de chacune, l'ombre sur la suivante ; quelques planches neuves, plus brunes ; les clous et leur
    rouille, les lichens jaunes et gris, le vert des algues au pied."""
    up = bottom - 1 - canvas.ys
    row = np.floor(up / board).astype(int)
    local = np.floor(up % board).astype(int)
    rng = np.random.default_rng(seed)
    tone = rng.uniform(-0.08, 0.08, 400)[row % 400]
    silver = rng.uniform(0.0, 0.32, 400)[row % 400]
    across = (canvas.xs - x0) / max(x1 - x0, 1)
    grain = fbm(canvas, 16, 1, seed + 1) - 0.5
    profile = np.array([-0.36, 0.18, 0.12, 0.06, 0.0, -0.08, -0.14, -0.18])[np.minimum(local, 7)]
    value = 0.54 + tone + profile + 0.26 * grain - 0.16 * (across - 0.5)
    paint_ramps(canvas, mask, value, SILVER_WOOD, np.clip(silver + 0.3 * grain, 0, 1), normal=FACADE_NORMAL, height=height)
    newer = mask & (rng.uniform(0, 1, 400)[row % 400] > 0.9) & (local > 0)
    paint_ramps(canvas, newer, 0.55 + profile + 0.15 * grain - 0.12 * (across - 0.5), ("oak",))
    joint = mask & ((canvas.xs - x0 + 37 * (row % 3)) % 53 == 0) & (local > 0)              # les aboutements
    canvas.paint(joint, RAMPS["tar"][2])
    nails = mask & (local == 2) & ((canvas.xs - x0 + 11 * (row % 2)) % 26 == 5)          # en quinconce, d'une planche à l'autre
    canvas.paint(nails, RAMPS["iron"][2])
    rust = mask & shift(nails, 1, 0) & (noise_2d(canvas, 1, 1, seed + 2) > 0.55) & ~nails
    canvas.paint(rust, RAMPS["sandstone_rust"][4])
    lichen = mask & (fbm(canvas, 6, 6, seed + 3) > 0.72) & (noise_2d(canvas, 1, 1, seed + 4) > 0.62)
    canvas.paint(lichen & (noise_2d(canvas, 1, 1, seed + 5) > 0.5), RAMPS["gorse"][1])
    canvas.paint(lichen & (noise_2d(canvas, 1, 1, seed + 5) <= 0.5), RAMPS["chalk_cool"][5])
    damp = mask & (up < 10) & (fbm(canvas, 5, 3, seed + 6) * 12 > up)
    paint_ramps(canvas, damp, 0.4 + profile + 0.2 * grain, ("algae",))


def wood_post(canvas, x, top, bottom, half, ramp="oak", lift=0):
    """Un poteau ou un pieu rond, debout : éclairé à gauche, son fil ; `lift` : la hauteur de son pied."""
    across = (canvas.xs + 0.5 - x) / half
    body = (np.abs(across) <= 1) & (canvas.ys >= top) & (canvas.ys <= bottom)
    value = 0.62 - 0.34 * across - 0.12 * (noise_2d(canvas, 1, 5, int(x) * 3) > 0.62)
    normal = np.stack([across, np.ones_like(across), np.zeros_like(across)], -1)
    paint_ramps(canvas, body, value, (ramp,), normal=normal, height=standing(canvas, bottom, lift))
    return body


# ---------------------------------------------------------------- l'observatoire de la roselière

def observatory(canvas):
    rng = np.random.default_rng(2101)
    west, east, north, foot = footprint(canvas, "marsh_observatory")
    mid = (west + east) / 2
    x0, x1 = west + 13, east - 13                                # la cabane
    south, back = foot - 30, foot - 70                           # ses murs sud et nord, au sol
    floor = 16                                                   # le plancher, sur ses pilotis courts
    low, high = floor + 60, floor + 84                           # le haut du mur à l'ouest, à l'est (le héros fait 50 points)

    def wall_top(x):
        return low + (high - low) * (x - x0) / (x1 - x0)

    for index in range(11):                                      # la roselière derrière la cabane
        reed_clump(canvas, west - 8 + index * 15 + rng.uniform(-4, 4), back - 4 + rng.uniform(-3, 3), 6, rng.uniform(80, 104), 7, rng, plumes=0.75)
    under = box(canvas, x0 - 2, south - floor, x1 + 2, south + 2)          # l'ombre sous le plancher
    contact_shadow(canvas, under, alpha=210, colour=(18, 20, 38))
    contact_shadow(canvas, ellipse(canvas, mid, south + 2, (x1 - x0) / 2 + 10, 5)[0], alpha=120)
    solid = np.zeros(canvas.xs.shape, bool)
    for pile_x in (x0 + 4, x0 + 30, x1 - 30, x1 - 4):            # les pilotis de devant
        solid |= wood_post(canvas, pile_x, south - floor, south + 1, 3.2, "wood")
        canvas.paint(box(canvas, pile_x - 3, south - 4, pile_x + 3, south + 1) & solid & (noise_2d(canvas, 1, 1, 2103) > 0.3), RAMPS["algae"][2])
    wall = (canvas.xs >= x0) & (canvas.xs <= x1) & (canvas.ys <= south - floor) & (canvas.ys >= south - wall_top(canvas.xs))
    silver_boards(canvas, wall, south - floor + 1, x0, x1, 2111, height=standing(canvas, south))
    sill = box(canvas, x0 - 2, south - floor, x1 + 2, south - floor + 3)             # la sablière, sur les pilotis
    paint_ramps(canvas, sill, 0.5 - 0.25 * (canvas.ys - south + floor) / 3 - 0.15 * (canvas.xs - x0) / (x1 - x0), ("wood",),
                normal=FACADE_NORMAL, height=floor - 1)
    for corner in (x0, x1 - 2):                                  # les poteaux d'angle
        post = box(canvas, corner, south - wall_top(corner + 1), corner + 2, south - floor)
        paint_ramps(canvas, post, 0.55 - 0.2 * (corner > mid) - 0.1 * (canvas.xs > corner), ("wood",), normal=FACADE_NORMAL, height=standing(canvas, south))
    solid |= wall | sill
    hatch_y = south - floor - 33
    for hatch_x in (x0 + 14, x0 + 32, x1 - 31, x1 - 13):
        hatch(canvas, hatch_x, hatch_y, 13)
    door(canvas, mid, south - floor, 44)
    plaque(canvas, x1 - 22, hatch_y - 23)
    solid |= roof(canvas, x0, x1, back, south, wall_top, 18, 6, 8, 2121)
    outline(canvas, solid)
    solid |= stairs(canvas, mid, south, floor, 3)
    for foot_x, foot_y, count, tall in ((x0 - 5, south + 5, 5, 58), (x0 + 17, south + 8, 2, 28), (x1 - 16, south + 7, 2, 32),
                                        (x1 + 5, south + 4, 5, 62), (west + 1, foot - 1, 3, 44), (east - 1, foot - 2, 3, 50),
                                        (mid - 24, foot - 1, 2, 22), (mid + 25, foot - 2, 2, 20)):
        reed_clump(canvas, foot_x, foot_y, count, tall, 5, rng)
    np.minimum(canvas.height, RELIEF_TOP, out=canvas.height)


def hatch(canvas, x, y, width):
    """Une trappe d'observation ouverte : la fente sombre, la tablette du dedans à peine vue, le volet relevé sur sa
    béquille, son ombre sur la fente."""
    half = width // 2
    slit = box(canvas, x - half, y, x + half, y + 5)
    paint_ramps(canvas, slit, 0.12 + 0.3 * (canvas.ys == y + 5) + 0.08 * (canvas.xs > x), ("cave_dark",))
    canvas.paint(slit & (canvas.ys == y + 4) & (canvas.xs % 4 != 0), RAMPS["cave_dark"][3])         # la tablette, dedans
    frame = box(canvas, x - half - 1, y - 1, x + half + 1, y + 6) & ~slit
    paint_ramps(canvas, frame, 0.62 - 0.3 * (canvas.ys > y + 4) - 0.1 * (canvas.xs > x), ("wood",), normal=FACADE_NORMAL)
    flap = box(canvas, x - half - 1, y - 7, x + half + 1, y - 3)
    paint_ramps(canvas, flap, 0.86 - 0.08 * (canvas.ys - y + 7) - 0.14 * (canvas.xs > x + 2), SILVER_WOOD, 0.3,
                normal=np.array([0.0, 0.6, 0.8]))
    canvas.paint(flap & (canvas.ys == y - 3), RAMPS["sandstone"][3])
    darken(canvas, box(canvas, x - half, y, x + half, y + 1))
    canvas.paint(local_stroke(canvas, segment((x + half - 1, y + 5), (x + half - 2, y - 3), 8), 1)[0], RAMPS["wood"][3])   # la béquille
    outline(canvas, flap | frame)


def door(canvas, x, bottom, tall):
    """La porte de planches, entrouverte : le noir du dedans par la fente, l'écharpe en Z, la clenche, l'encadrement."""
    half = 9
    frame = box(canvas, x - half - 2, bottom - tall - 2, x + half + 1, bottom)
    paint_ramps(canvas, frame, 0.55 - 0.2 * (canvas.xs > x), ("wood",), normal=FACADE_NORMAL)
    leaf = box(canvas, x - half, bottom - tall, x + half - 1, bottom)
    plank = ((canvas.xs - x + half) % 5).astype(int)
    worn = noise_2d(canvas, 1, 5, 2131)
    value = 0.58 + np.array([-0.22, 0.06, 0.08, 0.04, -0.04])[plank] + 0.14 * (worn - 0.5) - 0.1 * (canvas.xs > x)
    paint_ramps(canvas, leaf, value, ("shutter_green",))
    bare = leaf & (fbm(canvas, 3, 6, 2132) > 0.62)                          # la peinture écaillée laisse voir le bois gris
    paint_ramps(canvas, bare, value + 0.1, SILVER_WOOD, 0.5)
    ajar = box(canvas, x + half - 4, bottom - tall, x + half - 1, bottom)
    paint_ramps(canvas, ajar, 0.1 + 0.25 * (canvas.ys > bottom - 4), ("cave_dark",))
    for rail in (bottom - tall + 5, bottom - 6):
        canvas.paint(leaf & ~ajar & (np.abs(canvas.ys - rail) < 1), RAMPS["wood"][2])
    brace = leaf & ~ajar & (np.abs((canvas.xs - x + half) - (bottom - 6 - canvas.ys) * (2 * half - 7) / (tall - 11)) < 1) & (
        canvas.ys > bottom - tall + 5) & (canvas.ys < bottom - 6)
    canvas.paint(brace, RAMPS["wood"][2])
    canvas.paint(box(canvas, x + half - 8, bottom - tall // 2, x + half - 6, bottom - tall // 2), RAMPS["iron"][1])
    dot(canvas, int(x) + half - 8, bottom - tall // 2, RAMPS["iron"][2])
    outline(canvas, frame)


def plaque(canvas, x, y):
    """La plaque de l'observatoire : un héron peint en gris-bleu sur une planchette claire."""
    board = box(canvas, x - 9, y, x + 9, y + 11)
    paint_ramps(canvas, board, 0.82 - 0.25 * (canvas.ys > y + 9) - 0.1 * (canvas.xs > x + 6), ("linen",), normal=FACADE_NORMAL)
    heron = ["....XX....", "...XXo....", ".....X....", "....X.....", "...XXX....", "..XXXXX...", ".XXXXXX...", "....X.X...", "....X..X.."]
    for row, line in enumerate(heron):
        for column, mark in enumerate(line):
            if mark != ".":
                dot(canvas, x - 5 + column, y + 1 + row, RAMPS["buttercup"][3] if mark == "o" else RAMPS["navy_wool"][2 + (row < 3)])
    outline(canvas, board)


def roof(canvas, x0, x1, back, south, wall_top, west_over, east_over, south_over, seed):
    """Le toit d'une seule pente : des planches qui descendent la pente vers l'ouest, leurs couvre-joints, chaque
    planche sa teinte ; des coussins de mousse, des feuilles de roseau tombées ; la rive de planches grises, et
    l'ombre du toit sur le mur."""
    left, right = x0 - west_over, x1 + east_over
    top_z = wall_top(canvas.xs) + 3                                         # le dessus du toit, à l'aplomb de chaque colonne
    world_y = canvas.ys + top_z
    deck = (canvas.xs >= left) & (canvas.xs <= right) & (world_y >= back - 4) & (world_y <= south + south_over)
    along = world_y - (back - 4)
    slope = (wall_top(x1) - wall_top(x0)) / (x1 - x0)
    normal = np.array([-slope, 0.0, 1.0]) / np.hypot(slope, 1.0)
    rng = np.random.default_rng(seed)
    board = np.floor(along / 9).astype(int)
    local = along % 9
    tone = rng.uniform(-0.09, 0.09, 64)[board % 64]
    grain = fbm(canvas, 18, 1, seed + 1) - 0.5
    downhill = (canvas.xs - left) / (right - left)                          # 0 au bas de la pente (ouest), 1 en haut
    value = 0.44 + tone + 0.28 * grain + 0.12 * downhill - 0.1 * (local > 7) + 0.06 * (local < 2)
    paint_ramps(canvas, deck, value, ("wet_chalk", "wood", "bark"), np.clip(0.4 + 0.4 * grain + 2 * tone, 0, 1), normal=normal,
                height=np.clip(top_z, 0, RELIEF_TOP))
    batten = deck & (local >= 8)                                            # les couvre-joints, qui avancent
    paint_ramps(canvas, batten, 0.42 + 0.16 * (local < 8.6) + 0.1 * downhill + 0.15 * grain, ("wet_chalk", "wood"), 0.3)
    canvas.paint(deck & shift(batten, -1, 0) & ~batten, RAMPS["tar"][2])
    canvas.paint(deck & (local >= 2) & (local < 3) & ((canvas.xs - left + 9 * board) % 33 == 0), RAMPS["iron"][2])     # les pointes
    patch = fbm(canvas, 14, 10, seed + 2) + 0.3 * (1 - downhill)           # la mousse en coussins, plus épaisse en bas de pente
    inside, tone, dx, dy = pebbles(canvas, 5, 4, seed + 3, (0.4, 0.66))
    moss = deck & inside & (patch > 0.8 - 0.08 * tone)
    paint_ramps(canvas, moss, 0.42 - 0.3 * (dx + dy) / 2 + 0.1 * tone + 0.1 * (patch - 0.8), ("moss_wool", "fen"), 0.3 + 0.3 * (tone > 0.3),
                height=np.clip(top_z + 2, 0, RELIEF_TOP))
    darken(canvas, deck & ~moss & shift(moss, 1, 1), (0.72, 0.72, 0.84))
    for _ in range(8):                                                      # des feuilles de roseau tombées
        leaf_x = rng.uniform(left + 8, right - 8)
        leaf_y = rng.uniform(back + 2, south + south_over - 6) - (wall_top(leaf_x) + 3)
        tip = (leaf_x + rng.uniform(-10, 10), leaf_y + rng.uniform(-3, 3))
        canvas.paint(local_stroke(canvas, segment((leaf_x, leaf_y), tip, 12), 1.1)[0] & deck, RAMPS["straw"][int(rng.integers(1, 4))])
    edge_top = south + south_over - top_z                                   # la rive sud, sur sa planche
    fascia = (canvas.xs >= left) & (canvas.xs <= right) & (canvas.ys > edge_top) & (canvas.ys <= edge_top + 4)
    paint_ramps(canvas, fascia, 0.74 - 0.1 * (canvas.ys - edge_top) - 0.2 * downhill * 0 - 0.15 * (canvas.xs - left) / (right - left), SILVER_WOOD, 0.4,
                normal=FACADE_NORMAL, height=np.clip(top_z - 2, 0, RELIEF_TOP))
    canvas.paint(fascia & (canvas.ys == np.floor(edge_top) + 1), RAMPS["chalk_cool"][5])
    shade = (canvas.xs >= x0) & (canvas.xs <= x1) & (canvas.ys > edge_top + 4) & (canvas.ys <= edge_top + 12)
    darken(canvas, shade & ~deck & ~fascia)
    darken(canvas, shade & ~deck & ~fascia & (canvas.ys <= edge_top + 7), (0.82, 0.82, 0.9))
    return deck | fascia


def stairs(canvas, x, south, floor, steps):
    """Le petit escalier de planches : des marches sur deux limons, une main courante de perche brute."""
    half, rise, tread = 11, floor / steps, 8
    parts = np.zeros(canvas.xs.shape, bool)
    for side in (-1, 1):                                                     # les limons, sous les marches
        string_x = x + side * (half + 1) - (side > 0)
        string = local_stroke(canvas, segment((string_x, south - floor + 2), (string_x, south + tread * steps), 12), 2.4)[0]
        paint_ramps(canvas, string, 0.45 - 0.2 * (side > 0), ("wood",), normal=FACADE_NORMAL, height=floor / 2)
        parts |= string
    for step in range(steps):
        z = floor - rise * (step + 1)
        near = south + tread * (step + 1)
        top = box(canvas, x - half, near - tread - z + 1, x + half - 1, near - z)
        grain = noise_2d(canvas, 6, 1, 2141 + step) - 0.5
        seam = (canvas.ys - (near - tread - z)) % 4 == 0                    # deux planches par marche
        worn = np.abs(canvas.xs + 0.5 - x) < 5                              # le milieu usé par les bottes
        paint_ramps(canvas, top, 0.5 + 0.25 * grain - 0.1 * (canvas.xs - x) / half - 0.2 * seam + 0.08 * worn, ("sandstone", "wet_chalk"),
                    0.25 + 0.3 * worn, normal=UP, height=z)
        nose = box(canvas, x - half, near - z + 1, x + half - 1, near - z + rise - 1)
        paint_ramps(canvas, nose, 0.34 - 0.12 * (canvas.ys > near - z + 2) - 0.1 * (canvas.xs > x) + 0.1 * grain, ("sandstone", "wood"), 0.3,
                    normal=FACADE_NORMAL, height=z)
        for nail_x in (x - half + 2, x + half - 3):
            dot(canvas, nail_x, int(near - tread - z + 3), RAMPS["iron"][2])
        parts |= top | nose
    rail_x = x - half - 5
    rail = local_stroke(canvas, segment((rail_x + 3, south - floor - 18), (rail_x, south + tread * steps - 14), 16), 1.8)[0]
    post = wood_post(canvas, rail_x, south + tread * steps - 15, south + tread * steps - 1, 1.6, "wood")
    paint_ramps(canvas, rail, 0.72 - 0.2 * (canvas.ys > south), ("oak",), normal=UP, height=floor + 12)
    outline(canvas, parts | rail | post)
    return parts | rail | post


PIECES = [landmark_piece("marsh_observatory", 5, 7, observatory)]
