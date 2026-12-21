"""Les règles du terrain du marais (D19) : la grille grossière arrondie, les canaux, les potagers, les chemins et
leurs pontons, l'enceinte et ses fossés, les pontons de pêche. Elles reprennent l'esquisse du 18/12 jugée par
Rodolphe ; chaque fonction prend la carte (`zone`, un genre par case) et la modifie sur place."""
from collections import deque

import numpy as np

SIZE = 200
COARSE_CELL = 4

# Les genres de case de la carte fine.
(MEADOW, TALL_GRASS, REEDS, WOOD, WATER, DEEP, CANAL, MUD, FLOWERS, GARDEN, PATH, BOARDWALK, STREET, RAMPART,
 FOUNTAIN) = range(15)
WET = (WATER, DEEP, CANAL)
NATURAL = (MEADOW, TALL_GRASS, REEDS, WOOD, MUD, FLOWERS)
WALKABLE = (MEADOW, TALL_GRASS, MUD, FLOWERS, GARDEN, PATH, BOARDWALK, STREET)
COARSE_KINDS = {"~": WATER, "#": DEEP, "r": REEDS, "m": MEADOW, "g": MUD, "b": WOOD, "f": FLOWERS, "v": MEADOW}
TERRE, PONTON = "terre", "ponton"
STEPS = ((1, 0), (-1, 0), (0, 1), (0, -1))

grid_y, grid_x = np.mgrid[0:SIZE, 0:SIZE]


def smooth_noise(period, seed):
    """Bruit doux de valeur, une bosse toutes les `period` cases, dans [0, 1]."""
    grid_size = SIZE // period + 2
    values = np.random.default_rng(seed).random((grid_size, grid_size))
    coords = np.arange(SIZE) / period
    base = np.floor(coords).astype(int)
    frac = coords - base
    ease = frac * frac * (3 - 2 * frac)
    rows_a, rows_b = values[base], values[base + 1]
    top = rows_a[:, base] * (1 - ease) + rows_a[:, base + 1] * ease
    bottom = rows_b[:, base] * (1 - ease) + rows_b[:, base + 1] * ease
    return top * (1 - ease[:, None]) + bottom * ease[:, None]


WOBBLE = smooth_noise(9, 1) * 0.6 + smooth_noise(4, 2) * 0.4


def rounded_box(box, rough=0.10):
    centre_x, centre_y, radius_x, radius_y = box
    return ((grid_x - centre_x) / radius_x) ** 4 + ((grid_y - centre_y) / radius_y) ** 4 < 1 + (WOBBLE - 0.5) * rough * 2


def natural_layer(coarse):
    """La carte fine tirée de la grille grossière. La lecture de la grille est déformée par un bruit doux (2,5 cases
    au plus) et lissée d'un carré à l'autre : les bords ondulent, jamais en marches de 4 cases. Puis des touffes de
    roseaux et de prairie s'ouvrent dans l'eau libre."""
    letters = np.array([list(row) for row in coarse])
    assert letters.shape == (SIZE // COARSE_CELL, SIZE // COARSE_CELL), letters.shape
    last = letters.shape[0] - 1
    warp = 2.5
    sample_x = (grid_x + 0.5 + (smooth_noise(9, 11) - 0.5) * 2 * warp) / COARSE_CELL - 0.5
    sample_y = (grid_y + 0.5 + (smooth_noise(9, 12) - 0.5) * 2 * warp) / COARSE_CELL - 0.5
    sample_x, sample_y = np.clip(sample_x, 0, last), np.clip(sample_y, 0, last)
    left, top = np.floor(sample_x).astype(int), np.floor(sample_y).astype(int)
    right, bottom = np.minimum(left + 1, last), np.minimum(top + 1, last)
    frac_x, frac_y = sample_x - left, sample_y - top
    kinds = sorted(set(COARSE_KINDS.values()))
    weights = []
    for kind in kinds:
        member = np.isin(letters, [letter for letter, value in COARSE_KINDS.items() if value == kind]).astype(float)
        weights.append(member[top, left] * (1 - frac_x) * (1 - frac_y) + member[top, right] * frac_x * (1 - frac_y)
                       + member[bottom, left] * (1 - frac_x) * frac_y + member[bottom, right] * frac_x * frac_y)
    zone = np.array(kinds)[np.argmax(np.stack(weights), axis=0)]
    tufts = smooth_noise(2, 6)
    zone[(zone == WATER) & (tufts > 0.80)] = REEDS
    zone[(zone == WATER) & (tufts > 0.74) & (tufts <= 0.80)] = MEADOW
    return zone


def canal_cells(canal):
    """Les cases d'un canal : à chaque pas le long de son axe, son milieu (interpolé entre ses points) et sa largeur.
    Rend (x, y, écart au milieu en cases, demi-largeur, sens du tracé (dx, dy) de longueur 1) ; la même géométrie sert
    au tracé (stamp_canal) et au courant (waters.py)."""
    along = [point[0] for point in canal["points"]] if canal["axis"] == "we" else [point[1] for point in canal["points"]]
    across = [point[1] for point in canal["points"]] if canal["axis"] == "we" else [point[0] for point in canal["points"]]
    half = canal["width"] // 2
    for step in range(int(min(along)), int(max(along)) + 1):
        middle = round(float(np.interp(step, along, across)))
        slope = float(np.interp(step + 0.5, along, across) - np.interp(step - 0.5, along, across))
        length = float(np.hypot(1.0, slope))
        heading = (1 / length, slope / length) if canal["axis"] == "we" else (slope / length, 1 / length)
        for offset in range(-half, half + 1):
            x, y = (step, middle + offset) if canal["axis"] == "we" else (middle + offset, step)
            if 0 <= x < SIZE and 0 <= y < SIZE:
                yield x, y, offset, half, heading


def stamp_canal(zone, canal):
    """Un canal posé sur la carte."""
    for x, y, _, _, _ in canal_cells(canal):
        zone[y, x] = CANAL


def garden_masks(centre):
    """Le fossé d'un potager (2 cases de large) et son dedans (10 × 8 cases : l'allée et la terre)."""
    garden_x, garden_y = centre
    ring = (grid_x >= garden_x - 7) & (grid_x < garden_x + 7) & (grid_y >= garden_y - 6) & (grid_y < garden_y + 6)
    beds = (grid_x >= garden_x - 5) & (grid_x < garden_x + 5) & (grid_y >= garden_y - 4) & (grid_y < garden_y + 4)
    return ring & ~beds, beds


def garden_edges(centre):
    """Les deux rives du fossé d'un potager (D24) : l'allée, la case du dedans qui borde le fossé et fait le tour de la
    terre ; la berge, la case du dehors qui le sépare du marais."""
    garden_x, garden_y = centre
    ring, beds = garden_masks(centre)
    heart = (grid_x >= garden_x - 4) & (grid_x < garden_x + 4) & (grid_y >= garden_y - 3) & (grid_y < garden_y + 3)
    outside = (grid_x >= garden_x - 8) & (grid_x < garden_x + 8) & (grid_y >= garden_y - 7) & (grid_y < garden_y + 7)
    return beds & ~heart, outside & ~ring & ~beds


def garden_causeways(zone, centre):
    """Les levées de terre d'un potager (D24) : là où un chemin (PATH, BOARDWALK) passe le fossé de part en part, face
    à l'allée, une levée droite en travers du fossé, de deux voies (une voie seule prend sa voisine du côté du milieu
    du potager ; un chemin plus large garde ses deux voies les plus proches du milieu). Un chemin qui longe le fossé,
    ou le prend en biais, n'en fait pas : il est rendu à l'eau."""
    garden_x, garden_y = centre
    way = np.isin(zone, (PATH, BOARDWALK))
    causeways = np.zeros(zone.shape, dtype=bool)
    rows, columns = range(garden_y - 4, garden_y + 4), range(garden_x - 5, garden_x + 5)
    sides = (((garden_x - 7, garden_x - 6), rows, True), ((garden_x + 5, garden_x + 6), rows, True),
             ((garden_y - 6, garden_y - 5), columns, False), ((garden_y + 4, garden_y + 5), columns, False))
    for across, lanes, along_rows in sides:
        cells = lambda lane: [(lane, step) if along_rows else (step, lane) for step in across]      # (y, x)
        crossed = [lane for lane in lanes if all(way[cell] for cell in cells(lane))]
        runs = [[lane] for lane in crossed[:1]]
        for lane in crossed[1:]:
            if lane == runs[-1][-1] + 1:
                runs[-1].append(lane)
            else:
                runs.append([lane])
        middle = (lanes.start + lanes.stop - 1) / 2
        for run in runs:
            if len(run) == 1:
                run.append(run[0] + 1 if run[0] < middle else run[0] - 1)
            run = sorted(run, key=lambda lane: abs(lane - middle))[:2]
            for lane in run:
                for cell in cells(lane):
                    causeways[cell] = True
    return causeways


def route_curve(points, kind, wet, step=0.25):
    """Le tracé fin d'un chemin. Entre deux points de passage, il part à l'horizontale ou à la verticale (du côté le
    plus sec), jamais en biais : le héros marche en 4 directions, une pente à 45° serait un escalier. Un chemin de terre
    ondule ensuite doucement (2,5 cases au plus, une vague toutes les 32 cases environ : pente sous 30°) et ses
    virages s'arrondissent. Un ponton garde ses tronçons droits et ses angles vifs."""
    corners = [np.array(points[0], dtype=float)]
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        # Plus de 24° : on tourne. Un platelage tourne dès qu'il n'est pas droit (D23 : ses tronçons sont droits).
        slanted = min(abs(x1 - x0), abs(y1 - y0)) > (0 if kind == PONTON else 0.45 * max(abs(x1 - x0), abs(y1 - y0)))
        if slanted:
            low_x, high_x, low_y, high_y = int(min(x0, x1)), int(max(x0, x1)), int(min(y0, y1)), int(max(y0, y1))
            via_x = wet[int(y0), low_x:high_x + 1].mean() + wet[low_y:high_y + 1, int(x1)].mean()
            via_y = wet[low_y:high_y + 1, int(x0)].mean() + wet[int(y1), low_x:high_x + 1].mean()
            corners.append(np.array((x1, y0) if via_x <= via_y else (x0, y1), dtype=float))
        corners.append(np.array((x1, y1), dtype=float))
    out = []
    for leg, (start_point, end_point) in enumerate(zip(corners, corners[1:])):
        length = float(np.hypot(*(end_point - start_point)))
        if length == 0:
            continue
        along = (end_point - start_point) / length
        across = np.array([-along[1], along[0]])
        waves = max(1, round(length / 16))
        # Un tronçon déjà en pente douce ondule moins : sa pente plus celle de la vague reste sous 28°.
        slope = np.degrees(np.arctan2(min(abs(along[0]), abs(along[1])), max(abs(along[0]), abs(along[1]))))
        amplitude = min(2.5, np.tan(np.radians(max(28 - slope, 0))) * length / (np.pi * waves))
        for fraction in np.arange(0, 1, step / length):
            wavy = kind == TERRE and length > 8
            offset = amplitude * np.sin(np.pi * waves * fraction) * (1 if leg % 2 else -1) if wavy else 0
            out.append(start_point + along * length * fraction + across * offset)
    out.append(corners[-1])
    out = np.array(out)
    if kind == TERRE and len(out) > 24:
        window = 24                                      # 6 cases : le rayon des virages
        kernel = np.ones(window) / window
        padded = np.concatenate([np.repeat(out[:1], window // 2, axis=0), out, np.repeat(out[-1:], window // 2, axis=0)])
        out = np.stack([np.convolve(padded[:, axis], kernel, mode="same")[window // 2:-window // 2] for axis in range(2)],
                       axis=1)
        out[0], out[-1] = corners[0], corners[-1]
    return out


def stamp(cells, centre_x, centre_y, radius):
    reach = int(np.ceil(radius))
    for dy in range(-reach, reach + 1):
        for dx in range(-reach, reach + 1):
            x, y = int(round(centre_x)) + dx, int(round(centre_y)) + dy
            if 0 <= x < SIZE and 0 <= y < SIZE and (dx * dx + dy * dy) <= radius * radius + 0.25:
                cells.add((x, y))


def stamp_core(cells, centre_x, centre_y, width):
    """Le corps d'un chemin de `width` cases autour d'un point du tracé. Une largeur impaire se centre sur la case du
    point ; une largeur paire, sur le coin de case le plus proche (sinon 2 cases n'en feraient qu'une ou trois)."""
    if width % 2:
        stamp(cells, centre_x, centre_y, (width - 1) / 2 + 0.35)
        return
    shifted_x, shifted_y, radius = centre_x + 0.5, centre_y + 0.5, width / 2
    for y in range(int(np.floor(shifted_y)) - width, int(np.floor(shifted_y)) + width + 1):
        for x in range(int(np.floor(shifted_x)) - width, int(np.floor(shifted_x)) + width + 1):
            if 0 <= x < SIZE and 0 <= y < SIZE and (x - shifted_x) ** 2 + (y - shifted_y) ** 2 <= radius * radius:
                cells.add((x, y))


DECK_MIN_CELLS = 5                                    # une traversée d'eau plus courte se remblaie
DECK_MERGE_CELLS = 6                                  # deux traversées plus proches n'en font qu'une


def deck_points(zone, curve, wet_kinds):
    """Les points du tracé qui passent sur des planches : chaque traversée d'eau (`wet_kinds`) d'au moins DECK_MIN_CELLS
    cases, un demi-pas de plus à chaque bout ; deux traversées que sépare moins de DECK_MERGE_CELLS cases de terre
    n'en font qu'une (le platelage franchit l'îlot)."""
    wet = np.array([zone[int(round(centre_y)), int(round(centre_x))] in wet_kinds for centre_x, centre_y in curve])
    steps = np.r_[0, np.hypot(*np.diff(curve, axis=0).T)]
    on_deck = np.zeros(len(curve), dtype=bool)
    start_index = None
    for index, is_wet in enumerate(np.r_[wet, False]):
        if is_wet and start_index is None:
            start_index = index
        elif not is_wet and start_index is not None:
            if steps[start_index:index].sum() >= DECK_MIN_CELLS:
                on_deck[max(start_index - 2, 0):index + 2] = True
            start_index = None
    decked_index = np.nonzero(on_deck)[0]
    for left, right in zip(decked_index[:-1], decked_index[1:]):
        if right - left > 1 and steps[left:right].sum() < DECK_MERGE_CELLS:
            on_deck[left:right] = True
    return on_deck


def band(centre, width):
    """Les `width` cases d'une bande centrée sur `centre` (comme stamp_core : une largeur paire se centre sur le coin de
    case le plus proche)."""
    first = int(np.floor(centre + 1 - width / 2))
    return range(first, first + width)


def canal_crossings(canal, curve, width):
    """Les ponts d'un chemin de terre (D23 ; Rodolphe : « il aurait fallu faire un pont, mais pas dans ce sens ») : à
    chaque traversée d'un canal, un pont droit en travers, de la largeur du chemin, d'une rive à l'autre ; la rive qui
    déborde d'un côté du pont est remblayée, et deux cases de culée le prolongent sur chaque rive. Rend (les cases du
    pont, celles des culées) en (x, y)."""
    on_canal = np.array([bool(canal[int(round(centre_y)), int(round(centre_x))]) for centre_x, centre_y in curve])
    bridge, landings = set(), set()
    index = 0
    while index < len(curve):
        if not on_canal[index]:
            index += 1
            continue
        end = index
        while end < len(curve) and on_canal[end]:
            end += 1
        centre_x, centre_y = curve[index:end].mean(axis=0)
        x0, y0 = int(round(centre_x)), int(round(centre_y))
        index = end
        if not canal[y0, x0]:
            continue
        span_x = sum(1 for _ in takewhile_canal(canal, x0, y0, 1, 0)) + sum(1 for _ in takewhile_canal(canal, x0, y0, -1, 0))
        span_y = sum(1 for _ in takewhile_canal(canal, x0, y0, 0, 1)) + sum(1 for _ in takewhile_canal(canal, x0, y0, 0, -1))
        north_south = span_x >= span_y                   # un canal couché se traverse du nord au sud
        lanes = band(centre_x if north_south else centre_y, width)
        reaches = []
        for lane in lanes:
            x, y = (lane, y0) if north_south else (x0, lane)
            if not (0 <= x < SIZE and 0 <= y < SIZE and canal[y, x]):
                reaches.append((0, -1))
                continue
            along = [y + step for step in range(0, -SIZE, -1) if 0 <= y + step < SIZE and canal[y + step, x]] if north_south \
                else [x + step for step in range(0, -SIZE, -1) if 0 <= x + step < SIZE and canal[y, x + step]]
            low = first_gap(along)
            along = [y + step for step in range(SIZE) if 0 <= y + step < SIZE and canal[y + step, x]] if north_south \
                else [x + step for step in range(SIZE) if 0 <= x + step < SIZE and canal[y, x + step]]
            high = first_gap(along)
            reaches.append((low, high))
        inner_low, inner_high = max(low for low, _ in reaches), min(high for _, high in reaches)
        outer_low, outer_high = min(low for low, _ in reaches), max(high for _, high in reaches)
        if inner_low > inner_high:
            continue
        for lane in lanes:
            for across in range(outer_low - 2, outer_high + 3):
                cell = (lane, across) if north_south else (across, lane)
                if 0 <= cell[0] < SIZE and 0 <= cell[1] < SIZE:
                    (bridge if inner_low <= across <= inner_high else landings).add(cell)
    return bridge, landings


def takewhile_canal(canal, x, y, step_x, step_y):
    """Les cases de canal en ligne droite depuis (x, y), sans elle."""
    x, y = x + step_x, y + step_y
    while 0 <= x < SIZE and 0 <= y < SIZE and canal[y, x]:
        yield x, y
        x, y = x + step_x, y + step_y


def first_gap(along):
    """Le dernier rang d'une suite de rangs qui se suivent (le bord du canal, depuis son milieu)."""
    last = along[0]
    for rank in along[1:]:
        if abs(rank - last) != 1:
            break
        last = rank
    return last


def lay_route(zone, canal, width, kind, curve):
    """Pose un chemin (D23 ; Rodolphe : « un homme ne construirait pas un ponton s'il peut y marcher »). Un chemin de
    terre est une digue : la terre est forcée sous lui et sur une case de berge herbue de chaque côté, même sur une
    mare ; il passe chaque canal sur un pont droit (canal_crossings). Un platelage (PONTON) passe en planches chaque
    traversée d'eau ou de roseaux (deck_points), canal compris ; ailleurs, il est digue lui aussi. Rend les cases du
    corps du chemin, en (x, y)."""
    verge_radius = (width - 1) / 2 + 1.4
    on_deck = deck_points(zone, curve, WET + (REEDS,)) if kind == PONTON else np.zeros(len(curve), dtype=bool)
    deck, dyke, dyke_verge = set(), set(), set()
    for (centre_x, centre_y), decked in zip(curve, on_deck):
        stamp_core(deck if decked else dyke, centre_x, centre_y, width)
        if not decked:
            stamp(dyke_verge, centre_x, centre_y, verge_radius)
    bridge, landings = canal_crossings(canal, curve, width) if kind == TERRE else (set(), set())
    for x, y in dyke_verge - dyke - deck - bridge - landings:
        if zone[y, x] in (WATER, DEEP, REEDS, MUD) and not canal[y, x]:
            zone[y, x] = MEADOW                       # la berge herbue de la digue
    for x, y in (dyke | landings) - deck - bridge:
        if not canal[y, x] or (x, y) in landings:
            zone[y, x] = PATH                         # le canal reste de l'eau : on le passe sur le pont
    for x, y in bridge:
        zone[y, x] = BOARDWALK
    for x, y in deck:
        if zone[y, x] != PATH:                        # un chemin déjà posé croise le platelage : il reste chemin
            zone[y, x] = BOARDWALK
    return {cell for cell in dyke | deck | bridge | landings if zone[cell[1], cell[0]] in (PATH, BOARDWALK)}


def in_two_by_two(walkway):
    """Les cases qui appartiennent à au moins un carré de 2 × 2 cases du masque."""
    inside = np.zeros_like(walkway)
    square = walkway[:-1, :-1] & walkway[:-1, 1:] & walkway[1:, :-1] & walkway[1:, 1:]
    for dy in (0, 1):
        for dx in (0, 1):
            inside[dy:SIZE - 1 + dy, dx:SIZE - 1 + dx] |= square
    return inside


def widen_route_corners(zone, route_cells, keep):
    """Un chemin de 2 cases qui tourne en biais se pince sur une case à son coin : on complète, à chaque case de
    chemin qui n'est dans aucun carré de 2 × 2, le carré qui demande le moins de cases (planches sur l'eau, terre
    ailleurs). `keep` : les cases à ne pas toucher (l'enceinte)."""
    walkway_kinds = (PATH, BOARDWALK, STREET, GARDEN)
    for _ in range(3):
        walkway = np.isin(zone, walkway_kinds)
        lonely = np.argwhere(route_cells & walkway & ~in_two_by_two(walkway))
        if not len(lonely):
            return
        for y, x in lonely:
            best = None
            for dy in (-1, 0):
                for dx in (-1, 0):
                    block = [(y + dy + row, x + dx + col) for row in (0, 1) for col in (0, 1)]
                    if any(not (0 <= cell_y < SIZE and 0 <= cell_x < SIZE) or keep[cell_y, cell_x] for cell_y, cell_x in block):
                        continue
                    missing = [(cell_y, cell_x) for cell_y, cell_x in block if zone[cell_y, cell_x] not in walkway_kinds]
                    fill = NATURAL + WET if zone[y, x] == BOARDWALK else NATURAL + (WATER, DEEP)   # jamais de terre dans un canal
                    if all(zone[cell_y, cell_x] in fill for cell_y, cell_x in missing) and (best is None or len(missing) < len(best)):
                        best = missing
            # Les planches complètent un platelage ; un chemin de terre se complète en terre (D23).
            for cell_y, cell_x in best or []:
                zone[cell_y, cell_x] = BOARDWALK if zone[y, x] == BOARDWALK else PATH
                route_cells[cell_y, cell_x] = True


def erode(mask):
    out = mask.copy()
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            out &= np.roll(np.roll(mask, dy, axis=0), dx, axis=1)
    return out


def islands(mask):
    """Les morceaux d'un masque (4 voisins), du plus grand au plus petit : listes de cases (y, x)."""
    done = np.zeros_like(mask)
    found = []
    for y0, x0 in zip(*np.nonzero(mask)):
        if done[y0, x0]:
            continue
        done[y0, x0] = True
        queue, cells = deque([(y0, x0)]), []
        while queue:
            y, x = queue.popleft()
            cells.append((int(y), int(x)))
            for dy, dx in STEPS:
                next_y, next_x = y + dy, x + dx
                if 0 <= next_y < SIZE and 0 <= next_x < SIZE and mask[next_y, next_x] and not done[next_y, next_x]:
                    done[next_y, next_x] = True
                    queue.append((next_y, next_x))
        found.append(cells)
    return sorted(found, key=lambda cells: (-len(cells), cells[0]))


# Du centre d'une tour de porte à la case du passage la plus proche, en cases : le rayon de la tour (2,6) et une
# demi-case, pour que la tour dessinée, de rayon 2,6 autour de son centre, borde le passage sans mordre dessus (lot 5,
# art/pieces/marsh_ramparts.py ; avant, 2,6 seulement : le héros passait à moitié derrière la tour).
GATE_TOWER_OFFSET = 3.1
GATE_TOWER_RADIUS, CORNER_TOWER_RADIUS = 2.6, 3.2   # une tour de porte, une tour de coin (D29) ; lus par les pièces


def build_enclosure(zone, wall_rects, moat_box, square, fountain):
    """L'enceinte en redans : murs droits de 2 cases, une tour par coin (D29 : à l'angle saillant ni au x ni au y
    extrêmes), une porte flanquée de deux tours là où un chemin traverse le mur. L'intérieur est pavé, les murs sortent
    de l'eau des fossés, que chaque chemin franchit par un pont. Rend les tours (x, y, rayon) et les portes (x, y)."""
    enclosure = np.zeros((SIZE, SIZE), dtype=bool)
    for x0, y0, x1, y1 in wall_rects:
        enclosure |= (grid_x >= x0) & (grid_x <= x1) & (grid_y >= y0) & (grid_y <= y1)
    inside = erode(erode(enclosure))
    wall_band = enclosure & ~inside
    crossing = wall_band & np.isin(zone, [PATH, BOARDWALK])
    # Un passage traverse tout le mur, en rectangle : un chemin qui arrive en biais ne mord qu'une case du premier rang,
    # et le reste de ce rang resterait du mur, une colonne dans le passage (lot 5, tâche 35).
    for gate_cells in islands(crossing.copy()):
        (y_low, x_low), (y_high, x_high) = np.array(gate_cells).min(axis=0), np.array(gate_cells).max(axis=0)
        crossing[y_low:y_high + 1, x_low:x_high + 1] |= wall_band[y_low:y_high + 1, x_low:x_high + 1]
    zone[wall_band & ~crossing] = RAMPART
    extreme_x = {min(rect[0] for rect in wall_rects), max(rect[2] for rect in wall_rects)}
    extreme_y = {min(rect[1] for rect in wall_rects), max(rect[3] for rect in wall_rects)}
    towers, outside = [], ~enclosure
    for corner_y, corner_x in zip(*np.nonzero(enclosure)):
        for step_x, step_y in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            if (outside[corner_y, corner_x + step_x] and outside[corner_y + step_y, corner_x]
                    and corner_x not in extreme_x and corner_y not in extreme_y):
                towers.append((float(corner_x - step_x * 0.5), float(corner_y - step_y * 0.5), CORNER_TOWER_RADIUS))
    gates, passages = [], []
    for gate_cells in islands(crossing):
        gate = np.array(gate_cells)
        (y_low, x_low), (y_high, x_high) = gate.min(axis=0), gate.max(axis=0)
        # Le mur continue à gauche ou à droite de la porte : c'est un mur du nord ou du sud (la forme du passage ne le
        # dit pas : un chemin de 2 cases qui traverse un mur de 2 cases fait un carré).
        y_mid_cell = (y_low + y_high) // 2
        if (wall_band & ~crossing)[y_mid_cell, x_low - 1] or (wall_band & ~crossing)[y_mid_cell, x_high + 1]:
            y_mid = (y_low + y_high) / 2
            towers += [(x_low - GATE_TOWER_OFFSET, y_mid, GATE_TOWER_RADIUS), (x_high + GATE_TOWER_OFFSET, y_mid, GATE_TOWER_RADIUS)]
            gates.append((float((x_low + x_high) / 2), float(y_mid)))
            passages.append((range(x_low, x_high + 1), y_low, y_high, True))
        else:                                                  # mur de l'ouest ou de l'est
            x_mid = (x_low + x_high) / 2
            towers += [(x_mid, y_low - GATE_TOWER_OFFSET, GATE_TOWER_RADIUS), (x_mid, y_high + GATE_TOWER_OFFSET, GATE_TOWER_RADIUS)]
            gates.append((float(x_mid), float((y_low + y_high) / 2)))
            passages.append((range(y_low, y_high + 1), x_low, x_high, False))
    zone[inside] = STREET
    zone[crossing] = STREET                                    # le passage de la porte est pavé lui aussi
    for tower_x, tower_y, radius in towers:                    # les tours débordent des deux côtés du mur
        zone[((grid_x - tower_x) ** 2 + (grid_y - tower_y) ** 2 <= radius ** 2) & ~crossing] = RAMPART
    square_x, square_y, square_w, square_h = square
    zone[(grid_x >= square_x) & (grid_x < square_x + square_w) & (grid_y >= square_y) & (grid_y < square_y + square_h)] = STREET
    fountain_x, fountain_y, fountain_r = fountain
    # Le bassin : un disque sans bosse aux quatre points cardinaux (r(r + 1) et non r²) ; sa margelle peinte en couvre
    # le bord en escalier (art/pieces/marsh_fountain.py).
    zone[(grid_x - fountain_x) ** 2 + (grid_y - fountain_y) ** 2 <= fountain_r * (fountain_r + 1)] = FOUNTAIN
    moat = rounded_box(moat_box) & ~enclosure & (zone != RAMPART)
    zone[moat & np.isin(zone, NATURAL)] = WATER
    gate_bridges(zone, moat, passages)
    zone[moat & (zone == PATH)] = BOARDWALK                    # un chemin qui passe les douves hors d'une porte
    return towers, gates, enclosure


def gate_bridges(zone, moat, passages):
    """Devant chaque porte, un pont droit sur les douves, de la largeur du passage, du mur à l'autre rive, et deux cases
    de culée au-delà (D23 ; Rodolphe, (61, 98) : « pourquoi le pont n'est pas plus régulier ? ») ; le reste du chemin
    qui passait les douves près de la porte redevient de l'eau. `passages` : (les rangs du passage, ses deux bords du
    côté de la traversée, s'il se traverse du nord au sud)."""
    for lanes, edge_low, edge_high, north_south in passages:
        cell = (lambda lane, across: (across, lane)) if north_south else (lambda lane, across: (lane, across))
        for outward, edge in ((-1, edge_low), (1, edge_high)):
            first = cell(lanes[0], edge + outward)
            if not moat[first]:
                continue                                       # ce côté-là est la ville
            span, across = [], edge + outward
            while 0 <= across < SIZE and any(moat[cell(lane, across)] for lane in lanes):
                span.append(across)
                across += outward
            beside = np.zeros_like(moat)
            for lane in (lanes[0] - 1, lanes[-1] + 1):
                for rank in span:
                    beside[cell(lane, rank)] = True
            for cells in islands(moat & (zone == PATH)):      # le chemin ondulé qui longeait le pont : de l'eau
                if any(beside[cell_y, cell_x] for cell_y, cell_x in cells):
                    zone[tuple(np.array(cells).T)] = WATER
            for lane in lanes:
                for rank in span:
                    zone[cell(lane, rank)] = BOARDWALK
                for rank in (across, across + outward):
                    if 0 <= rank < SIZE and zone[cell(lane, rank)] in NATURAL + (WATER, DEEP, PATH):
                        zone[cell(lane, rank)] = PATH


# Un ponton de pêche s'avance de 6 à 9 cases sur l'eau libre (cahier, « Les pontons ») et garde deux cases d'eau devant
# lui ; sa rive est cherchée à 7 cases de la cible, puis à 12.
JETTY_MIN_LENGTH = 6
JETTY_SEARCH = (7, 12)


def lay_jetties(zone, targets, reached):
    """Les pontons de pêche : près de chaque point voulu, depuis une case de terre au bord de l'eau que le départ
    atteint (`reached`), un ponton droit de 6 à 9 cases s'avance sur l'eau libre — de l'eau de part et d'autre, il ne
    longe pas la rive — et finit sur une plate-forme en travers. Rend leurs bouts (x, y, sens)."""
    jetties = []
    for target_x, target_y in targets:
        best = None
        for reach_out in JETTY_SEARCH:                 # au plus près de la cible ; plus loin s'il n'y a rien
            for y in range(target_y - reach_out, target_y + reach_out + 1):
                for x in range(target_x - reach_out, target_x + reach_out + 1):
                    if not (3 <= x < SIZE - 3 and 3 <= y < SIZE - 3) or zone[y, x] not in (MEADOW, TALL_GRASS, PATH) \
                            or not reached[y, x]:
                        continue
                    for step_x, step_y in STEPS:
                        run = 0                        # passé sa première case, de l'eau libre de part et d'autre (D23)
                        while run < 14 and 1 < x + step_x * (run + 1) < SIZE - 2 and 1 < y + step_y * (run + 1) < SIZE - 2 \
                                and all(zone[y + step_y * (run + 1) + step_x * side, x + step_x * (run + 1) + step_y * side]
                                        in (WATER, DEEP) for side in ((0,) if run == 0 else (-1, 0, 1))):
                            run += 1
                        score = min(run, 12) - abs(x - target_x) * 0.2 - abs(y - target_y) * 0.2
                        if run >= JETTY_MIN_LENGTH + 2 and (best is None or score > best[0]):
                            best = (score, x, y, step_x, step_y, run)
            if best is not None:
                break
        if best is None:
            continue
        _, x, y, step_x, step_y, run = best
        length = min(run - 2, 9)
        for distance in range(1, length + 1):
            zone[y + step_y * distance, x + step_x * distance] = BOARDWALK
        end_x, end_y = x + step_x * length, y + step_y * length
        for cell_x, cell_y in jetty_platform(end_x, end_y, step_x, step_y):
            zone[cell_y, cell_x] = BOARDWALK
        jetties.append((end_x, end_y, step_x, step_y))
    return jetties


def jetty_platform(end_x, end_y, step_x, step_y):
    """La plate-forme au bout d'un ponton de pêche, en travers : 3 cases de large sur 2 de profondeur, le bout au
    milieu de son bord du large ; ses cases (x, y). La seule définition de sa forme (générateur, flore, barques, tests)."""
    return [(end_x + step_x * back + step_y * side, end_y + step_y * back + step_x * side)
            for side in (-1, 0, 1) for back in (0, -1)]


def reach(zone, start, blocked=None):
    """Les cases praticables qu'on atteint à pied depuis le départ (4 voisins, comme le héros) ; `blocked` : les cases
    que les objets posés occupent."""
    walk = np.isin(zone, WALKABLE) if blocked is None else np.isin(zone, WALKABLE) & ~blocked
    seen = np.zeros((SIZE, SIZE), dtype=bool)
    start_x, start_y = start
    seen[start_y, start_x] = True
    queue = deque([(start_y, start_x)])
    while queue:
        y, x = queue.popleft()
        for dy, dx in STEPS:
            next_y, next_x = y + dy, x + dx
            if 0 <= next_y < SIZE and 0 <= next_x < SIZE and walk[next_y, next_x] and not seen[next_y, next_x]:
                seen[next_y, next_x] = True
                queue.append((next_y, next_x))
    return walk, seen


def distances(walk, start):
    """Le nombre de pas depuis le départ jusqu'à chaque case praticable (-1 : jamais)."""
    out = np.full((SIZE, SIZE), -1, dtype=int)
    start_x, start_y = start
    out[start_y, start_x] = 0
    queue = deque([(start_y, start_x)])
    while queue:
        y, x = queue.popleft()
        for dy, dx in STEPS:
            next_y, next_x = y + dy, x + dx
            if 0 <= next_y < SIZE and 0 <= next_x < SIZE and walk[next_y, next_x] and out[next_y, next_x] < 0:
                out[next_y, next_x] = out[y, x] + 1
                queue.append((next_y, next_x))
    return out
