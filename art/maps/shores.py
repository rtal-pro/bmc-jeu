"""Les rives où l'on marche (D23) : le chemin de halage des grands canaux et la berge fauchée des grandes mares.
Sorties de terrain.py (au seuil de gel de 600 lignes) pour accueillir la berge des mares."""
import numpy as np

import terrain


TOWPATH_WIDTH = 2


def lay_towpath(zone, canal, spare):
    """Le chemin de halage d'un grand canal (D23 ; Rodolphe : « me balader sur la berge du Watergang […] de l'herbe un
    petit peu courte sur une bande de 2 colonnes ») : TOWPATH_WIDTH cases de prairie contre son eau, du côté qui a le
    plus de terre, d'un bout à l'autre ; il remblaie l'eau et les roseaux qu'il longe. Les chemins, les pontons, la ville,
    les potagers et `spare` (les douves) restent. Rend les cases du chemin."""
    sides = {-1: [], 1: []}
    for x, y, offset, half, _ in terrain.canal_cells(canal):
        if offset:
            continue
        for side in sides:
            for reach in range(1, TOWPATH_WIDTH + 1):
                cell_x, cell_y = (x + side * (half + reach), y) if canal["axis"] == "ns" else (x, y + side * (half + reach))
                if 0 <= cell_x < terrain.SIZE and 0 <= cell_y < terrain.SIZE:
                    sides[side].append((cell_y, cell_x))
    dry = (terrain.MEADOW, terrain.TALL_GRASS, terrain.WOOD, terrain.MUD, terrain.FLOWERS)
    land = lambda side: sum(zone[cell] in dry for cell in sides[side])
    towpath = np.zeros((terrain.SIZE, terrain.SIZE), dtype=bool)
    towpath[tuple(np.array(sides[max(sides, key=land)]).T)] = True
    towpath &= np.isin(zone, terrain.NATURAL + (terrain.WATER, terrain.DEEP)) & ~spare
    zone[towpath] = terrain.MEADOW
    return towpath


POND_BANK_MIN = 40                                    # une mare de moins de cases d'eau garde ses roseaux jusqu'à l'eau


def big_ponds(zone, spare):
    """Les grandes mares : chaque morceau d'eau dormante (WATER, DEEP ; 4 voisins) d'au moins POND_BANK_MIN cases, hors
    `spare` (les douves). Rend une liste de listes de cases (y, x), de la plus grande à la plus petite."""
    still = np.isin(zone, (terrain.WATER, terrain.DEEP)) & ~spare
    return [cells for cells in terrain.islands(still) if len(cells) >= POND_BANK_MIN]


POND_BANK_WIDTH = 2                                   # la berge fauchée : 2 cases, comme le halage
POND_PATH_LONGEST = 12                                # au-delà, une berge enclose de roseaux n'est pas fauchée
MOWABLE = (terrain.REEDS, terrain.TALL_GRASS, terrain.WOOD, terrain.MEADOW)
LAWN_PIECE_MIN = 9                                    # le plus petit morceau d'herbe rase (test_moods_are_patches)


def lay_pond_banks(zone, spare, blocked, start):
    """La berge fauchée des grandes mares (D23 ; Rodolphe, après le lot 4 bis : « toutes les grandes mares ») :
    POND_BANK_WIDTH cases de prairie tout autour de l'eau de chacune ; elle prend les roseaux, l'herbe haute et le bois
    de la rive. Les chemins, les ouvrages, la gadoue, l'îlot fleuri, les potagers, les canaux et `spare` (les douves)
    restent ; `blocked` (ce que les objets occupent) aussi. Un morceau de berge qu'on n'atteint pas depuis `start` (x, y)
    est relié par un sentier fauché, le plus court à travers la rive, s'il fait au plus POND_PATH_LONGEST cases ;
    sinon il retrouve sa rive d'avant. Rend les cases de l'herbe rase : la berge et ses sentiers, sauf leurs morceaux
    de moins de LAWN_PIECE_MIN cases, qui restent de la prairie (une humeur se voit par plaques, D20)."""
    before = zone.copy()
    ponds = np.zeros(zone.shape, dtype=bool)
    for cells in big_ponds(zone, spare):
        ponds[tuple(np.array(cells).T)] = True
    band = ponds.copy()
    for _ in range(POND_BANK_WIDTH):
        band = grow(band)
    mowable = np.isin(zone, MOWABLE) & ~blocked & ~spare
    bank = band & ~ponds & mowable
    zone[bank] = terrain.MEADOW
    walk, seen = terrain.reach(zone, start, blocked)
    for piece in terrain.islands(bank & ~seen):
        if seen[piece[0]]:
            continue                                  # déjà relié par le sentier d'un autre morceau
        path = mown_path(piece, mowable & ~ponds, seen)
        if path is None:
            cells = tuple(np.array(piece).T)
            zone[cells] = before[cells]
            bank[cells] = False
            continue
        for cell in path:
            zone[cell] = terrain.MEADOW
            bank[cell] = True
        walk = np.isin(zone, terrain.WALKABLE) & ~blocked
        spread(seen, walk, piece + path)
    for piece in terrain.islands(bank):
        if len(piece) < LAWN_PIECE_MIN:
            bank[tuple(np.array(piece).T)] = False
    return bank


SPIT_LONGEST = 3                                      # une pointe d'une case de large se retire sur cette longueur


def clear_ponds(zone, kept):
    """L'eau des étangs est nette (D86 ; Rodolphe : « clean l'intérieur des étangs, pas de terre ») : chaque touffe ou
    bout de terre que l'eau entoure devient eau, comme les pointes d'une case de large qui y avancent. `kept` : les cases
    qu'on ne touche pas ; un îlot que touche un ouvrage n'est pas isolé, il reste."""
    natural = np.isin(zone, terrain.NATURAL) & ~kept
    drowned = np.zeros(zone.shape, dtype=bool)
    for cells in terrain.islands(~np.isin(zone, terrain.WET)):
        if all(natural[cell] for cell in cells):
            drowned[tuple(np.array(cells).T)] = True
    flood(zone, drowned)
    for _ in range(SPIT_LONGEST):
        flood(zone, natural & ~np.isin(zone, terrain.WET) & (wet_sides(zone, terrain.WET) >= 3))


def wet_sides(zone, kinds):
    """Combien des 4 voisines de chaque case sont d'un de ces genres."""
    wet = np.pad(np.isin(zone, kinds), 1).astype(int)
    return wet[:-2, 1:-1] + wet[2:, 1:-1] + wet[1:-1, :-2] + wet[1:-1, 2:]


def flood(zone, cells):
    """Ces cases deviennent eau, profonde au milieu de l'eau profonde."""
    deep = wet_sides(zone, (terrain.DEEP,)) >= 2
    zone[cells] = np.where(deep, terrain.DEEP, terrain.WATER)[cells]


def grow(mask):
    """Le masque et ses 4 voisins."""
    grown = mask.copy()
    grown[1:] |= mask[:-1]
    grown[:-1] |= mask[1:]
    grown[:, 1:] |= mask[:, :-1]
    grown[:, :-1] |= mask[:, 1:]
    return grown


def mown_path(piece, mowable, seen):
    """Le sentier le plus court (4 voisins) d'un morceau de berge, cases (y, x), à une case déjà atteinte, à travers les
    cases `mowable` ; None s'il passe POND_PATH_LONGEST cases."""
    came_from = {cell: None for cell in piece}
    frontier = list(piece)
    for _ in range(POND_PATH_LONGEST + 1):
        next_frontier = []
        for y, x in frontier:
            for dy, dx in terrain.STEPS:
                cell = (y + dy, x + dx)
                if not (0 <= cell[0] < terrain.SIZE and 0 <= cell[1] < terrain.SIZE) or cell in came_from:
                    continue
                came_from[cell] = (y, x)
                if seen[cell]:
                    path, step = [], (y, x)
                    while came_from[step] is not None:
                        path.append(step)
                        step = came_from[step]
                    return path
                if mowable[cell]:
                    next_frontier.append(cell)
        frontier = next_frontier
    return None


def spread(seen, walk, cells):
    """Ajoute à `seen` les cases praticables qu'on atteint depuis `cells` (y, x)."""
    queue = [cell for cell in cells if not seen[cell]]
    for cell in queue:
        seen[cell] = True
    while queue:
        y, x = queue.pop()
        for dy, dx in terrain.STEPS:
            next_y, next_x = y + dy, x + dx
            if 0 <= next_y < terrain.SIZE and 0 <= next_x < terrain.SIZE and walk[next_y, next_x] and not seen[next_y, next_x]:
                seen[next_y, next_x] = True
                queue.append((next_y, next_x))
