"""Les meubles des métiers du marais (lot 6, D31), premier de trois fichiers : les outils de dessin communs et le
gros de l'atelier du mécanicien et forgeron (forge, établi, tableau à outils, tas de ferraille). La suite de l'atelier
et le chantier des bacôves sont dans pieces/marsh_interior_trades_2.py, la maison du maraîcher dans
pieces/marsh_interior_trades_3.py ; tous deux reprennent les outils de ce fichier.

Mêmes règles que pieces/interior_furniture.py : l'emprise est la rangée du bas de l'image, ce qui dépasse se dessine
devant le mur du fond ; la lumière vient du nord-ouest (dessus plus clair que la façade, gauche plus claire que
droite) ; jamais en miroir ; chaque objet est cerné (D14), chaque volume porte sa normale et sa hauteur.
"""
import numpy as np
from kit.canvas import fbm, grow, noise_2d, outline, to_ramp, to_ramps
from kit.charter import RAMPS
from kit.finish import finish
from kit.furniture import standing, wood
from kit.house_parts import FACADE_NORMAL, UP, box, dot
from pieces import Piece
from pieces.interior_furniture import foot_of, opaque
from pieces.interior_room import wall_hung

SLOPE_NORMAL = np.array([0.0, 0.8, 0.6])           # une face qui penche vers l'arrière (hotte, couvercle)
FIRE = np.array([255.0, 150.0, 60.0])              # la lueur d'un feu sur ce qui l'entoure


# ---------------------------------------------------------------- les outils de dessin


def tone(value, names, hue=0.5):
    """Les couleurs d'une valeur (0 l'ombre, 1 la lumière) sur une rampe, ou sur plusieurs mêlées par `hue`."""
    if np.ndim(value) == 0:                                                   # une seule couleur
        return tone(np.full((1, 1), float(value)), names, hue)[0, 0]
    if isinstance(names, str):
        return to_ramp(value, RAMPS[names], substeps=5)
    return to_ramps(value, [RAMPS[name] for name in names], hue, steps=4, substeps=5)


def ellipse(canvas, cx, cy, rx, ry):
    """L'ellipse de centre (cx, cy) et de demi-axes rx, ry, en points."""
    return ((canvas.xs + 0.5 - cx) / rx) ** 2 + ((canvas.ys + 0.5 - cy) / ry) ** 2 < 1


def bulge(off_x, off_y):
    """La normale d'un volume bombé vu de face : off_x, off_y de -1 à 1, l'écart au centre vers l'est et vers le
    bas de l'écran."""
    off_x, off_y = np.clip(off_x, -1, 1), np.clip(off_y, -1, 1)
    return np.stack(np.broadcast_arrays(off_x, np.sqrt(np.clip(1 - off_x ** 2 - off_y ** 2, 0.04, 1)), -off_y), -1)


def stroke(canvas, x0, y0, x1, y1, half_width):
    """Un trait épais de (x0, y0) à (x1, y1), bouts arrondis : son masque, la position le long du trait (0 au
    départ, 1 à l'arrivée), l'écart en travers (-1 sur le bord tourné vers la lumière, 1 sur l'autre) et la
    normale de ce bord-là, dans l'écran."""
    dx, dy = x1 - x0, y1 - y0
    length = max(np.hypot(dx, dy), 1e-6)
    px, py = canvas.xs + 0.5 - x0, canvas.ys + 0.5 - y0
    along = np.clip((px * dx + py * dy) / length ** 2, 0, 1)
    side_x, side_y = -dy / length, dx / length
    if side_x + side_y > 0:                                                  # le côté tourné vers le haut à gauche
        side_x, side_y = -side_x, -side_y
    across = -(px * side_x + py * side_y) / half_width
    mask = np.hypot(px - along * dx, py - along * dy) < half_width
    return mask, along, across, (side_x, side_y)


def rod(canvas, x0, y0, x1, y1, half_width, names, value, foot, hue=0.5, shine=0.18, ring=False):
    """Une pièce ronde et longue (manche, barre, tuyau, rame) : claire sur son bord nord-ouest, un fil de reflet,
    sombre de l'autre côté ; cernée si `ring`. Rend son masque et la position le long du trait."""
    mask, along, across, (side_x, side_y) = stroke(canvas, x0, y0, x1, y1, half_width)
    value = value - 0.26 * across - 0.1 * across ** 2 + shine * (np.abs(across + 0.45) < 0.3)
    face(canvas, mask, tone(value, names, hue), foot, bulge(-across * side_x, -across * side_y))
    if ring:
        outline(canvas, mask)
    return mask, along


def face(canvas, mask, colours, foot, normal=FACADE_NORMAL):
    """Peint une face qui se dresse depuis le pied (sa hauteur au-dessus du sol, kit/furniture.standing)."""
    canvas.paint(mask, colours, normal=normal, height=standing(canvas, foot))
    return mask


def timber(canvas, mask, value, seed, foot, along_x=True, names=("oak", "wood"), hue=0.45, normal=FACADE_NORMAL, ring=True):
    """Une pièce de bois dressée depuis le pied (kit/furniture.wood), cernée si `ring`. Rend son masque."""
    wood(canvas, mask, value, seed, normal, standing(canvas, foot), along_x, names, hue)
    if ring:
        outline(canvas, mask)
    return mask


def iron_work(canvas, mask, value, seed, foot, normal=FACADE_NORMAL, height=None, rust=0.35, bright=False, ring=False):
    """Du fer : le métal nu, bleu-gris (plus clair s'il est poli), grêlé, piqué de rouille par plaques ; dressé
    depuis le pied, sauf `height` donnée ; cerné si `ring`. Rend son masque."""
    grit, patches = 0.08 * (noise_2d(canvas, 1, 1, seed) - 0.5), fbm(canvas, 5, 5, seed + 1)
    canvas.paint(mask, tone(value + grit, ("slate", "chalk_cool") if bright else ("iron", "slate"), 0.45 if bright else 0.75), normal=normal,
                 height=standing(canvas, foot) if height is None else height)
    rusty = mask & (patches > 0.72 - 0.4 * rust)
    canvas.paint(rusty, tone(value + grit + 0.25 * (patches - 0.5), ("sandstone_rust", "earth_red", "ochre"), np.clip((patches - 0.35) * 2, 0, 1)))
    if ring:
        outline(canvas, mask)
    return mask


def bricks(canvas, mask, value, seed, foot, course=4, length=8):
    """Un appareil de briques : chaque brique son ton, les joints de mortier clair, l'arête du dessus au jour."""
    rng = np.random.default_rng(seed)
    row = (canvas.ys // course).astype(int)
    shifted = canvas.xs + (length // 2) * (row % 2)
    brick_id = (row * 17 + (shifted // length).astype(int)) % 256
    spread = rng.uniform(-0.12, 0.12, 256)[brick_id]
    mortar = (canvas.ys % course == course - 1) | (shifted % length == length - 1)
    hue = np.clip(0.5 + 3 * spread + 0.2 * (noise_2d(canvas, 2, 2, seed) - 0.5), 0, 1)
    face(canvas, mask & ~mortar, tone(value + spread + 0.06 * (noise_2d(canvas, 1, 1, seed + 1) - 0.5), ("brick_rose", "brick", "roof_tile"), hue), foot)
    canvas.paint(mask & ~mortar & (canvas.ys % course == 0), tone(value + spread + 0.22, "brick"))
    canvas.paint(mask & mortar, tone(value - 0.05 + 0.1 * noise_2d(canvas, 1, 1, seed + 2), "chalk_warm"))


def curl(canvas, cx, cy, radius, foot):
    """Un copeau roulé : un anneau de bois blond, ouvert sur un côté, clair en haut à gauche."""
    distance = np.hypot(canvas.xs + 0.5 - cx, canvas.ys + 0.5 - cy)
    angle = np.arctan2(canvas.ys + 0.5 - cy, canvas.xs + 0.5 - cx)
    ring = (distance > radius - 1.1) & (distance < radius + 0.5) & (np.abs(angle - 0.9) > 0.7)
    canvas.paint(ring, tone(0.75 - 0.25 * np.sin(angle + 0.8) + 0.1 * (distance < radius - 0.4), ("straw", "sand"), 0.4), normal=UP, height=standing(canvas, foot) + 2)
    return ring


def firelight(canvas, cx, cy, radius, strength, keep):
    """La lueur d'un feu sur ce qui l'entoure : les points peints tirent vers l'orangé près du feu, sauf `keep`
    (ce qui luit déjà)."""
    distance = np.hypot(canvas.xs + 0.5 - cx, (canvas.ys + 0.5 - cy) * 1.25) / radius
    weight = strength * np.clip(1 - distance, 0, 1) ** 1.5
    lit = (canvas.rgba[..., 3] > 0) & ~keep & (weight > 0)
    rgb = canvas.rgba[..., :3].astype(float)
    rgb += (FIRE - rgb) * weight[..., None]
    canvas.rgba[lit, :3] = np.round(np.clip(rgb[lit], 0, 255)).astype(np.uint8)


def close(canvas, foot, glowing=None):
    """La finition (kit/finish) puis le cerne de la silhouette ; ce qui luit (`glowing`) ne se refroidit pas."""
    kept = canvas.rgba[glowing].copy() if glowing is not None else None
    finish(canvas, foot)
    if glowing is not None:
        canvas.rgba[glowing] = kept
    outline(canvas, opaque(canvas))


def coals(canvas, cx, cy, rx, ry, seed):
    """Un lit de braises : des morceaux de charbon, noirs au bord, rouges puis jaunes vers le cœur, et entre eux
    la fente qui flambe. Rend le masque de ce qui luit."""
    bed = ellipse(canvas, cx, cy, rx, ry)
    heat = np.clip(1 - ((canvas.xs + 0.5 - cx) / rx) ** 2 - ((canvas.ys + 0.5 - cy) / ry) ** 2, 0, 1)
    lumps = noise_2d(canvas, 2.2, 1.8, seed)
    lump = bed & (lumps > 0.4)
    canvas.paint(bed & ~lump, tone(0.45 + 0.6 * heat, "lamp"), normal=UP, height=standing(canvas, cy + 30))
    canvas.paint(lump, tone(0.25 + 0.9 * (lumps - 0.4) + 0.25 * heat, ("tar", "pack_red", "starfish", "lamp"), np.clip(heat * 1.25, 0, 1)), normal=UP, height=standing(canvas, cy + 30) + 1)
    return bed


# ---------------------------------------------------------------- l'atelier du mécanicien et forgeron


def forge(canvas):
    """La forge : un foyer de briques à hauteur de taille, son cendrier voûté ; les braises rougeoyantes où chauffe
    une barre tenue par les pinces ; la hotte de tôle rivetée et noircie, son fer à cheval porte-bonheur, son
    conduit ; le soufflet de cuir à plis sur son chevalet, sa buse de laiton plantée dans le feu."""
    foot, xs, ys = foot_of(canvas), canvas.xs, canvas.ys
    iron_work(canvas, box(canvas, 18, 1, 30, 10), 0.5 - 0.35 * (xs - 18) / 12, 901, foot, rust=0.15)
    iron_work(canvas, box(canvas, 17, 5, 31, 6), 0.75 - 0.45 * (xs - 17) / 14, 902, foot, normal=UP, rust=0.05, bright=True)
    rise = np.clip((ys - 10) / 24, 0, 1)
    half = 8 + 16 * rise
    hood = (np.abs(xs + 0.5 - 24) < half) & (ys >= 10) & (ys <= 34)
    flank = hood & (half - np.abs(xs + 0.5 - 24) < 3)
    value = 0.56 - 0.22 * (xs - 4) / 40 - 0.22 * (1 - rise) + 0.08 * (noise_2d(canvas, 3, 7, 903) - 0.5)
    iron_work(canvas, hood & ~flank, value, 904, foot, normal=SLOPE_NORMAL, rust=0.04)
    iron_work(canvas, flank, value + np.where(xs < 24, 0.24, -0.18), 905, foot, rust=0.04)
    for seam_y in (17, 26):                                                  # les joints rivetés de la tôle
        canvas.paint(hood & (ys == seam_y), tone(value - 0.25, ("iron", "slate"), 0.6))
        canvas.paint(hood & (ys == seam_y + 1), tone(value + 0.18, ("slate", "chalk_cool"), 0.3))
        canvas.paint(hood & (ys == seam_y - 2) & (xs % 4 == 1), tone(value + 0.4, ("slate", "chalk_cool"), 0.5))
    shoe = ((ellipse(canvas, 24, 20, 4.6, 4.4) & (ys >= 20)) | box(canvas, 20, 15, 28, 19)) & ~((ellipse(canvas, 24, 20, 2.6, 2.4) & (ys >= 20)) | box(canvas, 22, 14, 25, 19))
    face(canvas, shoe, tone(0.85 - 0.3 * (xs - 20) / 8 - 0.18 * (ys - 15) / 9, ("slate", "chalk_cool"), 0.55), foot)
    canvas.paint(box(canvas, 19, 15, 21, 15) | box(canvas, 26, 15, 28, 15), RAMPS["chalk_cool"][5])           # les crampons
    outline(canvas, shoe)
    lip = (np.abs(xs + 0.5 - 24) < 25) & (ys >= 34) & (ys <= 38)
    iron_work(canvas, lip, 0.72 - 0.3 * (ys - 34) / 4 - 0.25 * (xs / 48), 906, foot, rust=0.1)
    canvas.paint(lip & (ys == 38) & (np.abs(xs - 24) < 15), tone(0.55 - 0.03 * np.abs(xs - 24), ("berry", "lamp"), 0.3))   # le feu éclaire la lèvre
    outline(canvas, hood | lip | box(canvas, 18, 1, 30, 10))
    back = box(canvas, 4, 39, 44, 41)                                         # le fond du foyer, rougi
    face(canvas, back, tone(0.45 + 0.4 * np.clip(1 - np.abs(xs - 24) / 18, 0, 1) - 0.25 * (xs % 8 == 7), ("brick", "shell_orange"), 0.6), foot)
    bed = box(canvas, 3, 42, 45, 51)
    near_fire = np.clip(1 - np.hypot((xs - 24) / 22, (ys - 47) / 6), 0, 1)
    canvas.paint(bed, tone(0.62 - 0.2 * (xs - 3) / 42 + 0.1 * (noise_2d(canvas, 1, 1, 907) - 0.5) + 0.1 * (ys == 42), ("stone", "chalk_warm", "shell_orange"),
                           np.clip(0.3 + 0.7 * near_fire, 0, 1)), normal=UP, height=foot - 42)
    glowing = coals(canvas, 24, 46.5, 15, 4.4, 908)
    canvas.paint(box(canvas, 3, 52, 45, 53), tone(0.8 - 0.35 * (xs - 3) / 42 - 0.25 * (ys == 53), ("slate", "chalk_cool"), 0.4), normal=FACADE_NORMAL, height=foot - 52)
    front = box(canvas, 3, 54, 45, foot)
    bricks(canvas, front, 0.48 - 0.15 * (xs - 3) / 42, 909, foot)
    arch = (box(canvas, 18, 66, 30, foot - 2) | ellipse(canvas, 24, 66.5, 6.5, 4)) & (ys <= foot - 2)
    arch_ring = ((box(canvas, 16, 66, 32, foot - 2) | ellipse(canvas, 24, 66.5, 8.5, 6)) & ~arch) & (ys <= foot - 2)
    face(canvas, arch_ring, tone(0.6 - 0.2 * (xs > 24) + 0.15 * (np.floor(np.arctan2(66 - ys, xs - 24) * 3) % 2), "chalk_warm"), foot)
    canvas.paint(arch, tone(0.1 + 0.08 * (ys - 62) / 14, "cave_dark"))
    embers = arch & (ys >= foot - 4) & (noise_2d(canvas, 1, 1, 910) > 0.55)
    canvas.paint(embers, tone(0.3 + 0.5 * noise_2d(canvas, 1, 1, 911), ("pack_red", "lamp"), 0.4))
    canvas.paint(arch & (ys >= foot - 5) & ~embers, tone(0.35 + 0.1 * noise_2d(canvas, 1, 1, 912), "stone"))
    glowing |= embers
    outline(canvas, bed | front)
    # la barre qui chauffe, et les pinces qui la tiennent, les poignées pendues au-dessus du bord
    bar, along = rod(canvas, 17, 47, 32, 45, 1.3, "slate", 0.5, foot)
    heat = np.clip((along - 0.2) / 0.8, 0, 1)
    canvas.paint(bar, tone(0.35 + 0.7 * heat - 0.15 * (ys > 46), ("iron", "pack_red", "starfish", "lamp"), heat))
    glowing |= bar & (along > 0.35)
    tongs = np.zeros(xs.shape, bool)
    for jaw_y, handle_x, handle_y in ((45.8, 3, 57), (48.4, 7, 60)):
        arm, _ = rod(canvas, 18, jaw_y, handle_x, handle_y, 0.95, ("slate", "chalk_cool"), 0.62, foot, 0.4)
        tongs |= arm
    pivot = ellipse(canvas, 14.5, 49.2, 1.5, 1.5)
    canvas.paint(pivot, tone(0.85 - 0.3 * (xs > 14), ("slate", "chalk_cool"), 0.5))
    outline(canvas, tongs | pivot)
    # le soufflet en poire couché sur son chevalet : la planche du dessus et ses clous de laiton, le cuir plissé
    # dessous, la buse plantée dans le feu, la poignée
    for leg_x in (48, 57):
        timber(canvas, box(canvas, leg_x, 50, leg_x + 2, foot), 0.45 - 0.15 * (xs - leg_x), 913 + leg_x, foot, False, ring=False)
    timber(canvas, box(canvas, 48, 65, 59, 66), 0.4, 914, foot, ring=False)

    def pear(centre_y):
        taper = (xs >= 44) & (xs <= 54) & (np.abs(ys + 0.5 - centre_y) < 1.2 + 3.6 * (xs + 0.5 - 44) / 10)
        return ellipse(canvas, 54.5, centre_y, 7, 4.6) | taper

    board = pear(41)
    sides = (pear(42) | pear(43) | pear(44) | pear(45)) & ~board
    sole = pear(46.5) & ~board & ~sides
    face(canvas, sides, tone(0.7 - 0.45 * (xs % 3 == 0) + 0.12 * (xs % 3 == 1) - 0.15 * (xs > 57), ("shell_orange", "earth_red", "work_brown"), 0.55), foot)
    timber(canvas, sole, 0.35, 915, foot, ring=False)
    wood(canvas, board, 0.78 - 0.25 * (xs - 44) / 18 - 0.12 * (ys - 37) / 8, 916, UP, foot - 41, True, ("oak", "wood"), 0.4)
    canvas.paint(ellipse(canvas, 54.5, 41, 2.2, 1.6), tone(0.75 - 0.3 * (xs > 54), ("buttercup", "trefoil"), 0.4))
    for stud_x, stud_y in ((49, 39), (53, 37), (57, 37), (60, 39), (61, 43), (47, 42)):
        dot(canvas, stud_x, stud_y, RAMPS["buttercup"][4])
    nozzle, _ = rod(canvas, 45, 42.5, 38.5, 45.5, 1.25, ("buttercup", "trefoil"), 0.6, foot, 0.4)
    grip, _ = rod(canvas, 60.5, 40.5, 62, 36.5, 0.9, ("oak", "wood"), 0.6, foot, 0.3)
    outline(canvas, board | sides | sole | nozzle | grip)
    for spark_x, spark_y in ((19, 36), (27, 31), (23, 28), (31, 37), (16, 32), (34, 33)):
        dot(canvas, spark_x, spark_y, RAMPS["lamp"][4])
        dot(canvas, spark_x, spark_y + 1, RAMPS["lamp"][2])
        glowing |= box(canvas, spark_x, spark_y, spark_x, spark_y + 1)
    firelight(canvas, 24, 46, 26, 0.4, glowing)
    close(canvas, foot, glowing)


def saw_blade(canvas, x0, x1, top_left, top_right, bottom, foot, value=0.72):
    """La lame d'une scie à main, de x0 (la pointe) à x1 (le talon) : l'acier poli, son reflet, et la denture le
    long du bord du bas. Rend son masque."""
    upper = top_left + (top_right - top_left) * (canvas.xs - x0) / max(x1 - x0, 1)
    blade = (canvas.xs >= x0) & (canvas.xs <= x1) & (canvas.ys >= upper) & (canvas.ys <= bottom)
    canvas.paint(blade, tone(value - 0.25 * (canvas.ys - upper) / max(bottom - top_left, 1) - 0.12 * (canvas.xs - x0) / (x1 - x0)
                             + 0.2 * (np.abs(canvas.ys - upper - 1.5) < 0.6), ("slate", "chalk_cool"), 0.55), normal=FACADE_NORMAL, height=standing(canvas, foot))
    teeth = (canvas.xs >= x0) & (canvas.xs <= x1) & (canvas.ys == bottom + 1) & (canvas.xs % 2 == 0)
    canvas.paint(teeth, RAMPS["slate"][2])
    return blade | teeth


def screwdriver(canvas, x, top, handle_ramp, length, foot):
    """Un tournevis pendu, manche de couleur en haut : le manche bombé, sa bague de laiton, la tige d'acier."""
    handle = box(canvas, x - 1, top, x + 1, top + 6) | box(canvas, x, top - 1, x, top)
    face(canvas, handle, tone(0.72 - 0.3 * (canvas.xs - x + 1) / 2 - 0.12 * ((canvas.ys - top) % 3 == 2), handle_ramp), foot, bulge((canvas.xs - x) / 1.5, 0))
    canvas.paint(box(canvas, x - 1, top + 7, x + 1, top + 7), tone(0.8 - 0.3 * (canvas.xs - x + 1) / 2, "buttercup"))
    shaft = box(canvas, x, top + 8, x, top + 7 + length)
    face(canvas, shaft, tone(0.75 - 0.2 * (canvas.ys - top) / length, ("slate", "chalk_cool"), 0.5), foot)
    return handle | shaft | box(canvas, x - 1, top + 7, x + 1, top + 7)


def hammer(canvas, x, top, length, foot, seed):
    """Un marteau pendu par sa tête : la tête d'acier (la panne d'un côté, l'arrache-clou de l'autre), le manche."""
    handle, _ = rod(canvas, x, top + 3, x, top + length, 1.2, ("oak", "straw"), 0.62, foot, 0.4, shine=0.1)
    head = box(canvas, x - 4, top, x + 3, top + 2) | box(canvas, x + 3, top + 1, x + 5, top + 3)
    iron_work(canvas, head, 0.78 - 0.35 * (canvas.xs - x + 4) / 9 - 0.12 * (canvas.ys - top), seed, foot, rust=0.1, bright=True)
    outline(canvas, handle | head)


def tool_bench(canvas):
    """L'établi du mécanicien, chargé : le dosseret à outils (scie à cadre, tournevis, deux marteaux, l'équerre),
    l'étau bleu qui serre une planchette, une scie et un marteau posés, le rabot et ses copeaux, le bocal de
    clous ; sous le plateau, une caisse à outils, un bidon d'huile et des chutes de bois."""
    foot, xs, ys = foot_of(canvas), canvas.xs, canvas.ys
    back = box(canvas, 3, 3, 92, 30)
    timber(canvas, back, 0.38 - 0.1 * (xs % 12 == 0) + 0.05 * (xs % 12 == 1) - 0.08 * (xs / 92), 920, foot, False, ring=False)
    wood(canvas, box(canvas, 2, 1, 93, 3), 0.75 - 0.15 * (ys - 1), 921, UP, standing(canvas, foot))
    # la scie à cadre : deux bras, la traverse, la lame dentée en bas, la corde torsadée et sa clavette en haut
    for arm_x in (7, 31):
        rod(canvas, arm_x, 6, arm_x + (1 if arm_x == 7 else -1), 26, 1.1, ("oak", "wood"), 0.62, foot, 0.3, shine=0.08)
    rod(canvas, 8, 16, 30, 16, 0.9, ("oak", "wood"), 0.6, foot, 0.3, shine=0.08)
    blade = box(canvas, 8, 23, 30, 24)
    face(canvas, blade, tone(0.8 - 0.25 * (ys - 23) - 0.15 * (xs / 30), ("slate", "chalk_cool"), 0.5), foot)
    canvas.paint(box(canvas, 8, 25, 30, 25) & (xs % 2 == 0), RAMPS["slate"][2])
    cord = box(canvas, 8, 7, 30, 8)
    face(canvas, cord, tone(0.75 - 0.3 * ((xs + ys) % 3 == 0), ("straw", "sand"), 0.4), foot)
    toggle, _ = rod(canvas, 19, 7.5, 21, 14, 0.8, ("oak", "wood"), 0.55, foot)
    outline(canvas, blade | cord | toggle | box(canvas, 6, 6, 9, 26) | box(canvas, 29, 6, 32, 26) | box(canvas, 8, 15, 30, 17))
    # le râtelier à tournevis
    tools = np.zeros(back.shape, bool)
    for index, handle_ramp in enumerate(("shutter_red", "buttercup", "shutter_green", "boat_blue", "starfish")):
        tools |= screwdriver(canvas, 39 + index * 4, 6, handle_ramp, 8 + (index * 3) % 5, foot)
    wood(canvas, box(canvas, 37, 13, 57, 14), 0.7 - 0.25 * (ys - 13), 922, UP, standing(canvas, foot))
    outline(canvas, tools | box(canvas, 37, 13, 57, 14))
    hammer(canvas, 63, 6, 16, foot, 923)
    hammer(canvas, 72, 8, 12, foot, 924)
    square = box(canvas, 83, 6, 85, 26) | box(canvas, 83, 24, 90, 26)
    face(canvas, square & (xs <= 85) & (ys < 24), tone(0.65 - 0.2 * (xs - 83), ("oak", "wood"), 0.6), foot)
    face(canvas, square & ~((xs <= 85) & (ys < 24)), tone(0.82 - 0.2 * (ys - 24) - 0.1 * (xs > 87), ("slate", "chalk_cool"), 0.5), foot)
    canvas.paint(square & (ys == 25) & (xs % 2 == 1) & (xs > 85), RAMPS["slate"][1])
    outline(canvas, square)
    for nail_x in (19, 63, 74, 84):
        dot(canvas, nail_x, 5, RAMPS["slate"][5])
    # le plateau, son chant épais, les pieds et la tablette du bas
    top = box(canvas, 1, 31, 94, 40)
    wood(canvas, top, 0.74 - 0.14 * (xs / 94) + 0.05 * (ys == 31), 925, UP, foot - 31, True, ("straw", "oak"), 0.55)
    canvas.paint(top & (fbm(canvas, 6, 3, 926) > 0.64), tone(0.42 + 0.1 * noise_2d(canvas, 1, 1, 927), ("oak", "wood"), 0.5))      # les taches d'huile
    timber(canvas, box(canvas, 1, 41, 94, 47), 0.5 - 0.12 * (xs / 94) - 0.12 * (ys == 47), 928, foot, ring=False)
    canvas.paint(box(canvas, 1, 41, 94, 41), tone(0.8 - 0.2 * (xs / 94), ("straw", "oak"), 0.5))
    for leg_x in (3, 88):
        timber(canvas, box(canvas, leg_x, 48, leg_x + 4, foot), 0.48 - 0.25 * (xs - leg_x) / 4, 929 + leg_x, foot, False, ring=False)
    canvas.paint(box(canvas, 8, 48, 87, foot - 9), tone(0.12 + 0.03 * noise_2d(canvas, 2, 2, 930), "cave_dark"))           # l'ombre sous le plateau
    wood(canvas, box(canvas, 8, 50, 87, 51), 0.5, 931, UP, foot - 50)
    toolbox = box(canvas, 12, 52, 36, foot - 3)
    face(canvas, toolbox, tone(0.58 - 0.25 * (xs - 12) / 24 - 0.15 * (ys == 52), ("shutter_red", "pack_red"), 0.4), foot)
    canvas.paint(box(canvas, 22, 49, 26, 50), RAMPS["slate"][4])
    canvas.paint(box(canvas, 13, 55, 35, 55), RAMPS["pack_red"][1])
    outline(canvas, toolbox)
    can = box(canvas, 42, 50, 50, foot - 3)
    face(canvas, can, tone(0.62 - 0.3 * (xs - 42) / 8, ("boat_green", "verdigris"), 0.4), foot, bulge((xs - 46) / 4, 0))
    canvas.paint(box(canvas, 43, 54, 49, 56), tone(0.85 - 0.2 * (xs > 46), "whitewash"))
    canvas.paint(box(canvas, 47, 48, 48, 49), RAMPS["buttercup"][3])
    outline(canvas, can)
    for left, length, seed in ((56, 22, 932), (60, 18, 933)):
        timber(canvas, box(canvas, left, foot - 7 - (left - 56) // 2, left + length, foot - 4 - (left - 56) // 2), 0.62 - 0.2 * (ys > foot - 6 - (left - 56) // 2), seed, foot, True, ("straw", "oak"), 0.4)
    # l'étau : les mâchoires bleues au-dessus du plateau, la vis et sa poignée devant le chant
    vise = box(canvas, 5, 29, 18, 34) | box(canvas, 8, 35, 15, 40)
    face(canvas, vise, tone(0.68 - 0.35 * (xs - 5) / 13 - 0.15 * (ys > 34), ("boat_blue", "shutter_blue"), 0.4), foot)
    canvas.paint(box(canvas, 5, 29, 18, 29), RAMPS["boat_blue"][5])
    canvas.paint(box(canvas, 11, 29, 12, 34), tone(0.75, ("slate", "chalk_cool"), 0.5))
    timber(canvas, box(canvas, 9, 21, 14, 28), 0.72 - 0.2 * (xs - 9) / 5, 934, foot, False, ("straw", "oak"), 0.4, ring=False)
    screw, _ = rod(canvas, 11.5, 40, 11.5, 45, 1.3, ("slate", "chalk_cool"), 0.6, foot, 0.5)
    handle, _ = rod(canvas, 11.5, 42, 11.5, 53, 0.7, ("slate", "chalk_cool"), 0.65, foot, 0.5)
    for knob_y in (41.5, 53):
        canvas.paint(ellipse(canvas, 11.5, knob_y, 1.6, 1.4), tone(0.7 - 0.3 * (xs > 11), ("slate", "chalk_cool"), 0.5))
    outline(canvas, vise | box(canvas, 9, 21, 14, 28) | screw | handle)
    # sur le plateau : un marteau, une scie, le rabot, les copeaux, le bocal de clous
    lying, _ = rod(canvas, 22, 37, 36, 36, 1.0, ("oak", "straw"), 0.66, foot, 0.4)
    head = box(canvas, 36, 33, 39, 39)
    iron_work(canvas, head, 0.8 - 0.4 * (xs - 36) / 3, 935, foot, normal=UP, height=foot - 33, rust=0.1, bright=True)
    outline(canvas, lying | head)
    saw = saw_blade(canvas, 42, 60, 34.5, 31, 37, foot)
    grip = box(canvas, 60, 30, 67, 38) & ~box(canvas, 62, 32, 65, 35)
    wood(canvas, grip, 0.62 - 0.2 * (xs - 60) / 7, 936, UP, foot - 30, True, ("wood", "oak"), 0.5)
    for rivet_y in (31, 36):
        dot(canvas, 61, rivet_y, RAMPS["buttercup"][3])
    outline(canvas, saw | grip)
    shavings = np.zeros(back.shape, bool)
    for centre_x, centre_y, radius in ((70, 38, 2.2), (75, 39, 1.8), (85, 39, 2.4), (90, 37, 1.6), (79, 42, 2.0), (66, 44, 1.8), (93, 45, 1.7),
                                       (55, 60, 2.2), (62, 61, 1.6), (70, 59, 2.0)):
        shavings |= curl(canvas, centre_x, centre_y, radius, foot)
    plane = box(canvas, 69, 29, 86, 35)
    timber(canvas, plane, 0.66 - 0.2 * (ys - 29) / 6 - 0.1 * (xs - 69) / 17, 937, foot, True, ("straw", "oak"), 0.6, ring=False)
    canvas.paint(box(canvas, 69, 29, 86, 29), RAMPS["straw"][4])
    knob = ellipse(canvas, 72, 27.5, 2.2, 2.2)
    face(canvas, knob, tone(0.7 - 0.3 * (xs > 72), ("wood", "oak"), 0.5), foot, bulge((xs - 72) / 2, (ys - 27) / 2))
    tote = box(canvas, 81, 23, 84, 29) & ~box(canvas, 82, 25, 83, 27)
    timber(canvas, tote, 0.58 - 0.2 * (xs - 81) / 3, 938, foot, False, ("wood", "oak"), 0.5, ring=False)
    iron = box(canvas, 76, 24, 78, 29)
    iron_work(canvas, iron, 0.85 - 0.3 * (xs - 76) / 2, 939, foot, rust=0.05, bright=True)
    curl_out = curl(canvas, 74.5, 24, 2.3, foot)
    outline(canvas, plane | knob | tote | iron | curl_out)
    jar_body = box(canvas, 86, 22, 93, 38)
    nails = jar_body & (ys >= 26) & (xs > 86) & (xs < 93)
    face(canvas, jar_body, tone(0.9 - 0.3 * (xs - 86) / 7, ("chalk_cool", "glass"), 0.25), foot, bulge((xs - 89.5) / 4, 0))
    canvas.paint(nails, tone(0.3 + 0.25 * ((xs + ys) % 3 == 0) + 0.3 * ((xs * 3 + ys * 5) % 7 == 0) - 0.15 * (xs - 86) / 7, ("iron", "slate", "chalk_cool"), 0.55))
    canvas.paint(jar_body & (xs == 87) & (ys > 22) & (ys < 37), RAMPS["glass"][-1])
    canvas.paint(box(canvas, 86, 22, 93, 22), RAMPS["chalk_cool"][-1])
    lid = box(canvas, 86, 20, 93, 21)
    canvas.paint(lid, tone(0.7 - 0.3 * (xs - 86) / 7, ("shutter_red", "pack_red"), 0.4), normal=UP, height=foot - 20)
    outline(canvas, jar_body | lid)
    close(canvas, foot)


def tool_wall(canvas):
    """Le tableau à outils du mécanicien, sur ses planches peintes en vert : chaque outil pendu à son clou devant
    sa silhouette peinte en clair — la scie égoïne, la scie à métaux, trois clés plates, trois tournevis, trois
    ciseaux à bois, la tenaille ; la place du marteau est vide (il est sur l'établi)."""
    foot, xs, ys = canvas.height_px, canvas.xs, canvas.ys
    board = box(canvas, 2, 3, 61, 40)
    canvas.paint(board, tone(0.5 - 0.1 * (xs / 61) + 0.12 * (noise_2d(canvas, 1, 6, 950) - 0.5) - 0.14 * (xs % 10 == 0) + 0.06 * (xs % 10 == 1),
                             ("shutter_green", "boat_green"), 0.4), normal=FACADE_NORMAL, height=standing(canvas, foot + 30))
    timber(canvas, board & ~box(canvas, 4, 5, 59, 38), 0.55 - 0.2 * (xs / 61) + 0.15 * (ys < 5) - 0.15 * (ys > 38), 951, foot + 30, ring=False)
    tools = np.zeros(board.shape, bool)
    # la scie égoïne
    tools |= saw_blade(canvas, 7, 29, 11, 9, 13, foot + 30, 0.8)
    grip = box(canvas, 29, 7, 35, 14) & ~box(canvas, 31, 9, 33, 11)
    timber(canvas, grip, 0.66 - 0.2 * (xs - 29) / 6, 953, foot + 30, False, ("wood", "oak"), 0.4, ring=False)
    tools |= grip
    # la scie à métaux : l'arc d'acier bleui, la lame, la poignée rouge
    bow = (box(canvas, 41, 7, 56, 8) | box(canvas, 41, 7, 42, 13) | box(canvas, 55, 7, 56, 13))
    iron_work(canvas, bow, 0.65 - 0.25 * (xs - 41) / 15, 954, foot + 30, rust=0.1, bright=True)
    canvas.paint(box(canvas, 42, 12, 55, 12), tone(0.85 - 0.2 * (xs - 42) / 13, ("slate", "chalk_cool"), 0.5))
    canvas.paint(box(canvas, 42, 13, 55, 13) & (xs % 2 == 0), RAMPS["slate"][2])
    handle = box(canvas, 39, 11, 41, 14)
    canvas.paint(handle, tone(0.6 - 0.2 * (xs - 39), ("shutter_red", "pack_red"), 0.4))
    tools |= bow | handle | box(canvas, 42, 12, 55, 13)
    # trois clés plates, de la plus petite à la plus grande : la fourche en haut, l'œil en bas
    for wrench_x, length in ((8, 12), (13, 15), (18, 18)):
        shaft = box(canvas, wrench_x - 1, 20, wrench_x + 1, 18 + length)
        jaw = ellipse(canvas, wrench_x + 0.5, 19, 2.8, 2.6) & ~box(canvas, wrench_x, 15, wrench_x, 18) & ~ellipse(canvas, wrench_x + 0.5, 19.3, 0.9, 1.1)
        eye = ellipse(canvas, wrench_x + 0.5, 19 + length, 2.1, 2.1) & ~ellipse(canvas, wrench_x + 0.5, 19 + length, 0.9, 0.9)
        wrench = shaft | jaw | eye
        iron_work(canvas, wrench, 0.85 - 0.35 * (xs - wrench_x + 2) / 4, 955 + wrench_x, foot + 30, rust=0.05, bright=True)
        tools |= wrench
    # trois tournevis
    for index, handle_ramp in enumerate(("buttercup", "shutter_red", "boat_blue")):
        tools |= screwdriver(canvas, 24 + index * 5, 17, handle_ramp, 7 + index * 2, foot + 30)
    # trois ciseaux à bois : le manche de buis, la virole, la lame qui s'élargit
    for index, blade_half in enumerate((0, 1, 1.5)):
        chisel_x = 42 + index * 3.5
        wooden = ellipse(canvas, chisel_x, 21, 1.4, 4.4)
        canvas.paint(wooden, tone(0.75 - 0.35 * (xs + 0.5 - chisel_x + 1.4) / 2.8, ("straw", "oak"), 0.5), normal=bulge((xs - chisel_x) / 1.5, 0), height=standing(canvas, foot + 30))
        ferrule = box(canvas, round(chisel_x - 1.5), 25, round(chisel_x + 0.5), 26)
        canvas.paint(ferrule, tone(0.8 - 0.3 * (xs > chisel_x), "buttercup"))
        steel = (np.abs(xs + 0.5 - chisel_x) <= 0.6 + blade_half * (ys - 27) / 7) & (ys >= 27) & (ys <= 34)
        canvas.paint(steel, tone(0.85 - 0.3 * (xs + 0.5 > chisel_x) - 0.1 * (ys - 27) / 7, ("slate", "chalk_cool"), 0.5), normal=FACADE_NORMAL, height=standing(canvas, foot + 30))
        canvas.paint(steel & (ys == 34), RAMPS["chalk_cool"][6])
        tools |= wooden | ferrule | steel
    # la tenaille : les mors en haut, les branches gainées de rouge qui s'écartent
    jaws = ellipse(canvas, 55, 18.5, 2.8, 2.2) & ~ellipse(canvas, 55, 17.5, 1.3, 1)
    iron_work(canvas, jaws, 0.78 - 0.35 * (xs - 52) / 6, 958, foot + 30, rust=0.15, bright=True)
    tools |= jaws
    for spread in (-1, 1):
        arm, _ = rod(canvas, 55 + 0.5 * spread, 21, 55 + 2.2 * spread, 35, 0.9, ("shutter_red", "pack_red"), 0.62, foot + 30, 0.4)
        tools |= arm
    dot(canvas, 55, 21, RAMPS["chalk_cool"][4])
    for nail_x, nail_y in ((20, 6), (48, 5), (8, 16), (13, 16), (18, 16), (29, 15), (44, 15), (55, 15)):
        dot(canvas, nail_x, nail_y, RAMPS["slate"][5])
    for screw_x, screw_y in ((4, 5), (59, 5), (4, 38), (59, 38)):
        dot(canvas, screw_x, screw_y, RAMPS["buttercup"][3])
    outline(canvas, tools)
    ghosts = grow(tools, 2) & ~grow(tools, 1) & box(canvas, 4, 5, 59, 38)              # la silhouette peinte de chaque outil
    canvas.paint(ghosts, tone(0.86 + 0.06 * (noise_2d(canvas, 1, 1, 952) - 0.5), ("shutter_green", "chalk_warm"), 0.8))
    finish(canvas, foot + 2, warmth=0.05, coolness=0.06)
    outline(canvas, opaque(canvas))


def gear(canvas, cx, cy, radius, teeth, names, foot, seed, rust=0.3):
    """Une roue dentée vue de face : les dents, la jante, quatre jours entre les rayons, le moyeu percé."""
    distance = np.hypot(canvas.xs + 0.5 - cx, canvas.ys + 0.5 - cy)
    angle = np.arctan2(canvas.ys + 0.5 - cy, canvas.xs + 0.5 - cx)
    wheel = distance < radius + 1.6 * (np.cos(angle * teeth) > 0)
    window = (distance > radius * 0.42) & (distance < radius * 0.75) & (np.cos(angle * 4 + 0.4) < 0.3)
    hole = distance < max(radius * 0.18, 1)
    body = wheel & ~window & ~hole
    value = 0.66 - 0.25 * (canvas.xs - cx) / radius - 0.2 * (canvas.ys - cy) / radius - 0.15 * (np.abs(distance - radius * 0.8) < 0.7)
    if names == "iron":
        iron_work(canvas, body, value, seed, foot, normal=bulge((canvas.xs - cx) / radius * 0.5, (canvas.ys - cy) / radius * 0.5), rust=rust, bright=True)
    else:
        face(canvas, body, tone(value + 0.08 * (noise_2d(canvas, 1, 1, seed) - 0.5), names), foot)
    outline(canvas, body)
    return body


def scrap_heap(canvas):
    """Le tas de ferraille de l'atelier : une roue de vélo, une vieille pompe à bras verte, une tôle ondulée, des
    engrenages d'acier et de laiton, un tuyau de cuivre et un de zinc, un gros ressort, des plaques rouillées, sur
    un fond de boulons, d'écrous et de rouille."""
    foot, xs, ys = foot_of(canvas), canvas.xs, canvas.ys
    sheet_top = 12 - (xs - 24) * 4 / 20
    sheet = (xs >= 24) & (xs <= 44) & (ys >= sheet_top) & (ys <= 30)
    ripple = np.sin((xs + 0.3 * ys) * 2.1)
    iron_work(canvas, sheet, 0.52 + 0.22 * ripple - 0.1 * (xs - 24) / 20, 960, foot, normal=bulge(ripple * 0.6, 0), rust=0.75)
    canvas.paint(sheet & (ys < sheet_top + 1), tone(0.8 - 0.1 * ripple, ("slate", "chalk_cool"), 0.5))
    outline(canvas, sheet)
    # la roue de vélo : le pneu, la jante, les rayons, le moyeu
    distance = np.hypot(xs + 0.5 - 15, (ys + 0.5 - 17) * 1.05)
    angle = np.arctan2(ys + 0.5 - 17, xs + 0.5 - 15)
    tyre = (distance > 10.2) & (distance < 12.2)
    rim = (distance > 9.2) & (distance <= 10.2)
    spokes = (distance < 9.2) & (distance > 1.6) & (np.abs(np.sin(angle * 8)) * distance < 0.55)
    face(canvas, tyre, tone(0.55 - 0.3 * (xs - 3) / 24 - 0.2 * (ys - 5) / 24 + 0.15 * (distance > 11.5), "rubber"), foot, bulge((xs - 15) / 12, (ys - 17) / 12))
    iron_work(canvas, rim, 0.85 - 0.35 * (xs - 4) / 22 - 0.2 * (ys - 5) / 24, 961, foot, rust=0.3, bright=True)
    face(canvas, spokes, tone(0.78 - 0.3 * (xs - 6) / 18, ("slate", "chalk_cool"), 0.5), foot)
    hub = ellipse(canvas, 15, 17, 1.8, 1.8)
    face(canvas, hub, tone(0.8 - 0.4 * (xs > 15), ("slate", "chalk_cool"), 0.5), foot)
    outline(canvas, tyre | rim | hub | spokes)
    # la pompe à bras : le corps vert écaillé, le bec, le levier, la boule du chapeau
    pump = box(canvas, 45, 12, 51, 32)
    peeled = fbm(canvas, 3, 3, 962) > 0.56
    face(canvas, pump, tone(0.68 - 0.4 * (xs - 45) / 6 + 0.1 * (ys < 14), ("shutter_green", "boat_green"), 0.5), foot, bulge((xs - 48) / 3.5, 0))
    canvas.paint(pump & peeled, tone(0.5 - 0.3 * (xs - 45) / 6, ("sandstone_rust", "earth_red"), 0.5))
    canvas.paint(box(canvas, 44, 30, 52, 32), tone(0.62 - 0.35 * (xs - 44) / 8, ("shutter_green", "boat_green"), 0.3))
    spout, _ = rod(canvas, 45, 17, 39, 19.5, 1.4, ("shutter_green", "boat_green"), 0.55, foot)
    lever, _ = rod(canvas, 50, 11, 60, 19, 1.0, ("iron", "slate"), 0.62, foot, 0.8)
    cap = ellipse(canvas, 48, 10.5, 3.2, 2.2)
    face(canvas, cap, tone(0.75 - 0.4 * (xs > 48) - 0.1 * (ys > 10), ("shutter_green", "boat_green"), 0.5), foot, UP)
    dot(canvas, 47, 9, RAMPS["boat_green"][5])
    outline(canvas, pump | spout | lever | cap | box(canvas, 44, 30, 52, 32))
    # le tas : rouille, boulons et écrous
    heap = ellipse(canvas, 32, foot + 2, 31, 20) & (ys <= foot)
    lumps = noise_2d(canvas, 2, 2, 963)
    rust = fbm(canvas, 4, 4, 964)
    face(canvas, heap, tone(0.18 + 0.4 * lumps + 0.15 * (rust - 0.5) - 0.2 * (ys > foot - 4), ("iron", "earth_red", "sandstone_rust", "slate"), np.clip(rust * 1.3 - 0.1, 0, 1)), foot, bulge((xs - 32) / 31, (ys - foot) / 20 + 0.6))
    nuts = heap & (noise_2d(canvas, 1, 1, 965) > 0.84)
    canvas.paint(nuts, tone(0.75 + 0.15 * noise_2d(canvas, 1, 1, 966), ("slate", "chalk_cool"), 0.5))
    plate = (xs >= 3) & (xs <= 14) & (ys >= 28 + (xs - 3) * 0.3) & (ys <= 36 + (xs - 3) * 0.2)
    iron_work(canvas, plate, 0.6 - 0.2 * (xs - 3) / 11, 967, foot, normal=UP, rust=0.9)
    for hole_x, hole_y in ((6, 31), (11, 33)):
        dot(canvas, hole_x, hole_y, RAMPS["iron"][0])
    outline(canvas, plate)
    gear(canvas, 30, 31, 7.5, 10, "iron", foot, 968, rust=0.2)
    gear(canvas, 41.5, 36.5, 4, 8, ("buttercup", "trefoil"), foot, 969)
    # le tuyau de cuivre et son coude, le tuyau de zinc fileté
    copper, along = rod(canvas, 3, 41, 22, 38.5, 1.7, ("shell_orange", "starfish"), 0.55, foot, 0.4)
    canvas.paint(copper & (noise_2d(canvas, 2, 2, 970) > 0.68), tone(0.6, "verdigris"))
    elbow, _ = rod(canvas, 22, 38.5, 25, 34, 1.7, ("shell_orange", "starfish"), 0.6, foot, 0.4)
    outline(canvas, copper | elbow)
    zinc, along = rod(canvas, 35, 43, 61, 41, 1.6, ("chalk_cool", "sandstone_blue"), 0.55, foot, 0.5)
    canvas.paint(zinc & (along > 0.88) & (xs % 2 == 0), RAMPS["sandstone_blue"][1])
    outline(canvas, zinc)
    # le gros ressort couché : une boucle tous les deux points
    spring = np.zeros(heap.shape, bool)
    for turn in range(5):
        coil_x = 48.5 + turn * 3
        coil = ellipse(canvas, coil_x, 35.5, 1.6, 3.8) & ~ellipse(canvas, coil_x - 0.3, 35.5, 0.7, 2.7)
        face(canvas, coil, tone(0.85 - 0.35 * (ys > 35.5) - 0.25 * (xs > coil_x), ("slate", "chalk_cool"), 0.45), foot)
        spring |= coil
    outline(canvas, spring)
    close(canvas, foot)


PIECES = [
    Piece("forge", 2, 2.5, 0, 2.44, False, forge, lamp=(0.75, -0.95)),
    Piece("tool_bench", 3, 2, 0, 1.94, False, tool_bench),
    wall_hung("tool_wall", 2, 1.375, 0.8, tool_wall),
    Piece("scrap_heap", 2, 1.5, 0, 1.44, False, scrap_heap),
]
