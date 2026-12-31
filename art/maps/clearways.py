"""Les passages où l'on n'avance qu'en changeant sans cesse de direction (D85) : les mesurer, et les ouvrir. Le héros
marche dans quatre directions ; une bande étroite et ondulée se parcourt en « haut, droite, haut, droite ».

La mesure prend trop de temps pour chaque fabrication : `python3 -I art/maps/clearways.py` la fait une fois, sur la carte
finie, et écrit les cases à ouvrir dans marsh_openings.json, que le générateur applique (open_ways). À relancer quand le
plan change ; test_generate.test_nobody_zigzags dit quand il le faut."""
import heapq
import json
import multiprocessing
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import terrain                                        # noqa: E402

OPENINGS = pathlib.Path(__file__).resolve().parent / "marsh_openings.json"
WALK_NEAR, WALK_FAR = 14, 18                          # une quinzaine de pas : la promenade que l'on juge
TURN_COST = 2                                         # un virage vaut deux pas : le trajet le plus droit, sans grand détour
TOO_MANY_TURNS = 4.0                                  # la limite, en virages (la moitié de la carte en demande moins de 2)
CROOKED_PATCH = 6                                     # une zone tortueuse : ce nombre de cases d'un seul tenant au moins
MAX_PASSES = 12
PUDDLE_MAX = 30                                       # une mare de cette taille au plus, dans l'herbe où l'on marche, est comblée (D90)
MUD_PUDDLE_MAX = 7                                    # dans la gadoue, seulement un trou : ses mares font le lieu
FIRST_OPENED = (terrain.REEDS, terrain.WOOD)          # ce qui s'ouvre d'abord ; l'eau dormante, s'il n'y a plus que elle


def turns_from(free, start):
    """Le nombre moyen de virages du trajet le plus droit entre `start` et chaque case à une quinzaine de pas de lui.
    `free` : la carte bordée d'une rangée fermée, à plat."""
    offsets = (1, terrain.SIZE + 2, -1, -terrain.SIZE - 2)
    steps, queue = {start: 0}, [start]
    for cell in queue:
        if steps[cell] == WALK_FAR:
            continue
        for offset in offsets:
            if free[cell + offset] and cell + offset not in steps:
                steps[cell + offset] = steps[cell] + 1
                queue.append(cell + offset)
    targets = {cell for cell in queue if steps[cell] >= WALK_NEAR}
    if len(targets) < 3:                              # un recoin plus petit que la promenade
        return 0.0
    turns_to, seen = {}, set()
    heap = [(0, 0, start, heading) for heading in range(4)]
    while heap and len(turns_to) < len(targets):
        cost, turns, cell, heading = heapq.heappop(heap)
        if (cell, heading) in seen:
            continue
        seen.add((cell, heading))
        if cell in targets:
            turns_to.setdefault(cell, turns)
        for index, offset in enumerate(offsets):
            following = cell + offset
            if following in steps and (following, index) not in seen:
                turned = index != heading
                heapq.heappush(heap, (cost + 1 + TURN_COST * turned, turns + turned, following, index))
    return sum(turns_to.values()) / len(turns_to)


SHARED = {}


def share(free):
    SHARED["free"] = free


def shared_turns(start):
    return turns_from(SHARED["free"], start)


def turn_map(walk):
    """Les virages de chaque case praticable (`walk`), sur tous les processeurs."""
    free = np.pad(walk, 1).ravel().tolist()
    cells = np.argwhere(walk)
    turns = np.zeros(walk.shape)
    with multiprocessing.get_context("fork").Pool(initializer=share, initargs=(free,)) as pool:
        starts = [(int(y) + 1) * (terrain.SIZE + 2) + int(x) + 1 for y, x in cells]
        turns[tuple(cells.T)] = pool.map(shared_turns, starts, chunksize=64)
    return turns


def near_square(mask, radius):
    """Les cases à `radius` cases au plus du masque, coins compris."""
    size = 2 * radius + 1
    total = np.pad(np.pad(mask.astype(np.int32), radius), ((1, 0), (1, 0))).cumsum(0).cumsum(1)
    return total[size:, size:] - total[:-size, size:] - total[size:, :-size] + total[:-size, :-size] > 0


def read_openings():
    """Les cases à ouvrir, du fichier : une liste de suites « [y, premier x, dernier x] »."""
    openings = np.zeros((terrain.SIZE, terrain.SIZE), dtype=bool)
    if OPENINGS.exists():
        for y, first, last in json.loads(OPENINGS.read_text(encoding="utf-8"))["suites"]:
            openings[y, first:last + 1] = True
    return openings


def write_openings(openings):
    edges = np.diff(np.pad(openings.astype(int), ((0, 0), (1, 1))), axis=1)
    runs = [[y, int(first), int(last) - 1] for y in range(terrain.SIZE)
            for first, last in zip(np.nonzero(edges[y] == 1)[0], np.nonzero(edges[y] == -1)[0])]
    note = "écrit par art/maps/clearways.py (D85), ne pas retoucher à la main ; chaque suite : [y, premier x, dernier x]"
    OPENINGS.write_text(json.dumps({"generee": note, "suites": runs}, ensure_ascii=False) + "\n", encoding="utf-8")


def open_ways(zone, openings, kept):
    """Écrit dans `zone` : les roseaux, le bois et l'eau dormante de `openings` deviennent prairie, et les trous d'eau de
    PUDDLE_MAX cases au plus, dans l'herbe où l'on marche, sont rebouchés. `kept` : les cases qu'on ne touche pas."""
    zone[openings & ~kept & np.isin(zone, FIRST_OPENED + (terrain.WATER,))] = terrain.MEADOW
    wet = np.isin(zone, terrain.WET)
    for cells in terrain.islands(wet):
        rim = {(y + dy, x + dx) for y, x in cells for dy, dx in terrain.STEPS} - set(cells) if len(cells) <= PUDDLE_MAX else ()
        rim = [zone[cell] for cell in rim if 0 <= min(cell) and max(cell) < terrain.SIZE]
        dry = [kind for kind in rim if kind in (terrain.MEADOW, terrain.TALL_GRASS, terrain.MUD, terrain.PATH)]
        if len(dry) * 2 > len(rim) and not any(kept[cell] for cell in cells):      # un trou de la roselière reste (D23)
            mud = sum(kind == terrain.MUD for kind in dry) * 2 > len(rim)
            if mud and len(cells) > MUD_PUDDLE_MAX:
                continue
            for cell in cells:
                zone[cell] = terrain.MUD if mud else terrain.MEADOW


def walkable(result):
    """Où l'on marche sur la carte finie : le dessous des tours de porte compris (D36)."""
    walk = np.isin(result["zone"], terrain.WALKABLE) & ~result["decor_blocked"]
    for x, y in result["map"]["underTowers"]:
        walk[y, x] = True
    return walk


def widen(turns, zone, openings, fixed, walk):
    """Ajoute à `openings` les cases où l'on tourne trop et, contre elles, les creux des marches : une case fermée qui
    touche par deux côtés à angle droit une case où l'on marche. Les roseaux et le bois d'abord ; l'eau dormante là où il
    n'y a pas de creux de roseaux. S'il n'y a aucun creux, tout le tour s'ouvre. Rend le nombre de cases tortueuses."""
    crooked = turns >= TOO_MANY_TURNS
    ground = np.pad(walk | openings & ~fixed, 1)
    across, along = ground[1:-1, :-2] | ground[1:-1, 2:], ground[:-2, 1:-1] | ground[2:, 1:-1]
    notch = across & along & ~ground[1:-1, 1:-1] & ~fixed & near_square(crooked, 1)
    opened = np.zeros_like(notch)
    for kinds in (FIRST_OPENED, (terrain.WATER,)):
        opened |= notch & np.isin(zone, kinds) & near_square(crooked & ~near_square(opened, 1), 1)
    stuck = crooked & ~near_square(opened, 1)
    for kinds in (FIRST_OPENED, (terrain.WATER,)):
        opened |= near_square(stuck, 1) & ~fixed & np.isin(zone, kinds)
        stuck &= ~near_square(opened, 1)
    openings |= opened | crooked & (np.isin(zone, terrain.NATURAL) | (zone == terrain.GARDEN))
    openings |= near_square(stuck, 2) & (zone == terrain.GARDEN)      # au potager, seuls les objets s'écartent
    return int(crooked.sum())


def main():
    import generate                                   # ici seulement : le générateur lit ce module
    import marsh_plan
    openings = np.zeros((terrain.SIZE, terrain.SIZE), dtype=bool)
    for number in range(MAX_PASSES):
        write_openings(openings)
        result = generate.build(marsh_plan)
        before = openings.copy()
        walk = walkable(result)
        crooked = widen(turn_map(walk), result["zone"], openings, result["kept"], walk)
        print(f"passe {number + 1} : {crooked} cases tortueuses", flush=True)
        if (openings == before).all():
            return                                    # plus rien à ouvrir ; ce qui reste est jugé par le test (CROOKED_PATCH)


if __name__ == "__main__":
    main()
