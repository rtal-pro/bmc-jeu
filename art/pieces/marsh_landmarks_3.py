"""Le grand arbre de Bourrasque (lot 7, lieu D, au bout du grand ponton ; conception, « Les pièces ») :
`marsh_great_tree`, un saule blanc têtard géant, très vieux. Magique sans être fantastique : rien qu'un vrai saule,
mais énorme, et la lumière de juin dedans.

- Le fût, court et énorme, noueux, couvert d'une écorce aux crêtes entrelacées, la mousse à l'ouest et les lichens ;
  à son pied, le creux (le cœur pourri de l'arbre, une cavité noire aux lèvres roulées) ; les racines qui débordent
  sur le sol comme des doigts.
- La tête (la « trogne ») : le renflement bosselé où l'on coupait les perches ; il y pousse une fougère, de la mousse
  et un jeune sureau en fleurs (les graines que les oiseaux y laissent).
- La couronne : de grosses branches en éventail, qui partent toutes de la tête, et un feuillage étroit vert-gris, au
  revers argenté (les feuilles des saules du marais : pieces/marsh_trees.WILLOW_LEAVES), par grosses touffes, chaque
  feuille dessinée ; celles qui se retournent luisent, et quelques-unes scintillent au soleil.
- En juin, le saule lâche son coton : quelques flocons blancs flottent sous la couronne.
- Un petit banc de planches à son pied, à l'est : la seule chose humaine.

L'emprise du plan (CONSTRUCTION_PIECES) est le pied du tronc ; la couronne déborde largement. Le relief monte avec
l'arbre et plafonne aux 255 points que porte la sauvegarde (comme les tours du marais).
"""
import numpy as np
from kit.canvas import darken, fbm, grow, noise_2d, outline, shade, shift
from kit.charter import RAMPS
from kit.house_parts import FACADE_NORMAL, UP, box
from kit.strokes import bezier, contact_shadow, ellipse
from pieces.marsh_landmarks import RELIEF_TOP, footprint, landmark_piece, local_stroke, paint_ramps, standing
from pieces.marsh_trees import WILLOW_LEAVES

TREE = "marsh_great_tree"
BARK = ("bark", "fen_earth", "sandstone")          # l'écorce du vieux fût : brun, terre, gris
LIMB_BARK = ("sandstone", "fen_earth")            # celle des branches, plus lisse et plus grise
SILVER = "chalk_cool"                              # le revers argenté des feuilles
# Le profil du fût : (hauteur au-dessus du pied de devant, demi-largeur), en points.
PROFILE = ((0, 50), (8, 42), (22, 36), (50, 32), (76, 35), (98, 44), (114, 54), (124, 52), (130, 44))


def great_tree(canvas):
    rng = np.random.default_rng(2301)
    west, east, north, foot = footprint(canvas, TREE)
    centre = (west + east) / 2
    base = foot - 6                                                # le pied du fût, devant
    head = base - 118                                              # la tête, d'où partent les branches
    contact_shadow(canvas, ellipse(canvas, centre + 6, base + 1, 92, 9)[0], alpha=90)
    contact_shadow(canvas, ellipse(canvas, centre + 4, base, 60, 6)[0], alpha=130)
    leaves = leaf_field(canvas, 3, 3.7, 1.1, 2311)
    limbs = limb_plan(centre, head, rng)
    clusters = cluster_plan(canvas, limbs, rng)
    fields = (noise_2d(canvas, 4, 4, 2312) - 0.5,                           # le bord déchiqueté des touffes
              np.sin(2 * np.pi * (canvas.xs + 4 * fbm(canvas, 8, 20, 2313)) / 7),   # les rameaux droits, sous les feuilles
              shade((canvas.xs - centre) / 150, (canvas.ys - 130) / 120, 0.8))      # la couronne entière, comme une seule boule
    canopy = np.zeros(canvas.xs.shape, bool)
    for cluster in [cluster for cluster in clusters if cluster[4] == 0]:
        canopy |= leaf_cluster(canvas, leaves, fields, cluster, canopy)
    wood = np.zeros(canvas.xs.shape, bool)
    for limb in limbs:
        wood |= paint_limb(canvas, limb, base, rng)
    trunk = bole(canvas, centre, base, head, 2321)
    epiphytes(canvas, centre, head, rng)
    for cluster in [cluster for cluster in clusters if cluster[4] == 1]:
        canopy |= leaf_cluster(canvas, leaves, fields, cluster, canopy)
    roots = root_spread(canvas, centre, base, 2331)
    seat = bench(canvas, centre + 58, foot + 2)
    outline(canvas, (canvas.rgba[..., 3] == 255) & (canopy | wood | trunk | roots | seat | grow(trunk, 3)))
    shoots(canvas, canopy, [cluster for cluster in clusters if cluster[1] < head - 150], centre, rng)
    fluff(canvas, centre, head, base, rng)
    np.minimum(canvas.height, RELIEF_TOP, out=canvas.height)


# ---------------------------------------------------------------- le fût, le creux, les racines

def bole(canvas, centre, base, head, seed):
    """Le fût : court, énorme, noueux, un peu tordu ; la tête bosselée au-dessus ; le creux au pied. Rend son masque."""
    rng = np.random.default_rng(seed)
    rise = base - canvas.ys
    heights, widths = zip(*PROFILE)
    wobble = np.interp(rise, np.arange(0, 140, 10), rng.uniform(-5, 5, 14))
    wobble_right = np.interp(rise, np.arange(0, 140, 10), rng.uniform(-5, 5, 14))
    axis = centre + 4 * np.sin(rise / 38)
    half = np.interp(rise, heights, widths)
    left_edge, right_edge = axis - half - wobble, axis + half + wobble_right
    body = (rise >= 0) & (rise <= PROFILE[-1][0]) & (canvas.xs + 0.5 >= left_edge) & (canvas.xs + 0.5 <= right_edge)
    knobs = np.zeros(body.shape, bool)
    for offset, lift, radius_x, radius_y in ((-40, 2, 16, 12), (-18, 10, 15, 11), (6, 13, 16, 11), (28, 8, 15, 11), (46, 0, 12, 10)):
        knobs |= ellipse(canvas, centre + offset, head - lift, radius_x, radius_y)[0]
    trunk = body | knobs
    across = np.clip((canvas.xs + 0.5 - axis) / np.maximum((right_edge - left_edge) / 2, 1), -1, 1)
    bark(canvas, trunk, across, base, seed + 1)
    for offset, lift in ((-40, 12), (-16, 19), (8, 22), (30, 17), (46, 9)):   # les moignons des perches coupées
        stub = ellipse(canvas, centre + offset, head - lift, 3.4, 2.4)[0]
        paint_ramps(canvas, stub, 0.75 - 0.25 * (canvas.xs > centre + offset), ("oak",), normal=UP, height=standing(canvas, base))
        paint_ramps(canvas, ellipse(canvas, centre + offset + 0.5, head - lift + 0.5, 1.6, 1.0)[0], 0.3, ("bark",))
    for burr_x, burr_y, radius in ((24, 40, 6), (34, 92, 7), (-34, 98, 5)):  # les broussins, des bosses d'écorce
        burr, major, minor = ellipse(canvas, centre + burr_x, base - burr_y, radius, radius * 0.75)
        burr &= trunk
        light = shade(major, minor, np.sqrt(np.clip(1 - major ** 2 - minor ** 2, 0.05, 1)))
        knobbly = noise_2d(canvas, 1.5, 1.5, seed + burr_y) - 0.5
        paint_ramps(canvas, burr, 0.25 + 0.45 * light + 0.3 * knobbly - 0.15 * across, BARK, 0.6 + 0.3 * knobbly,
                    normal=np.stack([major, minor, np.ones_like(major)], -1), height=standing(canvas, base))
        darken(canvas, grow(burr) & ~burr & trunk & (canvas.ys > base - burr_y), (0.72, 0.7, 0.8))
    hollow(canvas, centre - 6, base, 50, 16, seed + 2)
    sun_flecks = trunk & (fbm(canvas, 9, 7, seed + 3) > 0.66) & (across < 0.2) & (canvas.ys > head + 10)
    darken(canvas, sun_flecks, (1.2, 1.12, 0.98))                          # le soleil qui passe à travers la couronne
    return trunk


def bark(canvas, mask, across, base, seed):
    """L'écorce du vieux saule : de grosses crêtes qui ondulent et se rejoignent, des fissures profondes entre elles,
    éclairée à l'ouest ; la mousse dans les creux du côté ouest, les lichens jaunes et gris-vert."""
    arc = np.arcsin(across) * 32                                            # le pourtour, déroulé
    sway = 7 * (fbm(canvas, 9, 22, seed) - 0.5) + 4 * (fbm(canvas, 4, 7, seed + 1) - 0.5)
    phase = 2 * np.pi * (arc + sway) / 5.5
    ridge, slope = np.cos(phase), np.sin(phase)
    breaks = (noise_2d(canvas, 3, 6, seed + 2) > 0.74) & (ridge > 0)       # les crêtes qui se coupent et se rejoignent
    furrow = (ridge < -0.72) & ~breaks
    value = 0.6 - 0.34 * across + 0.1 * ridge - 0.08 * slope - 0.22 * furrow + 0.12 * (ridge > 0.85) * (slope < 0)
    value = value + 0.08 * (fbm(canvas, 10, 10, seed + 7) - 0.5)
    choice = np.clip(0.72 + 0.25 * ridge + 0.3 * (fbm(canvas, 12, 12, seed + 3) - 0.5) - 0.35 * furrow, 0, 1)
    normal = np.stack([across + 0.3 * slope, np.ones_like(across), np.zeros_like(across)], -1)
    paint_ramps(canvas, mask, value, BARK, choice, normal=normal, height=standing(canvas, base))
    patch = fbm(canvas, 11, 9, seed + 4) - 0.25 * across                    # la mousse en coussins, à l'ouest
    tufts = noise_2d(canvas, 2.5, 2, seed + 8)
    moss = mask & (patch > 0.7) & ((tufts > 0.3) | (patch > 0.8))
    lit = tufts - noise_2d(canvas, 2.5, 2, seed + 9) * 0.3
    paint_ramps(canvas, moss, 0.22 + 0.45 * lit + 0.15 * (patch - 0.7) * 4 - 0.1 * across - 0.15 * furrow, ("moss_wool", "fen"),
                0.05 + 0.3 * (lit > 0.55))
    lichen = mask & ~moss & (ridge > 0.5) & (noise_2d(canvas, 1.5, 1.5, seed + 5) > 0.93)
    paint_ramps(canvas, lichen, 0.6 + 0.2 * (across < 0), ("gorse", "chalk_cool"), (noise_2d(canvas, 3, 3, seed + 6) > 0.6).astype(float), steps=1)


def hollow(canvas, x, base, tall, half, seed):
    """Le creux du pied : une arche noire irrégulière, ses lèvres d'écorce roulées vers l'intérieur, au fond des
    feuilles mortes et deux petits champignons pâles."""
    rise = base - canvas.ys
    width = half * np.sqrt(np.clip(1 - (np.clip(rise, 0, tall) / tall) ** 1.6, 0, 1)) + 2.5 * (noise_2d(canvas, 1, 6, seed) - 0.5)
    cavity = (rise >= 1) & (rise <= tall) & (np.abs(canvas.xs + 0.5 - x - 0.06 * rise) <= width)
    lips = grow(cavity, 4) & ~cavity & (rise >= 0)
    side = np.sign(canvas.xs + 0.5 - x - 0.06 * rise)
    paint_ramps(canvas, lips, 0.62 - 0.3 * (side > 0) + 0.15 * (rise > tall - 4), BARK, 0.6, normal=FACADE_NORMAL, height=standing(canvas, base))
    canvas.paint(lips & grow(cavity, 1), RAMPS["bark"][0])
    depth = np.clip(1 - np.abs(canvas.xs + 0.5 - x) / (half + 1), 0, 1)
    paint_ramps(canvas, cavity, 0.28 - 0.25 * depth + 0.12 * (side < 0) * (np.abs(canvas.xs + 0.5 - x) > half - 4), ("cave_dark",),
                normal=FACADE_NORMAL, height=standing(canvas, base))
    litter = cavity & (rise < 5 + 3 * noise_2d(canvas, 3, 1, seed + 3)) & (noise_2d(canvas, 1, 1, seed + 1) > 0.5)   # les feuilles mortes
    paint_ramps(canvas, litter, 0.1 + 0.4 * noise_2d(canvas, 1, 1, seed + 2) - 0.15 * depth, ("oak", "wrack_brown"), 0.5)
    for cap_x, cap_y in ((x - 6, base - 5), (x - 2, base - 3)):
        cap = ellipse(canvas, cap_x, cap_y, 2.4, 1.3)[0]
        stem = box(canvas, cap_x - 0.5, cap_y, cap_x, cap_y + 2)
        paint_ramps(canvas, stem, 0.7, ("linen",))
        paint_ramps(canvas, cap, 0.85 - 0.35 * (canvas.xs > cap_x), ("shell",), normal=UP, height=4)
    darken(canvas, cavity & (rise > tall - 12), (0.6, 0.6, 0.75))


def root_spread(canvas, centre, base, seed):
    """Les racines qui débordent du pied et s'enfoncent dans le sol, comme des doigts : moussues sur le dessus."""
    rng = np.random.default_rng(seed)
    roots = np.zeros(canvas.xs.shape, bool)
    for start, control, end, width in (((-40, -6), (-56, -1), (-72, 3), 15), ((-28, 0), (-36, 5), (-44, 8), 12),
                                       ((-12, 2), (-15, 6), (-18, 9), 10), ((24, 2), (30, 6), (37, 9), 11),
                                       ((38, -3), (52, 0), (66, 3), 14), ((44, -10), (58, -10), (70, -7), 9)):
        points = bezier((centre + start[0], base + start[1]), (centre + control[0], base + control[1]), (centre + end[0], base + end[1]), 24)
        root, along, offset_x, offset_y = local_stroke(canvas, points, width, 6, across=True)
        root &= ~roots
        lift = np.sqrt(np.clip(1 - offset_x ** 2 - offset_y ** 2, 0.05, 1))
        light = shade(offset_x, offset_y, lift)
        value = 0.18 + 0.6 * light + 0.12 * (noise_2d(canvas, 2, 1, seed) - 0.5) - 0.3 * np.clip((along - 0.7) / 0.3, 0, 1)
        paint_ramps(canvas, root, value, BARK, 0.5, normal=np.stack([offset_x, offset_y, lift], -1), height=np.clip(width * (1 - along) * 0.7, 0, 20))
        moss = root & (offset_y < -0.2) & (fbm(canvas, 5, 4, seed + 1) > 0.45)
        paint_ramps(canvas, moss, 0.3 + 0.45 * light, ("moss_wool", "fen"), 0.25)
        roots |= root
    return roots


# ---------------------------------------------------------------- les branches et la couronne

def limb_plan(centre, head, rng):
    """Les grosses branches en éventail, toutes nées de la tête : elles partent vers l'extérieur puis se redressent
    (en vase), chacune avec son coude. Rend (départ, appui de la courbe, bout, largeur)."""
    limbs = []
    count = 9
    for index in range(count):
        spread = (index - (count - 1) / 2) / ((count - 1) / 2)           # -1 à l'ouest, 1 à l'est
        angle = spread * 0.98 + rng.uniform(-0.1, 0.1) + (0.16 if index == count // 2 else 0)
        length = 150 - 36 * abs(spread) + rng.uniform(-12, 8)
        start = (centre + spread * 40 + rng.uniform(-3, 3), head - 6 - 8 * (1 - abs(spread)))
        end = (start[0] + np.sin(angle) * length, start[1] - np.cos(angle) * length * 0.92)
        outward = angle * 1.45 + 0.25 * np.sign(spread + 1e-3)            # le départ, plus couché que le bout
        swing = rng.uniform(-10, 10)
        bend = (start[0] + np.sin(outward) * length * 0.5 + swing, start[1] - np.cos(outward) * length * 0.45)
        limbs.append((start, bend, end, 17 - 5 * abs(spread)))
    return limbs


def paint_limb(canvas, limb, base, rng):
    """Une grosse branche : un cylindre d'écorce lisse et grise, éclairé à l'ouest, des anneaux et des lenticelles ;
    au bout, deux ou trois rameaux qui se perdent dans le feuillage."""
    start, bend, end, width = limb
    points = bezier(start, bend, end, 60)
    wood, along, offset_x, offset_y = local_stroke(canvas, points, width, 5, across=True)
    lift = np.sqrt(np.clip(1 - offset_x ** 2 - offset_y ** 2, 0.05, 1))
    light = shade(offset_x, offset_y, lift)
    across = np.sign(offset_x) * np.hypot(offset_x, offset_y)
    streak = np.abs(((across * 2.6 + 0.9 * noise_2d(canvas, 2, 6, int(start[0]))) % 1) - 0.5) < 0.13   # les fissures, le long de la branche
    knots = (noise_2d(canvas, 3, 3, int(end[0])) > 0.84) & (np.abs(across) < 0.6)
    value = 0.24 + 0.58 * light - 0.16 * streak - 0.2 * knots + 0.08 * (fbm(canvas, 4, 4, int(end[0])) - 0.5)
    paint_ramps(canvas, wood, value, LIMB_BARK, np.clip(0.3 + 0.35 * along + 0.2 * streak, 0, 1), normal=np.stack([offset_x, offset_y, lift], -1),
                height=standing(canvas, base))
    moss = wood & (along < 0.35) & (offset_x < -0.2) & (fbm(canvas, 6, 6, int(start[1])) > 0.55)
    paint_ramps(canvas, moss, 0.4 + 0.3 * light, ("moss_wool", "fen"), 0.4)
    for _ in range(int(rng.integers(2, 4))):                               # les rameaux
        fork = points[int(rng.uniform(0.6, 0.85) * len(points))]
        reach = rng.uniform(20, 36)
        turn = np.arctan2(end[1] - fork[1], end[0] - fork[0]) + rng.uniform(-0.7, 0.7)
        tip = (fork[0] + np.cos(turn) * reach, fork[1] + np.sin(turn) * reach)
        twig, _, twig_x, twig_y = local_stroke(canvas, bezier(fork, ((fork[0] + tip[0]) / 2, (fork[1] + tip[1]) / 2 - 4), tip, 20), 4, 1.5, across=True)
        twig &= ~wood
        paint_ramps(canvas, twig, 0.3 + 0.4 * shade(twig_x, twig_y, 0.6), LIMB_BARK, 0.6, height=standing(canvas, base))
        wood |= twig
    return wood


def cluster_plan(canvas, limbs, rng):
    """Les touffes du feuillage : (x, y, rayon en x, rayon en y, plan) ; plan 0 derrière les branches, 1 devant.
    Le long de chaque branche dès la mi-longueur (les branches s'y perdent), plus grosses vers le bout ; entre deux
    bouts voisins (le haut de l'éventail) ; quelques touffes pendantes sous les branches du bord."""
    centre = limbs[len(limbs) // 2][0][0]
    head = max(limb[0][1] for limb in limbs)
    clusters = [(centre - 34, head - 96, 36, 28, 0), (centre + 30, head - 104, 36, 28, 0)]   # le fond de la couronne, derrière l'éventail
    for index, (start, bend, end, _) in enumerate(limbs):
        path = bezier(start, bend, end, 21)
        for fraction, size in ((0.5, 15), (0.68, 19), (0.84, 23), (1.0, 26)):
            point = path[int(fraction * 20)]
            reach = rng.uniform(0, 8)
            turn = rng.uniform(0, 2 * np.pi)
            radius = size * rng.uniform(0.85, 1.15)
            clusters.append((point[0] + np.cos(turn) * reach, point[1] + np.sin(turn) * reach, radius, radius * 0.82,
                             int(rng.uniform() < (0.35 if fraction < 0.6 else 0.5))))
        end_x, end_y = end
        clusters.append((end_x + rng.uniform(-10, 10), end_y - rng.uniform(10, 18), rng.uniform(20, 26), rng.uniform(16, 20), 0))
        if index + 1 < len(limbs):
            next_x, next_y = limbs[index + 1][2]
            clusters.append(((end_x + next_x) / 2, min(end_y, next_y) - rng.uniform(4, 12), rng.uniform(24, 30), rng.uniform(18, 22), 0))
            clusters.append(((end_x + next_x) / 2 + rng.uniform(-6, 6), (end_y + next_y) / 2 + rng.uniform(16, 26), rng.uniform(15, 20),
                             rng.uniform(12, 16), 1))
    for index in (0, 1, len(limbs) - 2, len(limbs) - 1):                    # les touffes pendantes des branches du bord
        start, bend, end, _ = limbs[index]
        for fraction in (0.6, 0.8):
            point = bezier(start, bend, end, 21)[int(fraction * 20)]
            clusters.append((point[0], point[1] + 14, rng.uniform(12, 16), rng.uniform(14, 18), 1))
    margin = 4
    return [(float(np.clip(x, radius_x + margin, canvas.width_px - radius_x - margin)), float(max(y, radius_y + margin)), radius_x, radius_y, plane)
            for x, y, radius_x, radius_y, plane in sorted(clusters, key=lambda cluster: cluster[1])]


def leaf_field(canvas, cell, length, width, seed):
    """Un champ de petites feuilles de saule, une par cellule d'une grille décalée au hasard : longues, étroites,
    effilées aux deux bouts, la plupart pendantes. Rend (couverte, teinte de -1 à 1, place le long de la feuille de -1
    à 1, revers argenté)."""
    rng = np.random.default_rng(seed)
    count = 128
    jitter_x, jitter_y = rng.uniform(0, 1, (count, count)), rng.uniform(0, 1, (count, count))
    angle = np.pi / 2 + rng.normal(0, 0.75, (count, count))
    tones, priority = rng.uniform(-1, 1, (count, count)), rng.uniform(0, 1, (count, count))
    turned = rng.uniform(0, 1, (count, count)) > 0.8
    cell_x, cell_y = np.floor(canvas.xs / cell).astype(int), np.floor(canvas.ys / cell).astype(int)
    best = np.full(canvas.xs.shape, -1.0)
    tone, along, silver = np.zeros(best.shape), np.zeros(best.shape), np.zeros(best.shape, bool)
    for step_y in (-1, 0, 1):
        for step_x in (-1, 0, 1):
            column, row = (cell_x + step_x) % count, (cell_y + step_y) % count
            dx = canvas.xs + 0.5 - (cell_x + step_x + jitter_x[row, column]) * cell
            dy = canvas.ys + 0.5 - (cell_y + step_y + jitter_y[row, column]) * cell
            cos, sin = np.cos(angle[row, column]), np.sin(angle[row, column])
            lengthwise = (dx * cos + dy * sin) / length
            crosswise = (-dx * sin + dy * cos) / width
            inside = (np.abs(lengthwise) <= 1) & (np.abs(crosswise) <= 1 - lengthwise ** 2)
            take = inside & (priority[row, column] > best)
            best[take], tone[take], along[take], silver[take] = priority[row, column][take], tones[row, column][take], lengthwise[take], turned[row, column][take]
    return best >= 0, tone, along, silver


def leaf_cluster(canvas, leaves, fields, cluster, behind):
    """Une touffe de feuillage : un dôme éclairé du nord-ouest, fait de feuilles une à une (leaf_field) ; entre elles,
    l'ombre du dedans ; sur le bord, seules les feuilles dépassent (une silhouette déchiquetée). Les feuilles
    retournées montrent leur revers argenté ; les plus éclairées scintillent. Son ombre tombe sur ce qui est derrière.
    Calculée dans sa seule fenêtre (une couronne en compte une soixantaine)."""
    x, y, radius_x, radius_y, plane = cluster
    ragged_field, rods_field, whole_field = fields
    rows = slice(int(max(y - radius_y * 1.5, 0)), int(min(y + radius_y * 1.5 + 1, canvas.height_px)))
    cols = slice(int(max(x - radius_x * 1.5, 0)), int(min(x + radius_x * 1.5 + 1, canvas.width_px)))
    covered, tone, along, silver = (field[rows, cols] for field in leaves)
    xs, ys = canvas.xs[rows, cols], canvas.ys[rows, cols]
    dx, dy = (xs + 0.5 - x) / radius_x, (ys + 0.5 - y) / radius_y
    distance = np.hypot(dx, dy)
    ragged = ragged_field[rows, cols]
    local = (distance < 0.74 + 0.22 * ragged) | covered & (distance < 1.16 + 0.3 * ragged)
    lift = np.sqrt(np.clip(1 - distance ** 2, 0.03, 1))
    light = shade(dx, dy, lift)
    depth = np.clip((ys - 20) / 260, 0, 1)
    whole = whole_field[rows, cols]
    value = (0.3 + 0.4 * light + 0.48 * (whole - 0.5) - 0.1 * depth + 0.16 * tone * covered - 0.15 * ~covered
             + 0.05 * plane + 0.04 * rods_field[rows, cols])
    hue = np.clip(0.15 + 0.2 * (light - 0.5) + 0.2 * tone + 0.1 * plane, 0, 1)
    mask = np.zeros(canvas.xs.shape, bool)
    mask[rows, cols] = local
    darken(canvas, shift(mask, 3, 2) & ~mask & behind, (0.7, 0.72, 0.85))   # l'ombre de la touffe sur celles de derrière
    full_value, full_hue, normal = np.zeros(mask.shape), np.zeros(mask.shape), np.zeros(mask.shape + (3,))
    full_value[rows, cols], full_hue[rows, cols] = value, hue
    normal[rows, cols] = np.stack([dx, dy, lift], -1)
    paint_ramps(canvas, mask, full_value, WILLOW_LEAVES, full_hue, normal=normal, height=np.clip(canvas.height_px - 8 - canvas.ys, 0, RELIEF_TOP))
    sunlit = np.zeros(mask.shape, bool)                                     # le soleil sur le haut de la couronne, plus chaud
    sunlit[rows, cols] = local & covered & ~silver & (light > 0.6) & (whole > 0.58) & (tone > -0.3)
    paint_ramps(canvas, sunlit, full_value + 0.08, ("marram", "fen_warm"), 0.55)
    for kind, condition, ramp_value in (("turned", covered & silver & (light > 0.28), 0.42 + 0.5 * light + 0.15 * along),
                                        ("sparkle", covered & (light > 0.8) & (tone > 0.86) & (along < -0.55), np.ones(light.shape)),
                                        ("glimmer", covered & silver & (light > 0.86) & (tone > 0.6) & (np.abs(along) < 0.25), np.full(light.shape, 0.5))):
        spot = np.zeros(mask.shape, bool)
        spot[rows, cols] = local & condition
        spot_value = np.zeros(mask.shape)
        spot_value[rows, cols] = ramp_value
        paint_ramps(canvas, spot, spot_value, {"turned": (SILVER, "wet_chalk"), "sparkle": (SILVER,), "glimmer": ("trefoil",)}[kind], 0.75)
    return mask


# ---------------------------------------------------------------- ce qui pousse sur la tête, le banc, le coton

def epiphytes(canvas, centre, head, rng):
    """Sur la tête du saule : des coussins de mousse, une touffe de polypode (la fougère des vieux saules) et un jeune
    sureau, dont les ombelles crème sont ouvertes en juin."""
    for moss_x, moss_y, radius in ((-30, 14, 10), (-4, 20, 9), (20, 18, 10), (40, 8, 7)):
        cushion, major, minor = ellipse(canvas, centre + moss_x, head - moss_y, radius, radius * 0.4)
        cushion &= (major ** 2 + minor ** 2 < 0.7) | (noise_2d(canvas, 1.5, 1.5, moss_x + 98) > 0.4)
        paint_ramps(canvas, cushion, 0.2 + 0.45 * shade(major, minor, 0.7) + 0.25 * (noise_2d(canvas, 1, 1, moss_x + 99) - 0.5), ("moss_wool", "fen"), 0.25,
                    normal=UP, height=np.clip(canvas.height_px - 8 - canvas.ys, 0, RELIEF_TOP))
        outline(canvas, cushion, (0.5, 0.5, 0.62))
    fronds = np.zeros(canvas.xs.shape, bool)
    fern_x, fern_y = centre + 12, head - 20
    for index in range(7):                                                  # le polypode
        turn = -2.4 + index * 0.55 + rng.uniform(-0.1, 0.1)
        reach = rng.uniform(12, 17)
        tip = (fern_x + np.cos(turn) * reach, fern_y + np.sin(turn) * reach * 0.8)
        frond, along = local_stroke(canvas, bezier((fern_x, fern_y), ((fern_x + tip[0]) / 2, (fern_y + tip[1]) / 2 - 4), tip, 16), 4.0, 1.2)
        pinnae = (np.abs(np.sin(along * 22)) > 0.35) | (along < 0.15)
        paint_ramps(canvas, frond & pinnae & ~fronds, 0.35 + 0.45 * along + 0.12 * (turn < -1.6), ("fern", "fen"), 0.35, normal=UP,
                    height=np.clip(canvas.height_px - 8 - canvas.ys, 0, RELIEF_TOP))
        fronds |= frond & pinnae
    outline(canvas, fronds, (0.4, 0.4, 0.55))
    elder_x, elder_y = centre - 32, head - 18                               # le jeune sureau
    stems = np.zeros(canvas.xs.shape, bool)
    for lean in (-14, -5, 6):
        stems |= local_stroke(canvas, bezier((elder_x, elder_y), (elder_x + lean * 0.4, elder_y - 14), (elder_x + lean, elder_y - 26), 16), 2, 1.2)[0]
    paint_ramps(canvas, stems, 0.55 - 0.2 * (canvas.xs > elder_x), ("oak",), height=np.clip(canvas.height_px - 8 - canvas.ys, 0, RELIEF_TOP))
    for leaf_x, leaf_y in ((-14, -20), (-8, -27), (-2, -16), (5, -24), (9, -14), (-17, -12)):
        leaf, major, minor = ellipse(canvas, elder_x + leaf_x, elder_y + leaf_y, 4.2, 2.2, angle=0.5 * np.sign(leaf_x + 0.1))
        paint_ramps(canvas, leaf, 0.35 + 0.45 * shade(major, minor, 0.6), ("leaf",), normal=UP, height=np.clip(canvas.height_px - 8 - canvas.ys, 0, RELIEF_TOP))
        outline(canvas, leaf, (0.4, 0.4, 0.55))
    for bloom_x, bloom_y in ((-14, -28), (-4, -31), (7, -29)):              # les ombelles
        umbel, major, minor = ellipse(canvas, elder_x + bloom_x, elder_y + bloom_y, 4.6, 2.4)
        florets = umbel & ((canvas.xs + canvas.ys) % 2 == 0) | umbel & (major ** 2 + minor ** 2 < 0.35)
        paint_ramps(canvas, florets, 0.75 + 0.25 * shade(major, minor, 0.7), ("linen", "buttercup"), 0.15, normal=UP,
                    height=np.clip(canvas.height_px - 8 - canvas.ys, 0, RELIEF_TOP))
        outline(canvas, umbel, (0.45, 0.45, 0.6))


def bench(canvas, x, foot_y):
    """Le petit banc du pied de l'arbre : une planche grise sur deux rondins, à l'est du tronc."""
    seat = box(canvas, x - 16, foot_y - 12, x + 16, foot_y - 9)
    front = box(canvas, x - 16, foot_y - 8, x + 16, foot_y - 7)
    legs = box(canvas, x - 13, foot_y - 7, x - 8, foot_y) | box(canvas, x + 8, foot_y - 7, x + 13, foot_y)
    grain = noise_2d(canvas, 6, 1, int(x)) - 0.5
    paint_ramps(canvas, seat, 0.74 + 0.25 * grain - 0.18 * (canvas.ys > foot_y - 10) - 0.14 * (canvas.xs - x + 16) / 32 - 0.15 * (np.abs(grain) < 0.04),
                ("sandstone", "chalk_cool"), 0.4, normal=UP, height=10)
    for nail_x in (x - 11, x + 10):
        canvas.paint(box(canvas, nail_x, foot_y - 11, nail_x, foot_y - 11), RAMPS["iron"][1])
    paint_ramps(canvas, front, 0.42 - 0.1 * (canvas.xs > x), ("sandstone",), normal=FACADE_NORMAL, height=8)
    across = np.where(canvas.xs < x, (canvas.xs + 0.5 - (x - 10.5)) / 2.5, (canvas.xs + 0.5 - (x + 10.5)) / 2.5)
    paint_ramps(canvas, legs, 0.55 - 0.3 * across, ("bark", "oak"), 0.4, normal=FACADE_NORMAL, height=standing(canvas, foot_y))
    canvas.paint(seat & (canvas.ys == foot_y - 12), RAMPS["chalk_cool"][5])
    darken(canvas, box(canvas, x - 14, foot_y - 6, x + 18, foot_y + 1) & ~legs, (0.75, 0.75, 0.86))
    return seat | front | legs


def shoots(canvas, canopy, clusters, centre, rng):
    """Les rejets droits du haut de la couronne (ce qui fait d'un têtard un têtard) : de longues baguettes qui jaillissent
    du feuillage, leurs feuilles étroites deux à deux, pendantes. Comme les brins des herbes, sans cerne."""
    height = np.clip(canvas.height_px - 8 - canvas.ys, 0, RELIEF_TOP)
    for x, y, radius_x, radius_y, _ in clusters:
        for _ in range(int(rng.integers(4, 7))):
            start = (x + rng.uniform(-0.7, 0.7) * radius_x, y - radius_y * rng.uniform(0.5, 0.75))
            if not canopy[int(np.clip(start[1], 0, canvas.height_px - 1)), int(np.clip(start[0], 0, canvas.width_px - 1))]:
                continue
            turn = np.clip((start[0] - centre) / 160, -1, 1) * 0.6 + rng.uniform(-0.25, 0.25)
            reach = rng.uniform(10, 20)
            tip = (start[0] + np.sin(turn) * reach, max(start[1] - np.cos(turn) * reach, 3))
            rod, along = local_stroke(canvas, bezier(start, ((start[0] + tip[0]) / 2 + rng.uniform(-2, 2), (start[1] + tip[1]) / 2), tip, 20), 1.3, 0.8)
            paint_ramps(canvas, rod, 0.45 + 0.3 * along, ("fen_warm", "marram"), 0.4, normal=UP, height=height)
            for step in range(2, int(reach) + 1, 2):
                at = start[0] + (tip[0] - start[0]) * step / reach, start[1] + (tip[1] - start[1]) * step / reach
                for side in (-1, 1):
                    droop = (at[0] + side * rng.uniform(2.5, 4.5), at[1] + rng.uniform(1.5, 3.5) - 1.5 * (step > reach - 3))
                    leaf, leaf_along = local_stroke(canvas, np.linspace(at, droop, 6), 1.5, 0.7)
                    light = 0.45 + 0.25 * (side < 0) + 0.2 * (step / reach) + 0.1 * (start[0] < centre)
                    paint_ramps(canvas, leaf & ~rod, light - 0.15 * leaf_along, WILLOW_LEAVES, 0.15 + 0.5 * (rng.uniform() > 0.75), normal=UP,
                                height=height)


def fluff(canvas, centre, head, base, rng):
    """Le coton du saule, en juin : des flocons blancs qui flottent sous la couronne et se posent sur les racines."""
    for _ in range(16):
        x = centre + rng.uniform(-120, 120)
        y = rng.uniform(head - 60, base + 4)
        puff = ellipse(canvas, x, y, rng.uniform(1.2, 2.2), rng.uniform(0.9, 1.5))[0]
        canvas.paint(puff, RAMPS["whitewash"][int(rng.integers(5, 7))], normal=UP, height=np.clip(base - y + 10, 0, RELIEF_TOP))
        canvas.paint(box(canvas, x - 1, y, x - 1, y) & puff, RAMPS["chalk_cool"][3])


PIECES = [landmark_piece(TREE, 10, 12, great_tree)]
