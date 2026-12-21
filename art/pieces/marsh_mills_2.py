"""Le moulin de pompage du marais (lot 7, D32), du type du moulin de l'Aile (recherche, section 1.1 : « tour de planches
brun foncé à pans, effilée vers le haut, tête orientable, 4 ailes en lattis, longue perche de queue jusqu'au sol, pieux
plantés tout autour, la vis sort au pied »). Même vue et mêmes outils que marsh_mills.py.
- marsh_mill_pump : le socle octogonal de brique chaulée ; la tour de planches brunes à huit pans, effilée, ses trois
  pans vus (sud-ouest au soleil, sud à contre-jour, sud-est à l'ombre), sa porte et ses jours ; la couronne et la
  calotte en berceau couverte de bardeaux, son pignon, la barbe peinte, l'arbre ; derrière, à droite, la perche de
  queue, sa jambe de force et son cabestan, la chaîne vers un pieu ; les pieux tout autour ; au pied, à gauche, la vis
  d'Archimède dans son auge de planches qui monte l'eau de la flaque jusqu'au bac.
- marsh_mill_pump_turn0 … 5 : ses quatre ailes, plus grandes que celles du moulin sur pivot.
"""
from typing import NamedTuple
import numpy as np
from kit import house_parts as parts
from kit.canvas import darken, fbm, noise_2d, outline, shift, to_ramp, to_ramps
from kit.charter import RAMPS
from kit.marsh_house import RELIEF_TOP
from kit.strokes import contact_shadow, ellipse
from pieces import Piece
from pieces.marsh_mills import (SAIL_CADENCE, SAIL_FRAMES, boards, face_height, hood, sail_pieces, site_of, timber, tuft,
                                turns_of)

box, dot = parts.box, parts.dot
TAN = np.tan(np.pi / 8)                            # un pan d'octogone : sa demi-largeur sur son apothème

PUMP = "marsh_mill_pump"
PUMP_CELLS, PUMP_TURN_CELLS = (6, 11), 8
PUMP_SITE = site_of(PUMP, *PUMP_CELLS)
PUMP_X = PUMP_SITE.door                            # l'axe de la tour : la porte au milieu de son pan sud
TOWER_DEPTH = PUMP_SITE.depth // 2                 # la tour au milieu de l'emprise
SOCLE_APOTHEM, SOCLE_TOP = 46, 16                  # le socle de brique chaulée
STEP_RISE, STEP_REACH = 8, 7                       # la marche devant la porte : sa hauteur, son avancée
TOWER_FOOT, TOWER_HEAD, TOWER_TOP = 40, 24, 188    # l'apothème de la tour au pied et en tête, la hauteur de la tête
CAP_HALF, CAP_FRONT, CAP_BACK = 30, TOWER_DEPTH - 34, TOWER_DEPTH + 30   # la calotte : demi-largeur, avant, arrière
CAP_EAVE, CAP_RISE, CAP_ROUND = 206, 20, 28      # le haut des joues de la calotte, la flèche du berceau, l'arrière en dôme
SHAFT_REACH, PUMP_AXLE_Z = 10, 217                 # l'arbre dépasse de la calotte vers le sud ; la hauteur de l'axe
PUMP_AXLE_DEPTH = CAP_FRONT - SHAFT_REACH
PUMP_AXLE_Y = PUMP_SITE.foot - PUMP_AXLE_DEPTH - PUMP_AXLE_Z
PUMP_SAIL = 120                                    # le rayon des ailes : 7,5 cases d'envergure
# Les pieux plantés autour (pour accrocher le cabestan) : (est, nord) depuis l'axe, en points ; hauteur ; penché.
STAKES_BEHIND = ((42, 44, 18, 1), (-50, 30, 16, -1))
STAKES_FRONT = ((-60, 2, 20, 0), (60, -2, 22, 1), (44, -40, 15, 0), (24, -56, 19, -1))
# La vis : le haut de son auge dans le bac, au pied de la tour ; le bas dans la flaque (est, nord depuis le bord sud-ouest
# de l'emprise, hauteur), en points.
CISTERN = (20, 46, 26, 40, 22)                     # le bac : bord ouest, bord est, avant, arrière, hauteur
SCREW_TOP, SCREW_FOOT = (28, 30, 18), (6, 6, -4)
SCREW_HALF, SCREW_PITCH = 6.5, 9                   # le rayon de la vis dans son auge, le pas de ses spires
PUDDLE = (12, 8, 22, 8)                            # la flaque : centre (est, nord), demi-axes


class Tower(NamedTuple):
    mask: np.ndarray
    z: np.ndarray        # la hauteur du point au-dessus du sol
    face: np.ndarray     # -1 : le pan sud-ouest ; 0 : le pan sud ; 1 : le pan sud-est
    across: np.ndarray   # la distance au bord ouest du pan, en points
    side: np.ndarray     # la largeur du pan à cette hauteur


def octagon(canvas, centre_x, ground_y, z_low, z_high, apothem_low, apothem_high):
    """Les trois pans visibles d'un prisme octogonal effilé (un pan face au sud), de z_low à z_high : pour chaque point de
    l'écran, sur quel pan il tombe, à quelle hauteur et où sur le pan. `ground_y` : la ligne de l'écran où se peint le
    pied de l'axe. Un point du pan sud à la hauteur z se peint à ground_y + apothème(z) - z ; un pan en biais à
    ground_y + √2 apothème(z) - |dx| - z : on résout z pour chaque pan, puis on garde le pan qui tient."""
    dx = canvas.xs + 0.5 - centre_x
    level = ground_y - (canvas.ys + 0.5)
    taper = (apothem_low - apothem_high) / (z_high - z_low)
    root = np.sqrt(2)
    z_south = (level + apothem_low + taper * z_low) / (1 + taper)
    apothem_south = apothem_low - taper * (z_south - z_low)
    on_south = np.abs(dx) <= TAN * apothem_south
    z_slant = (level + root * (apothem_low + taper * z_low) - np.abs(dx)) / (1 + root * taper)
    apothem_slant = apothem_low - taper * (z_slant - z_low)
    on_slant = ~on_south & (np.abs(dx) <= apothem_slant)
    z = np.where(on_south, z_south, z_slant)
    apothem = np.where(on_south, apothem_south, apothem_slant)
    mask = (on_south | on_slant) & (z >= z_low) & (z < z_high)
    side = 2 * TAN * apothem
    across = np.where(on_south, dx + TAN * apothem, np.where(dx < 0, (apothem + dx) * root, (dx - TAN * apothem) * root))
    face = np.where(on_south, 0, np.sign(dx)).astype(int)
    return Tower(mask, z, face, across, side)


def socle(canvas, site):
    """Le socle octogonal de brique chaulée, son dessus de pierre, la chaux tombée par plaques et la mousse au pied."""
    ground_y = site.foot - TOWER_DEPTH
    base = octagon(canvas, PUMP_X, ground_y, 0, SOCLE_TOP, SOCLE_APOTHEM, SOCLE_APOTHEM)
    north = ground_y - SOCLE_TOP - (canvas.ys + 0.5)
    dx = canvas.xs + 0.5 - PUMP_X
    top = (np.abs(north) <= SOCLE_APOTHEM) & (np.abs(dx) <= SOCLE_APOTHEM) & (np.abs(north) + np.abs(dx) <= np.sqrt(2) * SOCLE_APOTHEM)
    stone = RAMPS["chalk_warm"]
    canvas.paint(top, to_ramp(0.82 - 0.2 * (dx + north) / SOCLE_APOTHEM / 2 + 0.06 * (noise_2d(canvas, 4, 4, 81) - 0.5), stone), normal=parts.UP, height=SOCLE_TOP)
    course = np.floor(base.z / 4).astype(int)
    joint = (base.z % 4 < 1) | ((base.across + 5 * (course % 2)) % 10 < 1)
    value = np.select([base.face < 0, base.face == 0], [0.82, 0.66], 0.48) + 0.05 * (noise_2d(canvas, 5, 2, 82) - 0.5) - 0.18 * joint
    canvas.paint(base.mask, to_ramp(value, RAMPS["whitewash"]), normal=parts.FACADE_NORMAL, height=base.z)
    flaked = base.mask & (fbm(canvas, 8, 6, 83) > 0.7)
    canvas.paint(flaked, to_ramp(0.5 + 0.1 * (base.face < 0) - 0.15 * (base.face > 0) - 0.2 * joint, RAMPS["brick"]))
    damp = base.mask & (base.z < 7) & (fbm(canvas, 5, 3, 84) * 8 > base.z)
    canvas.paint(damp, to_ramp(0.35 + 0.2 * (base.face < 0), RAMPS["moss_wool"]))
    canvas.paint(base.mask & ((np.abs(base.across) < 1) | (np.abs(base.across - base.side) < 1)) & (base.face != 0), stone[2])
    outline(canvas, base.mask | top)
    return base


def tower(canvas, site):
    """La tour : huit pans de planches brunes debout, effilés ; les arêtes, la porte, deux jours, la couronne."""
    ground_y = site.foot - TOWER_DEPTH
    shaft = octagon(canvas, PUMP_X, ground_y, SOCLE_TOP, TOWER_TOP, TOWER_FOOT, TOWER_HEAD)
    rise = (shaft.z - SOCLE_TOP) / (TOWER_TOP - SOCLE_TOP)
    base = np.select([shaft.face < 0, shaft.face == 0], [0.7, 0.44], 0.2) + 0.1 * rise
    lean = np.array([[-0.7, 0.7, 0.1], [0.0, 0.99, 0.1], [0.7, 0.7, 0.1]])[shaft.face + 1]
    boards(canvas, shaft.mask, shaft.across / shaft.side * 30, 6, base, 85, ramps=(RAMPS["wood"], RAMPS["oak"]), normal=lean,
           height=np.clip(shaft.z, 0, RELIEF_TOP), grey=0.35)
    edge_west = shaft.mask & (shaft.across < 1.6) & (shaft.face >= 0)
    edge_east = shaft.mask & (shaft.across > shaft.side - 1.6) & (shaft.face <= 0)
    canvas.paint(edge_west & (shaft.face == 0), to_ramp(0.8 + 0.1 * rise, RAMPS["oak"]))               # l'arête au soleil
    canvas.paint(edge_west & (shaft.face == 1), to_ramp(0.45 + 0.1 * rise, RAMPS["oak"]))
    canvas.paint(edge_east & (shaft.face == -1), to_ramp(0.75 + 0.1 * rise, RAMPS["oak"]))
    canvas.paint(edge_east & (shaft.face == 0), RAMPS["wood"][1])
    damp = shaft.mask & (shaft.z < SOCLE_TOP + 12) & (fbm(canvas, 6, 3, 86) * 12 > shaft.z - SOCLE_TOP)
    darken(canvas, damp, (0.8, 0.86, 0.86))
    crown = shaft.mask & (shaft.z > TOWER_TOP - 7)                                     # la couronne où tourne la calotte
    canvas.paint(crown, to_ramp(base + 0.1 - 0.35 * (shaft.z < TOWER_TOP - 5), RAMPS["oak"]))
    canvas.paint(crown & (shaft.z > TOWER_TOP - 1.5), RAMPS["oak"][5])
    for z_mid, face, half_w, half_h in ((118, 0, 5, 6), (74, -1, 4, 6)):              # deux jours, volet relevé
        middle = shaft.side / 2
        opening = shaft.mask & (shaft.face == face) & (np.abs(shaft.across - middle) <= half_w) & (np.abs(shaft.z - z_mid) <= half_h)
        canvas.paint(opening, to_ramp(0.2 + 0.3 * (shaft.z > z_mid + half_h - 3), RAMPS["cave_dark"]))
        flap = shaft.mask & (shaft.face == face) & (np.abs(shaft.across - middle) <= half_w + 1) & (shaft.z > z_mid + half_h) & (shaft.z <= z_mid + half_h + 5)
        canvas.paint(flap, to_ramp(0.62 - 0.25 * (shaft.face > -1), RAMPS["shutter_green"]), normal=np.array([0.0, 0.7, 0.7]))
        sill = shaft.mask & (shaft.face == face) & (np.abs(shaft.across - middle) <= half_w + 1) & (np.abs(shaft.z - (z_mid - half_h - 1)) < 1)
        canvas.paint(sill, RAMPS["oak"][4], normal=parts.UP)
        outline(canvas, opening | flap | sill)
    door = shaft.mask & (shaft.face == 0) & (np.abs(canvas.xs + 0.5 - PUMP_X) <= 7.5) & (shaft.z < SOCLE_TOP + 28)
    boards(canvas, door, canvas.xs - PUMP_X + 8, 4, 0.5 - 0.1 * (canvas.xs > PUMP_X), 87, ramps=(RAMPS["shutter_green"], RAMPS["boat_green"]), grey=0.3)
    canvas.paint(door & (np.abs(shaft.z - SOCLE_TOP - 22) < 1), RAMPS["shutter_green"][4])
    canvas.paint(door & (np.abs(shaft.z - SOCLE_TOP - 7) < 1) & (canvas.xs < PUMP_X + 2), RAMPS["iron"][1])
    canvas.paint(door & (np.abs(shaft.z - SOCLE_TOP - 20) < 1) & (canvas.xs < PUMP_X + 2), RAMPS["iron"][1])
    canvas.paint(door & (np.abs(shaft.z - SOCLE_TOP - 13) < 1) & (np.abs(canvas.xs + 0.5 - PUMP_X - 4.5) < 1), RAMPS["trefoil"][2])
    darken(canvas, door & (shaft.z > SOCLE_TOP + 26))
    outline(canvas, door)
    outline(canvas, shaft.mask)
    return shaft


def cap(canvas, site):
    """La calotte : le berceau de bardeaux, son pignon de planches, la barbe peinte sous l'arbre, l'arbre et sa tête."""
    foot = site.foot
    roof, gable = hood(canvas, site, PUMP_X, CAP_HALF, CAP_FRONT, CAP_BACK, CAP_EAVE, CAP_RISE, 91, bottom=TOWER_TOP, rounding=CAP_ROUND,
                       ramps=("wood", "oak"), shingles=8)
    dx = canvas.xs + 0.5 - PUMP_X
    bottom = foot - CAP_FRONT - TOWER_TOP
    boards(canvas, gable, canvas.xs - PUMP_X + CAP_HALF, 5, 0.42 + 0.1 * (dx < 0), 92, ramps=(RAMPS["wood"], RAMPS["oak"]),
           height=face_height(canvas, site, CAP_FRONT), grey=0.3)
    barge = gable & ~shift(gable, 3, 0)                                              # la rive cintrée, planche claire
    canvas.paint(barge, to_ramp(0.8 - 0.35 * (dx / CAP_HALF + 1) / 2 - 0.25 * ~shift(gable, 1, 0), RAMPS["oak"]))
    canvas.paint(gable & (canvas.ys + 0.5 >= bottom - 3), to_ramp(0.55 - 0.25 * (dx > 0), RAMPS["oak"]))           # la sole de la calotte
    beard = gable & (np.abs(dx) <= 13 - 0.5 * (canvas.ys + 0.5 - (PUMP_AXLE_Y + 2))) & (canvas.ys + 0.5 >= PUMP_AXLE_Y + 2) & (canvas.ys + 0.5 < bottom - 4)
    canvas.paint(beard, to_ramp(0.82 - 0.2 * (dx > 0), RAMPS["whitewash"]))           # la barbe, planche peinte sous l'arbre
    canvas.paint(beard & (np.abs(dx) <= 2.5) & (canvas.ys + 0.5 < PUMP_AXLE_Y + 8), RAMPS["shutter_red"][2])
    canvas.paint(beard & (np.abs(np.abs(dx) - 6) <= 1) & (np.abs(canvas.ys + 0.5 - PUMP_AXLE_Y - 6) < 1.5), RAMPS["shutter_green"][2])
    outline(canvas, gable)
    outline(canvas, beard)
    shaft = box(canvas, PUMP_X - 5, PUMP_AXLE_Y - SHAFT_REACH - 3, PUMP_X + 4, PUMP_AXLE_Y)
    canvas.paint(shaft, to_ramp(0.58 - 0.42 * (canvas.xs + 0.5 - PUMP_X) / 5 + 0.1 * (noise_2d(canvas, 3, 1, 93) - 0.5), RAMPS["oak"]),
                 normal=parts.FACADE_NORMAL, height=PUMP_AXLE_Z)
    canvas.paint(shaft & (np.abs(canvas.ys + 0.5 - (PUMP_AXLE_Y - 5)) < 1), RAMPS["iron"][1])
    outline(canvas, shaft)


def tail(canvas, site):
    """La perche de queue, de l'arrière de la calotte jusqu'au sol, sa jambe de force, son cabestan et la chaîne."""
    foot = site.foot
    top = (PUMP_X + 10, foot - CAP_BACK - TOWER_TOP - 4)
    low = (PUMP_X + 60, foot - TOWER_DEPTH - 46)
    pole = timber(canvas, top, low, 7, 0.42, TOWER_TOP, 8, seed=94)
    middle = (top[0] + 0.55 * (low[0] - top[0]), top[1] + 0.55 * (low[1] - top[1]))
    brace = timber(canvas, (PUMP_X + CAP_HALF - 4, foot - TOWER_DEPTH - 6 - TOWER_TOP), middle, 4, 0.4, TOWER_TOP, 90, seed=95)
    wheel_x, wheel_y = low[0] - 3, low[1] - 12
    rim, major, minor = ellipse(canvas, wheel_x, wheel_y, 11, 11)
    hole, _, _ = ellipse(canvas, wheel_x, wheel_y, 8.4, 8.4)
    angle = np.arctan2(minor, major)
    distance = np.hypot(major, minor)
    spokes = hole & ((np.abs(np.sin(angle * 3)) * distance * 11 < 1.3) | (distance < 0.25))
    handles = np.zeros(canvas.xs.shape, bool)
    for spoke in range(6):                                                           # les poignées qui dépassent du cercle
        handle_angle = spoke * np.pi / 3 + np.pi / 6
        reach_x, reach_y = np.cos(handle_angle), np.sin(handle_angle)
        handles |= timber(canvas, (wheel_x + 10 * reach_x, wheel_y + 10 * reach_y), (wheel_x + 15 * reach_x, wheel_y + 15 * reach_y), 2.4, 0.6, 20, 20, seed=96)
    canvas.paint(rim & ~hole, to_ramp(0.62 - 0.3 * major - 0.3 * minor + 0.1 * (np.abs(np.sin(angle * 6)) < 0.15), RAMPS["oak"]),
                 normal=parts.FACADE_NORMAL, height=np.clip(wheel_y + 11 - canvas.ys, 0, 30))
    canvas.paint(spokes, to_ramp(0.55 - 0.25 * major - 0.25 * minor, RAMPS["oak"]), normal=parts.FACADE_NORMAL)
    canvas.paint(spokes & (distance < 0.25), RAMPS["iron"][2])
    outline(canvas, pole | brace | (rim & ~hole) | spokes | handles)
    stake_x, stake_y = PUMP_X + STAKES_BEHIND[0][0], foot - TOWER_DEPTH - STAKES_BEHIND[0][1] - STAKES_BEHIND[0][2] + 3
    for link in range(12):                                                           # la chaîne, en maillons
        fraction = link / 11
        x = wheel_x + (stake_x - wheel_x) * fraction
        y = wheel_y + 4 + (stake_y - wheel_y - 4) * fraction + 5 * np.sin(np.pi * fraction)
        dot(canvas, int(x), int(y), RAMPS["iron"][2 if link % 2 else 0])


def stake(canvas, site, east, north, height, lean, seed):
    """Un pieu de chêne planté, gris de vieillesse : sa face fendue, son sommet scié de biais au soleil, la mousse au
    pied ; un sur deux porte un anneau de fer."""
    x, ground = PUMP_X + east, site.foot - TOWER_DEPTH - north
    rise = ground - canvas.ys - 0.5
    centre = x + lean * 0.08 * rise
    head_line = height + 1.5 * (canvas.xs + 0.5 - centre)                            # le sciage, de biais
    front = (np.abs(canvas.xs + 0.5 - centre) <= 2.2) & (rise >= 0) & (rise <= head_line)
    head = (np.abs(canvas.xs + 0.5 - centre) <= 2.2) & (rise > head_line) & (rise <= head_line + 3)
    split = (np.abs(canvas.xs + 0.5 - centre - 0.5) < 0.5) & (rise > height * 0.4) & (rise < height * 0.8)
    value = 0.5 - 0.32 * (canvas.xs + 0.5 - centre) / 2.2 + 0.1 * (noise_2d(canvas, 1, 4, seed) - 0.5) - 0.25 * split
    canvas.paint(front, to_ramps(value, [RAMPS["oak"], RAMPS["sandstone"]], np.full(canvas.xs.shape, 0.45)), normal=parts.FACADE_NORMAL,
                 height=np.clip(rise, 0, RELIEF_TOP))
    canvas.paint(head, to_ramp(0.82 - 0.2 * (canvas.xs + 0.5 > centre), RAMPS["sandstone"]), normal=parts.UP, height=height)
    canvas.paint(front & (rise < 3 + (seed % 3)), to_ramp(np.full(canvas.xs.shape, 0.45), RAMPS["moss_wool"]))
    if seed % 2:
        canvas.paint(front & (np.abs(rise - height * 0.6) < 1), to_ramp(0.6 - 0.3 * (canvas.xs + 0.5 > centre), RAMPS["iron"]))
    outline(canvas, front | head)


def screw(canvas, site):
    """La vis d'Archimède : le bac de planches ouvert où elle verse, son auge qui descend jusqu'à la flaque, la vis dedans
    (les spires claires, l'eau qui luit entre elles), trois cercles de fer ; l'eau du bac au soleil."""
    west, foot = site.west, site.foot
    left, right, front, back, top = CISTERN
    face = box(canvas, west + left, foot - front - top, west + right - 1, foot - front - 1)
    lid = box(canvas, west + left, foot - back - top, west + right - 1, foot - front - top - 1)
    boards(canvas, face, canvas.xs - west - left, 5, 0.5 - 0.15 * (canvas.xs - west - left) / (right - left), 96, height=face_height(canvas, site, front))
    canvas.paint(face & (np.abs(canvas.ys + 0.5 - (foot - front - top + 5)) < 1), RAMPS["iron"][1])
    rim = lid & ((canvas.xs < west + left + 2) | (canvas.xs >= west + right - 2) | (canvas.ys < foot - back - top + 2) | (canvas.ys >= foot - front - top - 2))
    water = lid & ~rim
    canvas.paint(water, to_ramps(0.45 + 0.4 * (noise_2d(canvas, 4, 1, 97) > 0.62) - 0.2 * (canvas.ys < foot - back - top + 5),
                                 [RAMPS["wet_chalk"], RAMPS["fen_cool"]], np.full(canvas.xs.shape, 0.4)), normal=parts.UP, height=top - 4)
    canvas.paint(rim, to_ramp(0.75 - 0.2 * (canvas.xs >= west + right - 2), RAMPS["oak"]), normal=parts.UP, height=top)
    outline(canvas, face | lid)
    upper = np.array([west + SCREW_TOP[0], foot - SCREW_TOP[1] - SCREW_TOP[2]], float)
    lower = np.array([west + SCREW_FOOT[0], foot - SCREW_FOOT[1] - SCREW_FOOT[2]], float)
    length = float(np.hypot(*(lower - upper)))
    unit = (lower - upper) / length
    along = (canvas.xs + 0.5 - upper[0]) * unit[0] + (canvas.ys + 0.5 - upper[1]) * unit[1]
    across = (canvas.xs + 0.5 - upper[0]) * unit[1] - (canvas.ys + 0.5 - upper[1]) * unit[0]
    trough = (along >= -2) & (along <= length) & (np.abs(across) <= SCREW_HALF + 2)
    height = np.clip(SCREW_TOP[2] + (SCREW_FOOT[2] - SCREW_TOP[2]) * along / length + 6, 0, RELIEF_TOP)
    walls = trough & (np.abs(across) > SCREW_HALF)
    canvas.paint(walls, to_ramp(0.3 - 0.12 * (across > 0) + 0.06 * ((along % 9) < 1), RAMPS["oak"]), normal=parts.UP, height=height)
    canvas.paint(walls & (np.abs(across) > SCREW_HALF + 1.2), to_ramp(0.62 - 0.3 * (across > 0) - 0.12 * ((along % 9) < 1), RAMPS["oak"]))
    inside = trough & ~walls
    bend = np.arcsin(np.clip(across / SCREW_HALF, -1, 1))                            # une spire vue d'en haut est un arc
    phase = (along + 1.3 * across + 1.6 * bend) % SCREW_PITCH                        # le filet penché sur le cylindre
    roundness = np.cos(bend)                                                         # le cylindre : clair au milieu, sombre aux bords
    light = 0.18 + 0.42 * roundness - 0.14 * across / SCREW_HALF
    canvas.paint(inside, to_ramp(light - 0.12, RAMPS["oak"]), normal=parts.UP, height=height)
    pool = inside & (phase > 4.5) & (across > 0.5)                                    # l'eau prise entre deux spires, du côté bas
    canvas.paint(pool, to_ramps(light + 0.1 + 0.3 * (phase > SCREW_PITCH - 1.2), [RAMPS["fen_cool"], RAMPS["wet_chalk"]], np.full(canvas.xs.shape, 0.5)))
    canvas.paint(inside & (phase < 1.5), to_ramp(light + 0.4, RAMPS["oak"]))           # le chant de la spire, au soleil
    canvas.paint(inside & (phase >= 1.5) & (phase < 2.6), to_ramp(light - 0.3, RAMPS["oak"]))   # son ombre
    for hoop in (6, length / 2, length - 8):
        canvas.paint(walls & (np.abs(along - hoop) < 1.2), to_ramp(0.65 - 0.4 * (across > 0), RAMPS["iron"]))
    darken(canvas, inside & (along < 4))
    outline(canvas, trough)
    gear = np.hypot(canvas.xs + 0.5 - upper[0] - 1, canvas.ys + 0.5 - upper[1] + 3) <= 5.5       # le rouet qui entraîne la vis
    teeth = np.abs(np.sin(np.arctan2(canvas.ys + 0.5 - upper[1] + 3, canvas.xs + 0.5 - upper[0] - 1) * 5)) > 0.4
    gear &= (np.hypot(canvas.xs + 0.5 - upper[0] - 1, canvas.ys + 0.5 - upper[1] + 3) <= 4.3) | teeth
    canvas.paint(gear, to_ramp(0.62 - 0.08 * (canvas.xs + 0.5 - upper[0]) - 0.07 * (canvas.ys + 0.5 - upper[1] + 3), RAMPS["oak"]), normal=parts.FACADE_NORMAL,
                 height=SCREW_TOP[2] + 6)
    canvas.paint(np.hypot(canvas.xs + 0.5 - upper[0] - 1, canvas.ys + 0.5 - upper[1] + 3) <= 1.6, RAMPS["iron"][1])
    outline(canvas, gear)


def puddle(canvas, site, rng):
    """La flaque d'où la vis tire l'eau : eau bleu-verte qui renvoie le ciel, rides autour de l'auge, bord de vase, joncs."""
    centre_x, centre_y = site.west + PUDDLE[0], site.foot - PUDDLE[1]
    pool, major, minor = ellipse(canvas, centre_x, centre_y, PUDDLE[2], PUDDLE[3])
    bank, _, _ = ellipse(canvas, centre_x, centre_y + 0.5, PUDDLE[2] + 2.5, PUDDLE[3] + 2)
    canvas.paint(bank & ~pool, to_ramp(0.35 + 0.25 * (minor < 0), RAMPS["mud"]), normal=parts.UP, height=0)
    sky = (minor < -0.35) | ((np.abs(np.sin(major * 5 + minor * 2)) < 0.2) & (minor < 0.4))
    value = 0.25 + 0.3 * (minor < 0) + 0.3 * sky + 0.08 * (noise_2d(canvas, 6, 2, 98) - 0.5)
    canvas.paint(pool, to_ramps(value, [RAMPS["fen_cool"], RAMPS["wet_chalk"]], np.clip(0.5 - 0.6 * minor, 0, 1)), normal=parts.UP, height=0)
    ripple = pool & (np.abs(np.hypot((canvas.xs + 0.5 - site.west - SCREW_FOOT[0]) / 2.2, canvas.ys + 0.5 - (site.foot - SCREW_FOOT[1] + 1)) - 3.5) < 0.6)
    canvas.paint(ripple, RAMPS["fall"][4])
    outline(canvas, bank)
    for reed_x in (centre_x - PUDDLE[2] - 1, centre_x + PUDDLE[2] - 2):
        tuft(canvas, reed_x, centre_y + 2, 11, rng, ramp="rush")


def draw_pump_mill(canvas):
    site, rng = PUMP_SITE, np.random.default_rng(99)
    tail(canvas, site)
    for index, (east, north, height, lean) in enumerate(STAKES_BEHIND):
        stake(canvas, site, east, north, height, lean, 100 + index)
    socle(canvas, site)
    tower(canvas, site)
    cap(canvas, site)
    front = TOWER_DEPTH - SOCLE_APOTHEM                                               # la marche de pierre devant le socle
    tread = box(canvas, PUMP_X - 10, site.foot - front - STEP_RISE, PUMP_X + 9, site.foot - (front - STEP_REACH) - STEP_RISE - 1)
    riser = box(canvas, PUMP_X - 10, site.foot - (front - STEP_REACH) - STEP_RISE, PUMP_X + 9, site.foot - (front - STEP_REACH) - 1)
    across = (canvas.xs + 0.5 - PUMP_X + 10) / 20
    canvas.paint(tread, to_ramp(0.86 - 0.25 * across + 0.05 * (noise_2d(canvas, 3, 2, 120) - 0.5), RAMPS["chalk_warm"]), normal=parts.UP, height=STEP_RISE)
    canvas.paint(riser, to_ramp(0.5 - 0.2 * across - 0.15 * (canvas.ys > riser.nonzero()[0].max() - 2), RAMPS["chalk_warm"]), normal=parts.FACADE_NORMAL,
                 height=face_height(canvas, site, front - STEP_REACH))
    outline(canvas, tread | riser)
    puddle(canvas, site, rng)
    screw(canvas, site)
    for index, (east, north, height, lean) in enumerate(STAKES_FRONT):
        stake(canvas, site, east, north, height, lean, 110 + index)
    for tuft_x, tuft_y, size in ((PUMP_X + 30, site.foot - 20, 8), (PUMP_X - 40, site.foot - TOWER_DEPTH + 30, 7),
                                 (PUMP_X + 50, site.foot - TOWER_DEPTH + 18, 9), (PUMP_X - 30, site.foot - 16, 8)):
        tuft(canvas, tuft_x, tuft_y, size, rng)
    outline(canvas, canvas.rgba[..., 3] > 0)
    contact_shadow(canvas, ellipse(canvas, PUMP_X + 6, site.foot - TOWER_DEPTH + 14, 66, 34)[0], alpha=70)


PUMP_TURNS = turns_of(PUMP_SITE, PUMP_X, PUMP_AXLE_Y, SAIL_FRAMES, SAIL_CADENCE)

PIECES = [Piece(PUMP, *PUMP_CELLS, PUMP_SITE.anchor_x, PUMP_SITE.anchor_y, False, draw_pump_mill, turns=PUMP_TURNS)]
PIECES += sail_pieces(PUMP, PUMP_TURN_CELLS, PUMP_SAIL, PUMP_AXLE_Z, "shutter_red")
