"""Le générateur de la Côte d'Opale (zone 2), D130 : il lit le plan de masse (opal_plan.py) et écrit la carte fine dans la grammaire
du jeu (D1). Sorties : art/out/maps/opal.json et opal_interiors.json. Il partage
avec le marais ce qui ne dépend d'aucun lieu (terrain.py : le bruit, les tampons), jamais son plan (D74).
Toute la terre est au même étage : c'est la falaise qui barre le passage. Une case où l'on ne pourrait pas arriver à pied se couvre d'arbres ou de roche.
Déterministe : le même plan donne la même carte. Usage : python3 -I art/maps/opal_generate.py"""
import json
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

MAPS = pathlib.Path(__file__).resolve().parent
ROOT = MAPS.parent.parent
sys.path[:0] = [str(MAPS), str(MAPS.parent)]
import opal_plan as plan                              # noqa: E402
import piece_index                                    # noqa: E402
from terrain import SIZE, grid_x, grid_y, smooth_noise, stamp_core   # noqa: E402

MAP_FILES = {name: ROOT / path for name, path in json.loads((ROOT / "levels/opal/level.json").read_text(encoding="utf-8"))["maps"].items()}
GENERATED = "Carte générée par art/maps/opal_generate.py depuis art/maps/opal_plan.py : ne pas la modifier ; retoucher le plan, puis relancer."
PIECE_SIZES = {entry["nom"]: (entry["l"], entry["h"]) for entry in piece_index.read(ROOT / "src/da/pieces_index.js") if "nom" in entry}
NORTH, SOUTH = 1, 0                                   # les sens du jeu (src/core/types.js)
LEGEND = {
    "g": {"sol": "opal_grass"}, "f": {"sol": "opal_grass", "decor": "opal_tall_grass"}, "t": {"sol": "opal_grass", "decor": "opal_tree"},
    "p": {"sol": "opal_path"}, "q": {"sol": "cobble_square"}, "s": {"sol": "opal_sand"}, "v": {"sol": "opal_sand", "decor": "opal_marram"},
    "a": {"sol": "opal_sand", "decor": "opal_buckthorn"}, "C": {"sol": "opal_rock"}, "R": {"sol": "opal_rock"},
    "r": {"sol": "opal_turf"}, "b": {"sol": "opal_bare_chalk"}, "m": {"sol": "opal_wet_sand"}, "k": {"sol": "opal_shingle"}, "l": {"sol": "opal_plough"},
    "h": {"sol": "opal_stubble"}, "c": {"sol": "opal_shore_water"}, "w": {"sol": "opal_clear_sea"}, "~": {"sol": "opal_open_sea"},
    "|": {"sol": "opal_clear_sea", "decor": "opal_pier"},
}
WALKED = "gfpqsv|rbmklh"
SEA = ["c", "w", "~", "|"]
FIELD_LETTERS = {"plough": "l", "stubble": "h"}
BROAD, FINE = smooth_noise(14, 21) - 0.5, smooth_noise(5, 22) - 0.5


def curve(points, step=12):
    """Une courbe douce qui passe par tous ses points (Catmull-Rom)."""
    spots, out = np.array(points, float), []
    for i in range(len(spots) - 1):
        before, here, there, after = spots[max(i - 1, 0)], spots[i], spots[i + 1], spots[min(i + 2, len(spots) - 1)]
        for along in np.linspace(0, 1, max(step, int(np.hypot(*(there - here)) * 3)), endpoint=False):
            bend, turn = 2 * before - 5 * here + 4 * there - after, 3 * here - before - 3 * there + after
            out.append(0.5 * (2 * here + (there - before) * along + bend * along ** 2 + turn * along ** 3))
    return [*out, spots[-1]]


def filled(points):
    image = Image.new("L", (SIZE, SIZE))
    ImageDraw.Draw(image).polygon([(float(x), float(y)) for x, y in points], fill=1)
    return np.asarray(image).astype(bool)


def inland(border):
    """Tout ce qui est à l'est et au sud d'un rivage, son bord rendu irrégulier par un bruit doux."""
    whole = filled([*curve(border), (0, SIZE), (SIZE, SIZE), (SIZE, 0)])
    rows, columns = np.clip((grid_y + BROAD * 5).astype(int), 0, SIZE - 1), np.clip((grid_x + FINE * 3).astype(int), 0, SIZE - 1)
    return whole[rows, columns]


def grown(mask, cells):
    for _ in range(cells):
        framed = np.pad(mask, 1)
        mask = mask | framed[:-2, 1:-1] | framed[2:, 1:-1] | framed[1:-1, :-2] | framed[1:-1, 2:]
    return mask


def cliffs(plateau, land):
    """La falaise : le flanc sud du Blanc-Nez sur toute sa hauteur, et un liseré au bord des deux caps."""
    height = np.interp(grid_x, *zip(*plan.CHALK_FACE))
    height[(grid_x < plan.CHALK_FACE[0][0]) | (grid_x > plan.CHALK_FACE[-1][0])] = plan.RIM
    drop = np.full((SIZE, SIZE), SIZE)                # le nombre de cases jusqu'au plateau, droit au-dessus
    for cells in range(1, int(height.max()) + 1):
        above = np.zeros_like(plateau)
        above[cells:] = plateau[:-cells]
        drop = np.where(above & (drop == SIZE), cells, drop)
    capes = (grid_y < plan.BLANC_NEZ_SOUTH) | (grid_x < plan.GRIS_NEZ_EAST)
    face = (drop <= height) & (grid_y < plan.BLANC_NEZ_SOUTH)
    return ~plateau & land & capes & (face | grown(plateau, plan.RIM))


def paint(grid, points, width, letter):
    cells = np.zeros((SIZE, SIZE), dtype=bool)
    marks = set()
    for x, y in curve(points):
        stamp_core(marks, x, y, width)
    for x, y in marks:
        if 0 <= x < SIZE and 0 <= y < SIZE:
            cells[y, x] = True
    grid[cells & ~np.isin(grid, ["w", "~"])] = letter
    return cells


def reached(walk, start):
    """Les cases où l'on arrive à pied depuis le départ."""
    seen, stack = np.zeros_like(walk), [start]
    while stack:
        x, y = stack.pop()
        if 0 <= x < SIZE and 0 <= y < SIZE and walk[y, x] and not seen[y, x]:
            seen[y, x] = True
            stack += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    return seen


def rows_of(mask):
    """Un masque en rectangles : les suites de cases de chaque rang, celles qui se répètent d'un rang à l'autre réunies."""
    rects, open_runs = [], {}
    for y in range(SIZE + 1):
        edges = np.flatnonzero(np.diff(np.concatenate([[0], mask[y].astype(int), [0]]))) if y < SIZE else []
        runs = {(int(first), int(last)) for first, last in zip(edges[::2], edges[1::2])}
        rects += [{"x": first, "y": top, "l": last - first, "h": y - top} for (first, last), top in open_runs.items() if (first, last) not in runs]
        open_runs = {run: open_runs.get(run, y) for run in runs}
    return sorted(rects, key=lambda one: (one["y"], one["x"]))


def nature():
    """La côte sans les hommes : la mer, la plage, les falaises, les dunes, l'herbe et les bois."""
    plateau = inland(plan.PLATEAU)
    land = inland(plan.SHORE) & (grid_x >= plan.WEST_SEA) | plateau
    grid = np.where(land, "s", "~")
    grid[grown(land, plan.SHALLOW) & ~land] = "w"
    grid[plateau] = "g"
    grid[plateau & (BROAD + FINE * 0.5 > 0.2)] = "f"
    (top, bottom), near = plan.DUNES["y"], grown(plateau, plan.DUNES["reach"])
    dune = land & ~plateau & near & (grid_y >= top) & (grid_y < bottom) & (grid_x > plan.GRIS_NEZ_EAST)
    grid[dune & (FINE > 0.06)], grid[dune & (FINE > 0.3)] = "v", "a"
    left, right = plan.ROCKS["x"]
    first, last = plan.ROCKS["y"]
    tide = grown(land, 6) & (grid_x >= plan.WEST_SEA) & ~grown(plateau, plan.RIM + 4) & (grid_x >= left) & (grid_x < right) & (grid_y >= first) & (grid_y < last)
    # au pied du cap, une bande de plage reste libre : on en fait le tour
    grid[tide & (smooth_noise(4, 23) > 0.7)] = "R"
    grid[cliffs(plateau, land)] = "C"
    border = np.minimum(SIZE - 1 - grid_x, np.where(grid_x > 120, np.minimum(grid_y, SIZE - 1 - grid_y), SIZE - 1 - grid_y)) + BROAD * 14
    grid[plateau & ((border < 5) | (BROAD + FINE > 0.5) & (grid_x > 90))] = "t"
    return grid


def lay_soils(grid):
    """Les sols peints que le lieu commande (D131) : chacun autour d'une falaise ou de l'eau, sa largeur ondulée par un bruit doux."""
    cliff, sea = grid == "C", np.isin(grid, ["w", "~", "|"])
    wave = BROAD * 2 + FINE                              # de -1,5 à 1,5
    def near(mask, reach):
        """Les cases à moins de `reach` cases du masque, plus ou moins un tiers."""
        rings = [mask]
        for _ in range(reach * 2):
            rings.append(grown(rings[-1], 1))
        away = (2 * reach + 1) - np.sum(rings, axis=0)   # 0 sur le masque, puis la distance
        return (away > 0) & (away <= reach * (1 + 0.45 * wave)) | grown(mask, 1) & ~mask
    lawn, beach = np.isin(grid, ["g", "f"]), grid == "s"
    reach = plan.SOIL_REACH
    for where, letter in ((lawn & near(cliff, reach["turf"]), "r"), (lawn & near(cliff, reach["bare_chalk"]) & (wave > -0.25), "b"),
                          (beach & near(sea, reach["wet_sand"]), "m"), (beach & near(cliff, reach["shingle"]), "k")):
        grid[where] = letter


def seabed(grid):
    """Ce qu'on voit au fond de la mer (D132) : des tapis, qui ne bloquent rien. Ceux du plan, qui doivent tenir tout entiers dans l'eau, puis ceux
    que l'on sème dans l'eau claire, à une case au moins du rivage et l'un de l'autre."""
    laid, sea, free = [], np.isin(grid, ["c", "w", "~"]), ~grown(~np.isin(grid, ["c", "w"]), 1)

    def lay(name, x, y):
        width, height = PIECE_SIZES[name]
        laid.append({"genre": "tapis", "motif": name, "x": x, "y": y, "l": width, "h": height})
        free[max(y - 1, 0):y + height + 1, max(x - 1, 0):x + width + 1] = False

    def fits(cells, name, x, y):
        width, height = PIECE_SIZES[name]
        return x + width <= SIZE and y + height <= SIZE and cells[y:y + height, x:x + width].all()

    for name, x, y in plan.SEABED:
        if not fits(sea, name, x, y):
            raise SystemExit(f"Côte d'Opale : {name} ({x}, {y}) dépasse de la mer ou passe sous un ponton")
        lay(name, x, y)
    sown, rng = plan.SEABED_SCATTER, np.random.default_rng(24)
    (left, right), (first, last) = plan.ROCKS["x"], plan.ROCKS["y"]
    for top in range(0, SIZE, sown["step"]):
        for start in range(0, SIZE, sown["step"]):
            (x, y), chance, kind, pick = rng.integers(0, sown["step"], 2) + (start, top), rng.random(), rng.random(), rng.random()
            rocky = left <= x < right and first <= y < last or kind < 0.35
            names = sown["rocks" if rocky else "kelp"]
            name = names[int(pick * len(names))]
            if chance < sown["chance"] and fits(free, name, x, y):
                lay(name, int(x), int(y))
    return laid


def build():
    grid = nature()
    for x0, y0, x1, y1, crop in plan.FIELDS:
        grid[y0:y1, x0:x1] = FIELD_LETTERS[crop]
    village = filled(plan.SQUARE)
    clear = grown(village, 8)
    for _, x, y, width, height in plan.BUILDINGS:     # autour d'une maison, de l'herbe rase : le toit de la suivante ne cache pas sa porte
        clear[y - 4:y + height + 3, x - 3:x + width + 3] = True
    grid[clear & np.isin(grid, ["t", "f"])] = "g"
    for route in plan.ROUTES:
        cells = paint(grid, route["points"], route["width"], "p")
        grid[grown(cells, 1) & (grid == "t")] = "g"
    lay_soils(grid)
    paint(grid, plan.STREET["points"], plan.STREET["width"], "q")
    grid[village] = "q"
    for pier in plan.PIERS:                           # depuis la dernière case d'eau avant la plage du sud, vers le nord
        column = np.flatnonzero(np.isin(grid[:, pier["x"]], ["w", "~"]))
        grid[column[-1] - pier["length"] + 1:column[-1] + 1, pier["x"]] = "|"
    grid[(grid == "w") & grown(~np.isin(grid, SEA), plan.SHORE_WATER)] = "c"     # contre le rivage, on voit le sable (D132)

    objects = [{"genre": "depart", "x": plan.START[0], "y": plan.START[1], "dir": NORTH}]
    objects += [{"genre": "batiment", "motif": name, "x": x, "y": y, "l": width, "h": height} for name, x, y, width, height in plan.BUILDINGS]
    objects += [{"genre": "meuble", "motif": name, "x": x, "y": y, "l": width, "h": height} for name, x, y, width, height in plan.FURNITURE]
    objects += [{"genre": "porte", "nom": name, "x": x, "y": y, "vers": {"carte": inside, "x": plan.ENTRY[0], "y": plan.ENTRY[1], "dir": NORTH}}
                for name, x, y, inside in plan.DOORS]
    objects += [{"genre": "panneau", "x": x, "y": y, "texte": [text]} for x, y, text in plan.SIGNS]
    taken = np.zeros((SIZE, SIZE), dtype=bool)
    for thing in objects[1:]:
        if thing["genre"] == "porte":                 # elle est dans la façade
            continue
        spot = np.s_[thing["y"]:thing["y"] + thing.get("h", 1), thing["x"]:thing["x"] + thing.get("l", 1)]
        name = thing.get("motif", "panneau")
        if taken[spot].any() or np.isin(grid[spot], SEA).any() or (np.isin(grid[spot], ["C", "R"]).any() and name != "cave_mouth"):
            raise SystemExit(f"Côte d'Opale : {name} ({thing['x']}, {thing['y']}) est sur un autre objet, dans l'eau ou dans la falaise")
        taken[spot] = True
        if name != "cave_mouth":
            grid[spot] = np.where(np.isin(grid[spot], ["t", "f", "v", "a"]), np.where(np.isin(grid[spot], ["v", "a"]), "s", "g"), grid[spot])
    walk = np.isin(grid, list(WALKED)) & ~taken
    lost = walk & ~reached(walk, plan.START)
    sandy = np.isin(grid, ["s", "v", "m", "k"])
    grid[lost & ~sandy], grid[lost & sandy] = "t", "C"
    water = np.isin(grid, ["c", "w", "|"])
    objects += seabed(grid)
    return {"grille": ["".join(row) for row in grid], "legende": LEGEND, "objets": objects, "zonesPeche": [
        {"id": "shore", "nom": "Bord de mer", "liste": "mer-bord", "rects": rows_of(water)},
        {"id": "open-sea", "nom": "Le large", "liste": "mer-large", "rects": rows_of(grid == "~")}]}, int(lost.sum())


def interiors():
    """Les intérieurs du plan. Leur sortie rend devant la porte par où l'on est entré."""
    rooms = []
    for room in plan.INTERIORS:
        [(door_x, door_y)] = [(x, y) for _, x, y, inside in plan.DOORS if inside == room["id"]]
        exit_to = {"carte": "opal", "x": door_x, "y": door_y + 1, "dir": SOUTH}
        put = lambda kind, things, **more: [{"genre": kind, "motif": name, "x": x, "y": y, "l": width, "h": height, **more} for name, x, y, width, height in things]
        rooms.append({"id": room["id"], "nom": room["name"], "interieur": True, "grille": plan.ROOM,
                      "legende": {"#": {"sol": room["wall"]}, ".": {"sol": room["floor"]}}, "zonesPeche": [],
                      "objets": [{"genre": "porte", "nom": "sortie", "x": plan.ENTRY[0], "y": plan.ENTRY[1] + 1, "vers": exit_to}, *put("tapis", room["rug"]),
                                 *put("meuble", room["furniture"]), *put("meuble", room["on_wall"], mural=True)]})
    return {"cartes": rooms}


def main():
    made, lost = build()
    for name, content in (("opal", made), ("opal_interiors", interiors())):
        MAP_FILES[name].parent.mkdir(parents=True, exist_ok=True)
        MAP_FILES[name].write_text(json.dumps({"generee": GENERATED, **content}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    cells = "".join(made["grille"])
    names = {"mer": "".join(SEA), "plage et dunes": "svamk", "falaises et rochers": "CR", "herbe et champs": "gfrblh", "bois": "t", "chemins": "p", "pavé": "q"}
    shares = ", ".join(f"{name} {sum(map(cells.count, letters)) / len(cells):.1%}" for name, letters in names.items())
    print(f"Côte d'Opale : {shares} ; {lost} cases fermées, hors d'atteinte")


if __name__ == "__main__":
    main()
