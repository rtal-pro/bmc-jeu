"""Le foisonnement du marais (lot 8, D33) : les objets posés, par petites scènes (saynètes) là où quelqu'un s'en sert,
puis le comblement « pas d'écran vide » (cahier, « Les objets et le foisonnement »).

Un objet est un décor d'une case (D22), posé comme la flore : jamais sur un passage (chemin, rue, ponton, route), ni
devant une porte, un lieu, le départ, un panneau, une barque (`barred`), ni là où il couperait un passage
(`can_block`) ; un objet qui se traverse (PASSABLE) n'a pas besoin de la règle. Sur la lisière d'une roselière ou d'un
bois (une case qui bloque déjà, à côté d'une case où l'on marche), il prend la place du décor du fond. Les scènes d'abord :
- dans le potager de chaque abri, trois outils et cageots ;
- au pied de chaque ponton de pêche, deux objets de pêche, et des canards appelants sur l'eau, un ponton sur deux ;
- près de chaque cabane, moulin et repère, ce que son métier y laisse (CONSTRUCTION_SCENES), hors de ses abords
  dégagés (D23 : rien qui bloque à 3 cases d'une petite construction, test_houses_stand_in_the_clear) ;
- les potrelles de rechange sur la berge de chaque vanne ;
- la trouvaille de chaque îlot secret, une par îlot, sans répétition (ISLET_FINDS) ;
- dans les jardins de la ville, un objet près de chaque bâtiment (la rue reste libre : toute la ville est rue, D25).
Puis le comblement : tant qu'une case où le héros peut se tenir voit un écran (VIEWS, en cases) sans objet posé ni
construction, un objet de son coin (la prairie, la berge, le bois, la ville, l'eau) est posé au plus près d'elle : la
terre d'abord, puis l'herbe fauchée du halage et des berges de mare (`soft` : seulement un andain, qui se traverse),
l'eau (des appelants) en dernier.
"""
import numpy as np

import flora
from terrain import BOARDWALK, CANAL, DEEP, GARDEN, MUD, PATH, REEDS, SIZE, STREET, WATER, WOOD

# L'écran du héros, en cases (colonnes, rangs), aux deux sens de l'iPad : mesuré en jeu le 21/12 (src/rendu/monde.js,
# vue : 18,4 × 12,8 cases en paysage, 12,8 × 18,4 en portrait ; D33), arrondi à la case pleine qui le contient.
VIEWS = ((19, 13), (13, 19))
# Ce qui se traverse (son type dans levels/marsh/tileset.js n'est pas « mur ») ; tout le reste bloque.
PASSABLE = {"marsh_windrow", "marsh_big_nest", "marsh_decoy_ducks"}
# Ce qui se pose sur l'eau libre et calme (un décor « eau_calme »).
AFLOAT = {"marsh_decoy_ducks"}

GARDEN_SETS = (("marsh_crates_cauliflower", "marsh_basket_leeks", "marsh_spade_fork"),
               ("marsh_wheelbarrow", "marsh_crate_empty", "marsh_seed_frame"),
               ("marsh_basket_leeks", "marsh_spade_fork", "marsh_crate_empty"),
               ("marsh_seed_frame", "marsh_crates_cauliflower", "marsh_wheelbarrow"))
PIER_SETS = (("marsh_eel_traps", "marsh_oars"), ("marsh_fish_basket", "marsh_mooring_post"),
             ("marsh_net_drying", "marsh_eel_traps"), ("marsh_oars", "marsh_fish_basket"))
CONSTRUCTION_SCENES = {
    "marsh_cabin_fisher": ("marsh_net_drying", "marsh_eel_traps", "marsh_fish_basket"),
    "marsh_cabin_ferry": ("marsh_oars", "marsh_mooring_post"),
    "marsh_cabin_keeper": ("marsh_hand_pump", "marsh_log_pile"),
    "marsh_cabin_ruin": ("marsh_willow_faggots", "marsh_dredge_mound"),
    "marsh_cabin_mud": ("marsh_dredge_mound", "marsh_wheelbarrow"),
    "marsh_mill_post": ("marsh_haycock", "marsh_windrow", "marsh_handcart"),
    "marsh_mill_water": ("marsh_stop_planks", "marsh_crates_stack"),
    "marsh_mill_pump": ("marsh_willow_faggots", "marsh_stop_planks"),
    "marsh_washhouse": ("marsh_hand_pump", "marsh_bench"),
    "marsh_great_tree": ("marsh_bench",),
    "marsh_observatory": ("marsh_fence",),
}
ISLET_FINDS = ("marsh_skep_hive", "marsh_big_nest", "marsh_mossy_chest", "marsh_upturned_boat", "marsh_bench",
               "marsh_stork_platform")
TOWN_OBJECTS = ("marsh_barrels", "marsh_flower_tub", "marsh_crates_stack", "marsh_bench", "marsh_handcart")
# Le comblement : l'objet d'un coin, selon la case (le premier coin qui la décrit) ; chacun tourne dans sa liste.
FILL = (("eau", ("marsh_decoy_ducks",)),
        ("berge", ("marsh_eel_traps", "marsh_willow_faggots", "marsh_mooring_post", "marsh_dredge_mound")),
        ("chemin", ("marsh_milestone", "marsh_flemish_gate", "marsh_fence")),
        ("ville", TOWN_OBJECTS),
        ("potager", ("marsh_crate_empty", "marsh_basket_leeks", "marsh_spade_fork")),
        ("bois", ("marsh_log_pile", "marsh_willow_faggots")),
        ("gadoue", ("marsh_dredge_mound",)),
        ("prairie", ("marsh_haycock", "marsh_fence", "marsh_log_pile", "marsh_haycock", "marsh_flemish_gate",
                     "marsh_stork_platform")))
# Ce que l'écran compte pour « un objet posé » parmi les décors : les objets de ce module et l'arrosoir des potagers
# (les vannes et l'épave sont comptées par le générateur, depuis le plan).
COUNTED_DECORS = tuple(sorted({name for group in GARDEN_SETS + PIER_SETS + tuple(CONSTRUCTION_SCENES.values())
                               + (ISLET_FINDS, TOWN_OBJECTS) + tuple(names for _, names in FILL) for name in group}
                              | {"marsh_stop_planks", "marsh_decoy_ducks", "marsh_windrow", "marsh_watering_can"}))
# Et les tours et les portes de l'enceinte (lot 5) : ce sont des constructions.
COUNTED_PREFIXES = ("marsh_tower_", "marsh_gate_")
STORKS_AT_MOST = 3                    # des plateformes à cigogne : trois sur la carte, pas une par pré
SCENE_NEAR, SCENE_FAR = 4, 6           # une scène se pose entre 4 et 6 cases de sa construction : ses abords dégagés
                                      # (3 cases, D23) restent libres


class Layer:
    """Les objets posés : la couche des décors (`names`), la marche (`walk`, mise à jour) et ce qui ne se prend pas."""

    def __init__(self, names, zone, walk, barred, soft, bank, can_block):
        self.names, self.zone, self.walk, self.barred, self.can_block = names, zone, walk, barred, can_block
        self.soft, self.bank = soft, bank
        self.placed = []

    def free(self, name, x, y, on_bank=False):
        """La case (x, y) peut-elle recevoir l'objet `name` ? `on_bank` : la scène d'un ponton, dont la pêche se pose
        sur la berge où il part."""
        if not (1 <= x < SIZE - 1 and 1 <= y < SIZE - 1) or self.names[y, x] or self.barred[y, x]:
            return False
        if name not in PASSABLE and (self.soft[y, x] or self.bank[y, x] and not on_bank):
            return False                              # rien qui y barre le pas (voir place_objects)
        kind = self.zone[y, x]
        if name in AFLOAT:
            return kind in (WATER, DEEP) and bool(self.afloat[y, x])
        if kind in (REEDS, WOOD):                     # la lisière : elle bloque déjà, l'objet y prend la place du fond
            return name not in PASSABLE and bool(self.edge[y, x])
        if not self.walk[y, x] or kind in (PATH, BOARDWALK, STREET):
            return False
        return name in PASSABLE or self.can_block(self.walk, x, y)

    def put(self, name, x, y):
        self.names[y, x] = name
        if name not in PASSABLE and name not in AFLOAT:
            self.walk[y, x] = False
        self.placed.append((name, x, y))

    def near(self, name, cells, origin, on_bank=False):
        """Pose `name` sur la première case libre de `cells`, la plus proche de `origin` ; rend la case ou None."""
        origin_x, origin_y = origin
        for x, y in sorted(cells, key=lambda cell: (abs(cell[0] - origin_x) + abs(cell[1] - origin_y), cell[1], cell[0])):
            if self.free(name, x, y, on_bank):
                self.put(name, x, y)
                return x, y
        return None


def ring_around(thing, near, far):
    """Les cases autour de l'emprise d'une construction, entre `near` et `far` cases d'elle (le plus grand écart des
    deux axes)."""
    x, y, width, depth = thing["x"], thing["y"], thing["l"], thing["h"]
    gap = lambda cell_x, cell_y: max(x - cell_x, cell_x - (x + width - 1), y - cell_y, cell_y - (y + depth - 1))
    return [(cell_x, cell_y) for cell_y in range(y - far, y + depth + far) for cell_x in range(x - far, x + width + far)
            if near <= gap(cell_x, cell_y) <= far]


def kept_walkable(zone, constructions, ponds, banks):
    """Où seul un objet qui se traverse se pose : `soft`, les abords dégagés d'une construction (3 cases, son potager
    excepté : D23, test_houses_stand_in_the_clear) ; `bank`, le halage et les berges fauchées (`banks`) et les deux
    cases de terre qui quittent une grande mare (`ponds`, ses cases (y, x) ; D23, test_big_ponds_have_a_walkable_bank)."""
    soft = np.zeros(zone.shape, dtype=bool)
    for thing in constructions:
        x, y, width, depth = thing["x"], thing["y"], thing["l"], thing["h"]
        soft[max(0, y - 3):y + depth + 3, max(0, x - 3):x + width + 3] = True
    soft &= zone != GARDEN
    pond = np.zeros(zone.shape, dtype=bool)
    for cells in ponds:
        pond[tuple(np.array(cells).T)] = True
    band = np.zeros(zone.shape, dtype=bool)
    for step in (1, 2):
        band[step:] |= pond[:-step]
        band[:-step] |= pond[step:]
        band[:, step:] |= pond[:, :-step]
        band[:, :-step] |= pond[:, step:]
    return soft, banks | band & ~np.isin(zone, (WATER, DEEP, CANAL))


def jetty_root(zone, end_x, end_y, step_x, step_y):
    """La case de terre d'où part un ponton de pêche : on remonte ses planches depuis son bout."""
    x, y = end_x, end_y
    while 0 <= x < SIZE and 0 <= y < SIZE and zone[y, x] == BOARDWALK:
        x, y = x - step_x, y - step_y
    return x, y


def corner_of(zone, town, x, y):
    """Le coin d'une case, pour le comblement (FILL) : eau, ville, berge, chemin, potager, bois, gadoue ou prairie."""
    if zone[y, x] in (WATER, DEEP):
        return "eau"
    if town[y, x]:
        return "ville"
    if zone[y, x] == REEDS:
        return "berge"
    around = zone[max(0, y - 1):y + 2, max(0, x - 1):x + 2]
    if np.isin(around, (WATER, DEEP, CANAL)).any():
        return "berge"
    if np.isin(around, (PATH,)).any():
        return "chemin"
    return {GARDEN: "potager", WOOD: "bois", MUD: "gadoue"}.get(int(zone[y, x]), "prairie")


def unseen_windows(shown, stand):
    """Les cases où le héros peut se tenir (`stand`) dont l'un des deux écrans (VIEWS, centrés sur lui, poussés dans
    la carte à ses bords) ne montre rien de `shown`."""
    table = np.pad(shown.astype(np.int32), ((1, 0), (1, 0))).cumsum(0).cumsum(1)
    ys, xs = np.mgrid[0:SIZE, 0:SIZE]
    empty = np.zeros(shown.shape, dtype=bool)
    for columns, rows in VIEWS:
        top, left = np.clip(ys - rows // 2, 0, SIZE - rows), np.clip(xs - columns // 2, 0, SIZE - columns)
        bottom, right = top + rows, left + columns
        empty |= table[bottom, right] - table[top, right] - table[bottom, left] + table[top, left] == 0
    return stand & empty


def place_objects(names, zone, walk, barred, soft, bank, can_block, scenes, stand, shown, town):
    """Pose les scènes puis le comblement dans `names` (la couche des décors, mise à jour) ; `walk` suit chaque objet
    qui bloque. `barred` : les cases qu'aucun objet ne prend ; `soft` : celles où seul un objet qui se traverse se
    pose (les abords dégagés d'une construction) ; `bank` : de même, sauf pour la pêche au pied d'un ponton (le chemin
    de halage, la berge fauchée et les deux cases qui quittent une grande mare : un andain y sèche) ; `scenes` : ce qu'accompagnent les scènes (dictionnaire :
    gardens, jetties, constructions, sluices, islets, buildings) ; `stand` : les cases où le héros peut se tenir ;
    `shown` : ce que l'écran compte déjà (constructions, bâtiments, panneaux, barques, ouvrages) ; `town` : l'enceinte.
    Rend la liste des objets posés (nom, x, y) et les cases dont un écran reste vide faute de case libre."""
    layer = Layer(names, zone, walk, barred, soft, bank, can_block)
    layer.afloat = flora.open_water(zone) & np.isin(zone, (WATER, DEEP))
    layer.edge = np.isin(zone, (REEDS, WOOD)) & flora.near(walk, 1) & (names == "")
    square = lambda x, y, reach: [(x + dx, y + dy) for dy in range(-reach, reach + 1) for dx in range(-reach, reach + 1)]
    for index, shelter in enumerate(scenes["gardens"]):
        # Dans le potager (la terre du potager n'est pas un abord à dégager, D24), sinon un peu plus loin.
        beds = [(x, y) for x, y in ring_around(shelter, 1, 5) if 0 <= x < SIZE and 0 <= y < SIZE and zone[y, x] == GARDEN]
        for name in GARDEN_SETS[index % len(GARDEN_SETS)]:
            corner = (shelter["x"] + shelter["l"], shelter["y"] + shelter["h"])
            layer.near(name, beds, corner) or layer.near(name, ring_around(shelter, SCENE_NEAR, SCENE_FAR), corner)
    for index, (end_x, end_y, step_x, step_y) in enumerate(scenes["jetties"]):
        root_x, root_y = jetty_root(zone, end_x, end_y, step_x, step_y)
        for name in PIER_SETS[index % len(PIER_SETS)]:
            layer.near(name, square(root_x, root_y, 3), (root_x, root_y), on_bank=True)
        if index % 2 == 0:
            off_x, off_y = end_x + 2 * step_x, end_y + 2 * step_y
            layer.near("marsh_decoy_ducks", square(off_x, off_y, 2), (off_x, off_y))
    for thing in scenes["constructions"]:
        for name in CONSTRUCTION_SCENES.get(thing["motif"], ()):
            layer.near(name, ring_around(thing, SCENE_NEAR, SCENE_FAR), (thing["x"] + thing["l"], thing["y"] + thing["h"]))
    for sluice_x, sluice_y in scenes["sluices"]:
        layer.near("marsh_stop_planks", square(sluice_x, sluice_y, 5), (sluice_x, sluice_y))
    for index, (islet_x, islet_y) in enumerate(scenes["islets"]):
        layer.near(ISLET_FINDS[index % len(ISLET_FINDS)], square(islet_x, islet_y, 4), (islet_x, islet_y))
    for index, building in enumerate(scenes["buildings"]):
        layer.near(TOWN_OBJECTS[index % len(TOWN_OBJECTS)], ring_around(building, 1, 3),
                   (building["x"], building["y"] + building["h"]))
    hopeless = fill_screens(layer, stand, shown, town, scenes["islets"])
    return layer.placed, hopeless


def fill_screens(layer, stand, shown, town, islets):
    """Le comblement « pas d'écran vide » : tant qu'une case où le héros se tient voit un écran vide, l'objet de son
    coin, au plus près d'elle (à 6 cases au plus : dans ses deux écrans). Rend les cases dont un écran reste vide
    faute de case libre."""
    shown = shown.copy()
    for _, x, y in layer.placed:
        shown[y, x] = True
    reach = min(min(view) for view in VIEWS) // 2
    turns, storks, hopeless = {}, 0, np.zeros(shown.shape, dtype=bool)
    choices_of = dict(FILL)
    while True:
        empty = unseen_windows(shown, stand) & ~hopeless
        if not empty.any():
            return hopeless
        target_y, target_x = (int(value) for value in np.argwhere(empty)[0])
        window = [(target_x + dx, target_y + dy) for dy in range(-reach, reach + 1) for dx in range(-reach, reach + 1)
                  if 1 <= target_x + dx < SIZE - 1 and 1 <= target_y + dy < SIZE - 1]
        # La terre d'abord, au plus près ; l'herbe fauchée (un andain) ensuite ; l'eau (les appelants) en dernier.
        order = lambda cell: (layer.zone[cell[1], cell[0]] in (WATER, DEEP), bool(layer.soft[cell[1], cell[0]] | layer.bank[cell[1], cell[0]]),
                              abs(cell[0] - target_x) + abs(cell[1] - target_y), cell[1], cell[0])
        for x, y in sorted(window, key=order):
            corner = corner_of(layer.zone, town, x, y)
            choices = choices_of[corner]
            name = choices[turns.get(corner, 0) % len(choices)]
            beside_islet = any(max(abs(x - islet_x), abs(y - islet_y)) <= 4 for islet_x, islet_y in islets)
            if name == "marsh_stork_platform" and (storks >= STORKS_AT_MOST or beside_islet):   # un îlot garde sa seule trouvaille
                name = choices[0]
            if layer.soft[y, x] or layer.bank[y, x]:
                name = "marsh_windrow"
            if layer.free(name, x, y):
                layer.put(name, x, y)
                turns[corner] = turns.get(corner, 0) + 1
                storks += name == "marsh_stork_platform"
                shown[y, x] = True
                if name == "marsh_haycock":           # un meulon a son andain à côté, quand la place y est
                    layer.near("marsh_windrow", [(x - 1, y + 1), (x + 1, y + 1), (x - 1, y), (x + 1, y)], (x, y + 1))
                break
        else:
            hopeless[target_y, target_x] = True
