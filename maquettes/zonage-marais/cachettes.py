"""Dans quoi se cache un objet posé par Rodolphe : la règle, partagée par l'outil de placement (fabriquer.py) et la carte du
jeu (art/maps/generate.py). Les décors et leurs noms : cachettes.json. Les objets posés : objets-places.json."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
RULES = json.loads((HERE / "cachettes.json").read_text(encoding="utf-8"))
KNOWN = {**RULES["casse"], **RULES["arbre"]}


def hiding_places(result, terrain):
    """places[y][x] : None si rien n'est possible là, « barrel » pour un tonneau ajouté, sinon le nom du décor qui cache.
    Il faut pouvoir se tenir juste à côté pour frapper."""
    reached = terrain.reach(result["zone"], result["start"], result["decor_blocked"])[1].astype(bool)
    beside = reached.copy()
    beside[1:], beside[:-1] = beside[1:] | reached[:-1], beside[:-1] | reached[1:]
    beside[:, 1:], beside[:, :-1] = beside[:, 1:] | reached[:, :-1], beside[:, :-1] | reached[:, 1:]
    wet = {int(kind) for kind in terrain.WET}

    def place(x, y):
        decor = str(result["decors"][y, x])
        if not beside[y, x]:
            return None
        if decor in KNOWN:
            return decor
        free = decor == "" and (reached[y, x] or int(result["zone"][y, x]) in wet) or decor in RULES["dessus"]
        return "barrel" if free else None

    height, width = reached.shape
    return [[place(x, y) for x in range(width)] for y in range(height)]


def stashes(result, terrain):
    """Les objets posés, pour le jeu : [identifiant, x, y, objet, genre], genre « barrel », « decor » ou « tree ». Un objet posé
    là où rien ne se casse va dans la cachette libre la plus proche ; le fichier de Rodolphe ne change pas."""
    store = HERE / "objets-places.json"
    placed, places = json.loads(store.read_text(encoding="utf-8")) if store.exists() else [], hiding_places(result, terrain)
    spots = [(x, y) for y, row in enumerate(places) for x, place in enumerate(row) if place]
    good = [thing for thing in placed if places[thing["y"]][thing["x"]]]
    taken, found = set(), []
    for thing in good + [thing for thing in placed if thing not in good]:
        x, y = thing["x"], thing["y"]
        spot = min((spot for spot in spots if spot not in taken), key=lambda spot: (abs(spot[0] - x) + abs(spot[1] - y), spot))
        if spot != (x, y):
            print(f"{thing['nom']} : ({x}, {y}) impossible, mis en {spot}")
        taken.add(spot)
        place = places[spot[1]][spot[0]]
        found.append([thing["id"], *spot, thing["code"], "barrel" if place == "barrel" else "tree" if place in RULES["arbre"] else "decor"])
    return found
