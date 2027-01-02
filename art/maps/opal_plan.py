"""Le plan de masse de la Côte d'Opale (zone 2), D130 : la seule source de la carte, écrite et retouchée à la main. Le générateur
(opal_generate.py) en tire la carte fine de 200 × 200 cases. Cahier : docs/conception/2027-01-02-zone-2-cote-opale.md. Coordonnées en cases :
x vers l'est, y vers le sud, (0, 0) au nord-ouest. La mer est au nord-ouest ; on arrive du marais par le sud et on repart par l'est."""

START = (117, 193)

# Les deux rivages, du nord au sud-ouest : tout ce qui est à l'est et au sud est à terre. PLATEAU : le bord des hauteurs ; SHORE : le bord de l'eau.
PLATEAU = [(114, 0), (96, 11), (80, 20), (66, 28), (60, 37), (66, 43), (84, 46), (102, 51), (113, 60), (114, 70), (108, 82), (101, 93), (92, 103), (80, 113),
           (66, 123), (50, 131), (34, 136), (23, 142), (19, 150), (17, 159), (12, 169), (5, 180), (0, 186)]
SHORE = [(102, 0), (86, 9), (70, 18), (54, 28), (49, 39), (51, 55), (60, 66), (74, 74), (81, 82), (77, 92), (69, 102), (57, 111), (43, 119), (27, 126),
         (12, 136), (5, 149), (4, 161), (3, 172), (0, 184)]
WEST_SEA = 3                          # le bord ouest de la carte reste de l'eau : le moteur plante des arbres au-delà d'une terre
SHALLOW = 17                          # la largeur de l'eau claire, en cases
SHORE_WATER = 6                       # dont celle où l'on voit le sable, contre le rivage
# La craie du Blanc-Nez : la hauteur de son flanc sud selon x, en cases. Ailleurs, un liseré de RIM cases
# (la vue ne montre que les parois tournées vers le bas).
CHALK_FACE = [(58, 9), (66, 14), (84, 16), (104, 12), (114, 4)]
RIM = 2
BLANC_NEZ_SOUTH = 84                  # au sud de ce rang, le plateau descend en dunes, sans falaise…
GRIS_NEZ_EAST = 48                    # … jusqu'au Gris-Nez, à l'ouest de cette colonne
DUNES = {"y": (78, 128), "reach": 12}          # les dunes : ces rangs, et cette distance au plateau
ROCKS = {"x": (0, 46), "y": (118, 172)}        # les rochers de marée, au pied du Gris-Nez

# Les parcelles : x0, y0, x1, y1, puis ce qui y pousse.
FIELDS = [(150, 26, 172, 44, "plough"), (160, 52, 180, 70, "stubble"), (146, 148, 170, 166, "stubble"), (160, 116, 182, 132, "plough"),
          (64, 156, 84, 170, "stubble")]
# Jusqu'où vont les sols peints autour des falaises et de l'eau, en cases : la craie à nu puis la pelouse rase sur le plateau, les galets au pied, le sable mouillé.
SOIL_REACH = {"bare_chalk": 3, "turf": 9, "shingle": 3, "wet_sand": 5}

# Les chemins de terre : leurs points de passage et leur largeur.
ROUTES = [
    {"name": "La route du marais", "width": 5, "points": [(116, 199), (120, 184), (130, 168), (129, 152), (128, 142)]},
    {"name": "La route de Gravelines", "width": 5, "points": [(142, 98), (158, 101), (172, 92), (186, 88), (199, 90)]},
    {"name": "La boucle du Blanc-Nez", "width": 3, "points": [(126, 90), (126, 76), (121, 60), (108, 42), (92, 37), (76, 35), (69, 32), (84, 26), (106, 17),
                                                             (128, 20), (142, 38), (144, 58), (138, 76), (138, 91)]},
    {"name": "Le cran", "width": 5, "points": [(121, 62), (114, 68), (104, 74), (92, 79)]},
    {"name": "Le chemin du phare", "width": 3, "points": [(128, 146), (112, 140), (94, 138), (78, 140), (60, 144), (44, 148), (33, 153)]},
    {"name": "Le sentier du sud", "width": 3, "points": [(33, 153), (22, 166), (26, 181), (44, 186), (70, 182), (96, 186), (120, 184)]},
    {"name": "Le sentier des dunes", "width": 3, "points": [(64, 143), (60, 132), (53, 122)]},
    {"name": "La boucle des champs, au nord", "width": 3, "points": [(144, 58), (154, 48), (177, 47), (185, 62), (184, 88)]},
    {"name": "La boucle des champs, au sud", "width": 3, "points": [(129, 154), (146, 142), (168, 140), (186, 128), (188, 106), (184, 89)]},
    {"name": "La descente de la place", "width": 5, "points": [(112, 99), (98, 93), (86, 90)]},
]
# Le village : sa place, sa grand-rue, et les onze bâtiments déjà dessinés (art/pieces/houses.py), le phare en plus. Emprises : x, y, largeur, hauteur.
SQUARE = [(113, 92), (128, 88), (142, 91), (144, 104), (132, 110), (116, 108), (110, 101)]
STREET = {"width": 5, "points": [(128, 106), (128, 120), (128, 132), (128, 144)]}
BUILDINGS = [
    ("house_mairie", 114, 81, 8, 5), ("house_refuge", 130, 84, 6, 5), ("house_epicerie", 147, 88, 6, 5), ("house_atelier", 147, 105, 7, 5),
    ("house_maison_rouge", 118, 114, 5, 4), ("house_maison_bleue", 118, 123, 5, 4), ("house_maison_jaune", 118, 132, 5, 4),
    ("house_maison_sud_est", 133, 114, 5, 5), ("house_maison_blanche_est", 133, 125, 5, 3), ("house_maisonnette", 133, 133, 4, 4),
    ("house_maison_gardien", 39, 153, 4, 4), ("lighthouse", 27, 147, 3, 3),
]
# Les portes ouvertes : la case du seuil, sous le dessin de la porte, et l'intérieur où elle mène (INTERIORS) ; on y arrive en ENTRY.
DOORS = [("Refuge", 133, 88, "refuge-bas")]
ENTRY = (4, 6)
# Les intérieurs. Tous ont la même pièce de 8 cases sur 6 ; `wall` et `floor` sont leurs sols (src/tilesets/interior.js), `rug` leurs tapis.
ROOM = ["##########", *["#........#"] * 6, "####.#####"]
INTERIORS = [
    {"id": "refuge-bas", "name": "Refuge", "wall": "plaster_wall", "floor": "terracotta_floor", "rug": [("oval_rug", 3, 4, 3, 2)],
     "on_wall": [("wall_window", 2, 0, 1, 1), ("wall_shelf", 6, 0, 2, 1)],
     "furniture": [("creature_basket", 1, 1, 1, 1), ("creature_basket", 2, 1, 1, 1), ("medicine_cabinet", 4, 1, 1, 1), ("water_tub", 6, 1, 2, 1),
                   ("hay_bale", 8, 1, 1, 1), ("hay_bale", 8, 2, 1, 1), ("creature_basket", 1, 3, 1, 1), ("potted_hydrangea", 8, 5, 1, 1)]},
]
FURNITURE = [
    ("stall_grocery", 118, 95, 2, 1), ("barrels", 120, 95, 1, 1), ("stall_fish", 135, 95, 2, 1), ("fish_crates", 137, 95, 1, 1),
    ("stall_baskets", 118, 103, 2, 1),
    ("hand_pump", 128, 98, 1, 1), ("bench", 134, 104, 2, 1), ("street_lamp", 114, 93, 1, 1), ("street_lamp", 140, 93, 1, 1), ("street_lamp", 124, 111, 1, 1),
    ("street_lamp", 124, 140, 1, 1), ("street_lamp", 132, 140, 1, 1),
    ("boat", 84, 84, 2, 1), ("boat_green", 82, 95, 2, 1), ("boat", 76, 101, 2, 1), ("boat_green", 71, 106, 2, 1),
    ("cave_mouth", 72, 57, 2, 2), ("cave_mouth", 92, 62, 2, 2),
]
# Les pontons (art/pieces/opal_pier.py) vont du nord au sud : leur colonne de départ, sur la plage, et leur longueur sur l'eau.
PIERS = [{"x": 66, "length": 22}, {"x": 50, "length": 18}]
# Le fond de la mer (art/pieces/opal_sea.py), vu à travers l'eau : le coin haut gauche de chaque dessin.
SEABED = [
    ("opal_sunken_street", 56, 99), ("opal_sunken_street", 59, 95), ("opal_sunken_maison_rouge", 52, 95), ("opal_sunken_maison_bleue", 60, 89),
    ("opal_sunken_maisonnette", 60, 100), ("opal_sunken_walls", 68, 88), ("opal_sunken_walls", 53, 103), ("opal_sunken_rocks_a", 68, 83),
    ("opal_sunken_rocks_b", 57, 93), ("opal_sunken_rocks_a", 45, 101), ("opal_sunken_rocks_b", 73, 86), ("opal_sunken_rocks_b", 46, 107),
    ("opal_kelp_a", 57, 104), ("opal_kelp_b", 67, 92), ("opal_kelp_a", 72, 90), ("opal_kelp_b", 46, 98), ("opal_kelp_a", 51, 101), ("opal_kelp_b", 69, 80),
    ("opal_kelp_a", 47, 104), ("opal_kelp_b", 42, 105),
]
# Le reste du fond se sème au hasard dans l'eau claire : un essai par maille de `step` cases, sa chance de réussir, et ce qui y vient ; ROCKS n'a que des rochers.
SEABED_SCATTER = {"step": 6, "chance": 0.6, "rocks": ["opal_sunken_rocks_a", "opal_sunken_rocks_b", "opal_sunken_rocks_c"],
                  "kelp": ["opal_kelp_a", "opal_kelp_b", "opal_kelp_c"]}
# Les lieux qui attendent leur dessin : un panneau dit ce qui viendra là. « Provisoire », comme la carte en blocs gris.
SIGNS = [
    (131, 89, "Refuge des bestioles."),
    (121, 188, "Vers le marais, au sud."), (132, 147, "Le village. La place du marché est au bout de la grand-rue."), (194, 86, "Vers Gravelines, à l'est."),
    (72, 31, "Le cap Blanc-Nez. Ici, l'obélisque."), (82, 66, "Le grand flanc de craie et ses deux grottes."), (117, 72, "Le cran : il descend à la plage."),
    (106, 101, "Ici, le grand escalier vers la plage."), (36, 145, "Le cap Gris-Nez et son phare."), (13, 139, "Les rochers et les flaques. Ici, les phoques."),
    (68, 105, "Sous l'eau, entre les deux pontons : les premières maisons du village."), (36, 124, "Ici, l'épave."), (153, 50, "Ici, une ferme et son moulin."),
    (158, 145, "Ici, une ferme."), (86, 176, "Ici, une ferme."),
]
