"""Les repères de la carte du marais (lot 9, D35) : les cases que la distribution des habitants
(levels/marsh/residents.json) nomme pour poser un poste et que la carte ne marquait pas — les quatre portes de la
ville, la place, la cabane du garde, les potagers. Des objets `repere` : ni dessinés ni bloquants, le jeu ne lit que
leur case (src/core/residents.js).

Un repère tombe sur une case où l'on marche, sans décor, que rien ne cache (ni l'image d'un rempart, ni la rue d'une
porte, où le héros passe caché : D26). La carte porte aussi les cases qu'une maison cache (`behind_buildings`) : le
héros peut y passer, aucun habitant ne s'y tient.
"""
import math

import numpy as np
from ramparts import HERO_FOOT, HIDDEN_SHARE, gate_streets, hero_covered
from terrain import SIZE
from terrain import GARDEN

CABIN = "marsh_cabin_keeper"
PIERS = {"ponton-est": (168, 134), "ponton-nord": (144, 66), "ponton-sud": (68, 179)}      # le pied des pontons des trois pêcheurs (D63)


def landmarks(zone, decors, walk, front, constructions, plan):
    """La liste des repères, objets de la carte : {"genre": "repere", "id", "x", "y"} ; celui d'une porte de la
    ville porte aussi le rectangle de sa rue (son passage et la rue où le héros passe caché, D26), que nul habitant ne
    foule (D35)."""
    free = walk & (decors == "") & ~front.hidden & ~front.roofed & ~front.streets   # roofed : D36
    square_x, square_y, square_w, square_h = plan.SQUARE
    centre = (square_x + square_w / 2, square_y + square_h / 2)
    found = [gate_landmark(passage, free, centre) for passage in front.passages]
    found.append(square_landmark(free, plan))
    found.append(cabin_landmark(free, constructions))
    found += [garden_landmark(free, zone, index, garden) for index, garden in enumerate(plan.GARDENS)]
    found += [pier_landmark(free, name, foot) for name, foot in PIERS.items()]
    return found


def pier_landmark(free, name, foot):
    """La case de la berge la plus proche du pied d'un ponton où le pêcheur se voit et ne gêne pas : hors de
    l'alignement du ponton (les trois vont du nord au sud), rien de posé juste devant lui, et ses voisines libres se
    rejoignent sans passer par lui (la règle du vérificateur, src/core/resident_posts.js)."""
    ys, xs = np.nonzero(free)
    order = np.argsort((xs - foot[0]) ** 2 + (ys - foot[1]) ** 2, kind="stable")
    x, y = next((int(xs[at]), int(ys[at])) for at in order
                if xs[at] != foot[0] and free[ys[at] + 1, xs[at]] and leaves_way(free, int(xs[at]), int(ys[at])))
    return {"genre": "repere", "id": name, "x": x, "y": y}


def leaves_way(free, x, y):
    """Vrai si les cases libres autour de (x, y) forment un seul passage quand on fait le tour de la case."""
    ring = [(0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1)]
    around = [bool(free[y + dy, x + dx]) for dx, dy in ring]
    return sum(around[index] and not around[index - 1] for index in range(8)) <= 1


def gate_name(passage, centre):
    x0, y0, x1, y1, north_south = passage
    if north_south:
        return "porte-marais" if (y0 + y1) / 2 > centre[1] else "porte-eau"
    return "porte-ouest" if (x0 + x1) / 2 < centre[0] else "porte-potagers"


def gate_landmark(passage, free, centre):
    """La case libre la plus proche du passage, côté ville, à côté de la rue de la porte et jamais dans son
    alignement : le garde ne barre pas le chemin. Au sud, le mur cache sa rue sur huit cases : le garde se tient au
    débouché de la rue, dans la ville."""
    x0, y0, x1, y1, north_south = passage
    way = gate_streets([passage])
    way[y0:y1 + 1, x0:x1 + 1] = True
    beside = way.copy()
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            beside |= np.roll(np.roll(way, dy, axis=0), dx, axis=1)
    ys, xs = np.nonzero(beside & free)
    middle_x, middle_y = (x0 + x1) / 2, (y0 + y1) / 2
    candidates = []
    for x, y in zip(xs.tolist(), ys.tolist()):
        town_side = (y - middle_y) * (centre[1] - middle_y) > 0 if north_south else (x - middle_x) * (centre[0] - middle_x) > 0
        in_line = x0 <= x <= x1 if north_south else y0 <= y <= y1
        if town_side and not in_line:
            reach = max(x0 - x, x - x1, 0) + max(y0 - y, y - y1, 0)
            candidates.append((reach, y, x))
    _, y, x = min(candidates)
    rows, columns = np.nonzero(way)
    return {"genre": "repere", "id": gate_name(passage, centre), "x": x, "y": y,
            "street": {"x": int(columns.min()), "y": int(rows.min()), "l": int(columns.max() - columns.min() + 1),
                       "h": int(rows.max() - rows.min() + 1)}}


def square_landmark(free, plan):
    """La place : la case libre au sud de la fontaine, la plus proche de son bord (on la voit de face)."""
    fountain_x, fountain_y, radius = plan.FOUNTAIN
    square_x, square_y, square_w, square_h = plan.SQUARE
    best = min((abs(x - fountain_x) + (y - fountain_y), y, x)
               for y in range(fountain_y + radius + 1, square_y + square_h) for x in range(square_x, square_x + square_w)
               if free[y, x])
    return {"genre": "repere", "id": "place", "x": best[2], "y": best[1]}


def cabin_landmark(free, constructions):
    """Devant la cabane du garde : la case libre la plus proche du milieu de sa face sud."""
    cabin = next(thing for thing in constructions if thing["motif"] == CABIN)
    middle = cabin["x"] + cabin["l"] // 2
    for row in (cabin["y"] + cabin["h"], cabin["y"] + cabin["h"] + 1):
        cells = [(abs(x - middle), x) for x in range(cabin["x"] - 1, cabin["x"] + cabin["l"] + 1) if free[row, x]]
        if cells:
            return {"genre": "repere", "id": "cabane-garde", "x": min(cells)[1], "y": row}
    raise ValueError("aucune case libre devant la cabane du garde")


def garden_landmark(free, zone, index, garden):
    """Un potager : la case de terre libre la plus proche de son centre (plan.GARDENS, dans l'ordre)."""
    garden_x, garden_y = garden
    ys, xs = np.nonzero(free & (zone == GARDEN))
    near = [(abs(x - garden_x) + abs(y - garden_y), y, x) for x, y in zip(xs.tolist(), ys.tolist())
            if abs(x - garden_x) <= 8 and abs(y - garden_y) <= 8]
    if not near:
        raise ValueError(f"aucune terre libre au potager {index} ({garden_x}, {garden_y})")
    _, y, x = min(near)
    return {"genre": "repere", "id": f"potager-{index}", "x": x, "y": y}


def behind_buildings(buildings, entries):
    """Les cases [x, y] où un personnage debout est caché au quart par l'image d'un bâtiment dessinée devant lui (la
    mesure des remparts, ramparts.hero_covered). L'image se pose comme dans src/rendu/pose.js : son pied au bas de
    l'emprise, moins 0,04, son ancre dessus."""
    cells = set()
    for thing in buildings:
        entry, foot = entries[thing["motif"]], thing["y"] + thing["h"] - 0.04
        left, top = thing["x"] - entry["ax"], foot - entry["ay"]
        for cell_y in range(max(math.floor(top), 0), math.ceil(foot)):
            for cell_x in range(max(math.floor(left), 0), min(math.ceil(left + entry["l"]), SIZE)):
                if cell_y + HERO_FOOT < foot and hero_covered(thing["motif"], left, top, cell_x, cell_y) > HIDDEN_SHARE:
                    cells.add((cell_x, cell_y))
    return [list(cell) for cell in sorted(cells)]
