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
from pieces.hero_pack import CATALOGUE, COUNTS as ACTION_FRAMES  # noqa: E402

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
    ses potagers et ses ouvrages de bois (lot 4) ; ses remparts et sa porte témoin (lot 5) ; ses bâtiments, leurs sols,
    leurs murs et leurs meubles (lot 6, D31) ; ses constructions et les repères de ses lieux (lot 7, D32) ; ses
    objets posés et sa faune (lot 8, D33) ; ses habitants et leur marche (lot 9, D35) ; ses lumières, ses bêtes
    dérangées et ses bateliers (lot 10, D37)."""
    terrain = terrain_of(modules)
    grounds = lambda *names: [terrain(name) for name in names]
    plain = lambda module: [[piece.name] for piece in modules[module]]
    family = lambda *prefixes: [plain(name) for name in modules if modules[name]   # un module d'aides n'a pas de pièce
                                and any(name == prefix or name.startswith(prefix + "_") for prefix in prefixes)]
    residents = modules["marsh_characters"] + modules["resident_packs"] + modules["minot_pack"]
    people = list(dict.fromkeys(piece.figure[0] for piece in residents))
    boatmen = list(dict.fromkeys(piece.figure[0] for piece in modules["marsh_boatmen"]))
    walk_frames = {piece.figure[0]: piece.figure[1]["walk"] for piece in residents}   # art/kit/gait.py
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
         "murs sur deux rangs en dégradé (la mousse dans les joints, et ses touffes semées au hasard de la case) et les dalles ; les rues en rangs "
         "de grès, les briques en épi des ruelles, la place en éventail, les planches des pontons. Une pierre, une "
         "brique ou une planche est entière ou absente, jamais coupée par un raccord.",
         grounds("marsh_yard", "marsh_weedy_yard", "marsh_weedy_yard_light", "marsh_slabs", "marsh_street", "marsh_herringbone", "marsh_square", "marsh_planks")
         + [[[piece.name for piece in modules["marsh_paving"] if not piece.terrain]]]),
        ("eau", "Eau", "La grande fontaine de la place (lot 3) : sa margelle et sa rosace, un tapis posé sur le bassin ; "
         "sa vasque, d'où l'eau déborde en rideau (les gouttes, le jet et les rides bougent en jeu). Les huit eaux du "
         "marais ne sont pas des pièces : le moteur les peint, chacune avec le style de son sol.",
         [[["marsh_fountain_rim"], ["marsh_fountain_vasque"]]]),
        ("plantes", "Plantes", "Les plantes du marais (lot 4) : sur l'eau, les nénuphars blancs et jaunes, la morène, la "
         "sagittaire, le butome, la massette à feuilles étroites, le scirpe et la hottonie ; dans la roselière, les roseaux, les massettes, les iris, les rubaniers, les touradons "
         "de laîche et le jonc ; sur la berge, le populage, la cardamine, la menthe, la salicaire, la reine-des-prés, "
         "l'eupatoire et la lysimaque ; les saules têtards, les aulnes et les saules cendrés.",
         [variants(modules, "marsh_plants"), variants(modules, "marsh_vivid"), variants(modules, "marsh_banks"), variants(modules, "marsh_trees")]),
        ("potagers", "Potagers", "Les légumes des potagers flottants (lot 4), un bout de rang par case : carottes, "
         "choux-fleurs, poireaux, salades, potirons, haricots à rames.",
         [variants(modules, "marsh_gardens")]),
        ("pontons", "Pontons", "Les ouvrages de bois (lot 4) : le ponton et sa rambarde de pieux, la passerelle de deux "
         "planches, le pont et son garde-corps ; la bacôve, la barque noire des maraîchers.",
         [variants(modules, "marsh_piers")]),
        ("remparts", "Remparts", "Les remparts et la porte du Marais (lot 5, D25) : la courtine en colonnes d'une case, "
         "par paire de joints (chaque joint porte l'une de deux matières, deux colonnes de même joint se raccordent "
         "sans couture) et ses quatre tirages (nue, lierre, giroflée et coulures, fente de tir) ; la tour d'angle et "
         "sa terrasse ; la tour de porte et sa poivrière, au pied dans le fossé ou au sec sur le pavé (la porte du nord) ; la porte, l'ombre de sa voûte, le pont de pierre et son "
         "parapet. Le reste de l'enceinte (tâche 34) : la colonne vue de la ville, au pied sec, et ses quatre tirages (le dernier, un rapiéçage de briques claires) ; "
         "les colonnes des coudes des redans, dont le dessus continue le chemin de ronde ; les dessus de mur, côté fossé, "
         "côté ville, aux angles rentrants et aux angles saillants ; les bouts du front du fossé aux angles saillants, où le chemin de ronde tourne (une tour par coin, D29). La porte du nord vue de la ville (tâche 35) : son "
         "arche vide, où se voient le sol du passage et le héros. L'habillage des faces (tâche 40) : les nappes de "
         "lierre de 1, 2 et 3 colonnes, posées devant la face, et les fissures sur les joints, face du fossé et face "
         "de la ville.",
         [[[f"marsh_curtain_{joints}_{draw}" for draw in range(4)] for joints in ("00", "01", "10", "11")],
          [[f"marsh_curtain_inner_{joints}_{draw}" for draw in range(4)] for joints in ("00", "01", "10", "11")]
          + [[f"marsh_curtain_inner_{elbow}" for elbow in ("corner_nw", "lip_e", "lip_w", "corner_ne")]],
          [[f"marsh_wall_top_{name}" for name in ("moat", "town", "town_n", "town_nw", "moat_corner", "moat_nw", "moat_n", "town_corner")]],
          [[f"marsh_curtain_{end}" for end in ("end_w", "turn_w", "turn_e", "end_e")]],
          [[f"marsh_wall_ivy_{width}_{draw}" for draw in range(2)] for width in (1, 2, 3)]
          + [[f"marsh_wall_crack_{face}_{draw}" for draw in range(3)] for face in ("outer", "inner")],
          [["marsh_tower_corner", "marsh_tower_corner_2"], ["marsh_tower_gate", "marsh_tower_gate_2", "marsh_tower_gate_dry", "marsh_tower_gate_dry_2"]],
          [["marsh_gate_south"], ["marsh_gate_north"], ["marsh_gate_south_vault"], ["marsh_stone_bridge", "marsh_stone_bridge_rail"]],
          [[piece.name for piece in modules["marsh_banners"]]]]),           # l'étendard des tours de porte, image par image (D33)
        ("batiments", "Bâtiments", "Les seize bâtiments de la ville (lot 6, D31) : la mairie et son beffroi, l'épicerie, "
         "l'estaminet, la poste, l'herboristerie, les maisons du Minot, de Quinquin, d'un habitant et du maraîcher, "
         "l'atelier, le refuge, le fumoir à anguilles, le chantier des bacôves, la chapelle, l'école, la boulangerie.",
         [plain("marsh_houses"), moving_parts(modules["marsh_house_moves"])]),
        ("interieurs", "Intérieurs", "Les sols et les murs des intérieurs du marais (lot 6) : point de Hongrie, damier, "
         "carreaux de ciment, planches de sapin, briques en épi, tomettes, et leurs paillassons ; lambris, papier peint, "
         "enduit ocre, faïence, brique blanchie, colombages, leurs faces de 2,5 cases et le dessus de chaque mur.",
         family("marsh_interior_room")),
        ("boutiques", "Boutiques", "Les meubles des boutiques et des métiers (lot 6) : épicerie, boulangerie, fumoir, "
         "herboristerie, poste ; atelier, chantier des bacôves, maraîcher.",
         family("marsh_interior_shops", "marsh_interior_trades")),
        ("logis", "Logis", "Les meubles des lieux publics et des maisons (lot 6) : mairie, école, chapelle, estaminet ; "
         "les escaliers, les chambres, les cuisines, le refuge.",
         family("marsh_interior_civic", "marsh_interior_homes", "marsh_tree_room")),
        ("constructions", "Constructions", "Les petites constructions du marais et les repères de ses lieux (lot 7, "
         "D32) : le moulin à vent sur pivot, le moulin de pompage et le moulin à eau, avec les images de leurs ailes et "
         "de leur roue qui tournent ; les cabanes du pêcheur, du passeur, du garde, du ramasseur de gadoue et la cabane "
         "abandonnée ; les abris de parcelle en brique et en planches ; l'observatoire, le vieux lavoir, le grand "
         "arbre de Bourrasque, la tonnelle de l'îlot fleuri, la héronnière et l'épave sous les nénuphars ; les vannes à "
         "volant des canaux.",
         family("marsh_mills", "marsh_cabins", "marsh_landmarks", "marsh_great_tree", "marsh_sluices")),
        ("objets", "Objets", "Les objets posés du foisonnement (lot 8, D33), là où quelqu'un s'en sert : le potager "
         "(cageots, panier, brouette, outils, châssis, meulon, andain), la pêche (nasses, filet, rames, bourriche, "
         "potrelles, appelants, pieu), la prairie et la berge (barrière, clôture, cigogne, pompe, fagots, bûches, "
         "curage, borne), la ville et les trouvailles des îlots secrets.",
         family("marsh_objects")),
        ("faune", "Faune", "Les bêtes qui bougent (lot 8, D33) : libellules, papillons, canards, poisson qui saute ; "
         "chaque image de leur mouvement. Celles que le héros dérange (lot 10, D37) : le colvert et la cane qui "
         "s'envolent, la grenouille verte assise, la gorge gonflée, en plein saut.",
         family("marsh_fauna")),
        ("habitants", "Habitants", "Les trente-quatre habitants du marais (lot 9, D35), de face, de profil, de dos : la famille de Quinquin et le Minot (D39, D62), le "
         "curé, le maître et ses trois élèves, le maire, l'épicière, le charron et son apprenti, le boulanger, le patron "
         "de l'estaminet, la postière, l'herboriste, le fumeur d'anguilles, les deux maraîchers, le faiseur de bacôves, "
         "la soigneuse, Pépère Marcel, le garde du marais et les quatre gardes des portes. Les quatre bateliers des "
         "bacôves (lot 10, D37) : Désiré le passeur, Zoé la maraîchère, Baptiste le pêcheur d'anguilles, Mémé Rosalie la "
         "vannière. Et les quatre bestioles du premier départ (D38, D62) : Chiconou, Marmouille, Vasouille, Ventalon.",
         [[[f"{figure}_{direction}_idle0" for direction in DIRECTIONS] for figure in people],
          [[f"{figure}_{direction}_idle0" for direction in DIRECTIONS] for figure in boatmen],
          [[f"chiconou_{direction}_idle0" for direction in DIRECTIONS], [f"chiconou_e_walk{frame}" for frame in range(8)],
           [f"chiconou_greet{frame}" for frame in range(8)],
           *[row for name in ("marmotte", "boule_de_vase", "cerf_volant") for row in (
               [f"{name}_{direction}_idle0" for direction in DIRECTIONS], [f"{name}_greet{frame}" for frame in range(8)])]]]),
        ("sac", "Sac", "Ce que Quinquin ramasse, pêche et porte (D39) : les récoltes, les appâts, les prises, les "
         "trouvailles, ses trois outils et la brique, la monnaie ; ce qui reste d'un décor cassé ou coupé, et ses éclats. "
         "Ses gestes, de profil : lancer, attendre, ferrer, viser, sortir la prise ; l'affût et le coup d'épuisette ; frapper, couper, "
         "fouiller, ramasser, brandir.",
         [plain("items"), [[f"bmc_{thing['id']}"] for thing in CATALOGUE], [[f"stash_{name}"] for name in ("barrel", "cracked", "broken", "heart", "float")], plain("remains"), plain("quest_objects"), plain("action_fx"),
          [[f"heros_act_e_{clip}{frame}" for clip in ("cast", "wait", "bite", "aim", "land", "miss", "net")
            for frame in range(ACTION_FRAMES[clip])]],
          [[f"heros_act_e_{clip}{frame}" for clip in ("sneak", "swing") for frame in range(ACTION_FRAMES[clip])]],
          [[f"heros_act_e_{clip}{frame}" for clip in ("hitnet", "hitrod", "cut") for frame in range(ACTION_FRAMES[clip])]],
          [[f"heros_act_e_{clip}{frame}" for clip in ("search", "pick", "show") for frame in range(ACTION_FRAMES[clip])]]]),
        ("lumieres", "Lumières", "Les lumières du lot 10 (D37) : l'image allumée de chaque bâtiment, posée sur lui la "
         "nuit — ses vitres à la couleur de la lampe ; autour, invisible ici, le code qui éclaire le mur et le sol "
         "devant les baies ; la chapelle reste sombre. Le point doux des lucioles et de la poussière, le rai de soleil "
         "du matin, le rai d'une fenêtre d'intérieur et la tache de sa croisée sur le plancher.",
         [plain("marsh_house_lights"), plain("marsh_light_effects")]),
        ("marche", "Marche", "La marche de chaque habitant du marais (lot 9, D35), de profil : ses huit images, au pas.",
         [[[f"{figure}_e_walk{frame}" for frame in range(walk_frames[figure])] for figure in people]]),
    ]


def variants(modules, module):
    """Les pièces d'un module, chaque plante avec ses variantes (marsh_iris_a, marsh_iris_b) dans un même groupe."""
    groups = {}
    for piece in modules[module]:
        family = piece.name[:-2] if piece.name[-2:] in ("_a", "_b", "_c") else piece.name
        groups.setdefault(family, []).append(piece.name)
    return list(groups.values())


def moving_parts(pieces):
    """Ce qui bouge sur les bâtiments (D33) : un groupe par mouvement, ses images dans l'ordre (<maison>_<nom><k>)."""
    groups = {}
    for piece in pieces:
        groups.setdefault(piece.name.rstrip("0123456789"), []).append(piece.name)
    return list(groups.values())


def opal_tabs(modules):
    """Les onglets : (id, étiquette, légende, sections). Une section commence une rangée ; c'est une liste de
    groupes, et un groupe (une liste de noms de pièces) ne se coupe jamais entre deux rangées."""
    every = [piece for found in modules.values() for piece in found]
    plain = lambda module, skip=(): [[piece.name] for piece in modules[module] if piece.name not in skip]
    terrain = terrain_of(modules)
    figures = list(dict.fromkeys(piece.figure[0] for name, found in modules.items() if not name.startswith("marsh_")
                                 for piece in found if piece.figure and piece.figure[0] != "heros_act"))   # ceux du marais ont leur onglet (D35), ses gestes aussi (D39)
    cliff_parts = ("opal_stairs", "cave_mouth")
    return [
        ("sols", "Sols", "Les sols du dehors : sable, chemin, herbe, et le pavé de la place. Chaque sol a ses carreaux "
         "pleins et ses carreaux de bord, qui se raccordent à leurs voisins.",
         [terrain("opal_sand"), terrain("opal_path"), terrain("opal_grass"), terrain("cobble_square")]),
        ("sols-zone-2", "Sols de la zone 2", "Ce que la zone 2 ajoute : pelouse rase et craie à nu des falaises, galets, sable mouillé, "
         "labour et chaume.", [terrain(name) for name in ("opal_turf", "opal_bare_chalk", "opal_shingle", "opal_wet_sand", "opal_plough", "opal_stubble")]),
        ("fond-de-mer", "Fond de la mer", "Ce que la Côte d'Opale garde sous l'eau claire : trois maisons englouties, des murets, une rue pavée, le varech et les rochers.",
         [plain("opal_sea")]),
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
          [[f"heros_s_walk{frame}" for frame in range(4)]], plain("creatures")]),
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
               if not piece.figure and not piece.name.startswith("wild_") and piece.name not in shown]   # les bestioles sont hors planche (D42)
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
