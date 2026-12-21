"""Le moulin à eau du canal ouest (lot 7, D32) : la maisonnette de brique rouge à l'ouest de l'emprise, et à l'est la
grande roue à palettes dans son bief de planches. Même vue et mêmes outils que marsh_mills.py.
- marsh_mill_water : la maisonnette (le générateur des maisons, kit/marsh_house.py : brique, pannes, petite souche,
  lucarne et sa poutre de palan, la meule de rechange contre le mur) ; le bief de planches, l'eau bleu-verte qui
  court vers la maison et passe dessous, l'écume ; la vanne au bout du bief ; derrière la roue, le chevalet qui porte
  l'arbre. Pas de porte au sud : la colonne de la porte (largeur // 2) tombe sur la roue ; le devant reste dégagé.
- marsh_mill_water_turn0 … 3 : la roue, vue de trois quarts comme un tambour (deux jantes, huit bras de chaque côté,
  huit palettes entre elles), de 0 à 33,75 degrés dans le sens des aiguilles d'une montre (l'eau pousse le bas de la
  roue vers l'ouest). Ce qui est sous l'eau ou derrière le mur avant du bief n'est pas peint : le corps le cache.
"""
import numpy as np
from kit import house_parts as parts
from kit.canvas import Canvas, darken, fbm, noise_2d, outline, shade, shift, to_ramp, to_ramps
from kit.charter import CELL, RAMPS
from kit.marsh_house import FOOT, RELIEF_TOP, RISE, MarshHouse, draw_marsh_house
from kit.strokes import contact_shadow, ellipse
from pieces import Piece
from pieces.marsh_mills import boards, face_height, sack, site_of, timber, tuft, turns_of

box, dot = parts.box, parts.dot

WATER = "marsh_mill_water"
WATER_CELLS, WHEEL_CELLS = (6, 8), 4
WATER_SITE = site_of(WATER, *WATER_CELLS)
HOUSE_CELLS, HOUSE_DEPTH = 2.5, 2                 # la maisonnette : sa largeur et sa profondeur, en cases
HOUSE_EAST = round(HOUSE_CELLS * CELL) - 6        # le bord est de son mur (kit/marsh_house.py : le mur s'arrête à 6 points du bord)
RACE_SOUTH, RACE_NORTH, PLANK = 26, 58, 4         # le bief : ses faces intérieures sud et nord (au nord du pied), l'épaisseur des planches
RACE_TOP, WATER_Z, RACE_EAST = 8, -4, WATER_SITE.width - 4   # le haut de ses murs, le niveau de l'eau, son bout est
WHEEL_TIP, RIM_OUT, RIM_IN, WHEEL_HALF = 54, 44, 39, 6       # la roue : le bout des palettes, les jantes, sa demi-largeur
WHEEL_X = HOUSE_EAST + 6 + WHEEL_TIP
WHEEL_DEPTH = (RACE_SOUTH + RACE_NORTH) // 2
WHEEL_Z = WHEEL_TIP + WATER_Z - 6                 # les palettes plongent de 6 points sous l'eau
WHEEL_Y = WATER_SITE.foot - WHEEL_DEPTH - WHEEL_Z
WHEEL_FRAMES, WHEEL_STEP, WHEEL_CADENCE = 4, -11.25, 8    # huit palettes reviennent sur elles-mêmes au huitième de tour (D32)
# Ce qu'on voit de la roue, depuis son axe : au-dessous de WALL_CUT, le mur avant du bief la cache ; un point à `w` points
# en avant du milieu de la roue est sous l'eau au-dessous de SUNK + w.
WALL_CUT = WATER_SITE.foot - RACE_SOUTH - RACE_TOP - WHEEL_Y
SUNK = WHEEL_Z - WATER_Z
BEARING_DEPTH, BEARING_Z = RACE_NORTH + PLANK + 6, 50     # le chevalet de l'arbre, derrière le bief


def mill_house_extra(canvas, geo, rng):
    """Le métier de la maisonnette : la poutre du palan au-dessus de la lucarne et sa corde, la meule de rechange contre
    le mur, un sac au pied."""
    hoist_x = int(1.45 * CELL)
    beam = box(canvas, hoist_x - 1, geo.eave - 44, hoist_x + 14, geo.eave - 42)
    canvas.paint(beam, to_ramp(0.65 - 0.25 * (canvas.ys > geo.eave - 43), RAMPS["oak"]), normal=parts.UP, height=geo.foot - geo.eave + 40)
    canvas.paint(box(canvas, hoist_x + 12, geo.eave - 41, hoist_x + 12, geo.eave - 14), RAMPS["sand"][2])
    pulley = np.hypot(canvas.xs + 0.5 - hoist_x - 12.5, canvas.ys + 0.5 - (geo.eave - 40)) <= 2.2
    canvas.paint(pulley, RAMPS["iron"][1])
    outline(canvas, beam | pulley)
    stone_x, stone_y = geo.x0 + 11, geo.foot - 10
    millstone, major, minor = ellipse(canvas, stone_x, stone_y, 8.5, 10, 0.12)
    eye = np.hypot(canvas.xs + 0.5 - stone_x, canvas.ys + 0.5 - stone_y) <= 2
    grooves = np.abs(np.sin(np.arctan2(minor, major) * 5 + np.hypot(major, minor) * 2)) < 0.25
    canvas.paint(millstone, to_ramp(0.72 - 0.25 * major - 0.25 * minor - 0.12 * grooves, RAMPS["sandstone"]), normal=parts.FACADE_NORMAL,
                 height=np.clip(geo.foot - canvas.ys, 0, 30))
    canvas.paint(millstone & (np.hypot(major, minor) > 0.82), to_ramp(0.5 - 0.2 * major - 0.2 * minor, RAMPS["sandstone"]))
    canvas.paint(eye, RAMPS["cave_dark"][2])
    darken(canvas, shift(millstone, 1, 2) & ~millstone & geo.wall)
    outline(canvas, millstone)
    sack(canvas, geo.x1 - 8, geo.foot + 4, -1)


HOUSE = MarshHouse(width=3, depth=HOUSE_DEPTH, door_col=0, front="eaves", roof="roof_tile", wall="brick", storeys=1, wall_height=58,
                   ground=(("window", 1.6),), shutters="shutter_green", door="shutter_green", chimneys=(0.6,), dormers=(1.45,), seed=131,
                   extra=mill_house_extra)


def paste(canvas, part, left, top):
    """Pose la toile `part` sur `canvas`, son coin haut gauche en (left, top) : sa couleur, sa normale, sa hauteur."""
    region = (slice(top, top + part.height_px), slice(left, left + part.width_px))
    opaque = part.rgba[..., 3] > 0
    canvas.rgba[region][opaque] = part.rgba[opaque]
    canvas.normal[region][opaque] = part.normal[opaque]
    canvas.height[region][opaque] = part.height[opaque]
    canvas.relief[region][opaque] = part.relief[opaque]


def race(canvas, site, rng):
    """Le bief : le mur nord de planches (son dessus, sa face mouillée), l'eau qui court vers l'ouest et passe sous la
    maison, l'écume au pied de la roue et sous la vanne, puis le mur sud (son dessus, sa face au soleil du sud)."""
    foot, west, east = site.foot, HOUSE_EAST + 1, RACE_EAST
    span = (canvas.xs >= west) & (canvas.xs < east)
    north_top = span & (canvas.ys + 0.5 >= foot - RACE_NORTH - PLANK - RACE_TOP) & (canvas.ys + 0.5 < foot - RACE_NORTH - RACE_TOP)
    north_face = span & (canvas.ys + 0.5 >= foot - RACE_NORTH - RACE_TOP) & (canvas.ys + 0.5 < foot - RACE_NORTH - WATER_Z)
    level = foot - RACE_NORTH - canvas.ys - 0.5                                      # la hauteur d'un point de la face nord
    canvas.paint(north_top, to_ramp(0.72 + 0.08 * (noise_2d(canvas, 8, 1, 141) - 0.5) - 0.2 * ((canvas.xs - west) % 29 < 1), RAMPS["oak"]),
                 normal=parts.UP, height=RACE_TOP)
    plank = (level - WATER_Z) % 4
    canvas.paint(north_face, to_ramps(0.45 - 0.2 * (plank < 1) + 0.08 * (noise_2d(canvas, 6, 1, 142) - 0.5), [RAMPS["oak"], RAMPS["silt"]],
                                      np.clip(1 - (level - WATER_Z) / 8, 0, 1)), normal=parts.FACADE_NORMAL, height=np.clip(level, 0, 20))
    canvas.paint(north_face & (level < WATER_Z + 3) & (fbm(canvas, 4, 2, 143) > 0.45), to_ramp(np.full(canvas.xs.shape, 0.4), RAMPS["moss_wool"]))
    water = span & (canvas.ys + 0.5 >= foot - RACE_NORTH - WATER_Z) & (canvas.ys + 0.5 < foot - RACE_SOUTH - RACE_TOP)
    distance = (canvas.ys + 0.5 - (foot - RACE_NORTH - WATER_Z))                     # du mur nord vers le sud
    streak = noise_2d(canvas, 14, 1, 144) - 0.5                                     # les filets du courant, couchés vers l'ouest
    sky = (np.abs(streak) < 0.05) | (fbm(canvas, 18, 3, 145) > 0.66)
    value = 0.28 + 0.025 * distance + 0.3 * sky - 0.15 * (distance < 3)
    canvas.paint(water, to_ramps(value, [RAMPS["fen_cool"], RAMPS["wet_chalk"]], np.clip(0.6 + 0.3 * (fbm(canvas, 30, 8, 146) - 0.5) + 0.2 * sky, 0, 1)),
                 normal=parts.UP, height=0)
    under = water & (np.abs(canvas.xs + 0.5 - WHEEL_X) < 34)                          # l'ombre de la roue sur l'eau
    darken(canvas, under & (distance < 10), (0.78, 0.8, 0.86))
    churn = np.clip(1 - np.abs(np.abs(canvas.xs + 0.5 - WHEEL_X) - 30) / 14, 0, 1) * (distance > 6)    # où les palettes battent l'eau
    gush = np.clip((canvas.xs + 0.5 - east + 26) / 26, 0, 1)                              # sous la vanne
    foam = water & (noise_2d(canvas, 2, 1, 147) + 0.25 * fbm(canvas, 6, 3, 148) > 1.05 - 0.45 * np.maximum(churn, gush))
    canvas.paint(foam, to_ramp(0.75 + 0.25 * (noise_2d(canvas, 1, 1, 149) > 0.5), RAMPS["fall"]))
    canvas.paint(water & (canvas.xs < west + 3), RAMPS["cave_dark"][2])              # l'eau entre sous la maison
    south_top = span & (canvas.ys + 0.5 >= foot - RACE_SOUTH - RACE_TOP) & (canvas.ys + 0.5 < foot - RACE_SOUTH + PLANK - RACE_TOP)
    south_face = span & (canvas.ys + 0.5 >= foot - RACE_SOUTH + PLANK - RACE_TOP) & (canvas.ys + 0.5 < foot - RACE_SOUTH + PLANK)
    canvas.paint(south_top, to_ramp(0.78 + 0.08 * (noise_2d(canvas, 8, 1, 150) - 0.5) - 0.2 * ((canvas.xs - west) % 31 < 1), RAMPS["oak"]),
                 normal=parts.UP, height=RACE_TOP)
    boards(canvas, south_face, foot - canvas.ys, 4, 0.5 - 0.1 * (canvas.xs - west) / (east - west), 151, height=face_height(canvas, site, RACE_SOUTH - PLANK))
    for stake_x in range(west + 12, east, 26):                                       # les piquets qui tiennent les planches
        canvas.paint(south_face & (np.abs(canvas.xs + 0.5 - stake_x) < 1.5), to_ramp(0.62 - 0.3 * (canvas.xs + 0.5 > stake_x), RAMPS["oak"]))
        dot(canvas, stake_x, int(foot - RACE_SOUTH + PLANK - RACE_TOP + 2), RAMPS["iron"][2])
    outline(canvas, north_top | north_face | south_top | south_face)


def sluice(canvas, site):
    """La vanne au bout du bief, vue par la tranche : ses deux poteaux, la vanne levée d'une main, la crémaillère et sa
    manivelle ; l'eau jaillit dessous."""
    foot, x = site.foot, RACE_EAST - 3
    posts = np.zeros(canvas.xs.shape, bool)
    for depth, tone in ((RACE_NORTH + PLANK // 2, 0.45), (RACE_SOUTH - PLANK // 2, 0.6)):
        posts |= timber(canvas, (x, foot - depth), (x, foot - depth - 26), 5, tone, 0, 26, seed=152)
    beam = timber(canvas, (x, foot - RACE_NORTH - PLANK // 2 - 26), (x, foot - RACE_SOUTH + PLANK // 2 - 26), 5, 0.75, 26, 26, seed=153)
    gate = box(canvas, x - 2, foot - RACE_NORTH - 20, x + 1, foot - RACE_SOUTH - 12)
    canvas.paint(gate, to_ramp(0.55 - 0.2 * (canvas.xs > x) - 0.15 * ((canvas.ys % 5) == 0), RAMPS["wood"]), normal=parts.FACADE_NORMAL, height=20)
    rack = box(canvas, x - 1, foot - RACE_SOUTH - 46, x, foot - RACE_SOUTH - 24)
    canvas.paint(rack, RAMPS["iron"][1])
    canvas.paint(rack & (canvas.ys % 3 == 0), RAMPS["iron"][2])
    crank = np.hypot(canvas.xs + 0.5 - x - 4, canvas.ys + 0.5 - (foot - RACE_SOUTH - 32)) <= 3
    canvas.paint(crank, to_ramp(0.6 - 0.1 * (canvas.xs - x), RAMPS["iron"]))
    canvas.paint(box(canvas, x + 4, foot - RACE_SOUTH - 32, x + 8, foot - RACE_SOUTH - 31), RAMPS["iron"][2])
    outline(canvas, posts | beam | gate | rack | crank)


def bearing(canvas, site):
    """Derrière la roue : le chevalet de chêne qui porte l'arbre, et l'arbre qui en part vers la roue."""
    foot = site.foot
    frame = np.zeros(canvas.xs.shape, bool)
    for side in (-1, 1):
        frame |= timber(canvas, (WHEEL_X + side * 16, foot - BEARING_DEPTH), (WHEEL_X + side * 8, foot - BEARING_DEPTH - BEARING_Z), 5,
                        0.55 if side < 0 else 0.38, 0, BEARING_Z, seed=154 + side)
    frame |= timber(canvas, (WHEEL_X - 13, foot - BEARING_DEPTH - BEARING_Z + 1), (WHEEL_X + 13, foot - BEARING_DEPTH - BEARING_Z + 1), 6, 0.6,
                    BEARING_Z, BEARING_Z, seed=156)
    shaft = box(canvas, WHEEL_X - 4, foot - BEARING_DEPTH - WHEEL_Z - 3, WHEEL_X + 3, WHEEL_Y)
    canvas.paint(shaft, to_ramp(0.62 - 0.45 * (canvas.xs + 0.5 - WHEEL_X) / 4, RAMPS["oak"]), normal=parts.FACADE_NORMAL, height=WHEEL_Z)
    canvas.paint(shaft & ((canvas.ys - WHEEL_Y) % 9 == 0), RAMPS["iron"][1])
    outline(canvas, frame | shaft)


def draw_water_mill(canvas):
    site, rng = WATER_SITE, np.random.default_rng(161)
    bearing(canvas, site)
    race(canvas, site, rng)
    sluice(canvas, site)
    house = Canvas(HOUSE_CELLS, HOUSE_DEPTH + RISE)
    draw_marsh_house(house, HOUSE)
    paste(canvas, house, 0, site.foot - (house.height_px - FOOT))                     # les deux pieds sur la même ligne
    sack(canvas, WHEEL_X - 30, site.foot - 4, 1)
    sack(canvas, WHEEL_X - 19, site.foot - 1, -1)
    wall_foot = site.foot - RACE_SOUTH + PLANK                                          # les herbes au pied du mur du bief
    for tuft_x, tuft_y, size in ((HOUSE_EAST + 8, wall_foot + 1, 9), (WHEEL_X + 4, wall_foot + 1, 8), (WHEEL_X + 30, wall_foot + 2, 10),
                                 (RACE_EAST - 6, wall_foot + 1, 9), (WHEEL_X + 46, site.foot - 4, 7), (HOUSE_EAST + 4, site.foot - 1, 7)):
        tuft(canvas, tuft_x, tuft_y, size, rng)
    for pebble_x, pebble_y, radius in ((WHEEL_X + 16, site.foot - 8, 2.5), (WHEEL_X + 20, site.foot - 6, 1.8), (WHEEL_X - 4, wall_foot + 6, 2.2)):
        pebble, major, minor = ellipse(canvas, pebble_x, pebble_y, radius * 1.3, radius)
        canvas.paint(pebble, to_ramp(0.7 - 0.3 * major - 0.3 * minor, RAMPS["sandstone"]), normal=parts.UP, height=2)
        outline(canvas, pebble)
    outline(canvas, canvas.rgba[..., 3] > 0)
    contact_shadow(canvas, ellipse(canvas, WHEEL_X, site.foot - 14, 60, 10)[0], alpha=60)


# --- La roue ----------------------------------------------------------------------------------------------------------

def slice_mask(canvas, offset):
    """Les coordonnées d'un point de l'écran dans le plan de la roue avancé de `offset` points vers le sud (plus bas à
    l'écran) : (dx, dy vers le haut, distance à l'axe, angle), et si ce point est hors de l'eau."""
    centre = canvas.width_px / 2
    dx, rise = canvas.xs + 0.5 - centre, centre + offset - (canvas.ys + 0.5)
    dry = (canvas.ys + 0.5 - centre) <= SUNK + offset
    return dx, rise, np.hypot(dx, rise), np.arctan2(rise, dx), dry


def bar(dx, rise, angle, inner, outer, half):
    """Une pièce droite qui part de l'axe dans la direction `angle` (radians, vers le haut et la droite), de `inner` à
    `outer` points, demi-épaisseur `half` : (son masque, sa distance signée à son milieu)."""
    along = dx * np.cos(angle) + rise * np.sin(angle)
    across = -dx * np.sin(angle) + rise * np.cos(angle)
    return (along >= inner) & (along <= outer) & (np.abs(across) <= half), across


def edge_light(offset, half, angle):
    """Le bord d'une pièce droite (bras, palette) qui regarde la lumière (en haut à gauche) s'éclaire, l'autre s'assombrit."""
    normal_x, normal_up = -np.sin(angle), np.cos(angle)
    return np.clip(offset / half, -1, 1) * (normal_x * -0.6 + normal_up * 0.8)


def draw_wheel(canvas, angle):
    """La roue à palettes, tournée de `angle` degrés : la jante et les bras du fond, les huit palettes (chacune éclairée
    selon la pente de sa planche, celles du bas mouillées), puis la jante et les bras de devant, le moyeu ; l'écume
    où les palettes frappent l'eau. Le mur avant du bief et l'eau cachent le bas."""
    oak, wood = RAMPS["oak"], RAMPS["wood"]
    centre = canvas.width_px / 2
    base = np.radians(angle % 45)  # huit palettes pareilles : 45 degrés redonnent exactement l'image 0, la boucle ne saute pas
    back = np.zeros(canvas.xs.shape, bool)
    for offset in np.arange(-WHEEL_HALF, -WHEEL_HALF + 3.01, 0.5):                     # la jante du fond et ses bras
        dx, rise, distance, _, dry = slice_mask(canvas, offset)
        back |= dry & (distance >= RIM_IN) & (distance <= RIM_OUT)
        for arm in range(8):
            back |= dry & bar(dx, rise, base + np.pi / 8 + arm * np.pi / 4, 5, RIM_IN, 1.6)[0]
    canvas.paint(back, to_ramp(np.full(canvas.xs.shape, 0.3), oak), normal=parts.FACADE_NORMAL, height=np.clip(WHEEL_Z + centre - canvas.ys, 0, RELIEF_TOP))
    outline(canvas, back)
    paddles = sorted(range(8), key=lambda index: np.sin(base + index * np.pi / 4))       # les plus basses d'abord (les plus loin)
    for index in paddles:
        paddle_angle = base + index * np.pi / 4
        facing = np.sign(np.cos(paddle_angle)) or 1.0
        normal = facing * np.array([-np.sin(paddle_angle), 0.0, np.cos(paddle_angle)])
        light = float(shade(normal[0], normal[1], normal[2])) if np.cos(paddle_angle) != 0 else 0.3
        board = np.zeros(canvas.xs.shape, bool)
        seam = np.zeros(canvas.xs.shape, bool)                                         # le joint des deux planches, au milieu
        for offset in np.arange(WHEEL_HALF, -WHEEL_HALF - 0.01, -0.5):
            dx, rise, _, _, dry = slice_mask(canvas, offset)
            plank = dry & bar(dx, rise, paddle_angle, RIM_IN - 4, WHEEL_TIP, 1.6)[0]
            if offset == 0:
                seam = plank & ~board
            board |= plank
        dx, rise, _, _, dry = slice_mask(canvas, WHEEL_HALF)
        end, _ = bar(dx, rise, paddle_angle, RIM_IN - 4, WHEEL_TIP, 1.6)
        end &= dry
        wet = 0.15 * (np.sin(paddle_angle) < -0.3)
        canvas.paint(board, to_ramp(np.full(canvas.xs.shape, 0.22 + 0.7 * light - wet), wood), normal=normal, height=np.clip(WHEEL_Z + centre - canvas.ys, 0, RELIEF_TOP))
        canvas.paint(end, to_ramp(np.full(canvas.xs.shape, 0.42 - wet), wood))
        canvas.paint(seam & ~end, to_ramp(np.full(canvas.xs.shape, 0.1 + 0.5 * light - wet), wood))
        outline(canvas, board)
    front = np.zeros(canvas.xs.shape, bool)
    for offset in np.arange(WHEEL_HALF - 3, WHEEL_HALF + 0.01, 0.5):                   # l'épaisseur de la jante de devant
        dx, rise, distance, _, dry = slice_mask(canvas, offset)
        front |= dry & (distance >= RIM_IN) & (distance <= RIM_OUT)
    canvas.paint(front, to_ramp(np.full(canvas.xs.shape, 0.3), oak))
    dx, rise, distance, direction, dry = slice_mask(canvas, WHEEL_HALF)
    face = dry & (distance >= RIM_IN) & (distance <= RIM_OUT)
    bevel = np.where(distance > RIM_OUT - 1.3, 1, np.where(distance < RIM_IN + 1.3, -1, 0)) * (np.cos(direction) * -0.6 + np.sin(direction) * 0.8)
    joint = np.abs(np.sin((direction - base) * 4 - 0.4)) < 0.06
    canvas.paint(face, to_ramp(0.5 + 0.3 * bevel - 0.3 * joint, oak), normal=parts.FACADE_NORMAL, height=np.clip(WHEEL_Z + centre - canvas.ys, 0, RELIEF_TOP))
    for arm in range(8):                                                             # les clous de fer de la jante
        bolt = base + np.pi / 8 + arm * np.pi / 4
        dot(canvas, int(np.floor(centre + (RIM_IN + 2.5) * np.cos(bolt))), int(np.floor(centre + WHEEL_HALF - (RIM_IN + 2.5) * np.sin(bolt))), RAMPS["iron"][2])
    front |= face
    arms = np.zeros(canvas.xs.shape, bool)
    for arm in range(8):
        arm_angle = base + np.pi / 8 + arm * np.pi / 4
        for offset in (WHEEL_HALF - 2, WHEEL_HALF - 1):
            dx, rise, _, _, dry = slice_mask(canvas, offset)
            mask, across = bar(dx, rise, arm_angle, 5, RIM_IN + 1, 1.7)
            arm_mask = mask & dry
            canvas.paint(arm_mask, to_ramp(0.5 + 0.32 * edge_light(across, 1.7, arm_angle) - 0.1 * (offset < WHEEL_HALF - 1), oak), normal=parts.FACADE_NORMAL,
                         height=np.clip(WHEEL_Z + centre - canvas.ys, 0, RELIEF_TOP))
            arms |= arm_mask
    outline(canvas, front | arms)
    hub = np.zeros(canvas.xs.shape, bool)
    for offset in np.arange(-WHEEL_HALF, WHEEL_HALF + 1.01, 0.5):
        _, _, distance, _, _ = slice_mask(canvas, offset)
        hub |= distance <= 7
    canvas.paint(hub, to_ramp(np.full(canvas.xs.shape, 0.35), oak))
    _, _, distance, direction, _ = slice_mask(canvas, WHEEL_HALF + 1)
    cap = distance <= 7
    canvas.paint(cap, to_ramp(0.55 + 0.3 * np.where(distance > 5.5, np.cos(direction) * -0.6 + np.sin(direction) * 0.8, 0), RAMPS["iron"]),
                 normal=parts.FACADE_NORMAL, height=WHEEL_Z)
    for arm in range(4):
        bolt = base + arm * np.pi / 2
        dot(canvas, int(np.floor(centre + 4 * np.cos(bolt))), int(np.floor(centre + WHEEL_HALF + 1 - 4 * np.sin(bolt))), RAMPS["slate"][5])
    outline(canvas, hub | cap)
    for index in range(8):                                                           # l'écume et les gouttes, palette par palette
        paddle_angle = base + index * np.pi / 4
        if np.sin(paddle_angle) > -0.45:
            continue
        tip_x = centre + (WHEEL_TIP - 8) * np.cos(paddle_angle)
        surface = centre + SUNK + 2
        blob = (((canvas.xs + 0.5 - tip_x) / 5.5) ** 2 + ((canvas.ys + 0.5 - surface) / 3) ** 2 <= 1) & (canvas.ys + 0.5 <= centre + WALL_CUT)
        crest = (((canvas.xs + 0.5 - tip_x) / 3.5) ** 2 + ((canvas.ys + 0.5 - surface + 2) / 2) ** 2 <= 1)
        canvas.paint(blob, to_ramp(0.62 + 0.15 * ((canvas.xs + canvas.ys) % 2 == 0), RAMPS["fall"]))
        canvas.paint(crest & blob, RAMPS["fall"][5])
        outline(canvas, blob)
        if np.cos(paddle_angle) < -0.2:                                              # la palette qui remonte s'égoutte
            for drop in range(3):
                drop_x = int(np.floor(tip_x - 3 + 3 * drop))
                drop_y = int(np.floor(surface - 6 - 5 * drop + 3 * (drop == 1)))
                dot(canvas, drop_x, drop_y, RAMPS["fall"][4 + drop % 2])
    hidden = canvas.ys + 0.5 > centre + WALL_CUT                                     # derrière le mur avant du bief
    canvas.rgba[hidden] = 0
    canvas.relief[hidden] = False
    canvas.height[hidden] = 0


def wheel_pieces():
    def painter(index):
        return lambda canvas: draw_wheel(canvas, index * WHEEL_STEP)
    return [Piece(f"{WATER}_turn{index}", WHEEL_CELLS, WHEEL_CELLS, WHEEL_CELLS / 2, WHEEL_CELLS / 2, False, painter(index)) for index in range(WHEEL_FRAMES)]


WATER_TURNS = turns_of(WATER_SITE, WHEEL_X, WHEEL_Y, WHEEL_FRAMES, WHEEL_CADENCE)

PIECES = [Piece(WATER, *WATER_CELLS, WATER_SITE.anchor_x, WATER_SITE.anchor_y, False, draw_water_mill, turns=WATER_TURNS)] + wheel_pieces()
