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
from kit.canvas import darken, fbm, noise_2d, outline, to_ramp, to_ramps
from kit.charter import CELL, RAMPS
from kit.finish import finish
from kit.house_parts import FACADE_NORMAL, UP
from kit.volume import march
from pieces.marsh_wall_walk import FAR, MERLON_RISE, PARADOS_RISE, PARADOS_WIDTH, paint_walk
from maps.terrain import CORNER_TOWER_RADIUS, GATE_TOWER_RADIUS   # les rayons du plan (build_enclosure, D29)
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
COPING = 52                          # le haut du parapet côté fossé, jusqu'au bord sud (marsh_wall_walk, D30)
JOINT_SEEDS = (811, 853)             # les deux matières d'un joint
SEAM_REACH = (3.5, 27.5)             # en deçà, la matière du joint ouest seule ; au-delà, celle du joint est
DETAIL_SPAN = (7, 25)                # les détails restent entre ces colonnes de points, loin des joints
TONE_COURSES = 32                    # les teintes de briques tirées par rang (de quoi couvrir la face)
# Le pied sale (D29, « un mur qui touche l'eau est toujours un peu sale ») :
SILT_LOW, SILT_RISE = 7, 8           # le bord de la vase, de 7 à 15 points au-dessus de l'eau, tiré d'un bruit
SILT_GRAIN = 3                       # ... qui change tous les 3 points : un bord déchiqueté, pas une vague
SILT = (0.46, 0.55, 0.42)            # la vase et les algues : assombrit et verdit la pierre, ses joints restent lisibles
TIDE_MARK = np.array([226, 222, 204])   # la laisse claire du calcaire, juste au-dessus de la vase
CRACK = (46, 36, 50)                 # le creux d'une fissure : presque noir, tiré vers le violet (D14)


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


def silt_and_tide(canvas, wet, height, edge):
    """Le pied sale : sous le bord irrégulier `edge` (en points), la vase et les algues sur la pierre du pied (`wet`,
    `height` : sa hauteur en points) ; juste au-dessus, la laisse claire du calcaire qu'a laissé l'eau en baissant."""
    darken(canvas, wet & (height >= WET_FOOT) & (height < edge), SILT)
    mark = wet & (height >= edge) & (height < edge + 1.5) & (canvas.rgba[..., 3] > 0)
    rgb = canvas.rgba[mark, :3].astype(float)
    canvas.rgba[mark, :3] = np.round(rgb + (TIDE_MARK - rgb) * 0.4).astype(np.uint8)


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
    green = bricks & mortar & (up < PLINTH_TOP + 10 + 22 * damp) & (damp > 0.42)    # le vert monte en s'effilochant
    canvas.paint(green, to_ramp(0.45 + 0.3 * damp, RAMPS["algae"]))
    # La vase, jusqu'à un bord tiré d'un bruit périodique sur la case : deux colonnes se raccordent (D29).
    tide = joint_blend(lambda seed: noise_2d(canvas, SILT_GRAIN, canvas.height_px, seed + 37), west, east, weight)
    silt_and_tide(canvas, face, up, SILT_LOW + SILT_RISE * tide)
    streaks = joint_blend(lambda seed: fbm(canvas, 6, 48, seed + 13, octaves=3), west, east, weight)
    darken(canvas, bricks & (up > PLINTH_TOP + 12) & (up < STRING_LOW) & (streaks > 0.6), (0.9, 0.88, 0.94))
    return face, up


def paint_top(canvas, west, east, weight, seed):
    """Le dessus du mur vu d'en haut (D30) : le muret côté ville au nord, les dalles du chemin de ronde, le parapet
    crénelé au sud, sur le fossé ; les merlons prolongent la brique de la face."""
    bricks = lambda mask, up: paint_bricks(canvas, mask, up, west, east, PLINTH_TOP, weight,
                                           [RAMPS["brick_yellow"], RAMPS["brick_rose"]])
    paint_walk(canvas, TOP, [(-FAR, TOP, FAR, FAR)], [(-FAR, -FAR, FAR, 0)], FACE, bricks, seed)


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
    spill = (canvas.ys >= COPING - 2) & (canvas.ys < TOP) & (canvas.xs >= low + 2) & (canvas.xs <= high - 2) \
        & (noise_2d(canvas, 3, 3, int(rng.integers(1000))) > 0.55)                    # le lierre qui déborde sur la couvertine
    canvas.paint(spill, to_ramp(np.full(up.shape, 0.6), RAMPS["leaf"]))
    paint_leaves(canvas, canvas.xs, up, leaves, stems)


def paint_leaves(canvas, across, up, leaves, stems, mask=True):
    """Des feuilles de lierre (`leaves` : (travers, hauteur, teinte), dans les coordonnées `across`, `up` des points) et
    leurs tiges : un dessous sombre donne l'épaisseur ; chaque feuille a sa teinte, plus claire vers le haut. `mask` :
    où elles peuvent se peindre (le fût d'une tour)."""
    backing = np.zeros(up.shape, bool)
    light = np.full(up.shape, -1.0)
    for leaf_x, leaf_up, tone in leaves:
        dx, dup = across - leaf_x, up - leaf_up
        near = (np.abs(dx) < 3) & (np.abs(dup) < 3.5)
        blade = near & ((dx / 1.9) ** 2 + (dup / 1.4) ** 2 <= 1)
        backing |= near & ((dx / 2.8) ** 2 + ((dup + 0.8) / 2.2) ** 2 <= 1)
        light = np.where(blade, 0.5 + 0.12 * tone + 0.12 * dup - 0.06 * dx, light)
    canvas.paint(stems & ~backing & mask, RAMPS["bark"][1], normal=FACADE_NORMAL, height=up + 1)
    canvas.paint(backing & mask, RAMPS["leaf"][0], normal=FACADE_NORMAL, height=up + 1)
    canvas.paint((light >= 0) & mask, to_ramp(light, RAMPS["leaf"]), normal=np.array([0.0, 0.7, 0.7]), height=up + 2)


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
        daisy_x, daisy_y = rng.integers(low, high), rng.integers(PARADOS_WIDTH + PARADOS_RISE + 2,
                                                                 COPING - MERLON_RISE - 2)   # sur les dalles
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
        paint_top(canvas, west, east, weight, 900 + 10 * draw + 4 * west + 2 * east)
        if DETAILS[draw]:
            DETAILS[draw](canvas, up, np.random.default_rng(900 + 10 * draw + 4 * west + 2 * east))
        finish(canvas, canvas.height_px, warmth=0.06, coolness=0.1, contact=3)
    return paint


# Les tours rondes : un cylindre de brique rose posé dans l'eau, un cordon de briques en saillie sous le haut, une
# terrasse dallée derrière un parapet crénelé (les tours d'angle) ou un toit en poivrière d'ardoise (les tours d'une
# porte). Le sol n'est pas raccourci (charte) : le dessus d'une tour est un disque entier ; une poivrière ne se lit
# en pointe, et non en dôme, que si elle est bien plus haute que son rayon.
TOWER_BODY_CELLS = 6                 # du pied au haut du fût : 3 cases au-dessus du chemin de ronde, la place d'une
                                     # porte (D29 ; 4 cases avant, une de plus que la courtine)
# Les mâchicoulis (D29) : en haut du fût, une couronne en saillie sur des consoles ; entre elles, les jours.
MACHICOLATION_OUT = 4                # la saillie de la couronne, en points
MACHICOLATION_BAND = 8               # le bandeau de la couronne, sous le haut du fût
CONSOLE_DROP = 10                    # une console descend encore de tant sous le bandeau, en biseau contre le fût
CONSOLE_PERIOD, CONSOLE_WIDTH = 8, 3 # une console tous les 8 points d'arc
CORDON = STRING_LOW                  # le cordon de briques du fût, à la hauteur du cordon de pierre de la courtine
PARAPET = 12                         # la hauteur des merlons au-dessus de la terrasse, en points
PARAPET_DEPTH = 12                   # l'épaisseur du parapet
MERLON_PERIOD, CRENEL = 26, 10       # un merlon et son créneau, mesurés le long du parapet
EAVES = 5                            # le débord du toit
GATE_ROOF_CELLS = 4.8                # près de deux fois le rayon du toit
MARGIN = 3                           # les points vides autour de l'image
FLAG_POLE = 64                       # la hampe du drapeau des tours d'angle
FINIAL_RISE, FINIAL_RADIUS = 10, 2   # l'épi de fer d'une poivrière : sa hauteur au-dessus de la pointe, son rayon
# L'étendard d'une tour de porte (lot 8, D33) : ses images (art/pieces/marsh_banners.py), les mêmes pour les quatre tours
# de porte (un même toit), couvrent BANNER_SIZE points (largeur, hauteur) de la toile d'une tour ; leur bas est le cerne
# du haut de l'épi, d'où monte sa hampe. Les tours de l'est ou du sud d'une porte battent à une autre cadence : les
# deux étendards d'une porte ne battent pas ensemble.
BANNER_SIZE, BANNER_FRAMES, BANNER_CADENCES = (38, 32), 8, (6, 7)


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


def tower_body(canvas, hit, arc, wall, radius, body, rng, wet):
    """Le fût (`wall`) : la brique rose en appareil flamand, le cordon de briques en saillie, le pied de pierre — dans
    l'eau (`wet`), sali de vase et d'algues sous une laisse claire ; au sec, net —, une fenêtre étroite cintrée."""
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
    dentils = wall & (z >= CORDON) & (z < CORDON + 8)
    canvas.paint(dentils, to_ramp(turn + 0.1 + 0.08 * (z >= CORDON + 6) - 0.14 * ((arc % 8 < 4) & (z < CORDON + 4)),
                                  RAMPS["brick_rose"]))
    darken(canvas, wall & (z >= CORDON - 3) & (z < CORDON), (0.78, 0.76, 0.9))      # l'ombre sous le cordon
    plinth = wall & (z < PLINTH_TOP)
    soaked = (z < WET_FOOT) & wet
    canvas.paint(plinth, to_ramp(turn - 0.05 + 0.2 * (z > PLINTH_TOP - 3) - 0.18 * soaked, RAMPS["stone"]),
                 normal=hit.normal, height=z + 1)
    canvas.paint(plinth & soaked, to_ramp(0.3 + 0.4 * turn, RAMPS["algae"]))   # au ras de l'eau, comme la courtine
    creep = noise_2d(canvas, 10, 14, 43)                                   # le vert qui monte dans les joints (D29)
    canvas.paint(bricks & mortar & (z < PLINTH_TOP + 6 + 20 * creep) & (creep > 0.4), to_ramp(0.4 + 0.3 * creep, RAMPS["algae"]))
    if wet:
        silt_and_tide(canvas, wall, z, SILT_LOW + SILT_RISE * noise_2d(canvas, SILT_GRAIN, canvas.height_px, 37))
    window_arc = -0.2 * radius
    frame = wall & (((np.abs(arc - window_arc) < 4) & (z > body - 64) & (z < body - 40))
                    | (np.hypot(arc - window_arc, z - (body - 40)) < 4))
    canvas.paint(frame, to_ramp(0.62 + 0.2 * (arc < window_arc), RAMPS["stone"]))
    opening = wall & (((np.abs(arc - window_arc) < 1.8) & (z > body - 60) & (z < body - 40))
                      | (np.hypot(arc - window_arc, z - (body - 40)) < 1.8))
    canvas.paint(opening, RAMPS["stone"][0])
    tower_crack_and_ivy(canvas, hit, arc, wall, radius, body, int(rng.integers(1 << 30)))


def stair_crack(along, z, position, start, courses, rng):
    """Une fissure en escalier sur les joints de l'appareil flamand (BOND), qui monte de `courses` rangs depuis le
    rang `start` : le long d'un lit jusqu'au joint montant le plus proche, puis le long de lui. `along` : la place
    le long du mur (l'arc d'une tour, l'abscisse d'une façade), en points ; `z` : la hauteur."""
    crack = np.zeros(np.shape(z), bool)
    heading = 1
    for course in range(start, start + courses):
        joints = (np.array([9.5, 15.5]) - 8 * (course % 2) + BOND * np.arange(-24, 25)[:, None]).ravel()
        heading = -heading if rng.random() < 0.25 else heading
        ahead = joints[(joints - position) * heading >= 0]
        target = float(ahead[np.argmin(np.abs(ahead - position))])
        low, high = sorted((position, target))
        crack |= (z >= course * COURSE + COURSE - 1) & (z < (course + 1) * COURSE) & (along >= low - 0.5) & (along <= high + 0.5)
        crack |= (np.abs(along - target) < 0.6) & (z >= course * COURSE) & (z < course * COURSE + COURSE - 1)
        position = target
    return crack


def climbing_ivy(along, z, positions, foot, rng):
    """Des brins de lierre montés de `foot` (une hauteur en points), un par place de `positions`, en zigzag, plus
    feuillus en bas : (feuilles, tiges) pour paint_leaves."""
    leaves, stems = [], np.zeros(np.shape(z), bool)
    for position in positions:
        length = rng.uniform(50, 130)
        for step in np.arange(0, length, 1.5):
            position += rng.uniform(-0.9, 0.9)
            centre = foot + step
            stems |= (np.abs(along - position) < 0.6) & (np.abs(z - centre) < 0.8)
            for _ in range(int(rng.poisson(0.4 + 0.8 * (1 - step / length)))):
                leaves.append((position + rng.uniform(-3, 3), centre + rng.uniform(-1, 1), rng.uniform(-1, 1)))
    return leaves, stems


def tower_crack_and_ivy(canvas, hit, arc, wall, radius, body, seed):
    """D29, tâche 40 : sur le fût, une fissure en escalier sur ses joints, à droite de la fenêtre ; à gauche, trois à
    cinq brins de lierre montés du pied (D30 : plus hauts, et un tirage par dessin, `seed`, pour que deux tours d'une
    porte ne soient pas jumelles)."""
    z = hit.z
    rng = np.random.default_rng(seed)
    start = int((body - rng.uniform(56, 96)) // COURSE)
    courses = int(rng.integers(6, 11))
    crack = stair_crack(arc, z, rng.uniform(0.15, 0.45) * radius, start - courses + 1, courses, rng)
    canvas.paint(wall & crack, np.array(CRACK), normal=hit.normal, height=np.minimum(z, 255))
    positions = -rng.uniform(0.3, 0.75, int(rng.integers(3, 6))) * radius
    leaves, stems = climbing_ivy(arc, z, positions, WET_FOOT + 4, rng)
    paint_leaves(canvas, arc, z, leaves, stems, wall)


def machicolations(canvas, hit, crown, distance, radius, body):
    """Les mâchicoulis : la couronne (`crown`), un bandeau de pierre claire en saillie, et sous lui ses consoles de
    pierre, en biseau contre le fût ; entre elles, les jours, le fût dans l'ombre de la couronne."""
    z = hit.z
    turn = painted_turn(hit.normal)
    console = crown & (z < body - MACHICOLATION_BAND - 0.5)
    band = crown & ~console
    edge = (z >= body - MACHICOLATION_BAND - 0.5) & (z < body - MACHICOLATION_BAND + 1.5)     # l'arête basse du bandeau
    canvas.paint(band, to_ramp(turn + 0.2 + 0.08 * (z > body - 3) - 0.16 * edge, RAMPS["stone"]),
                 normal=hit.normal, height=np.minimum(z + 1, 255))
    canvas.paint(console, to_ramp(turn + 0.14 - 0.1 * (z < body - MACHICOLATION_BAND - CONSOLE_DROP / 2), RAMPS["stone"]),
                 normal=hit.normal, height=np.minimum(z + 1, 255))
    gaps = hit.side & ~crown & (distance <= radius + 0.8) & (z >= body - MACHICOLATION_BAND - CONSOLE_DROP) \
        & (z < body - MACHICOLATION_BAND)
    darken(canvas, gaps, (0.36, 0.34, 0.46))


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
    # D30 : la mousse des ardoises, en plaques plus serrées vers le débord (là où l'eau reste) ; le lichen jaune.
    seed = int(rng.integers(1 << 30))
    climb = np.clip((eave - distance) / eave, 0, 1)                   # 0 au débord, 1 à la pointe
    clumps = fbm(canvas, 9, 9, seed)
    moss = roof_mask & ~fascia & (clumps > 0.6 + 0.3 * climb) & ~edge
    canvas.paint(moss, to_ramp(0.2 + 0.45 * turn + 0.1 * (clumps - 0.5), RAMPS["algae"]))
    lichen = roof_mask & ~fascia & ~moss & (noise_2d(canvas, 2, 2, seed + 1) > 0.94)
    canvas.paint(lichen, to_ramp(0.35 + 0.45 * turn, RAMPS["gorse"]))
    finial = roof_mask & (distance <= FINIAL_RADIUS)
    canvas.paint(finial, to_ramp(0.4 + 0.4 * (dx < 0), RAMPS["iron"]))


def terrace(canvas, hit, arc, distance, radius, body, centre, seed):
    """La terrasse d'une tour d'angle : des dalles en anneaux, de l'herbe dans les joints, l'ombre du parapet nord
    portée par la lumière du nord-ouest, une trappe de bois, des merlons couverts de pierre. `radius` : le dehors du
    parapet, posé sur la couronne des mâchicoulis."""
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
    canvas.paint((copings | sills) & (noise_2d(canvas, 2, 2, seed + 9) > 0.86), RAMPS["gorse"][0])   # le lichen (D30)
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


def tower(radius_cells, roof_cells, seed, wet=True):
    """Une tour de rayon `radius_cells`, coiffée d'une poivrière de `roof_cells` cases (0 : une terrasse)."""
    def paint(canvas):
        _, _, (centre_x, centre_y), _ = tower_frame(radius_cells, roof_cells)
        radius, body, roof = radius_cells * CELL, TOWER_BODY_CELLS * CELL, roof_cells * CELL

        outer = radius + MACHICOLATION_OUT                         # le dehors de la couronne des mâchicoulis

        def height_at(world_x, world_y):
            distance = np.hypot(world_x - centre_x, world_y - centre_y)
            if roof:
                cone = body + roof * np.clip(1 - distance / (radius + EAVES), 0, 1)
                finial = np.where(distance < FINIAL_RADIUS, body + roof + FINIAL_RISE, 0)
                return np.where(distance <= radius + EAVES, np.maximum(cone, finial), 0.0)
            arc = radius * np.arctan2(world_x - centre_x, world_y - centre_y)
            merlon = arc % MERLON_PERIOD >= CRENEL
            ring = np.where(merlon, body + PARAPET, body + 4)
            return np.where(distance <= outer, np.where(distance > outer - PARAPET_DEPTH, ring, body), 0.0)

        def floor_at(world_x, world_y):
            """Le dessous de la couronne, à plat entre les consoles, en biseau sous une console (le plus bas contre le
            fût) ; au-delà, le débord du toit, qui ne touche pas l'eau."""
            distance = np.hypot(world_x - centre_x, world_y - centre_y)
            console = radius * np.arctan2(world_x - centre_x, world_y - centre_y) % CONSOLE_PERIOD < CONSOLE_WIDTH
            bevel = CONSOLE_DROP * np.clip(1 - (distance - radius) / MACHICOLATION_OUT, 0, 1)
            crown = body - MACHICOLATION_BAND - np.where(console, bevel, 0)
            return np.where(distance <= radius, 0.0, np.where(distance <= outer, crown, body - 4))

        top_height = body + (roof + FINIAL_RISE if roof else PARAPET)
        hit = march(canvas, height_at, top_height, floor_at)
        rng = np.random.default_rng(seed)
        arc = radius * np.arctan2(hit.x - centre_x, hit.y - centre_y)
        distance = np.hypot(hit.x - centre_x, hit.y - centre_y)
        crown = hit.solid & (distance > radius + 0.5) & (distance <= outer + 0.5) & (hit.z < body - (4 if roof else 0))
        roof_mask = hit.solid & ~crown & ((hit.z >= body) | (distance > radius + 0.5)) if roof else np.zeros(distance.shape, bool)
        tower_body(canvas, hit, arc, hit.side & (distance <= radius + 0.8) & ~roof_mask & ~crown, radius, body, rng, wet)
        machicolations(canvas, hit, crown, distance, radius, body)
        shaft = hit.side & (distance <= radius + 0.8) & ~roof_mask & ~crown
        drips = noise_2d(canvas, 3, canvas.height_px, seed + 3)          # D30 : les coulures, une par colonne de points
        reach = body - MACHICOLATION_BAND - CONSOLE_DROP - 4 - 40 * noise_2d(canvas, 5, canvas.height_px, seed + 4)
        darken(canvas, shaft & (drips > 0.6) & (hit.z > reach) & (hit.z < body - MACHICOLATION_BAND - CONSOLE_DROP),
               (0.84, 0.84, 0.9))
        if roof:
            pepper_pot(canvas, hit, roof_mask, (centre_x, centre_y), radius, body, roof, rng)
        else:
            terrace(canvas, hit, arc, distance, outer, body, (centre_x, centre_y), seed)
        finish(canvas, round(centre_y + radius), warmth=0.06, coolness=0.12, contact=3)
        outline(canvas, canvas.rgba[..., 3] > 0)
        if not roof:
            flag(canvas, centre_x, centre_y - body, seed)
    return paint


def banner_box():
    """La boîte des images de l'étendard dans la toile d'une tour de porte, en points : (x0, y0, largeur, hauteur). Sa
    hampe prend les deux colonnes du milieu de l'épi ; y0 est négatif, l'étendard dépasse au-dessus de la toile."""
    _, _, (centre_x, centre_y), _ = tower_frame(GATE_TOWER_RADIUS, GATE_ROOF_CELLS)
    tip = round(centre_y - TOWER_BODY_CELLS * CELL - GATE_ROOF_CELLS * CELL - FINIAL_RISE - FINIAL_RADIUS)
    width, height = BANNER_SIZE
    return int(np.floor(centre_x)) - 1, tip - height + 1, width, height


def tower_piece(name, radius_cells, roof_cells, seed, wet=True, banner=None):
    """`banner` : la cadence de l'étendard d'une tour de porte (D33), ses images posées au coin de banner_box()."""
    width, height, _, (anchor_x, anchor_y) = tower_frame(radius_cells, roof_cells)
    x0, y0, _, _ = banner_box()
    moves = ({"name": "banner", "frames": "marsh_banner", "images": BANNER_FRAMES, "x": x0 / CELL - anchor_x,
              "y": y0 / CELL - anchor_y, "cadence": banner},) if banner else None
    return Piece(name, width, height, anchor_x, anchor_y, False, tower(radius_cells, roof_cells, seed, wet), moves=moves)



PIECES = [Piece(f"marsh_curtain_{west}{east}_{draw}", 1, COLUMN_CELLS, 0.5, COLUMN_CELLS, False, curtain(west, east, draw))
          for west in (0, 1) for east in (0, 1) for draw in range(len(DETAILS))] + [
    tower_piece("marsh_tower_corner", CORNER_TOWER_RADIUS, 0, 941),
    tower_piece("marsh_tower_gate", GATE_TOWER_RADIUS, GATE_ROOF_CELLS, 947, banner=BANNER_CADENCES[0]),
    # Une tour de porte au pied sur le pavé (la porte du nord, relecture du lot 5) : le même dessin, sans la vase.
    tower_piece("marsh_tower_gate_dry", GATE_TOWER_RADIUS, GATE_ROOF_CELLS, 947, wet=False, banner=BANNER_CADENCES[0]),
    # D30 : un second dessin par sorte de tour ; la tour de l'est ou du sud d'une porte le prend (levels/marsh/tileset.js).
    tower_piece("marsh_tower_corner_2", CORNER_TOWER_RADIUS, 0, 953),
    tower_piece("marsh_tower_gate_2", GATE_TOWER_RADIUS, GATE_ROOF_CELLS, 959, banner=BANNER_CADENCES[1]),
    tower_piece("marsh_tower_gate_dry_2", GATE_TOWER_RADIUS, GATE_ROOF_CELLS, 959, wet=False, banner=BANNER_CADENCES[1]),
]
