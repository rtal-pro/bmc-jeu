"""Les intérieurs du marais (lot 6, D31 ; le grand arbre, D58) : les cartes du jeu, tirées des plans écrits à la main
(marsh_interior_plans.py), écrites dans art/out/maps/marsh_interiors.json (levels/marsh/level.json, maps).

Chaque bâtiment a deux cartes, `<id>-bas` et `<id>-haut`. La porte de la façade mène au bas, sur la case au-dessus
de la porte de sortie (le seuil, dans le mur du sud) ; la sortie ramène dans la rue, devant la porte. L'escalier
(2 × 2 cases contre le mur du fond, au même endroit aux deux niveaux) : `stair_up` en bas, `stair_down` en haut ; sa
rangée du bas est une porte du moteur qui mène à l'autre niveau, sur la case sous l'escalier. Aucun ajout au moteur.

Une construction où l'on entre (le grand arbre, D58 ; marsh_plan.CONSTRUCTION_ROOMS) n'a que son niveau bas.

Ce module vérifie chaque plan avant de l'écrire (un meuble hors de la pièce, deux meubles l'un sur l'autre, une case
du sol qu'on n'atteint pas depuis la porte, un meuble qu'on n'approche par aucun côté) et refuse un plan faux.
"""
import json
import pathlib
import sys

MAPS = pathlib.Path(__file__).resolve().parent
ROOT = MAPS.parent.parent
sys.path.insert(0, str(MAPS))
sys.path.insert(0, str(MAPS.parent))
import marsh_plan                                     # noqa: E402
import piece_index                                    # noqa: E402
from marsh_interior_plans import DEPTHS, INTERIORS    # noqa: E402

MAP_FILES = json.loads((MAPS.parents[1] / "levels/marsh/level.json").read_text(encoding="utf-8"))["maps"]
PIECE_INDEX = ROOT / "src" / "da" / "pieces_index.js"
SOUTH, NORTH = 0, 1                                   # les sens du jeu (src/core/types.js, SUD et NORD)
STAIR_WIDTH = 2
STEPS = ((1, 0), (-1, 0), (0, 1), (0, -1))


def entry_of(house_id):
    """La porte de sortie du rez-de-chaussée (x, y) : on entre sur la case juste au-dessus."""
    plan = INTERIORS[house_id]
    return plan["door"], plan["size"][1] - 1


def widths():
    return {entry["nom"]: int(entry["l"]) for entry in piece_index.read(PIECE_INDEX) if "nom" in entry}


def furniture(level, sizes, genre="meuble"):
    """Les meubles (ou les tapis) d'un niveau : {genre, motif, x, y, l, h, mural}."""
    pieces = level["items"] if genre == "meuble" else level["rugs"]
    things = []
    for motif, x, y in pieces:
        thing = {"genre": genre, "motif": motif, "x": x, "y": y, "l": sizes[motif], "h": DEPTHS.get(motif, 1)}
        if genre == "meuble" and y == 0:
            thing["mural"] = True
        things.append(thing)
    return things


def level_map(house_id, name, plan, level_name, sizes, door_out):
    """La carte d'un niveau : sa grille (le mur tout autour, le seuil dans le mur du sud au rez-de-chaussée), sa
    légende, ses objets."""
    width, height = plan["size"]
    level = plan[level_name]
    rows = ["#" * width] + ["#" + "." * (width - 2) + "#" for _ in range(height - 2)] + ["#" * width]
    bottom = ["#"] * width
    if level_name == "bas":
        bottom[plan["door"]] = "."
    for up, count in enumerate(plan.get("trimmed", ()), start=2):          # les coins du sud arrondis d'un tronc (D58)
        rows[height - up] = "#" * (count + 1) + "." * (width - 2 - 2 * count) + "#" * (count + 1)
    rows[-1] = "".join(bottom)
    objects = []
    if level_name == "bas":
        objects.append({"genre": "porte", "nom": "sortie", "x": plan["door"], "y": height - 1,
                        "vers": {"carte": "marsh", "x": door_out[0], "y": door_out[1] + 1, "dir": SOUTH}})
    if "stair" in plan:                                                     # une seule pièce n'a pas d'escalier
        stair_x, other = plan["stair"], "haut" if level_name == "bas" else "bas"
        objects.append({"genre": "meuble", "motif": "stair_up" if level_name == "bas" else "stair_down",
                        "x": stair_x, "y": 1, "l": STAIR_WIDTH, "h": 2})
        for step in range(STAIR_WIDTH):
            objects.append({"genre": "porte", "nom": "l'étage" if level_name == "bas" else "le rez-de-chaussée",
                            "x": stair_x + step, "y": 2,
                            "vers": {"carte": f"{house_id}-{other}", "x": stair_x + step, "y": 3, "dir": SOUTH}})
    objects += furniture(level, sizes, "tapis") + furniture(level, sizes)
    return {"id": f"{house_id}-{level_name}", "nom": name if level_name == "bas" else f"{name}, l'étage",
            "interieur": True, "grille": rows,
            "legende": {"#": {"sol": level["wall"]}, ".": {"sol": level["floor"]}},
            "objets": objects, "zonesPeche": []}


def problems_of(game_map):
    """Ce qui ne va pas dans une carte d'intérieur : la liste vide si tout va."""
    grid = game_map["grille"]
    height, width = len(grid), len(grid[0])
    taken, problems = {}, []
    doors = {(thing["x"], thing["y"]) for thing in game_map["objets"] if thing["genre"] == "porte"}
    for thing in game_map["objets"]:
        if thing["genre"] != "meuble":
            continue
        cells = [(thing["x"] + i, thing["y"] + j) for j in range(thing["h"]) for i in range(thing["l"])]
        top = 0 if thing.get("mural") else 1
        if any(not (1 <= x <= width - 2 and top <= y <= height - 2) or y > 0 and grid[y][x] == "#" for x, y in cells):
            problems.append(f"{thing['motif']} ({thing['x']}, {thing['y']}) sort de la pièce")
        for cell in cells:
            if cell in taken:
                problems.append(f"{thing['motif']} sur {taken[cell]} en {cell}")
            taken[cell] = thing["motif"]
    blocked = {cell for cell in taken if cell not in doors}
    floor = {(x, y) for y in range(1, height - 1) for x in range(1, width - 1) if grid[y][x] != "#"} - blocked
    starts = [(x, y - 1) for x, y in doors if y == height - 1] or [(x, y + 1) for x, y in doors if y == 2]
    seen, stack = set(), list(starts)
    while stack:
        cell = stack.pop()
        if cell in seen or cell not in floor and cell not in doors:
            continue
        seen.add(cell)
        stack += [(cell[0] + dx, cell[1] + dy) for dx, dy in STEPS]
    lost = sorted(floor - seen)
    if lost:
        problems.append(f"{len(lost)} cases du sol hors d'atteinte, dont {lost[:4]}")
    for thing in game_map["objets"]:
        if thing["genre"] == "meuble" and not thing.get("mural"):
            around = {(thing["x"] + i, thing["y"] + thing["h"]) for i in range(thing["l"])} | \
                {(thing["x"] + i, thing["y"] - 1) for i in range(thing["l"])} | \
                {(thing["x"] - 1, thing["y"] + j) for j in range(thing["h"])} | \
                {(thing["x"] + thing["l"], thing["y"] + j) for j in range(thing["h"])}
            if not around & seen:
                problems.append(f"{thing['motif']} ({thing['x']}, {thing['y']}) : on ne peut pas l'approcher")
    return problems


def rooms():
    """(intérieur, nom, sa porte dehors) : les bâtiments du plan, puis les constructions où l'on entre, là où le générateur
    vient de les poser (la carte du marais)."""
    found = [(house_id, name, (x + door_col, y + depth - 1)) for house_id, name, x, y, width, depth, door_col in marsh_plan.BUILDINGS]
    marsh = json.loads((ROOT / MAP_FILES["marsh"]).read_text(encoding="utf-8"))
    names = {piece: name for _, piece, _, _, name in marsh_plan.CONSTRUCTIONS if isinstance(piece, str)}
    for thing in marsh["objets"]:
        if thing.get("motif") in marsh_plan.CONSTRUCTION_ROOMS:
            room, column = marsh_plan.CONSTRUCTION_ROOMS[thing["motif"]]
            found.append((room, names[thing["motif"]], (thing["x"] + column, thing["y"] + thing["h"] - 1)))
    return found


def build():
    sizes = widths()
    maps, problems = [], []
    for house_id, name, door_out in rooms():
        plan = INTERIORS[house_id]
        for level_name in (level for level in ("bas", "haut") if level in plan):
            game_map = level_map(house_id, name, plan, level_name, sizes, door_out)
            problems += [f"{game_map['id']} : {problem}" for problem in problems_of(game_map)]
            maps.append(game_map)
    return maps, problems


def main():
    maps, problems = build()
    if problems:
        sys.exit("intérieurs refusés :\n" + "\n".join(problems))
    path = ROOT / MAP_FILES["marsh_interiors"]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"cartes": maps}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{len(maps)} intérieurs écrits dans {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
