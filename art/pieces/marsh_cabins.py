"""Les cabanes de bois et les abris de parcelle du marais (lot 7, D32) : ce qu'ils ont en commun (l'emprise dans l'image,
les bardages, les quatre toits, la souche, la porte de planches, la petite fenêtre, les outils, le cageot) et les deux
abris de potager. Les cinq cabanes sont peintes dans pieces/marsh_cabins_2.py, leurs objets dans marsh_cabins_3.py.

L'emprise vient du plan (art/maps/marsh_plan.py, CONSTRUCTION_PIECES), jamais recopiée ; elle occupe le bas de l'image,
centrée, au-dessus du pied (FOOT points au-dessus du bas, comme les maisons), et tout se tient dessus. Vue de trois quarts
depuis le sud : la face sud de face, le toit vu d'en haut ; une case de profondeur au sol monte d'une case dans l'image.
La lumière vient du nord-ouest, peinte dans la couleur (charte) ; chaque point porte sa normale et sa hauteur en points
au-dessus du sol (D11), 255 au plus. Chaque objet est cerné de presque noir (D14).
"""
from typing import NamedTuple
import numpy as np
from kit import house_parts as parts
from kit.canvas import darken, fbm, noise_2d, outline, shift, to_ramp, to_ramps
from kit.charter import CELL, RAMPS
from kit.flemish_house import roof_surface
from kit.marsh_house import FOOT, LEFT_NORMAL, RIGHT_NORMAL, brick_wall, tarred_surface, thatch_surface
from kit.marsh_house_parts import barrel, letters, pot_plant, text_width
from kit.strokes import contact_shadow, ellipse, segment, stroke
from maps.marsh_plan import CONSTRUCTION_PIECES
from pieces import Piece

box, dot = parts.box, parts.dot
FACADE, UP = parts.FACADE_NORMAL, parts.UP
SOUTH_SLOPE, NORTH_SLOPE = np.array([0.0, 0.5, 0.866]), np.array([0.0, -0.5, 0.866])
CABIN_IMAGE, SHELTER_IMAGE = (5, 7), (4, 6)        # la taille de l'image, en cases (l'emprise vient du plan)
MUD, WET_MUD = "sandstone", "sandstone_blue"         # la vase grise du marais, sèche et mouillée


class Lot(NamedTuple):
    """L'emprise dans l'image, en points."""
    west: int                  # son bord ouest, depuis le bord gauche de l'image
    east: int                  # son bord est
    foot: int                  # son bord sud au sol (le pied de la façade), depuis le haut de l'image
    depth: int                 # sa profondeur au sol
    door: int                  # l'axe de la porte : le milieu de la colonne largeur // 2, abordée par le sud


def lot_of(name, image):
    width, depth = CONSTRUCTION_PIECES[name]
    west = (image[0] - width) * CELL // 2
    return Lot(west, west + width * CELL, image[1] * CELL - FOOT, depth * CELL, west + (width // 2) * CELL + CELL // 2)


def at_lot(lot, x, y):
    """Un point de l'image (en points) en cases depuis le bord ouest de l'emprise et son pied (négatif : au-dessus) : la
    place d'une lanterne ou d'une bouche de cheminée pour le moteur (src/rendu/pose.js, src/app/ambiance.js)."""
    return round((x - lot.west) / CELL, 4), round((y - lot.foot) / CELL, 4)


def construction_piece(name, image, draw, lamp=None, smoke=None):
    width, _ = CONSTRUCTION_PIECES[name]
    return Piece(name, image[0], image[1], (image[0] - width) / 2, image[1] - FOOT / CELL, False, draw, lamp=lamp, smoke=smoke)


def finish(canvas, shadows=()):
    """Le cerne de toute la silhouette (D14), puis les ombres douces des objets posés au sol, là où rien n'est peint."""
    outline(canvas, canvas.rgba[..., 3] > 0)
    for centre_x, centre_y, radius_x, radius_y in shadows:
        contact_shadow(canvas, ellipse(canvas, centre_x, centre_y, radius_x, radius_y)[0], alpha=100)


# Les bardages : chacun peint le masque qu'on lui donne, relief du mur (normale sud, hauteur au-dessus du pied).

def board_wall(canvas, mask, foot, x0, x1, ramp, seed, pitch=8, battens=True, sheen=0.0, base=0.56):
    """Les planches verticales jointives et leurs couvre-joints cloués : le fil du bois en traînées, chaque planche sa
    nuance, des nœuds, le pied plus sombre (l'humidité), plus sombre vers l'est (le contre-jour est peint clair).
    `sheen` : le goudron qui luit par plaques."""
    colours = RAMPS[ramp]
    up = foot - 1 - canvas.ys
    local = ((canvas.xs - x0) % pitch).astype(int)
    board = ((canvas.xs - x0) // pitch).astype(int)
    rng = np.random.default_rng(seed)
    tone = rng.uniform(-0.09, 0.09, 97)[board % 97]
    across = (canvas.xs - x0) / max(x1 - x0, 1)
    grain = 0.18 * (noise_2d(canvas, 1, 9, seed) - 0.5) + 0.08 * (fbm(canvas, 18, 30, seed + 1) - 0.5)
    value = base + tone + grain - 0.18 * (across - 0.5) + 0.07 * (local == 0) - 0.1 * (local == pitch - 2) - 0.12 * (up < 6)
    value = value + sheen * (fbm(canvas, 14, 26, seed + 2) > 0.6)
    canvas.paint(mask, to_ramp(value, colours), normal=FACADE, height=up + 1)
    canvas.paint(mask & (local == pitch - 1), colours[0])                                   # le joint
    knots = mask & (np.hypot((canvas.xs - x0) % pitch - pitch / 2, (up % 23) - 11) < 1.1) & (rng.uniform(0, 1, 97)[(board + (up // 23).astype(int)) % 97] > 0.7)
    canvas.paint(knots, colours[1])
    if battens:
        batten = mask & ((local >= pitch - 2) | (local == 0))
        canvas.paint(batten, to_ramp(base + 0.1 + grain - 0.18 * (across - 0.5) + 0.14 * (local == pitch - 2) - 0.16 * (local == 0), colours))
        darken(canvas, mask & (local == 1), (0.78, 0.78, 0.88))
        canvas.paint(batten & (local == pitch - 1) & (up % 16 == 7), RAMPS["iron"][2])     # les clous
    damp = mask & (up < 14) & (fbm(canvas, 6, 3, seed + 6) * 18 > up)
    darken(canvas, damp, (0.84, 0.86, 0.92))


def clapboard_wall(canvas, mask, foot, x0, x1, ramp, seed, pitch=6, peel=0.0, bare="sandstone"):
    """Les planches à clins : chaque planche recouvre celle du dessous, son chant éclairé, l'ombre sous le recouvrement ;
    des aboutements décalés d'un rang à l'autre, des clous ; `peel` : la peinture écaillée sur le bois gris (`bare`)."""
    colours = RAMPS[ramp]
    up = foot - 1 - canvas.ys
    row = (up // pitch).astype(int)
    local = (up % pitch).astype(int)
    rng = np.random.default_rng(seed)
    tone = rng.uniform(-0.08, 0.08, 211)[row % 211]
    offset = rng.integers(0, 60, 211)[row % 211]
    joint = (canvas.xs - x0 + offset) % 47 == 0
    across = (canvas.xs - x0) / max(x1 - x0, 1)
    profile = np.interp(np.arange(pitch), [0, 1, pitch - 2, pitch - 1], [0.18, 0.08, -0.04, -0.28])
    grain = 0.12 * (noise_2d(canvas, 9, 1, seed + 1) - 0.5)
    value = 0.56 + tone + profile[local] + grain - 0.18 * (across - 0.5) - 0.1 * (up < 6)
    canvas.paint(mask, to_ramp(value, colours), normal=FACADE, height=up + 1)
    if peel:
        flaked = mask & (fbm(canvas, 10, 7, seed + 3) > 1 - peel) & (local < pitch - 1)
        canvas.paint(flaked, to_ramp(value - 0.05, RAMPS[bare]))
        canvas.paint(shift(flaked, -1, 0) & mask & ~flaked & (local < pitch - 1), colours[-1])
    canvas.paint(mask & joint, colours[0])
    canvas.paint(mask & joint & (local == 2) | mask & shift(joint, 0, -2) & (local == 2), RAMPS["iron"][2])
    darken(canvas, mask & (up < 12) & (fbm(canvas, 6, 3, seed + 6) * 16 > up), (0.84, 0.86, 0.92))


def mud_cake(canvas, mask, foot, level, seed):
    """La vase grise séchée sur les planches jusqu'à `level` points : bord haut déchiqueté, éclaboussures et coulures
    au-dessus, craquelures du séché, plus foncée et luisante vers le pied (encore humide)."""
    up = foot - 1 - canvas.ys
    edge = level + 12 * (noise_2d(canvas, 9, 10 ** 6, seed) - 0.5) + 5 * (noise_2d(canvas, 3, 10 ** 6, seed + 1) - 0.5)
    caked = mask & (up < edge)
    lumps = fbm(canvas, 5, 4, seed + 2)
    wet = np.clip(1 - up / max(level, 1), 0, 1)
    value = 0.4 + 0.32 * (lumps - 0.5) + 0.1 * (up > edge - 2) - 0.16 * wet
    canvas.paint(caked, to_ramps(value, [RAMPS[MUD], RAMPS["mud"]], np.clip(wet * 1.2, 0, 0.8), steps=3), normal=np.array([0.0, 0.9, 0.44]),
                 height=up + 2)
    cracks = caked & (np.abs(fbm(canvas, 7, 6, seed + 3) - 0.5) < 0.018) & (up > level * 0.35)
    canvas.paint(cracks, RAMPS[MUD][2])
    splash = mask & ~caked & (up < edge + 16) & (fbm(canvas, 3, 3, seed + 4) > 0.66 + (up - edge) / 45)
    canvas.paint(splash, to_ramp(0.42 + 0.2 * (noise_2d(canvas, 1, 1, seed + 5) - 0.5), RAMPS[MUD]))
    drips = mask & ~caked & (up < edge + 9) & (noise_2d(canvas, 1, 10 ** 6, seed + 6) > 0.86)
    canvas.paint(drips, RAMPS[MUD][3])
    canvas.paint(caked & (wet > 0.55) & (noise_2d(canvas, 2, 1, seed + 7) > 0.82), RAMPS[WET_MUD][4])     # le mouillé qui luit
    return caked


# Les toits : `cover` choisit la couverture ; les quatre formes en tirent leurs pans.

def flat_tile_surface(canvas, mask, across, along, base, seed, normal, height):
    """La tuile plate de terre cuite en petites écailles rectangulaires à joints croisés, brun-rouge, mousse par plaques."""
    row = np.floor(across / 4)
    local = across % 4
    shifted = along + (row % 2) * 3
    tile = np.floor(shifted / 6)
    tone = np.random.default_rng(seed).uniform(-0.09, 0.09, (64, 64))[(row % 64).astype(int), (tile % 64).astype(int)]
    value = base + tone + 0.12 * (local < 1) - 0.24 * (local >= 3) - 0.14 * ((shifted % 6) < 1) + 0.08 * (fbm(canvas, 22, 22, seed + 1) - 0.5)
    canvas.paint(mask, to_ramps(value, [RAMPS["roof_tile"], RAMPS["earth_red"]], fbm(canvas, 30, 30, seed + 2), steps=3), normal=normal, height=height)
    moss = mask & (fbm(canvas, 9, 9, seed + 3) > 0.7) & (noise_2d(canvas, 2, 2, seed + 4) > 0.4)
    canvas.paint(moss, to_ramp(0.5 + 0.4 * (noise_2d(canvas, 1, 1, seed + 5) - 0.5), RAMPS["moss_wool"]))


def felt_surface(canvas, mask, across, along, base, seed, normal, height):
    """Le carton goudronné noir posé par lés parallèles à l'égout : chaque lé recouvre le suivant (chant éclairé, ombre
    dessous), clous en ligne sur le recouvrement, le goudron qui luit bleu par plaques, le grain du sablage."""
    row = np.floor(across / 15)
    local = across % 15
    sheen = fbm(canvas, 26, 16, seed)
    value = base + 0.2 * (local < 1) - 0.3 * (local >= 14) + 0.06 * (canvas.dither - 0.5) + 0.12 * (sheen - 0.5)
    value = value + 0.05 * np.random.default_rng(seed).uniform(-1, 1, 64)[(row % 64).astype(int)]
    canvas.paint(mask, to_ramps(value, [RAMPS["tar"], RAMPS["slate"]], np.clip((sheen - 0.5) * 3, 0, 1), steps=3), normal=normal, height=height)
    canvas.paint(mask & (np.abs(local - 1.5) < 0.5) & (np.floor(along) % 9 == 4), RAMPS["slate"][4])


def cover(canvas, mask, across, along, base, material, seed, normal, height):
    if material == "felt":
        felt_surface(canvas, mask, across, along, base, seed, normal, height)
    elif material == "thatch":
        thatch_surface(canvas, mask, across, along, base, seed, normal, height)
    elif material == "tarred":
        tarred_surface(canvas, mask, across, along, base, seed, normal, height)
    elif material == "flat_tile":
        flat_tile_surface(canvas, mask, across, along, base, seed, normal, height)
    else:
        roof_surface(canvas, mask, across, along, base, material, seed, normal, height)


def eave_edge(canvas, mask, material, seed):
    """Le bord bas d'un pan, sur la rangée `mask` : le bout des tuiles ondulé, la tranche épaisse du chaume, la planche
    de rive d'un carton bitumé."""
    if material == "thatch":
        canvas.paint(mask, to_ramp(0.4 + 0.3 * (noise_2d(canvas, 1, 3, seed) - 0.5) - 0.06 * (canvas.ys % 3), RAMPS["straw"]))
        canvas.paint(mask & (noise_2d(canvas, 1, 2, seed + 1) > 0.75), RAMPS["straw"][-1])
    elif material in ("tarred", "felt"):
        canvas.paint(mask, to_ramp(0.55 - 0.12 * (canvas.ys % 2), RAMPS["oak"]))
    else:
        ramp = RAMPS["roof_tile"] if material in ("roof_tile", "flat_tile") else RAMPS[material]
        canvas.paint(mask, to_ramp(0.62 - 0.4 * (canvas.xs % 7 < 2) - 0.1 * (canvas.ys % 2), ramp))


def eaves_roof(canvas, x0, x1, foot, wall, depth, rise, material, seed, overhang=4, sag=0.0, wall_mask=None):
    """Le toit à deux pans, gouttière sur la face sud et faîte est-ouest : le grand pan sud, une bande du pan nord, le
    faîtage, les rives. `sag` : le faîtage qui s'affaisse au milieu, en points. Rend (pan sud, pan nord, y du faîtage)."""
    eave = foot - wall
    left, right = x0 - overhang, x1 + overhang
    span = (canvas.xs >= left) & (canvas.xs <= right)
    bow = sag * np.sin(np.pi * np.clip((canvas.xs + 0.5 - left) / (right - left + 1), 0, 1))
    ridge = foot - depth // 2 - wall - rise + bow
    top = foot - depth - wall + 0.6 * bow
    low = eave + 3
    south = span & (canvas.ys >= ridge) & (canvas.ys < low)
    north = span & (canvas.ys >= top) & (canvas.ys < ridge)
    south_height = wall + np.clip((low - canvas.ys) / np.maximum(low - ridge, 1), 0, 1) * rise
    north_height = wall + rise - np.clip((ridge - canvas.ys) / np.maximum(ridge - top, 1), 0, 1) * rise
    fall = np.clip((canvas.ys - ridge) / np.maximum(low - ridge, 1), 0, 1)
    cover(canvas, south, low - canvas.ys, canvas.xs + 0.5, 0.52 - 0.1 * fall, material, seed, SOUTH_SLOPE, south_height)
    cover(canvas, north, ridge - canvas.ys, canvas.xs + 0.5, 0.8, material, seed + 7, NORTH_SLOPE, north_height)
    crest = span & (np.abs(canvas.ys + 0.5 - ridge) < (3 if material == "thatch" else 2))
    if material == "thatch":                                           # le faîtage de mottes, vert de joubarbe
        canvas.paint(crest, to_ramp(0.45 + 0.3 * (canvas.ys < ridge) + 0.14 * (noise_2d(canvas, 3, 1, seed) - 0.5), RAMPS["moss_wool"]), normal=UP)
    else:
        capping = RAMPS["roof_tile"] if material != "tarred" else RAMPS["slate"]
        canvas.paint(crest, to_ramp(0.6 + 0.25 * (canvas.ys < ridge) - 0.3 * ((canvas.xs - left) % 11 == 0), capping), normal=UP)
    eave_edge(canvas, south & (canvas.ys >= low - (5 if material == "thatch" else 2)), material, seed)
    for side, rim in ((left, 0.7), (right, 0.28)):                    # les rives
        canvas.paint((south | north) & (np.abs(canvas.xs - side) < 1.5), to_ramp(np.full(canvas.xs.shape, rim), RAMPS["oak"]))
    if wall_mask is not None:
        darken(canvas, wall_mask & (canvas.ys >= low) & (canvas.ys < low + 4))
    outline(canvas, south | north)
    return south, north, ridge


def gable_front(canvas, x0, x1, foot, wall, rise, depth, material, seed, paint_wall, overhang=3, before_wall=None):
    """Le pignon sur la face sud, faîte nord-sud : le pan ouest éclairé, le pan est à l'ombre, qui fuient vers le nord
    d'une profondeur d'emprise ; le mur (pignon compris) peint par paint_wall(masque), puis les planches de rive.
    before_wall(rampant) peint ce qui se tient sur le toit (une souche). Rend (mur, toit, rampant)."""
    mid, half = (x0 + x1 + 1) / 2, (x1 + 1 - x0) / 2
    eave = foot - wall
    offset = canvas.xs + 0.5 - mid
    rake = eave - rise * (1 - np.abs(offset) / half)
    wall_mask = (np.abs(offset) <= half) & (canvas.ys >= rake + 2) & (canvas.ys < foot)
    roof = (np.abs(offset) <= half + overhang) & (canvas.ys >= rake - depth) & (canvas.ys <= rake + 2)
    left = offset < 0
    height = np.clip(wall + rise * (1 - np.abs(offset) / half), 0, None)
    normal = np.where(left[..., None], LEFT_NORMAL, RIGHT_NORMAL)
    cover(canvas, roof, np.abs(offset), rake - canvas.ys, np.where(left, 0.66, 0.36), material, seed, normal, height)
    capping = RAMPS["roof_tile"] if material not in ("tarred", "thatch") else RAMPS["slate"] if material == "tarred" else RAMPS["moss_wool"]
    canvas.paint(roof & (np.abs(offset) < 1.5), to_ramp(0.55 - 0.3 * offset - 0.25 * ((rake - canvas.ys) % 11 < 1), capping), normal=UP)
    back = roof & (canvas.ys < rake - depth + 2)                                    # la rive du pignon nord
    canvas.paint(back, to_ramp(np.where(left, 0.75, 0.45), RAMPS["oak"]))
    if before_wall:
        before_wall(rake)
    paint_wall(wall_mask)
    darken(canvas, wall_mask & (canvas.ys < rake + 6))                             # l'ombre du débord sur le pignon
    verge = roof & (canvas.ys > rake - 1)
    canvas.paint(verge, to_ramp(np.where(left, 0.72, 0.4) - 0.2 * (canvas.ys > rake + 1), RAMPS["oak"]), normal=FACADE)
    outline(canvas, roof)
    return wall_mask, roof, rake


def lean_to_roof(canvas, x0, x1, foot, front_wall, back_wall, depth, material, seed, overhang=4, wall_mask=None):
    """Le toit d'une seule pente entre le mur sud (`front_wall` points) et le mur nord (`back_wall`) : plus haut devant, il
    fuit vers le nord, éclairé, sa planche de rive en tête au-dessus de la porte ; plus bas devant, il fait face au sud.
    Rend son masque."""
    eave = foot - front_wall
    top = foot - depth - back_wall
    low = eave + 3
    roof = (canvas.xs >= x0 - overhang) & (canvas.xs <= x1 + overhang) & (canvas.ys >= top) & (canvas.ys < low)
    fall = np.clip((canvas.ys - top) / max(low - top, 1), 0, 1)
    height = back_wall + fall * (front_wall - back_wall)
    tilt = np.arctan2(back_wall - front_wall, depth)
    north = front_wall > back_wall
    across = canvas.ys - top if north else low - canvas.ys
    cover(canvas, roof, across, canvas.xs + 0.5, 0.78 - 0.1 * fall if north else 0.6 - 0.12 * fall, material, seed,
          np.array([0.0, np.sin(tilt), np.cos(tilt)]), height)
    eave_edge(canvas, roof & (canvas.ys < top + 2) if north else roof & (canvas.ys >= low - 2), material, seed)
    canvas.paint(roof & (canvas.ys >= low - 3) if north else roof & (canvas.ys < top + 2),
                 to_ramp(0.62 + 0.18 * (canvas.ys == low - 3) - 0.1 * (canvas.ys == low - 1), RAMPS["oak"]), normal=FACADE)
    for side, rim in ((x0 - overhang, 0.72), (x1 + overhang, 0.3)):
        canvas.paint(roof & (np.abs(canvas.xs - side) < 1.5), to_ramp(np.full(canvas.xs.shape, rim), RAMPS["oak"]))
    if wall_mask is not None:
        darken(canvas, wall_mask & (canvas.ys >= low) & (canvas.ys < low + 4))
    outline(canvas, roof)
    return roof


def hipped_roof(canvas, x0, x1, foot, wall, depth, rise, hip, material, seed, overhang=5, wall_mask=None):
    """Le toit à quatre pans (en croupe) : le pan sud en trapèze, les deux croupes en triangle (l'ouest éclairée, l'est à
    l'ombre), une bande du pan nord. Rend son masque."""
    eave = foot - wall
    left, right = x0 - overhang, x1 + overhang
    ridge, top, low = foot - depth // 2 - wall - rise, foot - depth - wall, eave + 3
    reach = np.clip(np.minimum(canvas.xs + 0.5 - left, right - canvas.xs - 0.5) / hip, 0, 1) ** 0.7     # des arêtiers bombés
    front, rear = low + (ridge - low) * reach, top + (ridge - top) * reach
    roof = (canvas.xs >= left) & (canvas.xs <= right) & (canvas.ys >= top) & (canvas.ys < low)
    if material == "thatch":                                            # le chaume n'a pas d'angle vif : coins arrondis
        corner_x = np.clip(canvas.xs + 0.5, left + 9, right - 8)
        corner_y = np.clip(canvas.ys + 0.5, top + 9, low - 6)
        roof &= np.hypot(canvas.xs + 0.5 - corner_x, (canvas.ys + 0.5 - corner_y)) <= 9
    south, north = roof & (canvas.ys >= front), roof & (canvas.ys < rear)
    hips = roof & ~south & ~north
    west = canvas.xs + 0.5 < (left + right) / 2
    rise_at = wall + rise * reach
    cover(canvas, south, low - canvas.ys, canvas.xs + 0.5, 0.5, material, seed, SOUTH_SLOPE, wall + rise * np.clip((low - canvas.ys) / (low - ridge), 0, 1))
    cover(canvas, north, canvas.ys - top + 30, canvas.xs + 0.5, 0.88, material, seed + 7, NORTH_SLOPE, rise_at)
    cover(canvas, hips & west, canvas.xs + 0.5 - left, canvas.ys + 0.5, 0.82, material, seed + 3, LEFT_NORMAL, rise_at)
    cover(canvas, hips & ~west, right - canvas.xs + 0.5, canvas.ys + 0.5, 0.18, material, seed + 5, RIGHT_NORMAL, rise_at)
    darken(canvas, hips & ~west, (0.8, 0.78, 0.88))
    arris = roof & ((np.abs(canvas.ys + 0.5 - front) < 1.2) | (np.abs(canvas.ys + 0.5 - rear) < 0.8)) & (reach < 1)
    canvas.paint(arris, to_ramp(0.62 - 0.3 * ~west, RAMPS["straw"] if material == "thatch" else RAMPS["roof_tile"]))
    crest = roof & (np.abs(canvas.ys + 0.5 - ridge) < 3.5 - 2.5 * (1 - reach) * 3) & (reach > 0.6)    # le faîtage de mottes, joubarbe
    lumps = noise_2d(canvas, 3, 2, seed)
    canvas.paint(crest, to_ramp(0.42 + 0.32 * (canvas.ys < ridge) + 0.3 * (lumps - 0.5) - 0.2 * ~west, RAMPS["moss_wool"]), normal=UP)
    canvas.paint(crest & (noise_2d(canvas, 2, 2, seed + 1) > 0.78), RAMPS["fen_warm"][5])
    eave_edge(canvas, roof & (canvas.ys >= low - 5), material, seed)
    if material == "thatch":                                            # l'égout effrangé : des bouts de roseau qui dépassent
        fringe = (canvas.xs > left + 4) & (canvas.xs < right - 4) & (canvas.ys >= low) & (canvas.ys < low + 1 + 3 * noise_2d(canvas, 1, 10 ** 6, seed + 9))
        fringe &= noise_2d(canvas, 1, 10 ** 6, seed + 10) > 0.45
        canvas.paint(fringe, to_ramp(0.35 + 0.25 * (canvas.ys == low), RAMPS["straw"]))
        roof = roof | fringe
    if wall_mask is not None:
        darken(canvas, wall_mask & ~roof & (canvas.ys >= low) & (canvas.ys < low + 5))
    outline(canvas, roof)
    return roof


def chimney_stack(canvas, x0, x1, top, bottom, seed, ramp="brick", roof=None, soot=0.3):
    """Une souche de brique : assises une à une, chaperon de pierre, pot de terre cuite et sa bouche noire, la suie ;
    `bottom` : le bas de sa face, une valeur ou une ligne par colonne (sur un pan qui penche). Son ombre tombe sur le
    toit à sa droite. Rend la bouche (x, y) d'où monte la fumée."""
    lowest = int(np.max(np.where((canvas.xs >= x0) & (canvas.xs <= x1), bottom, top)))
    if roof is not None:
        darken(canvas, roof & box(canvas, x1 + 1, top + 3, x1 + 6, lowest + 3))
    face = box(canvas, x0, top, x1, lowest) & (canvas.ys <= bottom)
    up = lowest - canvas.ys
    course = (up // 3).astype(int)
    value = 0.58 - 0.12 * ((canvas.xs + 3 * (course % 2)) % 6 == 0) - 0.1 * (up % 3 == 2) - 0.2 * (canvas.xs > (x0 + x1) / 2)
    value = value + 0.08 * (np.random.default_rng(seed).uniform(-1, 1, 400)[(course * 7 + (canvas.xs + 3 * (course % 2)) // 6).astype(int) % 400])
    canvas.paint(face, to_ramp(value, RAMPS[ramp]), normal=FACADE, height=np.clip(40 + up, 0, 250))
    darken(canvas, face & (canvas.ys < top + 8) & (fbm(canvas, 3, 4, seed) < soot + 0.35), (0.7, 0.68, 0.78))
    cap = box(canvas, x0 - 1, top - 2, x1 + 1, top)
    canvas.paint(cap, to_ramp(0.85 - 0.4 * (canvas.ys == top) - 0.2 * (canvas.xs > (x0 + x1) / 2), RAMPS["whitewash"]), normal=UP)
    mid = (x0 + x1) // 2
    pot = box(canvas, mid - 2, top - 8, mid + 2, top - 3)
    canvas.paint(pot, to_ramp(0.7 - 0.35 * (canvas.xs > mid) + 0.1 * (canvas.ys == top - 8), RAMPS["roof_tile"]), normal=FACADE)
    canvas.paint(box(canvas, mid - 1, top - 8, mid + 1, top - 8), RAMPS["tar"][0])
    outline(canvas, face | cap | pot)
    return mid + 0.5, top - 8


# Les ouvertures.

def plank_door(canvas, centre, foot, width, height, ramp, seed, frame="oak", step="stone"):
    """Une porte de planches : planches verticales, deux traverses et une écharpe en Z (qui monte du gond vers le loquet),
    pentures de fer cloutées côté ouest, loquet et anneau, chambranle, seuil. Rend le masque du vantail."""
    colours, trim_colours = RAMPS[ramp], RAMPS[frame]
    x0 = centre - width // 2
    x1, top = x0 + width - 1, foot - height
    trim = box(canvas, x0 - 2, top - 3, x1 + 2, foot - 1)
    canvas.paint(trim, to_ramp(0.58 - 0.26 * (canvas.xs > centre) + 0.08 * (noise_2d(canvas, 1, 5, seed) - 0.5), trim_colours), normal=FACADE)
    canvas.paint(box(canvas, x0 - 2, top - 3, x1 + 2, top - 3), trim_colours[-1])
    leaf = box(canvas, x0, top, x1, foot - 1)
    local = (canvas.xs - x0) % 5
    board = ((canvas.xs - x0) // 5).astype(int)
    tone = np.random.default_rng(seed).uniform(-0.07, 0.07, 16)[board % 16]
    rails = (np.abs(canvas.ys - (top + 6)) <= 1) | (np.abs(canvas.ys - (foot - 8)) <= 1)
    slope = (foot - 8 - (top + 6)) / max(width - 3, 1)
    brace = (np.abs(canvas.ys - (foot - 8 - (canvas.xs - x0 - 1) * slope)) <= 1.4) & (canvas.ys > top + 7) & (canvas.ys < foot - 9)
    raised = rails | brace
    value = 0.52 + tone + 0.07 * (noise_2d(canvas, 1, 7, seed + 1) - 0.5) - 0.18 * (canvas.ys < top + 3) - 0.12 * (canvas.xs > centre)
    value = value - 0.2 * ((local == 4) & ~raised) + 0.14 * raised
    canvas.paint(leaf, to_ramp(value, colours), normal=FACADE)
    darken(canvas, leaf & shift(raised, 1, 0) & ~raised, (0.7, 0.7, 0.82))
    iron = RAMPS["iron"]
    for strap_y in (top + 6, foot - 8):                                            # les pentures et leurs clous
        canvas.paint(box(canvas, x0, strap_y, x0 + width * 2 // 3, strap_y), iron[1])
        canvas.paint(box(canvas, x0, strap_y - 1, x0 + 2, strap_y + 1), iron[0])
        for nail in range(x0 + 4, x0 + width * 2 // 3, 4):
            dot(canvas, nail, strap_y, iron[2])
    ring = np.abs(np.hypot(canvas.xs + 0.5 - (x1 - 3), canvas.ys + 0.5 - (top + height // 2 + 3)) - 1.6) < 0.6
    canvas.paint(ring, RAMPS["trefoil"][0])
    canvas.paint(box(canvas, x1 - 4, top + height // 2 - 1, x1 - 2, top + height // 2 - 1), iron[2])
    dot(canvas, x1 - 3, top + height // 2 + 1, iron[0])
    outline(canvas, trim)
    sill = box(canvas, x0 - 4, foot, x1 + 4, foot + 3)
    canvas.paint(sill, to_ramp(0.75 - 0.15 * (canvas.ys - foot) - 0.15 * (canvas.xs > centre), RAMPS["stone" if step == "stone" else "oak"]), normal=UP, height=2)
    outline(canvas, sill)
    return leaf


def cabin_window(canvas, x0, y0, x1, y1, frame_ramp, seed, broken=False, curtain=None):
    """Une petite fenêtre à quatre carreaux : châssis peint, vitres qui renvoient le ciel, petit bois en croix, appui de
    planche et son ombre ; `curtain` : un rideau à carreaux (une rampe) ; `broken` : un carreau crevé (le noir de la pièce,
    des éclats restés au bord) et une fêlure sur un autre. Rend la vitre."""
    frame_colours = RAMPS[frame_ramp]
    frame = box(canvas, x0, y0, x1, y1)
    canvas.paint(frame, to_ramp(0.72 - 0.25 * (canvas.xs > (x0 + x1) / 2) + 0.15 * (canvas.ys == y0), frame_colours), normal=FACADE)
    glass = box(canvas, x0 + 2, y0 + 2, x1 - 2, y1 - 2)
    across, down = (canvas.xs - x0) / max(x1 - x0, 1), (canvas.ys - y0) / max(y1 - y0, 1)
    glint = ((canvas.xs - canvas.ys + seed) % 7 < 2) & (down < 0.7)
    canvas.paint(glass, to_ramps(0.62 - 0.45 * down + 0.25 * glint - 0.15 * across, [RAMPS["glass"], RAMPS["sea"]], 0.3 + 0.3 * down, steps=5, substeps=4))
    mid_x, mid_y = (x0 + x1) // 2, (y0 + y1) // 2
    if curtain:
        cloth = glass & (canvas.ys > mid_y) & ((across < 0.4) | (across > 0.6))
        checks = ((canvas.xs // 2 + canvas.ys // 2) % 2 == 0)
        canvas.paint(cloth, np.where(checks[..., None], RAMPS[curtain][2], RAMPS["whitewash"][5]))
        canvas.paint(cloth & (canvas.ys == mid_y + 1), RAMPS[curtain][1])
    if broken:
        hole = glass & (canvas.xs < mid_x) & (canvas.ys < mid_y)
        canvas.paint(hole, to_ramp(0.25 + 0.15 * (canvas.ys > y0 + 4), RAMPS["cave_dark"]))
        shard = hole & ((canvas.xs - x0 - 2) + (canvas.ys - y0 - 2) < 3) | hole & ((canvas.xs - x0 - 2) * 2 < (canvas.ys - y0 - 2) - 2) & (canvas.xs < x0 + 4)
        canvas.paint(shard, RAMPS["glass"][4])
        crack = glass & (canvas.xs > mid_x) & (canvas.ys > mid_y) & (np.abs((canvas.xs - mid_x) - (canvas.ys - mid_y) * 0.7 - 1) < 0.6)
        canvas.paint(crack, RAMPS["glass"][-1])
    canvas.paint(glass & ((canvas.xs == mid_x) | (canvas.ys == mid_y)), frame_colours[-2])
    canvas.paint(glass & shift((canvas.xs == mid_x) | (canvas.ys == mid_y), 1, 1) & ~((canvas.xs == mid_x) | (canvas.ys == mid_y)), RAMPS["glass"][0])
    sill = box(canvas, x0 - 2, y1 + 1, x1 + 2, y1 + 2)
    canvas.paint(sill, to_ramp(0.8 - 0.35 * (canvas.ys > y1 + 1) - 0.15 * (canvas.xs > (x0 + x1) / 2), RAMPS["oak"]), normal=UP)
    darken(canvas, box(canvas, x0 - 1, y1 + 3, x1 + 3, y1 + 4), (0.75, 0.75, 0.86))
    darken(canvas, glass & (canvas.ys < y0 + 3), (0.8, 0.8, 0.9))
    outline(canvas, frame | sill)
    return glass


# Les outils et le cageot : ce que l'on pose contre un mur ou au pied d'une porte.

def rod(canvas, start, end, width, ramp, base=0.62, height=None):
    """Un manche, une perche : un trait rond éclairé côté ouest. Rend son masque."""
    mask, _ = stroke(canvas, segment(start, end, 2 + int(np.hypot(end[0] - start[0], end[1] - start[1]))), width)
    direction = np.array(end, float) - np.array(start, float)
    normal = np.array([-direction[1], direction[0]]) / max(np.hypot(*direction), 1e-6)
    normal = normal if normal[0] <= 0 else -normal                                  # vers l'ouest : le côté éclairé
    side = ((canvas.xs + 0.5 - start[0]) * normal[0] + (canvas.ys + 0.5 - start[1]) * normal[1]) / max(width / 2, 0.5)
    canvas.paint(mask, to_ramp(base + 0.25 * side, RAMPS[ramp]), normal=np.stack([-side, np.full_like(side, 0.8), np.zeros_like(side)], -1),
                 height=height if height is not None else np.clip(start[1] - canvas.ys, 1, 250))
    return mask


def tool(canvas, kind, foot_x, foot_y, top_x, top_y):
    """Un outil de jardin appuyé au mur : la bêche (lame plate, poignée en D), le louchet (lame étroite et longue,
    poignée en T), la houe (lame en travers en haut du manche), la fourche (quatre dents). Cerné."""
    steel = RAMPS["slate"]
    blade_at_foot = kind in ("spade", "louchet", "fork")
    shaft_start = (foot_x, foot_y - (13 if kind == "louchet" else 9 if blade_at_foot else 0))
    shaft = rod(canvas, shaft_start, (top_x, top_y), 2, "oak", 0.7)
    shapes = shaft
    if kind in ("spade", "louchet"):
        half, length = (3, 9) if kind == "spade" else (2, 13)
        blade = box(canvas, foot_x - half, foot_y - length, foot_x + half, foot_y) & ~((canvas.ys > foot_y - 2) & (np.abs(canvas.xs + 0.5 - foot_x - 0.5) > half - 1))
        canvas.paint(blade, to_ramp(0.75 - 0.4 * (canvas.xs > foot_x) + 0.25 * (canvas.ys > foot_y - 3), steel), normal=FACADE, height=3)
        canvas.paint(blade & (canvas.ys == foot_y - length), steel[1])                 # la douille
        grip = box(canvas, top_x - 3, top_y - 4, top_x + 2, top_y - 1)
        grip &= ~box(canvas, top_x - 1, top_y - 3, top_x, top_y - 2) if kind == "spade" else (canvas.ys >= top_y - 2)
        canvas.paint(grip, RAMPS["oak"][3])
        shapes = shapes | blade | grip
    elif kind == "fork":
        tines = box(canvas, foot_x - 3, foot_y - 9, foot_x + 3, foot_y) & (((canvas.xs - foot_x + 3) % 2 == 0) | (canvas.ys < foot_y - 7))
        canvas.paint(tines, to_ramp(0.7 - 0.3 * (canvas.xs > foot_x), steel), height=3)
        shapes = shapes | tines
    else:
        head = box(canvas, top_x - 4, top_y - 1, top_x + 4, top_y + 2) & (canvas.ys - top_y + 1 >= (canvas.xs - top_x) * 0.3 - 1)
        canvas.paint(head, to_ramp(0.72 - 0.35 * (canvas.xs > top_x) + 0.2 * (canvas.ys == top_y - 1), steel), normal=FACADE)
        shapes = shapes | head
    outline(canvas, shapes)
    return shapes


def cauliflower_crate(canvas, x0, foot, rng, width=19):
    """Un cageot à claire-voie de choux-fleurs : chaque pomme grenue dans sa collerette de feuilles bleu-vert, cernée, puis
    la face du cageot par-dessus, trois lattes et leurs jours, deux montants cloués, une étiquette."""
    for index, (item_x, item_y) in enumerate([(x0 + 5, foot - 12), (x0 + 14, foot - 12.5), (x0 + 9.5, foot - 10)]):
        item_x, item_y = item_x + rng.uniform(-0.4, 0.4), item_y + rng.uniform(-0.4, 0.4)
        for angle in (-1.2, -0.4, 0.4, 1.2):
            leaf, major, minor = ellipse(canvas, item_x + 4.5 * np.sin(angle), item_y + 1 - 2 * np.cos(angle), 2.2, 4.2, angle)
            canvas.paint(leaf, to_ramp(0.55 - 0.3 * major - 0.15 * (angle > 0), RAMPS["fen_cool"]), normal=UP, height=foot - item_y + 4)
            outline(canvas, leaf)
        curd, major, minor = ellipse(canvas, item_x, item_y, 4.2, 3.2)
        grain = ((canvas.xs * 3 + canvas.ys * 5) % 4 == 0)
        canvas.paint(curd, to_ramp(0.75 - 0.3 * (major + minor) / 2 + 0.1 * grain - 0.05 * index, RAMPS["chalk_warm"]), normal=UP, height=foot - item_y + 5)
        outline(canvas, curd)
    wood = RAMPS["wood"]
    front = box(canvas, x0, foot - 7, x0 + width, foot + 3)
    slat = (canvas.ys - (foot - 7)) % 4
    post = front & ((canvas.xs <= x0 + 1) | (canvas.xs >= x0 + width - 1))
    grain = 0.22 * (noise_2d(canvas, 6, 1, 31) - 0.5)
    canvas.paint(front, to_ramp(0.72 + 0.14 * (slat == 0) - 0.12 * (slat == 2) + grain - 0.12 * (canvas.xs > x0 + width / 2), wood), normal=FACADE, height=6)
    canvas.paint(front & (slat == 3) & ~post, wood[0])
    canvas.paint(post, to_ramp(0.42 + 0.12 * (canvas.xs == x0) + 0.6 * grain, wood))
    canvas.paint(box(canvas, x0, foot - 8, x0 + width, foot - 8), wood[4], normal=UP, height=7)
    for nail_y in (foot - 6, foot - 2, foot + 2):
        for nail_x in (x0 + 1, x0 + width - 1):
            dot(canvas, nail_x, nail_y, RAMPS["slate"][5])
    canvas.paint(box(canvas, x0 + 6, foot - 3, x0 + 11, foot - 1), RAMPS["whitewash"][5])
    canvas.paint(box(canvas, x0 + 7, foot - 2, x0 + 10, foot - 2), RAMPS["shutter_blue"][1])
    outline(canvas, front | box(canvas, x0, foot - 8, x0 + width, foot - 8))


def gable_date(canvas, text, centre, top):
    """La date en briques claires vernissées en haut d'un pignon (« la date est inscrite en haut du pignon », recherche,
    section 2)."""
    letters(canvas, text, centre - text_width(text) // 2, top, RAMPS["brick_yellow"][6])


# Les deux abris de parcelle (les potagers) : 3 m sur 2,5, une seule pièce (recherche, section 2).

BRICK_WALL, BRICK_RISE = 46, 30          # l'abri de brique : son mur sud et la montée de son pignon, en points
BRICK_STACK = (78, 88, 44)               # sa souche sur le pan est : x0, x1 et le haut, en points dans l'image


def draw_shelter_brick(canvas):
    """L'abri de brique rouge-orangé : pignon sur le sud, pannes rouges, souche qui fume, la date en fer, porte de planches
    verte, petite fenêtre, la tonne à eau de pluie et un pot de géranium."""
    lot = lot_of("marsh_shelter_brick", SHELTER_IMAGE)
    rng = np.random.default_rng(701)
    x0, x1 = lot.west + 4, lot.east - 5
    stack_x0, stack_x1, stack_top = BRICK_STACK

    def on_roof(rake):
        chimney_stack(canvas, stack_x0, stack_x1, stack_top, rake - 58 + 1, 701, "brick_rose")

    wall, _, _ = gable_front(canvas, x0, x1, lot.foot, BRICK_WALL, BRICK_RISE, lot.depth, "roof_tile", 701,
                                   lambda mask: brick_wall(canvas, mask, lot.foot, x0, x1, "brick_rose", 702), before_wall=on_roof)
    canvas.paint(wall & (canvas.ys >= lot.foot - 6), to_ramp(0.36 - 0.2 * ((canvas.xs - x0) / (x1 - x0) - 0.5), RAMPS["tar"]))  # le pied goudronné
    canvas.paint(wall & (canvas.ys == lot.foot - 6), RAMPS["tar"][3])
    gable_date(canvas, "1887", (x0 + x1 + 1) // 2, int(lot.foot - BRICK_WALL - BRICK_RISE * 0.45))
    plank_door(canvas, lot.door, lot.foot, 18, 38, "shutter_green", 703)
    glass = cabin_window(canvas, x0 + 9, lot.foot - 36, x0 + 24, lot.foot - 22, "whitewash", 704)
    parts.shutter_panel(canvas, x0 + 25, lot.foot - 36, lot.foot - 22, RAMPS["shutter_green"], "right", glass)
    barrel(canvas, x1 - 6, lot.foot + 5, 6, 15)
    canvas.paint(box(canvas, x1 - 3, lot.foot - BRICK_WALL + 2, x1 - 2, lot.foot - 10), RAMPS["slate"][3])     # la descente qui remplit la tonne
    pot_plant(canvas, lot.door - 17, lot.foot + 6, "geranium", rng)
    finish(canvas, [(x1 - 5, lot.foot + 5, 8, 2)])


PLANK_FRONT, PLANK_BACK = 60, 40         # l'abri de planches : ses murs sud et nord, en points


def draw_shelter_planks(canvas):
    """L'abri de planches à clins brun-roux : toit d'une seule pente en carton goudronné, haut sur la porte, deux briques
    qui le tiennent, une pièce neuve ; porte de planches, la bêche, le louchet et la houe contre le mur, un cageot de
    choux-fleurs, la petite lucarne grillagée."""
    lot = lot_of("marsh_shelter_planks", SHELTER_IMAGE)
    rng = np.random.default_rng(711)
    x0, x1 = lot.west + 4, lot.east - 5
    wall = box(canvas, x0, lot.foot - PLANK_FRONT, x1, lot.foot - 1)
    clapboard_wall(canvas, wall, lot.foot, x0, x1, "sandstone_rust", 712, peel=0.22, bare="sandstone")
    posts = wall & ((canvas.xs <= x0 + 2) | (canvas.xs >= x1 - 2))
    canvas.paint(posts, to_ramp(0.5 + 0.2 * (canvas.xs <= x0 + 1) - 0.14 * (canvas.xs >= x1 - 1), RAMPS["oak"]))   # les poteaux d'angle
    roof = lean_to_roof(canvas, x0, x1, lot.foot, PLANK_FRONT, PLANK_BACK, lot.depth, "felt", 713, wall_mask=wall)
    patch = box(canvas, x0 + 50, lot.foot - 118, x0 + 69, lot.foot - 104) & roof            # la pièce de carton neuf
    canvas.paint(patch, to_ramp(0.55 + 0.25 * (canvas.ys == lot.foot - 118) + 0.05 * (canvas.dither - 0.5), RAMPS["slate"]))
    canvas.paint(patch & ((canvas.xs - x0 - 50) % 6 == 2) & ((canvas.ys == lot.foot - 117) | (canvas.ys == lot.foot - 105)), RAMPS["iron"][2])
    outline(canvas, patch)
    for brick_x, brick_y in ((x0 + 12, lot.foot - 106), (x1 - 20, lot.foot - 128)):           # les briques qui le tiennent
        block = box(canvas, brick_x, brick_y, brick_x + 8, brick_y + 4)
        canvas.paint(block, to_ramp(0.78 - 0.45 * (canvas.ys > brick_y + 1) - 0.1 * (canvas.xs > brick_x + 5), RAMPS["brick"]), normal=UP, height=PLANK_FRONT)
        outline(canvas, block)
    moss = roof & (fbm(canvas, 6, 6, 714) > 0.68) & (canvas.ys < lot.foot - 110)
    canvas.paint(moss, to_ramp(0.5 + 0.3 * (noise_2d(canvas, 1, 1, 715) - 0.5), RAMPS["moss_wool"]))
    vent = box(canvas, x1 - 22, lot.foot - 52, x1 - 9, lot.foot - 43)                       # la lucarne grillagée
    canvas.paint(vent, to_ramp(0.25 + 0.2 * ((canvas.xs + canvas.ys) % 3 == 0), RAMPS["cave_dark"]))
    canvas.paint(vent & (((canvas.xs - canvas.ys) % 3 == 0) | ((canvas.xs + canvas.ys) % 3 == 0)), RAMPS["iron"][2])
    frame = box(canvas, x1 - 24, lot.foot - 54, x1 - 7, lot.foot - 41) & ~vent
    canvas.paint(frame, to_ramp(0.66 - 0.25 * (canvas.xs > x1 - 15), RAMPS["oak"]), normal=FACADE)
    outline(canvas, frame | vent)
    plank_door(canvas, lot.door, lot.foot, 18, 40, "oak", 716, frame="wood", step="plank")
    tool(canvas, "spade", x0 + 9, lot.foot + 2, x0 + 15, lot.foot - 36)
    tool(canvas, "louchet", x0 + 19, lot.foot + 3, x0 + 24, lot.foot - 40)
    tool(canvas, "hoe", x1 - 4, lot.foot + 2, x1 - 9, lot.foot - 38)
    cauliflower_crate(canvas, lot.door + 12, lot.foot + 3, rng)
    finish(canvas, [(lot.door + 22, lot.foot + 4, 11, 2)])


PIECES = [
    construction_piece("marsh_shelter_brick", SHELTER_IMAGE, draw_shelter_brick,
                       smoke=(at_lot(lot_of("marsh_shelter_brick", SHELTER_IMAGE), (BRICK_STACK[0] + BRICK_STACK[1]) // 2 + 0.5, BRICK_STACK[2] - 8),)),
    construction_piece("marsh_shelter_planks", SHELTER_IMAGE, draw_shelter_planks),
]
