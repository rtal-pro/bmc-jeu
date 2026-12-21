"""Deux repères de plus du marais, suite de marsh_landmarks_more.py (lot 7 ; conception :
docs/conception/2026-12-21-marais-lot7-lieux-constructions.md).

- `marsh_wreck` : l'épave sous les nénuphars (coin G). Une vieille barque de bois à demi coulée dans une mare :
  l'arrière posé sur le fond, noyé, qu'on devine sous l'eau ; l'avant dressé hors de l'eau, couvert de mousse ; une
  planche arrachée au flanc, qui flotte plus loin ; une rame cassée ; des feuilles de nénuphar et une fleur blanche.
  C'est un décor posé sur l'eau (D32) : la case reste de l'eau, le moteur la peint ; l'image est transparente hors du
  bois, des plantes et des rides claires. Ce qui est sous l'eau est peint à demi transparent, teinté du vert de la
  mare, d'autant plus effacé qu'il est profond. Ancre : le milieu du bas de la barque, là où elle sort de l'eau.
- `marsh_heronry` : la héronnière des saules (coin F), plus bas dans ce module. Deux vieux saules blancs aux grosses
  branches, creux au pied, et un saule cendré plus bas, devant, à l'est : une couronne large, faite de touffes de
  feuilles étroites (celles du grand arbre, pieces/marsh_landmarks_3.py) ; cinq nids de bâtons morts dans le haut des
  couronnes, un héron debout sur l'un, un autre sur une branche morte ; des fientes sur les branches basses et au sol.
  L'emprise (4 × 2 cases, maps/marsh_plan.py) tient les troncs.

La barque est un volume (kit/volume.py) : sa hauteur au-dessus du fond de la mare par point du sol, inclinée de
l'arrière (au fond) vers l'avant (en l'air) ; l'eau affleure à WATER points au-dessus du fond.
"""
import numpy as np
from kit.canvas import fbm, grow, noise_2d, outline, shade, shift, to_ramp
from kit.charter import RAMPS
from kit.house_parts import UP, box, dot
from kit.strokes import bezier, contact_shadow, ellipse, segment
from kit.volume import march
from maps.marsh_plan import WRECK
from pieces import Piece
from pieces.marsh_landmarks import RELIEF_TOP, footprint, landmark_piece, local_stroke, paint_ramps, standing
from pieces.marsh_plants import lily_pad, star_flower
from pieces.marsh_landmarks_3 import leaf_cluster, leaf_field

WATER = 12                                   # la surface de la mare, en points au-dessus du fond
POND = np.array([30.0, 58.0, 50.0])          # le vert sombre de l'eau de mare, où s'efface ce qui est noyé
WRECK_WOOD = ("wood", "sandstone")           # le bois de la barque, brun, grisé par les années
MOSS = ("fen", "fen_warm")


# ---------------------------------------------------------------- l'épave sous les nénuphars

class Hull:
    """La forme de la barque : l'arrière carré (le tableau) à l'ouest, l'étrave pointue à l'est, un peu tournée vers le
    nord-est ; la quille monte du fond de la mare (arrière) jusqu'au-dessus de l'eau (avant)."""
    stern_x, stern_y, length, beam = 17.0, 86.0, 98.0, 11.5
    turn = 0.12                                  # l'avant tourné vers le nord, en radians
    keel_stern, keel_bow = -5.0, 25.0            # la quille, en points au-dessus du fond
    depth, sheer = 9.0, 5.0                      # du fond de la barque au plat-bord ; la tonture, à l'étrave
    shell = 1.6                                  # l'épaisseur du bordé, en points
    thwarts = (0.3, 0.58)                        # les deux bancs, en part de la longueur

    def frame(self, world_x, world_y):
        """(along de 0 à l'arrière à 1 à l'étrave, across en points de l'axe, positif au sud, demi-largeur)."""
        dx, dy = world_x - self.stern_x, world_y - self.stern_y
        along = (dx * np.cos(self.turn) - dy * np.sin(self.turn)) / self.length
        across = dx * np.sin(self.turn) + dy * np.cos(self.turn)
        rounded = np.clip(1 - ((along - 0.36) / 0.64) ** 2, 0, 1) ** 0.85
        half = self.beam * np.where(along < 0.36, 0.76 + 0.24 * np.sin(np.pi / 2 * np.clip(along, 0, 1) / 0.36), rounded)
        return along, across, half

    def screen(self, along, across, rise):
        """Le point de la toile d'un point de la barque : (along, across en points, rise au-dessus de la quille)."""
        world_x = self.stern_x + along * self.length * np.cos(self.turn) + across * np.sin(self.turn)
        world_y = self.stern_y - along * self.length * np.sin(self.turn) + across * np.cos(self.turn)
        return world_x, world_y - self.keel(along) - rise

    def keel(self, along):
        return self.keel_stern + (self.keel_bow - self.keel_stern) * along

    def gunwale(self, along):
        return self.keel(along) + self.depth + self.sheer * np.clip(along, 0, 1) ** 3

    def height_at(self, world_x, world_y):
        along, across, half = self.frame(world_x, world_y)
        aboard = (along >= 0) & (along <= 1) & (np.abs(across) <= half)
        side = (np.abs(across) > half - self.shell) | (along > 0.94)
        transom = along < self.shell / self.length
        bench = np.zeros(np.shape(along), bool)
        for at in self.thwarts:
            bench |= np.abs(along - at) < 2.0 / self.length
        floor = self.keel(along) + 1.6 + 1.2 * (across / np.maximum(half, 1)) ** 2
        top = np.where(side | transom, self.gunwale(along), np.where(bench, self.gunwale(along) - 2.2, floor))
        return np.where(aboard, np.clip(top, 0, None), 0)

    def floor_at(self, world_x, world_y):
        along, across, half = self.frame(world_x, world_y)
        return self.keel(along) + 2.4 * (across / np.maximum(half, 1)) ** 2 + self.rocker(along)

    def rocker(self, along):
        """Le fond qui se relève vers l'étrave : la proue pointe en biais au lieu de finir en caisse."""
        return 9.0 * np.clip((along - 0.72) / 0.28, 0, 1) ** 2


def wreck(canvas):
    hull = Hull()
    hit = march(canvas, hull.height_at, hull.keel_bow + hull.depth + hull.sheer + 2, hull.floor_at)
    along, across, half = hull.frame(hit.x, hit.y)
    rise = hit.z - hull.keel(along)                              # la hauteur du point au-dessus de la quille
    grain = fbm(canvas, 9, 1, 4101) - 0.5
    rotten = fbm(canvas, 4, 4, 4102)
    strake = np.floor(rise / 2.6)
    inner = hit.solid & (np.abs(across) < half - hull.shell - 0.2) & (along > 0.02)
    flank = hit.side & ~inner
    rim = hit.top & ~inner
    bench = hit.top & inner & (rise > hull.depth - 3)
    floor = inner & ~bench
    ribs = inner & (np.abs((along * hull.length) % 7 - 3.5) < 0.7)
    top_strakes = flank & (rise > hull.depth - 3.4)
    value = np.zeros(canvas.xs.shape)
    value[flank] = (0.42 + 0.14 * ((rise % 2.6) < 0.8) - 0.2 * ((rise % 2.6) > 2.0) - 0.14 * (across < 0) + 0.08 * grain)[flank]
    value[rim] = (0.8 + 0.08 * grain - 0.08 * (along < 0.5))[rim]
    value[bench] = (0.84 + 0.06 * grain)[bench]
    value[floor] = (0.26 + 0.08 * (np.abs(across) % 3 < 1) + 0.06 * grain - 0.1 * (across < -half * 0.3) - 0.1 * ribs)[floor]
    value -= 0.1 * (rotten > 0.66)
    wood = hit.solid
    silver = np.clip(0.15 + 0.5 * (rotten - 0.5) + 0.5 * (rim | bench), 0, 1)
    paint_ramps(canvas, wood, value, WRECK_WOOD, silver, normal=hit.normal, height=np.clip(hit.z - WATER, 0, RELIEF_TOP))
    painted = top_strakes & (rotten < 0.6) & (noise_2d(canvas, 1, 1, 4110) > 0.2)          # la peinture verte passée, écaillée
    paint_ramps(canvas, painted, value + 0.06, ("boat_green", "wet_chalk"), 0.5)
    canvas.paint(bench & ~shift(bench, -1, 0), RAMPS["oak"][1])                             # la tranche des bancs
    hole = flank & (along > 0.64) & (along < 0.8) & (rise > 3.2) & (rise < 6.2) & ((along - 0.64) * 60 + 2 * np.sin(rise * 3) > 0.5)
    canvas.paint(hole, to_ramp(0.15 + 0.2 * (rise > 5.6), RAMPS["cave_dark"]))                  # la planche arrachée
    splinters = flank & ~hole & shift(hole, 0, 1) & (along > 0.78)
    canvas.paint(splinters, RAMPS["sand"][3])
    mossy = (rim | bench | (flank & (rise > hull.depth - 1.5))) & (fbm(canvas, 4, 3, 4103) > 0.5) & (hit.z > WATER + 0.5)
    paint_ramps(canvas, mossy, 0.42 + 0.3 * (noise_2d(canvas, 1, 1, 4104) - 0.5) + 0.15 * hit.top, MOSS, 0.5 * (rotten > 0.5))
    hanging = flank & shift(mossy & rim, 1, 0) & (noise_2d(canvas, 1, 1, 4105) > 0.45)
    paint_ramps(canvas, hanging, 0.3, MOSS, 0.2)
    slime = flank & (hit.z < WATER + 3) & (hit.z >= WATER)                                     # le limon vert à fleur d'eau
    paint_ramps(canvas, slime, 0.25 + 0.2 * (noise_2d(canvas, 1, 2, 4106) - 0.5), ("algae",))
    dry = wood & (hit.z >= WATER)
    sunk = wood & ~dry
    drown(canvas, sunk, (WATER - hit.z) / WATER)
    flooded = sunk & inner & (hit.z < WATER)                     # l'eau dans la barque : des reflets du ciel
    sheen = flooded & (np.abs((canvas.xs * 0.6 - canvas.ys) % 7) < 0.9) & (noise_2d(canvas, 3, 1, 4107) > 0.55)
    canvas.rgba[sheen, :3] = RAMPS["mud_sheen"][2]
    canvas.rgba[sheen, 3] = 150
    outline(canvas, dry)
    outline(canvas, bench & dry)
    broken_oar(canvas, hull)
    reflection(canvas, hit, dry)
    floating_plank(canvas)
    waterline = ~wood & shift(dry & (hit.z < WATER + 1.5), -1, 0) | ~wood & shift(dry & (hit.z < WATER + 1.5), 0, 1) & ~shift(wood, -1, 0)
    ripples(canvas, waterline)
    lilies(canvas)


def drown(canvas, mask, depth):
    """Ce qui est sous l'eau : la couleur peinte tirée vers le vert de la mare et rendue transparente, d'autant plus
    que c'est profond ; aucun relief (la lumière y passe par l'eau)."""
    depth = np.clip(depth, 0, 1)[mask]
    rgb = canvas.rgba[mask, :3].astype(float)
    mix = (0.45 + 0.4 * depth)[:, None]
    canvas.rgba[mask, :3] = np.round(rgb * (1 - mix) + POND * mix).astype(np.uint8)
    canvas.rgba[mask, 3] = np.round(235 - 150 * depth).astype(np.uint8)
    canvas.relief[mask] = False
    canvas.height[mask] = 0


def reflection(canvas, hit, dry):
    """Le reflet sombre de l'avant dressé, renversé sous la ligne d'eau, là où rien n'est peint."""
    rows, cols = np.nonzero(dry & (hit.z > WATER + 1))
    target = rows + np.round(2 * (hit.z[rows, cols] - WATER)).astype(int)
    keep = (target < canvas.height_px) & (canvas.rgba[np.minimum(target, canvas.height_px - 1), cols, 3] == 0)
    target, cols = target[keep], cols[keep]
    fade = np.clip(1 - (target - rows[keep]) / 40, 0, 1)
    canvas.rgba[target, cols, :3] = np.round(POND * 0.45).astype(np.uint8)
    canvas.rgba[target, cols, 3] = np.round(40 + 70 * fade).astype(np.uint8)
    ripple = (target % 3 == 0) & (cols % 5 < 2)                  # l'eau ride le reflet
    canvas.rgba[target[ripple], cols[ripple], 3] = 0


def broken_oar(canvas, hull):
    """La rame cassée : le manche couché en travers de la barque, du plat-bord du nord au plat-bord du sud, la cassure
    en esquilles au-dessus de l'eau ; la pale, plus loin, flotte à demi noyée."""
    handle = hull.screen(0.52, -hull.beam + 1, hull.depth + 1.5)
    rest = hull.screen(0.6, 0, hull.depth + 2.5)
    end = hull.screen(0.64, hull.beam + 5, hull.depth + 3.5)
    loom, along = local_stroke(canvas, bezier(handle, rest, end, 30), 2.2, 2.0)
    paint_ramps(canvas, loom, 0.68 - 0.2 * (canvas.ys + 0.5 > np.interp(canvas.xs, [handle[0], end[0]], [handle[1], end[1]])), ("oak", "sandstone"), 0.35,
                normal=UP, height=hull.keel(0.6) + hull.depth + 3 - WATER)
    grip = loom & (along < 0.15)
    paint_ramps(canvas, grip, 0.42, ("wood",), normal=UP, height=hull.keel(0.6) + hull.depth + 3 - WATER)
    tip = (end[0] + 2.5, end[1] + 1)
    splinter, _ = local_stroke(canvas, bezier(end, ((end[0] + tip[0]) / 2, end[1]), tip, 6), 1.0)
    canvas.paint(splinter, RAMPS["sand"][4], normal=UP, height=hull.keel(0.6) + hull.depth + 3 - WATER)
    outline(canvas, loom | splinter)
    blade, major, minor = ellipse(canvas, 107, 88, 9, 3.0, angle=-0.25)
    shaft, _ = local_stroke(canvas, bezier((99, 90.2), (95, 91), (91, 91.6), 8), 1.8)
    ridge = blade & (np.abs(minor) < 0.3) & (major < 0.6)
    paint_ramps(canvas, blade | shaft, 0.74 - 0.22 * minor - 0.1 * (major > 0) + 0.1 * ridge, ("oak", "sandstone"), 0.35, normal=UP, height=1)
    canvas.paint(shaft & (canvas.xs < 92), RAMPS["sand"][4])
    above = blade & (major < 0.45) | shaft
    outline(canvas, above)
    drown(canvas, blade & (major >= 0.45), np.full(canvas.xs.shape, 0.35))


def floating_plank(canvas):
    """La planche arrachée au flanc, qui flotte de travers, un bout sous l'eau ; ses clous rouillés."""
    plank, along = local_stroke(canvas, bezier((8, 80), (22, 84), (38, 90), 30), 3.6, 3.2)
    paint_ramps(canvas, plank, 0.6 + 0.12 * (fbm(canvas, 6, 1, 4108) - 0.5) - 0.2 * (canvas.ys > 82 + along * 10), WRECK_WOOD, 0.6, normal=UP, height=1)
    canvas.paint(plank & ((canvas.xs == 30) | (canvas.xs == 31)) & (canvas.ys == 87), RAMPS["sandstone_rust"][3])
    dry = plank & (along > 0.25)
    outline(canvas, dry)
    drown(canvas, plank & (along <= 0.25), np.full(canvas.xs.shape, 0.3))


def ripples(canvas, waterline):
    """Les rides claires : le liseré où le bois sort de l'eau, et deux ronds qui s'éloignent de l'étrave."""
    canvas.rgba[waterline, :3] = RAMPS["mud_sheen"][3]
    canvas.rgba[waterline, 3] = 190
    for radius_x, radius_y, alpha in ((30, 8, 120), (40, 11, 70)):
        ring = ellipse(canvas, 68, 80, radius_x, radius_y)[0] & ~ellipse(canvas, 68, 80, radius_x - 1.2, radius_y - 0.6)[0]
        ring &= (canvas.rgba[..., 3] == 0) & (canvas.ys > 78) & (noise_2d(canvas, 3, 1, radius_x) > 0.4)
        canvas.rgba[ring, :3] = RAMPS["mud_sheen"][2]
        canvas.rgba[ring, 3] = alpha


def lilies(canvas):
    """Les feuilles de nénuphar autour de l'épave, une sur l'arrière noyé, et une fleur blanche ouverte."""
    rng = np.random.default_rng(4109)
    for x, y, radius, curl in ((24, 70, 6.5, 0.25), (12, 89, 5.5, 0.0), (46, 88, 7.0, 0.3), (36, 75, 4.5, 0.0), (118, 86, 6.0, 0.25),
                               (88, 92, 4.0, 0.0), (120, 74, 4.2, 0.0)):
        lily_pad(canvas, x, y, radius, rng.uniform(0, 2 * np.pi), rng.uniform(0.2, 0.9), curl=curl)
    star_flower(canvas, 29, 69, 6.0, RAMPS["chalk_cool"][2:], RAMPS["buttercup"])
    outline(canvas, ellipse(canvas, 29, 67, 6.4, 4.4)[0] & (canvas.rgba[..., 3] > 0) & (canvas.ys < 72) & ~ellipse(canvas, 24, 70, 6.5, 4.1)[0])


# ---------------------------------------------------------------- la héronnière des saules

HERONRY = "marsh_heronry"
OLD_BARK = ("bark", "sandstone")              # l'écorce grise et crevassée des vieux saules blancs
TOWARD_LIGHT = np.array([-0.6, -0.8])         # d'où vient la lumière, sur la toile (le nord-ouest est en haut à gauche)


def limb(canvas, points, width_start, width_end):
    """Un tronc ou une branche le long de `points`, de width_start à width_end points : (masque, fraction de 0 au pied
    à 1 au bout, lumière de -1 (le côté à l'ombre) à 1 (le côté au nord-ouest), normale)."""
    points = np.asarray(points, float)
    pad = max(width_start, width_end) / 2 + 1
    left, right = int(max(np.floor(points[:, 0].min() - pad), 0)), int(min(np.ceil(points[:, 0].max() + pad) + 1, canvas.width_px))
    top, bottom = int(max(np.floor(points[:, 1].min() - pad), 0)), int(min(np.ceil(points[:, 1].max() + pad) + 1, canvas.height_px))
    mask, along, lit = np.zeros(canvas.xs.shape, bool), np.zeros(canvas.xs.shape), np.zeros(canvas.xs.shape)
    normal = np.zeros(canvas.xs.shape + (3,))
    normal[..., 1] = 1.0
    if left >= right or top >= bottom:
        return mask, along, lit, normal
    xs, ys = canvas.xs[top:bottom, left:right] + 0.5, canvas.ys[top:bottom, left:right] + 0.5
    tangents = np.gradient(points, axis=0)
    tangents /= np.maximum(np.linalg.norm(tangents, axis=1, keepdims=True), 1e-6)
    best, inside_all = np.full(xs.shape, np.inf), np.zeros(xs.shape, bool)
    along_local, across_local, side_x, side_y = np.zeros(xs.shape), np.zeros(xs.shape), np.zeros(xs.shape), np.zeros(xs.shape)
    count = len(points)
    for index, ((x, y), (tangent_x, tangent_y)) in enumerate(zip(points, tangents)):
        fraction = index / max(count - 1, 1)
        radius = max((width_start + (width_end - width_start) * fraction) / 2, 0.5)
        dx, dy = xs - x, ys - y
        distance = dx * dx + dy * dy
        inside = distance <= radius * radius
        closer = inside & (distance < best)
        best[closer], along_local[closer] = distance[closer], fraction
        across_local[closer] = np.clip((dx * -tangent_y + dy * tangent_x) / radius, -1, 1)[closer]
        side_x[closer], side_y[closer] = -tangent_y, tangent_x
        inside_all |= inside
    window = (slice(top, bottom), slice(left, right))
    mask[window], along[window] = inside_all, along_local
    lit[window] = across_local * (side_x * TOWARD_LIGHT[0] + side_y * TOWARD_LIGHT[1]) / 0.8
    depth = np.sqrt(np.clip(1 - across_local ** 2, 0, 1))
    normal[window] = np.stack([side_x * across_local, depth, -side_y * across_local], -1)
    return mask, along, lit, normal


def old_bark(canvas, mask, lit, normal, foot_y, seed):
    """L'écorce d'un vieux saule blanc : grise, crevassée en losanges, éclairée au nord-ouest ; du lichen pâle, de la
    mousse au pied."""
    warp = 5 * fbm(canvas, 9, 9, seed)
    fissure = (np.abs(np.sin(canvas.xs * 0.55 + canvas.ys * 0.2 + warp)) < 0.2) | (np.abs(np.sin(canvas.xs * 0.55 - canvas.ys * 0.2 + warp)) < 0.2)
    ridge = ~fissure & shift(fissure, 1, 0)
    value = 0.5 + 0.26 * lit - 0.3 * fissure + 0.12 * ridge + 0.08 * (fbm(canvas, 3, 6, seed + 1) - 0.5)
    paint_ramps(canvas, mask, value, OLD_BARK, np.clip(0.68 + 0.3 * (noise_2d(canvas, 4, 6, seed + 2) - 0.5), 0, 1), normal=normal,
                height=standing(canvas, foot_y))
    lichen = mask & ~fissure & (fbm(canvas, 4, 4, seed + 3) > 0.66) & (lit > -0.3)
    paint_ramps(canvas, lichen, 0.6 + 0.2 * lit, ("marram", "chalk_cool"), 0.5)
    moss = mask & (canvas.ys > foot_y - 24) & (fbm(canvas, 3, 3, seed + 4) > 0.62) & (lit > -0.2)
    paint_ramps(canvas, moss, 0.3 + 0.15 * lit, ("moss_wool", "fen"), 0.3)


def willow_tree(canvas, foot_x, foot_y, fork, girth, branches, seed, front=False, leafiness=1.0):
    """Un vieux saule : le tronc évasé au pied et creux, ses grosses branches vers le ciel. Rend (le bois, les
    branches, le plan des touffes de feuillage le long des branches : (x, y, rayon en x, rayon en y, plan)). `front` :
    toutes ses touffes passent devant ses branches (le saule cendré, devant les autres)."""
    rng = np.random.default_rng(seed)
    contact_shadow(canvas, ellipse(canvas, foot_x + 4, foot_y, girth * 1.1, 4)[0], alpha=120)
    limbs = np.zeros(canvas.xs.shape, bool)
    clusters = []
    for index, (control, end, width) in enumerate(branches):
        start = (fork[0] + (index - 1) * girth * 0.2, fork[1] + 6)
        path = bezier(start, control, end, 40)
        mask, along, lit, normal = limb(canvas, path, width, max(width * 0.4, 3))
        old_bark(canvas, mask, lit, normal, foot_y, seed + 10 + index)
        limbs |= mask
        for fraction, size in ((0.42, 14), (0.6, 18), (0.78, 22), (1.0, 25)):
            point = path[int(fraction * 39)]
            turn, reach, radius = rng.uniform(0, 2 * np.pi), rng.uniform(0, 7), size * leafiness * rng.uniform(0.85, 1.15)
            clusters.append((point[0] + np.cos(turn) * reach, point[1] + np.sin(turn) * reach, radius, radius * 0.82, int(front or rng.uniform() < 0.4)))
        clusters.append((end[0] + rng.uniform(-8, 8), end[1] - rng.uniform(8, 16) * leafiness, rng.uniform(20, 25) * leafiness, rng.uniform(15, 19) * leafiness,
                         int(front)))
    for (_, end, _), (_, next_end, _) in zip(branches, branches[1:]):  # entre deux bouts de branche, le haut de la couronne
        clusters.append(((end[0] + next_end[0]) / 2, max(end[1], next_end[1]) + rng.uniform(-6, 4), rng.uniform(22, 27) * leafiness,
                         rng.uniform(18, 22) * leafiness, int(front)))
        clusters.append(((end[0] + next_end[0]) / 2, (end[1] + next_end[1]) / 2 + rng.uniform(18, 28) * leafiness, rng.uniform(16, 20) * leafiness,
                         rng.uniform(13, 16) * leafiness, 1))
    trunk_points = bezier((foot_x, foot_y), (foot_x - 2, (foot_y + fork[1]) / 2), fork, 40)
    trunk, along, lit, normal = limb(canvas, trunk_points, girth, girth * 0.78)
    for side in (-1, 1):                                         # le pied qui s'évase en racines
        root, _, root_lit, _ = limb(canvas, bezier((foot_x + side * girth * 0.2, foot_y - 14), (foot_x + side * girth * 0.5, foot_y - 3),
                                                   (foot_x + side * girth * 0.85, foot_y + 1), 16), 9, 3)
        lit = np.where(root & ~trunk, root_lit, lit)
        trunk |= root
    old_bark(canvas, trunk, lit, normal, foot_y, seed + 20)
    if not front:
        hollow, _, minor = ellipse(canvas, foot_x + 3, foot_y - girth * 1.7, girth * 0.17, girth * 0.4)
        canvas.paint(hollow, to_ramp(0.25 - 0.2 * (minor > 0.2), RAMPS["cave_dark"]))
        canvas.paint(shift(hollow, 0, -1) & ~hollow & trunk, RAMPS["sandstone"][5])
    margin = 4
    clusters = [(float(np.clip(x, radius_x + margin, canvas.width_px - radius_x - margin)), float(max(y, radius_y + margin)), radius_x, radius_y, plane)
                for x, y, radius_x, radius_y, plane in clusters]
    return trunk | limbs, limbs, clusters


def leaf_fields(canvas, centre_x, centre_y, seed):
    """Les champs que demande leaf_cluster : le bord déchiqueté des touffes, les rameaux droits sous les feuilles, et
    la couronne entière éclairée comme une seule boule."""
    return (noise_2d(canvas, 4, 4, seed + 1) - 0.5, np.sin(2 * np.pi * (canvas.xs + 4 * fbm(canvas, 8, 20, seed + 2)) / 7),
            shade((canvas.xs - centre_x) / 160, (canvas.ys - centre_y) / 140, 0.8))


def willow_crowns(canvas, clusters, wood, centre_x, centre_y, seed):
    """Le feuillage des saules, touffe par touffe, du fond vers l'avant : celles du plan 0 derrière les branches,
    celles du plan 1 devant (les feuilles étroites et argentées du grand arbre, pieces/marsh_landmarks_3.py)."""
    leaves = leaf_field(canvas, 3, 3.7, 1.1, seed)
    fields = leaf_fields(canvas, centre_x, centre_y, seed)
    canopy = np.zeros(canvas.xs.shape, bool)
    ordered = sorted(clusters, key=lambda cluster: cluster[1])
    for cluster in [cluster for cluster in ordered if cluster[4] == 0]:
        canopy |= leaf_cluster(canvas, leaves, fields, cluster, canopy)
    outline(canvas, wood & ~canopy)
    for cluster in [cluster for cluster in ordered if cluster[4] == 1]:
        canopy |= leaf_cluster(canvas, leaves, fields, cluster, canopy)
    return canopy


def heronry(canvas):
    rng = np.random.default_rng(4201)
    west, east, north, foot = footprint(canvas, HERONRY)
    main_wood, main_limbs, main_clusters = willow_tree(canvas, west + 34, north + 40, (west + 20, foot - 128), 30,
                                                       [((west - 14, foot - 160), (west - 40, foot - 206), 13), ((west + 16, foot - 200), (west + 4, foot - 288), 14),
                                                        ((west + 50, foot - 180), (west + 64, foot - 254), 11)], 4230)
    back_wood, back_limbs, back_clusters = willow_tree(canvas, east - 16, north + 24, (east - 8, foot - 146), 23,
                                                       [((east - 22, foot - 200), (east - 28, foot - 282), 12), ((east + 22, foot - 192), (east + 42, foot - 240), 12)],
                                                       4210)
    canopy = willow_crowns(canvas, main_clusters + back_clusters, main_wood | back_wood, (west + east) / 2, foot - 230, 4240)
    perch = dead_branch(canvas, (east + 32, foot - 252), (east + 50, foot - 282), (east + 62, foot - 306), 4290)
    dead_branch(canvas, (west - 22, foot - 228), (west - 36, foot - 252), (west - 44, foot - 268), 4292)
    sallow_wood, sallow_limbs, sallow_clusters = willow_tree(canvas, east - 2, foot - 4, (east + 2, foot - 34), 14,
                                                             [((east + 4, foot - 80), (east + 2, foot - 122), 8), ((east + 26, foot - 80), (east + 38, foot - 126), 8),
                                                              ((east + 48, foot - 60), (east + 64, foot - 92), 7)], 4220, front=True, leafiness=0.72)
    canopy |= willow_crowns(canvas, sallow_clusters, sallow_wood, east + 30, foot - 130, 4240)
    holes = ~grow(~grow(canopy, 2), 2) & ~canopy & (canvas.rgba[..., 3] == 0)          # les jours d'un point ou deux entre les touffes
    paint_ramps(canvas, holes, 0.12, ("scrub",), normal=UP, height=standing(canvas, foot))
    canopy |= holes
    outline(canvas, canopy & (canvas.rgba[..., 3] == 255))
    wood, limbs = main_wood | back_wood | sallow_wood, main_limbs | back_limbs | sallow_limbs
    splashes(canvas, limbs & ~canopy & (canvas.ys > foot - 250), wood & ~canopy, 26, rng)
    splashes(canvas, wood & ~canopy & (canvas.ys > foot - 150) & (canvas.ys < foot - 60), wood & ~canopy, 6, rng)
    leaves = leaf_field(canvas, 3, 3.7, 1.1, 4240)
    fields = leaf_fields(canvas, (west + east) / 2, foot - 230, 4240)
    for index, (x, width, sink) in enumerate(((west + 4, 34, 0), (east - 28, 30, 0), (west + 50, 26, 10), (east + 16, 26, 14), (west - 42, 26, 6))):
        tall = width * 0.5
        y = top_of(canopy, x, width) - tall * 0.15 + sink
        droppings(canvas, canopy & (np.abs(canvas.xs + 0.5 - x) < width * 0.4) & (canvas.ys > y + tall * 0.5) & (canvas.ys < y + 30), 4260 + index, 0.35)
        nest(canvas, x, y, width, tall, 4270 + index)
        if index == 0:
            heron(canvas, x + 2, y - tall * 0.3, 1, False, 4280)
            nest_lip(canvas, x, y - tall * 0.24, width, 4270)
        for side in (-1, 1):                                      # des touffes devant le bas du nid : il est dans l'arbre
            tuft = (x + side * width * 0.32 + rng.uniform(-3, 3), y + tall * 0.55, rng.uniform(7, 9), rng.uniform(5, 6.5), 1)
            leaf_cluster(canvas, leaves, fields, tuft, canopy)
    heron(canvas, perch[0], perch[1], -1, True, 4291)
    ground(canvas, west, east, north, foot, rng)
    np.minimum(canvas.height, RELIEF_TOP, out=canvas.height)


def top_of(mask, x, width):
    """La ligne du haut d'un masque autour de la colonne x (sur la moitié de `width`) : la plus basse des colonnes."""
    columns = [int(np.clip(x + offset, 0, mask.shape[1] - 1)) for offset in np.linspace(-width * 0.25, width * 0.25, 5)]
    tops = [int(np.argmax(mask[:, column])) if mask[:, column].any() else mask.shape[0] - 1 for column in columns]
    return int(np.median(tops))


def splashes(canvas, region, bark, count, rng):
    """Les fientes sur le bois : une tache de chaux sur le dessus d'une branche (là où rien du bois n'est au-dessus),
    et sa coulure qui descend le long de l'écorce."""
    upper = region & ~shift(region, 2, 0)
    rows, cols = np.nonzero(upper)
    if len(rows) == 0:
        return
    for index in rng.choice(len(rows), size=min(count, len(rows)), replace=False):
        x, y = cols[index] + 0.5, rows[index] + 1.5
        blob = ellipse(canvas, x, y, rng.uniform(1.6, 2.6), rng.uniform(1.0, 1.5))[0] & bark
        canvas.paint(blob, RAMPS["whitewash"][6])
        canvas.paint(blob & ~shift(blob, 1, 0), RAMPS["chalk_cool"][4])
        drip = box(canvas, x + rng.integers(-1, 2), y, x + 1, y + rng.uniform(3, 8)) & bark & (canvas.xs == int(x + rng.integers(-1, 1)))
        canvas.paint(drip & ~blob, RAMPS["whitewash"][5])


def droppings(canvas, region, seed, density):
    """Les fientes blanches : des taches de chaux sur le dessus des branches et des feuilles, des coulures dessous."""
    splash = region & (noise_2d(canvas, 1.5, 1.5, seed) > 1 - density * 0.45) & (noise_2d(canvas, 4, 4, seed + 1) > 0.5 - 0.3 * density)
    canvas.paint(splash, RAMPS["whitewash"][6])
    canvas.paint(splash & ~shift(splash, 1, 0), RAMPS["whitewash"][4])
    drips = shift(splash, 1, 0) & region & ~splash & (noise_2d(canvas, 1, 1, seed + 2) > 0.5)
    drips |= shift(drips, 1, 0) & region
    canvas.paint(drips & ~splash, RAMPS["chalk_cool"][5])


def nest(canvas, x, y, width, tall, seed):
    """Un nid de héron : un gros tas de bâtons morts, large d'un mètre, évasé en haut comme une coupe ; dessus, la
    cuvette garnie de brindilles plus fines ; les bouts qui dépassent du bord et pendent dessous ; les fientes qui
    débordent."""
    rng = np.random.default_rng(seed)
    height = standing(canvas, canvas.height_px - 8)
    across = (canvas.xs + 0.5 - x) / (width / 2)
    down = (canvas.ys + 0.5 - (y - tall * 0.3)) / tall                  # 0 au bord du haut, 1 au fond du tas
    heap = (down >= 0) & (down <= 1) & (np.abs(across) <= 1 - 0.55 * np.clip(down, 0, 1) ** 1.6)
    paint_ramps(canvas, heap, 0.16 + 0.06 * (noise_2d(canvas, 1, 1, seed) - 0.5), ("bark",), normal=UP, height=height)
    sticks = heap.copy()
    for _ in range(int(width * 2.4)):
        level = rng.uniform(0, 1)
        reach = width / 2 * (1 - 0.55 * level ** 1.6)
        centre_x, centre_y = x + rng.uniform(-1, 1) * reach, y - tall * 0.3 + level * tall
        angle = rng.normal(0, 0.3) + (np.pi if rng.random() < 0.5 else 0) + (0.5 * np.sign(centre_x - x) if level > 0.6 else 0)
        length = rng.uniform(6, 12) * (1.3 if level < 0.2 else 1)
        half_x, half_y = np.cos(angle) * length / 2, np.sin(angle) * length / 2
        stick, along = local_stroke(canvas, segment((centre_x - half_x, centre_y - half_y), (centre_x + half_x, centre_y + half_y), 10), rng.uniform(1.0, 1.7))
        value = 0.66 - 0.5 * level + 0.12 * (along < 0.25) + rng.uniform(-0.1, 0.1)
        paint_ramps(canvas, stick, value, ("sandstone", "bark"), rng.uniform(0.3, 0.9), normal=UP, height=height)
        sticks |= stick
    cup = ellipse(canvas, x, y - tall * 0.24, width * 0.3, tall * 0.13)[0]
    paint_ramps(canvas, cup, 0.22 + 0.25 * (noise_2d(canvas, 1, 1, seed + 3) > 0.55), ("bark", "straw"), 0.6, normal=UP, height=height)
    outline(canvas, sticks)
    rim = sticks & ~cup & (down < 0.3) & (noise_2d(canvas, 1, 1, seed + 1) > 0.74)
    canvas.paint(rim, RAMPS["whitewash"][6])
    drip = sticks & (down > 0.3) & (np.abs(canvas.xs + 0.5 - x - width * 0.18) < 1.0) & (noise_2d(canvas, 1, 3, seed + 2) > 0.35)
    canvas.paint(drip, RAMPS["whitewash"][5])


def nest_lip(canvas, x, y, width, seed):
    """Le bord de devant du nid, repeint par-dessus les pattes du héron qui s'y tient."""
    rng = np.random.default_rng(seed + 9)
    lip = np.zeros(canvas.xs.shape, bool)
    for _ in range(9):
        start_x = x + rng.uniform(-0.35, 0.3) * width
        twig, along = local_stroke(canvas, segment((start_x, y - 2 + rng.uniform(-1, 1)), (start_x + rng.uniform(6, 10), y - 1 + rng.uniform(-1, 1)), 10), 1.3)
        paint_ramps(canvas, twig, 0.55 + rng.uniform(-0.1, 0.15), ("bark", "sandstone"), 0.5, normal=UP, height=standing(canvas, y + 300))
        lip |= twig
    outline(canvas, lip)


def dead_branch(canvas, start, control, end, seed):
    """Une branche morte qui sort du houppier, nue et grise, ses brindilles cassées : le perchoir. Rend le point où le
    héron se tient (ses pieds)."""
    rng = np.random.default_rng(seed)
    mask, along, lit, normal = limb(canvas, bezier(start, control, end, 30), 5, 2)
    for _ in range(4):
        at = rng.uniform(0.25, 0.85)
        base = bezier(start, control, end, 30)[int(at * 29)]
        tip = (base[0] + rng.uniform(-8, 8), base[1] - rng.uniform(4, 9))
        twig, _, _, _ = limb(canvas, segment(base, tip, 10), 1.6, 1.0)
        mask |= twig
    paint_ramps(canvas, mask, 0.62 + 0.25 * lit, ("sandstone", "chalk_cool"), 0.5, normal=normal, height=standing(canvas, canvas.height_px - 8))
    droppings(canvas, mask & (canvas.ys > end[1] + 8), seed + 1, 0.7)
    outline(canvas, mask)
    perch = bezier(start, control, end, 30)[19]
    return perch[0], perch[1] - 1


def heron(canvas, x, feet, turn, hunched, seed):
    """Un héron cendré debout, de profil, tourné vers `turn` (1 : l'est, -1 : l'ouest), haut d'environ un mètre : le dos
    gris bleuté, les rémiges presque noires, la tache noire de l'épaule, le cou blanc strié de noir devant, la calotte
    blanche bordée du sourcil noir qui finit en huppe, le bec en poignard jaune orangé, les pattes jaunâtres.
    `hunched` : le cou rentré dans les épaules (au repos sur une branche)."""
    bird = np.zeros(canvas.xs.shape, bool)
    for offset in (-1.4, 1.2):                                    # les pattes, les doigts
        leg, _ = local_stroke(canvas, segment((x + offset * 0.5, feet), (x + 0.4 * turn, feet - 11), 12), 1.2)
        canvas.paint(leg, RAMPS["ochre"][2 + (offset > 0)], normal=UP, height=standing(canvas, feet))
        toes = box(canvas, x + offset * 0.5 - 2, feet, x + offset * 0.5 + 2, feet)
        canvas.paint(toes, RAMPS["ochre"][1], normal=UP, height=1)
        bird |= leg | toes
    body, major, minor = ellipse(canvas, x - 0.5 * turn, feet - 15.5, 8.6, 4.5, angle=-0.42 * turn)
    front = major * turn
    wing = body & (minor < 0.45)
    value = np.where(wing, 0.55 - 0.18 * minor - 0.12 * (front < -0.3), 0.8 - 0.1 * minor)
    paint_ramps(canvas, body, value, ("chalk",), normal=UP, height=standing(canvas, feet))
    belly = body & (minor >= 0.45)
    paint_ramps(canvas, belly, 0.72 + 0.1 * front, ("whitewash",), normal=UP, height=standing(canvas, feet))
    flights = body & (front < -0.35) & (minor < 0.7)
    paint_ramps(canvas, flights, 0.25 + 0.1 * (minor < -0.3), ("slate",), normal=UP, height=standing(canvas, feet))
    tail, _ = local_stroke(canvas, segment((x - 7 * turn, feet - 12.5), (x - 11 * turn, feet - 10), 8), 2.6, 1.4)
    paint_ramps(canvas, tail & ~body, 0.22, ("slate",), normal=UP, height=standing(canvas, feet))
    shoulder = body & (front > 0.45) & (front < 0.8) & (np.abs(minor) < 0.45)
    canvas.paint(shoulder, RAMPS["tar"][1])
    bird |= body | tail
    base = (x + 5 * turn, feet - 18)
    head = (x + 6 * turn, feet - 23.5) if hunched else (x + 5.5 * turn, feet - 30)
    bend = (x + 8.5 * turn, feet - 20.5) if hunched else (x + 9.5 * turn, feet - 24)
    neck, along = local_stroke(canvas, bezier(base, bend, head, 24), 4.0 if hunched else 3.2, 3.2 if hunched else 2.4)
    facing_side = (canvas.xs + 0.5 - np.interp(canvas.ys, [head[1], bend[1], base[1]], [head[0], bend[0], base[0]])) * turn
    paint_ramps(canvas, neck, 0.8 + 0.12 * (facing_side > 0) - 0.1 * (along < 0.3), ("whitewash",), normal=UP, height=standing(canvas, feet))
    streaks = neck & (facing_side > 0.4) & (canvas.ys % 2 == 0) & (along < 0.75)
    canvas.paint(streaks, RAMPS["navy_wool"][1])
    plumes = box(canvas, base[0] - 1, base[1] + 2, base[0] + 1, base[1] + 6) & (canvas.xs % 2 == 0) & ~body
    canvas.paint(plumes, RAMPS["whitewash"][5], normal=UP, height=standing(canvas, feet))
    skull, head_major, head_minor = ellipse(canvas, head[0], head[1], 2.8, 2.1)
    paint_ramps(canvas, skull, 0.85 - 0.1 * head_minor, ("whitewash",), normal=UP, height=standing(canvas, feet))
    brow = skull & (head_minor < 0.1) & (head_major * turn < 0.45) & (head_major * turn > -0.9)
    canvas.paint(brow, RAMPS["tar"][1])
    crest, _ = local_stroke(canvas, bezier((head[0] - 2 * turn, head[1] - 1), (head[0] - 6 * turn, head[1] - 1), (head[0] - 9 * turn, head[1] + 1.5), 12), 1.2, 0.6)
    canvas.paint(crest & ~skull, RAMPS["tar"][1], normal=UP, height=standing(canvas, feet))
    beak, beak_along = local_stroke(canvas, segment((head[0] + 2.2 * turn, head[1] + 0.2), (head[0] + 10 * turn, head[1] + 1.4), 16), 2.0, 0.7)
    paint_ramps(canvas, beak, 0.7 - 0.3 * (canvas.ys > head[1] + 0.6 + beak_along * 1.2), ("oilskin",), normal=UP, height=standing(canvas, feet))
    bird |= neck | plumes | skull | crest | beak
    outline(canvas, bird)
    dot(canvas, int(head[0] + 0.8 * turn), int(head[1] - 0.6), RAMPS["trefoil"][1])


def ground(canvas, west, east, north, foot, rng):
    """Le sol de la héronnière : des orties, des fientes en éclaboussures, des brindilles tombées, une plume grise."""
    for clump_x, clump_y, count in ((west + 8, foot - 4, 5), (west + 56, foot - 8, 3), (east - 40, foot - 2, 4), (east - 6, north + 30, 3),
                                    (west + 2, north + 26, 3)):
        nettles = np.zeros(canvas.xs.shape, bool)
        for _ in range(count):                                   # les orties, qui aiment la terre des héronnières
            x, y = clump_x + rng.uniform(-6, 6), clump_y + rng.uniform(-2, 2)
            tall = rng.uniform(12, 20)
            stem, _ = local_stroke(canvas, segment((x, y), (x + rng.uniform(-2, 2), y - tall), 12), 1.0)
            canvas.paint(stem, RAMPS["fen"][2], normal=UP, height=standing(canvas, y))
            nettles |= stem
            for step in range(4):
                pair_y = y - tall * (0.3 + 0.2 * step)
                size = 3.2 - 0.5 * step
                for side in (-1, 1):
                    leaf, along = local_stroke(canvas, bezier((x, pair_y), (x + side * size, pair_y - 0.5), (x + side * size * 1.5, pair_y + 1.5), 10), 2.4, 0.6)
                    teeth = leaf & ((canvas.xs + canvas.ys) % 2 == 0) & (along > 0.3)
                    paint_ramps(canvas, leaf, 0.38 + 0.2 * (side < 0) - 0.08 * step + 0.12 * teeth, ("fen", "rush"), 0.35, normal=UP, height=standing(canvas, y))
                    nettles |= leaf
        outline(canvas, nettles)
    for _ in range(18):                                          # les fientes au sol
        x, y = rng.uniform(west, east), rng.uniform(north + 4, foot)
        splat = ellipse(canvas, x, y, rng.uniform(1.2, 2.6), rng.uniform(0.8, 1.4))[0] & (canvas.rgba[..., 3] == 0)
        canvas.paint(splat, RAMPS["whitewash"][6], normal=UP, height=0)
        canvas.paint(shift(splat, 0, 2) & ~splat & (canvas.rgba[..., 3] == 0) & (noise_2d(canvas, 1, 1, 4301) > 0.5), RAMPS["chalk_cool"][5], normal=UP, height=0)
    for _ in range(6):                                           # les brindilles tombées des nids
        x, y = rng.uniform(west + 6, east - 6), rng.uniform(north + 10, foot - 2)
        angle = rng.uniform(-0.6, 0.6)
        twig, _ = local_stroke(canvas, segment((x, y), (x + np.cos(angle) * 9, y + np.sin(angle) * 3), 10), 1.1)
        twig &= canvas.rgba[..., 3] == 0
        canvas.paint(twig, RAMPS["bark"][2 + int(rng.integers(0, 2))], normal=UP, height=1)
    feather, along = local_stroke(canvas, bezier((east - 30, foot - 6), (east - 24, foot - 8), (east - 18, foot - 7), 12), 2.2, 0.8)
    paint_ramps(canvas, feather, 0.82 - 0.25 * along - 0.15 * (canvas.ys > foot - 7), ("chalk",), normal=UP, height=1)
    canvas.paint(feather & (along > 0.8), RAMPS["slate"][2])
    outline(canvas, feather)


PIECES = [
    landmark_piece(HERONRY, 9, 12, heronry),
    Piece(WRECK, 4, 3, 2, 2.5, False, wreck),
]
