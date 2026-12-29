"""La clairière du grand arbre (D58 ; Rodolphe : « le carré d'herbe devant l'arbre n'est pas très naturel », « une orée des
différentes plantes qu'on a et des plus colorées autour de l'arbre et proprement », « que les chemins soient mieux
travaillés »). Autour du tronc, tout suit une ellipse au bord ondulé, jamais un rectangle :
- le sol (`lay_ground`, avant la grille de la carte) : l'herbe verte à la place de la pelouse carrée des abords, un anneau de
  prairie fleurie, un parvis de terre arrondi devant la porte, et les chemins qui y mènent sans cran ;
- l'orée (`plant_edge`, une fois tout posé) : deux rangs de fleurs, les basses dedans, les hautes dehors, une espèce par
  massif ; la menthe, qu'on traverse, ouvre les passages et borde les chemins. Rien ne bloque à 3 cases du tronc (D23), ni un
  passage (generate.can_block)."""
import flora
import numpy as np
import terrain
from soils import near, near_four
from terrain import grid_x, grid_y

HOST = "marsh_great_tree"
WIDE, DEEP = 9.0, 6.6                                      # les demi-axes du pied de l'orée, en cases
# Par massif, au fil du tour : (l'espèce basse du premier rang, la haute du second). Deux voisins en partagent une : trois
# espèces au plus se côtoient (D23, test_flora_is_not_crowded ; flora.has_room le garantit case par case).
# De l'ouest, par le nord : le sud, qu'on voit de face, a l'iris et la salicaire.
BEDS = (("marsh_water_mint", "marsh_loosestrife"), ("marsh_iris", "marsh_meadowsweet"), ("marsh_water_mint", "marsh_meadowsweet"),
        ("marsh_water_mint", "marsh_hemp_agrimony"), ("marsh_iris", "marsh_yellow_loosestrife"),
        ("marsh_iris", "marsh_yellow_loosestrife"), ("marsh_iris", "marsh_loosestrife"), ("marsh_iris", "marsh_loosestrife"))
# Les espèces de terre que compte la règle des trois (le jonc, le touradon… poussent déjà par là).
LAND = tuple({name for bed in BEDS for name in bed}) + ("marsh_soft_rush", "marsh_tussock", "marsh_bur_reed", "marsh_bulrush")
PASSABLE = ("marsh_water_mint",)
GREEN = ("marsh_meadow", "marsh_meadow_flowers", "marsh_meadow_mown", "marsh_pasture")
TRODDEN = ("marsh_path", "marsh_track")


def host_of(constructions):
    return next((thing for thing in constructions if thing["motif"] == HOST), None)


def spread(tree):
    """La distance de chaque case au tronc, comptée en ellipses (1 : le pied de l'orée), au bord ondulé ; et son angle."""
    centre_x, centre_y = tree["x"] + tree["l"] / 2 - 0.5, tree["y"] + tree["h"] / 2 - 0.5
    across, down = (grid_x - centre_x) / WIDE, (grid_y - centre_y) / DEEP
    return np.hypot(across, down) * (1 + 0.3 * (terrain.smooth_noise(4, 571) - 0.5)), np.arctan2(down, across)


def lay_ground(soils, tree):
    far, _ = spread(tree)
    patches = terrain.smooth_noise(3, 572)
    grass = np.isin(soils, GREEN)
    soils[grass & (far < 1.5) & (soils == "marsh_meadow_mown")] = "marsh_meadow"
    soils[grass & (far > 0.72) & (far < 1.42) & (patches > 0.36)] = "marsh_meadow_flowers"
    door_x, front_y = tree["x"] + tree["l"] / 2 - 0.5, tree["y"] + tree["h"]
    porch = (np.hypot((grid_x - door_x) / 3.7, (grid_y - front_y - 0.4) / 2.0) < 1) & (grid_y >= front_y)
    soils[porch & np.isin(soils, GREEN)] = "marsh_path"
    before = np.isin(soils, TRODDEN) & ~porch
    for _ in range(2):                                     # un creux entouré de chemin se remplit : plus de cran en escalier
        trodden = np.isin(soils, TRODDEN)
        around = sum(np.roll(np.roll(trodden, dy, 0), dx, 1).astype(int) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx)
        soils[(around >= 5) & np.isin(soils, GREEN) & (far < 2.2)] = "marsh_path"
    return np.isin(soils, TRODDEN) & ~before & (far < 2.2)   # ce qui devient chemin


def plant_edge(names, soils, walk, tree, barred, can_block):
    """L'orée. `names` : la couche des décors ; `walk` : ce qui se marche encore, mis à jour ; `barred` : ce qui reste libre."""
    far, angle = spread(tree)
    gaps = np.random.default_rng(574).random(far.shape)
    turn = (angle + np.pi) / (2 * np.pi)
    trodden = np.isin(soils, TRODDEN)
    close = np.zeros(far.shape, dtype=bool)
    close[tree["y"] - 3:tree["y"] + tree["h"] + 3, tree["x"] - 3:tree["x"] + tree["l"] + 3] = True
    free = np.isin(soils, GREEN) & (names == "") & walk & ~barred
    free &= ~((grid_y < tree["y"] - 4) & (np.abs(grid_x - tree["x"] - tree["l"] / 2) < 7))        # derrière le tronc, on ne les verrait pas
    layers = np.where(np.isin(names, LAND), "terre", "")
    # Pas de fleur sous les racines, plus larges que l'emprise.
    free &= ~((np.abs(grid_x - tree["x"] - tree["l"] / 2 + 0.5) < 6.5) & (grid_y >= tree["y"]) & (grid_y < tree["y"] + tree["h"]))
    for row, (first, last) in enumerate(((1.0, 1.17), (1.17, 1.4))):
        for y, x in np.argwhere(free & (far >= first) & (far < last)):
            place = turn[y, x] * len(BEDS)
            if place % 1 < 0.06 or gaps[y, x] < 0.16:
                continue                                   # un massif se détache du suivant, et respire
            low, high = BEDS[int(place) % len(BEDS)]
            for name in (low, high) if row == 0 else (high, low):         # l'une n'a pas la place : l'autre
                firm = name not in PASSABLE
                if firm and (close[y, x] or not can_block(walk, x, y)) or not flora.has_room(names, layers, "terre", name, x, y):
                    continue
                names[y, x], layers[y, x] = name, "terre"
                walk[y, x] = walk[y, x] and not firm
                break
    beside = near_four(trodden, 1) & ~trodden & (far < 2.1) & (names == "") & free
    flora.plant(names, layers, "terre", "marsh_water_mint",
                beside & (terrain.smooth_noise(2, 573) > 0.56) & ~near(names == "marsh_bench", 1))
