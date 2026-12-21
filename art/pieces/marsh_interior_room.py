"""Les sols des intérieurs du marais (lot 6, D31) : le parquet de chêne en point de Hongrie, le damier de marbre,
les carreaux de ciment à fleurs, les larges planches de sapin peintes, les briques sur chant en épi, les tomettes
hexagonales ; chacun en quatre carreaux et son seuil. Les murs et leurs dessus : pieces/marsh_interior_room_2.py.

Un sol est un carreau d'une case qui se raccorde à lui-même et à ses variantes dans n'importe quel ordre. Le motif
(les lames, les briques, les carreaux) est périodique sur la case ; un élément qui passe d'une case à l'autre garde
un ton commun à toutes les variantes, un élément qui reste dans la case prend un ton à lui (comme `segments` dans
pieces/interior_room.py). Les taches suivent la même règle : le bruit `pinned_noise` a les nœuds du bord de son
réseau communs à toutes les variantes, ceux du milieu propres à chacune. Le raccord est donc parfait, et les quatre
variantes ne se ressemblent pas point pour point.
"""
import numpy as np
from kit.canvas import darken, noise_2d, outline, shift, to_ramp, to_ramps
from kit.charter import CELL, RAMPS
from kit.house_parts import UP, box
from pieces import Piece

VARIANTS = "abcd"


# ---------------------------------------------------------------- le bruit et les tons qui se raccordent


def smooth_lattice(fx, fy, lattice):
    """Le bruit lissé de valeur d'un réseau aux positions fx, fy (comptées en mailles) ; le réseau se replie sur ses
    bords : le bruit est périodique."""
    rows, cols = lattice.shape
    ix, iy = np.floor(fx).astype(int), np.floor(fy).astype(int)
    tx, ty = fx - ix, fy - iy
    tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
    x0, x1, y0, y1 = ix % cols, (ix + 1) % cols, iy % rows, (iy + 1) % rows
    top = lattice[y0, x0] + (lattice[y0, x1] - lattice[y0, x0]) * tx
    bottom = lattice[y1, x0] + (lattice[y1, x1] - lattice[y1, x0]) * tx
    return top + (bottom - top) * ty


def pinned_noise(canvas, scale_x, scale_y, seed, variant=None, pin_rows=True):
    """Bruit lissé périodique sur la toile, dont la colonne 0 du réseau (et la rangée 0 si `pin_rows`) est tirée de
    `seed` seul, et le reste de `seed` et de la variante : le bord est le même pour toutes les variantes (le raccord),
    le milieu change (la variété). Sans variante, tout le réseau est commun."""
    cols, rows = max(1, round(canvas.width_px / scale_x)), max(1, round(canvas.height_px / scale_y))
    common = np.random.default_rng(seed).random((rows, cols))
    lattice = common if variant is None else np.random.default_rng([seed, variant]).random((rows, cols))
    lattice[:, 0] = common[:, 0]
    if pin_rows:
        lattice[0] = common[0]
    return smooth_lattice(canvas.xs * cols / canvas.width_px, canvas.ys * rows / canvas.height_px, lattice)


def pinned_fbm(canvas, scale_x, scale_y, seed, variant=None, octaves=3, pin_rows=True):
    total, amplitude, norm = 0, 1.0, 0
    for octave in range(octaves):
        total = total + amplitude * pinned_noise(canvas, scale_x / 2 ** octave, scale_y / 2 ** octave, seed + octave, variant, pin_rows)
        norm += amplitude
        amplitude *= 0.5
    return total / norm


def diagonal_noise(canvas, scale_along, scale_across, seed, falling=True, offset=0):
    """Bruit lissé étiré le long d'une diagonale (vers le sud-est si `falling`, vers le sud-ouest sinon), périodique
    sur la case ; `offset` (en mailles) décale le fil d'une lame à l'autre."""
    rising, sinking = canvas.xs + canvas.ys, canvas.ys - canvas.xs
    along, across = (rising, sinking) if falling else (sinking, rising)
    lattice = np.random.default_rng(seed).random((round(CELL / scale_across), round(CELL / scale_along)))
    return smooth_lattice(along / scale_along, across / scale_across + offset, lattice)


def element_tones(ids, seed, variant, spread, rows_too=True):
    """Le ton de chaque élément numéroté par `ids` (entiers de 0 à n) : commun à toutes les variantes s'il touche un
    bord de la toile (il continue chez le voisin), propre à la variante sinon. Rend le ton par point et le masque des
    éléments qui restent dans la case."""
    count = int(ids.max()) + 1
    edges = [ids[:, 0], ids[:, -1]] + ([ids[0], ids[-1]] if rows_too else [])
    on_border = np.isin(np.arange(count), np.concatenate(edges))
    common = np.random.default_rng(seed).uniform(-spread, spread, count)
    own = np.random.default_rng([seed, variant]).uniform(-spread, spread, count)
    return np.where(on_border, common, own)[ids], ~on_border[ids]


def bevel(joint):
    """Les bords d'éléments que la lumière du nord-ouest accroche (sous un joint, ou à sa droite) et ceux qu'elle
    laisse dans l'ombre (au-dessus, ou à sa gauche), sur la case repliée."""
    lit = ~joint & (np.roll(joint, 1, 0) | np.roll(joint, 1, 1))
    shaded = ~joint & ~lit & (np.roll(joint, -1, 0) | np.roll(joint, -1, 1))
    return lit, shaded


def herringbone_cells(mesh_p, mesh_q, length):
    """Le point de Hongrie (bâtons rompus) compté en mailles : pour chaque point (mesh_p, mesh_q), si sa lame est couchée (le
    long de mesh_p) ou debout (le long de mesh_q), le coin de cette lame, la position le long de la lame (de 0 à `length`) et
    en travers (de 0 à 1). Le motif se répète de (1, 1) et de (2 × length, 0) mailles."""
    i, j = np.floor(mesh_p).astype(int), np.floor(mesh_q).astype(int)
    offset = (i - j) % (2 * length)
    lying = offset < length
    corner_p = np.where(lying, i - offset, i)
    corner_q = np.where(lying, j, j + offset - 2 * length + 1)
    along = np.where(lying, mesh_p - corner_p, mesh_q - corner_q)
    across = np.where(lying, mesh_q - j, mesh_p - i)
    return lying, corner_p, corner_q, along, across


# ---------------------------------------------------------------- les sols


def blob(canvas, x, y, radius_x, radius_y=None):
    """Une tache douce centrée en (x, y), nulle à `radius` points du centre : posée loin des bords, elle change d'une
    variante à l'autre sans toucher au raccord."""
    distance = np.hypot((canvas.xs - x) / radius_x, (canvas.ys - y) / (radius_y or radius_x))
    return np.clip(1 - distance, 0, 1) ** 1.5


def blobs(canvas, spots):
    """La somme de plusieurs taches (x, y, rayon x, rayon y, force)."""
    return sum((strength * blob(canvas, x, y, rx, ry) for x, y, rx, ry, strength in spots), np.zeros(canvas.xs.shape))


def herringbone_floor(variant):
    """Le parquet de chêne miel en point de Hongrie (bâtons rompus), posé en diagonale, ciré : chaque lame a son ton
    et son fil, celles qui vont d'un sens renvoient plus de jour que les autres, la cire luit par plaques."""
    def draw(canvas):
        unit, length = 8, 4                                            # une lame : 8 × 32 en diagonale (5,7 × 22,6 points)

        def lath(dx, dy):
            x, y = canvas.xs + dx, canvas.ys + dy
            return herringbone_cells((x + y + 1) / unit, (y - x) / unit, length)
        lying, corner_p, corner_q, along, across = lath(0, 0)
        joint = np.zeros(lying.shape, bool)
        for dx, dy in ((0.3, 0.3), (-0.3, -0.3), (0.3, -0.3), (-0.3, 0.3)):      # un point sur la limite de deux lames
            other = lath(dx, dy)
            joint |= (other[0] != lying) | (other[1] != corner_p) | (other[2] != corner_q)
        ids = lying * 64 + (4 * (corner_p - corner_q)) % 32 // 4 * 8 + (4 * (corner_p + corner_q)) % 32 // 4
        tone = element_tones(ids, 4100, variant, 0.075)[0]
        warmth = element_tones(ids, 4101, variant, 0.2)[0]
        offset = (ids * 5) % 11
        grain = np.where(lying, diagonal_noise(canvas, 8, 1, 4102, True, offset), diagonal_noise(canvas, 8, 1, 4102, False, offset))
        streak = np.where(lying, diagonal_noise(canvas, 16, 2, 4103, True, offset), diagonal_noise(canvas, 16, 2, 4103, False, offset))
        wax = blobs(canvas, [((10, 12, 9, 7, 1.0), (22, 21, 7, 8, 0.6)), ((19, 15, 11, 8, 1.0),), ((13, 20, 8, 9, 0.8), (23, 9, 6, 5, 0.5)), ((16, 16, 12, 10, 0.7),)][variant])
        up, left = np.roll(joint, 1, 0), np.roll(joint, 1, 1)
        lit = ~joint & up & left                                         # le bord d'une lame au sud-est d'un joint qui monte
        shaded = ~joint & np.roll(joint, -1, 0) & np.roll(joint, -1, 1)
        ends = (along < 0.13) | (along > length - 0.13)                  # le bois de bout boit la cire
        value = (0.55 + tone + 0.045 * np.where(lying, 1, -1) + 0.1 * (grain - 0.5) + 0.08 * (streak - 0.5) + 0.04 * (noise_2d(canvas, 1, 1, 4104 + variant) - 0.5)
                 + 0.05 * (pinned_noise(canvas, 8, 8, 4105, variant) - 0.5) + 0.07 * wax + 0.09 * lit - 0.07 * shaded - 0.04 * ends)
        hue = 0.45 + warmth + 0.25 * (streak - 0.5) + 0.12 * wax
        canvas.paint(np.ones(joint.shape, bool), to_ramps(value, [RAMPS["wood"], RAMPS["oak"], RAMPS["straw"]], hue, steps=6, substeps=6), normal=UP, height=1)
        gleam = ~joint & ~shaded & (wax > 0.35) & (grain > 0.66)                # les reflets de la cire, dans le fil
        canvas.paint(gleam, to_ramps(value + 0.06, [RAMPS["oak"], RAMPS["straw"]], 0.4 + 0.4 * wax, steps=4, substeps=6))
        if variant == 3:                                                 # un nœud du chêne, loin des bords
            knot = np.hypot(canvas.xs - 20, (canvas.ys - 11) * 1.4) < 1.1
            canvas.paint(knot & ~joint, to_ramps(value - 0.16, [RAMPS["wood"], RAMPS["oak"]], 0.4, steps=2, substeps=6))
        canvas.paint(joint, to_ramp(0.13 + 0.06 * grain, RAMPS["wood"]))
    return draw


def checker_floor(variant):
    """Le damier de marbre : le blanc d'ivoire veiné de gris, le noir de Belgique veiné de blanc, joints fins ; la
    cire luit sur le noir, les passages ont terni le blanc et éraflé le noir."""
    def draw(canvas):
        size = 16                                                        # un carreau : une demi-case, décalé d'un quart
        column, row = ((canvas.xs - 8) // size).astype(int), ((canvas.ys - 8) // size).astype(int)
        dark = (column + row) % 2 == 1
        inner_x, inner_y = (canvas.xs - 8) % size, (canvas.ys - 8) % size
        joint = (inner_x == 0) | (inner_y == 0)
        tone, inside = element_tones((column % 2) * 2 + row % 2, 4200, variant, 0.03)
        clouds = pinned_fbm(canvas, 8, 8, 4201, variant)
        swirl = pinned_fbm(canvas, 8, 8, 4202, variant)
        vein = np.abs(np.sin(2 * np.pi * (canvas.xs + 2 * canvas.ys) / 32 + 5 * swirl))
        fine_vein = np.abs(np.sin(2 * np.pi * (3 * canvas.xs - canvas.ys) / 32 + 7 * clouds))
        worn = blobs(canvas, [((12, 19, 9, 8, 1.0),), ((20, 12, 9, 9, 0.8), (9, 24, 6, 5, 0.6)), (), ((16, 16, 13, 11, 0.9),)][variant])
        grit = noise_2d(canvas, 1, 1, 4203 + variant) - 0.5
        lit, shaded = bevel(joint)
        white = (0.8 + tone + 0.07 * (clouds - 0.5) - 0.1 * (vein < 0.1) - 0.05 * (vein < 0.25) - 0.05 * (fine_vein < 0.08) + 0.035 * grit - 0.06 * worn + 0.05 * lit - 0.05 * shaded)
        black = (0.36 + tone + 0.1 * (clouds - 0.5) + 0.2 * (vein < 0.045) + 0.08 * (fine_vein < 0.05) + 0.035 * grit + 0.1 * worn + 0.07 * lit - 0.07 * shaded)
        canvas.paint(~dark, to_ramps(white, [RAMPS["chalk_warm"], RAMPS["linen"], RAMPS["chalk_cool"]], 0.2 + 0.5 * clouds + 0.3 * (vein < 0.1), steps=6, substeps=6),
                     normal=UP, height=1)
        canvas.paint(dark, to_ramps(black, [RAMPS["tar"], RAMPS["hair_black"], RAMPS["slate"]], 0.25 + 0.45 * clouds + 0.3 * worn, steps=6, substeps=6), normal=UP, height=1)
        sheen = dark & ~joint & (pinned_noise(canvas, 8, 8, 4204, variant) > 0.62) & (worn < 0.2)              # le reflet de la cire
        canvas.paint(sheen, to_ramps(black + 0.1, [RAMPS["hair_black"], RAMPS["glazed"]], 0.5, steps=4, substeps=6))
        scratch = dark & ~joint & (worn > 0.3) & (np.abs((canvas.xs * 2 + canvas.ys * 5) % 9 - 4) < 0.6) & (grit > 0.15)
        canvas.paint(scratch, to_ramp(0.5, RAMPS["hair_black"]))
        if variant == 2:                                                 # le carreau du milieu fêlé d'un cheveu
            crack = inside & ~joint & (np.abs(canvas.ys - 10 - 0.7 * (canvas.xs - 11) - np.sin(canvas.xs / 1.9)) < 0.5) & (canvas.xs < 21)
            canvas.paint(crack & (grit < 0.3), to_ramps(white - 0.1, [RAMPS["chalk_warm"], RAMPS["chalk_cool"]], 0.7, steps=2, substeps=6))
        canvas.paint(joint, to_ramps(0.52 + 0.06 * grit, [RAMPS["chalk_warm"], RAMPS["stone"]], 0.4 + 0.3 * dark, steps=2, substeps=6))
    return draw


def cement_tile_floor(variant):
    """Les carreaux de ciment à fleurs (Flandre, vers 1900) : quatre carreaux font une rosace, bleue au cœur rouge,
    aux feuilles ocre, dans son filet bleu ; aux coins, une fleurette ; la couleur mate, passée par l'usure."""
    def draw(canvas):
        centre_x, centre_y = canvas.xs - 15.5, canvas.ys - 15.5          # la rosace, au milieu de la case
        corner_x, corner_y = np.where(canvas.xs < 16, canvas.xs + 0.5, canvas.xs - 31.5), np.where(canvas.ys < 16, canvas.ys + 0.5, canvas.ys - 31.5)
        joint = (canvas.xs % 16 == 15) | (canvas.ys % 16 == 15)
        radius = np.hypot(centre_x, centre_y)
        big, small = np.maximum(np.abs(centre_x), np.abs(centre_y)), np.minimum(np.abs(centre_x), np.abs(centre_y))
        diagonal = (np.abs(centre_x) + np.abs(centre_y)) / np.sqrt(2)
        off_diagonal = np.abs(np.abs(centre_x) - np.abs(centre_y)) / np.sqrt(2)
        heart = radius < 2.6
        petal = ~heart & (big < 9.5) & (small < 3.3 * np.sin(np.pi * np.clip((big - 1) / 8.5, 0, 1)))
        vein = petal & (small < 0.6) & (big > 3)
        leaf = ~heart & ~petal & (diagonal > 2.5) & (diagonal < 8) & (off_diagonal < 1.6 * np.sin(np.pi * np.clip((diagonal - 2.2) / 5.8, 0, 1)))
        ring = np.abs(radius - 11.6) < 0.62
        corner_radius = np.hypot(corner_x, corner_y)
        floret = (corner_radius < 4.2) & ((np.abs(corner_x) < 1.2) | (np.abs(corner_y) < 1.2) | (corner_radius < 2))
        floret_heart = corner_radius < 1.3
        bud = (np.abs(np.abs(corner_x) - np.abs(corner_y)) < 1) & (corner_radius > 4.5) & (corner_radius < 6.5)
        worn = blobs(canvas, [((12, 18, 8, 7, 0.9),), ((20, 13, 9, 7, 0.7), (10, 22, 5, 5, 0.5)), ((16, 16, 11, 11, 0.5),), ((14, 15, 10, 8, 1.0),)][variant])
        mottle = pinned_fbm(canvas, 8, 8, 4301, variant)
        grit = noise_2d(canvas, 1, 1, 4302 + variant) - 0.5
        fade = 0.25 * worn
        ground = 0.8 + 0.05 * (mottle - 0.5) + 0.04 * grit + 0.03 * worn
        canvas.paint(np.ones(joint.shape, bool), to_ramps(ground, [RAMPS["chalk_warm"], RAMPS["linen"]], 0.35 + 0.45 * mottle, steps=6, substeps=6), normal=UP, height=1)
        colour = 0.52 + 0.07 * (mottle - 0.5) + 0.05 * grit + fade
        blue = [RAMPS["shutter_blue"], RAMPS["slate"], RAMPS["chalk_cool"]]
        canvas.paint(petal | ring | floret, to_ramps(colour + 0.04 * (radius < 6), blue, 0.25 + 0.4 * mottle + 0.6 * fade, steps=6, substeps=6))
        canvas.paint(vein, to_ramps(colour + 0.2, blue, 0.5 + fade, steps=4, substeps=6))
        canvas.paint(leaf | bud, to_ramps(colour + 0.1, [RAMPS["ochre"], RAMPS["wash_ochre"], RAMPS["chalk_warm"]], 0.3 + 0.3 * mottle + 0.8 * fade, steps=6, substeps=6))
        canvas.paint(heart | floret_heart, to_ramps(colour - 0.02 + 0.12 * (radius < 1), [RAMPS["shutter_red"], RAMPS["brick"], RAMPS["chalk_warm"]], 0.35 + 0.3 * mottle + 0.7 * fade,
                                                    steps=6, substeps=6))
        pit = ~joint & (noise_2d(canvas, 1, 1, 4303 + variant) > 0.975)       # les piqûres du ciment
        canvas.paint(pit, to_ramp(0.55, RAMPS["chalk_warm"]))
        if variant == 3:                                                 # un carreau fêlé en travers
            crack = (np.abs(canvas.ys - 9 + 0.45 * (canvas.xs - 20) + np.sin(canvas.xs / 1.6)) < 0.5) & (canvas.xs > 17) & (canvas.xs < 29)
            canvas.paint(crack & ~joint, to_ramp(0.5, RAMPS["chalk_warm"]))
        darken(canvas, joint, (0.86, 0.84, 0.9))                         # le joint serré : un fil plus sombre, de la couleur du dessous
    return draw


PINE_EDGES = np.array([0, 15, CELL])                                    # deux larges planches par case, inégales
PINE_JOISTS = (5, 21)                                                   # les solives sous le plancher : les clous


def pine_plank_floor(variant):
    """Les larges planches de sapin peintes en gris-bleu, posées du nord au sud : la peinture usée au milieu des
    planches laisse voir le sapin, les clous rouillés suivent les solives, les joints sont noircis."""
    def draw(canvas):
        column = np.searchsorted(PINE_EDGES, canvas.xs, side="right") - 1
        left, width = PINE_EDGES[column], np.diff(PINE_EDGES)[column]
        across = (canvas.xs - left) / (width - 2)
        seam = canvas.xs == left + width - 1
        cut_row = [((1, 21),), ((0, 5),), ((0, 21), (1, 5)), ()][variant]      # un bout de planche, sur une solive
        butt = np.zeros(seam.shape, bool)
        for index, joist in cut_row:
            butt |= (column == index) & (canvas.ys == joist)
        tone = np.array([0.03, -0.03])[column]
        grain = 0.6 * noise_2d(canvas, 1, 8, 4400) + 0.4 * noise_2d(canvas, 1, 2, 4401)
        brush = pinned_noise(canvas, 2, 8, 4402, variant)
        worn = blobs(canvas, [((7, 14, 4, 9, 1.0), (23, 22, 5, 7, 0.8)), ((22, 11, 5, 9, 1.0), (7, 23, 4, 6, 0.6)),
                              ((8, 18, 4, 11, 0.9), (24, 9, 5, 6, 0.7)), ((23, 17, 5, 12, 1.0), (7, 8, 3, 5, 0.5))][variant])
        streak = noise_2d(canvas, 1, 8, 4405 + variant)                  # la peinture reste dans le creux du fil
        worn = np.clip(1.5 * worn, 0, 1) * (0.35 + streak) * (1 - np.abs(2 * across - 1) ** 4)
        lit, shaded = (canvas.xs == left), (canvas.xs == left + width - 2)
        value = 0.6 + tone + 0.05 * (grain - 0.5) + 0.05 * (brush - 0.5) + 0.06 * lit - 0.06 * shaded + 0.03 * (noise_2d(canvas, 1, 1, 4403 + variant) - 0.5)
        hue = 0.3 + 0.35 * pinned_fbm(canvas, 8, 8, 4404, variant) + 0.2 * (brush - 0.5)
        canvas.paint(np.ones(seam.shape, bool), to_ramps(value + 0.1 * np.clip(worn, 0, 0.6), [RAMPS["chalk_cool"], RAMPS["sandstone_blue"], RAMPS["sandstone"]], hue, steps=6, substeps=6),
                     normal=UP, height=1)
        thin = ~seam & (worn > 0.32)                                     # la peinture amincie : le sapin transparaît
        canvas.paint(thin, to_ramps(value - 0.02 + 0.05 * worn, [RAMPS["sandstone_blue"], RAMPS["sandstone"], RAMPS["linen"]], np.clip(0.1 + 0.55 * worn, 0, 1), steps=6, substeps=6))
        bare = ~seam & (worn > 0.74)                                     # le sapin nu, dans le fil
        canvas.paint(bare, to_ramps(0.54 + 0.1 * (grain - 0.5) + 0.06 * (worn - 0.6), [RAMPS["chalk_cool"], RAMPS["linen"], RAMPS["chalk_warm"]], 0.3 + 0.5 * grain, steps=6, substeps=6))
        canvas.paint(butt & ~seam, to_ramp(0.14 + 0.08 * grain, RAMPS["slate"]))
        canvas.paint(seam, to_ramp(0.1 + 0.08 * grain, RAMPS["slate"]))
        for joist in PINE_JOISTS:                                        # deux clous par planche et par solive
            for index in range(2):
                cut = (index, joist) in cut_row
                for nail_y in ((joist - 2, joist + 2) if cut else (joist,)):
                    for nail_x in (PINE_EDGES[index] + 3, PINE_EDGES[index + 1] - 4):
                        canvas.paint(box(canvas, nail_x, nail_y, nail_x, nail_y), to_ramp(0.3, RAMPS["slate"]))
                        canvas.paint(box(canvas, nail_x, nail_y + 1, nail_x, nail_y + 1), to_ramps(value - 0.12, [RAMPS["chalk_cool"], RAMPS["ochre"]], 0.6, steps=2))
    return draw


def brick_floor(variant):
    """Les briques sur chant posées en épi (l'atelier, le fournil) : joints de mortier, briques de cuissons
    différentes, arêtes usées, la suie par nappes, la farine ou la cendre balayées."""
    def draw(canvas):
        width, length = 4, 4                                             # une brique : 4 × 16 points
        lying, corner_p, corner_q, along, across = herringbone_cells(canvas.xs / width, canvas.ys / width, length)
        along_px, across_px = np.floor(along * width + 1e-6).astype(int), np.floor(across * width + 1e-6).astype(int)
        mortar = (across_px == width - 1) | (along_px == length * width - 1)
        ids = lying * 64 + (corner_p % 8) * 8 + corner_q % 8
        tone, inside = element_tones(ids, 4500, variant, 0.08)
        fired = element_tones(ids, 4501, variant, 0.5)[0] + 0.5             # la cuisson de chaque brique : sa teinte
        soot = blobs(canvas, [((12, 12, 11, 10, 0.45),), (), ((17, 19, 13, 11, 0.5),), ()][variant])
        dust = blobs(canvas, [(), ((12, 13, 10, 9, 0.3),), (), ((14, 20, 11, 9, 0.25),)][variant])
        grain = noise_2d(canvas, 1, 1, 4503 + variant) - 0.5
        lit = (across_px == 0) | (along_px == 0)
        shaded = (across_px == width - 2) | (along_px == length * width - 2)
        value = 0.5 + tone + 0.06 * grain + 0.05 * (pinned_noise(canvas, 4, 4, 4504, variant) - 0.5) + 0.08 * lit - 0.07 * shaded - 0.2 * soot
        canvas.paint(~mortar, to_ramps(value, [RAMPS["brick_rose"], RAMPS["brick"], RAMPS["earth_red"], RAMPS["sandstone_rust"]], np.clip(fired + 0.5 * soot, 0, 1), steps=4, substeps=6),
                     normal=UP, height=1)
        canvas.paint(mortar, to_ramps(0.52 + 0.1 * grain - 0.25 * soot + 0.5 * dust, [RAMPS["chalk_warm"], RAMPS["stone"]], 0.3 + 0.6 * soot, steps=4, substeps=6))
        floury = ~mortar & (dust > 0.04)                                 # la farine balayée, pâlie aux arêtes
        canvas.paint(floury, to_ramps(value + 0.1 * dust + 0.06 * lit * dust * 4, [RAMPS["brick_rose"], RAMPS["brick"]], np.clip(0.6 - dust, 0, 1), steps=6, substeps=6))
        if variant == 2:                                                 # une brique fendue
            chosen = ids[16, 15]
            crack = (ids == chosen) & ~mortar & (np.abs(along_px - 8 - across_px) < 0.6)
            canvas.paint(crack, to_ramp(0.2, RAMPS["brick"]))
    return draw


def hex_tomette_floor(variant):
    """Les tomettes hexagonales rouges, cirées : chacune bombée, sa teinte de four, le reflet de la cire sur son
    bord du nord-ouest, et les joints de chaux clairs."""
    def draw(canvas):
        centres = np.array([(16 * i, 16 * j + (8 if i % 2 == 0 else 0)) for i in range(-1, 4) for j in range(-1, 4)], float)
        dx = canvas.xs[..., None] - centres[:, 0]
        dy = canvas.ys[..., None] - centres[:, 1]
        distance = dx * dx + dy * dy
        order = np.argsort(distance, axis=-1)
        first, second = order[..., 0], order[..., 1]
        nearest = np.take_along_axis(distance, order[..., :2], -1)
        to_bisector = (nearest[..., 1] - nearest[..., 0]) / (2 * np.linalg.norm(centres[first] - centres[second], axis=-1))
        joint = to_bisector < 0.55
        centre = centres[first]
        ids = ((centre[..., 0] % 32) // 16 * 4 + (centre[..., 1] % 32) // 8).astype(int)
        tone, inside = element_tones(ids, 4600, variant, 0.07)
        hue = element_tones(ids, 4601, variant, 0.35)[0] + 0.55
        local_x, local_y = canvas.xs - centre[..., 0], canvas.ys - centre[..., 1]
        dome = 0.08 * (1 - np.clip(np.hypot(local_x / 10, local_y / 8), 0, 1)) - 0.05 * (local_x + local_y) / 14
        lit, shaded = bevel(joint)
        mottle = pinned_fbm(canvas, 8, 8, 4602, variant)
        wax = blobs(canvas, [((12, 13, 8, 7, 0.8),), ((21, 20, 8, 8, 0.7),), ((16, 15, 11, 9, 0.5),), ((10, 20, 7, 7, 0.7), (23, 10, 5, 5, 0.5))][variant])
        value = 0.42 + tone + dome + 0.08 * (mottle - 0.5) + 0.05 * (noise_2d(canvas, 1, 1, 4603 + variant) - 0.5) + 0.07 * lit - 0.08 * shaded + 0.06 * wax
        canvas.paint(~joint, to_ramps(value, [RAMPS["roof_tile"], RAMPS["brick"], RAMPS["earth_red"]], np.clip(hue + 0.3 * (mottle - 0.5), 0, 1), steps=6, substeps=6),
                     normal=UP, height=1)
        rim = ~joint & (to_bisector < 2.2) & (local_x + 0.6 * local_y < -4) & (pinned_noise(canvas, 4, 4, 4604, variant) > 0.35)   # la cire au bord éclairé
        canvas.paint(rim, to_ramps(value + 0.1 + 0.1 * wax, [RAMPS["roof_tile"], RAMPS["shell_orange"]], 0.3 + 0.5 * wax, steps=4, substeps=6))
        if variant == 2:                                                 # une tomette écornée
            chip = inside & ~joint & (to_bisector < 1.6) & (np.hypot(local_x - 7, local_y - 3) < 2.5)
            canvas.paint(chip, to_ramp(0.58, RAMPS["earth_red"]))
        canvas.paint(joint, to_ramps(0.56 + 0.06 * (noise_2d(canvas, 1, 1, 4605) - 0.5), [RAMPS["chalk_warm"], RAMPS["linen"]], 0.4, steps=4, substeps=6),
                     normal=UP, height=1)
    return draw


# ---------------------------------------------------------------- les seuils


def threshold_mat(floor, weave):
    """Le seuil : un tapis posé sur le sol, dans la case de la porte ; ses bords restent du sol, qui se raccorde."""
    def draw(canvas):
        floor(canvas)
        mat = weave(canvas)
        darken(canvas, (shift(mat, 2, 1) | shift(mat, 1, 2)) & ~mat)          # son ombre, au sud-est
        outline(canvas, mat)
    return draw


def coir_mat(border_ramp):
    """Un paillasson de coco, bordé d'une couleur."""
    def weave(canvas):
        mat = box(canvas, 3, 7, 28, 26)
        braid = 0.1 * (((canvas.xs // 2 + canvas.ys // 2) % 2) - 0.5) + 0.1 * (noise_2d(canvas, 1, 1, 4700) - 0.5)
        canvas.paint(mat, to_ramps(0.62 + braid - 0.12 * (canvas.ys > 23) + 0.06 * (canvas.ys < 10), [RAMPS["straw"], RAMPS["oak"]], 0.2 + 0.5 * noise_2d(canvas, 3, 3, 4701),
                                   steps=6, substeps=6), normal=UP, height=2)
        canvas.paint(mat & ~box(canvas, 5, 9, 26, 24), to_ramp(0.42 + 0.15 * (canvas.ys < 11) + 0.08 * braid, RAMPS[border_ramp]))
        return mat
    return weave


def rag_rug(ramps):
    """Un tapis de lirette tissé de chiffons, à rayures, frangé aux deux bouts."""
    def weave(canvas):
        mat = box(canvas, 2, 8, 29, 25)
        stripe = np.array([0, 0, 1, 2, 2, 2, 1, 3, 4, 5, 5, 4, 1, 0, 0, 2, 2, 1, 3, 3, 4, 5, 1, 0, 0, 2, 1, 1, 3, 4, 5, 5])[canvas.xs.astype(int)]
        knot = 0.1 * ((canvas.xs + canvas.ys) % 2) + 0.12 * (noise_2d(canvas, 1, 1, 4710) - 0.5)
        canvas.paint(mat, to_ramps(0.5 + knot - 0.12 * (canvas.ys > 22) + 0.08 * (canvas.ys < 11), [RAMPS[name] for name in ramps], stripe / (len(ramps) - 1), steps=1, substeps=6),
                     normal=UP, height=2)
        fringe = (box(canvas, 3, 6, 28, 7) | box(canvas, 3, 26, 28, 27)) & (canvas.xs % 2 == 1)
        canvas.paint(fringe, to_ramp(0.75, RAMPS["linen"]), normal=UP, height=1)
        return mat | fringe
    return weave


def braided_rug(canvas):
    """Un tapis ovale de chiffons tressés, en anneaux."""
    distance = np.hypot((canvas.xs + 0.5 - 16) / 13.5, (canvas.ys + 0.5 - 16.5) / 9.5)
    mat = distance < 1
    ring = np.clip((distance * 7).astype(int), 0, 6)
    ramps = [RAMPS[name] for name in ("felt", "work_brown", "pack_red", "moss_wool")]
    braid = 0.12 * (np.sin(np.arctan2(canvas.ys - 16, canvas.xs - 16) * 26 + 9 * distance * 7) > 0)          # la tresse, en chevrons
    light = 0.12 * (1 - distance) - 0.1 * (canvas.ys - 16) / 10
    canvas.paint(mat, to_ramps(0.52 + braid + light + 0.08 * (noise_2d(canvas, 1, 1, 4720) - 0.5), ramps, np.array([0, 1, 0, 2, 1, 3, 1])[ring] / 3, steps=2, substeps=6),
                 normal=UP, height=2)
    return mat


def sack_mat(canvas):
    """Une toile de jute pliée en deux, cousue au bord : le seuil de l'atelier."""
    mat = box(canvas, 4, 8, 27, 26) & ~(box(canvas, 27, 8, 27, 9))
    weave = 0.08 * ((canvas.xs + canvas.ys) % 2) + 0.12 * (noise_2d(canvas, 1, 1, 4730) - 0.5)
    fold = 0.1 * (canvas.ys < 11) - 0.08 * (canvas.ys == 11)
    canvas.paint(mat, to_ramps(0.56 + weave + fold - 0.1 * (canvas.ys > 23), [RAMPS["sand"], RAMPS["straw"], RAMPS["earth"]], 0.3 + 0.5 * noise_2d(canvas, 4, 4, 4731),
                               steps=4, substeps=6), normal=UP, height=2)
    stitch = mat & ((canvas.xs == 6) | (canvas.xs == 25) | (canvas.ys == 24)) & ((canvas.xs + canvas.ys) % 3 == 0)
    canvas.paint(stitch, to_ramp(0.3, RAMPS["earth"]))
    return mat


def wool_mat(canvas):
    """Un tapis de laine rouge à bordure ocre et motif de losanges : le seuil des belles pièces."""
    mat = box(canvas, 3, 8, 28, 25)
    frame = mat & ~box(canvas, 5, 10, 26, 23)
    lozenge = (np.abs(canvas.xs - 15.5) / 9 + np.abs(canvas.ys - 16.5) / 5) < 1
    tuft = 0.08 * ((canvas.xs + 2 * canvas.ys) % 3 == 0) + 0.1 * (noise_2d(canvas, 1, 1, 4740) - 0.5)
    shade = 0.08 * (canvas.ys < 11) - 0.1 * (canvas.ys > 22)
    canvas.paint(mat, to_ramp(0.42 + tuft + shade, RAMPS["shutter_red"]), normal=UP, height=2)
    canvas.paint(frame, to_ramp(0.55 + tuft + shade, RAMPS["wash_ochre"]))
    canvas.paint(mat & ~frame & lozenge & ~(np.abs(canvas.xs - 15.5) / 9 + np.abs(canvas.ys - 16.5) / 5 < 0.6), to_ramp(0.45 + tuft + shade, RAMPS["navy_wool"]))
    canvas.paint(box(canvas, 15, 16, 16, 17), to_ramp(0.7, RAMPS["wash_ochre"]))
    return mat


FLOORS = {
    "herringbone_floor": (herringbone_floor, wool_mat),
    "checker_floor": (checker_floor, coir_mat("shutter_blue")),
    "cement_tile_floor": (cement_tile_floor, coir_mat("shutter_red")),
    "pine_plank_floor": (pine_plank_floor, braided_rug),
    "brick_floor": (brick_floor, sack_mat),
    "hex_tomette_floor": (hex_tomette_floor, rag_rug(("navy_wool", "felt", "linen", "pack_red", "work_brown", "moss_wool"))),
}

PIECES = (
    [Piece(f"{name}_{VARIANTS[variant]}", 1, 1, 0, 0, True, paint(variant)) for name, (paint, _) in FLOORS.items() for variant in range(4)]
    + [Piece(f"{name}_mat", 1, 1, 0, 0, True, threshold_mat(paint(0), weave)) for name, (paint, weave) in FLOORS.items()]
)
