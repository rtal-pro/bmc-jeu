"""Les moulins du marais (lot 7, D32) : le moulin à vent sur pivot, ses ailes, et les outils communs aux trois moulins
(marsh_mills_2.py peint le moulin de pompage, marsh_mills_3.py le moulin à eau).

Vue de trois quarts depuis le sud, comme les maisons (kit/marsh_house.py) : un point à `depth` points au nord du bord
sud de l'emprise et à `z` points au-dessus du sol se peint à la ligne pied - depth - z. Lumière d'en haut à gauche ; une
face sud est à contre-jour, sa couleur se peint à la main (charte). L'emprise vient du plan (CONSTRUCTION_PIECES), le
pied est à FOOT points du bas de l'image, la porte au milieu du côté sud (colonne largeur // 2).

Ce qui tourne (les ailes, la roue) est peint à part, sur des images centrées sur leur axe (`<nom>_turn<k>`) ; le corps
ne porte que l'arbre et déclare l'axe (turns, D32), calculé ici depuis les constantes du dessin.
- marsh_mill_post : la caisse de planches patinées (brun-gris), son toit courbe goudronné, sa porte, l'arbre ; sous elle
  le pivot de chêne, les deux sommiers croisés sur leurs dés de brique et les quatre jambes de force ; derrière, à
  gauche, l'échelle et la queue qui descendent jusqu'au sol, la roue de la queue ; deux sacs de grain.
- marsh_mill_post_turn0 … 5 : les quatre ailes à lattis blanc, toile roulée contre la vergue, de 0 à 75 degrés.
"""
from typing import NamedTuple
import numpy as np
from kit import house_parts as parts
from kit.canvas import darken, fbm, noise_2d, outline, shade, shift, to_ramp, to_ramps
from kit.charter import CELL, RAMPS
from kit.marsh_house import FOOT, RELIEF_TOP, brick_wall
from kit.strokes import bezier, contact_shadow, ellipse, segment, stroke
from maps.marsh_plan import CONSTRUCTION_PIECES
from pieces import Piece

box, dot = parts.box, parts.dot
SCREEN_LIGHT = np.array([-0.6, -0.8])         # d'où vient la lumière, à l'écran : d'en haut à gauche
SAIL_FRAMES, SAIL_STEP, SAIL_CADENCE = 6, 15, 10   # quatre ailes reviennent sur elles-mêmes au quart de tour (D32)
# Le ton de chaque croisillon (du plus blanc au plus gris), le même sur les quatre ailes : une aile ne se distingue pas
# de sa voisine, sans quoi la boucle sauterait au retour de l'image 0 (le quart de tour suivant).
WEAR = np.random.default_rng(61).uniform(-0.12, 0.06, 23)
WEATHERED = (RAMPS["oak"], RAMPS["sandstone"])  # le chêne neuf, et le même devenu gris au vent


# --- L'emprise et la vue --------------------------------------------------------------------------------------------

class Site(NamedTuple):
    anchor_x: float     # le bord ouest de l'emprise, en cases depuis le bord gauche de l'image
    anchor_y: float     # le pied, en cases depuis le haut
    west: int           # le bord ouest de l'emprise, en points
    foot: int           # le pied (le bord sud de l'emprise), en points depuis le haut
    width: int          # l'emprise, en points
    depth: int
    door: int           # l'axe de la porte (le milieu de la colonne largeur // 2), en points


def site_of(name, cells_w, cells_h):
    """L'emprise du plan centrée dans une image de cells_w × cells_h cases, le pied à FOOT points du bas."""
    width, depth = CONSTRUCTION_PIECES[name]
    anchor_x = (cells_w - width) / 2
    west = round(anchor_x * CELL)
    return Site(anchor_x, cells_h - FOOT / CELL, west, cells_h * CELL - FOOT, width * CELL, depth * CELL,
                west + (width // 2) * CELL + CELL // 2)


def turns_of(site, axle_x, axle_y, images, cadence):
    """La déclaration de ce qui tourne (D32) : l'axe en cases depuis le bord ouest de l'emprise et depuis le pied."""
    return {"images": images, "x": (axle_x - site.west) / CELL, "y": (axle_y - site.foot) / CELL, "cadence": cadence}


def face_height(canvas, site, depth):
    """La hauteur au-dessus du sol de chaque point d'une face verticale tournée vers le sud, à `depth` points au nord."""
    return np.clip(site.foot - depth - (canvas.ys + 0.5), 0, RELIEF_TOP)


# --- Les matières ----------------------------------------------------------------------------------------------------

def boards(canvas, mask, across, width, base, seed, ramps=WEATHERED, normal=parts.FACADE_NORMAL, height=None, grey=0.5):
    """Des planches debout : `across` compte les points d'une planche à l'autre. Chacune son ton et sa patine (des
    rampes `ramps`, du bois frais au bois gris ; `grey` règle la part de gris), le fil du bois en traînées, un joint
    sombre, le bord gauche qui prend la lumière, quelques nœuds et des coulures de pluie."""
    index = np.floor(across / width).astype(int)
    local = across - index * width
    rng = np.random.default_rng(seed)
    tone = rng.uniform(-0.08, 0.08, 509)[index % 509]
    patina = rng.uniform(-0.3, 0.3, 509)[index % 509]
    grain = 0.2 * (noise_2d(canvas, 1, 7, seed + 1) - 0.5) + 0.08 * (noise_2d(canvas, 3, 20, seed + 2) - 0.5)
    value = base + tone + grain - 0.3 * (local < 1) + 0.12 * ((local >= 1) & (local < 2)) - 0.07 * (local > width - 1.5)
    choice = np.clip(grey + patina + 0.5 * (fbm(canvas, 16, 30, seed + 3) - 0.5), 0, 1)
    canvas.paint(mask, to_ramps(value, list(ramps), choice), normal=normal, height=height)
    knots = mask & (noise_2d(canvas, 1, 1, seed + 4) > 0.9) & (local > 1.5) & (local < width - 1.5)
    canvas.paint(knots, ramps[0][1])
    streaks = mask & (fbm(canvas, 3, 24, seed + 5) > 0.68)
    darken(canvas, streaks, (0.84, 0.84, 0.9))
    return local


def tarred_boards(canvas, mask, along, lean, seed, normal, height, ramps=("tar", "slate"), across=None, shingles=0):
    """La couverture d'un toit courbe : des rangs de planches goudronnées (ou de bardeaux de `shingles` points, décalés
    d'un rang à l'autre le long de `across`) ; chaque rang (`along`) jette son ombre sur le suivant, la couverture luit
    par plaques là où le toit regarde la lumière (`lean`, de 0 à l'ombre à 1 au soleil)."""
    row = np.floor(along / 5).astype(int)
    local = along - row * 5
    tone = np.random.default_rng(seed).uniform(-0.07, 0.07, 211)[row % 211]
    if shingles:
        piece = np.floor((across + (row % 2) * shingles / 2) / shingles).astype(int)
        tone = tone + np.random.default_rng(seed + 9).uniform(-0.09, 0.09, 997)[(piece * 31 + row) % 997]
        tone = tone - 0.22 * ((across + (row % 2) * shingles / 2) % shingles < 1)
    sheen = (fbm(canvas, 20, 9, seed + 1) > 0.58) & (lean > 0.45)
    value = 0.22 + 0.62 * lean + tone - 0.24 * (local < 1) + 0.08 * (local > 3.5) + 0.14 * sheen
    canvas.paint(mask, to_ramps(value, [RAMPS[name] for name in ramps], np.clip(0.25 + 0.75 * lean + 0.2 * (fbm(canvas, 30, 30, seed + 2) - 0.5), 0, 1)),
                 normal=normal, height=height)
    moss = mask & (fbm(canvas, 6, 6, seed + 3) > 0.72) & (noise_2d(canvas, 2, 2, seed + 4) > 0.5)
    canvas.paint(moss, to_ramp(0.35 + 0.5 * lean, RAMPS["moss_wool"]))


def timber(canvas, start, end, width, base, z_start, z_end, ramp="oak", seed=0):
    """Une poutre droite de `start` à `end` (points de l'écran), éclairée sur son côté haut gauche, le fil du bois en
    long ; sa hauteur au-dessus du sol va de z_start à z_end. Rend son masque."""
    start, end = np.asarray(start, float), np.asarray(end, float)
    length = float(np.hypot(*(end - start)))
    mask, along = stroke(canvas, segment(start, end, int(length) + 3), width)
    unit = (end - start) / max(length, 1e-6)
    normal_x, normal_y = -unit[1], unit[0]
    if normal_x * SCREEN_LIGHT[0] + normal_y * SCREEN_LIGHT[1] < 0:
        normal_x, normal_y = -normal_x, -normal_y
    offset = ((canvas.xs + 0.5 - start[0]) * normal_x + (canvas.ys + 0.5 - start[1]) * normal_y) / (width / 2)
    grain = 0.12 * (noise_2d(canvas, 2, 2, seed) - 0.5)
    value = base + 0.3 * np.clip(offset, -1, 1) + grain
    lean = np.array([normal_x * 0.6, 0.8, -normal_y * 0.6])
    canvas.paint(mask, to_ramp(value, RAMPS[ramp]), normal=lean / np.linalg.norm(lean), height=np.clip(z_start + (z_end - z_start) * along, 0, RELIEF_TOP))
    return mask


def brick_die(canvas, site, centre_x, depth, half, top, seed):
    """Un dé de brique (le pied d'un moulin) : sa face avant en appareil flamand, son dessus de pierre blanche."""
    front_y = site.foot - (depth - half)
    front = box(canvas, centre_x - half, front_y - top, centre_x + half - 1, front_y - 1)
    brick_wall(canvas, front, front_y, centre_x - half, centre_x + half, "brick", seed)
    cap = box(canvas, centre_x - half, front_y - top - 2 * half, centre_x + half - 1, front_y - top - 1)
    stone = RAMPS["chalk_warm"]
    canvas.paint(cap, to_ramp(0.78 - 0.25 * (canvas.xs - centre_x + half) / (2 * half) + 0.08 * (noise_2d(canvas, 3, 3, seed) - 0.5), stone),
                 normal=parts.UP, height=top)
    canvas.paint(cap & (canvas.ys == front_y - top - 1), stone[3])
    outline(canvas, front | cap)
    return front | cap


def tuft(canvas, x, y, size, rng, ramp="fen"):
    """Une touffe d'herbe du marais au pied d'un ouvrage : des brins courbes, sombres au pied et clairs au bout."""
    blades = np.zeros(canvas.xs.shape, bool)
    for _ in range(int(3 + size // 2)):
        lean = rng.uniform(-1, 1)
        root = (x + rng.uniform(-size * 0.3, size * 0.3), y)
        tip = (root[0] + lean * size * 0.55, y - size * rng.uniform(0.55, 1.0))
        mask, along = stroke(canvas, bezier(root, (root[0] + lean * size * 0.1, y - size * 0.5), tip, 14), 1.6, 0.7)
        canvas.paint(mask, to_ramp(0.2 + 0.7 * along + 0.1 * rng.uniform(-1, 1), RAMPS[ramp]), normal=parts.UP, height=np.clip(y - canvas.ys, 0, 30))
        blades |= mask
    return blades


# --- Les ailes ------------------------------------------------------------------------------------------------------

def sail_shade(offset, half, axis_x, axis_y):
    """De -1 (le bord à l'ombre) à 1 (le bord éclairé) : où tombe un point en travers d'une latte dont l'axe transverse
    est (axis_x, axis_y) à l'écran ; `offset` est sa distance signée au milieu de la latte."""
    return np.clip(offset / half, -1, 1) * (axis_x * SCREEN_LIGHT[0] + axis_y * SCREEN_LIGHT[1])


def draw_sails(canvas, angle, radius, axle_z, board_ramp):
    """Les quatre ailes, la vergue tournée de `angle` degrés (sens inverse des aiguilles d'une montre, comme les moulins
    flamands vus de face). Chaque aile : la vergue de chêne au bout peint, le lattis blanc côté qui suit (croisillons et
    trois longerons), la toile roulée contre la vergue, et côté qui mène un lattis étroit et sa planche à vent. Chaque
    latte a un bord éclairé et un bord sombre qui suivent l'angle : c'est ce qui fait lire le mouvement."""
    angle %= 90                    # quatre ailes pareilles : 90 degrés redonnent exactement l'image 0, la boucle ne saute pas
    centre_x, centre_y = canvas.width_px / 2, canvas.height_px / 2
    dx, dy = canvas.xs + 0.5 - centre_x, canvas.ys + 0.5 - centre_y
    white, oak, linen, board = RAMPS["whitewash"], RAMPS["oak"], RAMPS["linen"], RAMPS[board_ramp]
    inner, outer = round(0.2 * radius), radius - 3
    span, lead, pitch = round(0.2 * radius) + 3, round(0.07 * radius) + 2, 7
    height = np.clip(axle_z - dy, 0, RELIEF_TOP)
    everything, whips, cloths, lattices = (np.zeros(canvas.xs.shape, bool) for _ in range(4))
    for arm in range(4):
        theta = np.radians(angle + 90 * arm)
        along_x, along_y, trail_x, trail_y = np.cos(theta), -np.sin(theta), np.sin(theta), np.cos(theta)
        along = dx * along_x + dy * along_y
        across = dx * trail_x + dy * trail_y
        reach = (along >= inner) & (along <= outer)
        bar_offset = (along - inner) % pitch - 1
        bar_tone = WEAR[np.floor((along - inner) / pitch).astype(int) % len(WEAR)]    # la patine de chaque croisillon, liée à l'aile
        bars = reach & (np.abs(bar_offset) <= 1) & (across >= 3) & (across <= 3.5 + span)
        bars |= reach & (np.abs(bar_offset) <= 1) & (across <= -3) & (across >= -3.5 - lead)
        rails = np.zeros(canvas.xs.shape, bool)
        rail_offset = np.zeros(canvas.xs.shape)
        for middle in (4.5, 3.5 + span / 2, 2.5 + span, -2.5 - lead):        # les longerons, du dedans au dehors
            near = reach & (np.abs(across - middle) <= 1)
            rails |= near
            rail_offset = np.where(near, across - middle, rail_offset)
        ends = (np.abs(along - inner - 1) <= 1) | (np.abs(along - outer + 1) <= 1)
        rails |= ends & (across >= -3.5 - lead) & (across <= 3.5 + span)
        lattice = bars | rails
        shade = np.where(rails & ~ends, sail_shade(rail_offset, 1, trail_x, trail_y), sail_shade(bar_offset, 1, along_x, along_y))
        canvas.paint(lattice, to_ramp(0.6 + 0.38 * shade + bar_tone - 0.1 * (along - inner) / radius, white), normal=parts.FACADE_NORMAL, height=height)
        lattices |= lattice
        windboard = (along >= inner + 2) & (along <= inner + 0.42 * radius) & (across <= -2.5) & (across >= -2.5 - lead)
        plank_line = ((across + 2.5) % 4 < 1)
        canvas.paint(windboard, to_ramp(0.5 + 0.25 * sail_shade(across + 2.5 + lead / 2, lead / 2, trail_x, trail_y) - 0.2 * plank_line, board),
                     normal=parts.FACADE_NORMAL, height=height)
        cloth = (along >= inner + 4) & (along <= 0.84 * radius) & (across >= 3) & (across <= 9.5)
        roll = sail_shade(across - 6.25, 3.25, trail_x, trail_y)
        twist = ((along + 1.6 * across) % 7 < 1.2)
        ties = (np.abs((along - inner - 4) % 15 - 7.5) < 1)
        canvas.paint(cloth, to_ramp(0.6 + 0.35 * roll - 0.18 * twist - 0.12 * (np.abs(across - 6.25) > 2.6), linen), normal=parts.FACADE_NORMAL, height=height)
        canvas.paint(cloth & ties, RAMPS["work_brown"][2])
        cloths |= cloth
        whip_half = 3.2 - 1.3 * np.clip(along / radius, 0, 1)
        whip = (along >= -6) & (along <= radius) & (np.abs(across) <= whip_half)
        grain = 0.08 * np.sin(along * 0.9) * (np.abs(across) < 1)
        canvas.paint(whip, to_ramp(0.46 + 0.36 * sail_shade(across, whip_half, trail_x, trail_y) + grain, oak),
                     normal=parts.FACADE_NORMAL, height=height)
        tip = whip & (along > radius - 10)                                           # le bout de la vergue, peint
        canvas.paint(tip, to_ramp(0.55 + 0.3 * sail_shade(across, whip_half, trail_x, trail_y), RAMPS["shutter_red"]))
        canvas.paint(tip & (np.abs(along - radius + 6) < 1.2), white[5])
        whips |= whip
        everything |= lattice | windboard | cloth | whip
    darken(canvas, shift(cloths | whips, 1, 1) & lattices & ~cloths & ~whips)         # l'ombre de la toile et de la vergue
    outline(canvas, cloths)
    outline(canvas, whips)
    hub = np.zeros(canvas.xs.shape, bool)                                            # la tête d'arbre, où passent les vergues
    theta = np.radians(angle)
    along, across = dx * np.cos(theta) - dy * np.sin(theta), dx * np.sin(theta) + dy * np.cos(theta)
    hub = (np.abs(along) <= 6) & (np.abs(across) <= 6)
    shade = np.where(np.abs(along) > np.abs(across), sail_shade(along, 6, np.cos(theta), -np.sin(theta)), sail_shade(across, 6, np.sin(theta), np.cos(theta)))
    canvas.paint(hub, to_ramp(0.45 + 0.35 * shade, RAMPS["iron"]), normal=parts.FACADE_NORMAL, height=height)
    boss = np.hypot(dx, dy) <= 3.2
    canvas.paint(boss, to_ramp(0.55 - 0.25 * (dx + dy) / 3.2, RAMPS["slate"]))
    for corner in range(4):
        bolt_angle = theta + np.pi / 4 + corner * np.pi / 2
        dot(canvas, int(np.floor(centre_x + 4.6 * np.cos(bolt_angle))), int(np.floor(centre_y - 4.6 * np.sin(bolt_angle))), RAMPS["slate"][5])
    outline(canvas, hub)
    outline(canvas, everything | hub)


def sail_pieces(body, cells, radius, axle_z, board_ramp):
    """Les SAIL_FRAMES images des ailes d'un moulin, de 0 à 75 degrés, ancrées sur leur axe au centre de l'image."""
    def painter(index):
        return lambda canvas: draw_sails(canvas, index * SAIL_STEP, radius, axle_z, board_ramp)
    return [Piece(f"{body}_turn{index}", cells, cells, cells / 2, cells / 2, False, painter(index)) for index in range(SAIL_FRAMES)]


# --- Le toit courbe -------------------------------------------------------------------------------------------------

def hood(canvas, site, centre_x, half, front, back, eave, rise, seed, thickness=0, bottom=0, rounding=0, ramps=("tar", "slate"), shingles=0):
    """Un toit courbe en berceau, son faîte du sud au nord, de `front` à `back` points au nord : le toit d'une caisse de
    moulin sur pivot (une coque de `thickness` points), ou la calotte d'un moulin-tour (pleine depuis `bottom`), dont
    l'arrière s'arrondit en dôme sur `rounding` points. Chaque point de l'écran est visé du sud, d'en haut : le premier
    point du toit touché sur la visée est celui qu'on voit. Couverture de planches goudronnées (ou de bardeaux) qui
    suivent la courbe, faîtière, rive avant de planche. Rend (le masque du dessus, le masque de la face avant)."""
    dx = canvas.xs + 0.5 - centre_x
    sight = site.foot - (canvas.ys + 0.5)                                            # profondeur + hauteur, le long de la visée
    spread = (dx / half) ** 2
    hit = np.full(canvas.xs.shape, np.nan)
    start = back - rounding
    for depth in np.arange(front, back + 0.01, 0.5):
        tail = max(0.0, (depth - start) / rounding) if rounding else 0.0
        cross = 1 - spread - tail ** 2
        top = eave + rise * np.sqrt(np.clip(cross, 0, 1))
        low = top - thickness if thickness else bottom
        level = sight - depth
        hit[np.isnan(hit) & (cross >= 0) & (level <= top) & (level >= low)] = depth
    found = ~np.isnan(hit)
    hit = np.where(found, hit, front)
    gable = found & (hit == front)
    roof = found & ~gable
    tail = np.clip((hit - start) / rounding, 0, 1) if rounding else np.zeros_like(hit)
    root = np.sqrt(np.clip(1 - spread - tail ** 2, 0.02, 1))
    normal = np.stack([rise * dx / half ** 2 / root, -rise * tail / max(rounding, 1) / root, np.ones_like(dx)], -1)
    normal /= np.linalg.norm(normal, axis=-1, keepdims=True)
    lean = np.clip((shade(normal[..., 0], normal[..., 1], normal[..., 2]) - 0.15) / 0.75, 0, 1)
    along = hit - front
    arc = half * np.arcsin(np.clip(dx / half, -1, 1))                                # la distance le long de la courbe
    tarred_boards(canvas, roof, along, lean, seed, normal, np.clip(sight - hit, 0, RELIEF_TOP), ramps, arc, shingles)
    ridge = roof & (np.abs(dx) < 1.5) & (tail < 0.9)
    canvas.paint(ridge, to_ramp(0.62 - 0.3 * (dx > 0) + 0.15 * (along % 5 < 1), RAMPS[ramps[1]]))
    if thickness:                                                                   # la rive avant, planche claire
        canvas.paint(gable, to_ramp(0.74 - 0.3 * (dx / half + 1) / 2 - 0.25 * ~shift(gable, -1, 0), RAMPS["oak"]), normal=parts.FACADE_NORMAL,
                     height=np.clip(sight - front, 0, RELIEF_TOP))
    outline(canvas, roof | gable)
    return roof, gable


# --- Le moulin sur pivot ----------------------------------------------------------------------------------------------

POST = "marsh_mill_post"
POST_CELLS, POST_TURN_CELLS = (6, 10), 7
POST_SITE = site_of(POST, *POST_CELLS)
POST_X = POST_SITE.door                            # l'axe du moulin : la porte au milieu de la caisse
PIVOT_DEPTH = POST_SITE.depth // 2                 # le pivot au milieu de l'emprise
PIER_REACH, PIER_HALF, PIER_TOP, TREE_TOP = 36, 8, 14, 22    # les dés de brique et le dessus des sommiers
BUCK_HALF, BUCK_FRONT, BUCK_BACK = 38, PIVOT_DEPTH - 22, PIVOT_DEPTH + 22   # la caisse : demi-largeur, faces avant et arrière
BUCK_FLOOR, BUCK_EAVE, BUCK_RISE = 84, 190, 26     # son plancher, le haut de ses murs, la flèche du toit courbe
LEG_TOP = 64                                       # où les jambes de force prennent le pivot
SHAFT_REACH, POST_AXLE_Z = 10, 192                 # l'arbre dépasse de la caisse vers le sud ; la hauteur de l'axe
POST_AXLE_DEPTH = BUCK_FRONT - SHAFT_REACH
POST_AXLE_Y = POST_SITE.foot - POST_AXLE_DEPTH - POST_AXLE_Z
POST_SAIL = 104                                    # le rayon des ailes : 6,5 cases d'envergure


def post_trestle(canvas, site, rng):
    """Le piètement : quatre dés de brique, deux sommiers de chêne croisés, le pivot, quatre jambes de force ; du plus
    loin (nord) au plus près (sud)."""
    foot, oak = site.foot, RAMPS["oak"]
    die_north = brick_die(canvas, site, POST_X, PIVOT_DEPTH + PIER_REACH, PIER_HALF, PIER_TOP, 31)
    tree_ns = box(canvas, POST_X - 4, foot - (PIVOT_DEPTH + PIER_REACH + 4) - TREE_TOP, POST_X + 3, foot - (PIVOT_DEPTH - PIER_REACH - 4) - TREE_TOP)
    north_leg = timber(canvas, (POST_X + 0.5, foot - PIVOT_DEPTH - PIER_REACH + 4 - TREE_TOP), (POST_X + 0.5, foot - PIVOT_DEPTH - 7 - LEG_TOP), 6, 0.35, TREE_TOP, LEG_TOP)
    for side in (-1, 1):
        brick_die(canvas, site, POST_X + side * PIER_REACH, PIVOT_DEPTH, PIER_HALF, PIER_TOP, 32 + side)
    tree_ew = box(canvas, POST_X - PIER_REACH - PIER_HALF, foot - PIVOT_DEPTH - 4 - TREE_TOP, POST_X + PIER_REACH + PIER_HALF - 1, foot - PIVOT_DEPTH + 4 - TREE_TOP)
    ew_top = tree_ew & (canvas.ys + 0.5 < foot - PIVOT_DEPTH - TREE_TOP + 0.5 * (TREE_TOP - PIER_TOP))
    grain = 0.1 * (noise_2d(canvas, 6, 1, 33) - 0.5)
    canvas.paint(tree_ew, to_ramp(0.42 + grain - 0.12 * (canvas.xs - POST_X) / PIER_REACH, oak), normal=parts.FACADE_NORMAL, height=TREE_TOP)
    canvas.paint(ew_top, to_ramp(0.72 + grain - 0.1 * (canvas.xs - POST_X) / PIER_REACH, oak), normal=parts.UP, height=TREE_TOP)
    outline(canvas, tree_ew)
    legs = np.zeros(canvas.xs.shape, bool)
    for side in (-1, 1):
        legs |= timber(canvas, (POST_X + side * (PIER_REACH - 6), foot - PIVOT_DEPTH - TREE_TOP - 1), (POST_X + side * 6, foot - PIVOT_DEPTH - LEG_TOP), 6,
                       0.55 if side < 0 else 0.4, TREE_TOP, LEG_TOP, seed=34 + side)
    pivot = box(canvas, POST_X - 7, foot - (PIVOT_DEPTH - 7) - BUCK_FLOOR, POST_X + 6, foot - (PIVOT_DEPTH - 7) - TREE_TOP)
    canvas.paint(pivot, to_ramp(0.5 + 0.25 * (canvas.xs < POST_X - 4) - 0.2 * (canvas.xs > POST_X + 3) + 1.4 * grain, oak), normal=parts.FACADE_NORMAL,
                 height=face_height(canvas, site, PIVOT_DEPTH - 7))
    canvas.paint(pivot & (np.abs(canvas.ys + 0.5 - (foot - PIVOT_DEPTH - 40)) < 1.5), RAMPS["iron"][1])     # la frette de fer
    outline(canvas, pivot | legs)
    canvas.paint(tree_ns, to_ramp(0.66 + grain - 0.25 * (canvas.xs > POST_X), oak), normal=parts.UP, height=TREE_TOP)
    brick_die(canvas, site, POST_X, PIVOT_DEPTH - PIER_REACH, PIER_HALF, PIER_TOP, 35)
    south_end = box(canvas, POST_X - 4, foot - (PIVOT_DEPTH - PIER_REACH - 4) - TREE_TOP, POST_X + 3, foot - (PIVOT_DEPTH - PIER_REACH - 4) - PIER_TOP - 1)
    canvas.paint(south_end, to_ramp(0.4 - 0.15 * (canvas.xs > POST_X) + 0.15 * ((canvas.xs + canvas.ys) % 3 == 0), oak), normal=parts.FACADE_NORMAL, height=TREE_TOP)
    south_leg = timber(canvas, (POST_X + 0.5, foot - (PIVOT_DEPTH - PIER_REACH + 6) - TREE_TOP), (POST_X + 0.5, foot - PIVOT_DEPTH + 7 - LEG_TOP + 4), 6, 0.48, TREE_TOP, LEG_TOP - 4, seed=37)
    outline(canvas, tree_ns | south_end | south_leg | north_leg | die_north)


def post_back(canvas, site, rng):
    """Derrière la caisse, à gauche : la queue (la longue poutre qui oriente le moulin) et sa roue posée au sol, puis
    l'échelle qui descend de la porte arrière."""
    foot = site.foot
    tail_top = (POST_X - 20, foot - BUCK_BACK - BUCK_FLOOR + 14)
    tail_foot = (site.west - 18, foot - PIVOT_DEPTH + 4)
    tail = timber(canvas, tail_top, tail_foot, 8, 0.5, BUCK_FLOOR, 10, seed=41)
    canvas.paint(tail & (np.abs(canvas.xs + 0.5 - (tail_foot[0] + 26)) < 1.5), RAMPS["iron"][1])          # une frette
    wheel_x, wheel_y = tail_foot[0] + 3, tail_foot[1] + 1
    rim, major, minor = ellipse(canvas, wheel_x, wheel_y, 6, 11)
    hole, _, _ = ellipse(canvas, wheel_x, wheel_y, 4, 8.6)
    canvas.paint(rim & ~hole, to_ramp(0.62 - 0.35 * major - 0.2 * minor, RAMPS["oak"]), normal=parts.FACADE_NORMAL, height=np.clip(wheel_y + 11 - canvas.ys, 0, 24))
    angle = np.arctan2(minor, major)
    spokes = hole & ((np.abs(np.sin(angle * 3)) < 0.3) | (np.hypot(major, minor) < 0.3))
    canvas.paint(spokes, to_ramp(0.5 - 0.3 * major, RAMPS["oak"]))
    outline(canvas, tail | rim | spokes)
    ladder_top = (POST_X - BUCK_HALF + 6, foot - BUCK_BACK - BUCK_FLOOR + 4)
    ladder_foot = (site.west + 10, foot - site.depth + 28)
    span = np.subtract(ladder_foot, ladder_top)
    unit = span / np.hypot(*span)
    side_x, side_y = -unit[1], unit[0]
    stiles = np.zeros(canvas.xs.shape, bool)
    for offset in (-4.5, 4.5):
        stiles |= timber(canvas, (ladder_top[0] + side_x * offset, ladder_top[1] + side_y * offset),
                         (ladder_foot[0] + side_x * offset, ladder_foot[1] + side_y * offset), 3, 0.62 if offset < 0 else 0.45, BUCK_FLOOR, 0, seed=43)
    rungs = np.zeros(canvas.xs.shape, bool)
    for step in range(1, int(np.hypot(*span) // 7)):
        middle = np.add(ladder_top, unit * step * 7)
        rungs |= timber(canvas, middle - (side_x * 4, side_y * 4), middle + (side_x * 4, side_y * 4), 2, 0.7, BUCK_FLOOR, 0, seed=44)
    darken(canvas, shift(stiles | rungs, 1, 2) & ~stiles & ~rungs & (canvas.rgba[..., 3] > 0))
    outline(canvas, stiles | rungs)


def post_buck(canvas, site, rng):
    """La caisse : le toit courbe, la face avant de planches patinées sous son pignon cintré, ses poteaux d'angle et sa
    sablière, la porte, la petite fenêtre, l'arbre et la tête d'arbre où passeront les ailes."""
    foot = site.foot
    roof, barge = hood(canvas, site, POST_X, BUCK_HALF + 3, BUCK_FRONT - 2, BUCK_BACK + 2, BUCK_EAVE, BUCK_RISE + 1, 51, thickness=4, rounding=10)
    dx = canvas.xs + 0.5 - POST_X
    top_line = foot - BUCK_FRONT - (BUCK_EAVE + BUCK_RISE * np.sqrt(np.clip(1 - (dx / BUCK_HALF) ** 2, 0, 1)))
    bottom = foot - BUCK_FRONT - BUCK_FLOOR
    front = (np.abs(dx) <= BUCK_HALF) & (canvas.ys + 0.5 >= top_line) & (canvas.ys + 0.5 < bottom)
    up = (bottom - canvas.ys - 0.5) / (bottom - foot + BUCK_FRONT + BUCK_EAVE)
    boards(canvas, front, canvas.xs - (POST_X - BUCK_HALF), 6, 0.42 + 0.14 * up, 52, height=face_height(canvas, site, BUCK_FRONT), grey=0.55)
    corner = front & ((np.abs(dx) > BUCK_HALF - 3) | (canvas.ys + 0.5 >= bottom - 5))
    canvas.paint(corner, to_ramp(0.5 + 0.25 * (dx < 0) - 0.15 * (canvas.ys + 0.5 >= bottom - 1) + 0.1 * (noise_2d(canvas, 1, 4, 53) - 0.5), RAMPS["oak"]))
    canvas.paint(front & (np.abs(canvas.ys + 0.5 - (foot - BUCK_FRONT - BUCK_EAVE)) < 1.5) & (np.abs(dx) < BUCK_HALF - 3), RAMPS["oak"][2])   # la sablière
    for nail_x in (POST_X - BUCK_HALF + 1, POST_X + BUCK_HALF - 2):
        for nail_y in range(int(bottom) - 10, int(foot - BUCK_FRONT - BUCK_EAVE), -14):
            dot(canvas, nail_x, nail_y, RAMPS["iron"][2])
    damp = front & (canvas.ys + 0.5 > bottom - 14) & (fbm(canvas, 5, 3, 54) * 14 > bottom - canvas.ys)
    darken(canvas, damp, (0.84, 0.88, 0.9))
    door_x0, door_x1, door_top = POST_X - 8, POST_X + 7, int(bottom) - 34
    door = box(canvas, door_x0, door_top, door_x1, bottom - 6)
    boards(canvas, door, canvas.xs - door_x0 + 1, 4, 0.46, 55, ramps=(RAMPS["oak"], RAMPS["wood"]), grey=0.6)
    for rail in (door_top + 5, int(bottom) - 12):                                      # les traverses et les pentures
        canvas.paint(door & (np.abs(canvas.ys + 0.5 - rail) < 1.5), RAMPS["oak"][4])
        canvas.paint(door & (np.abs(canvas.ys + 0.5 - rail) < 1) & (canvas.xs < door_x0 + 9), RAMPS["iron"][1])
    canvas.paint(box(canvas, door_x1 - 3, door_top + 16, door_x1 - 2, door_top + 17), RAMPS["trefoil"][1])
    darken(canvas, door & (canvas.ys < door_top + 2))
    sill = box(canvas, door_x0 - 2, bottom - 6, door_x1 + 2, bottom - 4)
    canvas.paint(sill, RAMPS["oak"][4], normal=parts.UP)
    outline(canvas, door | sill)
    hatch = box(canvas, POST_X - BUCK_HALF + 8, int(foot - BUCK_FRONT - BUCK_EAVE) + 12, POST_X - BUCK_HALF + 19, int(foot - BUCK_FRONT - BUCK_EAVE) + 24)
    canvas.paint(hatch, to_ramp(0.32 + 0.3 * (canvas.ys < hatch.nonzero()[0].min() + 3), RAMPS["cave_dark"]))
    flap = box(canvas, POST_X - BUCK_HALF + 8, int(foot - BUCK_FRONT - BUCK_EAVE) + 4, POST_X - BUCK_HALF + 19, int(foot - BUCK_FRONT - BUCK_EAVE) + 11)
    canvas.paint(flap, to_ramp(0.62 - 0.2 * ((canvas.xs % 4) == 0), RAMPS["oak"]), normal=np.array([0.0, 0.7, 0.7]))
    outline(canvas, hatch | flap)
    shaft = box(canvas, POST_X - 5, POST_AXLE_Y - SHAFT_REACH - 2, POST_X + 4, POST_AXLE_Y)        # l'arbre, du pignon à la tête
    shaft_x = (canvas.xs + 0.5 - POST_X) / 5
    canvas.paint(shaft, to_ramp(0.55 - 0.4 * shaft_x + 0.1 * (noise_2d(canvas, 3, 1, 56) - 0.5), RAMPS["oak"]), normal=parts.FACADE_NORMAL,
                 height=POST_AXLE_Z)
    canvas.paint(shaft & (np.abs(canvas.ys + 0.5 - (POST_AXLE_Y - 6)) < 1), RAMPS["iron"][1])
    darken(canvas, front & box(canvas, POST_X - 6, POST_AXLE_Y - SHAFT_REACH + 1, POST_X + 9, POST_AXLE_Y + 20) & ~shaft & (noise_2d(canvas, 2, 6, 57) > 0.35),
           (0.8, 0.8, 0.88))                                                         # la coulure sous l'arbre
    outline(canvas, shaft)
    return front | roof | barge


def draw_post_mill(canvas):
    site, rng = POST_SITE, np.random.default_rng(71)
    post_back(canvas, site, rng)
    post_trestle(canvas, site, rng)
    post_buck(canvas, site, rng)
    sack(canvas, POST_X - 34, site.foot - 3, -1)                                     # deux sacs de grain près du dé sud
    sack(canvas, POST_X - 22, site.foot - 1, 1)
    for tuft_x, tuft_y, size in ((POST_X - PIER_REACH - 9, site.foot - PIVOT_DEPTH + 9, 9), (POST_X + PIER_REACH + 9, site.foot - PIVOT_DEPTH + 9, 8),
                                 (POST_X + 11, site.foot - 2, 8), (site.west + 4, site.foot - site.depth + 30, 7), (POST_X - 44, site.foot - 2, 6)):
        tuft(canvas, tuft_x, tuft_y, size, rng)
    outline(canvas, canvas.rgba[..., 3] > 0)
    contact_shadow(canvas, ellipse(canvas, POST_X - 6, site.foot - PIVOT_DEPTH + 14, 70, 38)[0], alpha=70)


def sack(canvas, x, foot, lean):
    """Un sac de toile de jute plein, posé debout, son col noué ; `lean` le penche (-1 à gauche, 1 à droite)."""
    dx, dy = canvas.xs + 0.5 - x - lean * 0.12 * (foot - canvas.ys), canvas.ys + 0.5 - (foot - 8)
    belly = (np.abs(dx / 6.2) ** 2.4 + np.abs(dy / 8) ** 2.4) <= 1
    neck = (np.abs(dx - lean * 0.5) <= 2.2 - 0.5 * (dy + 10 > 0)) & (dy >= -13) & (dy < -7)
    weave = ((canvas.xs + canvas.ys) % 2 == 0)
    value = 0.66 - 0.3 * dx / 6.2 - 0.18 * dy / 8 + 0.05 * weave - 0.15 * (np.abs(dx + 1) < 0.6) * (dy > -4)
    canvas.paint(belly | neck, to_ramp(value, RAMPS["sand"]), normal=parts.FACADE_NORMAL, height=np.clip(foot - canvas.ys, 0, 20))
    canvas.paint(neck & (np.abs(dy + 9) < 1), RAMPS["work_brown"][1])
    outline(canvas, belly | neck)


POST_TURNS = turns_of(POST_SITE, POST_X, POST_AXLE_Y, SAIL_FRAMES, SAIL_CADENCE)

PIECES = [Piece(POST, *POST_CELLS, POST_SITE.anchor_x, POST_SITE.anchor_y, False, draw_post_mill, turns=POST_TURNS)]
PIECES += sail_pieces(POST, POST_TURN_CELLS, POST_SAIL, POST_AXLE_Z, "shutter_green")
