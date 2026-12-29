"""Où vivent les bestioles que Rodolphe a zonées (zonage.json) : des places tirées dans ses zones, une fois pour toutes, sur
des cases qui leur vont. Lu par art/maps/generate.py. Genre d'une place : 0 à terre, 1 cachée dans un fourré, 2 dans l'eau."""
import json
import random
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "outils"))
from added_creatures import added, registry                          # noqa: E402
LAND, HIDDEN, WATER = 0, 1, 2
CELLS_PER_PLACE, MOST = {LAND: 60, HIDDEN: 12, WATER: 70}, {LAND: 8, HIDDEN: 6, WATER: 5}
BUSHES = ("bulrush", "soft_rush", "alder", "willow", "reeds", "tall_grass", "iris", "meadowsweet", "loosestrife", "hemp_agrimony", "cauliflowers", "haycock")


def around(mask, distance):
    grown = mask.copy()
    for _ in range(distance):
        wide = grown.copy()
        wide[1:] |= grown[:-1]
        wide[:-1] |= grown[1:]
        wide[:, 1:] |= grown[:, :-1]
        wide[:, :-1] |= grown[:, 1:]
        grown = wide
    return grown


def wildlife(result, terrain):
    kinds, decors = result["zone"], result["decors"].astype(str)
    reached = terrain.reach(kinds, result["start"], result["decor_blocked"])[1].astype(bool)
    roads = np.isin(kinds, (terrain.PATH, terrain.STREET, terrain.BOARDWALK))
    land = reached & ~roads & (decors == "")
    bush = np.isin(kinds, (terrain.REEDS, terrain.TALL_GRASS, terrain.WOOD)) & (decors == "")
    for name in BUSHES:
        bush |= np.char.find(decors, name) >= 0
    exits = reached & ~bush & (decors == "")
    grounds = {LAND: land & ~bush, HIDDEN: bush & around(exits, 1), WATER: np.isin(kinds, terrain.WET) & (decors == "") & around(reached, 4)}
    looks = json.loads((ROOT / "art/sources/marsh_wild.json").read_text(encoding="utf-8"))["creatures"]
    creatures = json.loads((HERE / "bestioles.json").read_text(encoding="utf-8"))
    order = {creature["code"]: index for index, creature in enumerate(creatures)}
    ys, xs = np.mgrid[:kinds.shape[0], :kinds.shape[1]]
    zones, places = [], []
    for zone in json.loads((HERE / "zonage.json").read_text(encoding="utf-8")):
        creature, draw = creatures[order[zone["code"]]], random.Random(f"{zone['code']}:{zone['x']}:{zone['y']}")
        modes = [] if creature["rencontre"] == "Pêche exclusive" else [HIDDEN if creature["type"] == "Verdure" else LAND]
        modes += [WATER] if creature["rencontre"] != "Terrestre" else []
        inside = (xs - zone["x"]) ** 2 + (ys - zone["y"]) ** 2 <= zone["r"] ** 2
        zones.append([order[zone["code"]], zone["x"], zone["y"], zone["r"]])
        for mode in modes:
            cells = [(int(x), int(y)) for y, x in zip(*np.nonzero(inside & grounds[mode]))]
            wanted, kept = min(MOST[mode], max(1, round(len(cells) / CELLS_PER_PLACE[mode]))), []
            draw.shuffle(cells)
            for gap in (7, 4, 1):                      # d'abord bien espacées, puis ce qui reste
                for x, y in cells:
                    if len(kept) < wanted and all(abs(x - a) + abs(y - b) >= gap for a, b in kept):
                        kept.append((x, y))
            if not kept:
                print(f"aucune place : {zone['nom']} en ({zone['x']}, {zone['y']}), genre {mode}")
            for x, y in kept:
                out = next(((x + dx, y + dy) for dx, dy in ((0, 1), (1, 0), (-1, 0), (0, -1)) if exits[y + dy, x + dx]), (x, y)) if mode == HIDDEN else (x, y)
                places.append([order[zone["code"]], mode, x, y, *out])
    def traits(record):                                   # son rôle, et les trois stats qui comptent à la pêche (D43)
        return {"role": record["role"], "stats": record["s"][1:4], **({"night": True} if record.get("periode") == "nuit" else {})}
    new = added()
    records = {**registry(), **{one["record"]["code"]: one["record"] for one in new}}
    species = [{"code": creature["code"], "name": creature["nom"].replace("'", "’"), "type": creature["type"], "rarity": creature["rarete"], **traits(records[creature["code"]]),
                **{key: looks[creature["code"]][key] for key in ("idle", "times", "walk")}} for creature in creatures]
    # livrées avec leur propre fiche (D50) : pas de zone, l'appât et l'heure décident
    for one in new:
        record = one["record"]
        if not one.get("bait"):
            continue
        species.append({"code": record["code"], "name": record["n"], "type": record["t"], "types": record["types"], "rarity": record["rarete"], **traits(record),
                        "bait": one["bait"], **{key: looks[record["code"]][key] for key in ("idle", "times", "walk")}})
    return {"species": species, "zones": zones, "places": places}
