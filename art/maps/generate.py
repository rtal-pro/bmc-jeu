"""Le générateur du marais audomarois (D19) : il lit le plan de masse (marsh_plan.py) et écrit la carte fine de
200 × 200 cases dans la grammaire du jeu (D1 : grille de lettres, légende, objets, zones de pêche).
Sorties : art/out/maps/marsh.json (lu par la page, bloc « map-data »), marsh.png (l'image du plan, 5 points par case),
marsh-stats.json (les parts, les comptes, les mesures). Déterministe : le même plan donne la même carte, octet pour
octet. Usage : python3 -I art/maps/generate.py"""
import json
import pathlib
import sys

import numpy as np

MAPS = pathlib.Path(__file__).resolve().parent
ROOT = MAPS.parent.parent
sys.path.insert(0, str(MAPS))
sys.path.insert(0, str(MAPS.parent))
import clearways                                      # noqa: E402  (les passages sans zigzag, D85)
import flora                                          # noqa: E402
import marsh_plan                                     # noqa: E402
import ramparts                                       # noqa: E402
import wall_dressing                                  # noqa: E402
import piece_index                                    # noqa: E402
import shores                                        # noqa: E402
import soils as soil_rules                            # noqa: E402
import terrain                                        # noqa: E402
import town                                           # noqa: E402
sys.path.insert(0, str(ROOT / "maquettes/zonage-marais"))
import cachettes                                      # noqa: E402
import habitats                                       # noqa: E402
import glade                                          # noqa: E402
import marsh_interiors                                # noqa: E402
import objects as object_rules                        # noqa: E402  (objects : la liste des objets de la carte)
import landmarks                                      # noqa: E402  (les repères des habitants, lot 9, D35)
import waters                                         # noqa: E402
from terrain import (BOARDWALK, CANAL, DEEP, FLOWERS, FOUNTAIN, GARDEN, MEADOW, MUD, NATURAL, PATH, RAMPART, REEDS,  # noqa: E402
                     SIZE, STEPS, STREET, TALL_GRASS, WALKABLE, WATER, WET, WOOD)

OUT = ROOT / "art" / "out" / "maps"
# Les cartes fabriquées et le fichier de chacune : la liste unique, lue aussi par l'assembleur et le rejeu.
MAP_FILES = json.loads((ROOT / "levels/marsh/level.json").read_text(encoding="utf-8"))["maps"]
GENERATED = "Carte générée par art/maps/generate.py depuis art/maps/marsh_plan.py : ne pas la modifier ; retoucher le plan, puis relancer."
PIECE_INDEX = ROOT / "src" / "da" / "pieces_index.js"
SOUTH = 0                                             # le sens « sud » du jeu (src/core/types.js, SUD)
CLEARING = 3                                          # les abords dégagés d'une petite construction, en cases (D23)

# La grille du jeu : chaque genre de case a sa lettre et son entrée de légende ; son sol vient de soils.py (lot 2),
# et une lettre de plus est prise pour chaque genre qui a plusieurs sols (ALPHABET). Le décor de la légende est celui
# du genre (levels/marsh/tileset.js) ; la flore et les ouvrages posés case par case sont dans la couche de décors (D22,
# flora.py). La roselière est de l'eau où pousse un décor qui bloque ; un ponton est un décor « pont » posé sur l'eau.
# L'eau est à l'étage 1, la terre à l'étage 3 : les berges ont leur relief (cahier, règle 6).
LEGEND = {
    MEADOW: ("m", {"sol": "opal_grass", "etage": 3}),
    TALL_GRASS: ("h", {"sol": "opal_grass", "decor": "marsh_tall_grass", "etage": 3}),
    REEDS: ("r", {"sol": "eau", "decor": "marsh_reeds", "etage": 1}),
    WOOD: ("b", {"sol": "opal_grass", "decor": "marsh_grey_willow", "etage": 3}),
    WATER: ("~", {"sol": "eau", "etage": 1}),
    DEEP: ("#", {"sol": "eau_profonde", "etage": 1}),
    CANAL: ("c", {"sol": "eau", "etage": 1}),
    MUD: ("g", {"sol": "opal_sand", "etage": 3}),
    FLOWERS: ("f", {"sol": "opal_grass", "etage": 3}),
    GARDEN: ("j", {"sol": "opal_path", "etage": 3}),
    PATH: ("p", {"sol": "opal_path", "etage": 3}),
    BOARDWALK: ("|", {"sol": "eau", "decor": "marsh_pier", "etage": 1}),
    STREET: ("q", {"sol": "cobble_square", "etage": 3}),
    RAMPART: ("C", {"sol": "opal_rock", "etage": 3}),
    FOUNTAIN: ("o", {"sol": "eau", "etage": 1}),
}
ALPHABET = "ABDEFGHIJKLMNOPQRSTUVWXYZadeiklnstuvwxyz0123456789+*=%&@$!?:;<>^_"
FOUNTAIN_RIM, FOUNTAIN_VASQUE = "marsh_fountain_rim", "marsh_fountain_vasque"   # art/pieces/marsh_fountain.py


def grid_legend(zone, soils):
    """La grille de lettres et sa légende : une lettre par couple (genre, sol), celle du genre pour son premier sol
    rencontré dans l'ordre de lecture, une lettre d'ALPHABET pour les suivants. Rend (grille, légende, genre de
    chaque lettre)."""
    letters, spare = {}, iter(ALPHABET)
    used = {letter for letter, _ in LEGEND.values()}
    pairs = list(dict.fromkeys(zip(zone.ravel().tolist(), soils.ravel().tolist())))
    for kind, soil in pairs:
        base_letter, _ = LEGEND[kind]
        if base_letter not in letters.values():
            letters[(kind, soil)] = base_letter
        else:
            letter = next(spare)
            while letter in used:
                letter = next(spare)
            letters[(kind, soil)] = letter
    legend = {letters[(kind, soil)]: {**LEGEND[kind][1], "sol": soil} for kind, soil in pairs}
    grid = ["".join(letters[(kind, soil)] for kind, soil in zip(kinds, row_soils))
            for kinds, row_soils in zip(zone.tolist(), soils.tolist())]
    return grid, dict(sorted(legend.items())), {letter: kind for (kind, _), letter in letters.items()}


def with_decor(grid, legend, letter_kinds, x, y, decor):
    """Pose un décor sur une seule case : sa lettre devient une lettre neuve, du même genre, dont l'entrée de légende
    est celle de la case et ce décor (la vasque de la fontaine sur l'eau du centre du bassin). Rend la légende triée."""
    old = grid[y][x]
    letter = next(spare for spare in ALPHABET if spare not in legend)
    legend[letter], letter_kinds[letter] = {**legend[old], "decor": decor}, letter_kinds[old]
    grid[y] = grid[y][:x] + letter + grid[y][x + 1:]
    return dict(sorted(legend.items()))


def fountain_rim(plan, sizes):
    """La margelle et la rosace de la fontaine : un tapis centré sur le bassin, de la taille de sa pièce."""
    fountain_x, fountain_y, _ = plan.FOUNTAIN
    width, height = (int(side) for side in sizes[FOUNTAIN_RIM])
    return {"genre": "tapis", "motif": FOUNTAIN_RIM, "x": fountain_x - width // 2, "y": fountain_y - height // 2,
            "l": width, "h": height}
RING = ((-1, -1), (0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0))


def piece_sizes():
    return {entry["nom"]: (entry["l"], entry["h"]) for entry in piece_index.read(PIECE_INDEX) if "nom" in entry}


def can_block(walk, x, y):
    """Bloquer la case (x, y) ne coupe aucun passage : ses voisins praticables restent reliés autour d'elle."""
    around = [0 <= x + dx < SIZE and 0 <= y + dy < SIZE and bool(walk[y + dy, x + dx]) for dx, dy in RING]
    sides = [index for index in (1, 3, 5, 7) if around[index]]
    if not sides:
        return False
    groups, group = {}, 0
    for start in range(8):
        if not around[start] or start in groups:
            continue
        group += 1
        stack = [start]
        while stack:
            index = stack.pop()
            if index in groups:
                continue
            groups[index] = group
            for neighbour in ((index + 1) % 8, (index - 1) % 8):
                # deux cases voisines dans l'anneau se touchent par un côté, sauf coin contre coin
                if around[neighbour] and neighbour not in groups and (index % 2 == 1 or neighbour % 2 == 1):
                    stack.append(neighbour)
    return len({groups[index] for index in sides}) == 1


def kept_clear(plan, zone, route_cells, start, things):
    """Les cases qu'aucune plante ne prend : les passages (chemins, rues, pontons, routes), le départ, chaque lieu et
    son pourtour, et devant la porte de chaque bâtiment et de chaque construction, son seuil élargi (trois cases de
    front sur deux de profondeur). Le panneau est un objet : il garde sa case lui-même."""
    clear = route_cells | np.isin(zone, (PATH, STREET, BOARDWALK))
    clear[start[1], start[0]] = True
    for _, place_x, place_y, _, _ in plan.PLACES:
        clear[max(0, place_y - 1):place_y + 2, max(0, place_x - 1):place_x + 2] = True
    for thing in things:
        door_x, front_y = thing["x"] + thing["l"] // 2, thing["y"] + thing["h"]
        clear[front_y:min(SIZE, front_y + 2), max(0, door_x - 1):door_x + 2] = True
    return clear


def clear_around(zone, constructions, blocked):
    """Les abords dégagés de chaque petite construction (D23 ; Rodolphe : « autour des maisons, tu peux pas avoir
    autant de roseaux et de blocages » ; « leurs fondations doivent être bordées par au moins un petit peu d'herbe »).
    Son pied (une case) est une pelouse : la gadoue, le bois, les hautes herbes, les fleurs, les roseaux y deviennent
    prairie, la terre du potager reste au potager (en pelouse, comme le dessous de l'abri, D24). Sa clairière gagne de là, sans passer l'eau, jusqu'à CLEARING cases :
    les roseaux et le bois y deviennent prairie. Rend (la clairière, qu'aucune plante ne prend ; ses pelouses)."""
    clearing = np.zeros((SIZE, SIZE), dtype=bool)
    skirt = np.zeros((SIZE, SIZE), dtype=bool)
    footprints = np.zeros((SIZE, SIZE), dtype=bool)
    for thing in constructions:
        x, y, width, depth = thing["x"], thing["y"], thing["l"], thing["h"]
        footprints[y:y + depth, x:x + width] = True
        clearing[max(0, y - CLEARING):y + depth + CLEARING, max(0, x - CLEARING):x + width + CLEARING] = True
        skirt[max(0, y - 1):y + depth + 1, max(0, x - 1):x + width + 1] = True
    # Sur l'îlot fleuri, la tonnelle (lot 7, D32) garde ses fleurs : une pelouse fauchée l'émiettait (test_moods_are_patches).
    skirt &= ~blocked & np.isin(zone, NATURAL + (GARDEN,)) & (zone != FLOWERS)
    cleared = skirt.copy()
    for _ in range(CLEARING - 1):                     # de proche en proche : un fossé, un potager arrêtent la clairière
        cleared |= soil_rules.near_four(cleared, 1) & clearing & ~blocked & ~np.isin(zone, WET + (GARDEN,))
    zone[skirt & (zone != GARDEN)] = MEADOW
    zone[cleared & np.isin(zone, (REEDS, WOOD))] = MEADOW
    # Sous l'abri d'un potager aussi, de l'herbe : la terre coupée net (D24) ne doit pas paraître au bord du dessin.
    lawns = (cleared | footprints & (zone == GARDEN)) & np.isin(zone, (MEADOW, GARDEN))
    return cleared & ~np.isin(zone, (PATH, STREET, BOARDWALK, RAMPART)), lawns


def mark(blocked, thing):
    blocked[thing["y"]:thing["y"] + thing["h"], thing["x"]:thing["x"] + thing["l"]] = True


FORD = 3                                              # un passage de cette longueur au plus se fait à pied sec


def link_secret_islets(zone, start, blocked):
    """Chaque grand îlot (30 cases et plus) qu'aucun chemin ne touche reçoit une passerelle en L vers la terre atteinte
    la plus proche, s'il en est à 18 cases au plus : il devient un îlot secret. Les petits restent des touffes."""
    walk, seen = terrain.reach(zone, start, blocked)
    islets = []
    reached = np.argwhere(seen & ~soil_rules.near_four(zone == BOARDWALK, 2))   # une terre, loin des ouvrages
    for cells in terrain.islands(walk & ~seen):
        if len(cells) < 30:
            break
        cells_array = np.array(cells)
        targets = reached[::7]
        gaps = np.abs(cells_array[:, None, :] - targets[None, :, :]).sum(axis=2)
        best_cell, best_target = np.unravel_index(np.argmin(gaps), gaps.shape)
        (islet_y, islet_x), (target_y, target_x) = cells_array[best_cell], targets[best_target]
        if gaps[best_cell, best_target] > 18:
            continue
        # La passerelle a 2 cases de large, comme tout platelage, et elle est d'un seul tenant de sa première à sa
        # dernière case d'eau ; elle ne frôle aucun autre ouvrage (D23).
        lanes = [[(int(islet_y) + lane, x) for x in range(min(islet_x, target_x), max(islet_x, target_x) + 2)] for lane in (0, 1)]
        lanes += [[(y, int(target_x) + lane) for y in range(min(islet_y, target_y), max(islet_y, target_y) + 2)] for lane in (0, 1)]
        span = [cell for lane in lanes for cell in lane]
        if any(not (0 <= y < SIZE and 0 <= x < SIZE) for y, x in span):
            continue
        if any(zone[y, x] in (RAMPART, FOUNTAIN, WOOD) or blocked[y, x] for y, x in span):
            continue
        others = soil_rules.near_four(zone == BOARDWALK, 1)
        if any(others[cell] for cell in span):
            continue
        # Les deux files d'un tronçon commencent et finissent ensemble, sur l'eau lue avant de poser le premier tronçon ;
        # un tronçon d'une seule case en long en prend deux (il serait plus étroit que large).
        stretches = []
        for leg in (lanes[:2], lanes[2:]):
            wet = [index for lane in leg for index, cell in enumerate(lane) if zone[cell] not in WALKABLE]
            if wet:
                first, last = min(wet), max(wet)
                if first == last:
                    first, last = (first, last + 1) if last + 1 < len(leg[0]) else (first - 1, last)
                stretches += [(cell, last - first < FORD) for lane in leg for cell in lane[first:last + 1]]
        for (y, x), short in stretches:
            if zone[y, x] not in (PATH, STREET, GARDEN):
                zone[y, x] = MEADOW if short and zone[y, x] != CANAL else BOARDWALK      # pas trois planches seules (D90)
        walk, seen = terrain.reach(zone, start, blocked)
        reached = np.argwhere(seen & ~soil_rules.near_four(zone == BOARDWALK, 2))
        if any(zone[y, x] in (GARDEN, FLOWERS) for y, x in cells):
            continue                                           # un potager ou l'îlot fleuri : relié, pas secret
        centre = cells_array.mean(axis=0)
        middle = cells_array[np.argmin(np.abs(cells_array - centre).sum(axis=1))]
        islets.append((int(middle[1]), int(middle[0])))
    # Ce qui reste hors d'atteinte : les touffes deviennent roselière, un bout de ponton qui ne mène nulle part, eau.
    walk, seen = terrain.reach(zone, start, blocked)
    lost = walk & ~seen
    zone[lost & (zone == BOARDWALK)] = WATER
    zone[lost & np.isin(zone, (MEADOW, TALL_GRASS, MUD, FLOWERS, PATH))] = REEDS
    return islets


def window_full(mask, height, width):
    """Pour chaque coin haut-gauche (y, x), vrai si le rectangle height × width qui en part est plein dans `mask`."""
    summed = np.pad(mask.astype(int), ((1, 0), (1, 0))).cumsum(axis=0).cumsum(axis=1)
    window = summed[height:, width:] - summed[:-height, width:] - summed[height:, :-width] + summed[:-height, :-width]
    return window == height * width


def place_constructions(plan, zone, start, blocked, islets, route_cells):
    """Chaque petite construction se pose au plus près de son point voulu : un moulin ou une cabane sur la prairie ou
    la gadoue, un abri dans un coin de son potager, contre le fossé (le potager est une île ; D23, Rodolphe : « la
    maison posée sur le potager, ça n'a pas vraiment de sens » : clear_around lui met un liseré d'herbe) ; jamais sur un chemin, à 6 cases au moins de la précédente,
    jamais sur le cœur d'un îlot secret (sa trouvaille y viendra, lot 8), ni sur le pourtour d'un lieu (2 cases : le
    repère d'un lieu se tient à côté de lui). Une place n'est prise que si l'on atteint encore, après elle, toutes les
    cases qu'on atteignait (moins les siennes) et le devant de sa porte. Emprise : celle de sa pièce, au plan (D32)."""
    _, seen = terrain.reach(zone, start, blocked)
    near_places = np.zeros((SIZE, SIZE), dtype=bool)
    for _, place_x, place_y, _, _ in plan.PLACES:
        near_places[max(0, place_y - 2):place_y + 3, max(0, place_x - 2):place_x + 3] = True
    open_ground = seen & np.isin(zone, (MEADOW, MUD)) & ~blocked & ~route_cells & ~near_places
    grounds = {kind: open_ground.copy() for kind in ("moulin", "cabane")}
    # Un repère se pose aussi sur la prairie fleurie ou l'herbe haute : l'îlot fleuri (lieu C) n'a guère qu'elles.
    grounds["repere"] = open_ground | seen & np.isin(zone, (FLOWERS, TALL_GRASS)) & ~blocked & ~route_cells & ~near_places
    # Au potager, un chemin qui le traverse redevient terre cultivée : l'abri s'y pose si le passage reste ouvert
    # (la règle d'accès plus bas), jamais devant le débouché d'une levée de terre (D24).
    grounds["abri"] = seen & (zone == GARDEN) & ~blocked & ~soil_rules.near_four(np.isin(zone, (PATH, BOARDWALK)), 1)
    for islet_x, islet_y in islets:
        for ground in grounds.values():
            ground[max(islet_y - 3, 0):islet_y + 4, max(islet_x - 3, 0):islet_x + 4] = False
    placed = []
    for kind, piece, wanted_x, wanted_y, name in plan.CONSTRUCTIONS:
        width, depth = plan.CONSTRUCTION_PIECES[piece]
        corners = np.argwhere(window_full(grounds[kind], depth, width))
        corners = corners[(corners[:, 0] + depth < SIZE - 1)]
        if not len(corners):
            continue
        gaps = np.abs(corners + [depth / 2, width / 2] - [wanted_y, wanted_x]).sum(axis=1)
        if kind == "abri":                            # un abri : dans l'un des quatre coins de son potager
            rows, columns = np.nonzero(terrain.garden_masks((wanted_x, wanted_y))[1])
            nooks = {(rows.min(), columns.min()), (rows.min(), columns.max() + 1 - width),
                     (rows.max() + 1 - depth, columns.min()), (rows.max() + 1 - depth, columns.max() + 1 - width)}
            in_nook = np.array([(int(row), int(column)) in nooks for row, column in corners], dtype=bool)
            corners, gaps = corners[in_nook], gaps[in_nook]
        for best in corners[np.argsort(gaps, kind="stable")][:80]:
            trial = blocked.copy()
            trial[best[0]:best[0] + depth, best[1]:best[1] + width] = True
            _, seen_after = terrain.reach(zone, start, trial)
            if seen_after.sum() == seen.sum() - width * depth and seen_after[best[0] + depth, best[1] + width // 2]:
                break
        else:
            continue
        thing = {"genre": "batiment", "motif": piece, "x": int(best[1]), "y": int(best[0]), "l": width, "h": depth,
                 "name": name, "kind": kind,
                 "moved": int(abs(best[1] + width / 2 - wanted_x) + abs(best[0] + depth / 2 - wanted_y))}
        mark(blocked, thing)
        seen = seen_after
        for ground in grounds.values():
            ground[max(best[0] - 6, 0):best[0] + depth + 6, max(best[1] - 6, 0):best[1] + width + 6] = False
        placed.append(thing)
    return placed


def place_sign(zone, blocked, seen, route_cells, candidates, text):
    """Un panneau sur la première case candidate libre, hors des chemins, qu'on approche et qui ne coupe rien."""
    walk = np.isin(zone, WALKABLE) & ~blocked
    for x, y in candidates:
        if not (0 < x < SIZE - 1 and 0 < y < SIZE - 1) or not walk[y, x] or zone[y, x] in (PATH, BOARDWALK) or route_cells[y, x]:
            continue
        if not any(seen[y + dy, x + dx] and walk[y + dy, x + dx] for dx, dy in STEPS) or not can_block(walk, x, y):
            continue
        blocked[y, x] = True
        return {"genre": "panneau", "x": int(x), "y": int(y), "texte": text}
    return None


def front_candidates(thing):
    x, y, width, depth = thing["x"], thing["y"], thing["l"], thing["h"]
    door = thing["door"][0] if "door" in thing else x + width // 2
    return [(x - 1, y + depth - 1), (x + width, y + depth - 1), (x - 1, y + depth), (x + width, y + depth),
            (door - 2, y + depth), (door + 2, y + depth), (door - 2, y + depth + 1), (door + 2, y + depth + 1)]


BOAT = "marsh_bacove"                                 # la barque noire à fond plat des maraîchers (marsh_piers.py)
BOAT_LENGTH = 3


def moor_boat(zone, blocked, near_x, near_y, against=None):
    """Une bacôve (3 × 1 cases) sur l'eau libre, contre un ponton ou une rive, au plus près du point donné ; avec
    `against` (des cases (x, y)), contre l'une d'elles : la plate-forme d'un ponton de pêche."""
    best = None
    for y in range(near_y - 4, near_y + 5):
        for x in range(near_x - 4, near_x + 4):
            if not (1 <= x < SIZE - BOAT_LENGTH and 1 <= y < SIZE - 1):
                continue
            if not all(zone[y, x + dx] in (WATER, DEEP, CANAL) and not blocked[y, x + dx] for dx in range(BOAT_LENGTH)):
                continue
            touches = any((x + dx, y + dy) in against if against else zone[y + dy, x + dx] in WALKABLE
                          for dx in range(-1, BOAT_LENGTH + 1) for dy in (-1, 0, 1))
            gap = abs(x - near_x) + abs(y - near_y)
            if touches and (best is None or gap < best[0]):
                best = (gap, x, y)
    if best is None:
        return None
    boat = {"genre": "meuble", "motif": BOAT, "x": best[1], "y": best[2], "l": BOAT_LENGTH, "h": 1}
    mark(blocked, boat)
    return boat


def fishing_zones(plan):
    """Les zones de pêche : les canaux, par bandes de 8 cases qui suivent leur milieu ; tout le reste de l'eau est
    « le marais ». Le courant n'y est pas : il est écrit case par case dans la grille des courants (D21)."""
    zones = []
    for number, canal in enumerate(plan.CANALS):
        along = [point[0] if canal["axis"] == "we" else point[1] for point in canal["points"]]
        across = [point[1] if canal["axis"] == "we" else point[0] for point in canal["points"]]
        rects = []
        for strip in range(int(min(along)), int(max(along)) + 1, 8):
            middle = round(float(np.interp(strip + 4, along, across)))
            length = min(8, int(max(along)) + 1 - strip)
            rects.append({"x": strip, "y": middle - 3, "l": length, "h": 7} if canal["axis"] == "we"
                         else {"x": middle - 3, "y": strip, "l": 7, "h": length})
        zones.append({"id": f"canal-{number + 1}", "nom": canal["name"], "liste": "marais-canal",
                      "rects": rects})
    zones.append({"id": "marsh", "nom": "Le marais", "liste": "marais", "rects": [{"x": 0, "y": 0, "l": SIZE, "h": SIZE}]})
    return zones


def build(plan):
    """La carte fine, et tout ce que les tests et l'image du plan en relisent."""
    sizes = piece_sizes()
    zone = terrain.natural_layer(plan.COARSE)
    for canal in plan.CANALS:
        terrain.stamp_canal(zone, canal)
    canal_trace = zone == CANAL
    for centre in plan.GARDENS:
        ring, beds = terrain.garden_masks(centre)
        zone[ring] = CANAL
        zone[beds] = GARDEN
    canal_mask = zone == CANAL
    wet = np.isin(zone, WET + (REEDS, MUD)).astype(float)
    routes, route_cells = [], np.zeros((SIZE, SIZE), dtype=bool)
    for name, width, kind, points in plan.ROUTES:
        curve = terrain.route_curve(points, kind, wet)
        cells = list(terrain.lay_route(zone, canal_mask, width, kind, curve))
        for x, y in cells:
            route_cells[y, x] = True
        routes.append({"name": name, "width": width, "kind": kind, "curve": curve.round(3).tolist()})
    garden_lawns = np.zeros((SIZE, SIZE), dtype=bool)
    for centre in plan.GARDENS:                       # D24 : le fossé nu et ses levées de terre, l'allée, la berge
        ring, beds = terrain.garden_masks(centre)
        verge, bank = terrain.garden_edges(centre)
        causeways = terrain.garden_causeways(zone, centre)
        zone[ring] = CANAL
        zone[causeways] = PATH
        route_cells[ring] = causeways[ring]
        zone[beds] = GARDEN
        route_cells[beds] = False                     # le chemin qui traverse le potager y redevient terre cultivée
        zone[bank & np.isin(zone, NATURAL + (WATER, DEEP))] = MEADOW
        garden_lawns |= verge | (bank & (zone == MEADOW))
    towers, gates, enclosure = terrain.build_enclosure(zone, plan.WALL_RECTS, plan.MOAT, plan.SQUARE, plan.FOUNTAIN)
    terrain.widen_route_corners(zone, route_cells, enclosure | (zone == RAMPART))
    moat_water = terrain.rounded_box(plan.MOAT) & ~enclosure
    towpath = np.zeros((SIZE, SIZE), dtype=bool)
    for canal in plan.CANALS:
        towpath |= shores.lay_towpath(zone, canal, moat_water)
    blocked = np.zeros((SIZE, SIZE), dtype=bool)
    entries = {entry["nom"]: entry for entry in piece_index.read(PIECE_INDEX) if "nom" in entry}
    front = ramparts.enclosure_front(zone, plan.WALL_RECTS, towers, gates, entries)   # l'enceinte (lot 5, D25)
    blocked |= front.hidden | front.roofed   # D36 : le dessous des tours de porte s'ouvre à la fin (ramparts.lay) ; la
                                             # génération, et son hasard, n'en voient rien
    buildings = town.place_buildings(plan, blocked)   # la ville du lot 6 (D31) : ses bâtiments, ses rues, ses jardins
    town_lawns = town.lay_town(zone, plan, buildings, enclosure)
    home = next(thing for thing in buildings if thing["name"] == plan.START_BUILDING)
    start = (home["door"][0], home["door"][1] + 1)    # devant la porte de la maison de Quinquin
    jetties = terrain.lay_jetties(zone, plan.JETTY_TARGETS, terrain.reach(zone, start, blocked)[1])
    islets = link_secret_islets(zone, start, blocked)
    constructions = place_constructions(plan, zone, start, blocked, islets, route_cells)
    # L'herbe haute pousse par plaques dans la prairie, jamais au bord d'un chemin.
    beside_path = np.zeros((SIZE, SIZE), dtype=bool)
    for dy, dx in STEPS + ((0, 0),):
        beside_path |= np.roll(np.roll(np.isin(zone, (PATH, BOARDWALK, STREET)), dy, axis=0), dx, axis=1)
    clearings, house_lawns = clear_around(zone, constructions, blocked)
    pond_banks = shores.lay_pond_banks(zone, moat_water, blocked, start)     # la berge fauchée des grandes mares (D23)
    flora.open_reedbeds(zone)                         # des trous d'eau, un chenal le long des platelages (avis 17)
    # On n'avance plus en zigzag entre l'eau et les roseaux (D85) ; les canaux, les douves, les ouvrages et leurs bords restent.
    kept = blocked | moat_water | enclosure | ~np.isin(zone, NATURAL + (WATER,)) | soil_rules.near_four(zone == BOARDWALK, 1)
    openings = clearways.read_openings()
    clearways.open_ways(zone, openings, kept)
    shores.clear_ponds(zone, kept)                    # ni touffe ni bout de terre au milieu des étangs (D86)
    walk, seen = terrain.reach(zone, start, blocked)
    zone[walk & ~seen & ~kept] = REEDS                # un bout d'ouverture que rien ne relie redevient roselière
    ponds = np.zeros((SIZE, SIZE), dtype=bool)
    for cells in shores.big_ponds(zone, moat_water):
        ponds[tuple(np.array(cells).T)] = True
    pond_edge = soil_rules.near_four(ponds, shores.POND_BANK_WIDTH)      # la rive nettoyée se longe encore (D23, D86)
    may_block = lambda walk, x, y: not openings[y, x] and can_block(walk, x, y)      # ni plante ni objet n'y barre la route
    may_root = lambda walk, x, y: not pond_edge[y, x] and may_block(walk, x, y)           # au bord d'un étang, un objet, pas une plante
    lawns = towpath | pond_banks | house_lawns | town_lawns | garden_lawns & np.isin(zone, (MEADOW, GARDEN))
    zone[(zone == MEADOW) & (terrain.smooth_noise(3, 21) > 0.66) & ~beside_path & ~blocked & ~lawns & ~clearings] = TALL_GRASS
    _, seen = terrain.reach(zone, start, blocked)
    signs = []
    # Jamais au pied des remparts : un panneau y boucherait le tour de ville, d'une case de large à côté d'une maison
    # proche du mur (D31, test_town_walks_around_inside_its_walls).
    wall_foot = soil_rules.near(zone == RAMPART, town.RAMPART_MARGIN)
    for thing in buildings + constructions:
        candidates = [(x, y) for x, y in front_candidates(thing) if 0 <= x < SIZE and 0 <= y < SIZE and not wall_foot[y, x]]
        sign = place_sign(zone, blocked, seen, route_cells, candidates, [f"{thing['name']}."])
        if sign:
            signs.append(sign)
    # Le panneau de la sortie : au bord de la route, au plus près du lieu « sortie » du plan.
    exit_x, exit_y = next((x, y) for _, x, y, _, kind in plan.PLACES if kind == "sortie")
    near_exit = sorted(((x, y) for x in range(exit_x - 8, exit_x + 9) for y in range(exit_y - 8, exit_y + 9)),
                       key=lambda cell: (abs(cell[0] - exit_x) + abs(cell[1] - exit_y), cell[1], cell[0]))
    exit_sign = place_sign(zone, blocked, seen, route_cells, near_exit,
                           ["Vers la Côte d'Opale.", "(La route n'est pas encore faite : l'Atelier y mène.)"])
    # Une bacôve amarrée contre la plate-forme de chaque ponton de pêche (plan du lot 4 bis, T27), une au fossé d'un
    # potager sur deux.
    boats = [moor_boat(zone, blocked, end_x, end_y, set(terrain.jetty_platform(end_x, end_y, step_x, step_y)))
             for end_x, end_y, step_x, step_y in jetties]
    boats += [moor_boat(zone, blocked, garden_x - 7, garden_y) for garden_x, garden_y in plan.GARDENS[::2]]
    places = []
    for letter, place_x, place_y, name, kind in plan.PLACES:
        places.append({"genre": "lieu", "x": place_x, "y": place_y, "nom": name, "lettre": letter, "sorte": kind})
    objects = [{"genre": "depart", "x": start[0], "y": start[1], "dir": SOUTH}]
    objects += [{key: thing[key] for key in ("genre", "motif", "x", "y", "l", "h")} for thing in buildings + constructions]
    objects += town.doors(buildings + town.rooms_of(plan, constructions)) + signs + ([exit_sign] if exit_sign else []) + [boat for boat in boats if boat] + places
    objects += [fountain_rim(plan, sizes)] + front.vaults
    soils = soil_rules.lay_soils(zone, plan, route_cells, gates, lawns)
    spring = waters.lay_waters(zone, plan, soils, canal_trace, moat_water)
    great_tree = glade.host_of(constructions)          # la clairière du grand arbre (D58)
    if great_tree:
        zone[glade.lay_ground(soils, great_tree) & (zone == MEADOW)] = PATH      # le parvis est un chemin
    grid, legend, letter_kinds = grid_legend(zone, soils)
    legend = with_decor(grid, legend, letter_kinds, plan.FOUNTAIN[0], plan.FOUNTAIN[1], FOUNTAIN_VASQUE)
    # Un pont : des planches sur un canal ou les douves, seules entre leurs culées de terre ; celles d'un platelage qui
    # passe le canal restent platelage, d'un seul tenant (D23 : aucun ouvrage n'en touche un autre).
    water_boards = (zone == BOARDWALK) & (canal_trace | moat_water)
    beside_boards = soil_rules.near_four((zone == BOARDWALK) & ~water_boards, 1)
    bridges = [cells for cells in terrain.islands(water_boards)
               if len(cells) >= 4 and not any(beside_boards[cell] for cell in cells)]
    # La flore et les ouvrages, case par case (D22) : jamais sur un passage, ni devant une porte, un lieu, le départ.
    walk = np.isin(zone, WALKABLE) & ~blocked
    clear = kept_clear(plan, zone, route_cells, start, buildings + constructions) | lawns | clearings | front.clear
    decors = flora.place_flora(zone, soils, walk, clear, may_root, front.footing, openings)
    east_west = flora.board_directions(zone, jetties, bridges)
    flora.lay_works(decors, zone, bridges, jetties, east_west)
    for sluice_x, sluice_y, sluice in waters.sluices(plan):          # les vannes à volant (lot 7, D32)
        decors[sluice_y, sluice_x] = sluice
    wreck = waters.wreck_cell(zone, plan)                             # l'épave sous les nénuphars (coin G, D32)
    if wreck:
        decors[wreck[1], wreck[0]] = plan.WRECK
        for lone in (cells for cells in terrain.islands(np.isin(decors, flora.LILIES)) if len(cells) == 1):
            decors[lone[0]] = ""                      # l'herbier que l'épave coupe ne laisse pas un nénuphar seul (D23)
    ramparts.lay(decors, front, zone)
    town.plant_trees(decors, town_lawns, buildings, may_block, walk)
    wall_dressing.lay(decors, front, zone, blocked)   # le lierre et les fissures des faces (D29, tâche 40)
    # Le foisonnement (lot 8, D33) : les objets posés par scènes, puis aucun écran vide. Ni sur un passage, ni devant
    # une porte, un lieu, le départ, un panneau ou une barque, ni au pied des remparts, ni au cœur d'un îlot secret ;
    # aux abords d'une construction et sur les berges, seulement ce qui se traverse (objects.kept_walkable). La
    # fontaine compte pour une construction.
    things = buildings + constructions
    barred = kept_clear(plan, np.zeros_like(zone), np.zeros_like(route_cells), start, things) | route_cells
    barred |= np.isin(zone, (PATH, BOARDWALK)) | front.clear | front.footing | wall_foot
    shown = np.isin(decors, object_rules.COUNTED_DECORS + (plan.WRECK,) + tuple(plan.SLUICE_PIECES.values()))
    shown |= zone == FOUNTAIN
    shown |= np.vectorize(lambda name: name.startswith(object_rules.COUNTED_PREFIXES))(decors.astype(str))
    for thing in things:
        shown[thing["y"]:thing["y"] + thing["h"], thing["x"]:thing["x"] + thing["l"]] = True
    for item in signs + [exit_sign] + boats:
        if item:
            barred[max(0, item["y"] - 1):item["y"] + 2, max(0, item["x"] - 1):item["x"] + 2] = True
            shown[item["y"], item["x"]] = True
    for islet_x, islet_y in islets:          # le cœur d'un îlot secret reste où l'on arrive (test_landmarks_are_reached)
        barred[islet_y - 1:islet_y + 2, islet_x - 1:islet_x + 2] = True
    soft, bank = object_rules.kept_walkable(zone, constructions, shores.big_ponds(zone, moat_water), towpath | pond_banks)
    stand = walk & terrain.reach(zone, start, blocked | ~walk)[1]
    scenes = {"gardens": [thing for thing in constructions if thing["motif"].startswith("marsh_shelter")],
              "jetties": jetties, "constructions": constructions, "islets": islets, "buildings": buildings,
              "sluices": [(sluice_x, sluice_y) for sluice_x, sluice_y, _ in waters.sluices(plan)]}
    laid, empty_screens = object_rules.place_objects(decors, zone, walk, barred, soft, bank, may_block, scenes, stand, shown, enclosure)
    if great_tree:
        glade.plant_edge(decors, soils, walk, great_tree, barred, may_block)
    objects += landmarks.landmarks(zone, decors, walk, front, constructions, plan)
    game_map = {
        "grille": grid,
        "legende": legend,
        "objets": objects,
        "zonesPeche": fishing_zones(plan),
        "courants": waters.encode(waters.flow_field(zone, plan, soils, spring)),
        "decors": flora.encode(decors),
        "behindBuildings": landmarks.behind_buildings(buildings, entries),   # cachées par une maison (lot 9, D35)
        "underTowers": [[int(x), int(y)] for y, x in zip(*np.nonzero(front.roofed & np.isin(zone, WALKABLE) & (decors == "")))],   # D36
    }
    result = {"zone": zone, "map": game_map, "start": start, "routes": routes, "towers": towers, "gates": gates,
              "buildings": buildings, "constructions": constructions, "secret_islets": islets, "jetties": jetties,
              "bridges": bridges, "boats": [boat for boat in boats if boat], "signs": signs, "blocked": blocked,
              "route_cells": route_cells, "soils": soils, "letter_kinds": letter_kinds, "decors": decors,
              "objects": laid, "empty_screens": empty_screens, "kept": kept,
              "decor_blocked": blocked | ~walk & np.isin(zone, WALKABLE)}
    result["map"]["stashes"] = cachettes.stashes(result, terrain)   # les objets cachés par Rodolphe (D41)
    result["map"]["wild"] = habitats.wildlife(result, terrain)      # les bestioles dans leurs zones (D42)
    return result


def to_json(result):
    """La carte fine, telle que le jeu la lit ; elle porte en tête qu'elle est générée (cahier, point 3)."""
    return json.dumps({"generee": GENERATED, **result["map"]}, ensure_ascii=False, indent=1) + "\n"


def stats(result):
    zone = result["zone"]
    walk, seen = terrain.reach(zone, result["start"], result["decor_blocked"])
    share = {name: round(float(np.isin(zone, kinds).mean()) * 100, 1) for name, kinds in [
        ("eau (libre, profonde, canaux et fossés)", (WATER, DEEP, CANAL)), ("roselières", (REEDS,)),
        ("prairie", (MEADOW, TALL_GRASS)), ("bois", (WOOD,)), ("gadoue", (MUD,)), ("îlot fleuri", (FLOWERS,)),
        ("potagers", (GARDEN,)), ("chemins", (PATH,)), ("pontons et passerelles", (BOARDWALK,)),
        ("rues pavées", (STREET,)), ("remparts", (RAMPART,))]}
    steep, total = 0.0, 0.0
    for route in result["routes"]:
        steps = np.diff(np.array(route["curve"]), axis=0)
        lengths = np.hypot(steps[:, 0], steps[:, 1])
        angles = np.degrees(np.arctan2(np.abs(steps[:, 1]), np.abs(steps[:, 0])))
        steep += lengths[(angles > 30) & (angles < 60)].sum()
        total += lengths.sum()
    return {
        "parts (%)": share,
        "praticable atteint depuis le départ (%)": round(float(seen[walk].mean()) * 100, 2),
        "départ": list(result["start"]),
        "portes de la ville": len(result["gates"]), "tours": len(result["towers"]), "ponts": len(result["bridges"]),
        "pontons de pêche": len(result["jetties"]), "îlots secrets reliés": len(result["secret_islets"]),
        "constructions posées": [[thing["name"], thing["x"], thing["y"], f"déplacée de {thing['moved']} cases"]
                                 for thing in result["constructions"]],
        "panneaux": sum(thing["genre"] == "panneau" for thing in result["map"]["objets"]), "barques": len(result["boats"]),
        "longueur de chemin en pente de 30 à 60° (%)": round(steep / total * 100, 2),
        "flore et ouvrages (cases)": flora.counts(result["decors"]),
    }


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    result = build(marsh_plan)
    (ROOT / MAP_FILES["marsh"]).write_text(to_json(result), encoding="utf-8")
    marsh_interiors.main()                            # les intérieurs de ses bâtiments (lot 6, D31)
    summary = stats(result)
    (OUT / "marsh-stats.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    import plan_image                                 # l'image n'a besoin de Pillow qu'ici
    plan_image.draw(result, marsh_plan, OUT / "marsh.png")
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    main()
