"""Les pavages de la ville du marais (lot 2 ; cahier, « Les nouveaux jeux de tuiles » : « le pavage de la ville »).
Sols à parité (D20), posés l'un sur l'autre dans cet ordre (levels/marsh/tileset.js) :

- les cours : de gros pavés irréguliers, des joints larges où pousse la mousse ; leur bord s'effrite en terre où
  l'herbe mord (c'est le pavage le plus bas : il borde la terre) ;
- les rues : des pavés de grès gris-beige à reflets bleutés ou rouille, en rangs ; leur bord est une file de pavés
  entiers sur un joint sombre ;
- la place : des pavés en éventail (des arcs de petits pavés), bordés d'une bande de briques.

Chaque pavé est bombé (éclairé au nord-ouest), a son ton et sa pierre ; ses joints sont sombres, avec du sable et de
la mousse. Les détails des pleins changent un pavé au cœur du carreau : usé, plus clair, arraché, une touffe.
"""
import numpy as np
from kit.canvas import Canvas, fbm, grow, noise_2d, shade, shift, to_ramp, to_ramps
from kit.charter import CELL, RAMPS
from kit.terrain import EDGE, FULL, PARITY_FRAME, corner_weight, edge_direction, interior_points, stamp, terrain_pieces
from pieces import Piece
from pieces.marsh_meadows import grass_clump
from pieces.marsh_mud import puddle

ROUGHNESS = 0.12
STONE_INSIDE = 0.62                   # un pavé est posé si son poids dépasse ce seuil partout : entier, ou absent
SANDSTONE = [RAMPS["sandstone_blue"], RAMPS["sandstone"], RAMPS["sandstone_rust"]]
YARD_STONE = [RAMPS["cobble"], RAMPS["stone"], RAMPS["sandstone"]]
WORN_CHOICES = 3                       # au moins autant de pavés au cœur du carreau pour en user deux au hasard


def row_layout(canvas, row=8, widths=((8, 9, 7, 8), (9, 7, 8, 8), (7, 8, 8, 9), (8, 8, 9, 7)), shifts=(0, 4, 2, 6)):
    """Des rangs de pavés décalés (les rues) : le numéro de pavé de chaque point, sa position dans le pavé (de -1 à
    1) et les joints."""
    rows = len(widths)
    row_index = (canvas.ys // row).astype(int) % rows
    local_y = canvas.ys % row
    stone_id = np.zeros(canvas.xs.shape, int)
    stone_u = np.zeros(canvas.xs.shape)
    joint = local_y >= row - 1
    for index, stone_widths in enumerate(widths):
        starts = np.cumsum((0,) + stone_widths[:-1])
        shifted = (canvas.xs - shifts[index]) % CELL
        for number, (start, width) in enumerate(zip(starts, stone_widths)):
            here = (row_index == index) & (shifted >= start) & (shifted < start + width)
            stone_id[here] = index * 8 + number
            stone_u[here] = ((shifted - start + 0.5) / (width - 1) * 2 - 1)[here]
            joint |= here & (shifted - start >= width - 1)
    stone_v = (local_y + 0.5) / (row - 1) * 2 - 1
    return stone_id, stone_u, stone_v, joint


def fan_layout(canvas, radius=16, ring=3.8):
    """Des pavés en éventail : des arcs d'écailles de 32 points de large, posés en quinconce, chacun fait d'anneaux
    de petits pavés (la place)."""
    stone_id = np.zeros(canvas.xs.shape, int)
    stone_u, stone_v = np.zeros(canvas.xs.shape), np.zeros(canvas.xs.shape)
    joint = np.zeros(canvas.xs.shape, bool)
    x, y = canvas.xs + 0.5, canvas.ys + 0.5
    base_row = np.floor(y / radius).astype(int)
    assigned = np.zeros(canvas.xs.shape, bool)
    for extra in (2, 1, 0):                                           # l'écaille la plus basse recouvre les autres
        row = base_row + extra
        centre_y = row * radius
        offset = (row % 2) * radius
        centre_x = np.round((x - offset) / (2 * radius)) * 2 * radius + offset
        dx, dy = x - centre_x, y - centre_y
        distance = np.hypot(dx, dy)
        take = ~assigned & (distance <= radius)
        ring_index = np.minimum((distance / ring).astype(int), int(radius / ring))
        angle = np.arctan2(-dy, dx) % (2 * np.pi)                     # de 0 (droite) à 2 pi, dans le sens du ciel
        per_ring = np.maximum(1, np.round(2 * np.pi * (ring_index + 0.5) * ring / 4.6)).astype(int)
        slot = np.minimum((angle / (2 * np.pi) * per_ring).astype(int), per_ring - 1)
        cell_column = (np.round((centre_x - offset) / (2 * radius)).astype(int) % max(1, CELL // (2 * radius)))
        number = ((row % 4) * 4 + cell_column) * 128 + ring_index * 24 + slot
        radial = (distance - ring_index * ring) / ring * 2 - 1
        along = (angle / (2 * np.pi) * per_ring - slot) * 2 - 1
        stone_id[take], stone_u[take], stone_v[take] = number[take], along[take], radial[take]
        joint |= take & (((distance % ring) > ring - 1)
                         | (((angle / (2 * np.pi) * per_ring) % 1) * 2 * np.pi * (ring_index + 0.5) * ring / per_ring > 3.8))
        assigned |= take
    return stone_id, stone_u, stone_v, joint


def voronoi_layout(canvas, count=8, seed=607, joint_width=0.8):
    """De gros pavés irréguliers (les cours) : un pavé par germe, repliés sur le carreau (il se raccorde à lui-même)."""
    rng = np.random.default_rng(seed)
    side = int(np.ceil(np.sqrt(count)))
    seeds = [((slot % side + rng.uniform(0.2, 0.8)) * CELL / side, (slot // side + rng.uniform(0.2, 0.8)) * CELL / side)
             for slot in range(side * side)][:count]
    distances = []
    for seed_x, seed_y in seeds:
        dx = (canvas.xs + 0.5 - seed_x + CELL / 2) % CELL - CELL / 2
        dy = (canvas.ys + 0.5 - seed_y + CELL / 2) % CELL - CELL / 2
        distances.append(np.stack([np.hypot(dx * 0.9, dy * 1.1), dx, dy]))
    stack = np.stack(distances)                                       # germe, (distance, dx, dy), y, x
    order = np.argsort(stack[:, 0], axis=0)
    nearest, second = order[0], order[1]
    rows, cols = np.indices(nearest.shape)
    near_distance, far_distance = stack[nearest, 0, rows, cols], stack[second, 0, rows, cols]
    joint = (far_distance - near_distance) < joint_width
    scale = (far_distance + near_distance) / 2 + 0.01
    stone_u, stone_v = stack[nearest, 1, rows, cols] / scale, stack[nearest, 2, rows, cols] / scale
    return nearest, stone_u, stone_v, joint


def paint_stones(canvas, layout, where, ramps, seed, joint_ramp, moss=0.62, bulge=1.4, tone_seed=None, relief=0.6, tilt=0.25,
                 grain=0.05):
    """Peint pavés et joints là où `where` est vrai : chaque pavé un coussin éclairé au nord-ouest, son ton, sa pierre ;
    les joints sombres, du sable et de la mousse. `tone_seed` ne change que les tons (les deux matières d'un pavage
    gardent les mêmes joints). `relief` : l'écart de lumière du coussin ; `tilt` : sa pente d'un bord à l'autre. Un
    gros pavé très éclairé d'un côté, au même endroit dans chaque case, dessine la grille."""
    stone_id, stone_u, stone_v, joint = layout
    rng = np.random.default_rng(seed if tone_seed is None else tone_seed)
    # Le grès gris-beige ; un pavé sur six tire vers le bleu, un sur six vers la rouille (les reflets du cahier).
    tones = rng.uniform(-0.07, 0.07, 4096)
    stones = np.choose(rng.choice(3, 4096, p=[1 / 6, 2 / 3, 1 / 6]), [rng.uniform(0, 0.3, 4096), rng.uniform(0.4, 0.6, 4096),
                                                                         rng.uniform(0.62, 0.8, 4096)])
    bump = np.sqrt(np.clip(1 - np.abs(stone_u) ** 2.2 - np.abs(stone_v) ** 2.2, 0, 1))
    nx, ny = stone_u * bulge * (1 - bump) + stone_u * tilt, stone_v * bulge * (1 - bump) + stone_v * tilt
    normal = np.stack([nx, ny, np.ones_like(nx)], -1) / np.sqrt(nx * nx + ny * ny + 1)[..., None]
    tone = tones[stone_id % 4096]
    value = 0.52 - relief / 2 + relief * shade(nx, ny, np.ones_like(nx)) + tone + 0.06 * (fbm(canvas, 6, 6, seed + 1) - 0.5)
    value += grain * (noise_2d(canvas, 1, 1, seed + 2) - 0.5)       # le grain de la pierre, point par point
    hue = stones[stone_id % 4096]
    canvas.paint(~joint & where, to_ramps(value, ramps, hue, steps=4, substeps=6), normal=normal, height=1 + 2 * bump)
    canvas.paint(joint & where, joint_ramp[1], normal=(0.0, 0.0, 1.0), height=0)
    sand = joint & (noise_2d(canvas, 3, 3, seed + 3) > 0.62)
    canvas.paint(sand & where, joint_ramp[3])
    green = joint & (fbm(canvas, 8, 8, seed + 4) > moss)
    canvas.paint(green & where, RAMPS["fen"][3])
    canvas.paint(green & where & (noise_2d(canvas, 2, 2, seed + 5) > 0.6), RAMPS["fen"][5])
    return value


def stone_pieces(stone_id):
    """Les morceaux de pavés d'un carreau : un pavé coupé par un bord du carreau (il touche les deux bords opposés,
    puisque le tracé se replie) est en deux morceaux, chacun la suite d'un pavé du carreau voisin. Rend le numéro de
    morceau de chaque point."""
    count = stone_id.max() + 1
    touches = lambda line: np.isin(np.arange(count), np.unique(line))
    split_x = touches(stone_id[:, 0]) & touches(stone_id[:, -1])
    split_y = touches(stone_id[0, :]) & touches(stone_id[-1, :])
    ys, xs = np.indices(stone_id.shape)
    return stone_id * 4 + (split_x[stone_id] & (xs >= CELL // 2)) + 2 * (split_y[stone_id] & (ys >= CELL // 2))


def edge_weights(canvas, mask, roughness, seed):
    """Le poids des coins dans le carreau, et le long de chacun de ses quatre bords (le même que voit le voisin)."""
    inside, left, right = corner_weight(canvas, mask, roughness, seed=seed)
    tile_x = (canvas.xs + 0.5) / CELL
    top_left, top_right, bottom_left, bottom_right = (1.0 if mask & bit else 0.0 for bit in (1, 2, 4, 8))
    noise = (noise_2d(canvas, 8, 8, seed) - 0.5) * 2 * roughness
    top = top_left * (1 - tile_x) + top_right * tile_x + noise[:1, :]
    bottom = bottom_left * (1 - tile_x) + bottom_right * tile_x + noise[:1, :]
    return inside, left, right, top, bottom


def piece_edges(piece):
    """Pour chaque morceau : touche-t-il le bord gauche, droit, haut, bas du carreau ?"""
    count = piece.max() + 1
    touches = lambda line: np.isin(np.arange(count), np.unique(line))
    return touches(piece[:, 0]), touches(piece[:, -1]), touches(piece[0, :]), touches(piece[-1, :])


def laid(canvas, layout, mask, roughness=ROUGHNESS, seed=41):
    """Les points des pavés entiers, chaque morceau jugé sur ce que ses voisins voient pareil (le pavé est entier ou
    absent, des deux côtés d'un bord) :
    - un morceau qui ne franchit aucun bord : le poids des coins dépasse STONE_INSIDE sur tout le morceau ;
    - un morceau qui franchit un bord (le même pavé est des deux côtés de la jointure) : le poids de ce bord, aux
      seules rangées (ou colonnes) où il le franchit — le voisin juge l'autre morceau sur les mêmes points ;
    - un morceau qui franchit deux bords (un pavé sur quatre carreaux) : le coin qu'ils partagent, posé ou non."""
    inside, left, right, top, bottom = edge_weights(canvas, mask, roughness, seed)
    stone_id = layout[0]
    piece = stone_pieces(stone_id)
    count = int(piece.max()) + 1
    crossing_rows = stone_id[:, 0] == stone_id[:, -1]
    crossing_columns = stone_id[0, :] == stone_id[-1, :]

    def border_judge(pieces_on_border, weights, crossing):
        """Le poids le plus bas du bord, par morceau qui le franchit (inf pour les autres)."""
        judge = np.full(count, np.inf)
        np.minimum.at(judge, pieces_on_border[crossing], weights[crossing])
        return judge

    west = border_judge(piece[:, 0], left[:, 0], crossing_rows)
    east = border_judge(piece[:, -1], right[:, 0], crossing_rows)
    north = border_judge(piece[0, :], top[0], crossing_columns)
    south = border_judge(piece[-1, :], bottom[0], crossing_columns)
    lowest = np.full(count, np.inf)
    np.minimum.at(lowest, piece.ravel(), inside.ravel())
    crosses_x, crosses_y = np.isfinite(west) | np.isfinite(east), np.isfinite(north) | np.isfinite(south)
    verdict = np.where(crosses_x, np.minimum(west, east), np.where(crosses_y, np.minimum(north, south), lowest))
    corner = lambda bit: 1.0 if mask & bit else 0.0
    for horizontal, vertical, bit in ((west, north, 1), (east, north, 2), (west, south, 4), (east, south, 8)):
        verdict = np.where(np.isfinite(horizontal) & np.isfinite(vertical), corner(bit), verdict)
    return (verdict[piece] > STONE_INSIDE) & (inside > EDGE), inside


def stone_composite(layout_of):
    """Le mélange des deux matières d'un pavage, pavé par pavé (kit/terrain.py, terrain_pieces) : un morceau qui touche
    un bord prend la matière du coin de ce bord le plus proche de lui (le voisin décide pareil) ; un morceau du cœur,
    celle que donne le poids des coins à son centre, avec un bruit."""
    def composite(canvas, mask, labels, draw_tile):
        draw_tile(canvas, mask, 0)
        if not labels:
            return
        other = Canvas(1, 1)
        draw_tile(other, mask, 1)
        piece = stone_pieces(layout_of(canvas)[0])
        count = piece.max() + 1
        on_left, on_right, on_top, on_bottom = piece_edges(piece)
        weights = np.bincount(piece.ravel(), minlength=count) + 1e-9
        centre_x = np.bincount(piece.ravel(), canvas.xs.ravel() + 0.5, count) / weights / CELL
        centre_y = np.bincount(piece.ravel(), canvas.ys.ravel() + 0.5, count) / weights / CELL
        bit = lambda corner: 1.0 if labels & corner else 0.0
        top_left, top_right, bottom_left, bottom_right = bit(1), bit(2), bit(4), bit(8)
        jitter = np.random.default_rng(697).uniform(-0.3, 0.3, count)
        material = (top_left * (1 - centre_x) * (1 - centre_y) + top_right * centre_x * (1 - centre_y)
                    + bottom_left * (1 - centre_x) * centre_y + bottom_right * centre_x * centre_y + jitter) > 0.5
        nearest_top = centre_y < 0.5
        nearest_left = centre_x < 0.5
        material = np.where(on_left, np.where(on_top | (nearest_top & ~on_bottom), top_left, bottom_left) > 0, material)
        material = np.where(on_right, np.where(on_top | (nearest_top & ~on_bottom), top_right, bottom_right) > 0, material)
        material = np.where(on_top & ~on_left & ~on_right, np.where(nearest_left, top_left, top_right) > 0, material)
        material = np.where(on_bottom & ~on_left & ~on_right, np.where(nearest_left, bottom_left, bottom_right) > 0, material)
        chosen = material[piece]
        for layer, source in ((canvas.rgba, other.rgba), (canvas.normal, other.normal), (canvas.height, other.height),
                              (canvas.relief, other.relief)):
            layer[chosen] = source[chosen]
    return composite


def border_earth(canvas, area, stones, inside, mask):
    """Le bord d'un pavage bas : la terre entre les derniers pavés, l'herbe qui mord."""
    earth = area & ~stones
    canvas.paint(earth, to_ramp(0.3 + 0.35 * fbm(canvas, 6, 6, 621), RAMPS["fen_earth"]), normal=(0.0, 0.0, 1.0), height=0)
    if mask != FULL:
        fringe = earth & (inside < EDGE + 0.1 + 0.08 * (noise_2d(canvas, 4, 4, 622) - 0.5))
        tufts = fringe & (noise_2d(canvas, 3, 3, 623) > 0.4)
        canvas.paint(tufts, to_ramp(0.3 + 0.5 * noise_2d(canvas, 2, 2, 624), RAMPS["fen"]), normal=(0.0, 0.0, 1.0), height=1)


# ---------------------------------------------------------------- les cours, les rues, la place
YARD_WEIGHTS = 608                     # la graine des poids de coins de la cour, et de son humeur, les dalles


def draw_yard(canvas, mask, material):
    layout = voronoi_layout(canvas)
    stones, inside = laid(canvas, layout, mask, seed=YARD_WEIGHTS)
    area = inside > EDGE
    border_earth(canvas, area, stones, inside, mask)
    # Des coussins doux, des joints de terre claire, peu de mousse : le tracé des joints est le même dans chaque case,
    # un joint sombre ou un pavé très éclairé d'un côté y dessinerait la grille (test_marsh_grounds_hide_the_grid). La
    # graine 622 de la matière 1 lui donne des pierres des trois sortes (avec 612, toutes beiges : 39 couleurs).
    paint_stones(canvas, layout, stones, YARD_STONE, 610, RAMPS["fen_earth"][2:], moss=0.8, bulge=1.1, tone_seed=611 + 11 * material,
                 relief=0.25, tilt=0.0, grain=0.14)


WEEDY_MOSS = 0.52                      # le seuil du bruit au-dessus duquel un joint verdit (la cour : 0.8)
WEEDY_LIGHT_MOSS = 0.61                # le second rang (tâche 41, D29) : la moitié de la mousse du premier (mesuré 0,5),
                                       # aux mêmes joints — le même bruit, un seuil plus haut


def draw_weedy_yard(canvas, mask, material, threshold=WEEDY_MOSS):
    """L'herbe dans les joints près des murs (tâche 36) : une humeur de la cour (D20, D23 : un seul pavé), ses pierres
    aux mêmes places et de mêmes tons (mêmes graines), sans son bord de terre (la cour est posée dessous) ; une mousse
    grise dans ses joints, d'un tracé propre à chaque matière. Un vert vif ou des brins épais, au même endroit de chaque
    case, y dessinaient la grille (mesuré : 14 à 19 pour un plafond de 12) ; les touffes sont semées (levels/marsh/tileset.js)."""
    layout = voronoi_layout(canvas)
    stones, _ = laid(canvas, layout, mask, seed=YARD_WEIGHTS)
    paint_stones(canvas, layout, stones, YARD_STONE, 610, RAMPS["fen_earth"][2:], moss=0.8, bulge=1.1, tone_seed=611 + 11 * material,
                 relief=0.25, tilt=0.0, grain=0.14)
    moss = layout[3] & stones & (fbm(canvas, 6, 6, 652 + 7 * material) > threshold)
    canvas.paint(moss, RAMPS["moss_wool"][4])
    canvas.paint(moss & (noise_2d(canvas, 2, 2, 653 + material) > 0.55), RAMPS["moss_wool"][5])
    canvas.paint(moss & (noise_2d(canvas, 2, 2, 654 + material) > 0.7), RAMPS["moss_wool"][3])


def joint_grass(seed):
    """Une touffe d'herbe sortie d'un joint (le semis du pavé herbu) : quelques brins en V, le pied dans l'ombre."""
    def draw(canvas):
        rng = np.random.default_rng(seed)
        where = np.ones((canvas.height_px, canvas.width_px), bool)
        grass_clump(canvas, 6, 10, where, rng, size=3)
        grass_clump(canvas, 9, 11, where, rng, size=5)
    return draw


def draw_street(canvas, mask, material):
    layout = row_layout(canvas)
    stones, inside = laid(canvas, layout, mask, seed=631)
    area = inside > EDGE
    canvas.paint(area & ~stones, RAMPS["sandstone"][1], normal=(0.0, 0.0, 1.0), height=0)   # le joint du bord
    paint_stones(canvas, layout, stones, SANDSTONE, 632, RAMPS["sandstone"], moss=0.82, tone_seed=633 + material)


def draw_square(canvas, mask, material):
    inside, _, _ = corner_weight(canvas, mask, ROUGHNESS / 2, seed=651)
    area = inside > EDGE
    band = area & (inside < EDGE + 0.14) if mask != FULL else np.zeros_like(area)
    paint_stones(canvas, fan_layout(canvas), area & ~band, SANDSTONE, 652, RAMPS["sandstone"], moss=0.85, bulge=1.0,
                 tone_seed=653 + material)
    if mask != FULL:                                                 # la bande de briques qui borde la place
        gx, gy = edge_direction(canvas, mask)
        along_x = np.abs(gy) >= np.abs(gx)
        brick_joint = np.where(along_x, (canvas.xs % 6) == 5, (canvas.ys % 6) == 5)
        ring = (inside - EDGE) / 0.14
        brick_joint |= np.abs(ring - 0.5) < 0.09
        shade_value = 0.45 + 0.25 * noise_2d(canvas, 3, 3, 653) - 0.15 * ring
        canvas.paint(band & ~brick_joint, to_ramp(shade_value, RAMPS["brick"]), normal=(0.0, 0.0, 1.0), height=1)
        canvas.paint(band & brick_joint, RAMPS["brick"][1], normal=(0.0, 0.0, 1.0), height=0)


MARK_KINDS, MARK_SHARES = ("lichen", "stain", "tuft", "crack", "puddle"), (0.35, 0.25, 0.2, 0.1, 0.1)


def surface_mark(canvas, kind, x, y, labels, side, rng, where):
    """Une marque posée sur un pavage, en (x, y) : une tache de lichen, une tache d'humidité, une touffe, une fêlure ou
    une flaque. Chaque plein en a une (ses tirages diffèrent) : les plus voyantes, fêlure et flaque, sont rares, une
    marque vive dans chaque case en redonnerait le rythme."""
    if kind == "stain":                                  # la pierre plus sombre là où l'eau a séché
        spot = (np.hypot(canvas.xs + 0.5 - x, (canvas.ys + 0.5 - y) * 1.2) < 3.6 + 1.2 * fbm(canvas, 4, 4, 844 + labels)) & where
        canvas.rgba[spot, :3] = (canvas.rgba[spot, :3] * 0.84).astype(canvas.rgba.dtype)
    elif kind == "lichen":                                 # le lichen jaune-gris des pierres au nord
        spot = (np.hypot(canvas.xs + 0.5 - x, (canvas.ys + 0.5 - y) * 1.3) < 3.2) & (noise_2d(canvas, 1, 1, 842 + side) > 0.3)
        canvas.paint(spot & where, to_ramp(noise_2d(canvas, 2, 2, 843 + labels), RAMPS["fen_warm"][3:]), height=1)
    elif kind == "crack":                                # une fêlure qui serpente, l'arête claire au-dessus
        for step in range(7):                            # sombre, l'arête à peine plus claire : une fêlure, pas un trait
            for spot in stamp(canvas, x - 3 + step, y + int(round(1.2 * np.sin(step * 0.9 + labels))), [(0, 0)]).values():
                canvas.paint(spot & where, RAMPS["cobble"][1])
                canvas.paint(shift(spot, -1, 0) & where & ~spot, RAMPS["cobble"][3])
    elif kind == "puddle":
        puddle(canvas, x, y, where, width=4.5, height=2.2, seed=90 + labels, dull=True)
    else:
        grass_clump(canvas, x, y, where, rng, size=4)


def stone_details(layout_of, ramps):
    """Les détails d'un plein de pavage : un pavé usé, plus clair ; parfois un pavé arraché où pousse une touffe ;
    parfois une flaque dans un creux."""
    def details(canvas, labels, side):
        rng = np.random.default_rng(680 + 8 * labels + side)
        stone_id, stone_u, stone_v, joint = layout_of(canvas)
        inner = np.zeros(stone_id.shape, bool)
        inner[PARITY_FRAME + 1:-PARITY_FRAME - 1, PARITY_FRAME + 1:-PARITY_FRAME - 1] = True
        candidates = [number for number in np.unique(stone_id[inner & ~joint])
                      if ((stone_id == number) & ~joint & ~inner).sum() == 0]
        rng.shuffle(candidates)
        where = np.ones(stone_id.shape, bool)
        # Un pavé usé seulement s'il peut tomber ailleurs d'un plein à l'autre : la cour n'a qu'un pavé tout entier au
        # cœur du carreau, usé dans chaque plein il revenait à chaque case.
        for number in candidates[:2] if len(candidates) > WORN_CHOICES else []:
            stone = (stone_id == number) & ~joint
            worn = np.clip(0.62 + 0.25 * shade(stone_u, stone_v, np.ones_like(stone_u)) * 0.5 + 0.1 * rng.random(), 0, 1)
            canvas.paint(stone, to_ramps(np.full(stone.shape, worn), ramps, np.full(stone.shape, rng.random()), steps=4))
        if len(candidates) <= WORN_CHOICES:              # de gros pavés (la cour) : une marque posée dessus
            x, y = interior_points(692 + 8 * labels + side, 1, margin=10)[0]
            surface_mark(canvas, rng.choice(MARK_KINDS, p=MARK_SHARES), x, y, labels, side, rng, where)
            return
        kind = rng.choice(["none", "missing", "puddle"], p=[0.5, 0.3, 0.2])
        if kind == "missing" and len(candidates) > 2:
            hole = (stone_id == candidates[2])
            canvas.paint(hole, to_ramp(0.25 + 0.3 * fbm(canvas, 4, 4, 690), RAMPS["fen_earth"]), normal=(0.0, 0.0, 1.0), height=0)
            ys, xs = np.nonzero(hole)
            grass_clump(canvas, int(xs.mean()), int(ys.mean()), hole | grow(hole), rng, size=3)
        elif kind == "puddle":
            x, y = interior_points(691 + labels, 1, margin=10)[0]
            puddle(canvas, x, y, where, width=3.5, height=1.8, seed=labels, dull=True)
    return details


PIECES = (terrain_pieces("marsh_yard", draw_yard, corners=True, details=stone_details(voronoi_layout, YARD_STONE),
                         composite=stone_composite(voronoi_layout))
          + terrain_pieces("marsh_weedy_yard", draw_weedy_yard, corners=True, details=stone_details(voronoi_layout, YARD_STONE),
                           composite=stone_composite(voronoi_layout), mood_of="marsh_yard")
          + terrain_pieces("marsh_weedy_yard_light",
                           lambda canvas, mask, material: draw_weedy_yard(canvas, mask, material, WEEDY_LIGHT_MOSS),
                           corners=True, details=stone_details(voronoi_layout, YARD_STONE),
                           composite=stone_composite(voronoi_layout), mood_of="marsh_yard")
          + terrain_pieces("marsh_street", draw_street, corners=True, details=stone_details(row_layout, SANDSTONE),
                           composite=stone_composite(row_layout))
          + terrain_pieces("marsh_square", draw_square, corners=True, details=stone_details(fan_layout, SANDSTONE),
                           composite=stone_composite(fan_layout))
          + [Piece("marsh_joint_grass_a", 0.5, 0.5, 0.25, 0.44, False, joint_grass(671)),
             Piece("marsh_joint_grass_b", 0.5, 0.5, 0.25, 0.44, False, joint_grass(673))])
