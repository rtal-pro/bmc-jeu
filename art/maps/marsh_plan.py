"""Le plan de masse du marais audomarois (zone 1), D19 : la seule source de la carte, écrite et retouchée à la main.
Le générateur (generate.py) en tire la carte fine de 200 × 200 cases. Cahier : docs/conception/2026-12-18-marais-
audomarois.md. Coordonnées en cases : x vers l'est, y vers le sud, (0, 0) au nord-ouest.

Transcrit une fois de l'esquisse du 18/12 que Rodolphe a jugée (« au niveau de la taille, c'est très bien ») ; on
retouche ICI, jamais dans la carte générée."""

# La grille grossière : 50 × 50 lettres, chacune pour un carré de 4 × 4 cases. Le générateur en arrondit les bords
# (jamais d'escalier de 4 cases). ~ eau libre, # eau profonde, r roselière, m prairie humide, g gadoue, b bois,
# f îlot fleuri, v ville (l'enceinte la recouvre). Les canaux, les chemins, les potagers et les ouvrages ne sont pas
# des lettres : ce sont les tracés et les objets plus bas, à la case près. Retouche du 18/12 : une clairière au sud
# du chemin de l'épave (rang 47), pour la cabane abandonnée. Retouche du 21/12 (lot 7, D32) : une clairière au bout
# du platelage du coin E (colonnes 4 et 5, rangs 4 et 5), pour l'observatoire de la roselière.
# Retouche du 30/12 (D87) : la rive ouest du grand lac (colonne 3, rangs 42 et 45) suit le chemin déplacé, sans mare à côté.
# Le bras d'eau au sud-ouest des douves (colonnes 14 et 15, rangs 32 et 33) est comblé : un chemin y passe (D88) ;
# la trouée d'eau entre les deux prés, au nord-ouest de là (colonne 10, rang 31), aussi (D89).
COARSE = [
    "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
    "brrrrbbbbbrrrrbbbbrrrrrrrrbbbbrbbbbbbbrbbbbbbrbbbb",
    "brrrrrrrrrrrrrrrrrrrrmmmmmmrrrrrrrrrrrrrrrrrbbbrbb",
    "brrrrrrrmmm~~~rmmmmmmmmmmmmmmmm~~~mmmm~~~~rbbbbbbb",
    "brrrmmrrrm~~~~~mmmmmmmmmbbmmmm~~~~mmm~~~~mmbbbbbbb",
    "brrrmmrrrr~~~~~mmmmmmmmmbbmmmmm~~~r~m~~~~mbbbbbbbb",
    "brrrrrrrrrr~~~~mmr~~mmmmmmmmmmm~~~~~~~~~rmbbbbbbbb",
    "brrrrrrrrrr~~~rmmmrrmmmmmmmmmmmr~~~~~r~~~mmbbbbbbb",
    "bbrrrrrrrr~r~~~~~~~~~~mmmmmmm~~~~~~~~~~~~~~bbbbbbb",
    "bbrrrrrrr~~~mm~~~~~~~~~~~rmmmr~~~~~~~~~~~~~~mmrrbb",
    "brr~~rm~~~~~~mr~~~~~~mrrrmrrm~~~~~~~~~~~~~~~~mmrbb",
    "brr~~rmm~~~~~~~~~~rrr~~rrmmmmmm~~~~~~~rmmr~~~mrrrb",
    "brrrrrr~~~~~~~~~~~rmr~rrm~mmmmm~r~r~~~mmmmmrrrrrbb",
    "brr~~~~r~~~~~~~~~~mmmmm~mrmm~mm~rr~~~~mmmmmmmmmrbb",
    "brrrm~~~~~~~~~~~~~mrm~~~rrrr~r~rmr~~~~mmmmmmmmmrbb",
    "brmmm~~r~~~~~m~~~~m~~~~~~~~~~~~~rr~~~~mmmrmmmmmrbb",
    "brmmm~~rr~mmmmm~~~mmr~m~~~~~~~~rmr~~~~mmmmmmmmmrrb",
    "brrmmm~r~~~mmmm~~~~~~~~~~~~~~~m~~rmm~~mmmmmmmmmrbb",
    "bbrmmmmmm~~mmmmr~~~~~~~~~~~~~~~~~~mmmrmmmmmmmr~rbb",
    "bbrr~mmmm~~mmmmr~~vvvvvvvvvvvvvv~~~mm~~mmmmmmr~rrb",
    "bbrrrmmmm~~mmmr~~vvvvvvvvvvvvvvvv~~mmmrmmmmmm~~rrb",
    "bbrr~~~m~rr~r~~~~vvvvvvvvvvvvvvvv~~mmm~~mmmmmmmrrb",
    "bbr~~~~r~~rr~~~~vvvvvvvvvvvvvvvvvv~mmr~~rmrmmmmrrb",
    "bbr~~~~~~~~~~~~~vvvvvvvvvvvvvvvvvv~mmmrr~~~mmmmrrb",
    "bbrrr~~mmr~~~~~~vvvvvvvvvvvvvvvvvv~mmmmr~~mmmmmrrb",
    "bbrrmmmmmmmmmrr~vvvvvvvvvvvvvvvvvv~mmmmr~mmmmm~rbb",
    "brrmmmmmmrmmrr~~vvvvvvvvvvvvvvvvvv~mmmmrmmmmmmrrbb",
    "brrmmmmm~~~mmmr~vvvvvvvvvvvvvvvvvv~mmmm~mmmmmmrrbb",
    "bbrr~~~~~~~rmmm~~vvvvvvvvvvvvvvvv~~~~~~~mmmmmmmrbb",
    "bbrr~~~~~~~rmmm~~vvvvvvvvvvvvvvvv~~~~~~~mmmmmmmrbb",
    "bbr~~~~~~~~~mmmm~~vvvvvvvvvvvvvv~~~~~~~~mmmmmmmrbb",
    "bbr~~~~mmrmrmmmr~~~~~~~~~~~~~~~~~~~r~~~~r~~mmr~rbb",
    "bbr~rrmmmmm~~rmmm~~~~~~~~~~~~~~~~~~mm~rmr~~~~~~rrb",
    "bbr~rr~~~~~~~~mmm~~~~~~~~~~~~~~m~~rmggggg~~~~~~rrb",
    "bbrrr~~~~~~~~~~~~~m~~~r~~~~~~~~mr~~g~~~~gg~~mmmrrb",
    "bbr~~~~~~~~~~~~~~~~~~~r~~r~~~~rmmrgg~~~~~g~rrmmrbb",
    "bbr~~~~~~~~~~~~~~~~~~mr~rm~~~~mmmmgg~~~~ggrrmmmrbb",
    "bbr~~~~~######~~~~~~~m~~~~~~~~~mmmmgggggg~~mmmmrbb",
    "bbr~~~~#########~~~~~~~~~~~~~~~mmmmmm~g~~rrmmmrrbb",
    "bbr~~~~##########~~~~~~~~~~~r~~~m~mmmr~~~rmmmmmrbb",
    "brr~~~###########~~~~m~~~~~~~~mr~~~~~m~~mmmmrrmrbb",
    "brr~~~~##########~~~mm~~~~rmrr~~~~~~~~~rmmmmmmmrbb",
    "brr~~~~##########~~~mm~r~~rrmm~~~fff~~~~mmmmmr~rbb",
    "brr~~~~~########~~~rrmmmmm~~mm~~~fff~~~~~rr~~~~rbb",
    "bbr~~~~~~~##~~~~~~~r~~mmmr~r~r~~~~f~~~~~r~~~~~rrbb",
    "bbrrr~~~m~~~~m~~~~r~~~mmr~~~~~~~~~~~~~~~m~~~~rrrbb",
    "bbrrr~~~mmmmrrrr~~~~~~~rm~~~~~~~rr~~~~~~m~~~mmrrbb",
    "bbrrrrrrmmmmrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrb",
    "bbbbbbrrbbbbbbbrrrrrrbbbrrrrrrrbbbbbrrrbbbbbbbbbbb",
    "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
]

# Les canaux (watergangs) : un tracé par canal, ses points de passage le long de son axe, sa largeur en cases et le
# sens de son courant (cases par seconde). Un canal croisé par un chemin reçoit un pont.
CANALS = [
    {"name": "Le grand canal", "axis": "we", "width": 5, "flow": (0.5, 0.0),
     "points": [(0, 70.0), (18, 71.1), (36, 71.5), (54, 71.1), (72, 70.0), (90, 69.0), (108, 68.5), (126, 68.9),
                (144, 70.0), (162, 71.0), (181, 71.5), (199, 71.0)]},
    {"name": "Le canal de l'est", "axis": "ns", "width": 5, "flow": (0.0, 0.5),
     "points": [(172.5, 7), (173.5, 30), (173.0, 45), (172.0, 60), (170.9, 75), (170.5, 90), (171.0, 105),
                (172.0, 120), (173.1, 135), (173.5, 149), (173.0, 165), (171.9, 180), (170.7, 199)]},
]

# Les vannes (lot 3) : une par canal, une petite chute qui bouillonne (cahier, « L'écoulement ») ; la case est le
# milieu du canal. Leur dessin vient au lot 7 (les ouvrages de l'eau).
WEIRS = [(60, 71), (173, 130)]
# Leur dessin (lot 7, D32) : une vanne à volant en travers du canal, selon le sens du canal ; elle couvre l'eau et une
# case de berge de chaque côté. Les pièces (art/pieces/marsh_sluices.py) en tirent leur portée.
SLUICE_PIECES = {"ns": "marsh_sluice_ns", "we": "marsh_sluice_we"}
# L'épave sous les nénuphars (coin G, lot 7, D32) : un décor posé sur l'eau libre la plus proche du coin.
WRECK = "marsh_wreck"

SLUICE_SPAN = max(canal["width"] for canal in CANALS) + 2

# Les potagers sur îlots (centre) : leur terre, l'allée, le fossé de 2 cases et la berge (D24). Celui de l'est est à
# (150, 96) et non (148, 96) : le pont de la porte de l'est y débarque sur deux cases de chemin, pas sur une seule entre
# les douves et le fossé (relecture du lot 4 bis, test_gate_bridges_land_on_path).
GARDENS = [(32, 50), (144, 50), (28, 112), (150, 96), (78, 152), (110, 150)]

# Les chemins : (nom, largeur, genre, points de passage). Un chemin de terre ondule entre ses points ; c'est une digue
# sur l'eau, et il passe les canaux sur des ponts droits. Un platelage (PONTON) va droit, à angles vifs, en planches sur
# l'eau et les roseaux. Tous font au moins 2 cases ; un platelage, 2 (D23).
TERRE, PONTON = "terre", "ponton"
ROUTES = [
    ("Les passerelles du grand arbre", 2, PONTON, [(104, 78), (104, 56), (100, 56), (100, 30)]),
    ("Le chemin de l'étang", 3, TERRE, [(100, 120), (100, 137), (84, 137), (68, 137), (56, 138)]),
    ("Le grand ponton de Flotte", 2, PONTON, [(56, 138), (52, 146), (52, 154), (44, 156)]),
    ("La fourche du sud-est", 3, TERRE, [(100, 137), (116, 137), (130, 138)]),
    ("Le chemin de la Gadoue", 2, TERRE, [(130, 138), (138, 130), (146, 130), (152, 128)]),
    ("Le chemin de Verdure", 2, TERRE, [(130, 138), (126, 146), (130, 152), (128, 158)]),
    ("La passerelle de Verdure", 2, PONTON, [(128, 158), (132, 164), (138, 170)]),
    ("La route de la côte", 3, TERRE, [(72, 96), (58, 100), (44, 94), (30, 98), (14, 94), (2, 96)]),
    ("Le chemin du nord-ouest", 2, TERRE, [(30, 98), (36, 84), (30, 70), (38, 56), (30, 42), (34, 30)]),
    ("Le platelage de l'observatoire", 2, PONTON, [(34, 30), (28, 26), (22, 22)]),
    ("Le chemin du nord", 2, TERRE, [(34, 30), (50, 34), (66, 28), (82, 32), (98, 28)]),
    ("Le chemin de la héronnière", 2, TERRE, [(102, 28), (118, 32), (134, 26), (150, 32), (164, 28), (178, 24)]),
    ("Le chemin de l'est", 3, TERRE, [(150, 32), (158, 46), (150, 60), (156, 74), (150, 88), (140, 100), (128, 100)]),
    ("La bordure est", 2, TERRE, [(156, 76), (162, 77), (168, 80), (182, 88), (186, 104), (180, 120), (186, 138), (182, 156),
                                  (186, 172), (184, 184)]),
    ("La traverse du nord-est", 2, TERRE, [(182, 88), (182, 80), (180, 71), (180, 62), (182, 50), (178, 42), (177, 34),
                                           (177, 25)]),            # D90
    ("De la Gadoue vers l'est", 2, TERRE, [(152, 128), (164, 138), (174, 146), (182, 156)]),
    ("Le sud-est", 2, TERRE, [(138, 170), (150, 178), (166, 176), (184, 184)]),
    ("Le chemin du sud", 2, TERRE, [(128, 158), (112, 166), (100, 176), (84, 182), (66, 184), (48, 186), (30, 182),
                                    (16, 186)]),
    ("Le tour de l'étang", 2, TERRE, [(30, 98), (24, 114), (28, 124), (22, 134), (13, 142), (12, 158), (13, 174),
                                     (16, 186)]),                    # contre la rive ouest : un seul grand lac (D87)
    ("La traverse des douves", 2, TERRE, [(52, 98), (50, 108), (56, 118), (59, 128), (60, 137)]),      # D88
    ("Le retour du sud", 2, TERRE, [(100, 176), (102, 160), (96, 146), (100, 137)]),
    ("Le marais du nord", 2, TERRE, [(38, 56), (54, 60), (70, 54), (86, 60), (96, 62), (102, 62)]),
    ("Les prés du nord-est", 2, TERRE, [(103, 48), (111, 49), (126, 56), (140, 50), (150, 50), (157, 50)]),
    # Les chemins des potagers s'arrêtent sur le bord des planches : l'îlot garde sa place pour l'abri.
    ("Au potager de l'ouest", 2, TERRE, [(44, 94), (40, 108), (31, 112)]),
    ("Au potager de l'est", 2, TERRE, [(150, 93), (150, 88)]),
    ("Au potager du sud-ouest", 2, TERRE, [(78, 149), (78, 137)]),
    ("Au potager du sud", 2, TERRE, [(106, 148), (100, 146)]),
    ("Au potager du nord-ouest", 2, TERRE, [(35, 52), (38, 56)]),
    ("Au potager du nord-est", 2, TERRE, [(142, 50), (140, 50)]),
]

# L'enceinte en redans : trois rectangles emboîtés (x0, y0, x1, y1, bornes comprises). Les murs font 2 cases ; une
# tour ronde à chaque angle saillant, plus grosse aux quatre angles extrêmes ; une porte là où un chemin traverse.
WALL_RECTS = [(73, 76, 126, 125), (69, 80, 131, 121), (65, 87, 134, 113)]
MOAT = (99.5, 101, 40, 32)                        # les fossés : la boîte arrondie (centre, demi-axes) autour des murs
SQUARE = (88, 92, 24, 16)                         # la place : x, y, largeur, hauteur
FOUNTAIN = (100, 100, 4)                          # le bassin : centre et rayon

# Les 16 bâtiments du lot 6 (D31) : identifiant (leur pièce est marsh_house_<id>, leurs intérieurs <id>-bas et
# <id>-haut), nom, emprise (x, y, largeur, profondeur) et colonne de la porte dans l'emprise. La porte est au sud :
# chaque rang de façades donne sur sa rue. Les règles de la pose (docs/conception/2026-12-21-marais-lot6-batiments.md) :
# rien à 3 cases du pied des remparts (l'anneau du tour de ville), et 4 rangs au moins entre une façade et le pied
# du bâtiment suivant au sud, dont le toit monte de 3 cases au-dessus de son emprise : ni une façade ni le seuil
# d'une porte ne passent derrière un toit.
BUILDINGS = [
    # Le rang du nord, sur la rue du Nord et la place.
    ("minot", "Maison du Minot", 74, 88, 6, 4, 3),
    ("epicerie", "Épicerie", 81, 85, 7, 7, 5),
    ("mairie", "Mairie", 89, 84, 11, 8, 5),
    ("estaminet", "Le Poney Fringant", 107, 85, 8, 7, 2),   # l'estaminet, son nom choisi par Rodolphe (21/12)
    ("poste", "Bureau de poste", 116, 86, 6, 6, 4),
    ("herboristerie", "Herboristerie", 122, 88, 5, 4, 3),
    # À l'ouest de la place, sur la rue du Sud.
    # Quinquin s'arrête au rang 107 : le rang 108, devant elle, reste pavé contre l'angle du rempart en redan (70, 109),
    # sinon le tour de ville au pied des murs passait par son coin (D31).
    ("quinquin", "Maison de Quinquin", 70, 103, 8, 5, 4),
    ("atelier", "Atelier", 79, 102, 9, 7, 4),
    # À l'est de la place : sur la rue de la porte des Potagers, puis sur la rue du Sud.
    ("habitant", "Maison d'habitant", 112, 96, 7, 4, 3),
    ("refuge", "Refuge", 120, 96, 7, 4, 3),
    ("fumoir", "Fumoir à anguilles", 113, 105, 7, 4, 2),
    ("maraicher", "Maison du maraîcher", 121, 105, 7, 4, 3),
    # Le rang du sud, sur la rue des Remparts : peu profond, pour que son toit laisse voir la rue du Sud ; une colonne
    # libre de chaque côté des tours de la porte du Marais (x 95 à 99 et 104 à 108, rangs 114 à 120), pour que le tour
    # de ville au pied des murs ne soit pas coupé (D31).
    ("chantier", "Chantier des bacôves", 78, 114, 9, 4, 4),
    ("chapelle", "Chapelle", 87, 113, 7, 5, 3),
    ("ecole", "École", 110, 114, 6, 4, 2),
    ("boulangerie", "Boulangerie", 116, 114, 5, 4, 3),
]
# Les rues de la ville (D31) : x, y, largeur, hauteur. Le reste du pavé de l'enceinte, hors la place, le pied des
# remparts, les ruelles et le seuil des portes, devient jardin (art/maps/town.py).
STREETS = [
    (74, 92, 53, 2),       # la rue du Nord, devant le rang du nord
    (101, 78, 6, 14),      # la rue de la porte d'Eau, de la porte du nord à la place
    (65, 97, 23, 4),       # la rue de la porte de l'Ouest, jusqu'à la place
    (112, 100, 25, 4),     # la rue de la porte des Potagers, à l'est
    (99, 108, 6, 18),      # la rue de la porte du Marais, de la place à la porte du sud
    (70, 109, 57, 4),      # la rue du Sud, devant le rang du milieu
    (78, 118, 44, 3),      # la rue des Remparts, devant le rang du sud, au pied du mur
]
# Le jeu commence devant cette maison (cahier : « devant la maison de Quinquin »).
START_BUILDING = "Maison de Quinquin"

# Les lieux : lettre, centre, nom, genre (mission, coin, sortie). Les trois lieux des missions, les quatre coins et la
# sortie vers la côte ; la mini-carte les montre en repères.
PLACES = [
    ("A", 46, 148, "Ponton de pêche de Flotte", "mission"),
    ("B", 152, 142, "Mare de Gadoue", "mission"),
    ("C", 138, 172, "Îlot fleuri de Verdure", "mission"),
    ("D", 100, 32, "Grand arbre de Bourrasque", "mission"),
    ("E", 22, 22, "Roselière et observatoire", "coin"),
    ("F", 182, 22, "Héronnière des saules", "coin"),
    ("G", 14, 188, "Épave sous les nénuphars", "coin"),
    ("H", 184, 184, "Vieux lavoir et sa source", "coin"),
    ("I", 4, 96, "Route de la côte", "sortie"),
]

# Les petites constructions rustiques et les repères des lieux : genre, pièce, point voulu, nom (lot 7, D32). Chacune
# se pose au plus près, hors des chemins et du pourtour d'un lieu (un moulin, une cabane ou un repère sur la prairie ou
# la gadoue, un abri dans un coin de son potager, brique et planches d'un potager à l'autre). Points retouchés le
# 21/12 : la cabane de Flotte près de son ponton (A), celle du ramasseur près de la mare de Gadoue (B).
CONSTRUCTIONS = [
    ("moulin", "marsh_mill_post", 58, 44, "Moulin à vent sur pivot"),
    ("moulin", "marsh_mill_water", 38, 76, "Moulin à eau du canal ouest"),
    ("moulin", "marsh_mill_pump", 164, 112, "Moulin de pompage du canal est"),
    ("cabane", "marsh_cabin_fisher", 52, 142, "Cabane du pêcheur de Flotte"),
    ("cabane", "marsh_cabin_ferry", 116, 62, "Cabane du passeur de bacôves"),
    ("cabane", "marsh_cabin_keeper", 166, 40, "Cabane du garde"),
    ("cabane", "marsh_cabin_ruin", 40, 182, "Cabane abandonnée"),
    ("cabane", "marsh_cabin_mud", 158, 146, "Cabane du ramasseur de gadoue"),
    ("repere", "marsh_great_tree", 100, 30, "Grand arbre de Bourrasque"),
    ("repere", "marsh_observatory", 24, 24, "Observatoire de la roselière"),
    ("repere", "marsh_washhouse", 182, 184, "Vieux lavoir"),
    ("repere", "marsh_flower_arbor", 140, 168, "Tonnelle de l'îlot fleuri"),
    ("repere", "marsh_heronry", 180, 24, "Héronnière des saules"),
] + [("abri", ("marsh_shelter_brick", "marsh_shelter_planks")[index % 2], garden_x, garden_y, "Abri du potager")
     for index, (garden_x, garden_y) in enumerate(GARDENS)]
# Les vraies pièces des constructions (lot 7, D32) et leur emprise au sol (largeur, profondeur), seule source : les
# pièces (art/pieces/marsh_mills*.py, marsh_cabins*.py, marsh_landmarks*.py) en tirent leur taille.
CONSTRUCTION_PIECES = {
    "marsh_mill_post": (4, 3), "marsh_mill_pump": (4, 4), "marsh_mill_water": (6, 4),
    "marsh_cabin_fisher": (4, 3), "marsh_cabin_ferry": (4, 3), "marsh_cabin_keeper": (4, 3), "marsh_cabin_ruin": (4, 3),
    "marsh_cabin_mud": (4, 3), "marsh_shelter_brick": (3, 3), "marsh_shelter_planks": (3, 3),
    "marsh_observatory": (4, 3), "marsh_washhouse": (5, 3), "marsh_great_tree": (5, 2),
    "marsh_flower_arbor": (3, 2), "marsh_heronry": (4, 2),
}

# Les constructions où l'on entre (D58) : l'intérieur (marsh_interior_plans.py) et la colonne de la porte dans l'emprise.
CONSTRUCTION_ROOMS = {"marsh_great_tree": ("grand_arbre", 2)}

# Les pontons de pêche : près de chaque point voulu, un ponton droit de 6 à 9 cases s'avance sur l'eau libre.
JETTY_TARGETS = [(26, 160), (62, 182), (36, 138), (124, 178), (70, 36), (132, 36), (178, 126), (150, 70), (40, 86),
                 (160, 186)]
