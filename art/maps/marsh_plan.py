"""Le plan de masse du marais audomarois (zone 1), D19 : la seule source de la carte, écrite et retouchée à la main.
Le générateur (generate.py) en tire la carte fine de 200 × 200 cases. Cahier : docs/conception/2026-12-18-marais-
audomarois.md. Coordonnées en cases : x vers l'est, y vers le sud, (0, 0) au nord-ouest.

Transcrit une fois de l'esquisse du 18/12 que Rodolphe a jugée (« au niveau de la taille, c'est très bien ») ; on
retouche ICI, jamais dans la carte générée."""

# La grille grossière : 50 × 50 lettres, chacune pour un carré de 4 × 4 cases. Le générateur en arrondit les bords
# (jamais d'escalier de 4 cases). ~ eau libre, # eau profonde, r roselière, m prairie humide, g gadoue, b bois,
# f îlot fleuri, v ville (l'enceinte la recouvre). Les canaux, les chemins, les potagers et les ouvrages ne sont pas
# des lettres : ce sont les tracés et les objets plus bas, à la case près. Retouche du 18/12 : une clairière au sud
# du chemin de l'épave (rang 47), pour la cabane abandonnée.
COARSE = [
    "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
    "brrrrbbbbbrrrrbbbbrrrrrrrrbbbbrbbbbbbbrbbbbbbrbbbb",
    "brrrrrrrrrrrrrrrrrrrrmmmmmmrrrrrrrrrrrrrrrrrbbbrbb",
    "brrrrrrrmmm~~~rmmmmmmmmmmmmmmmm~~~mmmm~~~~rbbbbbbb",
    "brrrrrrrrm~~~~~mmmmmmmmmbbmmmm~~~~mmm~~~~mmbbbbbbb",
    "brrrrrrrrr~~~~~mmmmmmmmmbbmmmmm~~~r~m~~~~mbbbbbbbb",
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
    "bbr~~~~mmr~rmmmr~~~~~~~~~~~~~~~~~~~r~~~~r~~mmr~rbb",
    "bbr~rrmmmmm~~r~~m~~~~~~~~~~~~~~~~~~mm~rmr~~~~~~rrb",
    "bbr~rr~~~~~~~~~~m~~~~~~~~~~~~~~m~~rmggggg~~~~~~rrb",
    "bbrrr~~~~~~~~~~~~~m~~~r~~~~~~~~mr~~g~~~~gg~~mmmrrb",
    "bbr~~~~~~~~~~~~~~~~~~~r~~r~~~~rmmrgg~~~~~g~rrmmrbb",
    "bbr~~~~~~~~~~~~~~~~~~mr~rm~~~~mmmmgg~~~~ggrrmmmrbb",
    "bbr~~~~~######~~~~~~~m~~~~~~~~~mmmmgggggg~~mmmmrbb",
    "bbr~~~~#########~~~~~~~~~~~~~~~mmmmmm~g~~rrmmmrrbb",
    "bbr~~~~##########~~~~~~~~~~~r~~~m~mmmr~~~rmmmmmrbb",
    "brr~~~###########~~~~m~~~~~~~~mr~~~~~m~~mmmmrrmrbb",
    "brr~~~~##########~~~mm~~~~rmrr~~~~~~~~~rmmmmmmmrbb",
    "brrm~~~##########~~~mm~r~~rrmm~~~fff~~~~mmmmmr~rbb",
    "brr~~~~~########~~~rrmmmmm~~mm~~~fff~~~~~rr~~~~rbb",
    "bbr~~~~~~~##~~~~~~~r~~mmmr~r~r~~~~f~~~~~r~~~~~rrbb",
    "bbr~r~~~m~~~~m~~~~r~~~mmr~~~~~~~~~~~~~~~m~~~~rrrbb",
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
    ("La bordure est", 2, TERRE, [(156, 74), (168, 80), (182, 88), (186, 104), (180, 120), (186, 138), (182, 156),
                                  (186, 172), (184, 184)]),
    ("De la Gadoue vers l'est", 2, TERRE, [(152, 128), (164, 138), (174, 146), (182, 156)]),
    ("Le sud-est", 2, TERRE, [(138, 170), (150, 178), (166, 176), (184, 184)]),
    ("Le chemin du sud", 2, TERRE, [(128, 158), (112, 166), (100, 176), (84, 182), (66, 184), (48, 186), (30, 182),
                                    (16, 186)]),
    ("Le tour de l'étang", 2, TERRE, [(30, 98), (24, 114), (30, 130), (22, 148), (26, 166), (16, 186)]),
    ("Le retour du sud", 2, TERRE, [(100, 176), (102, 160), (96, 146), (100, 137)]),
    ("Le marais du nord", 2, TERRE, [(38, 56), (54, 60), (70, 54), (86, 60), (96, 62)]),
    ("Les prés du nord-est", 2, TERRE, [(110, 48), (126, 56), (140, 50), (150, 60)]),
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

# Les 8 bâtiments : nom, emprise (x, y, l, h), et la maison de la côte qui le figure en attendant sa peinture (lot 6).
BUILDINGS = [
    ("Mairie", 95, 82, 10, 8, "house_mairie"),
    ("Épicerie", 84, 84, 8, 7, "house_epicerie"),
    ("Estaminet", 109, 84, 8, 7, "house_maison_rouge"),
    ("Maison de Quinquin", 75, 95, 9, 7, "house_maison_jaune"),
    ("Atelier", 76, 104, 9, 7, "house_atelier"),
    ("Refuge", 116, 93, 9, 8, "house_refuge"),
    ("Maison du Minot", 116, 108, 8, 6, "house_maison_bleue"),
    ("Maison d'habitant", 85, 112, 7, 6, "house_maisonnette"),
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

# Les petites constructions rustiques : genre, point voulu, nom. Chacune se pose au plus près, hors des chemins (un
# moulin ou une cabane sur la prairie ou la gadoue, un abri sur les planches de son potager) ; des maisons de la côte
# les figurent (lot 7 pour les vraies ; le phare figurait les moulins, Rodolphe : « pourquoi il y a un phare au plein
# milieu du marais ? », avis du lot 4, 14). Points retouchés le 18/12 : la cabane de Flotte attend ses
# pilotis au bout du ponton (lot 7), en attendant elle est au départ du chemin de l'étang.
CONSTRUCTIONS = [
    ("moulin", 58, 44, "Moulin à vent sur pivot"),
    ("moulin", 38, 76, "Moulin à eau du canal ouest"),
    ("moulin", 164, 112, "Moulin de pompage du canal est"),
    ("cabane", 62, 132, "Cabane du pêcheur de Flotte"),
    ("cabane", 116, 62, "Cabane du passeur de bacôves"),
    ("cabane", 166, 40, "Cabane du garde"),
    ("cabane", 40, 182, "Cabane abandonnée"),
    ("cabane", 160, 152, "Cabane du ramasseur de gadoue"),
] + [("abri", garden_x, garden_y, "Abri du potager") for garden_x, garden_y in GARDENS]
STAND_INS = {"moulin": "house_maisonnette", "cabane": "house_maison_gardien", "abri": "house_maisonnette"}

# Les pontons de pêche : près de chaque point voulu, un ponton droit de 6 à 9 cases s'avance sur l'eau libre.
JETTY_TARGETS = [(26, 160), (62, 182), (36, 138), (124, 178), (70, 36), (132, 36), (178, 126), (150, 70), (40, 86),
                 (160, 186)]
