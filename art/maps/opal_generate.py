"""Le générateur de la Côte d'Opale (zone 2), D128 : il lit le plan de masse (opal_plan.py) et écrit la carte fine dans la grammaire du jeu (D1).
Sortie : art/out/maps/opal.json. Il partage avec le marais ce qui ne dépend d'aucun lieu (terrain.py : le bruit, les tampons), jamais son plan (D74).
Toute la terre est au même étage : c'est la falaise qui barre le passage. Une case où l'on ne pourrait pas arriver à pied se couvre d'arbres ou de roche.
Déterministe : le même plan donne la même carte. Usage : python3 -I art/maps/opal_generate.py"""
import json
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

MAPS = pathlib.Path(__file__).resolve().parent
ROOT = MAPS.parent.parent
sys.path.insert(0, str(MAPS))
import opal_plan as plan                              # noqa: E402
from terrain import SIZE, grid_x, grid_y, smooth_noise, stamp_core   # noqa: E402

MAP_FILE = ROOT / json.loads((ROOT / "levels/opal/level.json").read_text(encoding="utf-8"))["maps"]["opal"]
GENERATED = "Carte générée par art/maps/opal_generate.py depuis art/maps/opal_plan.py : ne pas la modifier ; retoucher le plan, puis relancer."
NORTH, SOUTH = 1, 0                                   # les sens du jeu (src/core/types.js)
LEGEND = {
    "g": {"sol": "opal_grass"}, "f": {"sol": "opal_grass", "decor": "opal_tall_grass"}, "t": {"sol": "opal_grass", "decor": "opal_tree"},
    "p": {"sol": "opal_path"}, "q": {"sol": "cobble_square"}, "s": {"sol": "opal_sand"}, "v": {"sol": "opal_sand", "decor": "opal_marram"},
    "a": {"sol": "opal_sand", "decor": "opal_buckthorn"}, "C": {"sol": "opal_rock"},
    "w": {"sol": "eau"}, "~": {"sol": "eau_profonde"}, "|": {"sol": "eau", "decor": "opal_pier"},
}
WALKED = "gfpqsv|"
BROAD, FINE = smooth_noise(14, 21) - 0.5, smooth_noise(5, 22) - 0.5


def curve(points, step=12):
    """Une courbe douce qui passe par tous ses points (Catmull-Rom)."""
    spots, out = np.array(points, float), []
    for i in range(len(spots) - 1):
        before, here, there, after = spots[max(i - 1, 0)], spots[i], spots[i + 1], spots[min(i + 2, len(spots) - 1)]
        for t in np.linspace(0, 1, max(step, int(np.hypot(*(there - here)) * 3)), endpoint=False):
            bend, turn = 2 * before - 5 * here + 4 * there - after, 3 * here - before - 3 * there + after
            out.append(0.5 * (2 * here + (there - before) * t + bend * t ** 2 + turn * t ** 3))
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
        runs = {(int(a), int(b)) for a, b in zip(edges[::2], edges[1::2])}
        rects += [{"x": a, "y": top, "l": b - a, "h": y - top} for (a, b), top in open_runs.items() if (a, b) not in runs]
        open_runs = {run: open_runs.get(run, y) for run in runs}
    return sorted(rects, key=lambda one: (one["y"], one["x"]))


def nature():
    """La côte sans les hommes : la mer, la plage, les falaises, les dunes, l'herbe et les bois."""
    plateau = inland(plan.PLATEAU)
    land = inland(plan.SHORE) | plateau
    grid = np.where(land, "s", "~")
    grid[grown(land, plan.SHALLOW) & ~land] = "w"
    grid[plateau] = "g"
    grid[plateau & (BROAD + FINE * 0.5 > 0.2)] = "f"
    (top, bottom), near = plan.DUNES["y"], grown(plateau, plan.DUNES["reach"])
    dune = land & ~plateau & near & (grid_y >= top) & (grid_y < bottom) & (grid_x > plan.GRIS_NEZ_EAST)
    grid[dune & (FINE > 0.06)], grid[dune & (FINE > 0.3)] = "v", "a"
    left, right = plan.ROCKS["x"]
    first, last = plan.ROCKS["y"]
    tide = grown(land, 6) & ~grown(plateau, plan.RIM + 4) & (grid_x >= left) & (grid_x < right) & (grid_y >= first) & (grid_y < last)
    # au pied du cap, une bande de plage reste libre : on en fait le tour
    grid[tide & (smooth_noise(4, 23) > 0.7)] = "C"
    grid[cliffs(plateau, land)] = "C"
    border = np.minimum(SIZE - 1 - grid_x, np.where(grid_x > 120, np.minimum(grid_y, SIZE - 1 - grid_y), SIZE - 1 - grid_y)) + BROAD * 14
    grid[plateau & ((border < 5) | (BROAD + FINE > 0.5) & (grid_x > 90))] = "t"
    return grid


def build():
    grid = nature()
    for x0, y0, x1, y1 in plan.FIELDS:
        grid[y0:y1, x0:x1] = "f"
    village = filled(plan.SQUARE)
    clear = grown(village, 8)
    for _, x, y, width, height in plan.BUILDINGS:     # autour d'une maison, de l'herbe rase : le toit de la suivante ne cache pas sa porte
        clear[y - 4:y + height + 3, x - 3:x + width + 3] = True
    grid[clear & np.isin(grid, ["t", "f"])] = "g"
    for route in plan.ROUTES:
        cells = paint(grid, route["points"], route["width"], "p")
        grid[grown(cells, 1) & (grid == "t")] = "g"
    paint(grid, plan.STREET["points"], plan.STREET["width"], "q")
    grid[village] = "q"
    for pier in plan.PIERS:                           # depuis la dernière case d'eau avant la plage du sud, vers le nord
        column = np.flatnonzero(np.isin(grid[:, pier["x"]], ["w", "~"]))
        grid[column[-1] - pier["length"] + 1:column[-1] + 1, pier["x"]] = "|"

    objects = [{"genre": "depart", "x": plan.START[0], "y": plan.START[1], "dir": NORTH}]
    objects += [{"genre": "batiment", "motif": name, "x": x, "y": y, "l": width, "h": height} for name, x, y, width, height in plan.BUILDINGS]
    objects += [{"genre": "meuble", "motif": name, "x": x, "y": y, "l": width, "h": height} for name, x, y, width, height in plan.FURNITURE]
    objects += [{"genre": "panneau", "x": x, "y": y, "texte": [text]} for x, y, text in plan.SIGNS]
    taken = np.zeros((SIZE, SIZE), dtype=bool)
    for thing in objects[1:]:
        spot = np.s_[thing["y"]:thing["y"] + thing.get("h", 1), thing["x"]:thing["x"] + thing.get("l", 1)]
        name = thing.get("motif", "panneau")
        if taken[spot].any() or np.isin(grid[spot], ["w", "~", "|"]).any() or (np.isin(grid[spot], ["C"]).any() and name != "cave_mouth"):
            raise SystemExit(f"Côte d'Opale : {name} ({thing['x']}, {thing['y']}) est sur un autre objet, dans l'eau ou dans la falaise")
        taken[spot] = True
        if name != "cave_mouth":
            grid[spot] = np.where(np.isin(grid[spot], ["t", "f", "v", "a"]), np.where(np.isin(grid[spot], ["v", "a"]), "s", "g"), grid[spot])
    walk = np.isin(grid, list(WALKED)) & ~taken
    lost = walk & ~reached(walk, plan.START)
    grid[lost & np.isin(grid, ["g", "f", "p"])], grid[lost & np.isin(grid, ["s", "v"])] = "t", "C"
    water = np.isin(grid, ["w", "|"])
    return {"grille": ["".join(row) for row in grid], "legende": LEGEND, "objets": objects, "zonesPeche": [
        {"id": "shore", "nom": "Bord de mer", "liste": "mer-bord", "rects": rows_of(water)},
        {"id": "open-sea", "nom": "Le large", "liste": "mer-large", "rects": rows_of(grid == "~")}]}, int(lost.sum())


def main():
    made, lost = build()
    MAP_FILE.parent.mkdir(parents=True, exist_ok=True)
    MAP_FILE.write_text(json.dumps({"generee": GENERATED, **made}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    cells = "".join(made["grille"])
    names = {"mer": "w~|", "plage et dunes": "sva", "falaises et rochers": "C", "herbe et champs": "gf", "bois": "t", "chemins": "p", "pavé": "q"}
    shares = ", ".join(f"{name} {sum(map(cells.count, letters)) / len(cells):.1%}" for name, letters in names.items())
    print(f"Côte d'Opale : {shares} ; {lost} cases fermées, hors d'atteinte")


if __name__ == "__main__":
    main()
