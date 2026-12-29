"""La ville du lot 6 (D31) : ses seize bâtiments posés sur leur emprise du plan, leurs portes vers leurs intérieurs,
ses rues pavées, et ses jardins. Rodolphe : « ajouter des chemins entre les maisons, faire des rues… très propre,
très joli… avec des plus ou moins gros bâtiments ».

Le pavé reste où l'on passe : les rues du plan (STREETS), la place, le pied des remparts (l'anneau du tour de ville
et le pavé herbu qui le borde), les ruelles entre deux bâtiments voisins, le seuil de chaque porte. Tout le reste de
l'enceinte devient jardin : prairie fauchée, où quelques arbres sont plantés à la main du hasard, loin des portes et
des façades.
"""
import numpy as np
import soils as soil_rules
from marsh_interiors import entry_of
from terrain import MEADOW, RAMPART, SIZE, STREET

NORTH = 1                 # le sens « nord » du jeu (src/core/types.js, NORD)
RAMPART_MARGIN = 4        # le pied des remparts reste pavé : l'anneau (3 cases) et le pavé herbu qui le borde
ALLEY = 2                 # deux bâtiments plus proches que ça, côte à côte : la ruelle entre eux est pavée
TOWN_TREES = ("marsh_alder", "marsh_pollard_willow", "marsh_grey_willow")


def place_buildings(plan, blocked):
    """Chaque bâtiment sur son emprise du plan, exactement : sa pièce est marsh_house_<id>, sa porte est la case de sa
    colonne de porte sur son rang du sud."""
    placed = []
    for house_id, name, x, y, width, depth, door_col in plan.BUILDINGS:
        thing = {"genre": "batiment", "motif": f"marsh_house_{house_id}", "x": x, "y": y, "l": width, "h": depth,
                 "name": name, "id": house_id, "door": (x + door_col, y + depth - 1)}
        blocked[y:y + depth, x:x + width] = True
        placed.append(thing)
    return placed


def rooms_of(plan, constructions):
    """Les constructions où l'on entre (D58), dites comme des bâtiments : leur intérieur et la case de leur porte."""
    return [{**thing, "id": room, "door": (thing["x"] + column, thing["y"] + thing["h"] - 1)}
            for thing in constructions if thing["motif"] in plan.CONSTRUCTION_ROOMS for room, column in [plan.CONSTRUCTION_ROOMS[thing["motif"]]]]


def doors(buildings):
    """Les portes du marais vers le rez-de-chaussée de chaque bâtiment ; on y entre face au nord."""
    found = []
    for thing in buildings:
        door_x, door_y = thing["door"]
        inside_x, inside_y = entry_of(thing["id"])
        found.append({"genre": "porte", "nom": thing["name"], "x": door_x, "y": door_y,
                      "vers": {"carte": f"{thing['id']}-bas", "x": inside_x, "y": inside_y - 1, "dir": NORTH}})
    return found


def paved_cells(plan, buildings):
    """Ce qui reste pavé dans la ville : les rues du plan, la place, les ruelles, les seuils."""
    paved = np.zeros((SIZE, SIZE), dtype=bool)
    for x, y, width, height in plan.STREETS:
        paved[y:y + height, x:x + width] = True
    square_x, square_y, square_w, square_h = plan.SQUARE
    paved[square_y:square_y + square_h, square_x:square_x + square_w] = True
    for thing in buildings:
        door_x, door_y = thing["door"]
        paved[door_y + 1:door_y + 3, door_x - 1:door_x + 2] = True
        for other in buildings:                                   # la ruelle vers le voisin de l'est
            gap = other["x"] - (thing["x"] + thing["l"])
            rows = range(max(thing["y"], other["y"]), min(thing["y"] + thing["h"], other["y"] + other["h"]))
            if 0 < gap <= ALLEY and len(rows):
                paved[rows.start:rows.stop + 1, thing["x"] + thing["l"]:other["x"]] = True
    return paved


def lay_town(zone, plan, buildings, enclosure):
    """Les jardins de la ville : les cases pavées de l'enceinte (`enclosure`, murs compris) qui ne sont ni une rue,
    ni la place, ni le pied des remparts, ni une ruelle, ni un seuil, ni sous un bâtiment, deviennent prairie
    fauchée. Rend leur masque."""
    town = (zone == STREET) & enclosure
    footprints = np.zeros((SIZE, SIZE), dtype=bool)
    for thing in buildings:
        footprints[thing["y"]:thing["y"] + thing["h"], thing["x"]:thing["x"] + thing["l"]] = True
    near_walls = soil_rules.near(zone == RAMPART, RAMPART_MARGIN)
    enclosure_town = town & ~near_walls
    lawns = enclosure_town & ~paved_cells(plan, buildings) & ~footprints
    zone[lawns] = MEADOW
    return lawns


def plant_trees(decors, lawns, buildings, can_block, walk):
    """Des arbres dans les jardins : sur une pelouse d'au moins 3 × 3 cases tout autour, jamais sous le toit d'un
    bâtiment (il monte de 3 cases au-dessus de son emprise) ni juste à côté, à 5 cases d'un autre arbre ; jamais
    au-dessus du seuil d'une porte (un arbre monte de 3 cases). Rend le nombre d'arbres."""
    room = np.ones((SIZE, SIZE), dtype=bool)
    for step_y in range(-1, 2):
        for step_x in range(-1, 2):
            room &= np.roll(np.roll(lawns, step_y, axis=0), step_x, axis=1)
    keep_off = np.zeros((SIZE, SIZE), dtype=bool)
    for thing in buildings:
        keep_off[max(0, thing["y"] - 3):thing["y"] + thing["h"] + 1, max(0, thing["x"] - 1):thing["x"] + thing["l"] + 1] = True
        door_x, door_y = thing["door"]
        keep_off[door_y + 1:door_y + 6, door_x - 2:door_x + 3] = True
    planted = []
    for y, x in np.argwhere(room & ~keep_off):
        if any(abs(x - other_x) < 5 and abs(y - other_y) < 5 for other_x, other_y in planted):
            continue
        if not can_block(walk, x, y):
            continue
        decors[y, x] = TOWN_TREES[(x * 7 + y * 3) % len(TOWN_TREES)]
        walk[y, x] = False
        planted.append((x, y))
    return len(planted)
