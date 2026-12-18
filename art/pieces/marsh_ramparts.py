"""Les remparts du marais (lot 5, D25) : la courtine et les tours rondes, en pièces hautes qui débordent de leur
emprise vers le haut, comme un bâtiment (charte, « l'image d'un bâtiment déborde vers le haut de son emprise »).

Ce que montrent les villes voisines (cahier, « Les remparts ») : des courtines en brique jaune-beige qui plongent
droit dans l'eau des fossés, un cordon de pierre claire au ras de l'eau, un parapet de brique couronné de pierre
derrière lequel court le chemin de ronde ; des tours rondes en brique orangé-rose, ceinturées d'un cordon de briques
en saillie. Ce qui pousse dessus : le lierre en cascade, la mousse des joints, la giroflée des murailles.

La courtine est une colonne d'une case de large par case du rang sud du mur. Deux colonnes voisines se raccordent
comme les sols à coins (D25) : chaque joint vertical porte l'une de deux matières (JOINT_SEEDS) ; une colonne
mêle la matière de son joint ouest et celle de son joint est, et une brique à cheval sur un joint prend la teinte
de la matière de ce joint, des deux côtés. Les détails (lierre, fente de tir…) restent loin des joints.
"""
import numpy as np
from kit.canvas import darken, fbm, noise_2d, outline, shade, to_ramp, to_ramps
from kit.charter import CELL, RAMPS
from kit.finish import finish
from kit.house_parts import FACADE_NORMAL, UP
from kit.volume import march
from pieces import Piece

WALL_FACE_CELLS = 3                  # la face, du pied dans l'eau au haut du parapet (D25)
WALL_DEPTH_CELLS = 2                 # l'épaisseur du mur sur le plan : son dessus, le chemin de ronde
COLUMN_CELLS = WALL_FACE_CELLS + WALL_DEPTH_CELLS
FACE = WALL_FACE_CELLS * CELL        # en points
TOP = WALL_DEPTH_CELLS * CELL
# La face, en points au-dessus du pied :
WET_FOOT = 5                         # la pierre mouillée et ses algues
PLINTH_TOP = 14                      # le cordon de pierre claire au ras de l'eau
STRING_LOW, STRING_HIGH = 80, 84     # le cordon de pierre sous le parapet
COURSE = 4                           # un rang de briques
BOND, STRETCHER = 16, 10             # l'appareil flamand : panneresse de 10 points, boutisse de 6, rangs décalés de 8
BOND_SHIFT = 4                       # le bord d'une colonne coupe une panneresse en son milieu, jamais un joint
# Le dessus, en rangs de points depuis le haut de l'image (le bord nord du mur) :
LIP = 6                              # la lèvre d'herbe du talus, côté ville
COPING = 52                          # la couvertine de pierre du parapet, jusqu'au bord sud
JOINT_SEEDS = (811, 853)             # les deux matières d'un joint
SEAM_REACH = (3.5, 27.5)             # en deçà, la matière du joint ouest seule ; au-delà, celle du joint est
DETAIL_SPAN = (7, 25)                # les détails restent entre ces colonnes de points, loin des joints
TONE_COURSES = 32                    # les teintes de briques tirées par rang (de quoi couvrir la face)


def seam_weight(x):
    """La part de la matière du joint est, de 0 (joint ouest) à 1 (joint est), en douceur."""
    low, high = SEAM_REACH
    fraction = np.clip((np.asarray(x, float) - low) / (high - low), 0, 1)
    return fraction * fraction * (3 - 2 * fraction)


def joint_blend(make, west, east, weight):
    """Un champ fait par `make(graine)` pour chacune des deux matières, mêlé d'ouest en est. Le champ d'une matière
    est périodique sur la case (kit.canvas.noise_2d) : au joint, les deux colonnes lisent le même."""
    first = make(JOINT_SEEDS[west])
    return first if west == east else first + (make(JOINT_SEEDS[east]) - first) * weight


def brick_bond(canvas, up, west, east, base):
    """L'appareil de la courtine au-dessus de `base` (points) : rang, place dans le rang, joints, et la teinte de
    chaque brique, prise à son milieu, mêlée des deux matières (une brique à cheval sur un joint : celle du joint)."""
    xs = canvas.xs
    course = np.floor((up - base) / COURSE).astype(int)
    row = (up - base) % COURSE
    shifted = xs + BOND_SHIFT + 8 * (course % 2)
    pos = shifted % BOND
    header = pos >= STRETCHER
    start = xs - pos
    centre = start + np.where(header, STRETCHER + 2.5, STRETCHER / 2 - 0.5)
    slot = ((np.floor(shifted / BOND) % 2) * 2 + header).astype(int)
    tables = [np.random.default_rng(seed).uniform(-1, 1, (TONE_COURSES, 4, 2)) for seed in JOINT_SEEDS]
    index = (course % TONE_COURSES, slot)
    weight = seam_weight(centre)[..., None]
    tone = tables[west][index] * (1 - weight) + tables[east][index] * weight
    bed = row == COURSE - 1
    head = (pos == STRETCHER - 1) | (pos == BOND - 1)
    return course, row, header, bed, head, tone[..., 0], tone[..., 1]


def paint_bricks(canvas, mask, up, west, east, base, weight, ramps):
    """Les briques à contre-jour, peintes claires à la main (charte) : une teinte par brique, une sur huit tirée
    vers la seconde rampe, le haut de chaque brique un rien plus clair, des joints plus sombres."""
    course, row, header, bed, head, tone, pick = brick_bond(canvas, up, west, east, base)
    patches = joint_blend(lambda seed: fbm(canvas, 16, 40, seed), west, east, weight)
    value = 0.6 + 0.07 * tone - 0.03 * header + 0.08 * (patches - 0.5) + 0.05 * (row == COURSE - 2) - 0.03 * (row == 0)
    mortar = bed | head
    value = np.where(mortar, 0.44 + 0.05 * (patches - 0.5), value)
    choice = np.where((pick > 0.72) & ~mortar, 0.5, 0.0)
    canvas.paint(mask, to_ramps(value, ramps, choice, steps=2), normal=FACADE_NORMAL, height=up + 1)
    return mortar


def stone_band(canvas, mask, up, values, joints, west, east, weight):
    """Une bande de pierre claire : une valeur par rang de points (`values`, du bas vers le haut), des joints."""
    grain = joint_blend(lambda seed: noise_2d(canvas, 4, 3, seed + 7), west, east, weight)
    low = int(up[mask].min())
    value = np.asarray(values)[np.clip((up - low).astype(int), 0, len(values) - 1)] + 0.06 * (grain - 0.5)
    value = np.where(joints, value - 0.18, value)
    canvas.paint(mask, to_ramp(value, RAMPS["stone"]), normal=FACADE_NORMAL, height=up + 1)


def paint_face(canvas, west, east, weight):
    up = canvas.height_px - 1 - canvas.ys
    xs = canvas.xs
    face = up < FACE
    # Le pied : la pierre mouillée, une ligne d'algues, puis le cordon de pierre claire au ras de l'eau.
    wet = face & (up < WET_FOOT)
    algae = joint_blend(lambda seed: noise_2d(canvas, 6, 2, seed + 3), west, east, weight)
    canvas.paint(wet, to_ramp(0.25 + 0.35 * algae * (up >= 2) + 0.1 * (up == WET_FOOT - 1), RAMPS["algae"]),
                 normal=FACADE_NORMAL, height=up + 1)
    plinth = face & (up >= WET_FOOT) & (up < PLINTH_TOP)
    plinth_values = [0.42, 0.5, 0.56, 0.6, 0.62, 0.64, 0.5, 0.82, 0.92]       # le cordon arrondi en haut, son ombre dessous
    plinth_joints = plinth & ((xs + BOND_SHIFT) % BOND == BOND - 1) & (up < PLINTH_TOP - 3)
    stone_band(canvas, plinth, up, plinth_values, plinth_joints, west, east, weight)
    # La brique, puis le cordon de pierre sous le parapet, puis le parapet.
    bricks = face & (up >= PLINTH_TOP) & ~((up >= STRING_LOW) & (up < STRING_HIGH))
    mortar = paint_bricks(canvas, bricks, up, west, east, PLINTH_TOP, weight, [RAMPS["brick_yellow"], RAMPS["brick_rose"]])
    string = face & (up >= STRING_LOW) & (up < STRING_HIGH)
    stone_band(canvas, string, up, [0.38, 0.6, 0.8, 0.93], string & ((xs + 7) % BOND == 0), west, east, weight)
    darken(canvas, face & (up >= STRING_LOW - 3) & (up < STRING_LOW), (0.82, 0.8, 0.9))   # l'ombre sous le cordon
    # L'humidité qui remonte du fossé, verdit les joints du bas ; les coulures sous le cordon.
    damp = joint_blend(lambda seed: fbm(canvas, 10, 12, seed + 11), west, east, weight)
    darken(canvas, bricks & (up < PLINTH_TOP + 20) & (damp * 26 > up - PLINTH_TOP), (0.86, 0.9, 0.9))
    green = bricks & mortar & (up < PLINTH_TOP + 16) & (damp > 0.45)
    canvas.paint(green, to_ramp(0.45 + 0.3 * damp, RAMPS["algae"]))
    streaks = joint_blend(lambda seed: fbm(canvas, 6, 48, seed + 13, octaves=3), west, east, weight)
    darken(canvas, bricks & (up > PLINTH_TOP + 12) & (up < STRING_LOW) & (streaks > 0.6), (0.9, 0.88, 0.94))
    return face, up


def paint_top(canvas, west, east, weight):
    """Le dessus du mur vu d'en haut : la lèvre d'herbe du talus (côté ville, éclairée par le nord), le chemin de
    ronde de terre battue entre deux bandes d'herbe, la couvertine de pierre du parapet."""
    ys, xs = canvas.ys, canvas.xs
    top = ys < TOP
    grass_field = joint_blend(lambda seed: fbm(canvas, 8, 8, seed + 17), west, east, weight)
    blades = joint_blend(lambda seed: noise_2d(canvas, 2, 5, seed + 19), west, east, weight)
    wander = joint_blend(lambda seed: noise_2d(canvas, 32, 64, seed + 23), west, east, weight)
    walk = top & (ys >= LIP) & (ys < COPING)
    path = walk & (np.abs(ys - (29 + 8 * (wander - 0.5))) < 7 + 4 * (grass_field - 0.5))
    lip = top & (ys < LIP)
    grass = (walk & ~path) | lip
    grass_value = 0.5 + 0.25 * (grass_field - 0.5) + 0.18 * (blades - 0.5) + 0.12 * lip - 0.08 * (ys > COPING - 4)
    canvas.paint(grass, to_ramp(grass_value, RAMPS["meadow"]), normal=UP, height=FACE)
    earth = joint_blend(lambda seed: noise_2d(canvas, 4, 4, seed + 29), west, east, weight)
    canvas.paint(path, to_ramp(0.5 + 0.3 * (earth - 0.5) - 0.1 * (blades < 0.25), RAMPS["path"]), normal=UP, height=FACE)
    coping = top & (ys >= COPING)
    rows = (ys - COPING).astype(int)
    coping_values = np.array([0.92, 0.86, 0.8, 0.78, 0.76, 0.74, 0.72, 0.7, 0.66, 0.6, 0.5, 0.42])
    lichen = joint_blend(lambda seed: noise_2d(canvas, 3, 3, seed + 31), west, east, weight)
    value = coping_values[np.clip(rows, 0, len(coping_values) - 1)] + 0.05 * (lichen - 0.5)
    value = np.where(coping & ((xs + BOND_SHIFT) % BOND == BOND - 1), value - 0.2, value)
    canvas.paint(coping, to_ramp(value, RAMPS["stone"]), normal=UP, height=FACE)
    canvas.paint(coping & (lichen > 0.82) & (rows > 1) & (rows < 9), RAMPS["gorse"][0])      # le lichen jaune
    canvas.paint(top & (ys == 0), to_ramp(np.full(xs.shape, 0.18), RAMPS["meadow"]))        # le cerne contre la ville


def ivy(canvas, up, rng):
    """Le lierre en cascade depuis le parapet : deux ou trois tiges qui pendent en zigzag, des feuilles serrées en
    haut, éparses en bas. Un dessous sombre donne l'épaisseur ; chaque feuille a sa teinte, plus claire vers le haut."""
    low, high = DETAIL_SPAN
    leaves = []
    stems = np.zeros(up.shape, bool)
    for _ in range(rng.integers(2, 4)):
        x = rng.uniform(low + 3, high - 3)
        length = rng.uniform(28, 64)
        for step in np.arange(0, length, 1.5):
            x = float(np.clip(x + rng.uniform(-0.9, 0.9), low + 2, high - 2))
            centre_up = FACE - 3 - step
            stems |= (np.abs(canvas.xs - x) < 0.6) & (np.abs(up - centre_up) < 0.8)
            density = 1 - step / length
            for _ in range(int(rng.poisson(0.6 + 1.6 * density))):
                spread = 1.5 + 3 * density
                leaves.append((x + rng.uniform(-spread, spread), centre_up + rng.uniform(-1, 1), rng.uniform(-1, 1)))
    backing = np.zeros(up.shape, bool)
    light = np.full(up.shape, -1.0)
    for leaf_x, leaf_up, tone in leaves:
        dx, dup = canvas.xs - leaf_x, up - leaf_up
        blade = (dx / 1.9) ** 2 + (dup / 1.4) ** 2 <= 1
        backing |= (dx / 2.8) ** 2 + ((dup + 0.8) / 2.2) ** 2 <= 1
        light = np.where(blade, 0.5 + 0.12 * tone + 0.12 * dup - 0.06 * dx, light)
    spill = (canvas.ys >= COPING - 2) & (canvas.ys < TOP) & (canvas.xs >= low + 2) & (canvas.xs <= high - 2) \
        & (noise_2d(canvas, 3, 3, int(rng.integers(1000))) > 0.55)                    # le lierre qui déborde sur la couvertine
    canvas.paint(spill, to_ramp(np.full(up.shape, 0.6), RAMPS["leaf"]))
    canvas.paint(stems & ~backing, RAMPS["bark"][1], normal=FACADE_NORMAL, height=up + 1)
    canvas.paint(backing, RAMPS["leaf"][0], normal=FACADE_NORMAL, height=up + 1)
    canvas.paint(light >= 0, to_ramp(light, RAMPS["leaf"]), normal=np.array([0.0, 0.7, 0.7]), height=up + 2)


def wallflowers_and_drips(canvas, up, rng):
    """La giroflée des murailles dans un joint, des coulures sous le cordon, des pâquerettes sur le chemin."""
    low, high = DETAIL_SPAN
    for _ in range(3):
        x = rng.integers(low + 1, high - 1)
        length = rng.integers(12, 34)
        streak = (np.abs(canvas.xs - x) < 1) & (up < STRING_LOW - 1) & (up > STRING_LOW - 1 - length)
        darken(canvas, streak, (0.78, 0.76, 0.86))
    tuft_x, tuft_up = rng.uniform(low + 4, high - 4), rng.uniform(40, 66)
    stems = (np.abs(canvas.xs - tuft_x) < 4) & (up > tuft_up) & (up < tuft_up + 6) & ((canvas.xs + up) % 3 == 0)
    canvas.paint(stems, RAMPS["leaf"][3], normal=FACADE_NORMAL, height=up + 2)
    for dx, dup in ((-3, 6), (0, 8), (3, 6), (-1, 4), (2, 9)):
        petal = ((canvas.xs - tuft_x - dx) ** 2 + (up - tuft_up - dup) ** 2) <= 1.6
        canvas.paint(petal, RAMPS["gorse"][1] if dx < 1 else RAMPS["roof_tile"][5], normal=FACADE_NORMAL, height=up + 3)
    for _ in range(4):
        daisy_x, daisy_y = rng.integers(low, high), rng.integers(LIP + 2, COPING - 3)
        canvas.paint((canvas.xs == daisy_x) & (canvas.ys == daisy_y), RAMPS["whitewash"][-1])


def slit_and_ring(canvas, up, rng):
    """Une fente de tir dans son encadrement de pierre, un anneau d'amarrage près de l'eau, et un rapiéçage de
    briques plus claires (une réparation)."""
    centre = rng.uniform(13, 19)
    frame = (np.abs(canvas.xs - centre) < 4) & (up >= 44) & (up < 64)
    canvas.paint(frame, to_ramp(0.7 + 0.1 * (canvas.xs < centre) - 0.12 * (up % 7 == 0), RAMPS["stone"]),
                 normal=FACADE_NORMAL, height=up + 1)
    slot = (np.abs(canvas.xs - centre) < 1.2) & (up >= 47) & (up < 61)
    canvas.paint(slot, RAMPS["stone"][0])
    ring_x, ring_up = rng.uniform(11, 21), 19.0
    ring = np.abs(np.hypot(canvas.xs - ring_x, (up - ring_up) * 1.2) - 3) < 0.8
    canvas.paint(ring & (up < ring_up + 1), to_ramp(0.5 + 0.5 * (canvas.xs < ring_x), RAMPS["iron"]),
                 normal=FACADE_NORMAL, height=up + 3)
    canvas.paint((np.abs(canvas.xs - ring_x) < 1.5) & (up >= ring_up) & (up < ring_up + 3), RAMPS["iron"][1])
    patch = (canvas.xs >= 9) & (canvas.xs <= 23) & (up >= 28) & (up < 38) & (canvas.rgba[..., 3] > 0) \
        & ((canvas.xs + up * 2) % 7 != 0)
    canvas.rgba[patch, :3] = np.clip(canvas.rgba[patch, :3].astype(float) * (1.1, 1.08, 1.0), 0, 255).astype(np.uint8)


DETAILS = (None, ivy, wallflowers_and_drips, slit_and_ring)


def curtain(west, east, draw):
    """La colonne de courtine pour un joint ouest `west`, un joint est `east` (0 ou 1) et le tirage `draw`."""
    def paint(canvas):
        weight = seam_weight(canvas.xs)
        face, up = paint_face(canvas, west, east, weight)
        paint_top(canvas, west, east, weight)
        if DETAILS[draw]:
            DETAILS[draw](canvas, up, np.random.default_rng(900 + 10 * draw + 4 * west + 2 * east))
        finish(canvas, canvas.height_px, warmth=0.06, coolness=0.1, contact=3)
    return paint


# Les tours rondes : un cylindre de brique rose posé dans l'eau, un cordon de briques en saillie sous le haut, une
# terrasse dallée derrière un parapet crénelé (les tours d'angle) ou un toit en poivrière d'ardoise (les tours d'une
# porte). Le sol n'est pas raccourci (charte) : le dessus d'une tour est un disque entier ; une poivrière ne se lit
# en pointe, et non en dôme, que si elle est bien plus haute que son rayon.
TOWER_BODY_CELLS = 4                 # du pied au haut du fût, une case de plus que la courtine
PARAPET = 12                         # la hauteur des merlons au-dessus de la terrasse, en points
PARAPET_DEPTH = 12                   # l'épaisseur du parapet
MERLON_PERIOD, CRENEL = 26, 10       # un merlon et son créneau, mesurés le long du parapet
EAVES = 5                            # le débord du toit
GATE_ROOF_CELLS = 4.8                # près de deux fois le rayon du toit
MARGIN = 3                           # les points vides autour de l'image
FLAG_POLE = 64                       # la hampe du drapeau des tours d'angle


def painted_turn(normal):
    """Le modelé peint d'une surface qui tourne (un fût, un cône), de 0 à 1 : clair au sud-ouest, sombre à l'est,
    un reflet froid sur le bord est. La lumière de la charte laisse les faces sud à contre-jour : on les peint claires
    à la main (charte)."""
    across, south = normal[..., 0], normal[..., 1]
    return 0.5 - 0.22 * across + 0.08 * south + 0.06 * (across > 0.92)


def tower_frame(radius_cells, roof_cells):
    """La taille de l'image (en cases), le centre du pied du fût dans l'image (en points) et son ancre (en cases)."""
    radius, body = radius_cells * CELL, TOWER_BODY_CELLS * CELL
    above = max(radius + PARAPET, FLAG_POLE + 2, roof_cells * CELL + 12) + EAVES     # le drapeau est au centre
    width = 2 * (radius + EAVES + MARGIN)
    height = MARGIN + above + body + radius + MARGIN
    centre_x, centre_y = width / 2, MARGIN + above + body
    return width / CELL, height / CELL, (centre_x, centre_y), (centre_x / CELL, (centre_y + radius) / CELL)


def tower_body(canvas, hit, arc, wall, radius, body, rng):
    """Le fût (`wall`) : la brique rose en appareil flamand, le cordon de briques en saillie, le pied de pierre dans
    l'eau, une fenêtre étroite cintrée qui donne sur le fossé."""
    z = hit.z
    turn = painted_turn(hit.normal)
    course = np.floor(z / COURSE).astype(int)
    shifted = arc + 8 * (course % 2)
    pos = shifted % BOND
    header = pos >= STRETCHER
    brick_id = course * 64 + np.floor(shifted / BOND).astype(int) * 2 + header
    tone = rng.uniform(-1, 1, 8192)[brick_id % 8192]
    mortar = (z % COURSE >= 3) | (np.abs(pos - (STRETCHER - 0.5)) < 0.6) | (pos > BOND - 1)
    value = turn + 0.05 * tone - 0.03 * header + 0.04 * (z % COURSE == 2) - 0.13 * mortar
    bricks = wall & (z >= PLINTH_TOP)
    canvas.paint(bricks, to_ramp(value, RAMPS["brick_rose"]), normal=hit.normal, height=np.minimum(z + 1, 255))
    dentils = wall & (z >= body - 24) & (z < body - 16)
    canvas.paint(dentils, to_ramp(turn + 0.1 + 0.08 * (z >= body - 18) - 0.14 * ((arc % 8 < 4) & (z < body - 20)),
                                  RAMPS["brick_rose"]))
    darken(canvas, wall & (z >= body - 27) & (z < body - 24), (0.78, 0.76, 0.9))      # l'ombre sous le cordon
    plinth = wall & (z < PLINTH_TOP)
    canvas.paint(plinth, to_ramp(turn - 0.05 + 0.2 * (z > PLINTH_TOP - 3) - 0.18 * (z < WET_FOOT), RAMPS["stone"]),
                 normal=hit.normal, height=z + 1)
    canvas.paint(plinth & (z < 3), to_ramp(0.3 + 0.4 * turn, RAMPS["algae"]))
    window_arc = -0.2 * radius
    frame = wall & (((np.abs(arc - window_arc) < 4) & (z > body - 64) & (z < body - 40))
                    | (np.hypot(arc - window_arc, z - (body - 40)) < 4))
    canvas.paint(frame, to_ramp(0.62 + 0.2 * (arc < window_arc), RAMPS["stone"]))
    opening = wall & (((np.abs(arc - window_arc) < 1.8) & (z > body - 60) & (z < body - 40))
                      | (np.hypot(arc - window_arc, z - (body - 40)) < 1.8))
    canvas.paint(opening, RAMPS["stone"][0])


def pepper_pot(canvas, hit, roof_mask, centre, radius, body, roof, rng):
    """La poivrière d'ardoise (`roof_mask`) : des rangs d'écailles qui tournent avec le cône, la tranche du débord,
    l'ombre du débord sur le fût, un épi de fer. Sa normale est celle du cône, calculée : la marche des rayons
    (kit.volume) prend une pente aussi raide pour une paroi."""
    centre_x, centre_y = centre
    z = hit.z
    eave = radius + EAVES
    dx, dy = hit.x - centre_x, hit.y - centre_y
    distance = np.maximum(np.hypot(dx, dy), 1e-6)
    slope = roof / eave
    normal = np.stack([dx / distance * slope, dy / distance * slope, np.ones(z.shape)], axis=-1)
    normal /= np.linalg.norm(normal, axis=-1, keepdims=True)
    fascia = roof_mask & (z < body)                                   # la tranche du débord, verticale
    row = np.floor((eave - distance) / 4.5).astype(int)
    around = np.arctan2(dx, dy) * distance                            # la longueur parcourue autour de l'axe
    shingle = np.floor((around + 3 * (row % 2)) / 6).astype(int)
    tone = rng.uniform(-1, 1, 4096)[(row * 97 + shingle) % 4096]
    edge = (eave - distance) % 4.5 < 1
    turn = painted_turn(normal)
    value = 0.12 + 0.9 * turn + 0.06 * tone - 0.14 * edge
    value = np.where(fascia, 0.2 + 0.6 * turn, value)
    canvas.paint(roof_mask, to_ramp(value, RAMPS["slate"]), normal=np.where(fascia[..., None], hit.normal, normal),
                 height=np.minimum(z + 1, 255))
    darken(canvas, hit.side & ~roof_mask & (z >= body - 10), (0.7, 0.68, 0.84))
    finial = roof_mask & (distance <= 2)
    canvas.paint(finial, to_ramp(0.4 + 0.4 * (dx < 0), RAMPS["iron"]))


def terrace(canvas, hit, arc, distance, radius, body, centre, seed):
    """La terrasse d'une tour d'angle : des dalles en anneaux, de l'herbe dans les joints, l'ombre du parapet nord
    portée par la lumière du nord-ouest, une trappe de bois, des merlons couverts de pierre."""
    centre_x, centre_y = centre
    z = hit.z
    inner = radius - PARAPET_DEPTH
    floor = hit.top & (z <= body + 0.5) & (distance < inner + 0.5)
    course = np.floor((hit.y - centre_y) / 12).astype(int)
    slab = np.floor((hit.x - centre_x + 8 * (course % 2)) / 16).astype(int)
    tone = np.random.default_rng(seed).uniform(-1, 1, 4096)[(course * 131 + slab) % 4096]
    joint = ((hit.y - centre_y) % 12 < 1) | ((hit.x - centre_x + 8 * (course % 2)) % 16 < 1)
    value = 0.66 + 0.06 * tone - 0.2 * joint
    shadow = np.zeros(z.shape, bool)
    for reach in (4, 8, 12, 16, 20):                                  # vers la lumière, à la pente du parapet
        shadow |= np.hypot(hit.x - 0.6 * reach - centre_x, hit.y - 0.8 * reach - centre_y) > inner
    value = np.where(shadow, value - 0.16, value)
    canvas.paint(floor, to_ramp(value, RAMPS["stone"]), normal=UP, height=np.minimum(z, 255))
    tufts = floor & joint & (fbm(canvas, 8, 8, seed + 5) > 0.68)
    canvas.paint(tufts, to_ramp(0.45 + 0.2 * ~shadow, RAMPS["meadow"]))
    hatch = floor & (np.abs(hit.x - centre_x - 0.35 * inner) < 8) & (np.abs(hit.y - centre_y + 0.35 * inner) < 6)
    canvas.paint(hatch, to_ramp(0.5 + 0.1 * (hit.y < centre_y - 0.35 * inner) - 0.2 * ((hit.x - centre_x) % 4 < 1),
                                RAMPS["oak"]), normal=UP, height=np.minimum(z, 255))
    copings = hit.top & (z >= body + PARAPET - 0.5)
    canvas.paint(copings, to_ramp(0.84 - 0.1 * (hit.y > centre_y), RAMPS["stone"]), normal=UP, height=np.minimum(z, 255))
    sills = hit.top & (z > body + 0.5) & (z < body + PARAPET - 0.5)
    canvas.paint(sills, to_ramp(np.full(z.shape, 0.6), RAMPS["stone"]), normal=UP, height=np.minimum(z, 255))
    inside_faces = hit.side & (distance < radius - 0.8) & (z > body)
    canvas.paint(inside_faces, to_ramp(0.5 + 0.1 * (hit.y < centre_y), RAMPS["brick_rose"]),
                 normal=hit.normal, height=np.minimum(z, 255))
    outside_top = hit.side & (distance >= radius - 0.8) & (z > body - 1)
    canvas.paint(outside_top, to_ramp(painted_turn(hit.normal), RAMPS["brick_rose"]), normal=hit.normal,
                 height=np.minimum(z, 255))


def flag(canvas, centre_x, top_y, seed):
    """La bannière de la ville sur sa hampe, au milieu de la terrasse : d'or au chevron de sable (les armoiries de la
    porte), en flamme à deux pointes qui flotte vers l'est."""
    xs, ys = canvas.xs, canvas.ys
    pole = (np.abs(xs - centre_x) < 1) & (ys <= top_y) & (ys > top_y - FLAG_POLE)
    canvas.paint(pole, to_ramp(0.4 + 0.4 * (xs < centre_x), RAMPS["oak"]), normal=FACADE_NORMAL, height=FLAG_POLE)
    canvas.paint((np.hypot(xs - centre_x, ys - (top_y - FLAG_POLE)) < 1.6), RAMPS["gorse"][1])
    along = xs - centre_x - 1
    wave = 1.6 * np.sin(along / 5 + seed)
    down = ys - wave - (top_y - FLAG_POLE + 3)                        # de 0 (haut du drapeau) à 16 (bas)
    notch = np.abs(down - 8) < np.clip(along - 20, 0, 8)              # l'entaille entre les deux pointes
    cloth = (along >= 0) & (along < 30) & (down >= 0) & (down < 16) & ~notch
    chevron = cloth & (np.abs(down - (4 + 0.6 * np.abs(along - 11))) < 2.2) & (along < 22)    # la pointe en haut
    shine = 0.5 + 0.2 * np.cos(along / 5 + seed)
    canvas.paint(cloth, to_ramp(shine + 0.1, RAMPS["gorse"]), normal=FACADE_NORMAL, height=FLAG_POLE)
    canvas.paint(chevron, to_ramp(shine - 0.3, RAMPS["iron"]))
    outline(canvas, cloth | pole)


def tower(radius_cells, roof_cells, seed):
    """Une tour de rayon `radius_cells`, coiffée d'une poivrière de `roof_cells` cases (0 : une terrasse)."""
    def paint(canvas):
        _, _, (centre_x, centre_y), _ = tower_frame(radius_cells, roof_cells)
        radius, body, roof = radius_cells * CELL, TOWER_BODY_CELLS * CELL, roof_cells * CELL

        def height_at(world_x, world_y):
            distance = np.hypot(world_x - centre_x, world_y - centre_y)
            if roof:
                cone = body + roof * np.clip(1 - distance / (radius + EAVES), 0, 1)
                finial = np.where(distance < 2, body + roof + 10, 0)
                return np.where(distance <= radius + EAVES, np.maximum(cone, finial), 0.0)
            arc = radius * np.arctan2(world_x - centre_x, world_y - centre_y)
            merlon = arc % MERLON_PERIOD >= CRENEL
            ring = np.where(merlon, body + PARAPET, body + 4)
            return np.where(distance <= radius, np.where(distance > radius - PARAPET_DEPTH, ring, body), 0.0)

        def floor_at(world_x, world_y):
            distance = np.hypot(world_x - centre_x, world_y - centre_y)
            return np.where(distance > radius, body - 4, 0.0)          # le débord du toit ne touche pas l'eau

        top_height = body + (roof + 10 if roof else PARAPET)
        hit = march(canvas, height_at, top_height, floor_at if roof else None)
        rng = np.random.default_rng(seed)
        arc = radius * np.arctan2(hit.x - centre_x, hit.y - centre_y)
        distance = np.hypot(hit.x - centre_x, hit.y - centre_y)
        roof_mask = hit.solid & ((hit.z >= body) | (distance > radius + 0.5)) if roof else np.zeros(distance.shape, bool)
        tower_body(canvas, hit, arc, hit.side & (distance <= radius + 0.8) & ~roof_mask, radius, body, rng)
        if roof:
            pepper_pot(canvas, hit, roof_mask, (centre_x, centre_y), radius, body, roof, rng)
        else:
            terrace(canvas, hit, arc, distance, radius, body, (centre_x, centre_y), seed)
        finish(canvas, round(centre_y + radius), warmth=0.06, coolness=0.12, contact=3)
        outline(canvas, canvas.rgba[..., 3] > 0)
        if not roof:
            flag(canvas, centre_x, centre_y - body, seed)
    return paint


def tower_piece(name, radius_cells, roof_cells, seed):
    width, height, _, (anchor_x, anchor_y) = tower_frame(radius_cells, roof_cells)
    return Piece(name, width, height, anchor_x, anchor_y, False, tower(radius_cells, roof_cells, seed))


CORNER_TOWER_RADIUS, REDAN_TOWER_RADIUS, GATE_TOWER_RADIUS = 3.2, 2.7, 2.6   # les rayons du plan (art/maps/terrain.py, build_enclosure)

PIECES = [Piece(f"marsh_curtain_{west}{east}_{draw}", 1, COLUMN_CELLS, 0.5, COLUMN_CELLS, False, curtain(west, east, draw))
          for west in (0, 1) for east in (0, 1) for draw in range(len(DETAILS))] + [
    tower_piece("marsh_tower_corner", CORNER_TOWER_RADIUS, 0, 941),
    tower_piece("marsh_tower_redan", REDAN_TOWER_RADIUS, 0, 953),          # les angles des redans (lot 5, tâche 34)
    tower_piece("marsh_tower_gate", GATE_TOWER_RADIUS, GATE_ROOF_CELLS, 947),
]
