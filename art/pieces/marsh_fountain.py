"""La grande fontaine de la place du marais (lot 3, tâche 15) : deux pièces.

- `marsh_fountain_rim` : un tapis de 15 × 15 cases posé à plat sur le bassin (src/rendu/pose.js, les tapis passent
  sur l'eau et les sols). La margelle de pierre blanche, haute de WALL points, couvre le bord en escalier de l'eau du
  bassin (le disque de cases de art/maps/terrain.py) ; dedans, le tapis est vide et l'eau du jeu (`marsh_spring`,
  animée par FS_EAU) se voit. Autour, la rosace de pavés : un caniveau de pavés sombres et mouillés, une étoile à huit
  branches de pavés entiers entre des secteurs chauds et froids, une bordure de pierre bleue.
- `marsh_fountain_vasque` : la vasque debout au centre du bassin (un décor de la case du centre, qui reste de l'eau) :
  socle octogonal, fût cannelé, grande coupe d'où l'eau déborde en rideau, petite coupe, pomme d'où part le jet.
  Les gouttes, le jet et les rides qui bougent sont des particules (src/app/ambiance.js, le décor déclare `jaillit`).

Vue du jeu : le sol n'est pas raccourci (un cercle au sol reste un cercle) ; ce qui se dresse monte à l'écran de sa
hauteur. Les disques en l'air de la vasque sont aplatis (SQUASH), comme le chapeau de la pompe (market.py).
Dessin original ; Sea of Stars ne sert que de référence de finition (couleurs franches, lumière d'eau sur la pierre).
"""
import numpy as np
from kit.canvas import fbm, grow, noise_2d, outline, shade, to_ramp
from kit.charter import CELL, LIGHT, RAMPS
from kit.finish import finish
from pieces import Piece

RIM_CELLS = 15                   # le tapis : 15 × 15 cases, centré sur le centre du bassin
R_IN, R_OUT = 4.15, 5.35         # la margelle au sol, en cases depuis le centre : elle couvre le bord en escalier de
#                                  l'eau (entre 4,3 et 5,15 cases pour le disque de rayon 4, terrain.py)
WALL = 11                        # la hauteur de la margelle, en points
GUTTER, ROSE, KERB = 5.85, 7.2, 7.45  # le caniveau, la rosace, la bordure : leurs bords extérieurs, en cases
ROSE_ROWS = 3                    # les rangs de pavés de la rosace : une branche de l'étoile y passe de 3 pavés à 1
VOUSSOIRS = 20                   # les pierres de la margelle
STAR_RAYS = 8                    # les branches de l'étoile de la rosace
RAY_WIDTH = 0.75                 # la demi-largeur d'une branche à son pied, en cases (elle s'affine vers sa pointe)
SHADOW_REACH = 0.6               # l'ombre de la margelle sur l'eau, en cases, à l'opposé de la lumière

FOOT = 96                        # la vasque : le niveau de l'eau au pied du socle, en points depuis le haut
SQUASH = 0.55                    # le rapport hauteur / largeur d'un disque en l'air
LIP_Z, LIP_R, LIP_DEPTH = 50, 41, 22   # la grande coupe : la hauteur de sa lèvre, son rayon, sa profondeur (points)
TOP_Z, TOP_R = 66, 17            # la petite coupe
JET_Z = TOP_Z + 13               # la bouche du jet, au sommet de la pomme
STREAM_R = TOP_R * 0.82          # les deux filets qui tombent de la petite coupe, à cette distance de l'axe
JET_RISE = 0.45                  # la hauteur du jet au-dessus de sa bouche, en cases
# Le jet de la vasque (D21), en cases : l'eau du jeu le fait jaillir de ces points (src/app/ambiance.js, par l'index).
SPOUT = {"levre": LIP_R / CELL, "haut": LIP_Z / CELL, "jet": JET_Z / CELL, "coupe": (TOP_Z - 1) / CELL,
         "filets": STREAM_R / CELL, "ecrase": SQUASH, "montee": JET_RISE}


# ---------------------------------------------------------------- outils

def veil(canvas, mask, colours, alpha, normal=(0.0, 1.0, 0.0), height=None):
    """Une eau qui laisse voir à travers : mêlée à ce qui est peint dessous, ou posée à demi transparente sur le vide."""
    colours = np.asarray(colours, float)
    colours = np.broadcast_to(colours, canvas.rgb.shape) if colours.ndim == 1 else colours
    alpha = np.broadcast_to(np.asarray(alpha, float), mask.shape)
    painted = canvas.rgba[..., 3] > 0
    under = mask & painted
    canvas.rgba[under, :3] = np.round(canvas.rgba[under, :3] * (1 - alpha[under, None]) + colours[under] * alpha[under, None])
    bare = mask & ~painted
    canvas.rgba[bare, :3] = np.round(colours[bare])
    canvas.rgba[bare, 3] = np.round(alpha[bare] * 255)
    canvas.normal[mask] = normal
    canvas.relief[mask] = True
    if height is not None:
        canvas.height[mask] = height[mask] if np.ndim(height) else height


def bevel(stone_id, joint):
    """Le biseau d'un pavé : son bord nord-ouest prend la lumière, son bord sud-est est dans l'ombre."""
    lit = (stone_id != np.roll(stone_id, (1, 1), axis=(0, 1))) & ~joint
    dark = (stone_id != np.roll(stone_id, (-1, -1), axis=(0, 1))) & ~joint
    return lit, dark


def polar(canvas, centre_x, centre_y):
    dx, dy = canvas.xs + 0.5 - centre_x, canvas.ys + 0.5 - centre_y
    return dx, dy, np.hypot(dx, dy) / CELL, np.mod(np.arctan2(dy, dx), 2 * np.pi)


def ring_stones(radius, angle, inner, outer, rows, stone_length, stagger, seed):
    """Les pavés d'un anneau posés en rangs concentriques : pour chaque point, le numéro de son pavé, l'angle du
    milieu de son pavé et le joint (un point de mortier). Les numéros commencent à `seed` (un anneau à part)."""
    band = (radius >= inner) & (radius < outer)
    depth = (radius - inner) / (outer - inner) * rows
    row = np.clip(np.floor(depth), 0, rows - 1)
    row_middle = inner + (row + 0.5) / rows * (outer - inner)
    count = np.maximum(np.round(2 * np.pi * row_middle / stone_length), 6)
    turn = angle / (2 * np.pi) * count + stagger * (row % 2)
    index = np.floor(turn)
    joint_across = np.abs(depth - np.round(depth)) * (outer - inner) / rows * CELL < 0.6
    joint_along = np.abs(turn - np.round(turn)) * 2 * np.pi * radius / count * CELL < 0.6
    joint = band & (joint_across & (depth > 0.5) & (depth < rows - 0.5) | joint_along)
    stone_id = np.where(band, seed + row * 1000 + np.mod(index, count), -1).astype(int)
    middle = (index + 0.5 - stagger * (row % 2)) / count * 2 * np.pi
    return band, stone_id, np.mod(middle, 2 * np.pi), joint


def stone_tones(stone_id, seed, spread):
    """Un ton par pavé, tiré de son numéro : deux pavés voisins ne se ressemblent pas tout à fait."""
    rng = np.random.default_rng(seed)
    table = rng.uniform(-spread, spread, stone_id.max() + 2)
    return table[np.maximum(stone_id, 0)]


# ---------------------------------------------------------------- la margelle et la rosace

def draw_rim(canvas):
    stone, warm, cool, slate = RAMPS["chalk_warm"], RAMPS["earth_red"], RAMPS["chalk_cool"], RAMPS["slate"]
    centre = RIM_CELLS * CELL / 2
    dx, dy, radius, angle = polar(canvas, centre, centre)
    texture = fbm(canvas, 18, 18, 901)
    # Le caniveau : un rang de petits pavés sombres, mouillés par les éclaboussures, où pousse un peu de mousse.
    band, stone_id, _, joint = ring_stones(radius, angle, R_OUT - 0.1, GUTTER, 1, 0.34, 0.0, 1)
    tones = stone_tones(stone_id, 902, 0.12)
    lit, dark = bevel(stone_id, joint)
    value = 0.5 + tones + 0.15 * (texture - 0.5) + 0.22 * lit - 0.2 * dark
    canvas.paint(band, to_ramp(value, slate), normal=(0.0, 0.0, 1.0), height=0)
    canvas.paint(band & joint, slate[0])
    wet_glint = band & lit & (noise_2d(canvas, 9, 9, 903) > 0.62)
    canvas.paint(wet_glint, RAMPS["fall"][4])                                   # le ciel dans l'eau des joints
    moss = band & joint & (noise_2d(canvas, 7, 7, 904) > 0.66)
    canvas.paint(moss, to_ramp(0.5 + 0.4 * texture, RAMPS["verdigris"]))
    # La rosace : ROSE_ROWS rangs de pavés ; ceux dont le milieu tombe dans une branche de l'étoile sont blancs (les
    # quatre branches cardinales) ou rose de terre cuite (les diagonales), les autres du gris bleuté de la place, un
    # secteur sur deux plus chaud.
    band, stone_id, middle, joint = ring_stones(radius, angle, GUTTER, ROSE, ROSE_ROWS, 0.43, 0.5, 10000)
    row = np.clip(np.floor((radius - GUTTER) / (ROSE - GUTTER) * ROSE_ROWS), 0, ROSE_ROWS - 1)
    stone_radius = GUTTER + (row + 0.5) / ROSE_ROWS * (ROSE - GUTTER)
    sector = np.floor(np.mod(middle + np.pi / STAR_RAYS, 2 * np.pi) / (2 * np.pi / STAR_RAYS)).astype(int)
    off_axis = np.abs(np.mod(middle + np.pi / STAR_RAYS, 2 * np.pi / STAR_RAYS) - np.pi / STAR_RAYS) * stone_radius
    reach = RAY_WIDTH * (ROSE - stone_radius) / (ROSE - GUTTER) + 0.1
    ray = band & (off_axis < reach)
    cardinal = ray & (sector % 2 == 0)
    tones = stone_tones(stone_id, 905, 0.09)
    lit, dark = bevel(stone_id, joint)
    shape = 0.16 * (texture - 0.5) + 0.2 * lit - 0.22 * dark
    between = np.floor(np.mod(middle, 2 * np.pi) / (2 * np.pi / STAR_RAYS)).astype(int) % 2 == 0
    canvas.paint(band & ~ray & between, to_ramp(0.5 + tones + shape, RAMPS["cobble"]), normal=(0.0, 0.0, 1.0), height=0)
    canvas.paint(band & ~ray & ~between, to_ramp(0.48 + tones + shape, cool), normal=(0.0, 0.0, 1.0), height=0)
    canvas.paint(cardinal, to_ramp(0.78 + tones + shape, stone), normal=(0.0, 0.0, 1.0), height=0)
    canvas.paint(ray & ~cardinal, to_ramp(0.6 + tones + shape, warm), normal=(0.0, 0.0, 1.0), height=0)
    canvas.paint(band & joint, RAMPS["cobble"][1])
    weeds = band & joint & (noise_2d(canvas, 11, 11, 906) > 0.7) & (radius > ROSE - 0.3)
    canvas.paint(weeds, to_ramp(0.45 + 0.5 * texture, RAMPS["meadow"]))
    # La bordure : de longues pierres bleues courbes, biseautées, qui ferment la rosace sur le pavé de la place.
    band, stone_id, _, joint = ring_stones(radius, angle, ROSE, KERB, 1, 1.8, 0.0, 20000)
    tones = stone_tones(stone_id, 907, 0.06)
    outward = np.clip((radius - (ROSE + KERB) / 2) / ((KERB - ROSE) / 2), -1, 1)
    unit_x, unit_y = dx / np.maximum(radius * CELL, 1e-3), dy / np.maximum(radius * CELL, 1e-3)
    kerb_light = shade(unit_x * outward * 0.7, unit_y * outward * 0.7, 1.0)
    canvas.paint(band, to_ramp(0.1 + 0.62 * kerb_light + tones + 0.1 * (texture - 0.5), slate), normal=(0.0, 0.0, 1.0), height=0)
    canvas.paint(band & joint, slate[0])
    # La margelle, haute de WALL points : son dessus (l'anneau relevé de WALL), sa face avant au sud, et au nord sa face
    # intérieure qui descend jusqu'à l'eau.
    _, raised_dy, raised_radius, raised_angle = polar(canvas, centre, centre - WALL)
    top = (raised_radius >= R_IN) & (raised_radius < R_OUT)
    front = (radius < R_OUT) & (raised_radius >= R_OUT) & (raised_dy > 0)
    inner = (raised_radius < R_IN) & (radius >= R_IN) & (dy < 0)
    water = (raised_radius < R_IN) & (radius < R_IN)
    block = np.floor(raised_angle / (2 * np.pi) * VOUSSOIRS + 0.5).astype(int) % VOUSSOIRS
    block_joint = np.abs(np.mod(raised_angle / (2 * np.pi) * VOUSSOIRS + 0.5, 1) - 0.5) * 2 * np.pi * raised_radius * CELL / VOUSSOIRS < 0.7
    tones = stone_tones(block, 908, 0.07)
    radial_x, radial_y = canvas.xs + 0.5 - centre, raised_dy
    length = np.maximum(np.hypot(radial_x, radial_y), 1e-3)
    tilt_out = -np.clip(((R_IN + 0.2) - raised_radius) / 0.2, 0, 1)                          # l'arrondi du bord intérieur
    top_light = shade(radial_x / length * tilt_out, radial_y / length * tilt_out, 1.0)
    canvas.paint(top, to_ramp(0.2 + 0.75 * top_light + tones + 0.12 * (texture - 0.5), stone), normal=(0.0, 0.0, 1.0), height=WALL)
    canvas.paint(top & block_joint, stone[1])
    canvas.paint(top & (raised_radius >= R_OUT - 0.06) & (radial_y < 0), stone[6])          # l'arête au soleil
    lichen = top & ~block_joint & (noise_2d(canvas, 60, 60, 909) > 0.86) & (noise_2d(canvas, 6, 6, 911) > 0.6)
    canvas.paint(lichen, to_ramp(0.55 + 0.4 * texture, RAMPS["algae"]))
    front_light = shade(unit_x, unit_y, 0.15)
    rise = np.clip(np.sqrt(np.maximum((R_OUT * CELL) ** 2 - dx ** 2, 0)) - dy, 0, WALL)   # la hauteur au-dessus du sol
    front_block = np.floor(angle / (2 * np.pi) * VOUSSOIRS + 0.5).astype(int) % VOUSSOIRS
    canvas.paint(front, to_ramp(0.24 + 0.4 * front_light + stone_tones(front_block, 908, 0.07) + 0.1 * (texture - 0.5), stone),
                 normal=(0.0, 1.0, 0.0), height=rise)
    front_joint = front & (np.abs(np.mod(angle / (2 * np.pi) * VOUSSOIRS + 0.5, 1) - 0.5) * 2 * np.pi * R_OUT * CELL / VOUSSOIRS < 0.7)
    canvas.paint(front_joint, stone[0])
    canvas.paint(front & (rise > WALL - 2), stone[1])                                         # l'ombre sous le rebord
    foot_band = front & (rise < 3)
    canvas.paint(foot_band, to_ramp(0.25 + 0.3 * texture, RAMPS["verdigris"]))                # le pied mouillé, verdi
    inner_light = shade(-radial_x / length, -radial_y / length, 0.1)
    waterline = inner & (np.hypot(dx, dy) / CELL < R_IN + 0.11)
    canvas.paint(inner, to_ramp(0.3 + 0.4 * inner_light + 0.1 * (texture - 0.5), cool), normal=(0.0, 1.0, 0.0), height=WALL // 2)
    caustic = inner & ~waterline & (np.abs(np.sin(angle * 46 + 7 * fbm(canvas, 10, 10, 910))) < 0.12)
    canvas.paint(caustic, RAMPS["fall"][4])                                               # la lumière de l'eau sur la pierre
    canvas.paint(waterline, to_ramp(0.3 + 0.5 * texture, RAMPS["algae"]))
    # L'ombre de la margelle sur l'eau, du côté de la lumière, et le liseré sombre au pied de la pierre ; dehors, son
    # ombre sur le caniveau et la rosace, à l'opposé de la lumière.
    toward_light = np.array([LIGHT[0], LIGHT[1]]) / np.hypot(LIGHT[0], LIGHT[1]) * SHADOW_REACH * CELL
    lit_from = np.hypot(dx + toward_light[0], dy + toward_light[1]) / CELL
    cast = ~(top | front | inner | water) & (radius >= R_OUT) & (lit_from < R_OUT) & (canvas.rgba[..., 3] > 0)
    veil(canvas, cast, RAMPS["slate"][0], 0.35, normal=(0.0, 0.0, 1.0))
    shaded = water & (np.hypot(dx + toward_light[0], dy + toward_light[1]) / CELL >= R_IN)
    veil(canvas, shaded, RAMPS["sea"][1], 0.3, normal=(0.0, 0.0, 1.0))
    edge = water & ~shaded & (grow(~water & (top | inner | front), 1))
    veil(canvas, edge, RAMPS["sea"][0], 0.45, normal=(0.0, 0.0, 1.0))


# ---------------------------------------------------------------- la vasque

def disc(canvas, centre_y, radius):
    """Un disque en l'air, aplati : son masque, et la position de chaque point sur lui (-1 à 1 en travers)."""
    across = (canvas.xs + 0.5 - CELL * 1.5) / radius
    down = (canvas.ys + 0.5 - centre_y) / (radius * SQUASH)
    return across ** 2 + down ** 2 < 1, across, down


def bowl(canvas, lip_z, lip_r, depth, waist):
    """Le dessous d'une coupe : la réunion des disques de sa paroi, du rayon de la lèvre à celui de la taille ; la
    paroi est ronde (un quart de cercle), le ventre de la coupe dépasse sous sa lèvre."""
    body = np.zeros(canvas.rgba.shape[:2], bool)
    for step in range(depth + 1):
        z = lip_z - step
        radius = waist + (lip_r - waist) * np.sqrt(1 - (step / depth) ** 2)
        body |= disc(canvas, FOOT - z, radius)[0]
    return body


def cylinder_light(canvas, radius, facets=0):
    across = np.clip((canvas.xs + 0.5 - CELL * 1.5) / radius, -1, 1)
    if facets:
        across = np.sin(np.round(np.arcsin(across) / (np.pi / facets)) * (np.pi / facets))
    return shade(across, np.sqrt(1 - across ** 2), 0.25), across


def draw_vasque(canvas):
    stone, water_ramp, axis = RAMPS["chalk_warm"], RAMPS["fall"], CELL * 1.5
    texture = fbm(canvas, 6, 8, 920)
    xs, ys = canvas.xs + 0.5 - axis, canvas.ys + 0.5

    rise = np.clip(FOOT - canvas.ys, 0, 255)            # la hauteur au-dessus de l'eau d'un point qui se dresse

    # Le socle octogonal, qui sort de l'eau.
    light, across = cylinder_light(canvas, 14, facets=4)
    plinth = (np.abs(xs) <= 14) & (ys >= FOOT - 9) & (ys <= FOOT) | disc(canvas, FOOT, 14)[0] & (ys >= FOOT)
    canvas.paint(plinth, to_ramp(0.15 + 0.6 * light + 0.1 * (texture - 0.5), stone), normal=(0.0, 1.0, 0.0), height=rise)
    canvas.paint(disc(canvas, FOOT - 9, 14)[0], to_ramp(0.62 + 0.12 * (texture - 0.5), stone), normal=(0.0, 0.0, 1.0), height=9)
    # Le fût cannelé, sa base et sa bague.
    light, across = cylinder_light(canvas, 6)
    shaft = (np.abs(xs) <= 6) & (ys >= FOOT - LIP_Z + LIP_DEPTH - 2) & (ys <= FOOT - 9)
    canvas.paint(shaft, to_ramp(0.18 + 0.62 * light, stone), normal=(0.0, 1.0, 0.0), height=rise)
    canvas.paint(shaft & (np.mod(canvas.xs, 3) == 0) & (np.abs(across) < 0.8), stone[1])
    for ring_y, half in ((FOOT - 12, 8), (FOOT - 27, 7)):
        ring = (np.abs(xs) <= half) & (np.abs(ys - ring_y) <= 1.5)
        canvas.paint(ring, to_ramp(0.3 + 0.62 * cylinder_light(canvas, half)[0], stone), normal=(0.0, 1.0, 0.0), height=rise)
    # La grande coupe : son dessous dans l'ombre, éclairé d'en bas par l'eau ; sa lèvre ; son eau.
    under = bowl(canvas, LIP_Z, LIP_R, LIP_DEPTH, 7)
    light, across = cylinder_light(canvas, LIP_R)
    bounce = np.clip((ys - (FOOT - LIP_Z + LIP_DEPTH)) / 8, 0, 1)
    canvas.paint(under, to_ramp(0.12 + 0.42 * light + 0.08 * (texture - 0.5), stone), normal=(0.0, 1.0, 0.0), height=rise)
    canvas.paint(under & (bounce > 0.5) & (noise_2d(canvas, 8, 3, 921) > 0.45), water_ramp[2])   # le reflet de l'eau
    lip, lip_across, lip_down = disc(canvas, FOOT - LIP_Z, LIP_R)
    inside = disc(canvas, FOOT - LIP_Z + 1, LIP_R - 5)[0]
    lip_band = lip & ~inside
    tilt = np.where(lip_down > 0, 0.5, -0.4)
    canvas.paint(lip_band, to_ramp(0.3 + 0.65 * shade(lip_across * tilt, lip_down * tilt, 1.0) + 0.08 * (texture - 0.5), stone),
                 normal=(0.0, 0.0, 1.0), height=LIP_Z)
    canvas.paint(lip_band & (lip_down < -0.55) & (np.abs(lip_across) < 0.7), stone[6])
    lip_front = ~lip & disc(canvas, FOOT - LIP_Z + 4, LIP_R)[0] & (ys > FOOT - LIP_Z)
    canvas.paint(lip_front, to_ramp(0.15 + 0.5 * light, stone), normal=(0.0, 1.0, 0.0), height=LIP_Z - 2)
    canvas.paint(lip_front & (np.abs(np.mod(xs, 9)) < 1), stone[1])                       # les godrons sous la lèvre
    _, in_across, in_down = disc(canvas, FOOT - LIP_Z + 1, LIP_R - 5)
    ring = np.hypot(in_across, in_down)
    ripples = np.abs(np.mod(ring * 5 + 0.3 * texture, 1) - 0.5) < 0.12
    upper_shadow = np.hypot((xs - 7) / (TOP_R + 2), (ys - (FOOT - LIP_Z + 5)) / ((TOP_R + 2) * SQUASH)) < 1
    canvas.paint(inside, to_ramp(0.32 - 0.3 * in_down + 0.2 * ripples - 0.18 * upper_shadow + 0.1 * (texture - 0.5), water_ramp),
                 normal=(0.0, 0.0, 1.0), height=LIP_Z - 2)
    # La tige, la petite coupe, son eau, la pomme d'où part le jet.
    light, across = cylinder_light(canvas, 4)
    stem = (np.abs(xs) <= 4) & (ys >= FOOT - TOP_Z + 4) & (ys <= FOOT - LIP_Z + 1)
    canvas.paint(stem, to_ramp(0.2 + 0.62 * light, stone), normal=(0.0, 1.0, 0.0), height=rise)
    small_under = bowl(canvas, TOP_Z, TOP_R, 8, 4)
    canvas.paint(small_under, to_ramp(0.15 + 0.45 * cylinder_light(canvas, TOP_R)[0], stone), normal=(0.0, 1.0, 0.0), height=rise)
    small_lip, small_across, small_down = disc(canvas, FOOT - TOP_Z, TOP_R)
    small_inside = disc(canvas, FOOT - TOP_Z + 0.5, TOP_R - 3.5)[0]
    canvas.paint(small_lip & ~small_inside, to_ramp(0.35 + 0.6 * shade(small_across * 0.4, small_down * 0.4, 1.0), stone),
                 normal=(0.0, 0.0, 1.0), height=TOP_Z)
    canvas.paint(small_inside, to_ramp(0.5 - 0.3 * small_down + 0.1 * (texture - 0.5), water_ramp), normal=(0.0, 0.0, 1.0), height=TOP_Z - 1)
    knob_y = FOOT - TOP_Z - 7
    knob = np.hypot(xs, ys - knob_y) < 5.5
    canvas.paint(knob, to_ramp(0.2 + 0.75 * shade(xs / 5.5, (ys - knob_y) / 5.5, 0.6), stone), normal=(0.0, 0.0, 1.0), height=TOP_Z + 7)
    canvas.paint(knob & (np.abs(np.mod(xs + ys, 4) - 2) < 0.6), stone[2])                 # les écailles de la pomme
    canvas.paint((np.abs(xs) < 1.5) & (np.abs(ys - (FOOT - JET_Z)) < 1.5), stone[1])        # la bouche du jet
    finish(canvas, FOOT)
    outline(canvas, canvas.rgba[..., 3] > 0)
    # L'eau qui déborde : les filets de la petite coupe, le rideau de la grande, l'écume à son pied.
    for side in (-1, 1):
        stream_x = side * STREAM_R
        stream = (np.abs(xs - stream_x) < 1.2) & (ys > FOOT - TOP_Z + 4) & (ys < FOOT - LIP_Z + 6)
        veil(canvas, stream, water_ramp[4], 0.75, height=rise)
        veil(canvas, stream & (np.abs(xs - stream_x + 0.5) < 0.6), water_ramp[5], 0.9, height=rise)
    front_arc = np.sqrt(np.clip(1 - (xs / LIP_R) ** 2, 0, 1)) * LIP_R * SQUASH
    curtain_top, curtain_bottom = FOOT - LIP_Z + front_arc + 3, FOOT + front_arc
    curtain = (np.abs(xs) < LIP_R - 1) & (ys >= curtain_top) & (ys <= curtain_bottom)
    streaks = noise_2d(canvas, 3, 128, 922) * 0.75 + noise_2d(canvas, 8, 64, 923) * 0.25
    fall = np.clip((ys - curtain_top) / np.maximum(curtain_bottom - curtain_top, 1), 0, 1)   # 0 à la lèvre, 1 en bas
    broken = noise_2d(canvas, 3, 7, 926) > 0.35 + 0.5 * (1 - fall)                          # le bas se défait en gouttes
    alpha = np.clip(0.1 + 0.75 * np.clip((streaks - 0.42) / 0.2, 0, 1) - 0.5 * broken, 0.06, 0.85)
    veil(canvas, curtain, to_ramp(0.45 + 0.55 * streaks, water_ramp), alpha, height=rise)
    roll = (np.abs(xs) < LIP_R - 1) & (ys >= curtain_top - 1) & (ys < curtain_top + 2)
    veil(canvas, roll, water_ramp[5], 0.9, height=rise)                             # l'eau qui passe la lèvre
    foam = (np.abs(xs) < LIP_R + 1) & (np.abs(ys - curtain_bottom) < 2 + 2 * noise_2d(canvas, 20, 4, 924)) & (ys > FOOT - 4)
    veil(canvas, foam, to_ramp(0.75 + 0.25 * noise_2d(canvas, 16, 4, 925), water_ramp), 0.92, height=rise)


PIECES = [
    Piece("marsh_fountain_rim", RIM_CELLS, RIM_CELLS, 0, 0, False, draw_rim),
    Piece("marsh_fountain_vasque", 3, 4, 1.5, FOOT / CELL, False, draw_vasque, spout=SPOUT),
]
