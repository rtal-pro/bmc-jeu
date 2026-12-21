"""Le vieux lavoir du marais (lot 7, coin H ; recherche, section 3 ; conception, « Les pièces ») : `marsh_washhouse`.

Un toit de tuiles flamandes à deux pans, vieux et un peu affaissé, posé sur quatre poteaux de chêne, ouvert sur les
côtés ; dessous, le bassin de pierre bleue que remplit une source claire : l'eau est si claire qu'on voit le fond,
les pierres du bassin et les galets, sous les reflets du ciel. Au bord nord, les pierres à laver inclinées vers l'eau
(on les voit de face) ; au bord sud, la margelle. Le battoir sur une pierre, un pain de savon, le baquet plein de
linge, une caisse à genoux, et du linge blanc étendu sur une perche entre les poteaux de devant. La source arrive à
l'ouest par un bec de pierre ; le trop-plein part au sud-est par une rigole.

Vue du jeu (charte) : un point à `z` points au-dessus du sol monte à l'écran de `z`. Les deux poteaux du fond sont
un peu rentrés pour qu'on les voie entre ceux de devant (on dessine, on ne calcule pas une perspective). Comme les
maisons du marais, on voit le grand pan sud du toit et une bande du pan nord.
"""
import numpy as np
from kit.canvas import darken, fbm, grow, noise_2d, outline, shift
from kit.charter import RAMPS
from kit.flemish_house import roof_surface
from kit.house_parts import FACADE_NORMAL, UP, box, dot
from kit.strokes import bezier, ellipse, segment
from pieces.marsh_landmarks import RELIEF_TOP, footprint, landmark_piece, local_stroke, paint_ramps, pebbles, standing

EAVE, RIDGE = 80, 114          # le bas et le faîtage du toit, en points au-dessus du sol
HIP = 18                       # la largeur à l'écran des croupettes (les petits pans des bouts du toit)
COPING = 7                     # le dessus de la margelle
WATER = 4                      # le niveau de l'eau
BOTTOM = -6                    # le fond du bassin, tel qu'on le voit à travers l'eau (relevé par la réfraction)
STONE = "sandstone_blue"       # la pierre bleue


def washhouse(canvas):
    rng = np.random.default_rng(2201)
    west, east, north, foot = footprint(canvas, "marsh_washhouse")
    front, back = foot - 8, foot - 56                            # les lignes des poteaux, au sol
    left, right = west + 12, east - 12                           # les poteaux de devant ; ceux du fond, rentrés de 10
    basin = (west + 28, east - 28, back + 2, front)              # le bassin : ouest, est, nord, sud
    paving(canvas, west + 2, east - 2, back - 6, foot, 2211)
    for post_x in (left + 10, right - 10):                       # les poteaux du fond, dans l'ombre du toit
        oak_post(canvas, post_x, back, 0.3)
    pool(canvas, basin, 2221)
    for post_x in (left, right):
        oak_post(canvas, post_x, front, 0.62)
    props(canvas, basin, front, foot, rng)
    under = front + 8 - EAVE                                     # l'ombre du toit sur le fond du lavoir, plus forte tout en haut
    shade_band = (canvas.rgba[..., 3] == 255) & (canvas.ys >= under) & (canvas.ys < under + 30) & (canvas.xs > left) & (canvas.xs < right)
    darken(canvas, shade_band & (canvas.ys < under + 12), (0.82, 0.82, 0.93))
    darken(canvas, shade_band, (0.9, 0.9, 0.96))
    roof(canvas, west - 2, east + 2, front + 8, back - 8, 2231)
    laundry(canvas, left, right, front, rng)
    outline(canvas, (canvas.rgba[..., 3] == 255) & (canvas.ys < foot + 4))
    np.minimum(canvas.height, RELIEF_TOP, out=canvas.height)


def paving(canvas, x0, x1, y0, y1, seed):
    """Le dallage de pierre bleue sous le toit : de grandes dalles en assises, chacune sa teinte et son biseau, des
    joints moussus, la pierre mouillée et plus sombre près du bassin, des flaques qui renvoient le ciel."""
    rng = np.random.default_rng(seed)
    area = box(canvas, x0, y0, x1, y1)
    row_edges = np.cumsum(rng.integers(10, 16, 12)) + y0
    row = np.searchsorted(row_edges, canvas.ys, side="right")
    offset = rng.integers(0, 24, 13)[np.minimum(row, 12)]
    widths = rng.integers(16, 28, 13)[np.minimum(row, 12)]
    column = np.floor((canvas.xs - x0 + offset) / widths).astype(int)
    slab = row * 31 + column
    tone = rng.uniform(-0.1, 0.1, 600)[slab % 600]
    row_top = np.concatenate([[y0], row_edges])[np.minimum(row, 12)]
    local_y = canvas.ys - row_top
    local_x = (canvas.xs - x0 + offset) % widths
    joint = (local_y < 1) | (local_x < 1)
    bevel = 0.1 * (local_y < 2) + 0.06 * (local_x < 2) - 0.08 * (local_x > widths - 2)
    value = 0.58 + tone + bevel + 0.1 * (fbm(canvas, 10, 10, seed + 1) - 0.5) - 0.08 * (canvas.xs - x0) / (x1 - x0)
    paint_ramps(canvas, area, value, (STONE, "sandstone"), np.clip(0.45 + 2.5 * tone, 0, 1), normal=UP, height=1)
    paint_ramps(canvas, area & joint, 0.25 + 0.25 * (noise_2d(canvas, 2, 2, seed + 2) > 0.6), ("tar", "moss_wool"), 0.6)
    canvas.paint(area & joint & (fbm(canvas, 5, 5, seed + 3) > 0.62), RAMPS["fen"][4])
    puddle = area & ~joint & (fbm(canvas, 9, 5, seed + 4) > 0.7)
    paint_ramps(canvas, puddle, 0.55 + 0.35 * ((canvas.xs + canvas.ys) % 9 < 2), ("glass",))
    darken(canvas, area & (canvas.ys < y0 + 10), (0.75, 0.76, 0.86))             # l'ombre du toit, au fond


def oak_post(canvas, x, foot_y, light):
    """Un poteau de chêne équarri sur son dé de pierre bleue : le fil du bois, les fentes de séchage, la face éclairée
    à l'ouest ; `light` : 0,3 pour un poteau du fond, dans l'ombre du toit, 0,62 pour un de devant."""
    seed = int(x)
    base = box(canvas, x - 5, foot_y - 5, x + 4, foot_y)
    paint_ramps(canvas, base, light + 0.18 - 0.25 * (canvas.xs > x) - 0.2 * (canvas.ys > foot_y - 2), (STONE,), normal=FACADE_NORMAL, height=standing(canvas, foot_y))
    post = box(canvas, x - 3, foot_y - EAVE, x + 2, foot_y - 6)
    across = canvas.xs - (x - 3)
    value = light + np.array([0.12, 0.08, 0.02, -0.04, -0.14, -0.22])[np.clip(across, 0, 5).astype(int)] + 0.1 * (noise_2d(canvas, 1, 6, seed) - 0.5)
    paint_ramps(canvas, post, value, ("oak", "bark"), 0.3, normal=FACADE_NORMAL, height=standing(canvas, foot_y))
    crack = post & (np.abs(canvas.xs - x) < 1) & (noise_2d(canvas, 1, 3, seed + 1) > 0.6)
    canvas.paint(crack, RAMPS["bark"][0])
    moss = post & (canvas.ys > foot_y - 14) & (fbm(canvas, 3, 4, seed + 2) * 14 > foot_y - canvas.ys - 6)
    paint_ramps(canvas, moss, 0.4 + 0.25 * (canvas.xs < x), ("moss_wool",))
    for side in (-1, 1):                                          # les aisseliers, sous la panne
        brace = local_stroke(canvas, segment((x + side * 2, foot_y - EAVE + 18), (x + side * 16, foot_y - EAVE + 4), 16), 2.6)[0] & ~post
        paint_ramps(canvas, brace, light - 0.05 * side, ("oak",), normal=FACADE_NORMAL, height=EAVE - 8)
        outline(canvas, brace)
    outline(canvas, post | base)


def pool(canvas, basin, seed):
    """Le bassin : à travers l'eau, la paroi du nord et le fond de galets, teintés de turquoise d'autant plus que l'eau
    est profonde ; sur l'eau, les reflets du ciel et l'ombre du toit ; les pierres à laver du nord, inclinées vers
    nous ; la margelle du sud ; la source qui tombe d'un bec de pierre, le trop-plein qui part par la rigole."""
    x0, x1, y0, y1 = basin
    inner_x0, inner_x1, inner_y0, inner_y1 = x0 + 5, x1 - 5, y0 + 10, y1 - 5     # le nord porte les pierres à laver
    surface_top, surface_bottom = inner_y0 - WATER, inner_y1 - COPING
    water = box(canvas, inner_x0, surface_top, inner_x1, surface_bottom)
    wall_hit = canvas.ys < inner_y0 - BOTTOM                       # la paroi nord, vue sous l'eau ; plus bas, le fond
    below = canvas.ys - surface_top
    rng = np.random.default_rng(seed)
    course = np.floor(below / 5).astype(int)
    shifted = canvas.xs - inner_x0 + 7 * (course % 2)
    block = course * 17 + np.floor(shifted / 14).astype(int)
    wall_value = 0.36 + rng.uniform(-0.08, 0.08, 400)[block % 400] - 0.16 * (below % 5 == 4) - 0.12 * (shifted % 14 == 0) - 0.012 * below
    inside, tone, dx, dy = pebbles(canvas, 10, 6, seed + 1, (0.4, 0.58))
    rim = (dx * dx + dy * dy) > 0.5
    sand = 0.36 + 0.1 * (fbm(canvas, 5, 3, seed + 2) - 0.5)
    stone_value = 0.6 + 0.12 * tone - 0.22 * (dx + dy) / 2 - 0.14 * (rim & (dx + dy > 0)) + 0.14 * (rim & (dx + dy < -0.9))
    caustic = (np.abs(np.sin(canvas.xs * 0.42 + 6 * fbm(canvas, 12, 6, seed + 3) + canvas.ys * 0.25)) < 0.07) & ~wall_hit
    bottom_value = np.where(inside, stone_value, sand) + 0.16 * caustic
    value = np.where(wall_hit, wall_value, bottom_value)
    value = value - 0.32 * np.clip((surface_top + 7 - canvas.ys) / 7, 0, 1)        # l'ombre des pierres à laver sur l'eau
    hue = np.clip(0.3 + 0.25 * tone * inside + 0.25 * wall_hit, 0, 1)
    paint_ramps(canvas, water, value, ("glow", "fall"), hue, normal=UP, height=WATER, steps=4, substeps=4)
    sky = water & (noise_2d(canvas, 14, 1, seed + 4) > 0.8) & (canvas.ys % 4 == 1) & (canvas.ys > surface_top + 7)
    paint_ramps(canvas, sky, value + 0.3, ("fall",))                               # le ciel, en traînées sur l'eau
    glint = water & (noise_2d(canvas, 3, 1, seed + 5) > 0.9) & (canvas.ys % 4 == 1) & (canvas.ys > surface_top + 4)
    canvas.paint(glint, RAMPS["fall"][5])
    canvas.paint(water & (canvas.ys == surface_bottom), RAMPS["glow"][0])          # l'eau contre la margelle
    spring(canvas, inner_x0, surface_top, surface_bottom, seed + 6)
    side_copings = (box(canvas, x0, y0 - COPING, inner_x0 - 1, y1 - COPING) | box(canvas, inner_x1 + 1, y0 - COPING, x1, y1 - COPING))
    paint_ramps(canvas, side_copings, 0.66 + 0.1 * (noise_2d(canvas, 2, 4, seed + 7) - 0.5) - 0.2 * (canvas.xs > inner_x1), (STONE,), normal=UP, height=COPING)
    washing_stones(canvas, x0, x1, y0, inner_y0, seed + 8)
    rim = box(canvas, x0, y1 - 5 - COPING, x1, y1 - COPING)                         # la margelle du sud, son dessus
    paint_ramps(canvas, rim, 0.72 - 0.25 * (canvas.ys == y1 - COPING) + 0.08 * (noise_2d(canvas, 3, 2, seed + 9) - 0.5)
                - 0.12 * (canvas.xs - x0) / (x1 - x0), (STONE,), normal=UP, height=COPING)
    face = box(canvas, x0, y1 - COPING + 1, x1, y1)                                 # et sa face, au soleil de l'ouest
    block_face = ((canvas.xs - x0) % 26 == 0)
    paint_ramps(canvas, face, 0.5 - 0.22 * block_face - 0.15 * (canvas.xs - x0) / (x1 - x0) + 0.08 * (noise_2d(canvas, 2, 2, seed + 10) - 0.5),
                (STONE,), normal=FACADE_NORMAL, height=standing(canvas, y1))
    canvas.paint(face & (canvas.ys == y1 - COPING + 1), RAMPS[STONE][5])
    moss = (rim | face | side_copings) & (fbm(canvas, 5, 4, seed + 11) > 0.68)
    paint_ramps(canvas, moss, 0.35 + 0.4 * noise_2d(canvas, 1, 1, seed + 12), ("fen", "moss_wool"), 0.4)
    overflow(canvas, inner_x1, x1, y1, seed + 13)
    outline(canvas, rim | face | side_copings)


def washing_stones(canvas, x0, x1, y0, inner_y0, seed):
    """Les pierres à laver du bord nord : des dalles de pierre bleue (le petit granit, moucheté de fossiles blancs)
    inclinées vers l'eau, vers nous ; le haut arrondi par l'usure, le milieu lissé là où l'on frotte, les traces de
    la boucharde sur les bords, le bas mouillé et savonneux qui trempe."""
    rng = np.random.default_rng(seed)
    stones = np.zeros(canvas.xs.shape, bool)
    count = 5
    pitch = (x1 - x0) / count
    speck = noise_2d(canvas, 1, 1, seed + 40)
    for index in range(count):
        left, right = x0 + index * pitch + 1, x0 + (index + 1) * pitch - 2
        top, bottom = y0 - COPING + rng.uniform(-1, 1), inner_y0 - WATER + 1          # haute au fond, trempée dans l'eau devant
        across = (canvas.xs + 0.5 - (left + right) / 2) / ((right - left) / 2)
        crown = top + 1.6 * across ** 4 + 0.8 * (noise_2d(canvas, 3, 1, seed + index) - 0.5)   # le haut, usé en arrondi
        slab = (canvas.xs >= left) & (canvas.xs <= right) & (canvas.ys >= crown) & (canvas.ys <= bottom)
        down = np.clip((canvas.ys - top) / (bottom - top), 0, 1)
        worn = np.exp(-(across / 0.55) ** 2) * (down > 0.15) * (down < 0.85)
        tooled = (canvas.ys % 2 == 0) & (worn < 0.3)                                 # les rayures de la boucharde
        value = 0.62 + rng.uniform(-0.06, 0.06) + 0.14 * worn - 0.24 * down - 0.07 * tooled - 0.1 * np.abs(across) ** 3
        paint_ramps(canvas, slab, value, (STONE, "sandstone"), 0.25 + 0.35 * worn, normal=np.array([0.0, 0.55, 0.83]),
                    height=np.clip(COPING + 5 * (1 - down), 0, RELIEF_TOP))
        rim = slab & ~shift(slab, 1, 0)                                              # l'arête du haut, polie, prend le jour
        paint_ramps(canvas, rim, 0.78 - 0.2 * (np.abs(across) > 0.6), (STONE,))
        fossils = slab & (speck > 0.965) & (down < 0.7) & (worn < 0.5)
        canvas.paint(fossils, RAMPS["sandstone"][6])
        wet = slab & (canvas.ys >= bottom - 3)                                       # le bas, mouillé, qui trempe
        paint_ramps(canvas, wet, 0.3 + 0.25 * (canvas.ys == bottom - 3), (STONE, "fall"), 0.6)
        suds = slab & (canvas.ys >= bottom - 4) & (canvas.ys <= bottom - 2) & (noise_2d(canvas, 2, 1, seed + 20 + index) > 0.62)
        canvas.paint(suds, RAMPS["whitewash"][5])                                     # l'eau savonneuse
        stones |= slab
    darken(canvas, shift(stones, 1, 0) & ~stones & (canvas.ys > inner_y0 - WATER), (0.7, 0.72, 0.85))
    outline(canvas, stones)


def spring(canvas, inner_x0, surface_top, surface_bottom, seed):
    """La source : un bec de pierre dans la paroi ouest, un filet d'eau qui tombe, ses ronds dans l'eau, le cresson."""
    spout_x, spout_y = inner_x0 + 2, surface_top + 4
    spout = box(canvas, spout_x - 4, spout_y - 4, spout_x + 3, spout_y)
    paint_ramps(canvas, spout, 0.7 - 0.25 * (canvas.ys == spout_y) - 0.15 * (canvas.xs > spout_x), (STONE,), normal=FACADE_NORMAL, height=COPING + 2)
    canvas.paint(box(canvas, spout_x + 2, spout_y - 2, spout_x + 3, spout_y - 1), RAMPS["cave_dark"][1])
    outline(canvas, spout)
    stream = local_stroke(canvas, bezier((spout_x + 4, spout_y - 1.5), (spout_x + 7, spout_y), (spout_x + 8, spout_y + 9), 14), 1.6, 1.2)[0]
    paint_ramps(canvas, stream, 0.7 + 0.3 * ((canvas.ys % 3) == 0), ("fall",), normal=UP, height=WATER + 2)
    for radius in (2.5, 5, 7.5):                                       # les ronds dans l'eau
        ring = np.abs(np.hypot((canvas.xs + 0.5 - (spout_x + 8)) / 1.0, (canvas.ys + 0.5 - (spout_y + 10)) * 2.0) - radius * 1.6) < 0.7
        canvas.paint(ring & (canvas.ys > surface_top) & (canvas.ys < surface_bottom) & (canvas.xs > inner_x0), RAMPS["fall"][4 if radius < 5 else 3])
    rng = np.random.default_rng(seed)
    for _ in range(9):                                                 # le cresson, à l'ouest du bassin
        leaf_x, leaf_y = inner_x0 + rng.uniform(0, 10), surface_top + rng.uniform(8, surface_bottom - surface_top - 3)
        leaf = ellipse(canvas, leaf_x, leaf_y, 1.8, 1.3)[0]
        paint_ramps(canvas, leaf, 0.55 + 0.3 * (canvas.ys < leaf_y), ("fen",), normal=UP, height=WATER + 1)
        outline(canvas, leaf, (0.45, 0.45, 0.6))


def overflow(canvas, inner_x1, x1, y1, seed):
    """Le trop-plein : une encoche dans la margelle sud, à l'est, et la rigole de pierre qui emporte l'eau claire."""
    notch_x = inner_x1 - 8
    notch = box(canvas, notch_x, y1 - COPING - 5, notch_x + 3, y1 - COPING)
    paint_ramps(canvas, notch, 0.4 + 0.3 * (canvas.ys > y1 - COPING - 2), ("fall",), normal=UP, height=WATER)
    spill = box(canvas, notch_x + 1, y1 - COPING + 1, notch_x + 2, y1)                 # la lame d'eau sur la face de la margelle
    paint_ramps(canvas, spill, 0.62 + 0.3 * ((canvas.ys + canvas.xs) % 3 == 0), ("fall",), normal=FACADE_NORMAL, height=3)
    gutter = box(canvas, notch_x - 1, y1 + 1, notch_x + 4, y1 + 8)                    # la rigole, au pied
    paint_ramps(canvas, gutter & ((canvas.xs == notch_x - 1) | (canvas.xs == notch_x + 4)), 0.6 - 0.2 * (canvas.xs > notch_x), (STONE,), normal=UP, height=2)
    run = gutter & (canvas.xs > notch_x - 1) & (canvas.xs < notch_x + 4)
    paint_ramps(canvas, run, 0.5 + 0.35 * ((canvas.ys + 2 * canvas.xs) % 5 == 0), ("fall", "glow"), 0.3, normal=UP, height=1)
    canvas.paint(box(canvas, notch_x, y1 + 1, notch_x + 3, y1 + 1), RAMPS["whitewash"][6])     # l'écume du pied
    outline(canvas, notch | spill | gutter)


def props(canvas, basin, front, foot, rng):
    """Ce qui est posé : le battoir et le savon sur une pierre à laver, le baquet de linge, la caisse à genoux, des
    fougères au pied des poteaux, des myosotis contre la margelle."""
    x0, x1, y0, _ = basin
    paddle_x, paddle_y = x0 + 30, y0 - COPING - 2                     # le battoir, posé en travers d'une pierre
    blade_mask = box(canvas, paddle_x, paddle_y, paddle_x + 10, paddle_y + 4)
    handle = box(canvas, paddle_x + 11, paddle_y + 1, paddle_x + 16, paddle_y + 2)
    paint_ramps(canvas, blade_mask, 0.7 - 0.25 * (canvas.ys > paddle_y + 2) - 0.1 * (canvas.xs > paddle_x + 6), ("oak",), normal=UP, height=COPING + 7)
    paint_ramps(canvas, handle, 0.62 - 0.2 * (canvas.ys > paddle_y + 1), ("oak",), normal=UP, height=COPING + 7)
    soap = box(canvas, x1 - 40, y0 - COPING - 1, x1 - 35, y0 - COPING + 2)
    paint_ramps(canvas, soap, 0.75 - 0.3 * (canvas.ys > y0 - COPING + 1) - 0.15 * (canvas.xs > x1 - 37), ("straw",), normal=UP, height=COPING + 7)
    canvas.paint(box(canvas, x1 - 34, y0 - COPING - 3, x1 - 32, y0 - COPING - 1), RAMPS["whitewash"][6])       # la mousse du savon
    outline(canvas, blade_mask | handle | soap)
    tub(canvas, x1 + 4, foot - 2, rng)
    kneeler(canvas, x0 + 4, foot)
    for fern_x, fern_y in ((x0 - 18, front + 1), (x1 + 20, front + 2)):
        fern(canvas, fern_x, fern_y, rng)
    for _ in range(14):                                               # les myosotis contre la margelle
        flower_x, flower_y = rng.uniform(x0 + 4, x0 + 50), front + rng.uniform(1, 5)
        canvas.paint(box(canvas, flower_x, flower_y, flower_x + 1, flower_y + 1), RAMPS["forget_me_not"][int(rng.integers(1, 4))], normal=UP, height=2)
        dot(canvas, int(flower_x), int(flower_y), RAMPS["buttercup"][4])


def tub(canvas, x, foot_y, rng):
    """Le baquet de bois cerclé, plein de linge blanc tordu."""
    half, tall = 11, 9
    body = (np.abs(canvas.xs + 0.5 - x) <= half - (foot_y - canvas.ys < 2)) & (canvas.ys <= foot_y) & (canvas.ys > foot_y - tall)
    across = (canvas.xs + 0.5 - x) / half
    stave = np.floor((across + 1) * 5) % 2 == 0
    paint_ramps(canvas, body, 0.62 - 0.32 * (across + 1) / 2 + 0.07 * stave, ("oak",),
                normal=np.stack([across, np.full(across.shape, 0.8), np.zeros(across.shape)], -1), height=standing(canvas, foot_y))
    for hoop in (2, tall - 3):
        canvas.paint(body & (foot_y - canvas.ys == hoop), RAMPS["iron"][1])
    rim, _, _ = ellipse(canvas, x, foot_y - tall, half, 3.2)
    paint_ramps(canvas, rim, 0.55 - 0.2 * (canvas.xs > x), ("oak",), normal=UP, height=tall)
    linen_heap = ellipse(canvas, x, foot_y - tall - 1, half - 2, 3.6)[0] | ellipse(canvas, x - 3, foot_y - tall - 3, 5, 2.5)[0]
    folds = noise_2d(canvas, 2, 1, int(x)) - 0.5
    paint_ramps(canvas, linen_heap, 0.82 + 0.4 * folds - 0.25 * (canvas.xs > x + 3), ("whitewash",), normal=UP, height=tall + 3)
    canvas.paint(box(canvas, x + 2, foot_y - tall - 4, x + 5, foot_y - tall - 3), RAMPS["shutter_blue"][3])     # un torchon à carreaux
    outline(canvas, body | rim | linen_heap)


def kneeler(canvas, x, foot_y):
    """La caisse à genoux de la laveuse : trois planches, de la paille au fond."""
    back_board = box(canvas, x, foot_y - 12, x + 12, foot_y - 7)
    side = box(canvas, x, foot_y - 7, x + 12, foot_y)
    straw = box(canvas, x + 2, foot_y - 7, x + 10, foot_y - 4)
    paint_ramps(canvas, back_board, 0.62 - 0.15 * (canvas.xs > x + 8), ("wood",), normal=FACADE_NORMAL, height=standing(canvas, foot_y))
    paint_ramps(canvas, side, 0.55 - 0.2 * ((canvas.ys - foot_y) % 3 == 0) - 0.12 * (canvas.xs > x + 8), ("wood",), normal=FACADE_NORMAL, height=standing(canvas, foot_y))
    paint_ramps(canvas, straw, 0.7 + 0.3 * (noise_2d(canvas, 1, 1, int(x)) - 0.5), ("straw",), normal=UP, height=6)
    outline(canvas, back_board | side)


def fern(canvas, x, foot_y, rng):
    """Une scolopendre (la fougère des pierres mouillées) : des frondes en languette, vert vif et luisant."""
    fronds = np.zeros(canvas.xs.shape, bool)
    for index in range(6):
        angle = -1.1 + index * 0.45 + rng.uniform(-0.15, 0.15)
        length = rng.uniform(7, 11)
        tip = (x + np.sin(angle) * length, foot_y - np.cos(angle) * length * 0.7)
        frond, along = local_stroke(canvas, bezier((x, foot_y), (x + np.sin(angle) * length * 0.5, foot_y - length * 0.6), tip, 12), 3.0, 1.0)
        paint_ramps(canvas, frond & ~fronds, 0.35 + 0.4 * along + 0.15 * (angle < 0), ("fern", "fen"), 0.3, normal=UP, height=standing(canvas, foot_y))
        canvas.paint(frond & ~fronds & (np.abs(along - 0.5) < 0.05), RAMPS["fen"][2])
        fronds |= frond
    outline(canvas, fronds)


def roof(canvas, x0, x1, front_eave, back_eave, seed):
    """Le toit de tuiles flamandes, vieux : le grand pan sud en ondes (le faîtage un peu affaissé au milieu), la bande
    du pan nord dans la lumière, et à chaque bout une croupette (le haut du pignon rabattu en petit pan, comme sur les
    fermes flamandes) : celle de l'ouest au soleil, celle de l'est dans l'ombre ; les tuiles faîtières sur leur
    mortier, les arêtiers, le bout des chevrons sous l'égout."""
    span = (canvas.xs >= x0) & (canvas.xs <= x1)
    across = (canvas.xs - x0) / (x1 - x0)
    sag = 3.0 * np.sin(np.pi * np.clip(across, 0, 1))
    ridge_y = (front_eave + back_eave) / 2
    eave_line = front_eave - EAVE + 0.4 * sag                            # le bas du pan sud, à l'écran
    ridge_line = ridge_y - RIDGE + sag
    north_line = ridge_line - 9
    south = span & (canvas.ys >= ridge_line) & (canvas.ys < eave_line)
    north = span & (canvas.ys >= north_line) & (canvas.ys < ridge_line)
    rise = (eave_line - canvas.ys) / np.maximum(eave_line - ridge_line, 1)
    knee = 0.45                                                          # la croupette commence à mi-pente
    inset = np.where(canvas.ys < ridge_line, HIP * np.clip((canvas.ys - north_line) / 9, 0, 1), HIP * np.clip((rise - knee) / (1 - knee), 0, 1))
    west_hip = (south | north) & (canvas.xs < x0 + inset)
    east_hip = (south | north) & (canvas.xs > x1 - inset)
    hips = west_hip | east_hip
    roof_surface(canvas, south & ~hips, eave_line - canvas.ys, canvas.xs + 0.5, 0.5 - 0.12 * rise, "roof_tile", seed, np.array([0.0, 0.6, 0.8]),
                 np.clip(EAVE + (RIDGE - EAVE) * rise, 0, RELIEF_TOP))
    roof_surface(canvas, north & ~hips, ridge_line - canvas.ys, canvas.xs + 0.5, 0.8, "roof_tile", seed + 1, np.array([0.0, -0.6, 0.8]),
                 np.clip(RIDGE - 4 * (ridge_line - canvas.ys), 0, RELIEF_TOP))
    hip_height = np.clip(EAVE + (RIDGE - EAVE) * np.maximum(rise, knee), 0, RELIEF_TOP)
    roof_surface(canvas, west_hip, canvas.xs - x0, canvas.ys + 0.5, 0.74 - 0.1 * rise, "roof_tile", seed + 7, np.array([-0.6, 0.0, 0.8]), hip_height)
    roof_surface(canvas, east_hip, x1 - canvas.xs, canvas.ys + 0.5, 0.3, "roof_tile", seed + 8, np.array([0.6, 0.0, 0.8]), hip_height)
    arris = (grow(west_hip) & ~west_hip | grow(east_hip) & ~east_hip) & (south | north) & ~hips    # les arêtiers, scellés au mortier
    paint_ramps(canvas, arris, 0.55 + 0.25 * (canvas.xs < (x0 + x1) / 2), ("chalk_warm",), normal=UP, height=hip_height)
    south, north = south & ~hips, north & ~hips
    old = south & (fbm(canvas, 14, 10, seed + 2) > 0.66)                  # les tuiles brunies, les coulures de pluie
    darken(canvas, old, (0.82, 0.78, 0.82))
    streaks = (south | hips) & (noise_2d(canvas, 2, 26, seed + 9) > 0.7)
    darken(canvas, streaks, (0.88, 0.85, 0.9))
    course = np.floor((eave_line - canvas.ys) / 9).astype(int)            # quelques tuiles remplacées, neuves et vives
    wave = np.floor((canvas.xs - x0) / 7).astype(int)
    rng = np.random.default_rng(seed + 10)
    for _ in range(6):
        pick = south & (course == rng.integers(1, 6)) & (wave == rng.integers(3, int((x1 - x0) / 7) - 3))
        darken(canvas, pick, (1.18, 1.1, 1.0))
    clumps = fbm(canvas, 7, 5, seed + 3) + 0.25 * (1 - rise)              # la mousse, en coussins dans le creux des tuiles, en bas
    trough = ((canvas.xs - x0) % 7 < 3)
    moss = south & (clumps > 0.84) & (trough | (clumps > 0.9))
    lit = noise_2d(canvas, 1.5, 1.5, seed + 4) - 0.25 * (canvas.ys - np.floor(canvas.ys / 3) * 3 > 1)
    paint_ramps(canvas, moss, 0.3 + 0.5 * lit, ("moss_wool", "fen"), 0.3 + 0.3 * (lit > 0.6))
    darken(canvas, shift(moss, 1, 0) & south & ~moss, (0.75, 0.72, 0.8))
    crest = span & (np.abs(canvas.ys - ridge_line) < 2.5) & (canvas.xs >= x0 + HIP - 1) & (canvas.xs <= x1 - HIP + 1)   # les faîtières
    cap = ((canvas.xs - x0) % 12).astype(int)
    paint_ramps(canvas, crest, 0.62 + 0.25 * (canvas.ys < ridge_line) - 0.25 * (cap == 0) + 0.1 * (cap < 4), ("roof_tile",), normal=UP,
                height=np.clip(RIDGE + 2, 0, RELIEF_TOP))
    canvas.paint(crest & (cap == 0) & (canvas.ys > ridge_line), RAMPS["chalk_warm"][3])
    rafters = span & (canvas.ys >= eave_line) & (canvas.ys < eave_line + 6)  # sous l'égout : le noir sous le toit, les chevrons
    tail = ((canvas.xs - x0) % 13 < 3) & (canvas.xs > x0 + 4) & (canvas.xs < x1 - 4)
    paint_ramps(canvas, rafters & ~tail, 0.15 + 0.15 * (canvas.ys > eave_line + 3), ("cave_dark",), height=EAVE - 3)
    paint_ramps(canvas, rafters & tail, 0.62 - 0.12 * (canvas.ys - eave_line) / 3 - 0.2 * ((canvas.xs - x0) % 13 == 2), ("oak",),
                normal=FACADE_NORMAL, height=EAVE - 3)
    canvas.paint(span & (np.floor(canvas.ys) == np.floor(eave_line)), RAMPS["roof_tile"][1])
    verge = (south | north | hips) & ((canvas.xs <= x0 + 1) | (canvas.xs >= x1 - 1)) & (rise < knee + 0.05)
    paint_ramps(canvas, verge, 0.5 + 0.25 * (canvas.xs <= x0 + 1), ("chalk_warm",))
    tufts = south & (np.abs(canvas.ys - ridge_line - 3) < 1.5) & (noise_2d(canvas, 3, 1, seed + 5) > 0.75)    # de l'herbe sur le faîtage
    canvas.paint(shift(tufts, -2, 0) & span, RAMPS["fen_warm"][4])
    outline(canvas, south | north | hips | crest | rafters)


def laundry(canvas, left, right, front, rng):
    """La perche entre les poteaux de devant, et le linge blanc qui y sèche : un drap plié, deux torchons, une
    chemise ; il pend au-dessus du bassin, sur la moitié ouest."""
    perch_y = front - EAVE + 10
    perch = box(canvas, left + 2, perch_y, right - 2, perch_y + 1)
    paint_ramps(canvas, perch, 0.7 - 0.3 * (canvas.ys > perch_y), ("oak",), normal=UP, height=EAVE - 10)
    cloths = np.zeros(canvas.xs.shape, bool)
    for start, width, drop, ramp, stripe in ((left + 6, 24, 15, "whitewash", None), (left + 33, 11, 11, "linen", "shutter_blue"),
                                             (left + 47, 16, 13, "whitewash", None), (left + 66, 10, 10, "linen", "shutter_red")):
        hem = drop + 1.2 * np.sin((canvas.xs - start) * 0.7)
        cloth = (canvas.xs >= start) & (canvas.xs < start + width) & (canvas.ys > perch_y) & (canvas.ys <= perch_y + hem)
        fold = np.sin((canvas.xs - start) * 1.1 + rng.uniform(0, 3))
        value = 0.86 + 0.12 * fold - 0.2 * (canvas.ys - perch_y) / drop - 0.15 * (canvas.xs - start) / width
        paint_ramps(canvas, cloth, value, (ramp,), normal=FACADE_NORMAL, height=EAVE - 12)
        if stripe:
            canvas.paint(cloth & (((canvas.ys - perch_y) % 5 == 3) | ((canvas.xs - start) % 5 == 2)), RAMPS[stripe][2])
        cloths |= cloth
    darken(canvas, shift(cloths, 2, 1) & ~cloths & ~perch, (0.75, 0.75, 0.86))
    outline(canvas, cloths | perch)


PIECES = [landmark_piece("marsh_washhouse", 6, 6, washhouse)]
