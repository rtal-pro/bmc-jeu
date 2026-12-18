"""Le catalogue de chaque biome (D15, D18) : les pièces fabriquées par art/build.py, rangées par famille, un onglet
par famille, et la place de chacune sur la planche de son onglet, à la taille de l'écran de l'iPad (en paysage et en
portrait). La Côte d'Opale (opal_tabs) et le marais audomarois (marsh_tabs) ont chacun le leur. La page du jeu le dessine par-dessus la partie, depuis l'Atelier (src/app/catalogue.js),
avec ses propres images : outils/assembler.py y met seulement ces places (layout()).
Toute pièce fabriquée est rangée dans un onglet d'un biome, sauf les images d'animation des personnages, dont on
montre une sélection : une pièce nouvelle sans onglet arrête l'assemblage.
"""
import importlib
import pathlib
import pkgutil
import sys

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "art"))
import pieces                                         # noqa: E402
from kit.charter import CELL                          # noqa: E402

OUT = ROOT / "art/out"
INDOOR_TAB = "interieurs"                             # l'onglet ouvert d'abord quand le joueur est dans une maison
# La place laissée à la planche, en points CSS : l'écran de l'iPad moins la barre d'onglets, la légende et une marge
# de 8 points (la grille de #catalogue, src/page/tete.html).
VIEWS = {"landscape": (1164, 660), "portrait": (804, 996)}
GAP, SECTION_GAP, MARGIN = 6, 16, 8
DIRECTIONS = ("s", "o", "n", "e")                     # de face, de profil gauche, de dos, de profil droit


def by_module():
    return {info.name: getattr(importlib.import_module(f"pieces.{info.name}"), "PIECES", [])
            for info in sorted(pkgutil.iter_modules(pieces.__path__), key=lambda module_info: module_info.name)}


def terrain_of(modules):
    every = [piece for found in modules.values() for piece in found]
    return lambda name: [[piece.name] for piece in every if piece.terrain == name]


def marsh_tabs(modules):
    """Les onglets du marais audomarois : ses 20 sols peints, à parité (D20, lot 2) ; sa fontaine (lot 3) ; ses plantes,
    ses potagers et ses ouvrages de bois (lot 4) ; ses remparts et sa porte témoin (lot 5)."""
    terrain = terrain_of(modules)
    grounds = lambda *names: [terrain(name) for name in names]
    return [
        ("terres", "Terres", "Les sols nus du marais : gadoue (et son humeur craquelée), berge, sol de roselière, chemin "
         "de terre (et son humeur herbue), terre de potager, chemin de ronde. Chaque sol a ses 14 carreaux de bord et "
         "ses 38 pleins, posés en damier pour que deux voisins ne se ressemblent jamais.",
         grounds("marsh_mud", "marsh_cracked_mud", "marsh_bank", "marsh_reed_ground", "marsh_path", "marsh_track",
                 "marsh_garden_soil", "marsh_wall_walk")),
        ("herbes", "Herbes", "Les sols herbus : la prairie humide et ses trois humeurs (fleurie, fauchée, pâturée), "
         "posées par plaques sur elle et fondues sans bord ; le talus des remparts ; le sous-bois de saules.",
         grounds("marsh_meadow", "marsh_meadow_flowers", "marsh_meadow_mown", "marsh_pasture", "marsh_rampart_bank",
                 "marsh_willow_floor")),
        ("paves", "Pavés", "Les sols bâtis : les cours en pierres plates et leurs humeurs, le pavé herbu du pied des "
         "murs (la mousse dans les joints, et ses touffes semées au hasard de la case) et les dalles ; les rues en rangs "
         "de grès, les briques en épi des ruelles, la place en éventail, les planches des pontons. Une pierre, une "
         "brique ou une planche est entière ou absente, jamais coupée par un raccord.",
         grounds("marsh_yard", "marsh_weedy_yard", "marsh_slabs", "marsh_street", "marsh_herringbone", "marsh_square", "marsh_planks")
         + [[[piece.name for piece in modules["marsh_paving"] if not piece.terrain]]]),
        ("eau", "Eau", "La grande fontaine de la place (lot 3) : sa margelle et sa rosace, un tapis posé sur le bassin ; "
         "sa vasque, d'où l'eau déborde en rideau (les gouttes, le jet et les rides bougent en jeu). Les huit eaux du "
         "marais ne sont pas des pièces : le moteur les peint, chacune avec le style de son sol.",
         [[["marsh_fountain_rim"], ["marsh_fountain_vasque"]]]),
        ("plantes", "Plantes", "Les plantes du marais (lot 4) : sur l'eau, les nénuphars blancs et jaunes, la morène, la "
         "sagittaire et le butome ; dans la roselière, les roseaux, les massettes, les iris, les rubaniers, les touradons "
         "de laîche et le jonc ; sur la berge, le populage, la cardamine, la salicaire, la reine-des-prés et "
         "l'eupatoire ; les saules têtards, les aulnes et les saules cendrés.",
         [variants(modules, "marsh_plants"), variants(modules, "marsh_banks"), variants(modules, "marsh_trees")]),
        ("potagers", "Potagers", "Les légumes des potagers flottants (lot 4), un bout de rang par case : carottes, "
         "choux-fleurs, poireaux, salades, potirons, haricots à rames.",
         [variants(modules, "marsh_gardens")]),
        ("pontons", "Pontons", "Les ouvrages de bois (lot 4) : le ponton et sa rambarde de pieux, la passerelle de deux "
         "planches, le pont et son garde-corps ; la bacôve, la barque noire des maraîchers.",
         [variants(modules, "marsh_piers")]),
        ("remparts", "Remparts", "Les remparts et la porte du Marais (lot 5, D25) : la courtine en colonnes d'une case, "
         "par paire de joints (chaque joint porte l'une de deux matières, deux colonnes de même joint se raccordent "
         "sans couture) et ses quatre tirages (nue, lierre, giroflée et coulures, fente de tir) ; la tour d'angle et "
         "sa terrasse ; la tour de porte et sa poivrière ; la porte, l'ombre de sa voûte, le pont de pierre et son "
         "parapet. Le reste de l'enceinte (tâche 34) : la colonne vue de la ville, au pied sec, et ses trois tirages ; "
         "les colonnes des coudes des redans, dont le dessus continue le chemin de ronde ; les dessus de mur, côté fossé, "
         "côté ville et aux angles rentrants ; la tour des redans. La porte du nord vue de la ville (tâche 35) : son "
         "arche vide, où se voient le sol du passage et le héros.",
         [[[f"marsh_curtain_{joints}_{draw}" for draw in range(4)] for joints in ("00", "01", "10", "11")],
          [[f"marsh_curtain_inner_{joints}_{draw}" for draw in range(3)] for joints in ("00", "01", "10", "11")]
          + [[f"marsh_curtain_inner_{elbow}" for elbow in ("corner_nw", "lip_e", "lip_w", "corner_ne")]],
          [[f"marsh_wall_top_{name}" for name in ("moat", "town", "town_n", "town_nw", "moat_corner")]],
          [["marsh_tower_corner"], ["marsh_tower_redan"], ["marsh_tower_gate"]],
          [["marsh_gate_south"], ["marsh_gate_north"], ["marsh_gate_south_vault"], ["marsh_stone_bridge", "marsh_stone_bridge_rail"]]]),
    ]


def variants(modules, module):
    """Les pièces d'un module, chaque plante avec ses variantes (marsh_iris_a, marsh_iris_b) dans un même groupe."""
    groups = {}
    for piece in modules[module]:
        family = piece.name[:-2] if piece.name[-2:] in ("_a", "_b", "_c") else piece.name
        groups.setdefault(family, []).append(piece.name)
    return list(groups.values())


def opal_tabs(modules):
    """Les onglets : (id, étiquette, légende, sections). Une section commence une rangée ; c'est une liste de
    groupes, et un groupe (une liste de noms de pièces) ne se coupe jamais entre deux rangées."""
    every = [piece for found in modules.values() for piece in found]
    plain = lambda module, skip=(): [[piece.name] for piece in modules[module] if piece.name not in skip]
    terrain = terrain_of(modules)
    figures = list(dict.fromkeys(piece.figure[0] for piece in every if piece.figure))
    cliff_parts = ("opal_stairs", "cave_mouth")
    return [
        ("sols", "Sols", "Les sols du dehors : sable, chemin, herbe, et le pavé de la place. Chaque sol a ses carreaux "
         "pleins et ses carreaux de bord, qui se raccordent à leurs voisins.",
         [terrain("opal_sand"), terrain("opal_path"), terrain("opal_grass"), terrain("cobble_square")]),
        ("falaise", "Falaise", "La falaise de craie : ses carreaux de roche qui se raccordent, l'escalier taillé "
         "et l'entrée de grotte.", [terrain("opal_rock"), [[name] for name in cliff_parts]]),
        ("plantes", "Plantes", "Les trois arbres et l'argousier des dunes, les touffes, l'oyat et les fleurs des "
         "prés. Tous ondulent au vent dans le jeu.", [plain("opal_trees"), plain("opal_plants")]),
        ("rivage", "Rivage", "Le bord de mer : coquillages, galets, étoile de mer, goémon, les deux barques, et le "
         "ponton avec sa rambarde.", [plain("opal_shore", cliff_parts), plain("opal_pier")]),
        ("maisons", "Maisons", "Les onze maisons peintes par le générateur, et le vieux phare.",
         [plain("houses"), plain("opal_lighthouse")]),
        ("marche", "Marché", "La place du marché : trois étals, le réverbère, les cageots de poisson, les tonneaux, "
         "le banc et la pompe à bras.", [plain("market")]),
        ("interieurs", "Intérieurs", "Les sols et les murs des cinq intérieurs : parquet, tomettes, dalles et leurs "
         "paillassons ; murs à la chaux, de faïence, de briques, de pierre, et ce qu'on y accroche.",
         [plain("interior_room")]),
        ("meubles", "Meubles", "Les meubles des cinq intérieurs : épicerie, maison du chef, vieux phare, puis "
         "atelier et refuge.", [plain("interior_furniture"), plain("workshop_furniture")]),
        ("habitants", "Habitants", "Le héros et les tenues des habitants, de face, de profil, de dos ; puis la "
         "marche du héros ; et la bestiole marine, encore grise.",
         [[[f"{figure}_{direction}_idle0" for direction in DIRECTIONS] for figure in figures],
          [[f"heros_s_walk{frame}" for frame in range(8)]], plain("creatures")]),
    ]


# Les biomes et leurs onglets, dans l'ordre des biomes du jeu (src/biomes/).
BIOME_TABS = {"opal_coast": opal_tabs, "marsh": marsh_tabs}


def check_coverage(modules, tab_lists):
    shown = []
    for tab_list in tab_lists:
        in_biome = [name for tab in tab_list for section in tab[3] for group in section for name in group]
        doubles = {name for name in in_biome if in_biome.count(name) > 1}
        assert not doubles, f"pièces montrées deux fois dans un biome : {sorted(doubles)}"
        shown += in_biome
    missing = [piece.name for found in modules.values() for piece in found
               if not piece.figure and piece.name not in shown]
    assert not missing, f"pièces sans onglet dans le catalogue : {missing}"
    absent = [name for name in shown if not (OUT / f"{name}.png").exists()]
    assert not absent, f"images absentes de art/out (lancer python3 -I art/build.py) : {absent}"


def pack(sections, sizes, width):
    """Range les pièces en rangées de `width` points au plus, chaque section sur une nouvelle rangée, chaque groupe
    d'un seul tenant. Rend les places (nom, x, y), la largeur et la hauteur occupées."""
    places, y, used_width = [], MARGIN, 0
    for section in sections:
        x, row_height = MARGIN, 0
        for group in section:
            group_width = sum(sizes[name][0] for name in group) + GAP * (len(group) - 1)
            if x > MARGIN and x + group_width > width - MARGIN:
                x, y, row_height = MARGIN, y + row_height + GAP, 0
            for name in group:
                piece_width, piece_height = sizes[name]
                places.append((name, x, y))
                x += piece_width + GAP
                row_height = max(row_height, piece_height)
            used_width = max(used_width, x - GAP + MARGIN)
        y += row_height + SECTION_GAP
    return places, used_width, y - SECTION_GAP + MARGIN


def best_layout(sections, sizes, view):
    """La largeur de rangée qui montre les pièces le plus grand possible dans la vue."""
    widest = max(sum(sizes[name][0] + GAP for name in group) - GAP for section in sections for group in section) + 2 * MARGIN
    total = sum(size[0] + GAP for size in sizes.values()) + 2 * MARGIN
    best = None
    for width in range(widest, total + 8, 8):
        places, sheet_width, sheet_height = pack(sections, sizes, width)
        scale = min(view[0] / sheet_width, view[1] / sheet_height)
        if best is None or scale > best[0]:
            best = (scale, places, sheet_width, sheet_height)
    return best


def layout():
    """Le catalogue de chaque biome, tel que la page du jeu le dessine : ses onglets et, pour chacun, la place de chaque
    pièce sur sa planche en paysage et en portrait, [nom, x, y, largeur, hauteur] en points de pièce."""
    modules = by_module()
    tab_lists = {biome: make_tabs(modules) for biome, make_tabs in BIOME_TABS.items()}
    check_coverage(modules, tab_lists.values())
    return {biome: biome_layout(tab_list) for biome, tab_list in tab_lists.items()}


def biome_layout(tab_list):
    tab_data = []
    for tab_id, label, caption, sections in tab_list:
        sizes = {name: Image.open(OUT / f"{name}.png").size for section in sections for group in section for name in group}
        views = {}
        for orientation, view in VIEWS.items():
            _, places, width, height = best_layout(sections, sizes, view)
            views[orientation] = {"width": width, "height": height,
                                  "places": [[name, x, y, *sizes[name]] for name, x, y in places]}
        tab_data.append({"id": tab_id, "label": label, "caption": caption, "views": views})
    return {"tabs": tab_data, "indoorTab": INDOOR_TAB, "cellSize": CELL}
