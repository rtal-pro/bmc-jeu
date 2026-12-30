"""Les règles qui gardent le marais jouable (cahier, « Les règles qui gardent la carte jouable »), une par test, sur
la carte que le générateur écrit pour le jeu. Usage : python3 -I art/maps/test_generate.py (pas de pytest ici).
Le moteur la relit aussi, par son vérificateur, dans le rejeu (outils/replay.mjs)."""
import json
import math
import pathlib
import re
import sys
from collections import deque

import numpy as np

MAPS = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(MAPS))
import generate                                       # noqa: E402
import clearways                                      # noqa: E402
import flora                                          # noqa: E402
import marsh_plan                                     # noqa: E402
import objects                                        # noqa: E402
import ramparts                                       # noqa: E402
import shores                                         # noqa: E402
import soils as soil_rules                            # noqa: E402
import terrain                                        # noqa: E402
sys.path.insert(0, str(MAPS.parent))
from kit.charter import CELL as CELL_POINTS        # noqa: E402  les points d'une case dans les pièces

RESULT = generate.build(marsh_plan)
GAME_MAP = RESULT["map"]
SIZE = terrain.SIZE
PATHLIKE = (terrain.PATH, terrain.BOARDWALK, terrain.STREET)


def kinds_of_map():
    """Le genre de chaque case, relu dans la grille de lettres du jeu."""
    return np.array([[RESULT["letter_kinds"][letter] for letter in row] for row in GAME_MAP["grille"]])


def blocked_by_objects():
    """Comme le moteur (src/core/carte.js) : un bâtiment ou un meuble bloque son emprise, puis un panneau bloque sa case
    et une porte ouvre la sienne, même posée sur l'emprise d'un bâtiment (la porte d'une maison, D31)."""
    blocked = np.zeros((SIZE, SIZE), dtype=bool)
    for thing in GAME_MAP["objets"]:
        if thing["genre"] in ("batiment", "meuble"):
            blocked[thing["y"]:thing["y"] + thing["h"], thing["x"]:thing["x"] + thing["l"]] = True
    for thing in GAME_MAP["objets"]:
        if thing["genre"] in ("panneau", "porte"):
            blocked[thing["y"], thing["x"]] = thing["genre"] == "panneau"
    return blocked


# Le décor de chaque case (D22) : celui de la couche de décors, à défaut celui de la légende ; son type, celui que le jeu
# de tuiles du marais lui donne (un décor « mur » bloque la case).
TILESET = (MAPS.parent.parent / "levels/marsh/tileset.js").read_text(encoding="utf-8")
MOTIF_TYPES = dict(re.findall(r'motif\("([a-z0-9_]+)", \{ type: "([a-z_]+)"', TILESET))


def decors_of_map():
    layer = GAME_MAP.get("decors", {"legende": {}, "grille": ["." * SIZE] * SIZE})
    legend = GAME_MAP["legende"]
    return np.array([[layer["legende"].get(own) or legend[letter].get("decor", "") for letter, own in zip(row, own_row)]
                     for row, own_row in zip(GAME_MAP["grille"], layer["grille"])], dtype=object)


KINDS = kinds_of_map()
DECORS = decors_of_map()
BLOCKING_DECOR = np.vectorize(lambda name: MOTIF_TYPES.get(name) == "mur")(DECORS)
WALK = np.isin(KINDS, terrain.WALKABLE) & ~blocked_by_objects() & ~BLOCKING_DECOR
START = next((thing["x"], thing["y"]) for thing in GAME_MAP["objets"] if thing["genre"] == "depart")
STEPS_FROM_START = terrain.distances(WALK, START)
REACHED = STEPS_FROM_START >= 0


def nearest_reached(point_x, point_y):
    cells = np.argwhere(REACHED)
    gaps = np.abs(cells - [point_y, point_x]).max(axis=1)
    best = int(np.argmin(gaps))
    return int(cells[best][1]), int(cells[best][0]), int(gaps[best])


def test_same_plan_same_map():
    assert generate.to_json(generate.build(marsh_plan)) == generate.to_json(RESULT)


def test_map_on_disk_matches_the_plan():
    """Cahier, « Comment on fabrique la carte », point 3 : la carte fine que lit le jeu (le fichier nommé dans
    levels/marsh/level.json, maps) est celle que donne le plan aujourd'hui, et porte en tête qu'elle est générée."""
    import json
    map_files = json.loads((MAPS.parents[1] / "levels/marsh/level.json").read_text(encoding="utf-8"))["maps"]
    on_disk = (MAPS.parent.parent / map_files["marsh"]).read_text(encoding="utf-8")
    assert on_disk == generate.to_json(RESULT), "carte périmée : lancer python3 -I art/maps/generate.py"
    assert next(iter(json.loads(on_disk))) == "generee", "la carte ne porte pas en tête « générée, ne pas modifier »"


def test_every_walkable_cell_is_reached():
    lost = WALK & ~REACHED
    assert WALK[START[1], START[0]], START
    assert not lost.any(), f"{int(lost.sum())} cases praticables hors d'atteinte, dont {np.argwhere(lost)[:5].tolist()} (y, x)"


def test_landmarks_are_reached():
    problems = []
    doors = {(thing["x"], thing["y"]) for thing in GAME_MAP["objets"] if thing["genre"] == "porte"}
    for thing in GAME_MAP["objets"]:
        if thing["genre"] == "batiment":
            # Le seuil : devant sa porte (une porte du moteur sur le rang du bas de son emprise, D31), à défaut devant
            # son milieu ; la porte elle-même est atteinte aussi.
            front_row = thing["y"] + thing["h"] - 1
            door_x = next((x for x in range(thing["x"], thing["x"] + thing["l"]) if (x, front_row) in doors), None)
            threshold_x, threshold_y = (thing["x"] + thing["l"] // 2 if door_x is None else door_x), front_row + 1
            if door_x is not None and not REACHED[front_row, door_x]:
                problems.append(f"porte de {thing['motif']} en ({door_x}, {front_row})")
            if not REACHED[threshold_y, threshold_x]:
                problems.append(f"seuil de {thing['motif']} en ({threshold_x}, {threshold_y})")
    for letter, place_x, place_y, name, _ in marsh_plan.PLACES:
        _, _, gap = nearest_reached(place_x, place_y)
        if gap > 6:
            problems.append(f"{letter} {name} : la terre atteinte la plus proche est à {gap} cases")
    for garden_x, garden_y in marsh_plan.GARDENS:
        # Les planches où l'on marche (l'abri en couvre quelques-unes) : toutes atteintes.
        beds = WALK[garden_y - 4:garden_y + 4, garden_x - 5:garden_x + 5] & \
            (KINDS[garden_y - 4:garden_y + 4, garden_x - 5:garden_x + 5] == terrain.GARDEN)
        if beds.sum() < 40 or not REACHED[garden_y - 4:garden_y + 4, garden_x - 5:garden_x + 5][beds].all():
            problems.append(f"potager ({garden_x}, {garden_y}) : {int(beds.sum())} planches où l'on marche")
    if len(RESULT["constructions"]) != len(marsh_plan.CONSTRUCTIONS):
        problems.append(f"{len(RESULT['constructions'])} constructions posées sur {len(marsh_plan.CONSTRUCTIONS)}")
    for built in RESULT["constructions"]:
        if not REACHED[built["y"] + built["h"], built["x"]:built["x"] + built["l"]].any():
            problems.append(f"{built['name']} : son devant n'est pas atteint")
    for islet_x, islet_y in RESULT["secret_islets"]:
        if not REACHED[islet_y, islet_x]:
            problems.append(f"îlot secret ({islet_x}, {islet_y})")
    if len(RESULT["gates"]) != 4:
        problems.append(f"{len(RESULT['gates'])} portes de la ville au lieu de 4")
    for gate_x, gate_y in RESULT["gates"]:
        if not REACHED[round(gate_y), round(gate_x)]:
            problems.append(f"porte ({gate_x}, {gate_y})")
    if not REACHED[:, :3].any():
        problems.append("la sortie ouest n'est pas atteinte")
    assert not problems, problems


def test_every_sign_is_there_and_read():
    """Un panneau devant chaque maison et chaque construction, et celui de la sortie vers la côte, près d'elle ; on
    approche chacun (une case atteinte à côté)."""
    signs = [thing for thing in GAME_MAP["objets"] if thing["genre"] == "panneau"]
    expected = len(marsh_plan.BUILDINGS) + len(marsh_plan.CONSTRUCTIONS) + 1
    exits = [sign for sign in signs if sign["texte"][0] == "Vers la Côte d'Opale."]
    exit_x, exit_y = next((x, y) for letter, x, y, _, kind in marsh_plan.PLACES if kind == "sortie")
    problems = [] if len(signs) == expected else [f"{len(signs)} panneaux au lieu de {expected}"]
    if len(exits) != 1 or abs(exits[0]["x"] - exit_x) + abs(exits[0]["y"] - exit_y) > 10:
        problems.append(f"panneau de la sortie : {exits}")
    for sign in signs:
        if not any(REACHED[sign["y"] + step_y, sign["x"] + step_x] for step_x, step_y in terrain.STEPS):
            problems.append(f"panneau ({sign['x']}, {sign['y']}) : on ne l'approche pas")
    assert not problems, problems


def test_main_paths_are_two_wide():
    # Un chemin de 2 cases ou plus : chacune de ses cases appartient à un carré de 2 × 2 cases où l'on marche. Une
    # ligne d'une case n'en a aucun. Les pontons de pêche et les passerelles des îlots, d'une case, ne sont pas des
    # chemins.
    walkway = np.isin(KINDS, PATHLIKE + (terrain.GARDEN,)) & ~blocked_by_objects()
    in_square = terrain.in_two_by_two(walkway)
    narrow = np.argwhere(RESULT["route_cells"] & walkway & ~in_square)
    assert not len(narrow), f"{len(narrow)} cases de chemin sur une seule largeur, dont {narrow[:6].tolist()} (y, x)"


def test_paths_are_not_stairs():
    steep, total = 0.0, 0.0
    for route in RESULT["routes"]:
        steps = np.diff(np.array(route["curve"]), axis=0)
        lengths = np.hypot(steps[:, 0], steps[:, 1])
        angles = np.degrees(np.arctan2(np.abs(steps[:, 1]), np.abs(steps[:, 0])))
        steep += lengths[(angles > 30) & (angles < 60)].sum()
        total += lengths.sum()
    assert steep / total <= 0.05, f"{steep / total:.1%} de la longueur des chemins entre 30 et 60°"


def test_nobody_zigzags():
    """D85 (Rodolphe : « des zones où il faut trop changer de direction ») : aucune zone où une quinzaine de pas demande
    TOO_MANY_TURNS virages, même par le trajet le plus droit. En échec : relancer art/maps/clearways.py."""
    turns = clearways.turn_map(clearways.walkable(RESULT))
    patches = [cells for cells in terrain.islands(turns >= clearways.TOO_MANY_TURNS) if len(cells) >= clearways.CROOKED_PATCH]
    assert not patches, [(len(cells), cells[0]) for cells in patches]


def test_ponds_are_clear():
    """D86 (Rodolphe : « clean l'intérieur des étangs, pas de terre ») : aucune touffe, aucun bout de terre que l'eau
    entoure de tous côtés, hors de l'enceinte et des ouvrages."""
    alone = [cells for cells in terrain.islands(~np.isin(RESULT["zone"], terrain.WET))
             if np.isin([RESULT["zone"][cell] for cell in cells], terrain.NATURAL).all()]
    assert not alone, [(len(cells), cells[0]) for cells in alone]


def test_no_absurd_detour():
    fountain_x, fountain_y, fountain_r = marsh_plan.FOUNTAIN
    square_x, square_y, _ = nearest_reached(fountain_x, fountain_y + fountain_r + 1)
    from_square = terrain.distances(WALK, (square_x, square_y))
    detours = {}
    for letter, place_x, place_y, name, _ in marsh_plan.PLACES:
        target_x, target_y, _ = nearest_reached(place_x, place_y)
        detours[f"{letter} {name}"] = round(from_square[target_y, target_x] / math.hypot(target_x - square_x, target_y - square_y), 2)
    assert max(detours.values()) <= 1.6, detours


def test_nothing_tall_on_a_path():
    # Ce qui est haut : arbres, roseaux, remparts, et tout objet posé, sur les cases que les chemins ont posées.
    tall = np.isin(KINDS, (terrain.WOOD, terrain.REEDS, terrain.RAMPART)) | blocked_by_objects()
    blocked = np.argwhere(RESULT["route_cells"] & tall).tolist()
    objects_on_paths = [thing for thing in GAME_MAP["objets"] if thing["genre"] in ("batiment", "meuble", "panneau")
                        and np.isin(KINDS[thing["y"]:thing["y"] + thing.get("h", 1), thing["x"]:thing["x"] + thing.get("l", 1)],
                                    (terrain.PATH, terrain.BOARDWALK)).any()]
    assert not blocked and not objects_on_paths, (blocked[:5], objects_on_paths[:3])


def test_water_is_below_land():
    """Cahier, règle 6 : l'eau à l'étage 1, la terre à l'étage 3 — on pêche depuis toute berge, dans les deux règles
    de pêche de l'Atelier (celle de Saphir veut l'étage 3)."""
    legend = GAME_MAP["legende"]
    wet_kinds = (terrain.WATER, terrain.DEEP, terrain.CANAL, terrain.REEDS, terrain.BOARDWALK, terrain.FOUNTAIN)
    wet = {letter for letter in legend if RESULT["letter_kinds"][letter] in wet_kinds}   # les eaux ont leur sol (D21)
    land = set(legend) - wet
    assert wet and all(legend[letter]["etage"] == 1 for letter in wet), {letter: legend[letter] for letter in wet}
    assert all(legend[letter]["etage"] == 3 for letter in land if "decor" not in legend[letter] or legend[letter]["decor"] != "marsh_pier"), legend
    for letter in wet:
        assert RESULT["letter_kinds"][letter] not in terrain.WALKABLE or RESULT["letter_kinds"][letter] == terrain.BOARDWALK, letter


def test_shares():
    """Le cahier (marais-audomarois.md) : environ 35 % d'eau, 20 % d'herbes de marais, 20 % de prairie. Les roselières
    descendent à 10 % au moins depuis la berge fauchée des grandes mares (D23, Rodolphe : « toutes les grandes mares »,
    l'option disait « il y aura moins de roseaux sur les rives »). La prairie reste sous 27 % : 24,9 % avant l'ouverture des
    passages tortueux, 26,3 % après, étangs nettoyés (D85, D86 ; limite relevée par Rodolphe le 30/12).
    Les jardins de la ville (D31), dans l'enceinte, ne sont pas de la prairie du marais : ils n'y comptent pas."""
    zone = RESULT["zone"]
    water = np.isin(zone, terrain.WET).mean() * 100
    reeds = (zone == terrain.REEDS).mean() * 100
    meadow = (np.isin(zone, (terrain.MEADOW, terrain.TALL_GRASS)) & ~plan_enclosure()).mean() * 100
    assert 30 <= water <= 40 and 10 <= reeds <= 25 and 12 <= meadow <= 27, (round(water, 1), round(reeds, 1), round(meadow, 1))


def test_moods_are_patches():
    """Les humeurs se voient par plaques (D20 ; plan du lot 2, T10) : moins de 2 % des cases d'une humeur sont dans
    des morceaux de moins de 9 cases, et aucune humeur ne prend plus de 70 % de la surface qu'elle partage."""
    soils = RESULT["soils"]
    problems = []
    for base, moods in soil_rules.MOODS.items():
        surface = int(np.isin(soils, [base] + [mood for mood, _ in moods]).sum())
        for mood, _ in moods:
            mask = soils == mood
            crumbs = sum(len(cells) for cells in terrain.islands(mask) if len(cells) < 9)
            if not mask.any() or crumbs > 0.02 * mask.sum() or mask.sum() > 0.7 * surface:
                problems.append(f"{mood} : {int(mask.sum())} cases sur {surface}, {crumbs} en miettes")
    assert not problems, problems


def test_every_marsh_soil_is_laid():
    """Chaque sol du jeu de tuiles du marais est posé sur la carte (plan du lot 2, T10), sauf ceux des lots suivants :
    les planches des pontons (lot 4), la terre du chemin de ronde et les briques des ruelles (lot 5), et ceux que D23
    retire de la carte (la ville n'a qu'un pavé : ni pavés en rangs, ni dalles ; ils restent au catalogue)."""
    tileset = (MAPS.parents[1] / "levels/marsh/tileset.js").read_text(encoding="utf-8")
    declared = re.findall(r'paintedTerrain\("([a-z_]+)"', tileset)
    later = {"marsh_planks", "marsh_wall_walk", "marsh_herringbone"} | {"marsh_street", "marsh_slabs"}
    laid = set(RESULT["soils"].ravel().tolist())
    assert len(declared) == 22, declared                 # les 20 du lot 2, le pavé herbu et son second rang (lot 5)
    assert not [soil for soil in declared if soil not in laid and soil not in later], sorted(set(declared) - laid - later)



def test_town_has_one_paving():
    """D23 (Rodolphe : « c'est un village ou c'est une ville ? il faut de la cohérence ») : toute la ville est pavée des
    pavés irréguliers ; seuls la place (l'éventail) et le pied des murs (le talus, et le pavé herbu qui le borde :
    les mêmes pierres, de la mousse dans les joints, tâche 36) ont leur sol."""
    town = RESULT["soils"][KINDS == terrain.STREET]
    others = sorted(set(town.tolist()) - {"marsh_yard", "marsh_square", "marsh_rampart_bank", "marsh_weedy_yard",
                                          "marsh_weedy_yard_light"})
    assert not others, {soil: int((town == soil).sum()) for soil in others}


def mud_problems(kinds, soils):
    """Ce qui contredit le sens de la gadoue (D23) : une case craquelée qui touche l'eau, une case de gadoue qui touche
    une terre sèche sans être craquelée (sauf si elle touche aussi l'eau)."""
    mud = kinds == terrain.MUD
    water = np.isin(kinds, soil_rules.SHORE_WATER)
    dry = ~mud & ~water
    cracked = soils == "marsh_cracked_mud"
    wet_by_dry = mud & soil_rules.near_four(dry, 1) & ~soil_rules.near_four(water, 1) & ~cracked
    return {"craquelé au bord de l'eau": int((cracked & soil_rules.near_four(water, 1)).sum()),
            "humide contre la terre sèche": int(wet_by_dry.sum())}


def test_mud_dries_outward():
    """D23 (Rodolphe : « à l'intérieur ce qui est humide, une bordure extérieure un peu craquelée ») : la gadoue est
    humide au bord de l'eau, craquelée contre la terre sèche."""
    problems = mud_problems(KINDS, RESULT["soils"])
    assert not any(problems.values()), problems


GREEN_SOILS = ("marsh_meadow", "marsh_meadow_flowers", "marsh_meadow_mown", "marsh_pasture")


def test_ponds_have_green_banks():
    """D23 (Rodolphe : « autour des mares, toujours une petite bordure verte ») : au moins 90 % des cases de prairie
    qui touchent une mare portent un sol vert (pas la berge brune)."""
    ponds = np.isin(KINDS, (terrain.WATER, terrain.DEEP))
    shore = np.isin(KINDS, (terrain.MEADOW, terrain.TALL_GRASS, terrain.FLOWERS)) & soil_rules.near_four(ponds, 1)
    green = float(np.isin(RESULT["soils"][shore], GREEN_SOILS).mean())
    assert green >= 0.9, f"{green:.0%} de vert sur {int(shore.sum())} cases de rive"


def watergang_banks(canal):
    """Pour chaque pas le long d'un grand canal : marche-t-on sur 2 cases, d'un côté au moins, au-delà de son eau ?"""
    middles = {}
    for x, y, offset, half, _ in terrain.canal_cells(canal):
        if offset == 0:
            middles[y if canal["axis"] == "ns" else x] = (x, y, half)
    walkable = []
    for x, y, half in middles.values():
        sides = []
        for side in (-1, 1):
            cells = [(x + side * (half + reach), y) if canal["axis"] == "ns" else (x, y + side * (half + reach))
                     for reach in (1, 2)]
            sides.append(all(0 <= cell_x < terrain.SIZE and 0 <= cell_y < terrain.SIZE and WALK[cell_y, cell_x]
                             for cell_x, cell_y in cells))
        walkable.append(any(sides))
    return float(np.mean(walkable))


def test_watergang_has_a_walkable_bank():
    """D23 (Rodolphe : « me balader sur la berge du Watergang […] de l'herbe un petit peu courte sur une bande de 2
    colonnes ») : sur au moins 70 % de la longueur de chaque grand canal, on marche sur 2 cases le long d'une rive."""
    shares = {canal["name"]: round(watergang_banks(canal), 2) for canal in marsh_plan.CANALS}
    assert all(share >= 0.7 for share in shares.values()), shares


def test_houses_stand_in_the_clear():
    """D23 (Rodolphe : « autour des maisons, tu peux pas avoir autant de roseaux et de blocages » ; « leurs fondations
    doivent être bordées par au moins un petit peu d'herbe ») : à 3 cases d'une petite construction, ni roseaux ni
    plante qui bloque de son côté de l'eau (les légumes de son potager sont le potager) ; à son pied, de l'herbe (hors
    chemins et eau ; au potager, la pelouse reste de la terre du potager)."""
    problems = []
    for thing in RESULT["constructions"]:
        x, y, width, depth = thing["x"], thing["y"], thing["l"], thing["h"]
        around = np.zeros(KINDS.shape, dtype=bool)
        around[max(0, y - 3):y + depth + 3, max(0, x - 3):x + width + 3] = True
        skirt = np.zeros(KINDS.shape, dtype=bool)
        skirt[max(0, y - 1):y + depth + 1, max(0, x - 1):x + width + 1] = True
        for mask in (around, skirt):
            mask[y:y + depth, x:x + width] = False
        # Les abords sont ceux de son côté de l'eau : au-delà d'un fossé ou d'une mare, c'est un autre lieu.
        side = skirt & ~np.isin(KINDS, terrain.WET)
        for _ in range(2):
            side |= soil_rules.near_four(side, 1) & around & ~np.isin(KINDS, terrain.WET)
        crowded = int((side & (KINDS != terrain.GARDEN) & (BLOCKING_DECOR | (KINDS == terrain.REEDS))).sum())
        bare = skirt & ~np.isin(KINDS, PATHLIKE + terrain.WET) & ~np.isin(RESULT["soils"], GREEN_SOILS)
        if crowded or bare.any():
            problems.append(f"{thing['name']} ({x}, {y}) : {crowded} cases encombrées, {int(bare.sum())} sans herbe")
    assert not problems, problems


def test_gates_open_on_paving():
    """Rodolphe (104, 80) : « pourquoi les pavés ne sont pas rejoints ? il y a de l'herbe qui coupe le pavé » : de
    chaque porte, la rue entre dans la ville sans que le talus du pied du mur la barre (6 cases, sur 3 de large)."""
    fountain_x, fountain_y, _ = marsh_plan.FOUNTAIN
    cut = []
    for gate_x, gate_y in RESULT["gates"]:
        vertical = abs(fountain_y - gate_y) > abs(fountain_x - gate_x)
        inward = 1 if (fountain_y > gate_y if vertical else fountain_x > gate_x) else -1
        for step in range(1, 7):
            for side in (-1, 0, 1):
                x = round(gate_x) + side if vertical else round(gate_x + inward * step)
                y = round(gate_y + inward * step) if vertical else round(gate_y) + side
                if KINDS[y, x] == terrain.STREET and RESULT["soils"][y, x] == "marsh_rampart_bank":
                    cut.append((x, y))
    assert not cut, cut


def test_narrow_soils_get_full_tiles():
    """Un sol en ruban (berge, sol de roselière, talus des remparts) a des carreaux pleins (relecture du lot 2) : sur
    un ruban d'une case, les quatre carreaux qui couvrent une case sont des bords, et ni la parité (D20) ni les
    détails n'y paraissent. Au moins 70 % de ses cases touchent un coin entouré de quatre cases de ce sol."""
    soils = RESULT["soils"]
    thin = []
    for soil in ("marsh_bank", "marsh_reed_ground", "marsh_rampart_bank"):
        mine = soils == soil
        full_corner = mine[:-1, :-1] & mine[1:, :-1] & mine[:-1, 1:] & mine[1:, 1:]   # le coin entre (x, y) et (x+1, y+1)
        touched = np.zeros_like(mine)
        touched[:-1, :-1] |= full_corner
        touched[1:, :-1] |= full_corner
        touched[:-1, 1:] |= full_corner
        touched[1:, 1:] |= full_corner
        share = (touched & mine).sum() / max(int(mine.sum()), 1)
        if share < 0.7:
            thin.append(f"{soil} : {share:.0%} de ses {int(mine.sum())} cases")
    assert not thin, thin


# Les eaux (lot 3, D21) : les cases d'eau, leur sol et leur courant relus dans la carte écrite pour le jeu.
WET_KINDS = (terrain.WATER, terrain.DEEP, terrain.CANAL, terrain.REEDS, terrain.BOARDWALK, terrain.FOUNTAIN)
WET_CELLS = np.isin(KINDS, WET_KINDS)
TILESET = (MAPS.parents[1] / "levels/marsh/tileset.js").read_text(encoding="utf-8")


def flow_of_map():
    """Le courant de chaque case (x, y en cases par seconde, remous), relu dans la grille des courants."""
    flows = GAME_MAP["courants"]
    still = [0.0, 0.0, 0.0]
    return np.array([[(flows["legende"][letter] + [0.0])[:3] if letter != "." else still for letter in row]
                     for row in flows["grille"]], dtype=float)


def test_every_water_is_laid():
    """Les huit eaux du cahier (« L'eau, le cœur du marais ») sont déclarées dans le jeu de tuiles et posées, chacune
    sur quelques cases au moins ; une case d'eau a un sol d'eau, une case de terre jamais (D21)."""
    waters = re.findall(r'waterSoil\("([a-z_]+)"', TILESET)
    assert len(waters) == 8, waters
    soils = RESULT["soils"]
    counts = {water: int((soils[WET_CELLS] == water).sum()) for water in waters}
    assert set(soils[WET_CELLS].tolist()) == set(waters), sorted(set(soils[WET_CELLS].tolist()) ^ set(waters))
    assert min(counts.values()) >= 6, counts
    assert not set(soils[~WET_CELLS].tolist()) & set(waters)


def test_flow_lies_on_water_only():
    """La grille des courants couvre la carte, chaque lettre est dans sa légende, et la terre ne coule pas."""
    flows = GAME_MAP["courants"]
    assert len(flows["grille"]) == SIZE and all(len(row) == SIZE for row in flows["grille"])
    assert set("".join(flows["grille"])) <= set(flows["legende"]) | {"."}
    flow = flow_of_map()
    assert not np.abs(flow[~WET_CELLS]).sum(), int((np.abs(flow[~WET_CELLS]).sum(axis=-1) > 0).sum())


def test_canals_run_to_the_south_east():
    """L'eau entre au nord-ouest, traverse par les canaux et sort au sud-est (cahier, « L'écoulement ») : chaque case
    de canal coule, et vers le sud-est ; le courant est plus vif au milieu qu'au bord."""
    flow = flow_of_map()
    canal = RESULT["soils"] == "marsh_canal"
    speed = np.hypot(flow[..., 0], flow[..., 1])
    assert (speed[canal] >= 0.2).all(), int((speed[canal] < 0.2).sum())
    assert (flow[..., 0] + flow[..., 1])[canal].min() > 0
    assert speed[canal].max() > 1.3 * speed[canal].min()


def test_ponds_sleep():
    """Les mares et l'étang dorment : aucun courant."""
    flow = flow_of_map()
    still = np.isin(RESULT["soils"], ("marsh_pond", "marsh_deep_pond"))
    assert still.sum() > 0 and not np.abs(flow[still][:, :2]).sum()


def test_moat_turns_around_the_walls():
    """L'eau des fossés de la ville tourne lentement autour des remparts (cahier, « L'écoulement ») : toutes ses
    cases tournent dans le même sens autour du centre de l'enceinte, sans courir."""
    flow = flow_of_map()
    moat = RESULT["soils"] == "marsh_moat"
    centre_x, centre_y = marsh_plan.MOAT[:2]
    turn = (terrain.grid_x - centre_x) * flow[..., 1] - (terrain.grid_y - centre_y) * flow[..., 0]
    speed = np.hypot(flow[..., 0], flow[..., 1])
    assert moat.sum() > 0 and (turn[moat] > 0).all(), int((turn[moat] <= 0).sum())
    assert speed[moat].max() <= 0.3


def test_every_weir_boils():
    """À chaque vanne, une petite chute qui bouillonne (cahier, « L'écoulement ») : du remous sur le canal."""
    flow = flow_of_map()
    for weir_x, weir_y in marsh_plan.WEIRS:
        assert RESULT["soils"][weir_y, weir_x] == "marsh_canal", (weir_x, weir_y)
        assert flow[weir_y, weir_x, 2] >= 0.5, (weir_x, weir_y, flow[weir_y, weir_x].tolist())


def test_fountain_basin_is_round():
    """Le bassin de la grande fontaine (lot 3, tâche 15) : un disque de 9 cases sans bosse aux quatre points
    cardinaux, que la margelle peinte (art/pieces/marsh_fountain.py, entre 4,15 et 5,35 cases) recouvre au bord."""
    fountain_x, fountain_y, _ = marsh_plan.FOUNTAIN
    basin = KINDS == terrain.FOUNTAIN
    widths = [int(basin[y].sum()) for y in range(fountain_y - 5, fountain_y + 6)]
    assert widths == [0, 5, 7, 9, 9, 9, 9, 9, 7, 5, 0], widths
    ys, xs = np.nonzero(basin)
    assert (xs.mean(), ys.mean()) == (fountain_x, fountain_y)


def test_fountain_has_its_rim_and_vasque():
    """La margelle et la rosace : un tapis centré sur le bassin, posé sur la place ; la vasque : le décor de la case du
    centre, qui reste de l'eau de source (le décor la déclare eau, levels/marsh/tileset.js)."""
    fountain_x, fountain_y, _ = marsh_plan.FOUNTAIN
    rims = [thing for thing in GAME_MAP["objets"] if thing.get("motif") == "marsh_fountain_rim"]
    assert len(rims) == 1 and rims[0]["genre"] == "tapis", rims
    rim = rims[0]
    width, height = generate.piece_sizes()["marsh_fountain_rim"]
    assert (rim["l"], rim["h"]) == (width, height)
    assert (rim["x"] + rim["l"] / 2, rim["y"] + rim["h"] / 2) == (fountain_x + 0.5, fountain_y + 0.5)
    under = KINDS[rim["y"]:rim["y"] + rim["h"], rim["x"]:rim["x"] + rim["l"]]
    assert np.isin(under, (terrain.STREET, terrain.FOUNTAIN)).all(), np.unique(under)
    centre = GAME_MAP["legende"][GAME_MAP["grille"][fountain_y][fountain_x]]
    assert centre.get("decor") == "marsh_fountain_vasque" and centre["sol"] == "marsh_spring", centre
    assert re.search(r'motif\("marsh_fountain_vasque", \{ type: "eau_calme"', TILESET), "la vasque garde l'eau sous elle"


# Les 19 végétaux dessinés du cahier (la lentille d'eau, le vingtième, est une eau), les 5 espèces de réserve (D53) et leur rôle (cahier, « La faune et
# la flore ») : sur l'eau (la case reste de l'eau), bloque, se traverse (herbe haute) ou semé dans le sol.
PLANT_ROLES = {
    "marsh_white_lily": "eau_calme", "marsh_yellow_lily": "eau_calme", "marsh_frogbit": "eau_calme",
    "marsh_arrowhead": "eau_calme", "marsh_flowering_rush": "eau_calme",
    "marsh_narrow_bulrush": "eau_calme", "marsh_club_rush": "eau_calme", "marsh_water_violet": "eau_calme",
    "marsh_yellow_loosestrife": "mur", "marsh_water_mint": "herbe_haute",
    "marsh_reeds": "mur", "marsh_bulrush": "mur", "marsh_iris": "mur", "marsh_bur_reed": "mur", "marsh_tussock": "mur",
    "marsh_soft_rush": "herbe_haute", "marsh_marigold": "semis", "marsh_cuckooflower": "semis",
    "marsh_loosestrife": "mur", "marsh_meadowsweet": "mur", "marsh_hemp_agrimony": "mur",
    "marsh_pollard_willow": "mur", "marsh_alder": "mur", "marsh_grey_willow": "mur",
}
CROPS = ("marsh_carrots", "marsh_cauliflowers", "marsh_leeks", "marsh_lettuces", "marsh_pumpkins", "marsh_beans")


def soil_semis():
    """Les semis des sols du jeu de tuiles : {sol : (probabilité, noms semés)}."""
    found = re.findall(r'paintedTerrain\("([a-z_]+)", \{[^\n]*?semis: \{ p: ([0-9.]+), noms: \[([^\]]*)\]', TILESET)
    return {soil: (float(chance), re.findall(r'"([a-z_]+)"', names)) for soil, chance, names in found}


def test_every_plant_has_its_role():
    """Tâche 17 : chaque végétal a dans le jeu de tuiles le type de son rôle ; les fleurs semées sont dans un semis."""
    import flora
    wrong = {name: MOTIF_TYPES.get(name) for name, role in PLANT_ROLES.items() if role != "semis" and MOTIF_TYPES.get(name) != role}
    sown = {name for _, names in soil_semis().values() for name in names}
    missing = [name for name, role in PLANT_ROLES.items() if role == "semis" and name not in sown]
    unknown = sorted(set(DECORS[DECORS != ""].tolist()) - set(MOTIF_TYPES))
    assert not wrong and not missing and not unknown, (wrong, missing, unknown)


def test_flora_keeps_no_copy_of_the_tileset_types():
    """Une donnée vit dans UN fichier (CLAUDE.md, règle 3) : le type d'un décor est celui du jeu de tuiles ; la flore n'en
    écrit aucun (relecture du lot 4 : flora.ROLES le recopiait)."""
    source = (MAPS / "flora.py").read_text(encoding="utf-8")
    copies = re.findall(r'"marsh_[a-z_]+": "(?:mur|eau_calme|herbe_haute|pont)"', source)
    assert not copies, copies[:3]


def test_every_plant_grows():
    """Tâche 19 : chacun des 19 végétaux pousse sur au moins 20 cases (semé : 20 cases attendues)."""
    soils = np.array([[GAME_MAP["legende"][letter]["sol"] for letter in row] for row in GAME_MAP["grille"]])
    counts = {name: int((DECORS == name).sum()) for name, role in PLANT_ROLES.items() if role != "semis"}
    for soil, (chance, names) in soil_semis().items():
        bare = int(((soils == soil) & (DECORS == "") & WALK).sum())
        for name in set(names):
            counts[name] = counts.get(name, 0) + round(bare * chance * names.count(name) / len(names))
    assert all(counts.get(name, 0) >= 20 for name in PLANT_ROLES), counts


def test_no_plant_blocks_a_passage():
    """Tâche 19 : aucune plante qui bloque sur un chemin, une rue, un ponton ni une case que les routes ont posée. Un
    rempart bloque les cases de rue que son image cache (lot 5, D25 : toute la ville est rue) ; une route qui entre dans
    une porte s'y rétrécit au passage, sans être coupée (test_gate_passage_walks_through, test_main_paths_are_two_wide)."""
    passage = np.isin(KINDS, PATHLIKE) | RESULT["route_cells"]
    rampart = np.vectorize(lambda name: str(name).startswith(("marsh_rampart", "marsh_curtain_", "marsh_tower_",
                                                               "marsh_gate_")))(DECORS)
    blocked = np.argwhere(passage & BLOCKING_DECOR & ~rampart).tolist()
    assert not blocked, blocked[:8]


def test_banks_teem():
    """Tâche 19, le foisonnement : une case de berge sauvage sur trois au moins voit trois espèces dans son carré de
    5 × 5. L'herbe rase où l'on marche (le halage, la berge fauchée des grandes mares, D23) est gardée nue : elle ne
    compte pas ; ce sont ses bords qui fleurissent."""
    water_or_reeds = np.isin(KINDS, (terrain.WATER, terrain.CANAL, terrain.REEDS))
    near_water = np.zeros_like(water_or_reeds)
    for dy, dx in terrain.STEPS:
        near_water |= np.roll(np.roll(water_or_reeds, dy, axis=0), dx, axis=1)
    wild = RESULT["soils"] != "marsh_meadow_mown"
    banks = np.argwhere(np.isin(KINDS, (terrain.MEADOW, terrain.TALL_GRASS)) & near_water & wild)
    plants = set(PLANT_ROLES)
    rich = sum(len({name for name in DECORS[max(0, y - 2):y + 3, max(0, x - 2):x + 3].ravel() if name in plants}) >= 3
               for y, x in banks)
    assert len(banks) and rich / len(banks) >= 1 / 3, (rich, len(banks))


def test_no_coast_decor_left():
    """Tâches 19 et 21 : plus aucun dessin de la Côte d'Opale sur la carte du marais (décors, meubles), ni dans le
    pourtour que le biome du marais pose au-delà de son bord (levels/marsh/level.json, biome.hors)."""
    used = {name for name in DECORS.ravel() if name} | {thing["motif"] for thing in GAME_MAP["objets"] if "motif" in thing}
    level = json.loads((MAPS.parent.parent / "levels/marsh/level.json").read_text(encoding="utf-8"))
    used.add(level["biome"]["hors"]["decor"])
    coast = sorted(name for name in used if name.startswith("opal_") or name == "boat")
    assert not coast, coast


def test_gardens_grow_in_rows():
    """Tâche 20 : chaque potager porte au moins quatre légumes différents et son arrosoir ; son abri est atteint."""
    for centre in marsh_plan.GARDENS:
        _, beds = terrain.garden_masks(centre)
        crops = {name for name in DECORS[beds] if name in CROPS}
        assert len(crops) >= 4 and (DECORS[beds] == "marsh_watering_can").any(), (centre, crops)
    for shelter in (thing for thing in RESULT["constructions"] if thing["name"] == "Abri du potager"):
        x, y, width, depth = shelter["x"], shelter["y"], shelter["l"], shelter["h"]
        around = [(x + i, y + j) for i in range(-1, width + 1) for j in range(-1, depth + 1)
                  if 0 <= x + i < SIZE and 0 <= y + j < SIZE and not (0 <= i < width and 0 <= j < depth)]
        assert any(REACHED[cell_y, cell_x] for cell_x, cell_y in around), shelter


def test_every_fishing_pier_stands():
    """Cahier, « Les pontons » : 9 pontons de pêche au moins, chacun en planches jusqu'à son bout et atteint depuis le
    départ (un ponton parti d'un bout de terre isolé serait remis en eau, et son bout ne mènerait nulle part)."""
    lost = [jetty for jetty in RESULT["jetties"] if KINDS[jetty[1], jetty[0]] != terrain.BOARDWALK or not REACHED[jetty[1], jetty[0]]]
    assert len(RESULT["jetties"]) >= 9 and not lost, (len(RESULT["jetties"]), lost)

def test_fishing_piers_stride_out():
    """D23 (« un ponton de pêche part droit de la rive ») : passé sa première case, le bras d'un ponton de pêche a de
    l'eau de part et d'autre, jusqu'à sa plate-forme — il s'avance sur l'eau, il ne longe pas la rive ((141, 65))."""
    along_shore = []
    for end_x, end_y, step_x, step_y in RESULT["jetties"]:
        distance = 2
        while (end_x - step_x * distance, end_y - step_y * distance) != (end_x, end_y) and \
                KINDS[end_y - step_y * distance, end_x - step_x * distance] == terrain.BOARDWALK:
            x, y = end_x - step_x * distance, end_y - step_y * distance
            behind = KINDS[y - step_y * 2, x - step_x * 2] == terrain.BOARDWALK          # pas la première case du bras
            sides = [KINDS[y + step_x * side, x + step_y * side] for side in (-1, 1)]
            if behind and not all(kind in (terrain.WATER, terrain.DEEP) for kind in sides):
                along_shore.append((end_x, end_y, x, y))
                break
            distance += 1
    assert not along_shore, along_shore

def test_every_fishing_pier_has_its_boat():
    """Plan du lot 4 bis, T27 : la plate-forme de chaque ponton de pêche a sa bacôve amarrée contre elle (une case de
    la barque touche, par un côté ou un coin, une case de la plate-forme)."""
    alone = []
    for end_x, end_y, step_x, step_y in RESULT["jetties"]:
        platform = set(terrain.jetty_platform(end_x, end_y, step_x, step_y))
        moored = any(abs(boat["x"] + along - x) <= 1 and abs(boat["y"] - y) <= 1
                     for boat in RESULT["boats"] for along in range(boat["l"]) for x, y in platform)
        if not moored:
            alone.append((end_x, end_y))
    assert not alone, alone

def test_bridges_and_piers():
    """Tâche 21 : les planches sur les canaux et les douves sont des ponts — les 10 où passent les routes du plan, et
    ceux qui relient les îlots ; chaque ponton de pêche finit par son bout ; le reste des planches est ponton (D24 : plus
    de passerelle, le fossé d'un potager se passe sur une levée de terre, test_garden_ditch_is_bare_water). Chaque ouvrage dans son sens (D22) : un pont rectangulaire plus large que
    haut se traverse d'est en ouest (« …_eo »), plus haut que large du nord au sud. Le pont devant la porte du sud est
    de pierre (lot 5, D25)."""
    on_routes = [cells for cells in RESULT["bridges"] if any(RESULT["route_cells"][y, x] for y, x in cells)]
    assert len(on_routes) == 10, len(on_routes)
    kind_of = np.vectorize(lambda name: re.sub(r"_(eo|n|s|e|w)$", "", name))(DECORS)      # l'ouvrage, sans son sens
    wrong_bridges = [cell for cells in RESULT["bridges"] for cell in cells
                     if kind_of[cell[0], cell[1]] not in ("marsh_bridge", "marsh_stone_bridge")]
    stone = {kind_of[cell[0], cell[1]] == "marsh_stone_bridge" for cells in RESULT["bridges"] for cell in cells
             if cell[1] in range(math.floor(south_gate()[0] - 1.5), math.floor(south_gate()[0] + 1.5) + 1)
             and cell[0] > south_gate()[1]}
    assert stone == {True}, stone
    wrong_ends = [jetty for jetty in RESULT["jetties"] if kind_of[jetty[1], jetty[0]] != "marsh_pier_end"]
    others = set(kind_of[KINDS == terrain.BOARDWALK]) - {"marsh_bridge", "marsh_stone_bridge", "marsh_pier_end", "marsh_pier"}
    assert not wrong_bridges and not wrong_ends and not others, (wrong_bridges[:3], wrong_ends, others)
    turned = []
    for cells in RESULT["bridges"]:
        rows, cols = {y for y, _ in cells}, {x for _, x in cells}
        if len(cells) == len(rows) * len(cols) and len(rows) != len(cols):
            wanted = len(cols) > len(rows)
            turned += [(x, y) for y, x in cells if DECORS[y, x].endswith("_eo") != wanted]
    assert not turned, turned[:6]


def works_masks():
    """Les planches de la carte, rangées par ouvrage : les ponts (RESULT["bridges"]), les pontons de pêche (bras et
    plate-forme), et le reste : les platelages (D24 : plus de passerelle sur les fossés des potagers)."""
    bridges = np.zeros((SIZE, SIZE), dtype=bool)
    for cells in RESULT["bridges"]:
        bridges[tuple(np.array(cells).T)] = True
    boards = KINDS == terrain.BOARDWALK
    jetties = np.zeros((SIZE, SIZE), dtype=bool)
    for end_x, end_y, step_x, step_y in RESULT["jetties"]:
        for cell_x, cell_y in terrain.jetty_platform(end_x, end_y, step_x, step_y):
            jetties[cell_y, cell_x] = True
        x, y = end_x, end_y
        while boards[y, x] and not bridges[y, x]:
            jetties[y, x] = True
            x, y = x - step_x, y - step_y
    return bridges, jetties, boards & ~bridges & ~jetties


def test_earth_paths_carry_no_boards():
    """D23 (Rodolphe : « un homme ne construirait pas un ponton s'il peut y marcher » ; (19, 97), (23, 98), (32, 88),
    (54, 99)) : un chemin de terre reste de la terre, une digue sur l'eau ; il ne porte de planches que sur ses ponts
    (à ses bouts, sur 2 cases, il touche le platelage qu'il rejoint)."""
    bridges, _, _ = works_masks()
    boarded = set()
    for route in RESULT["routes"]:
        if route["kind"] != terrain.TERRE:
            continue
        curve = np.array(route["curve"])
        for centre_x, centre_y in curve:
            if min(np.hypot(*(curve[0] - (centre_x, centre_y))), np.hypot(*(curve[-1] - (centre_x, centre_y)))) < 2:
                continue
            x, y = int(round(centre_x)), int(round(centre_y))
            if KINDS[y, x] == terrain.BOARDWALK and not bridges[y, x]:
                boarded.add((route["name"], x, y))
    assert not boarded, sorted(boarded)[:8]


def test_platelages_are_two_wide():
    """D23 (Rodolphe, (100, 53) : « pourquoi il y a des triples pontons ? ») : un platelage fait 2 cases de large —
    chacune de ses cases est dans un carré de 2 × 2 de platelage, aucune dans un carré de 3 × 3."""
    _, _, platelage = works_masks()
    narrow = np.argwhere(platelage & ~terrain.in_two_by_two(platelage)).tolist()
    full = platelage[:-2, :-2] & platelage[1:-1, :-2] & platelage[2:, :-2] & platelage[:-2, 1:-1] & platelage[1:-1, 1:-1] \
        & platelage[2:, 1:-1] & platelage[:-2, 2:] & platelage[1:-1, 2:] & platelage[2:, 2:]
    wide = np.argwhere(full).tolist()
    assert not narrow and not wide, (len(narrow), narrow[:5], len(wide), wide[:5])


def test_bridges_cross_square():
    """D23 (Rodolphe, (61, 98) : « pourquoi le pont n'est pas plus régulier ? » ; (171, 90) : « tu ne l'as pas fait
    dans le bon sens ») : chaque pont est un rectangle plein ; sur un grand canal, il le traverse droit (son côté le long
    du canal est le plus court)."""
    canal_axis = np.full((SIZE, SIZE), "", dtype=object)
    for canal in marsh_plan.CANALS:
        for x, y, _, _, _ in terrain.canal_cells(canal):
            canal_axis[y, x] = canal["axis"]
    problems = []
    for cells in RESULT["bridges"]:
        rows, cols = [y for y, _ in cells], [x for _, x in cells]
        height, width = max(rows) - min(rows) + 1, max(cols) - min(cols) + 1
        axes = {canal_axis[y, x] for y, x in cells} - {""}
        if len(cells) != height * width:
            problems.append(f"({min(cols)}, {min(rows)}) : {len(cells)} cases sur un cadre de {width} × {height}")
        elif axes == {"we"} and width > height or axes == {"ns"} and height > width:
            problems.append(f"({min(cols)}, {min(rows)}) : {width} × {height} le long du canal")
    assert not problems, problems


def test_works_do_not_touch():
    """D23 (Rodolphe, (32, 68) : « la transition entre un ponton et un autre type de planche ») : aucun ponton,
    platelage ni ponton de pêche ne touche un pont ; un ponton de pêche ne touche aucun autre ouvrage."""
    bridges, jetties, platelage = works_masks()
    touching = soil_rules.near_four(bridges, 1) & (platelage | jetties)
    touching |= soil_rules.near_four(jetties, 1) & platelage
    assert not touching.any(), np.argwhere(touching).tolist()[:8]


SOILS = np.array([[GAME_MAP["legende"][letter]["sol"] for letter in row] for row in GAME_MAP["grille"]])
WATER_KINDS = (terrain.WATER, terrain.DEEP, terrain.CANAL)


def shed_of(centre):
    """L'abri du potager de ce centre (il se pose dans un coin de son allée)."""
    _, inside = terrain.garden_masks(centre)
    return next(thing for thing in RESULT["constructions"] if thing["name"] == "Abri du potager"
                and inside[thing["y"] + thing["h"] // 2, thing["x"] + thing["l"] // 2])


def test_garden_ditch_is_bare_water():
    """D24 (Rodolphe : « le contour des potagers, j'aime pas du tout les planches ; quelque chose de plus mode fossé
    qui départage bien ») : le fossé d'un potager est de l'eau nue — aucune planche, aucun décor ; on le passe sur des
    levées de terre de 2 × 2 cases, droites en travers, chacune entre l'allée et le dehors."""
    problems = []
    for centre in marsh_plan.GARDENS:
        ring, inside = terrain.garden_masks(centre)
        kinds = set(KINDS[ring].tolist()) - {terrain.CANAL, terrain.PATH}
        decorated = int((ring & (DECORS != "")).sum())
        if kinds or decorated:
            problems.append(f"{centre} : natures {sorted(kinds)}, {decorated} décors")
        for causeway in terrain.islands(ring & (KINDS == terrain.PATH)):
            rows, cols = {y for y, _ in causeway}, {x for _, x in causeway}
            touching_inside = sum(inside[y + dy, x + dx] for y, x in causeway for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if len(causeway) != 4 or len(rows) != 2 or len(cols) != 2 or touching_inside != 2:
                problems.append(f"{centre} : levée de {len(causeway)} cases en ({min(cols)}, {min(rows)})")
    assert not problems, problems


def test_garden_ditch_has_two_green_banks():
    """D24 : le fossé départage — dedans, l'allée d'herbe rase qui fait le tour de la terre (sous l'abri compris) ;
    dehors, une berge d'herbe rase entre lui et le marais (un chemin ou un canal y restent)."""
    problems = []
    for centre in marsh_plan.GARDENS:
        verge, bank = terrain.garden_edges(centre)
        wrong_verge = verge & (SOILS != "marsh_meadow_mown")
        wrong_bank = bank & ~((SOILS == "marsh_meadow_mown") | np.isin(KINDS, PATHLIKE + (terrain.CANAL,)))
        if wrong_verge.any() or wrong_bank.any():
            problems.append(f"{centre} : allée {np.argwhere(wrong_verge)[:3, ::-1].tolist()}, "
                            f"berge {np.argwhere(wrong_bank)[:3, ::-1].tolist()} ({int(wrong_bank.sum())})")
    assert not problems, problems


def test_garden_soil_is_a_clean_bed():
    """D24 (Rodolphe : « un joli contour de la terre, même à gauche de la maison, comme si ça avait été travaillé ») :
    la terre d'un potager est le rectangle au milieu de son allée, moins l'abri et son liseré d'herbe ; nulle part
    ailleurs de terre de potager."""
    problems = []
    planted = np.zeros((SIZE, SIZE), dtype=bool)
    for centre in marsh_plan.GARDENS:
        _, inside = terrain.garden_masks(centre)
        verge, _ = terrain.garden_edges(centre)
        shed = shed_of(centre)
        around_shed = np.zeros((SIZE, SIZE), dtype=bool)
        around_shed[shed["y"] - 1:shed["y"] + shed["h"] + 1, shed["x"] - 1:shed["x"] + shed["l"] + 1] = True
        wanted = inside & ~verge & ~around_shed
        soil = SOILS == "marsh_garden_soil"
        planted |= wanted
        if (soil & inside != wanted).any():
            problems.append(f"{centre} : {int((wanted & ~soil).sum())} cases sans terre, {int((soil & inside & ~wanted).sum())} de trop")
    stray = int(((SOILS == "marsh_garden_soil") & ~planted).sum())
    assert not problems and not stray, (problems, stray)


def test_crops_can_be_walked():
    """D24 (Rodolphe : « c'est très problématique de ne pas pouvoir passer à travers les différents ingrédients… il va
    falloir pouvoir les cueillir ») : un légume ne bloque pas, et chaque case de légume est atteinte."""
    blocking = {name: MOTIF_TYPES.get(name) for name in CROPS if MOTIF_TYPES.get(name) != "sol"}
    crops = np.isin(DECORS, CROPS)
    unreached = np.argwhere(crops & ~REACHED)[:, ::-1].tolist()
    assert crops.sum() >= 6 * 12 and not blocking and not unreached, (int(crops.sum()), blocking, unreached[:5])


def test_floating_plants_keep_off_the_shore():
    """D24 (Rodolphe : le nénuphar du bord « passe au-dessus de la terre du potager ») : un décor posé à plat sur
    l'eau (le jeu de tuiles le dit : tuileSur) n'a que de l'eau parmi ses 8 voisines — le bord d'une terre déborde sur
    la case d'eau voisine."""
    flat = re.findall(r'motif\("([a-z_]+)", \{[^\n]*tuileSur', TILESET)
    wet = np.pad(np.isin(KINDS, WATER_KINDS), 1, constant_values=True)
    open_water = np.ones((SIZE, SIZE), dtype=bool)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            open_water &= wet[1 + dy:SIZE + 1 + dy, 1 + dx:SIZE + 1 + dx]
    ashore = np.argwhere(np.isin(DECORS, flat) & ~open_water)[:, ::-1].tolist()
    assert len(flat) >= 3 and not ashore, (flat, len(ashore), ashore[:6])


# La couverture d'un milieu (les roseaux de la roselière, les saules et les aulnes du bois, l'herbe haute) et les
# plantes d'accent, posées par-dessus : c'est leur nombre et leur mélange que Rodolphe a trouvés « beaucoup trop
# denses » (avis 8).
COVER = ("marsh_reeds", "marsh_grey_willow", "marsh_alder", "marsh_tall_grass")
ACCENTS = tuple(name for name, role in PLANT_ROLES.items() if role != "semis" and name not in COVER)
WATER_ACCENTS = tuple(name for name in ACCENTS if PLANT_ROLES[name] == "eau_calme")
CALM_SOILS = ("marsh_pond", "marsh_moat", "marsh_duckweed")


def test_lilies_are_sparse():
    """D23 (Rodolphe : « un petit peu plus parsemés » ; en (122, 146), « encore trop de nénuphars ») : les nénuphars
    couvrent 4 à 5 % de l'eau calme et libre (celle où ils peuvent flotter : ses 8 voisines sont de l'eau), en petits
    groupes de 2 à 6 cases."""
    lilies = np.isin(DECORS, ("marsh_white_lily", "marsh_yellow_lily"))
    wet = np.pad(np.isin(KINDS, WATER_KINDS), 1, constant_values=True)
    open_water = np.all([wet[1 + dy:SIZE + 1 + dy, 1 + dx:SIZE + 1 + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1)], axis=0)
    calm = np.isin(SOILS, CALM_SOILS) & open_water
    share = lilies.sum() / calm.sum()
    sizes = [len(group) for group in terrain.islands(lilies)]
    odd = sorted(size for size in sizes if not 2 <= size <= 6)
    assert 0.04 <= share <= 0.05 and not odd, (round(float(share), 3), len(sizes), odd[:10])


def test_flora_is_not_crowded():
    """D23 (avis 8 : (113, 165) « beaucoup trop d'éléments différents, très peu rangés » ; le modèle (122, 146), à 9 %) :
    sur 95 % des écrans de 19 × 13 cases, au plus 12 % de plantes d'accent ; dans toute fenêtre de 8 × 8 cases, où
    qu'elle tombe (relecture du lot 4 bis : la grille fixe du code laissait 6 espèces à cheval sur deux carrés), au
    plus 3 espèces d'accent sur la terre et 2 sur l'eau. Le fond du milieu (roseaux, saules cendrés, aulnes, herbe
    haute) ne compte pas : c'est le milieu lui-même, pas une espèce de plus."""
    accent = np.isin(DECORS, ACCENTS)
    screens = np.array([accent[y:y + 13, x:x + 19].mean() for y in range(0, SIZE - 12, 4) for x in range(0, SIZE - 18, 4)])
    mixed = []
    for group, limit in ((set(ACCENTS) - set(WATER_ACCENTS), 3), (set(WATER_ACCENTS), 2)):
        species = np.zeros((SIZE - 7, SIZE - 7), dtype=int)               # par fenêtre, de son coin nord-ouest
        for name in group:
            total = np.pad((DECORS == name).cumsum(0).cumsum(1), ((1, 0), (1, 0)))
            species += (total[8:, 8:] - total[:-8, 8:] - total[8:, :-8] + total[:-8, :-8]) > 0
        mixed += [(int(x), int(y), int(species[y, x])) for y, x in np.argwhere(species > limit)]
    calm_screens = float((screens <= 0.12).mean())
    assert calm_screens >= 0.95 and not mixed, (round(calm_screens, 3), len(mixed), mixed[:6])


def test_reedbeds_have_water_holes():
    """D23 (avis 3 et 17 : en (23, 22), « complètement bloqué par des quantités énormes de végétation ») : une roselière
    a des trous d'eau — aucun carré plein de roseaux de 7 × 7 cases — et un platelage y passe sur l'eau libre, aucun
    roseau ne le touche (le chenal)."""
    reeds = KINDS == terrain.REEDS
    run = np.zeros((SIZE + 1, SIZE + 1), dtype=int)
    for y in range(SIZE):
        for x in range(SIZE):
            if reeds[y, x]:
                run[y + 1, x + 1] = 1 + min(run[y, x], run[y + 1, x], run[y, x + 1])
    solid = np.argwhere(run >= 7)[:, ::-1].tolist()
    against_boards = int((reeds & soil_rules.near_four(KINDS == terrain.BOARDWALK, 1)).sum())
    assert not solid and not against_boards, (len(solid), solid[:4], against_boards)


def test_pier_ends_head_outward():
    """Relecture du lot 4 bis : le bout de chaque ponton de pêche est tourné vers le large — son dessin est celui de son
    sens (« marsh_pier_end_n » pour un ponton qui part au nord), et la case qu'il regarde est de l'eau."""
    wrong = []
    for end_x, end_y, step_x, step_y in RESULT["jetties"]:
        wanted = f"marsh_pier_end_{flora.PIER_END_HEADINGS[(step_x, step_y)]}"
        ahead = KINDS[end_y + step_y, end_x + step_x]
        if DECORS[end_y, end_x] != wanted or ahead not in WATER_KINDS:
            wrong.append(((end_x, end_y), DECORS[end_y, end_x], wanted, int(ahead)))
    assert not wrong, wrong



def test_gate_bridges_land_on_path():
    """D23 et relecture du lot 4 bis (le pont de la porte de l'est débarquait sur une seule case, entre les douves et
    le fossé d'un potager) : au bout de chaque pont de porte, deux cases où l'on marche, sur toute sa largeur. (Une
    porte que passe un platelage d'un seul tenant, douves et canal, comme celle du nord, relève des platelages.)"""
    short, gate_bridges = [], 0
    for gate_x, gate_y in RESULT["gates"]:
        distance = lambda bridge: min(abs(x - gate_x) + abs(y - gate_y) for y, x in bridge)
        cells = min(RESULT["bridges"], key=distance)
        if distance(cells) > 4:
            continue
        gate_bridges += 1
        rows, cols = sorted({y for y, _ in cells}), sorted({x for _, x in cells})
        if cols[0] <= gate_x <= cols[-1]:                       # la porte au nord ou au sud : on traverse en colonne
            outward = 1 if gate_y < rows[0] else -1
            far = rows[-1] if outward > 0 else rows[0]
            landing = [(x, far + outward * step) for x in cols for step in (1, 2)]
        else:
            outward = 1 if gate_x < cols[0] else -1
            far = cols[-1] if outward > 0 else cols[0]
            landing = [(far + outward * step, y) for y in rows for step in (1, 2)]
        dry = [(x, y) for x, y in landing if not WALK[y, x]]
        if dry:
            short.append(((round(gate_x), round(gate_y)), dry))
    assert gate_bridges == 3 and not short, (gate_bridges, short)


def test_brown_banks_follow_canals_and_reeds():
    """D23 et relecture du lot 4 bis (en (51, 63), une mare, un fil vert d'une case, puis deux cases brunes) : la berge
    brune est celle des canaux et des roseaux ; autour d'une mare seule, la prairie va jusqu'à l'eau. Toute case de
    berge brune a un canal ou un roseau à 3 cases au plus (la berge la plus large)."""
    source = np.pad(np.isin(KINDS, (terrain.CANAL, terrain.REEDS)), 3)
    around = np.zeros((SIZE, SIZE), dtype=bool)
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            around |= source[3 + dy:SIZE + 3 + dy, 3 + dx:SIZE + 3 + dx]
    lonely = np.argwhere((RESULT["soils"] == "marsh_bank") & ~around)[:, ::-1].tolist()
    assert not lonely, (len(lonely), lonely[:6])


def test_big_ponds_have_a_walkable_bank():
    """D23 (Rodolphe, après le lot 4 bis : « toutes les grandes mares », chacune de plus de 40 cases d'eau reçoit une berge
    fauchée qu'on peut longer) : autour de chaque grande mare, sur au moins 80 % de son bord, on marche sur les 2 cases
    qui la quittent, et on y arrive depuis le départ. Ne comptent pas les bords qu'un canal, le rempart, un bâtiment ou
    une autre eau occupent (ils restent ce qu'ils sont), une langue de terre d'une case entre deux eaux, ni la rive d'un
    îlot où aucun chemin ne mène (un îlot de roseaux au milieu de la mare n'est pas une rive qu'on longe)."""
    moat = terrain.rounded_box(marsh_plan.MOAT)
    reached = np.zeros((SIZE, SIZE), dtype=bool)
    queue = [tuple(RESULT["start"])]
    reached[queue[0][1], queue[0][0]] = True
    while queue:
        x, y = queue.pop()
        for dx, dy in terrain.STEPS:
            if 0 <= x + dx < SIZE and 0 <= y + dy < SIZE and WALK[y + dy, x + dx] and not reached[y + dy, x + dx]:
                reached[y + dy, x + dx] = True
                queue.append((x + dx, y + dy))
    still = np.isin(KINDS, (terrain.WATER, terrain.DEEP))
    wet = still | (KINDS == terrain.CANAL)
    stays = np.isin(KINDS, (terrain.CANAL, terrain.RAMPART, terrain.FOUNTAIN)) | blocked_by_objects() | still
    for land in terrain.islands(~wet):                  # les îlots qu'on n'atteint pas
        cells = tuple(np.array(land).T)
        if not reached[cells].any():
            stays[cells] = True
    short = []
    for cells in shores.big_ponds(KINDS, moat):
        pond = np.zeros((SIZE, SIZE), dtype=bool)
        pond[tuple(np.array(cells).T)] = True
        counted = walked = 0
        for y, x in cells:
            for dx, dy in terrain.STEPS:
                first, second = (x + dx, y + dy), (x + 2 * dx, y + 2 * dy)
                if not all(0 <= cell_x < SIZE and 0 <= cell_y < SIZE for cell_x, cell_y in (first, second)):
                    continue
                if pond[first[1], first[0]] or stays[first[1], first[0]] or wet[second[1], second[0]]:
                    continue
                counted += 1
                walked += all(WALK[cell_y, cell_x] and reached[cell_y, cell_x] for cell_x, cell_y in (first, second))
        share = walked / max(counted, 1)
        if share < 0.8:
            ys, xs = np.array(cells).T
            short.append(((int(xs.min()), int(ys.min())), len(cells), round(share, 2)))
    assert not short, (len(short), short)

# Le front sud habillé de ses pièces (lot 5, D25, art/maps/ramparts.py) : la porte témoin.
PIECE_ENTRIES = {entry["nom"]: entry for entry in generate.piece_index.read(generate.PIECE_INDEX) if "nom" in entry}
MOTIF_POSITIONS = {name: (float(pos_x), float(pos_y)) for name, pos_x, pos_y in
                   re.findall(r'motif\("([a-z0-9_]+)", \{[^}]*?pos: \[([-0-9.]+), ([-0-9.]+)\]', TILESET)}
MOTIF_DRAWINGS = {name: re.findall(r'"([a-z0-9_]+)"', drawings) for name, drawings in
                  re.findall(r'motif\("([a-z0-9_]+)", \{[^}]*?dessins: \[([^\]]*)\]', TILESET)}
MOTIF_RAISES = {name: float(height) for name, height in re.findall(r'motif\("([a-z0-9_]+)", \{[^}]*?haut: ([0-9.]+)', TILESET)}
MOTIF_FLIPPED = set(re.findall(r'motif\("([a-z0-9_]+)", \{[^}]*?retourne: true', TILESET))


def south_front():
    """Le rang sud du mur le plus au sud de l'enceinte, de son angle ouest à son angle est."""
    west, _, east, row = max(marsh_plan.WALL_RECTS, key=lambda rect: rect[3])
    return row, range(west, east + 1)


def south_gate():
    return max(RESULT["gates"], key=lambda gate: gate[1])


def test_south_front_is_dressed():
    """D25 : chaque case du rang sud du mur sud porte une colonne de courtine, hors du passage de la porte ; deux
    colonnes voisines ont la même matière à leur joint commun (marsh_curtain_<ouest><est>). Depuis D29, ses deux bouts
    sont les colonnes d'un angle saillant sans tour (end, turn), aux joints de matière 0."""
    row, columns = south_front()

    def joints(x):
        name = str(DECORS[row, x])
        if re.fullmatch(r"marsh_curtain_(end|turn)_[ew]", name):
            return "0", "0"
        found = re.fullmatch(r"marsh_curtain_([01])([01])", name)
        return found.groups() if found else None
    bare = [x for x in columns if KINDS[row, x] != terrain.STREET and not joints(x)]
    assert not bare, (row, bare[:8], len(bare))
    ends = [str(DECORS[row, x]).removeprefix("marsh_curtain_") for x in (columns[0], columns[1], columns[-2], columns[-1])]
    assert ends == ["end_w", "turn_w", "turn_e", "end_e"], ends
    seams = [x for x in columns[:-1] if joints(x) and joints(x + 1) and joints(x)[1] != joints(x + 1)[0]]
    assert not seams, seams[:8]


def test_south_towers_and_gate_stand_on_their_feet():
    """Chaque tour du front sud est un décor posé sur la case de son pied, au bas de son disque (centre du plan, plus son
    rayon) ; la porte, sur la case de son pied, au milieu du passage, au bord sud du mur."""
    row, _ = south_front()
    feet = [(tower_x + 0.5, tower_y + 0.5 + radius, "marsh_tower_", tower_anchor(tower_x, tower_y, radius))
            for tower_x, tower_y, radius in RESULT["towers"] if abs(tower_y + 0.5 - row) < 1.5]
    gate_x, _ = south_gate()
    feet.append((gate_x + 0.5, row + 1.0, "marsh_gate_", (math.floor(gate_x + 0.5 + 1e-6), row)))
    assert len(feet) == 3, feet                                           # D29 : les angles du front sud n'ont plus de tour
    problems = []
    for foot_x, foot_y, prefix, (cell_x, cell_y) in feet:                 # la case qui porte le décor : tower_anchor
        name = str(DECORS[cell_y, cell_x])
        pos_x, pos_y = MOTIF_POSITIONS.get(name, (None, None))
        if not name.startswith(prefix) or pos_x is None or abs(cell_x + pos_x - foot_x) > 0.02 or abs(cell_y + pos_y - foot_y) > 0.02:
            problems.append(((foot_x, foot_y), name, (pos_x, pos_y)))
    assert not problems, problems


def rampart_images():
    """Chaque image de rempart posée sur la carte (tous les dessins possibles de son motif) : sa pièce, son coin haut
    gauche et son pied, en cases."""
    images = []
    prefixes = ("marsh_curtain_", "marsh_tower_", "marsh_gate_", "marsh_wall_top_")
    for cell_y, cell_x in zip(*np.nonzero(np.vectorize(lambda name: str(name).startswith(prefixes))(DECORS))):
        name = DECORS[cell_y, cell_x]
        pos_x, pos_y = MOTIF_POSITIONS.get(name, (0.5, 0.93))
        foot_x, foot_y = cell_x + pos_x, cell_y + pos_y
        flipped = name in MOTIF_FLIPPED                  # retournée, une image garde sa place (src/rendu/monde.js)
        for drawing in MOTIF_DRAWINGS.get(name, []):
            entry = PIECE_ENTRIES[drawing]
            # Un dessus de mur est relevé de `haut` cases au-dessus de son pied (src/rendu/pose.js, poserDecor).
            images.append((drawing, foot_x - entry["ax"], foot_y - entry["ay"] - MOTIF_RAISES.get(name, 0.0), foot_y, flipped))
    return images


# Les rues des portes, relevées à la main sur le plan (x0, y0, x1, y1, cases comprises) : le héros y passe sous une
# arche ou derrière la tour du sud d'une porte, dans la fenêtre de D26. Porte du sud : les colonnes de son passage, sur
# les 8 rangs au nord de son mur que cache son image, haute de 8,25 cases (avant la tâche 35 : jusqu'au rang 0). Porte du nord : celles de son passage, du pont au pied de son arche. Portes de
# l'ouest et de l'est : les rangs de leur passage, du pont à la ville, sous la tour du sud.
GATE_STREETS = {"sud": (100, 116, 103, 124), "nord": (103, 71, 106, 78), "ouest": (61, 97, 70, 100), "est": (129, 100, 138, 103)}


def in_gate_street(cell_x, cell_y):
    return any(x0 <= cell_x <= x1 and y0 <= cell_y <= y1 for x0, y0, x1, y1 in GATE_STREETS.values())


def under_gate_tower_roof(drawing, left, foot, cell_x, cell_y):
    """Sous une tour de porte, hors de son pied rond (le disque de son pavé, art/maps/ramparts.py) : on y passe, dans
    la fenêtre de D26 (D36, demande de Rodolphe)."""
    if not drawing.startswith("marsh_tower_gate"):
        return False
    radius = terrain.GATE_TOWER_RADIUS
    tower_x, tower_y = left + PIECE_ENTRIES[drawing]["ax"] - 0.5, foot - 0.5 - radius
    return (cell_x - tower_x) ** 2 + (cell_y - tower_y) ** 2 > radius ** 2


def test_nothing_walkable_hides_behind_ramparts():
    """On ne marche pas où l'on ne se voit pas : aucune case praticable dont le héros, dessiné avant une image de rempart
    (son pied au nord de celui de l'image), serait couvert à plus de moitié par ses points opaques ; sauf dans la rue
    d'une porte (GATE_STREETS) et sous une tour de porte hors de son pied (D36), où la fenêtre de D26 le montre. Toute
    l'enceinte depuis la tâche 34 : les colonnes du dedans, les dessus de mur relevés de 3 cases, les tours de tous les
    angles ; et depuis la tâche 35, celles des quatre portes. Sous les tours de porte, ces cases existent (la demande
    est tenue), et la carte les porte toutes (`underTowers`) : aucun habitant ne s'y tient."""
    import ramparts
    hidden, roofed = [], set()
    images = rampart_images()
    assert {drawing for drawing, *_ in images} >= {"marsh_curtain_00_0", "marsh_tower_gate", "marsh_gate_south", "marsh_tower_corner",
                                                   "marsh_curtain_inner_00_0", "marsh_wall_top_moat"}, images[:3]
    for drawing, left, top, foot, flipped in images:
        width = ramparts.opaque(drawing).shape[1] / CELL_POINTS
        for cell_y in range(math.floor(top), math.ceil(foot)):
            for cell_x in range(math.floor(left), math.ceil(left + width)):
                if not WALK[cell_y, cell_x] or cell_y + ramparts.HERO_FOOT >= foot or in_gate_street(cell_x, cell_y):
                    continue
                if ramparts.hero_covered(drawing, left, top, cell_x, cell_y, flipped) > 0.5:
                    if under_gate_tower_roof(drawing, left, foot, cell_x, cell_y):
                        roofed.add((cell_x, cell_y))
                    else:
                        hidden.append((cell_x, cell_y, drawing))
    assert not hidden, (len(hidden), sorted(set(hidden))[:8])
    listed = {tuple(cell) for cell in RESULT["map"]["underTowers"]}
    assert roofed and roofed <= listed, (len(roofed), sorted(roofed - listed)[:8])


def test_gate_passage_walks_through():
    """On passe la porte du sud à pied : du bout sud de son pont de pierre à la rue de la ville, quatre cases au nord
    du mur, tout droit par le passage."""
    row, _ = south_front()
    gate_x, _ = south_gate()
    column = math.floor(gate_x)
    bridge_rows = [y for y in range(row, SIZE) if DECORS[y, column] == "marsh_stone_bridge"]
    assert len(bridge_rows) >= 2, bridge_rows
    lane = [(column, y) for y in range(row - 5, max(bridge_rows) + 2)]
    stuck = [cell for cell in lane if not (WALK[cell[1], cell[0]] and REACHED[cell[1], cell[0]])]
    assert not stuck, stuck


def test_gate_towers_stand_on_their_feet():
    """Tâche 35 : les huit tours des quatre portes sont posées, chacune sur la case de son pied (tower_anchor), le pied
    au bas de son disque, dessinée à son rayon (2,6)."""
    gate_towers = [tower for tower in RESULT["towers"] if tower[2] == terrain.GATE_TOWER_RADIUS]
    assert len(gate_towers) == 8, gate_towers
    # Le rang au nord du passage de l'ouest (65-66, 96) et de l'est (133-134, 99) : la tour du nord s'y dresse, son pied
    # sur leur bord sud ; une colonne y serait dessinée devant elle.
    problems = [((x, y), str(DECORS[y, x])) for x, y in ((65, 96), (66, 96), (133, 99), (134, 99)) if DECORS[y, x] != "marsh_rampart"]
    for tower_x, tower_y, radius in gate_towers:
        foot_x, foot_y = tower_x + 0.5, tower_y + 0.5 + radius
        cell_x, cell_y = tower_anchor(tower_x, tower_y, radius)
        name = str(DECORS[cell_y, cell_x])
        pos_x, pos_y = MOTIF_POSITIONS.get(name, (None, None))
        widths = [PIECE_ENTRIES[drawing]["l"] for drawing in MOTIF_DRAWINGS.get(name, [])]
        if (not name.startswith("marsh_tower_gate") or pos_x is None or abs(cell_x + pos_x - foot_x) > 0.02
                or abs(cell_y + pos_y - foot_y) > 0.02 or not all(2 * radius <= width <= 2 * radius + 0.6 for width in widths)):
            problems.append(((float(foot_x), float(foot_y)), name, (pos_x, pos_y), widths))
    assert not problems, problems


def test_every_gate_walks_through():
    """Tâche 35 : on passe chacune des quatre portes à pied, du dehors (sur son pont, 6 cases avant le mur) à la ville
    (5 cases après), sans sortir d'un carré de 8 cases autour de la porte : par son passage."""
    stuck = []
    for gate_x, gate_y in RESULT["gates"]:
        horizontal = gate_y in (min(gate[1] for gate in RESULT["gates"]), max(gate[1] for gate in RESULT["gates"]))
        inward = (0, -1 if gate_y > SIZE / 2 else 1) if horizontal else (1 if gate_x < SIZE / 2 else -1, 0)
        centre_x, centre_y = math.floor(gate_x), math.floor(gate_y)
        start = (centre_x - 6 * inward[0], centre_y - 6 * inward[1])
        goal = (centre_x + 5 * inward[0], centre_y + 5 * inward[1])
        box = lambda x, y: abs(x - centre_x) <= 8 and abs(y - centre_y) <= 8
        open_cell = lambda x, y: box(x, y) and WALK[y, x] and REACHED[y, x]
        seen, queue = {start}, [start] if open_cell(*start) else []
        while queue:
            x, y = queue.pop()
            for step_x, step_y in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nxt = (x + step_x, y + step_y)
                if nxt not in seen and open_cell(*nxt):
                    seen.add(nxt)
                    queue.append(nxt)
        if goal not in seen:
            stuck.append(((gate_x, gate_y), start, goal, len(seen)))
    assert not stuck, stuck


def test_north_gate_has_its_stone_bridge():
    """Tâche 35 : la porte du nord a le pont de pierre de la porte du sud, sur l'eau du fossé devant son mur. Relevé
    sur le plan : le fossé y tient les rangs 72 à 75, le passage les colonnes 104 et 105 ; au nord, le ponton continue."""
    wrong = {(x, y): str(DECORS[y, x]) for x in (104, 105) for y in range(72, 76) if DECORS[y, x] != "marsh_stone_bridge"}
    beyond = {(x, 71): str(DECORS[71, x]) for x in (104, 105)}
    assert not wrong and set(beyond.values()) == {"marsh_pier"}, (wrong, beyond)


def test_north_gate_stands_in_its_passage():
    """Tâche 35 : la porte du nord vue de la ville est posée sur la case ouest du rang sud de son passage, son pied au
    milieu du passage, sur le bord sud du mur (105, 78) ; l'ombre de sa voûte, un tapis, couvre ses 2 × 2 cases. Celle
    de la porte du sud, ses 4 × 2 cases. Relevé sur le plan : passages (104-105, 76-77) et (100-103, 124-125)."""
    name = str(DECORS[77, 104])
    position = MOTIF_POSITIONS.get(name)
    vaults = sorted((thing["x"], thing["y"], thing["l"], thing["h"]) for thing in GAME_MAP["objets"]
                    if thing["genre"] == "tapis" and thing["motif"] == "marsh_gate_south_vault")
    assert name == "marsh_gate_north" and position == (1, 1), (name, position)
    assert vaults == [(100, 124, 4, 2), (104, 76, 2, 2)], vaults


def test_town_has_no_rampart_ground():
    """Tâche 35 : le pied d'une tour dans la ville est pavé, et bloqué (la tour le couvre) : le sol des remparts y
    montrait sa falaise de craie, des éclats blancs au pied des tours vues de la ville. Relevé sur le plan : (101, 79),
    sous la tour ouest de la porte du nord, côté ville."""
    grid_y, grid_x = np.mgrid[0:SIZE, 0:SIZE]
    enclosure = np.zeros((SIZE, SIZE), dtype=bool)
    for x0, y0, x1, y1 in marsh_plan.WALL_RECTS:
        enclosure |= (grid_x >= x0) & (grid_x <= x1) & (grid_y >= y0) & (grid_y <= y1)
    town = enclosure & ~marsh_plan_band()
    chalk = [(int(x), int(y)) for y, x in zip(*np.nonzero(town & (KINDS == terrain.RAMPART)))]
    under_towers = np.zeros((SIZE, SIZE), dtype=bool)
    for tower_x, tower_y, radius in RESULT["towers"]:
        under_towers |= (grid_x - tower_x) ** 2 + (grid_y - tower_y) ** 2 <= radius ** 2
    walked = [(int(x), int(y)) for y, x in zip(*np.nonzero(town & under_towers & WALK))]
    assert not chalk and not walked and KINDS[79, 101] == terrain.STREET, (len(chalk), chalk[:6], walked[:6], int(KINDS[79, 101]))


def test_grass_grows_in_the_joints_along_the_walls():
    """Tâche 36 (cahier, « Le pavage de la ville » : « herbe dans les joints près des murs ») : toute case de pavé qui
    touche le talus ou le mur porte le pavé herbu, sauf sur le parvis d'une porte, où Rodolphe ne veut pas d'herbe
    qui coupe le pavé ; jamais sur la place, jamais à plus de 2 cases du talus ou du mur."""
    grid_y, grid_x = np.mgrid[0:SIZE, 0:SIZE]
    forecourt = np.zeros((SIZE, SIZE), dtype=bool)
    for gate_x, gate_y in RESULT["gates"]:
        forecourt |= (np.abs(grid_x - gate_x) <= soil_rules.GATE_FORECOURT) & (np.abs(grid_y - gate_y) <= soil_rules.GATE_FORECOURT)
    square_x, square_y, square_w, square_h = marsh_plan.SQUARE
    square = (grid_x >= square_x) & (grid_x < square_x + square_w) & (grid_y >= square_y) & (grid_y < square_y + square_h)
    weedy = SOILS == "marsh_weedy_yard"
    paved = weedy | (SOILS == "marsh_yard")
    walls = (SOILS == "marsh_rampart_bank") | marsh_plan_band()
    touching = paved & soil_rules.near(walls, 1) & ~forecourt & ~square
    bare = [(int(x), int(y)) for y, x in zip(*np.nonzero(touching & ~weedy))]
    stray = [(int(x), int(y)) for y, x in zip(*np.nonzero(weedy & (forecourt | square | ~soil_rules.near(walls, 2))))]
    assert touching.sum() > 100 and len(bare) <= 0.1 * touching.sum() and not stray, (int(touching.sum()), len(bare), bare[:6], stray[:6])


def test_grass_fades_on_the_second_row():
    """D29, tâche 41 (« deux rangs en dégradé ») : toute case de pavé à 2 cases du talus ou du mur, sans le toucher,
    porte le second rang du pavé herbu (marsh_weedy_yard_light), sauf sur le parvis d'une porte et sur la place ; le
    second rang borde le premier (une case du premier rang à une case au plus), et jamais plus loin que 2 cases."""
    grid_y, grid_x = np.mgrid[0:SIZE, 0:SIZE]
    forecourt = np.zeros((SIZE, SIZE), dtype=bool)
    for gate_x, gate_y in RESULT["gates"]:
        forecourt |= (np.abs(grid_x - gate_x) <= soil_rules.GATE_FORECOURT) & (np.abs(grid_y - gate_y) <= soil_rules.GATE_FORECOURT)
    square_x, square_y, square_w, square_h = marsh_plan.SQUARE
    square = (grid_x >= square_x) & (grid_x < square_x + square_w) & (grid_y >= square_y) & (grid_y < square_y + square_h)
    first, second = SOILS == "marsh_weedy_yard", SOILS == "marsh_weedy_yard_light"
    paved = first | second | (SOILS == "marsh_yard")
    walls = (SOILS == "marsh_rampart_bank") | marsh_plan_band()
    row = paved & soil_rules.near(walls, 2) & ~soil_rules.near(walls, 1) & ~forecourt & ~square
    bare = [(int(x), int(y)) for y, x in zip(*np.nonzero(row & ~second))]
    stray = [(int(x), int(y)) for y, x in zip(*np.nonzero(second & (forecourt | square | ~soil_rules.near(walls, 2)
                                                                    | ~soil_rules.near(first, 1))))]
    assert row.sum() > 100 and len(bare) <= 0.1 * row.sum() and not stray, (int(row.sum()), len(bare), bare[:6], stray[:6])


def test_gate_passages_cross_the_whole_wall():
    """Tâche 35 : le passage d'une porte est un rectangle pavé de part en part du mur, de la largeur de son pont. Relevé
    sur le plan (x0, y0, x1, y1) ; avant, le chemin de l'ouest et de l'est ne mordait qu'une case du premier rang, et
    une colonne de mur se dressait dans le passage, en (65, 97) et (134, 100)."""
    passages = {"sud": (100, 124, 103, 125), "ouest": (65, 97, 66, 100), "est": (133, 100, 134, 103), "nord": (104, 76, 105, 77)}
    closed = [(name, (x, y), int(KINDS[y, x]), str(DECORS[y, x])) for name, (x0, y0, x1, y1) in passages.items()
              for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)
              if KINDS[y, x] != terrain.STREET or not WALK[y, x] or (str(DECORS[y, x]) and not str(DECORS[y, x]).startswith("marsh_gate_"))]
    assert not closed, closed


def wall_layout():
    """Les murs relus dans le plan de masse : l'enceinte, le mur (sa bande de 2 cases hors des passages des portes) et
    les cases sous une tour ; une case est sous une tour si son centre est dans son disque (terrain.build_enclosure).
    Depuis la tâche 35, toutes les tours sont posées."""
    grid_y, grid_x = np.mgrid[0:SIZE, 0:SIZE]
    enclosure = np.zeros((SIZE, SIZE), dtype=bool)
    for x0, y0, x1, y1 in marsh_plan.WALL_RECTS:
        enclosure |= (grid_x >= x0) & (grid_x <= x1) & (grid_y >= y0) & (grid_y <= y1)
    band = enclosure & ~terrain.erode(terrain.erode(enclosure))
    towered = np.zeros((SIZE, SIZE), dtype=bool)
    for tower_x, tower_y, radius in RESULT["towers"]:
        towered |= (grid_x - tower_x) ** 2 + (grid_y - tower_y) ** 2 <= radius ** 2
    return enclosure, band & (KINDS != terrain.STREET), towered


def tower_anchor(tower_x, tower_y, radius):
    """La case qui porte une tour : celle au nord de son pied, sous son disque et cachée par elle, pour que la case du
    pied garde son dessus de mur (tâche 34) : toujours pour une tour d'angle ou de redan ; pour une tour de porte, quand
    son pied tombe sur le mur (portes de l'ouest et de l'est, tâche 35). Sinon, celle de son pied (la porte témoin)."""
    cell_x, cell_y = math.floor(tower_x + 0.5 + 1e-6), math.ceil(tower_y + 0.5 + radius - 1e-6) - 1
    on_wall = marsh_plan_band()[cell_y, cell_x] and KINDS[cell_y, cell_x] != terrain.STREET     # le mur du fossé est de l'eau
    return (cell_x, cell_y) if radius == terrain.GATE_TOWER_RADIUS and not on_wall else (cell_x, cell_y - 1)


def plan_enclosure():
    """L'emprise de l'enceinte, murs compris, relue dans le plan de masse."""
    grid_y, grid_x = np.mgrid[0:SIZE, 0:SIZE]
    enclosure = np.zeros((SIZE, SIZE), dtype=bool)
    for x0, y0, x1, y1 in marsh_plan.WALL_RECTS:
        enclosure |= (grid_x >= x0) & (grid_x <= x1) & (grid_y >= y0) & (grid_y <= y1)
    return enclosure


def marsh_plan_band():
    """La bande de 2 cases des murs, relue dans le plan de masse."""
    enclosure = plan_enclosure()
    return enclosure & ~terrain.erode(terrain.erode(enclosure))


RAMPART_DECOR = re.compile(r"marsh_(rampart|curtain_\w+|wall_top_\w+|tower_\w+)")


def inner_foot_ring(walk):
    """Les cases praticables de la ville à 3 cases au plus d'une case du rempart posée sur la carte (son motif, ou le
    rempart nu des cases que ses images cachent : au front sud, le dessus relevé couvre 3 rangs de plus que la bande
    du plan), et l'intérieur de l'enceinte : (anneau, intérieur)."""
    inside = plan_enclosure() & ~marsh_plan_band()
    wall = np.vectorize(lambda name: bool(RAMPART_DECOR.fullmatch(str(name))))(DECORS)
    near = np.zeros_like(wall)
    for step_y in range(-3, 4):
        for step_x in range(-3, 4):
            near |= np.roll(np.roll(wall, step_y, axis=0), step_x, axis=1)
    return walk & inside & near, inside


def test_town_walks_around_inside_its_walls():
    """Lot 5, tâche 34 (le plan : « on fait le tour de la ville au pied intérieur des murs sans être caché » ; écrit à
    la relecture du lot, il manquait) : les cases praticables de la ville à 3 cases au plus des murs font une boucle
    fermée autour de la ville — partie du centre de l'enceinte, une marche de case en case (diagonales comprises) qui
    ne pose jamais le pied sur cet anneau ne sort pas de l'intérieur. Aucune n'est cachée par un rempart : c'est
    test_nothing_walkable_hides_behind_ramparts."""
    ring, inside = inner_foot_ring(WALK)
    rows, columns = np.nonzero(inside)
    start = (int(rows.mean()), int(columns.mean()))
    assert not ring[start], start
    seen, queue, escaped = {start}, deque([start]), None
    while queue and escaped is None:
        cell_y, cell_x = queue.popleft()
        for step_y in (-1, 0, 1):
            for step_x in (-1, 0, 1):
                near = (cell_y + step_y, cell_x + step_x)
                if near in seen or ring[near]:
                    continue
                if not inside[near]:
                    escaped = near
                    break
                seen.add(near)
                queue.append(near)
    assert escaped is None and ring.sum() > 300, (escaped, int(ring.sum()))


def test_tower_feet_keep_their_wall_top():
    """Une tour d'un coin du nord a son pied sur le mur qui arrive du sud : la case de son pied, dessinée devant la
    tour, garde son dessus de mur (sans lui, le corps de la tour se voyait par un trou du chemin de ronde). Relevé sur
    le plan : les pieds des deux tours des coins du nord (D29 : une tour par coin, rayon 3,2, pied en y 84,2)."""
    expected = {(70, 84): "marsh_wall_top_town_e", (131, 84): "marsh_wall_top_moat_e"}
    found = {cell: str(DECORS[cell[1], cell[0]]) for cell in expected}
    assert found == expected, found


def test_every_wall_cell_is_dressed():
    """Lot 5, tâche 34 : le mur est un relief de 3 cases. Une case de mur dont la voisine du sud n'est pas du mur montre
    sa face, une colonne de courtine : au pied mouillé si le sud est le fossé, au pied sec (« inner ») si c'est la
    ville ; la case au nord d'une colonne est couverte par son dessus (le rempart nu) ; toute autre case porte un dessus
    de mur, ou reste nue sous une tour qui la cache (dans son disque, dessinée avant elle). Le mur passe sous les
    tours ; la case de l'ancre d'une tour la porte (tower_anchor), les quatre colonnes de la porte du sud sont sous
    elle. Depuis la tâche 35, toutes les tours sont posées, celles des quatre portes comprises."""
    enclosure, wall, towered = wall_layout()
    row, _ = south_front()
    gate_x, _ = south_gate()
    gate = {(x, y) for x in range(math.floor(gate_x - 1.5), math.floor(gate_x + 1.5) + 1) for y in (row - 1, row)}
    feet = {tower_anchor(tower_x, tower_y, radius) for tower_x, tower_y, radius in RESULT["towers"]}
    grid_y, grid_x = np.mgrid[0:SIZE, 0:SIZE]
    behind_tower = np.zeros((SIZE, SIZE), dtype=bool)          # sous le disque d'une tour, et dessinée avant elle
    for tower_x, tower_y, radius in RESULT["towers"]:
        behind_tower |= (((grid_x - tower_x) ** 2 + (grid_y - tower_y) ** 2 <= radius ** 2)
                         & (grid_y + 1 <= tower_y + 0.5 + radius))
    # Une colonne sous une tour de porte, dessinée avec elle ou après (son pied n'est pas plus au nord) : la tour la
    # cache, elle reste nue ; le rang au nord du passage d'une porte de l'ouest ou de l'est (tâche 35).
    under_gate_tower = np.zeros((SIZE, SIZE), dtype=bool)
    for tower_x, tower_y, radius in RESULT["towers"]:
        if radius == terrain.GATE_TOWER_RADIUS:
            under_gate_tower |= (((grid_x - tower_x) ** 2 + (grid_y - tower_y) ** 2 <= radius ** 2)
                                 & (grid_y + 1 >= tower_y + 0.5 + radius - 1e-6))
    column = wall & ~np.roll(wall, -1, axis=0) & ~under_gate_tower
    wrong = []
    for cell_y, cell_x in zip(*np.nonzero(wall)):
        if (cell_x, cell_y) in gate:
            continue
        if (cell_x, cell_y) in feet:
            expected = r"marsh_tower_[a-z_]+"
        elif under_gate_tower[cell_y, cell_x]:
            expected = "marsh_rampart"
        elif column[cell_y, cell_x]:
            expected = (r"marsh_curtain_inner_([01]{2}|corner_n[we]|lip_[ew])" if enclosure[cell_y + 1, cell_x]   # les coudes : test_redan_elbows_turn_the_walkway
                        else r"marsh_curtain_([01]{2}|end_[ew]|turn_[ew])")                    # D29 : les angles saillants sans tour
        elif column[cell_y + 1, cell_x]:
            expected = "marsh_rampart"
        else:
            expected = r"marsh_wall_top_[a-z_]+" + ("|marsh_rampart" if behind_tower[cell_y, cell_x] else "")
        name = str(DECORS[cell_y, cell_x])
        if not re.fullmatch(expected, name):
            wrong.append(((int(cell_x), int(cell_y)), name, expected))
    assert not wrong, (len(wrong), wrong[:10])
    assert column.sum() > 100 and len(feet) == 12, (int(column.sum()), len(feet))


def test_wall_tops_face_the_moat_and_the_town():
    """Un dessus de mur porte la couvertine du parapet sur son bord qui donne sur le fossé, la lèvre d'herbe sur celui
    qui donne sur la ville ; à un angle rentrant, la couvertine tourne au coin. Relevé à la main sur le plan : les deux
    murs du redan ouest et de son pendant à l'est, et les deux angles rentrants du sud."""
    expected = {(69, 84): "moat_w", (70, 84): "town_e", (130, 84): "town_w", (131, 84): "moat_e",
                (73, 120): "town_n", (74, 120): "town_ne", (73, 121): "moat_corner_sw", (74, 121): "town_e",
                (126, 120): "town_n", (125, 120): "town_nw", (126, 121): "moat_corner_se", (125, 121): "town_w"}
    found = {cell: str(DECORS[cell[1], cell[0]]) for cell in expected}
    assert found == {cell: f"marsh_wall_top_{side}" for cell, side in expected.items()}, found


def test_redan_elbows_turn_the_walkway():
    """Au coude d'un redan, le mur de l'ouest (ou de l'est) tombe sur la face d'un mur du nord : le dessus des deux
    colonnes du coude continue le chemin de ronde, sans la couvertine du fossé en travers. Celle du côté du fossé ne
    garde la couvertine qu'à son coin qui touche le fossé (corner_nw, corner_ne), celle du côté de la ville porte la
    lèvre d'herbe sur ce côté (lip_e, lip_w). Relevé à la main sur le plan : les quatre coudes du nord. Leurs joints sont
    de la matière 0, et la colonne voisine s'y raccorde."""
    expected = {(73, 81): "corner_nw", (74, 81): "lip_e", (125, 81): "lip_w", (126, 81): "corner_ne",
                (69, 88): "corner_nw", (70, 88): "lip_e", (130, 88): "lip_w", (131, 88): "corner_ne"}
    found = {cell: str(DECORS[cell[1], cell[0]]) for cell in expected}
    assert found == {cell: f"marsh_curtain_inner_{kind}" for cell, kind in expected.items()}, found
    neighbours = {(72, 81): -1, (127, 81): 0, (68, 88): -1, (132, 88): 0}      # la place du joint du coude dans le nom
    seams = {cell: str(DECORS[cell[1], cell[0]]) for cell in neighbours}
    assert all(name.startswith("marsh_curtain_inner_") and name[len("marsh_curtain_inner_"):][index] == "0"
               for (cell, index), name in zip(neighbours.items(), seams.values())), seams


def test_every_visible_column_top_matches_its_sides():
    """La règle des coudes, sur toute l'enceinte : le dessus d'une colonne couvre sa case et celle du nord. Une colonne
    du dedans ordinaire a le fossé au nord et du mur à l'ouest et à l'est ; une colonne du fossé, la ville au nord. Une
    colonne qui ne colle pas à ses voisines est un coude nommé, ou elle est cachée par une tour posée devant elle (son
    disque la couvre, son pied est plus au sud), ou elle borde le passage d'une porte."""
    enclosure, wall, _ = wall_layout()
    side = lambda cell_x, cell_y: "wall" if wall[cell_y, cell_x] else ("town" if enclosure[cell_y, cell_x] else "moat")
    band = enclosure & ~terrain.erode(terrain.erode(enclosure))
    passages = band & (KINDS == terrain.STREET)                       # la rue d'une porte traverse la bande du mur
    posed = RESULT["towers"]
    wrong = []
    for cell_y, cell_x in zip(*np.nonzero(np.vectorize(lambda name: str(name).startswith("marsh_curtain_"))(DECORS))):
        name = str(DECORS[cell_y, cell_x])
        inner = name.startswith("marsh_curtain_inner_")
        sides = (side(cell_x, cell_y - 2), side(cell_x - 1, cell_y - 1), side(cell_x + 1, cell_y - 1),
                 side(cell_x - 1, cell_y), side(cell_x + 1, cell_y))
        if sides == ("moat" if inner else "town", "wall", "wall", "wall", "wall"):
            continue
        if inner:
            elbow = {("wall", "wall", "wall", "wall", "wall"): None,
                     ("wall", "wall", "town", "wall", "town"): "lip_e", ("wall", "town", "wall", "town", "wall"): "lip_w"}
            kind = elbow.get(sides, "")
            if kind is None:
                kind = "corner_nw" if side(cell_x - 1, cell_y - 2) == "moat" else "corner_ne"
        else:       # D29 : un angle saillant sans tour, au pied mouillé : le bout d'un front, et son coude côté ville
            kind = {("wall", "moat", "wall", "moat", "wall"): "end_w", ("wall", "wall", "moat", "wall", "moat"): "end_e"}.get(sides, "")
            if sides == ("wall",) * 5:
                kind = "turn_w" if side(cell_x + 1, cell_y - 2) == "town" else "turn_e"   # la ville au nord-est : le bout ouest
        if kind and name == ("marsh_curtain_inner_" if inner else "marsh_curtain_") + kind:
            continue
        hidden = any((cell_x - tower_x) ** 2 + (cell_y - tower_y) ** 2 <= radius ** 2 and tower_y + 0.5 + radius > cell_y + 1
                     for tower_x, tower_y, radius in posed)
        beside_passage = passages[cell_y - 1:cell_y + 2, cell_x - 1:cell_x + 2].any()
        if not hidden and not beside_passage:
            wrong.append(((int(cell_x), int(cell_y)), name, sides))
    assert not wrong, wrong


def test_every_wall_top_matches_its_sides():
    """La règle du relevé, sur toute l'enceinte : le nom d'un dessus dit ses bords ouverts (nord, ouest, est ; le sud
    d'un dessus est toujours du mur), tous sur le fossé ou tous sur la ville ; un dessus sans bord ouvert touche le
    fossé par un coin."""
    enclosure, wall, _ = wall_layout()
    side = lambda cell_x, cell_y: "wall" if wall[cell_y, cell_x] else ("town" if enclosure[cell_y, cell_x] else "moat")
    wrong = []
    for cell_y, cell_x in zip(*np.nonzero(np.vectorize(lambda name: str(name).startswith("marsh_wall_top_"))(DECORS))):
        edges = {letter: side(cell_x + step_x, cell_y + step_y) for letter, (step_x, step_y) in
                 (("n", (0, -1)), ("w", (-1, 0)), ("e", (1, 0)), ("s", (0, 1)))}
        opened = {letter: kind for letter, kind in edges.items() if kind != "wall"}
        if opened:
            kinds = set(opened.values())
            expected = f"{kinds.pop()}_{''.join(opened)}" if len(kinds) == 1 and "s" not in opened else "?"
            if expected == "moat_n":        # D29 : le bout d'un mur du nord à un angle saillant, la ville à l'est ou à l'ouest
                expected = "moat_n_w" if side(cell_x + 1, cell_y + 2) == "town" else "moat_n_e"
        else:
            diagonals = (("sw", (-1, 1)), ("se", (1, 1)), ("nw", (-1, -1)), ("ne", (1, -1)))
            corners = [letters for letters, (step_x, step_y) in diagonals if side(cell_x + step_x, cell_y + step_y) == "moat"]
            towns = [letters for letters, (step_x, step_y) in diagonals if side(cell_x + step_x, cell_y + step_y) == "town"]
            expected = (f"moat_corner_{corners[0]}" if len(corners) == 1 else
                        f"town_corner_{towns[0]}" if not corners and len(towns) == 1 else "?")   # D29 : un angle saillant
        if str(DECORS[cell_y, cell_x]) != f"marsh_wall_top_{expected}":
            wrong.append(((int(cell_x), int(cell_y)), str(DECORS[cell_y, cell_x]), expected, edges))
    assert not wrong, (len(wrong), wrong[:6])


def test_corner_towers_stand_on_their_feet():
    """Lot 5, tâche 34 : chaque tour d'un coin est un décor posé sur la case au nord de son pied (tower_anchor), son pied
    au bas de son disque, dessinée à son rayon (3,2 ; 2,6 : les tours des portes). Une par coin depuis D29."""
    corners = [tower for tower in RESULT["towers"] if tower[2] != terrain.GATE_TOWER_RADIUS]
    assert len(corners) == 4, corners
    problems = []
    for tower_x, tower_y, radius in corners:
        foot_x, foot_y = tower_x + 0.5, tower_y + 0.5 + radius
        cell_x, cell_y = tower_anchor(tower_x, tower_y, radius)                       # pos : x dans [0, 1), y dans (1, 2]
        name = str(DECORS[cell_y, cell_x])
        pos_x, pos_y = MOTIF_POSITIONS.get(name, (None, None))
        widths = [PIECE_ENTRIES[drawing]["l"] for drawing in MOTIF_DRAWINGS.get(name, [])]
        if (not name.startswith("marsh_tower_") or pos_x is None or abs(cell_x + pos_x - foot_x) > 0.02
                or abs(cell_y + pos_y - foot_y) > 0.02 or not widths or not all(2 * radius <= width <= 2 * radius + 0.6 for width in widths)):
            problems.append(((foot_x, foot_y, radius), name, (pos_x, pos_y), widths))
    assert not problems, problems


def test_one_tower_per_corner():
    """Verdict de Rodolphe, 20/12 (D29) : « les tours des virages se superposent trop » → une tour par coin, les crans
    gardés. Chaque coin de l'enceinte en redans a trois angles saillants ; seul celui du milieu porte une tour, au
    dessin et au rayon d'une tour d'angle (3,2). Relevé sur le plan de masse : les coins des rectangles du milieu."""
    corners = sorted((x, y, radius) for x, y, radius in RESULT["towers"] if radius != terrain.GATE_TOWER_RADIUS)
    expected = [(69.5, 80.5, 3.2), (69.5, 120.5, 3.2), (130.5, 80.5, 3.2), (130.5, 120.5, 3.2)]
    assert corners == expected, corners
    assert len(RESULT["towers"]) == 12, len(RESULT["towers"])
    names = {str(DECORS[tower_anchor(*tower)[::-1]]) for tower in corners}
    assert names == {"marsh_tower_corner"}, names


def test_corner_towers_are_not_hidden():
    """D29 : une tour d'angle n'est cachée par aucune autre tour. La part des points opaques de son image que couvrent
    les images des tours dessinées après elle (leur pied plus au sud) reste sous 5 %. Avant D29, au coin nord-ouest,
    trois tours à moins de 9 cases s'empilaient."""
    placed = []
    for tower_x, tower_y, radius in RESULT["towers"]:
        name = str(DECORS[tower_anchor(tower_x, tower_y, radius)[::-1]])
        drawing = MOTIF_DRAWINGS[name][0]
        entry, mask = PIECE_ENTRIES[drawing], ramparts.opaque(drawing)
        foot_x, foot_y = tower_x + 0.5, tower_y + 0.5 + radius
        left = round((foot_x - entry["ax"]) * CELL_POINTS)
        top = round((foot_y - entry["ay"]) * CELL_POINTS)
        placed.append((radius, foot_y, left, top, mask))
    hidden = []
    for radius, foot_y, left, top, mask in placed:
        if radius == terrain.GATE_TOWER_RADIUS:
            continue
        covered = np.zeros(mask.shape, dtype=bool)
        for _, other_foot, other_left, other_top, other in placed:
            if other_foot <= foot_y:
                continue
            x0, y0 = max(left, other_left), max(top, other_top)
            x1 = min(left + mask.shape[1], other_left + other.shape[1])
            y1 = min(top + mask.shape[0], other_top + other.shape[0])
            if x0 < x1 and y0 < y1:
                covered[y0 - top:y1 - top, x0 - left:x1 - left] |= other[y0 - other_top:y1 - other_top, x0 - other_left:x1 - other_left]
        share = (covered & mask).sum() / mask.sum()
        if share > 0.05:
            hidden.append((left, top, round(float(share), 3)))
    assert not hidden, hidden


# L'habillage des faces (D29, tâche 40) : une pièce posée sur la case devant une colonne de courtine, son pied au pied de
# la face ; une nappe de lierre couvre sa colonne et les suivantes à l'est (marsh_wall_ivy_<largeur>), une fissure la
# sienne ; « _eau » devant le fossé, « _sol » devant le talus.
DRESSING = re.compile(r"marsh_wall_(?:ivy_([123])|crack)_(eau|sol)")


def face_columns():
    """Les colonnes de courtine posées sur la carte, chacune une face tournée vers le sud : (x, rang de son pied)."""
    cells = np.nonzero(np.vectorize(lambda name: str(name).startswith("marsh_curtain_"))(DECORS))
    return {(int(cell_x), int(cell_y)) for cell_y, cell_x in zip(*cells)}


def dressings():
    """Chaque pièce d'habillage posée : (motif, première colonne, rang du pied de la face, nombre de colonnes)."""
    cells = np.nonzero(np.vectorize(lambda name: bool(DRESSING.fullmatch(str(name))))(DECORS))
    found = []
    for cell_y, cell_x in zip(*cells):
        width = DRESSING.fullmatch(DECORS[cell_y, cell_x]).group(1)
        found.append((str(DECORS[cell_y, cell_x]), int(cell_x), int(cell_y) - 1, int(width) if width else 1))
    return found


def test_ivy_covers_a_share_of_faces():
    """D29, tâche 40 (« plus de lierre ») : les nappes de lierre couvrent de 25 à 40 % des colonnes de courtine de la
    carte, et rien que des colonnes de courtine."""
    faces = face_columns()
    covered, astray = set(), []
    for name, first, row, width in dressings():
        if "_ivy_" in name:
            columns = {(first + step, row) for step in range(width)}
            astray += sorted(columns - faces)
            covered |= columns
    share = len(covered & faces) / len(faces)
    assert not astray and 0.25 <= share <= 0.40, (round(share, 3), len(faces), astray[:6])


def soil_types():
    """Le type de case de chaque sol du jeu de tuiles du marais (src/biomes/registre.js) : une eau est calme, sauf
    déclarée profonde ; un sol peint est « sol », sauf type écrit."""
    types = {name: "eau_profonde" if "profond: true" in rest else "eau_calme"
             for name, rest in re.findall(r'waterSoil\("([a-z_]+)", (\{[^\n]*)', TILESET)}
    for name, rest in re.findall(r'paintedTerrain\("([a-z_]+)"([^\n]*)', TILESET):
        declared = re.search(r'type: "([a-z_]+)"', rest)
        types[name] = declared.group(1) if declared else "sol"
    return types


def test_tower_feet_are_dirty_only_in_the_water():
    """Relecture du lot 5 (le plan, tâche 39 : « le pied d'une tour dans l'eau » ; « les faces au pied sec ne changent
    pas ») : une tour dont le pied touche l'eau (une case d'eau sous son disque, au rang de son pied) garde le pied sale ;
    une tour au pied sur la terre ou le pavé prend son motif « _dry », dessiné par marsh_tower_gate_dry (ou son second
    dessin, marsh_tower_gate_dry_2, D30). Mesuré avant :
    les deux tours de la porte du nord, sur le pavé de la ville, portaient la vase du fossé."""
    drawings = dict(re.findall(r'motif\("(marsh_tower_[a-z_]+)", \{[^\n]*dessins: \["([a-z0-9_]+)"\]', TILESET))
    wrong, dry = [], []
    for cell_y, cell_x in zip(*np.nonzero(np.vectorize(lambda name: str(name).startswith("marsh_tower_"))(DECORS))):
        motif = str(DECORS[cell_y, cell_x])
        tower_x, tower_y, radius = min(RESULT["towers"], key=lambda tower: (tower[0] - cell_x) ** 2 + (tower[1] - cell_y) ** 2)
        foot_x, foot_y = tower_x + 0.5, tower_y + 0.5 + radius
        _, foot_row = ramparts.foot_cell(foot_x, foot_y)
        under = KINDS[foot_row, int(np.floor(foot_x - radius)):int(np.floor(foot_x + radius)) + 1]
        wet = bool(np.isin(under, (terrain.WATER, terrain.DEEP)).any())
        dry += [] if wet else [motif]
        if motif.endswith("_dry") == wet or (not wet and drawings.get(motif) not in ("marsh_tower_gate_dry", "marsh_tower_gate_dry_2")):
            wrong.append((motif, int(cell_x), int(cell_y), "dans l'eau" if wet else "au sec", drawings.get(motif)))
    assert not wrong and len(dry) == 2, (wrong, dry)


def test_wall_dressing_keeps_cells():
    """D29, tâche 40 : une pièce d'habillage ne change ni le type ni l'étage de sa case (l'étage suit le type,
    src/core/carte.js) : elle est posée sur une case sans décor ni blocage (le générateur), et son motif est déclaré du
    type du sol de la case — eau calme devant le fossé (« _eau »), sol devant le talus (« _sol »)."""
    types = soil_types()
    legend = GAME_MAP["legende"]
    wrong = []
    for name, first, row, _ in dressings():
        entry = legend[GAME_MAP["grille"][row + 1][first]]
        expected = types.get(entry["sol"])
        family = "eau" if str(expected).startswith("eau") else "sol"
        if (MOTIF_TYPES.get(name) != expected or not name.endswith(f"_{family}") or entry.get("decor")
                or RESULT["blocked"][row + 1, first]):
            wrong.append((name, first, row + 1, entry["sol"], expected, MOTIF_TYPES.get(name)))
    assert dressings() and not wrong, wrong[:6]


def test_wall_dressing_follows_its_rules():
    """D29, tâche 40 : deux pièces d'habillage ne couvrent jamais la même colonne ; aucune à moins de 2 colonnes du
    passage d'une porte ; le long d'une face (ses colonnes voisines sur un rang, hors des abords des portes et des
    colonnes dont la case de devant n'est pas libre — un décor de la flore, une case cachée par une tour), une
    fissure toutes les 6 à 10 colonnes — deux fissures voisines à 6 à 10 colonnes l'une de l'autre, et jamais plus de 10
    colonnes sans fissure au bout d'une face. Sur tout un rang, même là où une face est coupée (un nénuphar, une case
    cachée), deux fissures ne sont jamais à moins de 6 colonnes (relecture du lot 5 : 5 et 4 au front sud). Une pièce
    ne couvre que des colonnes de courtine."""
    passage = marsh_plan_band() & (KINDS == terrain.STREET)
    near_gate = {(x, row) for x, row in face_columns()
                 if passage[row - 1:row + 1, max(0, x - 2):x + 3].any()}
    faces = face_columns()

    def free(x, row):
        """La case de devant pouvait recevoir une pièce : rien n'y est posé qu'une pièce d'habillage, rien ne la bloque."""
        decor = str(DECORS[row + 1, x])
        return (not decor or bool(DRESSING.fullmatch(decor))) and not RESULT["blocked"][row + 1, x]

    usable = {(x, row) for x, row in faces - near_gate if free(x, row)}
    seen, overlaps, by_gate, cracks = set(), [], [], {}
    for name, first, row, width in dressings():
        for step in range(width):
            column = (first + step, row)
            overlaps += [column] if column in seen or column not in faces else []
            by_gate += [column] if column in near_gate else []
            seen.add(column)
        if "_crack_" in name:
            cracks.setdefault(row, []).append(first)
    gaps = []
    for x, row in sorted(usable, key=lambda cell: (cell[1], cell[0])):
        if (x - 1, row) in usable:
            continue                                     # pas le début d'une face
        end = x
        while (end + 1, row) in usable:
            end += 1
        marks = [x - 1] + sorted(crack for crack in cracks.get(row, []) if x <= crack <= end) + [end + 1]
        inner = list(zip(marks[1:-2], marks[2:-1]))
        if any(after - before > 11 for before, after in zip(marks, marks[1:])) or \
                any(not 6 <= after - before <= 10 for before, after in inner):
            gaps.append((row, x, end, marks[1:-1]))
    close = [(row, before, after) for row, columns in cracks.items()
             for before, after in zip(sorted(columns), sorted(columns)[1:]) if after - before < 6]
    assert not overlaps and not by_gate and not gaps and not close, (overlaps[:4], by_gate[:4], gaps[:4], close)


def test_no_empty_screen():
    """Lot 8 (D33 ; cahier : « le contrôle « pas d'écran vide » sur toute la carte ») : où que le héros se tienne dehors,
    chacun de ses deux écrans de l'iPad (objects.VIEWS, mesurés en jeu, poussés dans la carte à ses bords) montre au
    moins un objet posé ou une construction (un bâtiment, la fontaine, une tour, un panneau, une barque, un ouvrage de
    l'eau), et au moins une chose qui bouge : de l'eau, une plante ou un arbre au vent, une cheminée qui fume, des ailes qui tournent."""
    counted = set(objects.COUNTED_DECORS) | {marsh_plan.WRECK} | set(marsh_plan.SLUICE_PIECES.values())
    shown = np.isin(DECORS, list(counted)) | np.vectorize(lambda name: name.startswith(objects.COUNTED_PREFIXES))(DECORS.astype(str))
    shown |= KINDS == terrain.FOUNTAIN
    for thing in GAME_MAP["objets"]:
        if thing["genre"] in ("batiment", "meuble"):                  # une construction, une barque amarrée
            shown[thing["y"]:thing["y"] + thing["h"], thing["x"]:thing["x"] + thing["l"]] = True
        elif thing["genre"] == "panneau":
            shown[thing["y"], thing["x"]] = True
    # Ce qui bouge : l'eau, la fontaine, une plante ou un arbre au vent (`vent` au jeu de tuiles), une cheminée qui fume
    # ou des ailes qui tournent (`fume`, `tourne` à l'index des pièces).
    windy = set(re.findall(r'motif\("([a-z0-9_]+)", \{[^}]*?vent: [0-9.]+', TILESET)) | set(PLANT_ROLES)
    moving = np.isin(KINDS, terrain.WET + (terrain.FOUNTAIN, terrain.REEDS, terrain.WOOD, terrain.TALL_GRASS))
    moving |= np.isin(DECORS, list(windy))
    drawings = dict(re.findall(r'batiment\("([a-z0-9_]+)", \{ dessin: "([a-z0-9_]+)"', TILESET))
    for thing in (thing for thing in GAME_MAP["objets"] if thing["genre"] == "batiment"):
        entry = PIECE_ENTRIES.get(drawings.get(thing["motif"], thing["motif"]), {})
        if "fume" in entry or "tourne" in entry:
            moving[thing["y"]:thing["y"] + thing["h"], thing["x"]:thing["x"] + thing["l"]] = True
    empty = []
    for mask, what in ((shown, "objet"), (moving, "mouvement")):
        table = np.pad(mask.astype(int), ((1, 0), (1, 0))).cumsum(0).cumsum(1)
        for columns, rows in objects.VIEWS:
            for y, x in np.argwhere(REACHED):
                top, left = min(max(0, y - rows // 2), SIZE - rows), min(max(0, x - columns // 2), SIZE - columns)
                if table[top + rows, left + columns] - table[top, left + columns] - table[top + rows, left] + table[top, left] == 0:
                    empty.append((what, columns, rows, int(x), int(y)))
    assert not empty, (len(empty), empty[:8])


def test_scenes_are_laid():
    """Lot 8 (D33) : les objets vont par scènes, là où quelqu'un s'en sert — à chaque abri de potager ses outils et ses
    cageots, au pied de chaque ponton de pêche un objet de pêche, et dans chaque îlot secret sa trouvaille, jamais la
    même deux fois."""
    garden_things = {name for group in objects.GARDEN_SETS for name in group}
    fishing_things = {name for group in objects.PIER_SETS for name in group}
    problems = []
    for thing in RESULT["constructions"]:
        if thing["motif"].startswith("marsh_shelter"):
            x, y = thing["x"], thing["y"]
            near = DECORS[max(0, y - 6):y + thing["h"] + 6, max(0, x - 6):x + thing["l"] + 6]
            if len(set(near.ravel()) & garden_things) < 2:
                problems.append(f"abri ({x}, {y}) : {sorted(set(near.ravel()) & garden_things)}")
    for end_x, end_y, step_x, step_y in RESULT["jetties"]:
        root_x, root_y = objects.jetty_root(KINDS, end_x, end_y, step_x, step_y)
        if not set(DECORS[root_y - 3:root_y + 4, root_x - 3:root_x + 4].ravel()) & fishing_things:
            problems.append(f"ponton ({end_x}, {end_y}) : rien de la pêche au pied, en ({root_x}, {root_y})")
    finds = []
    for islet_x, islet_y in RESULT["secret_islets"]:
        found = set(DECORS[islet_y - 4:islet_y + 5, islet_x - 4:islet_x + 5].ravel()) & set(objects.ISLET_FINDS)
        if len(found) != 1:
            problems.append(f"îlot ({islet_x}, {islet_y}) : trouvailles {sorted(found)}")
        finds += sorted(found)
    if len(finds) != len(set(finds)):
        problems.append(f"trouvailles répétées : {finds}")
    assert not problems, problems


if __name__ == "__main__":
    failed = 0
    for name, function in list(globals().items()):
        if name.startswith("test_"):
            try:
                function()
                print("ok   ", name)
            except Exception as error:                    # un test raté ne cache pas les suivants
                failed += 1
                print("ÉCHEC", name, type(error).__name__, str(error)[:600])
    print(f"{failed} échec(s)")
    sys.exit(1 if failed else 0)
