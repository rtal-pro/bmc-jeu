"""Les intérieurs des seize bâtiments du marais (lot 6, D31) : deux niveaux chacun, le rez-de-chaussée (« bas ») et
l'étage (« haut »), écrits à la main. marsh_interiors.py en fait les cartes du jeu et les vérifie.

Chaque bâtiment : la taille de ses pièces (largeur, profondeur, murs compris), la colonne de sa porte sur le mur du
sud, celle de son escalier (2 × 2 cases, contre le mur du fond, à la même place aux deux niveaux) ; puis, par niveau,
son sol, son mur, ses meubles (nom de pièce, x, y) et ses tapis. Un meuble posé sur la rangée 0 est accroché au mur
du fond (mural). Les noms et les tailles des meubles : docs/conception/2026-12-21-marais-lot6-batiments.md.
"""

INTERIORS = {
    "mairie": {
        "size": (14, 11), "door": 7, "stair": 11,
        # L'accueil et les bureaux : le portrait du maire entre deux drapeaux, le registre au guichet, des dossiers.
        "bas": {"floor": "herringbone_floor", "wall": "panelled_wall", "rugs": [("runner_rug", 7, 6)],
                "items": [("notice_board", 3, 0), ("mayor_portrait", 6, 0), ("wall_window", 9, 0),
                          ("filing_cabinet", 1, 1), ("filing_cabinet", 2, 1), ("flag_stand", 5, 1),
                          ("flag_stand", 7, 1), ("archive_shelves", 8, 1), ("reception_desk", 5, 4),
                          ("office_desk", 1, 4), ("office_desk", 1, 7), ("filing_cabinet", 3, 7),
                          ("coat_rack", 12, 4), ("waiting_bench", 10, 6), ("waiting_bench", 10, 8),
                          ("potted_hydrangea", 12, 8), ("potted_hydrangea", 4, 1), ("stool", 2, 5), ("stool", 6, 3),
                          ("filing_cabinet", 3, 4), ("archive_shelves", 3, 9), ("wall_chart", 10, 0),
                          ("globe", 10, 1)]},
        # La salle du conseil et les archives : la grande table au tapis vert, les rayonnages de registres.
        "haut": {"floor": "oak_floor", "wall": "wallpaper_wall", "rugs": [],
                 "items": [("wall_window", 3, 0), ("wall_painting", 5, 0), ("wall_painting", 6, 0),
                           ("wall_window", 8, 0), ("archive_shelves", 1, 1), ("flag_stand", 4, 1),
                           ("flag_stand", 7, 1), ("library_shelves", 8, 1), ("council_table", 4, 4),
                           ("archive_shelves", 1, 7), ("archive_shelves", 3, 7), ("office_desk", 9, 7),
                           ("filing_cabinet", 12, 7), ("filing_cabinet", 12, 8), ("globe", 12, 4),
                           ("filing_cabinet", 3, 1), ("potted_hydrangea", 5, 1), ("waiting_bench", 1, 4),
                           ("stool", 9, 8), ("archive_shelves", 5, 7), ("archive_shelves", 1, 9),
                           ("logbook_desk", 5, 9), ("potted_hydrangea", 12, 9)]},
    },
    "epicerie": {
        "size": (10, 10), "door": 5, "stair": 7,
        # La boutique : le long comptoir, les fruits, les légumes, les fromages, les jambons pendus.
        "bas": {"floor": "checker_floor", "wall": "tiled_wall", "rugs": [("runner_rug", 5, 6)],
                "items": [("hams_hanging", 3, 0), ("cheese_shelf", 1, 1), ("potato_sacks", 3, 1),
                          ("grain_sacks", 4, 1), ("shop_shelves_b", 5, 1), ("grocer_counter", 2, 4),
                          ("crate_stack", 8, 4), ("fruit_stand", 1, 6), ("vegetable_crates", 7, 6),
                          ("grain_sacks", 1, 8), ("potted_hydrangea", 8, 8), ("potato_sacks", 1, 4), ("stool", 6, 4),
                          ("fruit_stand", 3, 6), ("vegetable_crates", 2, 8)]},
        # La réserve : sacs, cageots, la provision de fromages et de jambons, le pupitre des comptes.
        "haut": {"floor": "pine_plank_floor", "wall": "timber_wall", "rugs": [],
                 "items": [("hams_hanging", 1, 0), ("onion_braids", 4, 0), ("potato_sacks", 1, 1),
                           ("grain_sacks", 2, 1), ("crate_stack", 3, 1), ("crate_stack", 4, 1),
                           ("flour_sacks", 5, 1), ("cheese_shelf", 2, 4), ("shop_shelves_a", 5, 4),
                           ("vegetable_crates", 1, 7), ("fruit_stand", 3, 7), ("logbook_desk", 6, 7),
                           ("grain_sacks", 8, 7), ("wall_window", 5, 0), ("crate_stack", 6, 1),
                           ("potato_sacks", 1, 5), ("grain_sacks", 8, 4), ("crate_stack", 1, 8)]},
    },
    "estaminet": {
        "size": (11, 10), "door": 3, "stair": 8,
        # Le café flamand : le comptoir aux pompes de laiton, les tonneaux, le poêle, le jeu de fléchettes, les tables.
        "bas": {"floor": "cement_tile_floor", "wall": "ochre_wall", "rugs": [],
                "items": [("bottle_shelf", 1, 0), ("wall_window", 4, 0), ("dart_board", 5, 0),
                          ("beer_barrels", 1, 1), ("estaminet_stove", 6, 1), ("bar_counter", 1, 3),
                          ("pub_table", 5, 5), ("stool", 4, 5), ("stool", 7, 5), ("pub_table", 1, 6),
                          ("pub_table", 6, 7), ("stool", 8, 7), ("potted_hydrangea", 9, 8), ("beer_barrels", 3, 1),
                          ("stool", 2, 4), ("stool", 4, 4), ("stool", 5, 7), ("wall_painting", 7, 0),
                          ("coat_rack", 9, 4)]},
        # Les chambres de l'étage : le grand lit, les lits des voyageurs, l'armoire, le fauteuil.
        "haut": {"floor": "oak_floor", "wall": "wallpaper_wall", "rugs": [("oval_rug", 5, 4)],
                 "items": [("wall_window", 6, 0), ("double_bed", 1, 1), ("washstand", 3, 1), ("wardrobe", 4, 1),
                           ("linen_chest", 6, 1), ("quilt_bed", 1, 5), ("quilt_bed", 3, 5), ("rocking_chair", 9, 6),
                           ("washstand", 1, 8), ("clothes_horse", 9, 8), ("linen_chest", 2, 8), ("stool", 2, 5),
                           ("wardrobe", 6, 8), ("stool", 8, 6)]},
    },
    "poste": {
        "size": (9, 9), "door": 4, "stair": 6,
        # Le bureau : le guichet à grille, les casiers, les sacs, l'affiche.
        "bas": {"floor": "hex_tomette_floor", "wall": "panelled_wall", "rugs": [("runner_rug", 4, 5)],
                "items": [("post_poster", 3, 0), ("wall_window", 5, 0), ("pigeonholes", 1, 1), ("parcel_pile", 3, 1),
                          ("mail_sacks", 4, 1), ("post_counter", 1, 4), ("waiting_bench", 5, 5),
                          ("mail_sacks", 1, 7), ("parcel_pile", 2, 7), ("potted_hydrangea", 7, 7), ("stool", 2, 3),
                          ("parcel_pile", 5, 1), ("mail_sacks", 7, 4), ("filing_cabinet", 7, 5),
                          ("parcel_pile", 3, 7)]},
        # Le tri des colis : casiers, table de tri, piles de colis et de sacs.
        "haut": {"floor": "pine_plank_floor", "wall": "whitebrick_wall", "rugs": [],
                 "items": [("post_poster", 5, 0), ("pigeonholes", 1, 1), ("pigeonholes", 3, 1), ("mail_sacks", 5, 1),
                           ("parcel_pile", 1, 4), ("parcel_pile", 2, 4), ("kitchen_table", 3, 5),
                           ("mail_sacks", 7, 5), ("crate_stack", 1, 7), ("parcel_pile", 7, 7), ("stool", 4, 4),
                           ("washstand", 6, 7), ("wardrobe", 3, 7), ("crate_stack", 7, 4), ("cot", 1, 5)]},
    },
    "herboristerie": {
        "size": (9, 8), "door": 4, "stair": 6,
        # La boutique : le comptoir au mortier, le meuble à tiroirs, les herbes qui sèchent, l'alambic.
        "bas": {"floor": "hex_tomette_floor", "wall": "timber_wall", "rugs": [("runner_rug", 4, 4)],
                "items": [("drying_herbs", 3, 0), ("apothecary_wall", 1, 1), ("seedling_trays", 3, 1),
                          ("alembic", 5, 1), ("herb_counter", 1, 3), ("grain_sacks", 1, 6),
                          ("potted_hydrangea", 7, 6), ("stool", 4, 3), ("seedling_trays", 1, 4),
                          ("potted_hydrangea", 7, 4)]},
        # Le séchoir et l'alambic : bouquets pendus, plateaux de semis, la table de travail.
        "haut": {"floor": "pine_plank_floor", "wall": "brick_wall", "rugs": [],
                 "items": [("drying_herbs", 1, 0), ("drying_herbs", 3, 0), ("alembic", 1, 1),
                           ("apothecary_wall", 3, 1), ("kitchen_table", 2, 4), ("stool", 5, 4),
                           ("seedling_trays", 1, 6), ("potted_hydrangea", 5, 6), ("clothes_horse", 7, 6),
                           ("crate_stack", 2, 1), ("medicine_cabinet", 5, 1), ("stool", 1, 4), ("grain_sacks", 3, 6)]},
    },
    "minot": {
        "size": (9, 8), "door": 4, "stair": 6,
        # La cuisine : la cuisinière, l'évier, la table, le fauteuil à bascule.
        "bas": {"floor": "terracotta_floor", "wall": "plaster_wall", "rugs": [("oval_rug", 2, 5)],
                "items": [("wall_shelf", 3, 0), ("wall_window", 5, 0), ("kitchen_range", 1, 1), ("stone_sink", 3, 1),
                          ("kitchen_table", 2, 4), ("rocking_chair", 7, 5), ("toy_chest", 1, 6),
                          ("potted_hydrangea", 7, 6), ("crate_stack", 5, 1), ("stool", 1, 4), ("stool", 4, 5)]},
        # La chambre du Minot : son petit lit, le moulinet à la fenêtre, le coffre à jouets, le cheval à bascule.
        "haut": {"floor": "pine_plank_floor", "wall": "wallpaper_wall", "rugs": [("oval_rug", 2, 4)],
                 "items": [("pinwheel_window", 3, 0), ("child_bed", 1, 1), ("toy_chest", 3, 1),
                           ("rocking_horse", 4, 1), ("wardrobe", 1, 6), ("clothes_horse", 7, 6),
                           ("linen_chest", 5, 6), ("cradle", 2, 1), ("wall_painting", 5, 0),
                           ("creature_basket", 7, 4), ("stool", 1, 4), ("potted_hydrangea", 3, 6)]},
    },
    "habitant": {
        "size": (10, 8), "door": 4, "stair": 7,
        # La salle : la cheminée, le vaisselier, la table, le fauteuil près du feu.
        "bas": {"floor": "oak_floor", "wall": "ochre_wall", "rugs": [("oval_rug", 3, 3)],
                "items": [("wall_window", 5, 0), ("wall_painting", 6, 0), ("fireplace", 1, 1), ("dresser", 3, 1),
                          ("rocking_chair", 1, 3), ("dining_table", 3, 4), ("potted_hydrangea", 8, 6),
                          ("crate_stack", 1, 6), ("stool", 2, 4), ("stool", 6, 4), ("linen_chest", 5, 1),
                          ("clothes_horse", 8, 5)]},
        # La chambre et la couture : le lit, la machine à coudre, le coffre à linge, l'étendoir.
        "haut": {"floor": "herringbone_floor", "wall": "wallpaper_wall", "rugs": [("oval_rug", 3, 3)],
                 "items": [("wall_window", 4, 0), ("double_bed", 1, 1), ("washstand", 3, 1), ("wardrobe", 4, 1),
                           ("sewing_table", 1, 5), ("clothes_horse", 3, 5), ("linen_chest", 5, 6),
                           ("rocking_chair", 8, 5), ("stool", 1, 4), ("cradle", 6, 1), ("potted_hydrangea", 1, 6)]},
    },
    "quinquin": {
        "size": (11, 9), "door": 5, "stair": 8,
        # La cuisine de la maison de Quinquin : la cuisinière, l'évier, le vaisselier, la grande table.
        "bas": {"floor": "terracotta_floor", "wall": "faience_wall", "rugs": [("oval_rug", 2, 5)],
                "items": [("wall_shelf", 3, 0), ("wall_window", 7, 0), ("kitchen_range", 1, 1), ("stone_sink", 3, 1),
                          ("dresser", 5, 1), ("kitchen_table", 3, 4), ("rocking_chair", 8, 5), ("crate_stack", 1, 6),
                          ("grain_sacks", 1, 7), ("potted_hydrangea", 9, 7), ("stool", 3, 5), ("stool", 5, 5),
                          ("stool", 6, 4), ("potato_sacks", 7, 1), ("creature_basket", 9, 6), ("linen_chest", 3, 7)]},
        # Les chambres de Quinquin et de sa sœur.
        "haut": {"floor": "pine_plank_floor", "wall": "wallpaper_wall", "rugs": [("oval_rug", 4, 4)],
                 "items": [("wall_window", 5, 0), ("quilt_bed", 1, 1), ("washstand", 2, 1), ("wardrobe", 3, 1),
                           ("toy_chest", 5, 1), ("quilt_bed", 1, 5), ("child_bed", 9, 5), ("linen_chest", 3, 7),
                           ("rocking_horse", 7, 7), ("wall_painting", 7, 0), ("stool", 6, 1), ("toy_chest", 9, 7),
                           ("clothes_horse", 1, 7)]},
    },
    "atelier": {
        "size": (12, 10), "door": 6, "stair": 9,
        # La forge et les outils : la forge et son enclume, le panneau à outils, l'établi, la ferraille.
        "bas": {"floor": "brick_floor", "wall": "brick_wall", "rugs": [],
                "items": [("tool_wall", 4, 0), ("wall_tools", 7, 0), ("forge", 1, 1), ("grinding_wheel", 4, 1),
                          ("nail_barrels", 5, 1), ("metal_rack", 6, 1), ("anvil", 3, 3), ("tool_bench", 1, 5),
                          ("workbench", 5, 4), ("scrap_heap", 9, 6), ("scrap_pile", 1, 8), ("nail_barrels", 3, 8),
                          ("oil_cans", 10, 8), ("water_tub", 1, 3), ("crate_stack", 3, 1), ("metal_rack", 7, 1),
                          ("stool", 6, 5), ("oil_cans", 4, 5), ("crate_stack", 9, 8), ("nail_barrels", 10, 4),
                          ("wheelbarrow", 4, 8)]},
        # La réserve et le lit du mécanicien : barres de fer, caisses, planches, son lit de camp.
        "haut": {"floor": "pine_plank_floor", "wall": "timber_wall", "rugs": [],
                 "items": [("wall_window", 3, 0), ("cot", 1, 1), ("washstand", 2, 1), ("metal_rack", 4, 1),
                           ("crate_stack", 5, 1), ("plank_rack", 6, 1), ("scrap_heap", 1, 5), ("crate_stack", 4, 5),
                           ("nail_barrels", 5, 5), ("oil_cans", 6, 5), ("tool_bench", 8, 7), ("plank_rack", 1, 8),
                           ("metal_rack", 3, 8), ("scrap_pile", 7, 4), ("crate_stack", 10, 4),
                           ("grinding_wheel", 10, 5), ("stool", 10, 8), ("water_tub", 5, 8)]},
    },
    "refuge": {
        "size": (11, 8), "door": 5, "stair": 8,
        # La salle de soins : la table de soins, l'armoire à pharmacie, le bac d'eau, l'enclos.
        "bas": {"floor": "flagstone_floor", "wall": "whitebrick_wall", "rugs": [],
                "items": [("wall_window", 6, 0), ("medicine_cabinet", 1, 1), ("exam_table", 2, 1),
                          ("water_tub", 4, 1), ("feed_bins", 6, 1), ("creature_basket", 1, 4), ("hay_bale", 1, 5),
                          ("creature_pen", 3, 4), ("creature_basket", 7, 4), ("feed_bins", 9, 5), ("stool", 2, 2),
                          ("hay_bale", 7, 1), ("creature_pen", 5, 4), ("creature_basket", 9, 4), ("feed_bins", 1, 6)]},
        # La nurserie : les nids, les enclos, le berceau, la paille.
        "haut": {"floor": "pine_plank_floor", "wall": "plaster_wall", "rugs": [],
                 "items": [("wall_window", 5, 0), ("nest_boxes", 1, 1), ("nest_boxes", 3, 1), ("hay_bale", 5, 1),
                           ("creature_basket", 6, 1), ("creature_pen", 2, 4), ("creature_pen", 5, 4),
                           ("cradle", 9, 5), ("feed_bins", 1, 6), ("hay_bale", 9, 6), ("quilt_bed", 7, 1),
                           ("washstand", 9, 4), ("stool", 7, 6)]},
    },
    "fumoir": {
        "size": (10, 8), "door": 3, "stair": 7,
        # La poissonnerie : le bac aux anguilles, l'étal sur la glace, l'armoire à fumer, les bourriches.
        "bas": {"floor": "flagstone_floor", "wall": "tiled_wall", "rugs": [],
                "items": [("smoked_eels", 1, 0), ("wall_window", 5, 0), ("eel_tank", 1, 1),
                          ("smoking_cabinet", 3, 1), ("fish_baskets", 4, 1), ("fish_counter", 4, 4),
                          ("fish_baskets", 1, 5), ("crate_stack", 8, 5), ("smoking_cabinet", 5, 1),
                          ("fish_baskets", 6, 1), ("stool", 5, 3), ("rope_coils", 1, 3), ("eel_tank", 1, 6),
                          ("water_tub", 7, 6), ("crate_stack", 8, 4)]},
        # Le fumoir et les filets : les armoires à fumer, les anguilles pendues, les cordages.
        "haut": {"floor": "brick_floor", "wall": "brick_wall", "rugs": [],
                 "items": [("smoked_eels", 3, 0), ("smoking_cabinet", 1, 1), ("smoking_cabinet", 2, 1),
                           ("fish_baskets", 5, 1), ("rope_coils", 1, 4), ("water_tub", 3, 4), ("fish_baskets", 6, 5),
                           ("crate_stack", 8, 6), ("smoking_cabinet", 3, 1), ("smoking_cabinet", 4, 1),
                           ("rope_coils", 1, 6), ("fish_baskets", 2, 6), ("crate_stack", 8, 4), ("tar_pot", 6, 4)]},
    },
    "maraicher": {
        "size": (10, 8), "door": 4, "stair": 7,
        # La cuisine et les semences : la cuisinière, le meuble à semences, les paniers, la brouette.
        "bas": {"floor": "terracotta_floor", "wall": "plaster_wall", "rugs": [],
                "items": [("onion_braids", 5, 0), ("kitchen_range", 1, 1), ("seed_cabinet", 3, 1),
                          ("vegetable_baskets", 5, 1), ("kitchen_table", 2, 4), ("wheelbarrow", 6, 5),
                          ("garden_tools_rack", 1, 6), ("potato_sacks", 8, 6), ("stool", 3, 5),
                          ("potato_sacks", 1, 3), ("seedling_trays", 5, 3), ("vegetable_baskets", 6, 6),
                          ("onion_braids", 6, 0)]},
        # Le grenier : la paille, les sacs, les semis, le lit sous le toit.
        "haut": {"floor": "pine_plank_floor", "wall": "timber_wall", "rugs": [],
                 "items": [("onion_braids", 3, 0), ("hay_bale", 1, 1), ("potato_sacks", 2, 1), ("grain_sacks", 4, 1),
                           ("seedling_trays", 5, 1), ("quilt_bed", 1, 4), ("washstand", 2, 4),
                           ("vegetable_baskets", 4, 5), ("crate_stack", 8, 5), ("garden_tools_rack", 8, 4),
                           ("onion_braids", 4, 0), ("onion_braids", 5, 0), ("hay_bale", 3, 1),
                           ("potato_sacks", 1, 6), ("crate_stack", 6, 6)]},
    },
    "chantier": {
        "size": (13, 9), "door": 6, "stair": 10,
        # L'atelier des bacôves : la barque sur ses tréteaux, l'étuve, le goudron, les cordages, les rames.
        "bas": {"floor": "brick_floor", "wall": "timber_wall", "rugs": [],
                "items": [("oars_rack", 1, 0), ("wall_window", 8, 0), ("rope_coils", 1, 1), ("tar_pot", 2, 1),
                          ("plank_rack", 3, 1), ("steam_box", 5, 1), ("boat_on_trestles", 4, 3), ("workbench", 1, 6),
                          ("tar_pot", 9, 5), ("rope_coils", 10, 6), ("crate_stack", 11, 6), ("plank_rack", 7, 1),
                          ("crate_stack", 1, 3), ("oil_cans", 2, 3), ("rope_coils", 11, 4), ("water_tub", 7, 7),
                          ("tar_pot", 4, 6)]},
        # Le grenier aux planches et aux rames.
        "haut": {"floor": "pine_plank_floor", "wall": "brick_wall", "rugs": [],
                 "items": [("oars_rack", 5, 0), ("plank_rack", 1, 1), ("plank_rack", 3, 1), ("rope_coils", 5, 1),
                           ("rope_coils", 6, 1), ("plank_rack", 1, 5), ("crate_stack", 4, 5), ("oil_cans", 8, 5),
                           ("scrap_pile", 6, 6), ("plank_rack", 7, 1), ("plank_rack", 1, 3), ("crate_stack", 5, 5),
                           ("crate_stack", 11, 5), ("rope_coils", 1, 7), ("tar_pot", 2, 7), ("workbench", 8, 7)]},
    },
    "chapelle": {
        "size": (12, 10), "door": 5, "stair": 9,
        # La nef : l'autel et ses cierges, les vitraux, la niche du saint, les bancs de part et d'autre de l'allée.
        "bas": {"floor": "checker_floor", "wall": "stone_wall", "rugs": [("runner_rug", 5, 5)],
                "items": [("saint_niche", 2, 0), ("stained_window", 3, 0), ("stained_window", 7, 0),
                          ("candle_stand", 2, 1), ("altar", 4, 1), ("candle_stand", 7, 1), ("lectern", 7, 2),
                          ("pews", 2, 4), ("pews", 6, 4), ("pews", 2, 6), ("pews", 6, 6), ("potted_hydrangea", 1, 8),
                          ("potted_hydrangea", 10, 8), ("pews", 2, 8), ("pews", 6, 8), ("candle_stand", 1, 1),
                          ("stained_window", 1, 0), ("candle_stand", 10, 4), ("candle_stand", 1, 4)]},
        # La tribune et la cloche : l'harmonium, la grosse cloche, un banc.
        "haut": {"floor": "oak_floor", "wall": "stone_wall", "rugs": [],
                 "items": [("stained_window", 7, 0), ("small_organ", 1, 1), ("church_bell", 4, 1),
                           ("candle_stand", 7, 1), ("stool", 2, 3), ("pews", 6, 5), ("lectern", 2, 6),
                           ("pews", 6, 7), ("library_shelves", 1, 8), ("candle_stand", 3, 1),
                           ("stained_window", 6, 0), ("candle_stand", 10, 5)]},
    },
    "ecole": {
        "size": (12, 9), "door": 6, "stair": 9,
        # La classe : le tableau noir et la carte de France, le bureau du maître, les pupitres, le poêle.
        "bas": {"floor": "oak_floor", "wall": "panelled_wall", "rugs": [],
                "items": [("blackboard", 3, 0), ("school_map", 6, 0), ("school_stove", 1, 1), ("globe", 6, 1),
                          ("coat_rack", 8, 1), ("teacher_desk", 3, 2), ("school_desks", 2, 4),
                          ("school_desks", 5, 4), ("school_desks", 8, 4), ("school_desks", 2, 6),
                          ("school_desks", 8, 6), ("school_desks", 5, 6), ("coat_rack", 10, 4), ("wall_chart", 7, 0),
                          ("wall_window", 2, 0), ("stool", 4, 1), ("potted_hydrangea", 10, 7),
                          ("library_shelves", 1, 7)]},
        # La bibliothèque : les rayonnages, la table de lecture, le fauteuil.
        "haut": {"floor": "pine_plank_floor", "wall": "wallpaper_wall", "rugs": [("oval_rug", 4, 3)],
                 "items": [("wall_window", 7, 0), ("library_shelves", 1, 1), ("library_shelves", 3, 1),
                           ("library_shelves", 5, 1), ("library_shelves", 1, 4), ("kitchen_table", 4, 5),
                           ("stool", 3, 5), ("rocking_chair", 8, 6), ("globe", 9, 5), ("quilt_bed", 10, 5),
                           ("washstand", 10, 7), ("wardrobe", 1, 7), ("library_shelves", 3, 4)]},
    },
    "boulangerie": {
        "size": (9, 9), "door": 4, "stair": 6,
        # La boutique et le fournil : le four de briques, les étagères à pain, la vitrine, le pétrin.
        "bas": {"floor": "hex_tomette_floor", "wall": "whitebrick_wall", "rugs": [("runner_rug", 4, 5)],
                "items": [("bread_oven", 1, 1), ("bread_shelves", 3, 1), ("flour_sacks", 5, 1),
                          ("bakery_counter", 2, 4), ("kneading_trough", 1, 6), ("flour_sacks", 7, 6),
                          ("wall_window", 5, 0), ("flour_sacks", 1, 3), ("stool", 3, 3), ("bread_shelves", 5, 4),
                          ("grain_sacks", 7, 7), ("waiting_bench", 1, 7)]},
        # La réserve de farine et la chambre du boulanger.
        "haut": {"floor": "pine_plank_floor", "wall": "plaster_wall", "rugs": [("oval_rug", 3, 4)],
                 "items": [("wall_window", 4, 0), ("flour_sacks", 1, 1), ("flour_sacks", 2, 1),
                           ("grain_sacks", 3, 1), ("quilt_bed", 1, 4), ("washstand", 2, 4), ("wardrobe", 4, 6),
                           ("rocking_chair", 7, 5), ("flour_sacks", 4, 1), ("flour_sacks", 5, 1),
                           ("crate_stack", 7, 4), ("linen_chest", 1, 7), ("stool", 6, 7), ("clothes_horse", 7, 7)]},
    },
    # Le dedans du grand arbre de Bourrasque (D58) : une seule pièce, ronde vers la porte (`trimmed` : les cases prises par
    # le tronc aux deux coins du sud, du rang du bas vers le haut). La source de sève au fond, sous la guirlande ; le hamac
    # à l'ouest, l'étagère de racines à l'est, la table sur les cernes du tronc, le nid, la chouette.
    "grand_arbre": {
        "size": (13, 10), "door": 6, "trimmed": (2, 1),
        "bas": {"floor": "heartwood_floor", "wall": "bark_wall", "rugs": [("tree_rings_rug", 4, 3)],
                "items": [("tree_knot_window", 1, 0), ("tree_feather_mobile", 3, 0), ("tree_owl_nook", 4, 0),
                          ("tree_garland", 5, 0), ("tree_honeycomb", 8, 0),
                          ("tree_hammock", 1, 1), ("tree_sap_spring", 5, 1), ("tree_root_shelves", 9, 1),
                          ("tree_nest", 1, 5), ("tree_stump_table", 5, 5), ("tree_mushroom_stool", 4, 5),
                          ("tree_mushroom_stool", 8, 5), ("tree_glow_mushrooms", 11, 4), ("tree_glow_mushrooms", 1, 4),
                          ("tree_fern", 11, 6), ("tree_fern", 8, 1),
                          ("tree_glow_mushrooms", 10, 7), ("tree_acorn_basket", 2, 7), ("tree_fern", 3, 8),
                          ("tree_acorn_basket", 9, 8)]},
    },
}

# La profondeur des meubles qui prennent plus d'une rangée ; les autres en prennent une. La largeur se lit dans la
# pièce (l'index des pièces, art/piece_index.py).
DEPTHS = {"stair_up": 2, "stair_down": 2, "double_bed": 2, "child_bed": 2, "quilt_bed": 2, "cot": 2, "council_table": 2,
          "boat_on_trestles": 2, "tree_rings_rug": 4, "tree_sap_spring": 2, "tree_hammock": 2, "tree_nest": 2, "creature_pen": 2, "church_bell": 2, "oval_rug": 2, "runner_rug": 3}
