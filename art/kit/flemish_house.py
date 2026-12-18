"""Le générateur de maisons flamandes de la Côte d'Opale (D12 ; recherche §4.1, §4.2). Une maison est un jeu de
réglages (HouseSpec) : les grandes formes suivent des règles fixes, les petits détails sortent d'une graine.
Les modules viennent de la maison test du lot 0 (pièces de façade dans house_parts.py).

Vue en trois quarts (charte) : façade sud de face, toit vu d'en haut, image plus haute que l'emprise de RISE
cases. Deux façons de tourner la maison vers la rue :
- « stepped_gable » : pignon à gradins sur la rue, faîte nord-sud ; le pan ouest est éclairé, le pan est à l'ombre ;
- « eaves » : gouttière sur la rue, faîte est-ouest ; on voit le grand pan sud, et une bande du pan nord.
Chaque point porte sa normale et sa hauteur au-dessus du sol (D11) : axes x est, y sud, z ciel (charter.py).
"""
from typing import NamedTuple
import numpy as np
from kit import house_parts as parts
from kit.canvas import darken, fbm, grow, noise_2d, outline, shift, to_ramp
from kit.charter import CELL, RAMPS

RISE = 2                    # cases de toit au-dessus de l'emprise (charte : « de la place pour le toit d'en face »)
GABLE_SLOPE = 0.6           # hauteur du pignon / demi-largeur de la façade
STEPS = 5                   # gradins de chaque côté du pignon
WINDOW_PITCH = 46           # écart, en points, entre deux travées de fenêtres
GROUND_FLOOR = 62           # hauteur du rez-de-chaussée sous le cordon, en points


class HouseSpec(NamedTuple):
    width: int                         # emprise au sol, en cases (celle de la carte)
    depth: int
    door_col: int                      # colonne de la porte dans l'emprise (celle de la carte)
    front: str = "stepped_gable"       # ou "eaves"
    roof: str = "roof_tile"            # rampe du toit : roof_tile, slate, glazed
    wall: str = "brick"                # brick, ou un badigeon : whitewash, wash_ochre (la rampe du badigeon)
    shutters: str = "shutter_blue"     # rampe des volets
    door: str = "shutter_green"        # rampe de la porte (et de la devanture)
    flowers: str = "geranium"          # rampe des fleurs des jardinières
    shopfront: bool = False            # une devanture à gauche de la porte
    lantern: bool = False              # une lanterne à droite de la porte (la fiche du moteur porte sa lampe)
    carriage_door: bool = False        # une porte charretière à la place de la porte (l'atelier)
    sign: str = ""                     # « flag » : drapeau et plaque MAIRIE ; sinon un motif d'enseigne (house_parts.SIGN_ICONS)
    seed: int = 1


def image_cells(spec):
    return spec.width, spec.depth + RISE


def lantern_cells(spec):
    """La lanterne de la porte, en cases depuis le bord ouest de l'image et depuis le pied (négatif : au-dessus) ;
    None sans lanterne. C'est la place où parts.door la peint."""
    if not spec.lantern:
        return None
    lantern_x, lantern_y = parts.lantern_centre(spec.door_col * CELL + CELL // 2, 0)
    return lantern_x / CELL, lantern_y / CELL


def anchor_y(spec):
    """Le pied de la façade, en cases depuis le haut de l'image."""
    return spec.depth + RISE - 0.25


def roof_surface(canvas, mask, across, along, base, material, seed, normal, height):
    """Une couverture : tuiles flamandes en ondes (roof_tile, glazed) ou ardoises en écailles (slate).
    `across` va d'un rang à l'autre, `along` suit le rang ; tous deux en points."""
    ramp = RAMPS[material]
    rng = np.random.default_rng(seed)
    if material == "slate":
        row = np.floor(across / 6)
        local = across % 6
        shifted = along + (row % 2) * 4.5
        slate_id = np.floor(shifted / 9)
        tone = rng.uniform(-0.07, 0.07, (40, 40))[(row % 40).astype(int), (slate_id % 40).astype(int)]
        value = base + tone + 0.1 * (local < 1) - 0.24 * (local >= 5) - 0.16 * ((shifted % 9) < 1)
    else:
        course_along = np.floor(along)
        wave_pos = (course_along % 7).astype(int)
        lip = np.isin(wave_pos, (3, 4, 5)).astype(int) + (wave_pos == 4)    # le rouleau de la tuile avance sur le rang du bas
        course = (np.floor(across) - lip) % 9
        course_shade = np.select([course == 0, course == 1, course == 8], [-0.26, -0.1, 0.08], 0.0)
        wave = np.array([-0.2, -0.08, -0.05, 0.02, 0.09, 0.15, 0.04])[wave_pos]
        tone = rng.uniform(-0.06, 0.06, (20, 20))[(np.floor(across) // 9).astype(int) % 20, (course_along // 7).astype(int) % 20]
        value = base + course_shade + wave + tone
        if material == "glazed":                                                     # le vernis renvoie le ciel par plaques
            value = value + 0.25 * ((wave_pos == 5) & (fbm(canvas, 18, 18, seed + 3) > 0.55))
    value = value + 0.08 * (fbm(canvas, 24, 24, seed + 1) - 0.5)
    canvas.paint(mask, to_ramp(value, ramp), normal=normal, height=height)
    lichen = mask & (fbm(canvas, 10, 10, seed + 2) > 0.72) & (noise_2d(canvas, 1.5, 1.5, seed + 4) > 0.8)
    canvas.paint(lichen, RAMPS["gorse"][0] if material == "roof_tile" else RAMPS["scrub"][4])


def wall(canvas, mask, foot, x0, x1, material, seed):
    """Le mur : brique en appareil flamand (boutisse, panneresse), ou badigeon (blanc, ocre…) sur brique, écaillé
    par endroits. Le mur à contre-jour est peint clair à la main (charte)."""
    up = foot - 1 - canvas.ys
    course = (up // 4).astype(int)
    pos = ((canvas.xs - x0 + 6 * (course % 2)) % 12).astype(int)
    header = pos >= 8
    bed_joint, head_joint = up % 4 == 3, (pos == 7) | (pos == 11)
    brick_id = course * 40 + ((canvas.xs - x0 + 6 * (course % 2)) // 12).astype(int) * 2 + header
    tone = np.random.default_rng(seed).uniform(-0.08, 0.08, 4000)[brick_id % 4000]
    across = (canvas.xs - x0) / (x1 - x0)
    if material == "brick":
        value = 0.6 + tone - 0.06 * header - 0.12 * (across - 0.5) + 0.05 * (fbm(canvas, 20, 20, seed) - 0.5)
        value = np.where(bed_joint, 0.46 - 0.1 * (across - 0.5), np.where(head_joint, 0.4, value))
        value = value + 0.08 * (~bed_joint & ~head_joint & (up % 4 == 2) & (tone > 0.02))
        canvas.paint(mask, to_ramp(value, RAMPS["brick"]), normal=parts.FACADE_NORMAL, height=up + 1)
        return
    value = 0.78 + 0.25 * tone - 0.08 * (across - 0.5) - 0.05 * (bed_joint | head_joint) + 0.04 * (fbm(canvas, 16, 16, seed) - 0.5)
    canvas.paint(mask, to_ramp(value, RAMPS[material]), normal=parts.FACADE_NORMAL, height=up + 1)
    flaked = mask & (fbm(canvas, 9, 7, seed + 5) > 0.76) & ~bed_joint                 # le badigeon tombé laisse voir la brique
    canvas.paint(flaked, to_ramp(0.55 + tone, RAMPS["brick"]))
    canvas.paint(grow(flaked) & ~flaked & mask, RAMPS[material][3])
    damp = mask & (up < 22) & (fbm(canvas, 6, 3, seed + 6) * 22 > up)                  # les remontées d'humidité
    darken(canvas, damp, (0.86, 0.88, 0.94))


def plinth(canvas, wall_mask, foot, x0, x1):
    """Le soubassement goudronné des maisons de pêcheurs."""
    tar = RAMPS["tar"]
    band = wall_mask & (canvas.ys >= foot - 9)
    across = (canvas.xs - x0) / (x1 - x0)
    canvas.paint(band, to_ramp(0.42 - 0.2 * (across - 0.5) + 0.12 * (noise_2d(canvas, 4, 2, 6) - 0.5), tar))
    canvas.paint(band & (canvas.ys == foot - 9), tar[3])
    canvas.paint(band & (canvas.ys == foot - 8), tar[2])


def chimney(canvas, x0, x1, top, base, height_at_base, roof):
    """Une souche de cheminée en brique, chaperon blanc, conduit, et son ombre sur le toit à sa droite."""
    brick, white, tar = RAMPS["brick"], RAMPS["whitewash"], RAMPS["tar"]
    darken(canvas, roof & parts.box(canvas, x1 + 1, top + 4, x1 + 6, base + 3))
    front = parts.box(canvas, x0, top, x1, base)
    course = (base - canvas.ys) // 3
    value = 0.55 - 0.1 * ((canvas.xs + 3 * (course % 2)) % 6 == 0) - 0.06 * ((base - canvas.ys) % 3 == 2)
    value = value - 0.14 * (canvas.xs > (x0 + x1) / 2)
    canvas.paint(front, to_ramp(value, brick), normal=parts.FACADE_NORMAL, height=height_at_base + (base - canvas.ys))
    cap = parts.box(canvas, x0 - 1, top - 2, x1 + 1, top)
    canvas.paint(cap, white[5], normal=parts.UP)
    canvas.paint(cap & (canvas.ys == top), white[3])
    canvas.paint(parts.box(canvas, x0, top - 7, x1, top - 3), white[4], normal=parts.UP)
    canvas.paint(parts.box(canvas, x0 + 3, top - 6, x1 - 3, top - 4), tar[0])
    canvas.paint(parts.box(canvas, x0, top - 7, x1, top - 7), white[6])


def openings(canvas, spec, foot, x0, x1, rng):
    """Le rez-de-chaussée : la porte (ou la porte charretière) sur sa colonne de la carte, la devanture à sa gauche
    s'il y en a une, des fenêtres à volets sur les travées qui restent (au pas WINDOW_PITCH de part et d'autre de la
    porte), puis l'enseigne ou le drapeau."""
    door_centre = spec.door_col * CELL + CELL // 2
    if spec.carriage_door:
        parts.carriage_door(canvas, door_centre, foot, spec.door)
        first = parts.CARRIAGE_HALF + 4 + 23 + 18 * bool(spec.sign)   # la fenêtre s'écarte de la grande porte (et de l'enseigne)
    else:
        parts.door(canvas, door_centre, foot, spec.door, spec.lantern)
        first = WINDOW_PITCH
    shop_end = door_centre - 18 if spec.shopfront else None
    if spec.shopfront:
        parts.shopfront(canvas, x0 + 5, shop_end, foot, spec.door, rng)
    for bay in range(spec.width + 1):
        for centre in (door_centre - first - bay * WINDOW_PITCH, door_centre + first + bay * WINDOW_PITCH):
            fits = x0 + 4 <= centre - 19 and centre + 19 <= x1 - 4
            if fits and not (shop_end is not None and centre - 19 <= shop_end):
                parts.window(canvas, centre - 10, foot - 50, centre + 9, foot - 23, spec.shutters, spec.flowers, rng)
    if spec.sign == "flag":
        parts.plaque(canvas, "MAIRIE", door_centre, foot - 59)
        parts.flag(canvas, door_centre - 17, foot - 52)
    elif spec.sign:
        sign_top = foot - (60 if spec.front == "stepped_gable" else 51)    # sous la gouttière d'une façade basse
        parts.hanging_sign(canvas, door_centre + (parts.CARRIAGE_HALF + 6 if spec.carriage_door else 12), sign_top, spec.sign)


def draw_stepped_gable(canvas, spec, rng):
    foot, x0, x1 = canvas.height_px - 8, 6, canvas.width_px - 7
    mid, half = (x0 + x1) / 2, (x1 - x0) / 2
    eave = foot - GROUND_FLOOR
    gable_rise = round(half * GABLE_SLOPE)
    peak = eave - gable_rise
    roof_depth = peak - 6                                    # le toit vu d'en haut monte jusqu'au haut de l'image
    step_w, step_rise = int((half - 8) // STEPS), round((gable_rise + 4) / (STEPS + 1))
    distance_to_side = np.minimum(canvas.xs - x0, x1 - canvas.xs)
    inside = (canvas.xs >= x0) & (canvas.xs <= x1)
    step_index = np.floor(distance_to_side / step_w)
    gable_top = np.where(step_index >= STEPS, eave - step_rise * (STEPS + 1), eave - step_rise * (step_index + 1))
    rake = eave - gable_rise * distance_to_side / half
    depth_v = rake - canvas.ys
    wall_mask = inside & (canvas.ys >= gable_top) & (canvas.ys < foot)
    roof = inside & (depth_v > 0) & (depth_v <= roof_depth) & ~wall_mask
    left = canvas.xs < mid
    normal = np.where(left[..., None], np.array([-0.507, 0.0, 0.862]), np.array([0.507, 0.0, 0.862]))
    roof_surface(canvas, roof, np.abs(canvas.xs + 0.5 - mid), depth_v, np.where(left, 0.66, 0.4), spec.roof, spec.seed, normal, foot - rake)
    ramp = RAMPS[spec.roof]
    offset = (canvas.xs + 0.5 - mid) / 3                     # le faîtage, à cheval sur le faîte
    canvas.paint(roof & (np.abs(offset) < 1), to_ramp(0.5 - 0.35 * offset + np.where(np.floor(depth_v) % 9 == 0, -0.25, 0), ramp), normal=parts.UP)
    slate = RAMPS["slate"]                                   # les gouttières le long des deux bas de pente
    canvas.paint(roof & (canvas.xs <= x0 + 1), slate[4])
    canvas.paint(roof & (canvas.xs >= x1 - 1), slate[2])
    stack_x = int(mid - 6 + rng.choice([-1, 1]) * rng.integers(0, 2) * 18)
    chimney(canvas, stack_x, stack_x + 11, 18, 32, foot - peak, roof)
    canvas.paint(roof & grow(wall_mask) & ~wall_mask, ramp[1])                   # le toit s'efface derrière le pignon
    wall(canvas, wall_mask, foot, x0, x1, spec.wall, spec.seed)
    white = RAMPS["whitewash"]
    canvas.paint(wall_mask & (canvas.ys == eave - 1), white[6])                  # le cordon de pierre blanche
    canvas.paint(wall_mask & (canvas.ys == eave), white[5])
    canvas.paint(wall_mask & (canvas.ys == eave + 1), white[3])
    darken(canvas, wall_mask & (canvas.ys == eave + 2))
    plinth(canvas, wall_mask, foot, x0, x1)
    canvas.paint(wall_mask & (canvas.ys == gable_top), white[6], normal=parts.UP)   # les chaperons des gradins
    canvas.paint(wall_mask & (canvas.ys == gable_top + 1), white[4])
    darken(canvas, wall_mask & (canvas.ys == gable_top + 2) & (canvas.ys < eave - 1))
    riser_left = wall_mask & left & ~shift(wall_mask, 0, 1) & (canvas.ys < eave - 1) & (canvas.ys > gable_top + 1)
    riser_right = wall_mask & ~left & ~shift(wall_mask, 0, -1) & (canvas.ys < eave - 1) & (canvas.ys > gable_top + 1)
    canvas.paint(riser_left, white[5])
    canvas.paint(riser_right, RAMPS[spec.wall][2])
    openings(canvas, spec, foot, x0, x1, rng)
    centre = int(mid)
    parts.window(canvas, centre - 8, eave - 33, centre + 7, eave - 9, spec.shutters, False, rng)   # la fenêtre du grenier
    for anchor_x in (int(mid - half * 0.62), int(mid + half * 0.62) - 2):
        parts.wall_anchor(canvas, anchor_x, eave - 24)
    parts.downpipe(canvas, x1 - 2, eave, foot - 9, wall_mask)
    return foot


def draw_eaves(canvas, spec, rng):
    foot, x0, x1 = canvas.height_px - 8, 6, canvas.width_px - 7
    eave, top = foot - 56, 6
    ridge = round(eave - (eave - top) * 0.79)                # pente de 30° : grand pan sud, mince bande du pan nord
    rise = (eave - top) * 0.79 * 0.366                       # hauteur du faîte au-dessus de la gouttière, en points
    wall_mask = (canvas.xs >= x0) & (canvas.xs <= x1) & (canvas.ys >= eave) & (canvas.ys < foot)
    wall(canvas, wall_mask, foot, x0, x1, spec.wall, spec.seed)
    plinth(canvas, wall_mask, foot, x0, x1)
    openings(canvas, spec, foot, x0, x1, rng)
    span = (canvas.xs >= x0 - 3) & (canvas.xs <= x1 + 3)
    south = span & (canvas.ys >= ridge) & (canvas.ys < eave + 3)
    north = span & (canvas.ys >= top) & (canvas.ys < ridge)
    south_height = foot - eave + (eave - canvas.ys) * rise / (eave - ridge)
    north_height = foot - eave + rise - (ridge - canvas.ys) * rise / (ridge - top)
    roof_surface(canvas, south, eave + 3 - canvas.ys, canvas.xs + 0.5, 0.5 - 0.1 * ((canvas.ys - ridge) / (eave - ridge)), spec.roof, spec.seed,
                 np.array([0.0, 0.5, 0.866]), south_height)
    roof_surface(canvas, north, ridge - canvas.ys, canvas.xs + 0.5, 0.78, spec.roof, spec.seed + 7, np.array([0.0, -0.5, 0.866]), north_height)
    ramp, slate = RAMPS[spec.roof], RAMPS["slate"]
    canvas.paint(span & (np.abs(canvas.ys - ridge) < 2), to_ramp(0.62 + 0.25 * (canvas.ys < ridge), ramp), normal=parts.UP)   # le faîtage
    canvas.paint(span & (canvas.ys >= eave + 1) & (canvas.ys <= eave + 2), slate[3])                    # la gouttière
    canvas.paint(span & (canvas.ys == eave + 2), slate[1])
    darken(canvas, wall_mask & (canvas.ys >= eave + 3) & (canvas.ys <= eave + 6))                    # l'ombre du débord
    darken(canvas, south & ((canvas.xs == x0 - 3) | (canvas.xs == x1 + 3)))                           # les rives
    dormer_x = spec.door_col * CELL + CELL // 2                                                       # la lucarne, au-dessus de la porte
    dormer_foot = eave - 14
    dormer_top = dormer_foot - 24
    cheeks = parts.box(canvas, dormer_x - 11, dormer_top, dormer_x + 10, dormer_foot)
    wall(canvas, cheeks, dormer_foot + 1, dormer_x - 11, dormer_x + 10, "whitewash", spec.seed + 9)
    canvas.height[cheeks] += foot - dormer_foot                                     # la lucarne est posée sur le toit
    parts.window(canvas, dormer_x - 7, dormer_top + 2, dormer_x + 6, dormer_foot - 1, None, False, rng)
    gable = (canvas.ys >= dormer_top - 13) & (canvas.ys < dormer_top + 1) & (np.abs(canvas.xs + 0.5 - dormer_x) <= 14) & (
        np.abs(canvas.xs + 0.5 - dormer_x) <= (canvas.ys - dormer_top + 14) * 1.1)
    dormer_left = canvas.xs < dormer_x
    canvas.paint(gable, to_ramp(np.where(dormer_left, 0.68, 0.42) - 0.12 * ((np.abs(canvas.xs + 0.5 - dormer_x) % 4) < 1), ramp),
                 normal=np.where(dormer_left[..., None], np.array([-0.507, 0.0, 0.862]), np.array([0.507, 0.0, 0.862])),
                 height=foot - dormer_foot + 30)
    canvas.paint(gable & (np.abs(canvas.xs + 0.5 - dormer_x) < 1.5), ramp[5])
    darken(canvas, south & parts.box(canvas, dormer_x + 11, dormer_top - 6, dormer_x + 15, dormer_foot + 2) & ~cheeks & ~gable)
    stack_x = x1 - 30 if spec.seed % 2 else x0 + 18
    chimney(canvas, stack_x, stack_x + 11, ridge - 12, ridge + 2, foot - eave + rise - 2, south | north)
    for anchor_x in (x0 + 10, x1 - 14):
        parts.wall_anchor(canvas, anchor_x, eave + 10)
    return foot


def draw_house(canvas, spec):
    rng = np.random.default_rng(spec.seed)
    if spec.front == "eaves":
        draw_eaves(canvas, spec, rng)
    else:
        draw_stepped_gable(canvas, spec, rng)
    outline(canvas, canvas.rgba[..., 3] > 0)
