"""Le générateur des bâtiments du marais (lot 6, D31) : seize bâtiments à deux niveaux, chacun un jeu de réglages
(MarshHouse) ; les grandes formes suivent des règles fixes, les métiers sont peints par pieces/marsh_houses.py.

Vue en trois quarts (charte) : façade sud de face, toit vu d'en haut, image plus haute que l'emprise de RISE cases
(deux niveaux sous la gouttière, au lieu d'un et demi sur la côte). Quatre façons de tourner un bâtiment vers la rue :
- « gable » : pignon à gradins sur la rue, faîte nord-sud (le pan ouest éclairé, le pan est à l'ombre) ;
- « curved » : pignon chantourné (à volutes), même toit ;
- « pointed » : pignon nu et raide, rampant de pierre (la chapelle) ;
- « eaves » : gouttière sur la rue, faîte est-ouest ; on voit le grand pan sud et une bande du pan nord.
Chaque point porte sa normale et sa hauteur au-dessus du sol (D11) : axes x est, y sud, z ciel (charter.py).
"""
from typing import Callable, NamedTuple, Optional
import numpy as np
from kit import house_parts as parts
from kit import marsh_house_parts as bits
from kit.canvas import darken, fbm, grow, noise_2d, outline, shift, to_ramp, to_ramps
from kit.charter import CELL, RAMPS
from kit.flemish_house import chimney, roof_surface, wall as wash_wall

RELIEF_TOP = 255                                   # la plus grande hauteur que porte le relief (kit/canvas.py)
RISE = 3                  # cases de mur et de toit au-dessus de l'emprise
GROUND = 54               # hauteur du rez-de-chaussée, du pied au cordon, en points
UPPER = 44                # hauteur de l'étage, du cordon à la gouttière
FOOT = 8                  # le pied de la façade, en points au-dessus du bas de l'image
EAVES_TOP = 4             # le haut du toit d'une maison en gouttière sur la rue, en points
GABLE_CHIMNEY_TOP = 12    # le haut d'une souche sur un pignon, en points
BRICKS = ("brick", "brick_yellow", "brick_rose")
LEFT_NORMAL, RIGHT_NORMAL = np.array([-0.507, 0.0, 0.862]), np.array([0.507, 0.0, 0.862])


class MarshHouse(NamedTuple):
    width: int                         # emprise, en cases (celle de la carte)
    depth: int
    door_col: int                      # colonne de la porte dans l'emprise (la porte de la carte)
    front: str = "eaves"               # gable, curved, pointed, eaves
    roof: str = "roof_tile"            # roof_tile, slate, glazed, thatch, tarred
    wall: str = "brick"                # brick, brick_yellow, brick_rose, un badigeon (whitewash, wash_ochre), planks, chalk
    upper_wall: str = ""               # l'étage d'une autre matière : timber (colombage), planks
    ground: tuple = ()                 # le rez-de-chaussée : (genre, centre en cases, réglages…)
    upper: tuple = ()                  # l'étage : (genre, centre en cases)
    shutters: str = ""                 # rampe des volets (vide : sans volets)
    flowers: str = ""                  # rampe des fleurs des jardinières
    door: str = "shutter_green"        # rampe de la porte et des boiseries
    curtain: str = "whitewash"         # le rideau des fenêtres : brise-bise (whitewash) ou une rampe de tenture
    chimneys: tuple = ()               # centres des souches, en cases
    storeys: int = 2
    wall_height: int = 0               # une autre hauteur de mur, en points (une halle, une chapelle)
    dormers: tuple = ()                # lucarnes d'un toit à gouttière, centres en cases
    skylights: tuple = ()              # tabatières (châssis de toit vitrés) d'un toit à gouttière, centres en cases
    seed: int = 1
    extra: Optional[Callable] = None   # extra(canvas, geo, rng) : le métier (enseigne, étalage, clocher…)
    lamp: Optional[tuple] = None       # la lanterne, en cases depuis le bord ouest et le pied (négatif : au-dessus)


class Geo(NamedTuple):
    foot: int
    x0: int
    x1: int
    eave: int                          # le haut du mur de façade
    floor: int                         # le cordon entre les deux niveaux
    mid: float
    wall: np.ndarray                   # le masque du mur de façade (pignon compris)
    roof: np.ndarray
    ridge: int                         # le faîtage (gouttière) ou le sommet du pignon
    door: int                          # l'axe de la porte de la carte, en points


def image_cells(spec):
    return spec.width, spec.depth + RISE


def anchor_y(spec):
    return spec.depth + RISE - FOOT / CELL


def eaves_ridge(spec):
    """Le faîtage d'un toit en gouttière sur la rue, en points depuis le haut de l'image."""
    eave = image_cells(spec)[1] * CELL - FOOT - wall_height(spec)
    return round(eave - (eave - EAVES_TOP) * 0.8)


def chimney_top(spec):
    """Le haut d'une souche (sous son chaperon), en points depuis le haut de l'image : le même pour toutes les souches
    d'une maison."""
    return eaves_ridge(spec) - 14 if spec.front == "eaves" else GABLE_CHIMNEY_TOP


def smoke_vents(spec):
    """Les bouches des cheminées (D31), d'où le moteur fait monter la fumée : en cases depuis le bord ouest et le pied
    de la façade (négatif : au-dessus), comme la lanterne. La bouche est le haut du conduit, au-dessus du chaperon."""
    foot = image_cells(spec)[1] * CELL - FOOT
    return tuple((int(stack * CELL) / CELL, (chimney_top(spec) - 7 - foot) / CELL) for stack in spec.chimneys)


def door_axis(spec):
    """L'axe de la porte, en points : le milieu de sa colonne sur la carte (la porte du plan, jamais recopiée)."""
    return spec.door_col * CELL + CELL // 2


def wall_height(spec):
    return spec.wall_height or GROUND + UPPER * (spec.storeys - 1)


def brick_wall(canvas, mask, foot, x0, x1, ramp_name, seed):
    """La brique en appareil flamand (une boutisse, une panneresse), joints creux, briques une à une nuancées, quelques
    briques plus cuites (sombres) et plus pâles ; plus sombre vers l'est (le contre-jour est peint clair : charte)."""
    up = foot - 1 - canvas.ys
    course = (up // 4).astype(int)
    pos = ((canvas.xs - x0 + 6 * (course % 2)) % 12).astype(int)
    header = pos >= 8
    bed_joint, head_joint = up % 4 == 3, (pos == 7) | (pos == 11)
    brick_id = course * 40 + ((canvas.xs - x0 + 6 * (course % 2)) // 12).astype(int) * 2 + header
    tones = np.random.default_rng(seed).uniform(-0.1, 0.1, 4000)
    tone = tones[brick_id % 4000]
    burnt = np.random.default_rng(seed + 1).uniform(0, 1, 4000)[brick_id % 4000] > 0.93
    across = (canvas.xs - x0) / max(x1 - x0, 1)
    value = 0.6 + tone - 0.07 * header - 0.12 * (across - 0.5) + 0.06 * (fbm(canvas, 20, 20, seed) - 0.5) - 0.22 * burnt
    value = value + 0.08 * (~bed_joint & ~head_joint & (up % 4 == 2) & (tone > 0.02))
    canvas.paint(mask, to_ramp(value, RAMPS[ramp_name]), normal=parts.FACADE_NORMAL, height=up + 1)
    mortar = RAMPS["chalk_warm"]
    canvas.paint(mask & bed_joint, to_ramp(0.5 - 0.15 * (across - 0.5) + 0.1 * (noise_2d(canvas, 9, 1, seed) - 0.5), mortar))
    canvas.paint(mask & head_joint & ~bed_joint, mortar[2])
    soot = mask & (fbm(canvas, 7, 5, seed + 8) > 0.74)                                 # les coulures et la patine
    darken(canvas, soot, (0.86, 0.84, 0.92))
    damp = mask & (up < 20) & (fbm(canvas, 6, 3, seed + 6) * 22 > up)
    darken(canvas, damp, (0.85, 0.88, 0.93))


def plank_wall(canvas, mask, foot, x0, x1, seed, ramp="tar"):
    """Le bardage de planches à recouvrement, goudronné noir-bleu (le fumoir, le chantier) : chaque planche jette son
    ombre sur la suivante, le goudron luit par plaques, les clous en ligne, des planches plus neuves."""
    up = foot - 1 - canvas.ys
    board = (up // 7).astype(int)
    local = (up % 7).astype(int)
    tone = np.random.default_rng(seed).uniform(-0.08, 0.08, 400)[board % 400]
    across = (canvas.xs - x0) / max(x1 - x0, 1)
    value = 0.5 + tone + np.array([-0.3, -0.1, 0.0, 0.05, 0.08, 0.1, 0.14])[local] - 0.12 * (across - 0.5)
    value = value + 0.1 * (fbm(canvas, 30, 4, seed + 2) > 0.66) + 0.05 * (noise_2d(canvas, 12, 1, seed + 3) - 0.5)
    canvas.paint(mask, to_ramp(value, RAMPS[ramp]), normal=parts.FACADE_NORMAL, height=up + 1)
    nails = mask & (local == 5) & ((canvas.xs - x0) % 32 == 3)
    canvas.paint(nails, RAMPS["iron"][2])
    newer = mask & (np.random.default_rng(seed + 4).uniform(0, 1, 400)[board % 400] > 0.88) & (local > 0)
    canvas.paint(newer, to_ramp(0.55 + 0.04 * local - 0.12 * (across - 0.5), RAMPS["wood"]))


def stone_wall(canvas, mask, foot, x0, x1, seed):
    """La pierre blanche de taille (craie et grès de la chapelle) : assises réglées, blocs nuancés, joints fins, lichens
    et pluie sur les blocs du haut."""
    up = foot - 1 - canvas.ys
    course = (up // 10).astype(int)
    pos = ((canvas.xs - x0 + 9 * (course % 2)) % 18).astype(int)
    block = course * 30 + ((canvas.xs - x0 + 9 * (course % 2)) // 18).astype(int)
    tone = np.random.default_rng(seed).uniform(-0.09, 0.09, 3000)[block % 3000]
    across = (canvas.xs - x0) / max(x1 - x0, 1)
    joint = (up % 10 == 9) | (pos == 17)
    value = 0.72 + tone - 0.12 * (across - 0.5) + 0.06 * (fbm(canvas, 14, 14, seed + 1) - 0.5) + 0.06 * ((up % 10) == 8) - 0.05 * (pos == 0)
    canvas.paint(mask, to_ramp(value - 0.22 * joint, RAMPS["chalk_warm"]), normal=parts.FACADE_NORMAL, height=up + 1)
    lichen = mask & (fbm(canvas, 8, 8, seed + 3) > 0.74)
    canvas.paint(lichen & (noise_2d(canvas, 1, 1, seed + 5) > 0.5), RAMPS["gorse"][1])
    canvas.paint(lichen & (noise_2d(canvas, 1, 1, seed + 5) <= 0.5) & (noise_2d(canvas, 1, 1, seed + 6) > 0.6), RAMPS["silt"][4])
    darken(canvas, mask & (up < 16) & (fbm(canvas, 6, 3, seed + 6) * 18 > up), (0.84, 0.88, 0.9))


def timber_frame(canvas, mask, foot, x0, x1, top, bottom, seed):
    """Le colombage : poteaux, sablières et écharpes de chêne sombre, torchis crème entre eux, chevilles."""
    oak = RAMPS["oak"]
    wash_wall(canvas, mask, foot, x0, x1, "linen", seed)
    span = x1 - x0
    posts = np.zeros(mask.shape, bool)
    for index in range(int(span // 22) + 2):
        post_x = x0 + round(index * span / max(1, round(span / 22)))
        posts |= (np.abs(canvas.xs - post_x) <= 1)
    rails = (np.abs(canvas.ys - top) <= 1) | (np.abs(canvas.ys - bottom) <= 1) | (np.abs(canvas.ys - (top + bottom) // 2) <= 0)
    braces = np.zeros_like(posts)
    for index in range(int(span // 44) + 1):
        left = x0 + index * 44
        rise = (canvas.ys - top) / max(bottom - top, 1)
        braces |= (np.abs(canvas.xs - (left + 4 + rise * 18)) <= 1) & (canvas.ys > top) & (canvas.ys < bottom)
    beams = mask & (posts | rails | braces) & (canvas.ys >= top - 1) & (canvas.ys <= bottom + 1)
    value = 0.4 + 0.1 * (noise_2d(canvas, 1, 6, seed) - 0.5) - 0.12 * ((canvas.xs - x0) / max(span, 1) - 0.5)
    canvas.paint(beams, to_ramp(value, oak), normal=parts.FACADE_NORMAL)
    canvas.paint(beams & ~shift(beams, 1, 0), oak[3])
    canvas.paint(shift(beams, -1, 0) & mask & ~beams, RAMPS["linen"][2])
    pegs = beams & rails & ((canvas.xs - x0) % 22 == 3)
    canvas.paint(pegs, oak[5])


def paint_wall(canvas, mask, foot, x0, x1, material, seed):
    if material in BRICKS:
        brick_wall(canvas, mask, foot, x0, x1, material, seed)
    elif material == "planks":
        plank_wall(canvas, mask, foot, x0, x1, seed)
    elif material == "chalk":
        stone_wall(canvas, mask, foot, x0, x1, seed)
    else:
        wash_wall(canvas, mask, foot, x0, x1, material, seed)


def thatch_surface(canvas, mask, across, along, base, seed, normal, height):
    """Le chaume des maisons du marais : roseau peigné en couches (une ombre à chaque rang), brins clairs, mousse
    et joubarbe par plaques, plus sombre et plus vert vers le bas."""
    combed = noise_2d(canvas, 1, 7, seed) - 0.5
    layer = (across % 10)
    age = fbm(canvas, 26, 18, seed + 1)
    value = base - 0.05 + 0.3 * combed + 0.14 * (layer > 7) - 0.24 * (layer < 1.5) + 0.08 * (age - 0.5)
    canvas.paint(mask, to_ramps(value, [RAMPS["straw"], RAMPS["wrack_brown"]], np.clip((age - 0.45) * 2.2, 0, 1), steps=4),
                 normal=normal, height=height)
    strands = mask & (noise_2d(canvas, 1, 4, seed + 2) > 0.8) & (layer > 2)
    canvas.paint(strands, RAMPS["straw"][-1])
    low = np.clip(across / 40, 0, 1) < 0.5                                       # la mousse menue, vers le bas du pan
    moss = mask & low & (fbm(canvas, 5, 5, seed + 3) > 0.7) & (noise_2d(canvas, 2, 2, seed + 4) > 0.45)
    canvas.paint(moss, to_ramp(0.45 + 0.35 * combed, RAMPS["moss_wool"]))


def tarred_surface(canvas, mask, across, along, base, seed, normal, height):
    """Le carton bitumé tendu sur liteaux (le chantier) : bandes noires luisantes, couvre-joints, pointes."""
    strip = (along % 22)
    sheen = fbm(canvas, 30, 22, seed)
    value = base * 0.6 + 0.12 + 0.14 * (sheen - 0.5) + 0.18 * (strip > 18) - 0.12 * (strip < 3)
    canvas.paint(mask, to_ramp(value, RAMPS["slate"]), normal=normal, height=height)
    canvas.paint(mask & (strip >= 20) & (strip < 22), RAMPS["slate"][3])                # les couvre-joints
    canvas.paint(mask & (strip == 22 - 1) & (across % 6 < 1), RAMPS["iron"][2])        # les pointes
    canvas.paint(mask & (across % 30 < 1), RAMPS["slate"][1])


def cover(canvas, mask, across, along, base, spec, seed, normal, height):
    if spec.roof == "thatch":
        thatch_surface(canvas, mask, across, along, base, seed, normal, height)
    elif spec.roof == "tarred":
        tarred_surface(canvas, mask, across, along, base, seed, normal, height)
    else:
        roof_surface(canvas, mask, across, along, base, spec.roof, seed, normal, height)
        tile = (np.floor(along / 7) + 97 * np.floor(across / 9)).astype(int)
        pick = np.random.default_rng(seed + 31).uniform(0, 1, 9973)[tile % 9973]
        darken(canvas, mask & (pick > 0.975), (1.14, 1.1, 1.04))
        darken(canvas, mask & (pick < 0.02), (0.82, 0.8, 0.88))


def roof_ramp(spec):
    return RAMPS["straw"] if spec.roof == "thatch" else RAMPS["tar"] if spec.roof == "tarred" else RAMPS[spec.roof]


def cordon(canvas, wall_mask, y, x0, x1):
    """Le cordon de pierre blanche qui marque l'étage."""
    white = RAMPS["whitewash"]
    band = wall_mask & (canvas.xs >= x0) & (canvas.xs <= x1)
    canvas.paint(band & (canvas.ys == y - 1), white[6], normal=parts.UP)
    canvas.paint(band & (canvas.ys == y), white[5])
    canvas.paint(band & (canvas.ys == y + 1), white[3])
    darken(canvas, band & (canvas.ys == y + 2))


def gable_outline(spec, canvas, geo_base):
    """Le haut du pignon pour chaque colonne : à gradins, chantourné (volutes) ou nu (pointu)."""
    foot, x0, x1, eave = geo_base
    mid, half = (x0 + x1) / 2, (x1 - x0) / 2
    distance = np.minimum(canvas.xs - x0, x1 - canvas.xs)
    if spec.front == "gable":
        steps = 4 if spec.width <= 6 else 5
        rise = round(half * 0.62)
        step_w, step_rise = (half - 8) / steps, rise / (steps + 1)
        index = np.floor(distance / step_w)
        top = np.where(index >= steps, eave - step_rise * (steps + 1), eave - step_rise * (index + 1))
        return top, rise
    if spec.front == "curved":
        rise = round(half * 0.95)
        neck = round(half * 0.3)                                       # la demi-largeur du cou, droit, sous le fronton
        side = half - neck
        shoulder, scroll_top = eave - 5, eave - round(rise * 0.5)
        reach = np.clip(distance / max(side, 1), 0, 1)
        concave = 1 - np.sqrt(np.clip(1 - reach ** 2, 0, 1))                # la volute : lente au bord, raide contre le cou
        top = shoulder - (shoulder - scroll_top) * concave
        crown = np.sqrt(np.clip(1 - ((canvas.xs + 0.5 - mid) / (neck + 0.5)) ** 2, 0, 1))
        top = np.where(distance >= side, eave - rise + neck - neck * crown, top)
        return top, rise
    rise = round(half * 1.05)                                          # pointu : la chapelle
    return eave - rise * np.clip(distance / half, 0, 1) - 2, rise


def draw_gable_front(canvas, spec, rng):
    foot, x0, x1 = canvas.height_px - FOOT, 5, canvas.width_px - 6
    mid, half = (x0 + x1) / 2, (x1 - x0) / 2
    eave = foot - wall_height(spec)
    top, rise = gable_outline(spec, canvas, (foot, x0, x1, eave))
    peak = eave - rise
    inside = (canvas.xs >= x0) & (canvas.xs <= x1)
    distance = np.minimum(canvas.xs - x0, x1 - canvas.xs)
    rake = eave - rise * distance / half
    depth_v = rake - canvas.ys
    wall_mask = inside & (canvas.ys >= top) & (canvas.ys < foot)
    # Pignon chantourné : le creux des volutes descend sous la ligne du toit ; on y voit le toit, pas un vide.
    roof = inside & ((depth_v > -2) | (spec.front == "curved") & (canvas.ys < top)) & (canvas.ys >= 3) & ~wall_mask
    left = canvas.xs < mid
    normal = np.where(left[..., None], LEFT_NORMAL, RIGHT_NORMAL)
    cover(canvas, roof, np.abs(canvas.xs + 0.5 - mid), depth_v, np.where(left, 0.66, 0.4), spec, spec.seed, normal, foot - rake)
    ramp = roof_ramp(spec)
    offset = (canvas.xs + 0.5 - mid) / 3
    canvas.paint(roof & (np.abs(offset) < 1), to_ramp(0.5 - 0.35 * offset + np.where(np.floor(depth_v) % 9 == 0, -0.25, 0), ramp), normal=parts.UP)
    slate = RAMPS["slate"]
    canvas.paint(roof & (canvas.xs <= x0 + 1), slate[4])
    canvas.paint(roof & (canvas.xs >= x1 - 1), slate[2])
    for stack in spec.chimneys:
        stack_x = int(stack * CELL) - 6
        chimney(canvas, stack_x, stack_x + 11, chimney_top(spec), chimney_top(spec) + 18, foot - peak + 6, roof)
    canvas.paint(roof & grow(wall_mask) & ~wall_mask, ramp[1])
    lower = wall_mask & (canvas.ys >= eave)
    gable = wall_mask & (canvas.ys < eave)
    paint_wall(canvas, lower, foot, x0, x1, spec.wall, spec.seed)
    if spec.upper_wall == "timber":
        timber_frame(canvas, wall_mask & (canvas.ys < foot - GROUND), foot, x0, x1, eave, foot - GROUND, spec.seed)
        paint_wall(canvas, gable, foot, x0, x1, spec.wall if spec.wall != "planks" else "brick", spec.seed + 3)
    else:
        paint_wall(canvas, gable, foot, x0, x1, spec.wall, spec.seed)
    white = RAMPS["whitewash"] if spec.wall != "chalk" else RAMPS["chalk"]
    coping = wall_mask & ~shift(wall_mask, 0, 1)                                    # les chaperons du pignon
    canvas.paint(coping, white[6], normal=parts.UP)
    canvas.paint(shift(coping, 0, -1) & wall_mask & ~coping, white[4])
    darken(canvas, shift(coping, 0, -2) & wall_mask & ~coping & ~shift(coping, 0, -1))
    riser_left = wall_mask & left & ~shift(wall_mask, 0, 1) & (canvas.ys < eave - 1)
    riser_right = wall_mask & ~left & ~shift(wall_mask, 0, -1) & (canvas.ys < eave - 1) & (canvas.ys > peak + 1)
    canvas.paint(riser_left & ~coping, white[5])
    canvas.paint(riser_right & ~coping, white[2])
    if spec.front != "pointed":
        bits_finial(canvas, int(mid), int(top[:, int(mid)].min() if np.ndim(top) else peak))
    if spec.front == "curved":                                                      # les enroulements des volutes
        neck = round(half * 0.3)
        scroll_top = eave - round(rise * 0.5)
        for curl_x in (mid - (half - neck) - 1, mid + (half - neck) + 1):
            volute(canvas, curl_x, scroll_top + 3, curl_x < mid)
        for shoulder_x in (x0 + 3, x1 - 3):
            bits_finial(canvas, int(shoulder_x), eave - 5)
    if spec.storeys > 1:
        cordon(canvas, wall_mask, foot - GROUND, x0, x1)
    cordon(canvas, wall_mask, eave, x0, x1)
    plinth(canvas, wall_mask, foot, x0, x1)
    return Geo(foot, x0, x1, eave, foot - GROUND, mid, wall_mask, roof, int(peak), door_axis(spec))


def bits_finial(canvas, x, y):
    """L'épi du sommet du pignon : une boule de pierre sur sa base."""
    white = RAMPS["whitewash"]
    ball = np.hypot(canvas.xs + 0.5 - x - 0.5, canvas.ys + 0.5 - (y - 4)) < 2.6
    canvas.paint(ball, to_ramp(0.9 - 0.4 * (canvas.xs > x), white), normal=parts.UP)
    canvas.paint(parts.box(canvas, x - 2, y - 1, x + 2, y), white[4])
    outline(canvas, ball)


def volute(canvas, x, y, left):
    """L'enroulement de pierre d'une volute de pignon : une spirale d'un tour et demi, éclairée à gauche."""
    angle = np.arctan2(canvas.ys + 0.5 - y, canvas.xs + 0.5 - x)
    distance = np.hypot(canvas.xs + 0.5 - x, canvas.ys + 0.5 - y)
    turn = (angle + np.pi) / (2 * np.pi)
    spiral = (distance <= 4.2) & (np.abs(distance - (1.2 + 2.6 * turn)) < 0.9)
    disc = distance <= 4.4
    canvas.paint(disc, RAMPS["whitewash"][3 if not left else 4], normal=parts.FACADE_NORMAL)
    canvas.paint(spiral, RAMPS["whitewash"][6 if left else 5])
    outline(canvas, disc)


def roof_window(canvas, x, y, height):
    """Une tabatière : châssis de fonte posé à plat dans le pan, vitre qui renvoie le ciel, bavette de plomb."""
    frame = parts.box(canvas, x - 6, y - 7, x + 5, y + 6)
    canvas.paint(frame, to_ramp(0.55 - 0.25 * (canvas.xs > x), RAMPS["slate"]), normal=np.array([0.0, 0.5, 0.866]), height=height)
    glass = parts.box(canvas, x - 4, y - 5, x + 3, y + 3)
    canvas.paint(glass, to_ramp(0.75 - 0.5 * (canvas.ys - y + 5) / 8 + 0.25 * ((canvas.xs - canvas.ys) % 7 < 2), RAMPS["glass"]))
    canvas.paint(glass & (np.abs(canvas.xs + 0.5 - x) < 0.6), RAMPS["slate"][2])
    canvas.paint(parts.box(canvas, x - 7, y + 6, x + 6, y + 7), RAMPS["silt"][3])
    darken(canvas, parts.box(canvas, x + 6, y - 5, x + 8, y + 7) & ~frame)
    outline(canvas, frame)


def plinth(canvas, wall_mask, foot, x0, x1):
    """Le soubassement goudronné (le pied des murs du marais, qui ont les pieds dans l'humidité)."""
    tar = RAMPS["tar"]
    band = wall_mask & (canvas.ys >= foot - 8)
    across = (canvas.xs - x0) / max(x1 - x0, 1)
    canvas.paint(band, to_ramp(0.42 - 0.2 * (across - 0.5) + 0.12 * (noise_2d(canvas, 4, 2, 6) - 0.5), tar))
    canvas.paint(band & (canvas.ys == foot - 8), tar[3])
    canvas.paint(band & (canvas.ys == foot - 7), tar[2])


def draw_eaves_front(canvas, spec, rng):
    foot, x0, x1 = canvas.height_px - FOOT, 5, canvas.width_px - 6
    mid = (x0 + x1) / 2
    eave, top = foot - wall_height(spec), EAVES_TOP
    ridge = eaves_ridge(spec)
    rise = (eave - top) * 0.8 * 0.4
    wall_mask = (canvas.xs >= x0) & (canvas.xs <= x1) & (canvas.ys >= eave) & (canvas.ys < foot)
    paint_wall(canvas, wall_mask, foot, x0, x1, spec.wall, spec.seed)
    if spec.upper_wall == "timber":
        timber_frame(canvas, wall_mask & (canvas.ys < foot - GROUND), foot, x0, x1, eave, foot - GROUND, spec.seed)
    elif spec.upper_wall:
        paint_wall(canvas, wall_mask & (canvas.ys < foot - GROUND), foot, x0, x1, spec.upper_wall, spec.seed + 2)
    if spec.storeys > 1:
        cordon(canvas, wall_mask, foot - GROUND, x0, x1)
    plinth(canvas, wall_mask, foot, x0, x1)
    span = (canvas.xs >= x0 - 3) & (canvas.xs <= x1 + 3)
    south = span & (canvas.ys >= ridge) & (canvas.ys < eave + 3)
    north = span & (canvas.ys >= top) & (canvas.ys < ridge)
    south_height = foot - eave + (eave - canvas.ys) * rise / max(eave - ridge, 1)
    north_height = foot - eave + rise - (ridge - canvas.ys) * rise / max(ridge - top, 1)
    cover(canvas, south, eave + 3 - canvas.ys, canvas.xs + 0.5, 0.5 - 0.1 * ((canvas.ys - ridge) / max(eave - ridge, 1)), spec, spec.seed,
          np.array([0.0, 0.5, 0.866]), south_height)
    cover(canvas, north, ridge - canvas.ys, canvas.xs + 0.5, 0.78, spec, spec.seed + 7, np.array([0.0, -0.5, 0.866]), north_height)
    ramp, slate = roof_ramp(spec), RAMPS["slate"]
    canvas.paint(span & (np.abs(canvas.ys - ridge) < 2), to_ramp(0.62 + 0.25 * (canvas.ys < ridge), ramp), normal=parts.UP)
    if spec.roof == "thatch":                                          # le faîtage de mottes, vert de joubarbe
        canvas.paint(span & (np.abs(canvas.ys - ridge) < 3), to_ramp(0.45 + 0.3 * (canvas.ys < ridge) + 0.1 * (noise_2d(canvas, 3, 1, 9) - 0.5), RAMPS["moss_wool"]), normal=parts.UP)
    else:
        canvas.paint(span & (canvas.ys >= eave + 1) & (canvas.ys <= eave + 2), slate[3])
        canvas.paint(span & (canvas.ys == eave + 2), slate[1])
    darken(canvas, wall_mask & (canvas.ys >= eave + 3) & (canvas.ys <= eave + 6))
    darken(canvas, south & ((canvas.xs == x0 - 3) | (canvas.xs == x1 + 3)))
    for skylight in spec.skylights:
        roof_window(canvas, int(skylight * CELL), int(ridge + (eave - ridge) * 0.42), foot - eave + rise * 0.6)
    for dormer in spec.dormers:
        draw_dormer(canvas, spec, int(dormer * CELL), eave, foot, south, rng)
    for stack in spec.chimneys:
        stack_x = int(stack * CELL) - 6
        chimney(canvas, stack_x, stack_x + 11, chimney_top(spec), ridge + 2, foot - eave + rise - 2, south | north)
    for anchor_x in (x0 + 10, x1 - 14):
        parts.wall_anchor(canvas, anchor_x, eave + 10)
    return Geo(foot, x0, x1, eave, foot - GROUND, mid, wall_mask, south | north, ridge, door_axis(spec))


def draw_dormer(canvas, spec, dormer_x, eave, foot, south, rng):
    """Une lucarne à fronton sur le pan sud : joues badigeonnées, fenêtre, petit toit du même matériau."""
    dormer_foot = eave - 8
    dormer_top = dormer_foot - 24
    cheeks = parts.box(canvas, dormer_x - 11, dormer_top, dormer_x + 10, dormer_foot)
    wash_wall(canvas, cheeks, dormer_foot + 1, dormer_x - 11, dormer_x + 10, "whitewash", spec.seed + 9)
    canvas.height[cheeks] += foot - dormer_foot
    bits.sash_window(canvas, dormer_x - 7, dormer_top + 4, dormer_x + 6, dormer_foot - 1, curtain=spec.curtain, rng=rng)
    ramp = roof_ramp(spec)
    gable = (canvas.ys >= dormer_top - 13) & (canvas.ys < dormer_top + 1) & (np.abs(canvas.xs + 0.5 - dormer_x) <= 14) & (
        np.abs(canvas.xs + 0.5 - dormer_x) <= (canvas.ys - dormer_top + 14) * 1.1)
    dormer_left = canvas.xs < dormer_x
    canvas.paint(gable, to_ramp(np.where(dormer_left, 0.68, 0.42) - 0.12 * ((np.abs(canvas.xs + 0.5 - dormer_x) % 4) < 1), ramp),
                 normal=np.where(dormer_left[..., None], LEFT_NORMAL, RIGHT_NORMAL), height=foot - dormer_foot + 30)
    canvas.paint(gable & (np.abs(canvas.xs + 0.5 - dormer_x) < 1.5), ramp[-2])
    darken(canvas, south & parts.box(canvas, dormer_x + 11, dormer_top - 6, dormer_x + 15, dormer_foot + 2) & ~cheeks & ~gable)
    outline(canvas, cheeks | gable)


def openings(canvas, spec, geo, rng):
    """Les baies, au rez-de-chaussée puis à l'étage, à leur place en cases ; la porte de la carte d'abord."""
    foot, eave = geo.foot, geo.eave
    for item in spec.ground:
        kind = item[0]
        centre = geo.door if kind in ("door", "carriage") else int(item[1] * CELL)
        options = item[1] if kind in ("door", "carriage") and len(item) > 1 else item[2] if len(item) > 2 else {}
        if kind == "door":
            bits.panel_door(canvas, centre, foot, options.get("ramp", spec.door), double=options.get("double", False),
                            steps=options.get("steps", 1), stone="chalk" if spec.wall == "chalk" else "whitewash")
        elif kind == "carriage":
            parts.carriage_door(canvas, centre, foot, options.get("ramp", spec.door))
        elif kind == "window":
            bits.sash_window(canvas, centre - 10, foot - 46, centre + 9, foot - 14, spec.shutters, spec.flowers, spec.curtain,
                             arched=options.get("arched", False), rng=rng, sway=options.get("sway", 0), loose=options.get("loose"))
        elif kind == "shop":
            left, right = int(item[1] * CELL), int(item[2] * CELL)
            options = item[3] if len(item) > 3 else {}
            bits.shopfront(canvas, left, right, foot, options.get("ramp", spec.door), options["goods"], rng, options.get("text"))
    upper_top = eave + 8 if spec.storeys > 1 else foot - 46
    for item in spec.upper:
        kind, centre = item[0], int(item[1] * CELL)
        options = item[2] if len(item) > 2 else {}                  # ce qui bouge à cette fenêtre (D33) : sway, loose
        if kind == "window":
            bits.sash_window(canvas, centre - 9, upper_top, centre + 8, geo.floor - 5, spec.shutters, spec.flowers, spec.curtain, rng=rng,
                             sway=options.get("sway", 0), loose=options.get("loose"))
        elif kind == "arched":
            bits.sash_window(canvas, centre - 9, upper_top - 2, centre + 8, geo.floor - 5, spec.shutters, "", spec.curtain, arched=True, rng=rng)
        elif kind == "small":
            bits.sash_window(canvas, centre - 7, upper_top + 4, centre + 6, geo.floor - 7, "", spec.flowers, spec.curtain, rng=rng)
        elif kind == "attic":
            bits.sash_window(canvas, centre - 8, eave - 30, centre + 7, eave - 6, "", "", spec.curtain, rng=rng)
        elif kind == "oculus":
            oculus(canvas, centre, eave - 22, 8)


def oculus(canvas, x, y, radius):
    """Un œil-de-bœuf : couronne de pierre, vitre ronde à croisillon."""
    distance = np.hypot(canvas.xs + 0.5 - x, canvas.ys + 0.5 - y)
    ring = distance <= radius
    canvas.paint(ring, to_ramp(0.85 - 0.35 * (canvas.xs > x), RAMPS["whitewash"]), normal=parts.FACADE_NORMAL)
    glass = distance <= radius - 2.5
    canvas.paint(glass, to_ramp(0.55 - 0.4 * (canvas.ys + 0.5 - y + radius) / (2 * radius) + 0.3 * ((canvas.xs - canvas.ys) % 6 < 1), RAMPS["glass"]))
    canvas.paint(glass & ((np.abs(canvas.xs + 0.5 - x) < 0.8) | (np.abs(canvas.ys + 0.5 - y) < 0.8)), RAMPS["whitewash"][5])
    outline(canvas, ring)


def draw_marsh_house(canvas, spec):
    rng = np.random.default_rng(spec.seed)
    geo = draw_marsh_body(canvas, spec, rng)
    dress_marsh_house(canvas, spec, geo, rng)
    return geo


def draw_marsh_body(canvas, spec, rng):
    """Le bâtiment sans son métier : murs, toit, baies, descente. Les images de ce qui bouge (D33) repartent d'une
    copie de ce corps, qu'elles ne repeignent pas (pieces/marsh_house_moves.py)."""
    geo = draw_eaves_front(canvas, spec, rng) if spec.front == "eaves" else draw_gable_front(canvas, spec, rng)
    openings(canvas, spec, geo, rng)
    parts.downpipe(canvas, geo.x1 - 2, geo.eave, geo.foot - 9, geo.wall)
    return geo


def dress_marsh_house(canvas, spec, geo, rng):
    """Le métier du bâtiment (extra), le cerne de sa silhouette et le plafond du relief."""
    if spec.extra:
        spec.extra(canvas, geo, rng)
    outline(canvas, canvas.rgba[..., 3] > 0)
    # Le haut d'une tour (le beffroi de la mairie, le clocher de la chapelle) monte plus haut que les 255 points que
    # porte le relief (kit/canvas.py) : il y plafonne, son ombre au sol reste celle d'une tour très haute.
    np.minimum(canvas.height, RELIEF_TOP, out=canvas.height)
