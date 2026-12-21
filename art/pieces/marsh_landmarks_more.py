"""Un repère de plus du marais (lot 7 ; conception : docs/conception/2026-12-21-marais-lot7-lieux-constructions.md).

- `marsh_flower_arbor` : la tonnelle de l'îlot fleuri de Verdure (lieu C, une fée des fleurs y vit : poétique, rien de
  fantastique). Un arceau de bois peint en blanc, deux arcs reliés par des lattes, couvert de roses grimpantes roses
  et rouges et de clématites violettes ; dessous, un banc de chêne contre un treillage ; à côté, deux ruches de paille
  en cloche sur leur planche ; des pots de fleurs devant, des abeilles.

L'épave sous les nénuphars (coin G) et la héronnière des saules (coin F) sont dans marsh_landmarks_more_2.py. Vue et lumière : celles des repères
(marsh_landmarks.py) : un point à z points au-dessus du sol monte à l'écran de z ; lumière du nord-ouest.
"""
import numpy as np
from kit.canvas import darken, fbm, grow, noise_2d, outline, shift, to_ramp
from kit.charter import RAMPS
from kit.finish import finish
from kit.house_parts import FACADE_NORMAL, UP, box, dot
from kit.strokes import bezier, contact_shadow, dome_normal, ellipse, segment
from pieces.marsh_landmarks import RELIEF_TOP, footprint, landmark_piece, local_stroke, paint_ramps, pebbles, standing

ARBOR = "marsh_flower_arbor"
ROSE_LEAVES = ("leaf", "fen")                    # le vert sombre et luisant des rosiers
ROSES = ("thrift", "geranium")                   # les roses roses et les roses rouges
CLEMATIS = ("forget_me_not", "ragged_robin")     # mêlées à parts égales : le violet des clématites
WHITE_WOOD = ("whitewash",)                      # le bois peint en blanc de l'arceau


# ---------------------------------------------------------------- les aides : feuillage, fleurs, abeilles

def leafage(canvas, region, light, seed, ramp_names=ROSE_LEAVES, height=None, size=(3.6, 3.0)):
    """Un feuillage de petites feuilles serrées dans `region` : chaque feuille éclairée du nord-ouest, luisante à son
    bord éclairé, l'ombre entre elles ; au bord, seules les feuilles dépassent (une silhouette déchiquetée). `light` :
    la lumière de 0 à 1, par point. Rend le masque peint."""
    inside, tone, dx, dy = pebbles(canvas, size[0], size[1], seed, (0.5, 0.74))
    core = region & ~grow(~region, 1)
    leaves = region & inside
    gaps = core & ~leaves
    paint_ramps(canvas, gaps, light - 0.32 + 0.05 * tone, ramp_names, 0.3, normal=UP, height=height)
    gloss = (dx + dy < -0.9) & (tone > -0.3)
    value = light + 0.2 * (-dx - dy) / 2 + 0.07 * tone + 0.12 * gloss
    normal = np.stack([dx, dy, np.full(dx.shape, 1.6)], -1)
    paint_ramps(canvas, leaves, value, ramp_names, np.clip(0.5 + 0.4 * tone, 0, 1), normal=normal, height=height)
    return leaves | gaps


def spots_in(region, count, rng):
    """`count` points tirés au hasard dans un masque : (x, y)."""
    rows, cols = np.nonzero(region)
    if len(rows) == 0:
        return []
    picks = rng.choice(len(rows), size=min(count, len(rows)), replace=False)
    return [(cols[index] + 0.5, rows[index] + 0.5) for index in picks]


def rose(canvas, x, y, radius, ramp_name, height):
    """Une rose ouverte : des pétales serrés éclairés au nord-ouest, le cœur enroulé plus sombre, un point de lumière."""
    bloom, major, minor = ellipse(canvas, x, y, radius, radius * 0.88)
    ring = np.hypot(major, minor)
    swirl = np.cos(np.arctan2(minor, major) * 2 + ring * 5) > 0.3
    value = 0.62 - 0.26 * (major + minor) / 2 - 0.3 * (ring < 0.38) - 0.12 * swirl * (ring < 0.8)
    canvas.paint(bloom, to_ramp(value, RAMPS[ramp_name]), normal=dome_normal(major, minor), height=height)
    canvas.paint(bloom & (major < -0.2) & (minor < -0.2) & (ring > 0.45), RAMPS[ramp_name][-1])
    return bloom


def clematis(canvas, x, y, radius, white, height):
    """Une clématite : quatre à six sépales pointus en étoile, violets (ou blancs), des étamines pâles au cœur."""
    flower = np.zeros(canvas.xs.shape, bool)
    count = 6 if white else 4
    turn = (x * 7.3 + y) % 1.0
    for index in range(count):
        angle = (index + turn) * 2 * np.pi / count
        tip_x, tip_y = x + np.cos(angle) * radius, y + np.sin(angle) * radius * 0.85
        petal, along = local_stroke(canvas, bezier((x, y), ((x + tip_x) / 2, (y + tip_y) / 2), (tip_x, tip_y), 10), 2.2, 0.8)
        lit = 0.58 - 0.22 * (np.cos(angle) + np.sin(angle)) / 2 + 0.12 * along
        if white:
            paint_ramps(canvas, petal, lit + 0.15, ("whitewash",), normal=UP, height=height)
        else:
            paint_ramps(canvas, petal, lit, CLEMATIS, 0.5, normal=UP, height=height, steps=2)
        flower |= petal
    canvas.paint(ellipse(canvas, x, y, 1.0, 0.9)[0], RAMPS["buttercup"][4 if not white else 3], normal=UP, height=height)
    return flower


def bees(canvas, rng, around, count):
    """Des abeilles en vol : un point jaune et un point noir, l'aile d'un point pâle au-dessus."""
    for x, y in around[:count]:
        x, y = int(x), int(y)
        heading = 1 if rng.random() < 0.5 else -1
        dot(canvas, x, y, RAMPS["trefoil"][1])
        dot(canvas, x - heading, y, RAMPS["tar"][0])
        dot(canvas, x + heading, y, RAMPS["oilskin"][2])
        dot(canvas, x, y - 1, RAMPS["glass"][5])


def butterfly(canvas, x, y, ramp_name):
    """Un papillon posé dans l'air, ailes ouvertes : quatre points de couleur autour d'un corps sombre."""
    wings = box(canvas, x - 2, y - 1, x - 1, y) | box(canvas, x + 1, y - 1, x + 2, y) | box(canvas, x - 1, y + 1, x - 1, y + 1) | box(canvas, x + 1, y + 1, x + 1, y + 1)
    canvas.paint(wings, to_ramp(0.85 - 0.3 * (canvas.ys > y), RAMPS[ramp_name]))
    canvas.paint(box(canvas, x, y - 1, x, y + 1), RAMPS["tar"][1])
    dot(canvas, x - 2, y - 1, RAMPS[ramp_name][-1])


# ---------------------------------------------------------------- la tonnelle de l'îlot fleuri

def white_board(canvas, mask, value, height):
    """Le bois peint en blanc, un peu passé : la peinture écaillée laisse voir le gris du bois ici et là."""
    paint_ramps(canvas, mask, value, WHITE_WOOD, normal=FACADE_NORMAL, height=height)
    flaked = mask & (noise_2d(canvas, 1, 1, 3305) > 0.86)
    paint_ramps(canvas, flaked, value - 0.25, ("sandstone",), normal=FACADE_NORMAL, height=height)


def flower_arbor(canvas):
    rng = np.random.default_rng(3301)
    west, east, north, foot = footprint(canvas, ARBOR)
    front, back = foot - 6, foot - 34                      # le pied des arcs de devant et de derrière
    left, right = west + 8, west + 58                      # les axes des poteaux de chaque arc
    mid, half = (left + right) / 2, (right - left) / 2
    spring, rise = 62, 22                                  # la naissance de l'arc et sa flèche, en points

    def arch_z(x):
        return spring + rise * np.sqrt(np.clip(1 - ((x - mid) / half) ** 2, 0, 1))

    arch_here = arch_z(canvas.xs + 0.5)
    within = np.abs(canvas.xs + 0.5 - mid) <= half + 2
    hollyhock(canvas, east - 19, north + 9, 92, "ragged_robin", rng)          # derrière les ruches, les roses trémières
    hollyhock(canvas, east - 6, north + 13, 80, "buttercup", rng)
    arbor_floor(canvas, left, right, mid, half, front, back, within)
    arbor_back(canvas, left, right, mid, back, spring, arch_here, within, rng)
    bench(canvas, left + 9, right - 9, back + 7, back + 2)
    roof_leaves = arbor_roof(canvas, mid, front, back, arch_here, within, rng)
    arbor_front(canvas, left, right, mid, half, front, spring, arch_here, within)
    climbers(canvas, left, right, mid, half, front, arch_z, roof_leaves, rng)
    stand_x0, stand_x1 = right + 6, east - 1                # à côté : les deux ruches sur leur planche
    hive_ground = back + 8
    plank_top = hive_stand(canvas, stand_x0, stand_x1, hive_ground)
    skep(canvas, stand_x0 + 8, plank_top, 7.2, 17, 3311, hackle=False)
    skep(canvas, stand_x1 - 8, plank_top, 7.0, 16, 3312, hackle=True)
    for pot_x, pot_y, kind in ((west + 3, front + 4, "forget_me_not"), (right + 9, front + 4, "geranium"), (right + 21, front + 2, "daisy"),
                               (east - 4, front + 5, "lavender")):
        flower_pot(canvas, pot_x, pot_y, kind, rng)
    meadow_flowers(canvas, west, east, front - 2, foot, rng)
    flight = [(stand_x0 + 4 + rng.uniform(-6, 28), plank_top - 22 - rng.uniform(0, 30)) for _ in range(7)]
    flight += [(left + rng.uniform(-6, 10), front - spring - rng.uniform(-10, 20)) for _ in range(3)]
    bees(canvas, rng, flight, 10)
    butterfly(canvas, left - 10, front - spring - 14, "buttercup")
    butterfly(canvas, right + 4, front - spring - 30, "whitewash")
    finish(canvas, foot)
    np.minimum(canvas.height, RELIEF_TOP, out=canvas.height)


def arbor_floor(canvas, left, right, mid, half, front, back, within):
    """Le sol sous la tonnelle : l'ombre du toit de roses, trois pierres plates qui mènent au banc."""
    contact_shadow(canvas, ellipse(canvas, mid + 4, front - 10, half + 12, 16)[0], alpha=60)
    for stone_x, stone_y, radius in ((mid - 6, front - 3, 6.5), (mid + 5, front - 12, 5.5)):
        stone, major, minor = ellipse(canvas, stone_x, stone_y, radius, radius * 0.55)
        paint_ramps(canvas, stone, 0.56 - 0.2 * (major + minor) / 2 - 0.14 * (stone_y < front - 8) + 0.1 * (noise_2d(canvas, 1, 1, 3302) - 0.5),
                    ("sandstone", "sandstone_blue"), 0.3, normal=UP, height=1)
        outline(canvas, stone)
    contact_shadow(canvas, box(canvas, left - 1, back - 3, right + 1, front - 1) & within, alpha=150)


def arbor_back(canvas, left, right, mid, back, spring, arch_here, within, rng):
    """Le fond, à l'ombre du toit : les poteaux de l'arc de derrière, le treillage en losanges, quelques feuilles."""
    back_wall = within & (canvas.ys >= back - arch_here - 2) & (canvas.ys <= back - 4)
    lattice = back_wall & ((np.abs((canvas.xs + canvas.ys) % 8 - 4) < 0.6) | (np.abs((canvas.xs - canvas.ys) % 8 - 4) < 0.6))
    white_board(canvas, lattice, 0.3 - 0.08 * (canvas.xs > mid) + 0.08 * (canvas.ys < back - 50), standing(canvas, back))
    posts = ((np.abs(canvas.xs + 0.5 - left) <= 2) | (np.abs(canvas.xs + 0.5 - right) <= 2)) & (canvas.ys >= back - spring) & (canvas.ys <= back)
    white_board(canvas, posts, 0.5 - 0.15 * (canvas.xs + 0.5 > np.where(canvas.xs < mid, left, right)), standing(canvas, back))
    shade_leaves = back_wall & (fbm(canvas, 7, 6, 3303) > 0.5) & ~posts
    leaves = leafage(canvas, shade_leaves, 0.26 + 0.08 * (canvas.ys < back - 50), 3304, height=standing(canvas, back))
    for x, y in spots_in(leaves & (canvas.ys < back - 30), 5, rng):
        rose(canvas, x, y, 1.7, ROSES[int(rng.integers(0, 2))], standing(canvas, back))
    outline(canvas, posts | lattice)


def arbor_roof(canvas, mid, front, back, arch_here, within, rng):
    """Le toit vu d'en haut : les lattes d'un arc à l'autre, la lisse de l'arc de derrière, les touffes de rosier."""
    roof = within & (canvas.ys >= back - arch_here - 2) & (canvas.ys <= front - arch_here)
    paint_ramps(canvas, roof, 0.12 + 0.1 * (canvas.ys < back - arch_here + 6), ("leaf",), normal=UP, height=arch_here - 4)   # l'ombre, dessous
    laths = roof & (np.abs((canvas.xs + 0.5 - mid) % 9 - 4.5) < 0.9)
    white_board(canvas, laths, 0.86 - 0.22 * (canvas.ys > back - arch_here + 14) - 0.12 * (canvas.xs > mid + 10), arch_here)
    back_rail = within & (np.abs(canvas.ys - (back - arch_here)) <= 1.2)
    white_board(canvas, back_rail, 0.8 - 0.12 * (canvas.xs > mid + 10), arch_here)
    outline(canvas, laths | back_rail)
    spill = within & (canvas.ys >= back - arch_here - 8) & (canvas.ys <= front - arch_here)
    tufts = (roof & (fbm(canvas, 9, 7, 3306) > 0.52)) | (spill & (fbm(canvas, 6, 5, 3307) > 0.62))
    light = 0.44 + 0.14 * np.clip((front - arch_here - canvas.ys) / 30, 0, 1) - 0.12 * (canvas.xs > mid + 16)
    leaves = leafage(canvas, tufts, light, 3308, height=arch_here + 2)
    showing = laths & (fbm(canvas, 5, 5, 3317) > 0.55) & (canvas.ys > back - arch_here + 3)
    white_board(canvas, showing, 0.84 - 0.12 * (canvas.xs > mid + 10), arch_here)
    return leaves & ~showing


def arbor_front(canvas, left, right, mid, half, front, spring, arch_here, within):
    """Devant : les deux poteaux et l'arc à double lisse et barreaux, en bois peint en blanc."""
    side = canvas.xs + 0.5 > np.where(canvas.xs < mid, left, right)
    posts = ((np.abs(canvas.xs + 0.5 - left) <= 2.5) | (np.abs(canvas.xs + 0.5 - right) <= 2.5)) & (canvas.ys >= front - spring - 2) & (canvas.ys <= front)
    outer = within & (np.abs(canvas.ys - (front - arch_here - 2)) <= 1)
    inner = within & (np.abs(canvas.ys - (front - arch_here + 3)) <= 1) & (np.abs(canvas.xs + 0.5 - mid) <= half - 1)
    rungs = within & (canvas.ys > front - arch_here - 2) & (canvas.ys < front - arch_here + 3) & ((canvas.xs + 0.5 - mid) % 6 < 1.2)
    white_board(canvas, posts, 0.86 - 0.3 * side - 0.12 * (canvas.ys > front - 10), standing(canvas, front))
    white_board(canvas, outer | inner | rungs, 0.92 - 0.22 * inner - 0.25 * rungs - 0.12 * (canvas.xs > mid + 12), arch_here)
    canvas.paint(posts & (canvas.xs + 0.5 < np.where(canvas.xs < mid, left, right) - 1), RAMPS["whitewash"][6])
    caps = (np.abs(canvas.xs + 0.5 - left) <= 3) | (np.abs(canvas.xs + 0.5 - right) <= 3)        # les chapeaux des poteaux
    caps &= (canvas.ys >= front - spring - 4) & (canvas.ys <= front - spring - 2)
    white_board(canvas, caps, 0.95 - 0.3 * side, standing(canvas, front))
    outline(canvas, posts | outer | inner | rungs | caps)


def vine(canvas, points, rng, every, radius, skip=(), offset=(2.2, 0.0), lift=0.0):
    """Une plante grimpante le long de `points` : sa tige, et des grappes de feuilles tous les `every` points, décalées
    de `offset` (x) d'un côté puis de l'autre, et relevées de `lift`. Rend (la tige, les grappes)."""
    points = np.asarray(points, float)
    stem, _ = local_stroke(canvas, points, 1.6, 1.0)
    clusters = np.zeros(canvas.xs.shape, bool)
    lengths = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(points, axis=0).T))])
    for index, at in enumerate(np.arange(every * 0.5, lengths[-1], every)):
        if index in skip:
            continue
        side = 1 if index % 2 else -1
        x = np.interp(at, lengths, points[:, 0]) + side * offset[0] + rng.uniform(-1, 1)
        y = np.interp(at, lengths, points[:, 1]) + side * offset[1] - lift + rng.uniform(-1.5, 1.5)
        size = radius * rng.uniform(0.75, 1.15)
        clusters |= ellipse(canvas, x, y, size, size * 0.85)[0]
    return stem, clusters


def climbers(canvas, left, right, mid, half, front, arch_z, roof_leaves, rng):
    """Le rosier qui monte en vrille autour du poteau de l'ouest, court sur l'arc et en retombe ; la clématite du
    poteau de l'est ; les roses en bouquets, les clématites, les boutons. Le bois blanc se voit entre les grappes."""
    rise = np.linspace(0, 1, 60)
    spiral = [(left + 3.2 * np.sin(level * 15), front - 1 - level * 60) for level in rise]
    over = [(mid - np.cos(angle) * half, front - arch_z(mid - np.cos(angle) * half) - 1) for angle in np.linspace(0.02, 0.62, 30) * np.pi]
    rose_stem, rose_leaves = vine(canvas, spiral, rng, 6, 3.4, skip=(4, 5, 8), offset=(4.5, 0))
    arch_stem, arch_leaves = vine(canvas, over, rng, 6.5, 3.8, skip=(3,), offset=(0, 1.5), lift=4.5)
    rose_stem |= arch_stem
    rose_leaves |= arch_leaves | ellipse(canvas, left - 1, front - 4, 7, 4.5)[0]
    sprays = np.zeros(canvas.xs.shape, bool)
    for drop_x, length in ((mid - 13, 12), (mid - 3, 18)):           # les rameaux qui retombent de l'arc
        top = front - arch_z(drop_x) + 2
        spray_stem, spray = vine(canvas, [(drop_x, top), (drop_x + 2, top + length * 0.6), (drop_x + 1, top + length)], rng, 4.5, 2.8)
        sprays |= spray | spray_stem
    climb = [(right + 2.6 * np.sin(level * 11 + 1), front - 1 - level * 58) for level in rise]
    over_east = [(mid - np.cos(angle) * half, front - arch_z(mid - np.cos(angle) * half) - 1) for angle in np.linspace(0.98, 0.66, 18) * np.pi]
    clematis_stem, clematis_leaves = vine(canvas, climb, rng, 7.5, 3.0, skip=(2, 3, 6), offset=(4.0, 0))
    east_stem, east_leaves = vine(canvas, over_east, rng, 7, 3.2, offset=(0, 1.5), lift=4.5)
    clematis_stem |= east_stem
    clematis_leaves |= east_leaves
    rose_leaves = (rose_leaves | sprays) & (fbm(canvas, 3, 3, 3309) > 0.2)
    clematis_leaves &= ~rose_leaves
    canvas.paint(rose_stem | clematis_stem, to_ramp(0.35 + 0.2 * (canvas.ys % 3 == 0), RAMPS["fen"]))
    light = 0.46 + 0.14 * (canvas.xs < left + 3) + 0.1 * np.clip((front - 40 - canvas.ys) / 40, 0, 1)
    foliage = leafage(canvas, rose_leaves, light, 3310, height=standing(canvas, front))
    foliage |= leafage(canvas, clematis_leaves, light - 0.02, 3316, ("leaf", "fen_warm"), standing(canvas, front))
    outline(canvas, foliage | roof_leaves)
    blooms = np.zeros(canvas.xs.shape, bool)
    lifted = standing(canvas, front, 4)
    clusters = [(left - 2, front - 8, 0), (left + 3, front - 34, 1), (left + 1, front - 56, 0), (mid - 16, front - arch_z(mid - 16) - 2, 1),
                (mid - 3, front - arch_z(mid - 3), 0), (mid - 12, front - arch_z(mid - 12) + 12, 0), (mid - 2, front - arch_z(mid) + 17, 1)]
    clusters += [(x, y, index % 2) for index, (x, y) in enumerate(spots_in(roof_leaves & (canvas.xs < mid + 10), 6, rng))]
    for x, y, colour in clusters:                                   # les roses en bouquets, chacun d'une couleur
        for _ in range(int(rng.integers(3, 6))):
            blooms |= rose(canvas, x + rng.uniform(-4, 4), y + rng.uniform(-3, 3), rng.uniform(2.0, 2.8), ROSES[colour], lifted)
    for x, y in spots_in((clematis_leaves | roof_leaves & (canvas.xs > mid + 8)) & ~blooms, 10, rng):
        blooms |= clematis(canvas, x, y, rng.uniform(3.4, 4.2), white=rng.random() < 0.2, height=lifted)
    for x, y in spots_in(foliage & ~blooms, 12, rng):              # les boutons
        canvas.paint(box(canvas, x, y, x, y + 1), RAMPS["geranium"][1])
        dot(canvas, int(x), int(y) + 2, RAMPS["fen"][4])
    darken(canvas, shift(blooms, 1, 1) & (foliage | roof_leaves) & ~blooms, (0.55, 0.55, 0.75))


def hollyhock(canvas, x, ground, tall, ramp_name, rng):
    """Une rose trémière : une haute tige raide, de larges feuilles rêches en bas, de grandes fleurs en coupe tout du
    long, plus petites en montant, des boutons verts au bout."""
    lean = rng.uniform(-3, 3)
    top = (x + lean, ground - tall)
    stem, along = local_stroke(canvas, bezier((x, ground), (x + lean * 0.2, ground - tall * 0.5), top, 40), 2.0, 1.2)
    paint_ramps(canvas, stem, 0.4 + 0.15 * (canvas.xs + 0.5 < x + lean * (1 - along)), ("fen",), normal=FACADE_NORMAL, height=standing(canvas, ground))
    plant = stem
    for index in range(4):                                          # les feuilles du bas, rondes et lobées
        side = -1 if index % 2 else 1
        leaf_y = ground - 6 - index * 6
        leaf, major, minor = ellipse(canvas, x + side * (4 + index * 0.5), leaf_y, 5 - index * 0.6, 3.6 - index * 0.4)
        leaf &= noise_2d(canvas, 1.2, 1.2, 3320 + index) > 0.15
        paint_ramps(canvas, leaf, 0.45 - 0.25 * (major + minor) / 2 - 0.08 * index, ("fen", "fen_warm"), 0.4, normal=dome_normal(major, minor),
                    height=standing(canvas, ground))
        plant |= leaf
    outline(canvas, plant)
    flowers = np.zeros(canvas.xs.shape, bool)
    for index in range(14):
        at = 0.28 + 0.66 * index / 13
        fx = x + lean * at + (2.0 if index % 2 else -2.0) * (1 - at * 0.6)
        fy = ground - tall * at
        radius = 4.4 - 2.6 * at
        flower, major, minor = ellipse(canvas, fx, fy, radius, radius * 0.9)
        ring = np.hypot(major, minor)
        value = 0.62 - 0.25 * (major + minor) / 2 + 0.18 * (ring > 0.7) - 0.35 * (ring < 0.32)
        if at > 0.85:
            paint_ramps(canvas, flower, 0.5 - 0.2 * major, ("fen_warm",), normal=UP, height=standing(canvas, ground))
        else:
            paint_ramps(canvas, flower, value, (ramp_name,), normal=dome_normal(major, minor), height=standing(canvas, ground))
        flowers |= flower
    outline(canvas, flowers)


def bench(canvas, x0, x1, seat_front, seat_back):
    """Le banc de jardin en chêne : l'assise mince vue de dessus, sa tranche, le dossier à deux lattes ajourées sur ses
    montants, les accoudoirs, les pieds de devant."""
    seat_z, arm_z, back_z, wood = 11, 19, 26, ("oak",)
    across = (canvas.xs - x0) / max(x1 - x0, 1)
    uprights = box(canvas, x0 + 1, seat_back - back_z, x0 + 2, seat_back - seat_z) | box(canvas, x1 - 2, seat_back - back_z, x1 - 1, seat_back - seat_z)
    slats = box(canvas, x0 + 1, seat_back - back_z + 1, x1 - 1, seat_back - back_z + 3) | box(canvas, x0 + 1, seat_back - back_z + 6, x1 - 1, seat_back - back_z + 8)
    slat_row = (canvas.ys - seat_back + back_z - 1) % 5
    paint_ramps(canvas, slats | uprights, 0.34 - 0.14 * across + 0.24 * (slat_row == 0) * slats, wood, normal=FACADE_NORMAL, height=standing(canvas, seat_back))
    seat = box(canvas, x0, seat_back - seat_z, x1, seat_front - seat_z)
    edge = box(canvas, x0, seat_front - seat_z + 1, x1, seat_front - seat_z + 2)
    legs = box(canvas, x0 + 1, seat_front - seat_z + 3, x0 + 2, seat_front) | box(canvas, x1 - 2, seat_front - seat_z + 3, x1 - 1, seat_front)
    grain = fbm(canvas, 8, 1, 3313) - 0.5
    plank_line = (canvas.ys - seat_back + seat_z) % 3 == 2
    paint_ramps(canvas, seat, 0.78 - 0.22 * across + 0.1 * grain - 0.16 * plank_line, wood, normal=UP, height=seat_z)
    paint_ramps(canvas, edge, 0.42 - 0.15 * across, wood, normal=FACADE_NORMAL, height=seat_z - 1)
    paint_ramps(canvas, legs, 0.32, wood, normal=FACADE_NORMAL, height=standing(canvas, seat_front))
    darken(canvas, box(canvas, x0 + 2, seat_front - seat_z + 3, x1 + 1, seat_front) & ~legs, (0.7, 0.7, 0.86))
    arms = np.zeros(canvas.xs.shape, bool)
    for arm_x in (x0, x1 - 1):                                       # les accoudoirs, du dossier au bord de l'assise
        post = box(canvas, arm_x, seat_front - arm_z + 1, arm_x + 1, seat_front - seat_z)
        rest = box(canvas, arm_x - 1, seat_back - arm_z, arm_x + 2, seat_front - arm_z)
        paint_ramps(canvas, post, 0.4, wood, normal=FACADE_NORMAL, height=standing(canvas, seat_front))
        paint_ramps(canvas, rest, 0.82 - 0.3 * (canvas.xs > arm_x) - 0.1 * (canvas.ys > seat_front - arm_z - 1), wood, normal=UP, height=arm_z)
        arms |= post | rest
    outline(canvas, seat | edge | legs | uprights | slats | arms)


def hive_stand(canvas, x0, x1, ground):
    """La planche des ruches, sur deux piquets fichés en terre : son dessus clair, sa tranche, l'ombre dessous. Rend
    la ligne de l'écran où les ruches se posent."""
    top_z = 13
    top = box(canvas, x0, ground - top_z - 5, x1, ground - top_z)
    face = box(canvas, x0, ground - top_z + 1, x1, ground - top_z + 2)
    stakes = box(canvas, x0 + 3, ground - top_z + 3, x0 + 5, ground) | box(canvas, x1 - 5, ground - top_z + 3, x1 - 3, ground)
    contact_shadow(canvas, box(canvas, x0 + 1, ground - 3, x1 + 3, ground + 1), alpha=90)
    across = (canvas.xs - x0) / max(x1 - x0, 1)
    paint_ramps(canvas, stakes, 0.42 - 0.15 * ((canvas.xs - x0) % (x1 - x0 - 6) > 1), ("wood",), normal=FACADE_NORMAL, height=standing(canvas, ground))
    paint_ramps(canvas, top, 0.66 - 0.18 * across + 0.1 * (fbm(canvas, 7, 1, 3314) - 0.5), ("oak", "sandstone"), 0.4, normal=UP, height=top_z)
    paint_ramps(canvas, face, 0.38 - 0.12 * across, ("oak",), normal=FACADE_NORMAL, height=top_z - 1)
    outline(canvas, top | face | stakes)
    return ground - top_z - 2


def skep(canvas, x, base, half_width, tall, seed, hackle):
    """Une ruche en cloche de paille cousue : des boudins de paille serrés en spirale, éclairés au nord-ouest, les
    points de ronce qui les lient, l'entrée en demi-lune au pied ; `hackle` : coiffée d'un capuchon de paille."""
    up = base - canvas.ys - 0.5
    frac = np.clip(up / tall, 0, 1)
    width = half_width * np.clip(1 - frac ** 1.7, 0, 1) ** 0.55
    across = (canvas.xs + 0.5 - x) / np.maximum(width, 0.5)
    body = (np.abs(across) <= 1) & (up >= 0) & (up <= tall)
    coil = np.floor(up / 2.4)
    within_coil = (up % 2.4) / 2.4
    stitch = ((np.floor((canvas.xs + 0.5 - x) / 3) + coil) % 2 == 0) & (np.abs(within_coil - 0.55) < 0.22) & ((canvas.xs % 3) == 1)
    value = 0.66 - 0.3 * across + 0.18 * (within_coil < 0.4) - 0.22 * (within_coil > 0.85) + 0.15 * (frac > 0.8) - 0.12 * stitch
    normal = np.stack([across, np.full(across.shape, 0.7), np.full(across.shape, 0.4 + frac)], -1)
    paint_ramps(canvas, body, value, ("straw", "sand"), 0.25 + 0.2 * (noise_2d(canvas, 1, 2, seed) - 0.5), normal=normal, height=np.clip(up + 13, 0, RELIEF_TOP))
    door = body & (up < 3.2) & (np.abs(canvas.xs + 0.5 - x - 1) < 2.2 - 0.4 * up)
    canvas.paint(door, RAMPS["cave_dark"][1])
    solid = body
    if hackle:
        cap_up = base - canvas.ys - 0.5 - tall + 6
        ragged = 2.5 * (noise_2d(canvas, 1, 6, seed + 1) - 0.5)
        cap = (cap_up >= -1 + ragged) & (cap_up <= 9) & (np.abs(canvas.xs + 0.5 - x) <= (half_width + 2) * (1 - np.clip(cap_up, 0, 9) / 10))
        straws = (canvas.xs % 2 == 0)
        paint_ramps(canvas, cap, 0.52 - 0.3 * (canvas.xs + 0.5 - x) / (half_width + 2) + 0.12 * straws + 0.12 * (cap_up > 6), ("straw", "sandstone"), 0.55,
                    normal=UP, height=np.clip(base - canvas.ys + 13, 0, RELIEF_TOP))
        solid |= cap
    outline(canvas, solid)


FLOWER_KINDS = {"geranium": ("geranium", 1.6, 9), "daisy": ("whitewash", 1.5, 8), "lavender": (CLEMATIS, 1.0, 14),
                "forget_me_not": ("forget_me_not", 1.4, 10)}


def flower_pot(canvas, x, foot_y, kind, rng):
    """Un pot de terre cuite, son bord roulé, et sa plante en fleurs : géranium, marguerites, lavande ou myosotis."""
    tall, half_top = 8, 5
    up = foot_y - canvas.ys - 0.5
    width = half_top - 1.4 * (1 - up / tall)
    pot = (np.abs(canvas.xs + 0.5 - x) <= width) & (up >= 0) & (up <= tall)
    across = (canvas.xs + 0.5 - x) / half_top
    paint_ramps(canvas, pot, 0.62 - 0.32 * across - 0.12 * (up < 2), ("roof_tile",), normal=FACADE_NORMAL, height=np.clip(up, 0, None))
    lip = pot & (up > tall - 2)
    paint_ramps(canvas, lip, 0.8 - 0.3 * across, ("roof_tile",), normal=UP, height=tall)
    bloom_ramp, bloom_size, plant_tall = FLOWER_KINDS[kind]
    plant = np.zeros(canvas.xs.shape, bool)
    if kind == "lavender":                                          # des épis dressés en éventail
        for index in range(7):
            lean = (index - 3) * 1.4
            spike, along = local_stroke(canvas, segment((x + lean * 0.3, foot_y - tall), (x + lean, foot_y - tall - plant_tall + abs(lean) * 0.6), 12), 1.2)
            paint_ramps(canvas, spike & (along < 0.55), 0.4 + 0.2 * (lean < 0), ("scrub",), normal=UP, height=standing(canvas, foot_y))
            paint_ramps(canvas, spike & (along >= 0.55), 0.45 + 0.3 * (along > 0.8) + 0.15 * (lean < 0), CLEMATIS, 0.35, normal=UP,
                        height=standing(canvas, foot_y), steps=2)
            plant |= spike
    else:
        dome = ellipse(canvas, x, foot_y - tall - plant_tall * 0.35, half_top + 1.5, plant_tall * 0.45)[0]
        dome &= fbm(canvas, 3, 3, int(x) * 7 + 1) > 0.3
        plant |= leafage(canvas, dome, 0.6 - 0.2 * (canvas.xs > x), int(x) * 7, ("leaf", "fen_warm"), standing(canvas, foot_y), (2.6, 2.2))
        for fx, fy in spots_in(dome & (canvas.ys < foot_y - tall - 1), 6, rng):
            flower = ellipse(canvas, fx, fy, bloom_size, bloom_size * 0.85)[0]
            paint_ramps(canvas, flower, 0.72 - 0.25 * (canvas.xs > fx) - 0.15 * (canvas.ys > fy), (bloom_ramp,), normal=UP, height=standing(canvas, foot_y))
            if kind == "daisy":
                dot(canvas, int(fx), int(fy), RAMPS["buttercup"][3])
            plant |= flower
    contact_shadow(canvas, ellipse(canvas, x + 2, foot_y, half_top + 1, 1.8)[0], alpha=100)
    outline(canvas, pot | plant)


def meadow_flowers(canvas, x0, x1, y0, y1, rng):
    """Les fleurs semées dans l'herbe de l'îlot : pâquerettes, boutons d'or, myosotis (des points posés à plat)."""
    for _ in range(26):
        x, y = rng.uniform(x0 + 1, x1 - 1), rng.uniform(y0, y1)
        if canvas.rgba[int(y), int(x), 3] == 255:
            continue
        kind = rng.choice(["daisy", "buttercup", "forget_me_not"], p=[0.5, 0.3, 0.2])
        if kind == "daisy":
            canvas.paint(box(canvas, x - 1, y, x + 1, y) | box(canvas, x, y - 1, x, y + 1), RAMPS["whitewash"][6], normal=UP, height=1)
            dot(canvas, int(x), int(y), RAMPS["buttercup"][3])
        else:
            ramp = RAMPS["buttercup" if kind == "buttercup" else "forget_me_not"]
            canvas.paint(box(canvas, x, y, x + 1, y), ramp[3 if kind == "buttercup" else 2], normal=UP, height=1)
            dot(canvas, int(x), int(y) - 1, ramp[-1])


PIECES = [
    landmark_piece(ARBOR, 6, 7, flower_arbor),
]
