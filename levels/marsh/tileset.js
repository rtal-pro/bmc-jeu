  // levels/marsh/tileset.js
  // Le jeu de tuiles du marais audomarois (D15, D19). Ses dessins sont des pièces de art/pieces/ : les prairies
  // (marsh_meadows.py), la gadoue et la berge (marsh_mud.py), les terres (marsh_earth.py), les sols humides
  // (marsh_wetland.py), les pavages de la ville (marsh_paving.py), les briques, dalles et planches (marsh_built.py).
  // Ses sols sont à parité (D20) : jamais deux carreaux pleins pareils côte à côte.
  // Une humeur (D20) est une variante d'un sol posée par plaques sur lui : le sol de base est peint dessous sans bord,
  // l'humeur s'y fond, sans liseré ni ombre. Son sol de base est écrit dans sa pièce (mood_of, art/pieces/) et lu dans
  // l'index (src/biomes/registre.js) ; elle est déclarée juste après lui : gadoue craquelée, chemin herbu, pavé herbu
  // (le long des murs, tâche 36, et son second rang, tâche 41), dalles, prairies fleurie et fauchée, pâture.

  // Les sols peints, du plus bas au plus haut : chacun recouvre le bord de ceux d'avant (ORDRE_TERRAINS).
  // La gadoue est le fond du biome (levels/marsh/level.json) : sous toute la terre ferme, sa frange paraît au bord de l'eau.
  // « traces » (lot 10, D37) : le sol garde les pas du héros, de cette teinte (src/app/ambiance.js, footprint) — la boue
  // mouillée, moitié plus sombre que le sol : à la teinte du sol, la trace se perdait dans la vase craquelée.
  paintedTerrain("marsh_mud", { nom: "gadoue", coins: true, traces: [0.2, 0.16, 0.12] });
  paintedTerrain("marsh_cracked_mud", { nom: "gadoue craquelée", coins: true, traces: [0.23, 0.19, 0.14] });
  paintedTerrain("marsh_bank", { nom: "berge", coins: true, traces: [0.22, 0.18, 0.14], semis: { p: 0.12, noms: ["marsh_marigold", "marsh_marigold", "marsh_cuckooflower"], vent: 0.5 } });
  paintedTerrain("marsh_reed_ground", { nom: "sol de roselière", coins: true, traces: [0.22, 0.19, 0.14], semis: { p: 0.1, noms: ["marsh_marigold"], vent: 0.5 } });
  paintedTerrain("marsh_path", { nom: "chemin de terre", coins: true });
  paintedTerrain("marsh_track", { nom: "chemin herbu", coins: true });
  paintedTerrain("marsh_wall_walk", { nom: "chemin de ronde", coins: true });
  // Les pavages de la ville : les cours, puis les rues par-dessus, puis la place, bordée de briques.
  paintedTerrain("marsh_yard", { nom: "cour pavée", coins: true });
  paintedTerrain("marsh_weedy_yard", { nom: "pavé herbu", coins: true, semis: { p: 0.4, noms: ["marsh_joint_grass_a", "marsh_joint_grass_b"], vent: 0.4 } });
  // Son second rang, plus loin du mur (tâche 41, D29 : « deux rangs en dégradé ») : moitié moins de mousse et de touffes.
  paintedTerrain("marsh_weedy_yard_light", { nom: "pavé herbu clairsemé", coins: true, semis: { p: 0.2, noms: ["marsh_joint_grass_a", "marsh_joint_grass_b"], vent: 0.4 } });
  paintedTerrain("marsh_slabs", { nom: "dalles", coins: true });
  paintedTerrain("marsh_street", { nom: "rue pavée", coins: true });
  paintedTerrain("marsh_herringbone", { nom: "briques en épi", coins: true });
  paintedTerrain("marsh_square", { nom: "place pavée", coins: true });
  paintedTerrain("marsh_planks", { nom: "planches", coins: true });
  // Les sols herbus, posés les derniers : leurs brins passent par-dessus le bord des chemins et de la berge.
  paintedTerrain("marsh_willow_floor", { nom: "sous-bois de saules", coins: true });
  paintedTerrain("marsh_rampart_bank", { nom: "talus des remparts", coins: true });
  paintedTerrain("marsh_meadow", { nom: "prairie humide", coins: true, semis: { p: 0.07, noms: ["marsh_cuckooflower", "marsh_cuckooflower", "marsh_marigold"], vent: 0.6 } });
  paintedTerrain("marsh_meadow_flowers", { nom: "prairie fleurie", coins: true });
  paintedTerrain("marsh_meadow_mown", { nom: "prairie fauchée", coins: true });
  paintedTerrain("marsh_pasture", { nom: "pâture", coins: true });
  // La terre du potager, coupée net à la bêche : posée par-dessus l'herbe de l'allée, c'est elle qui dessine son
  // contour (D24).
  paintedTerrain("marsh_garden_soil", { nom: "terre de potager", coins: true, traces: [0.27, 0.21, 0.16] });

  // Les huit eaux (lot 3, D21 ; cahier, « L'eau, le cœur du marais ») : le générateur les pose (art/maps/waters.py),
  // le moteur prend à chacune sa couleur et sa clarté (src/rendu/pose.js). Aucune ne fait d'écume : elles dorment ou
  // coulent doucement ; les remous des vannes viennent du courant de la carte. De 0 à 1 (src/rendu/shaders.js,
  // FS_EAU) : miroir (le ciel, les nuages et le bord de l'eau s'y reflètent), herbier (les herbes sous l'eau claire),
  // lentilles (la nappe vert acide), bulles (l'eau trouble), flotte (feuilles, brindilles et plumes qui suivent le
  // courant).
  waterSoil("marsh_pond", { nom: "mare claire", eau: { peu: "#7a9c66", profond: "#2d5240", clarte: 0.7, ecume: 0, miroir: 0.9, herbier: 0.6, flotte: 0.5 } });
  waterSoil("marsh_deep_pond", { nom: "étang profond", profond: true, eau: { peu: "#3e6a62", profond: "#132e34", clarte: 0.2, ecume: 0, miroir: 1, flotte: 0.3 } });
  waterSoil("marsh_canal", { nom: "canal", eau: { peu: "#5c917c", profond: "#1c4549", clarte: 0.45, ecume: 0, miroir: 0.25, herbier: 0.5, flotte: 0.8 } });
  waterSoil("marsh_ditch", { nom: "fossé (watergang)", eau: { peu: "#5f8a48", profond: "#27422a", clarte: 0.3, ecume: 0, miroir: 0.5, herbier: 0.3, lentilles: 0.4, flotte: 0.6 } });
  waterSoil("marsh_duckweed", { nom: "eau à lentilles", eau: { peu: "#6f9640", profond: "#3c5f22", clarte: 0.05, ecume: 0, miroir: 0.6, lentilles: 1, flotte: 0.2 } });
  waterSoil("marsh_muddy_water", { nom: "eau trouble", eau: { peu: "#8c7852", profond: "#4b3c27", clarte: 0.08, ecume: 0, miroir: 0.4, bulles: 1, flotte: 0.2 } });
  waterSoil("marsh_spring", { nom: "source", eau: { peu: "#8ad3c6", profond: "#2e8088", clarte: 0.6, ecume: 0, miroir: 0.5, herbier: 0.2, flotte: 0.25 } });
  waterSoil("marsh_moat", { nom: "fossés de la ville", eau: { peu: "#4a735c", profond: "#1a3a31", clarte: 0.2, ecume: 0, miroir: 0.8, herbier: 0.3, lentilles: 0.15, flotte: 0.5 } });

  // La grande fontaine de la place (lot 3, tâche 15 ; art/pieces/marsh_fountain.py). La margelle et la rosace sont un
  // tapis que la carte pose sur le bassin ; la vasque est le décor de la case du centre, qui reste de l'eau (type
  // eau_calme : l'eau du bassin passe sous elle). Elle jaillit (src/app/ambiance.js) : son jet est écrit dans sa pièce
  // (D21, PIECE_SPOUTS). Pas de reflet : l'eau qu'elle bat ne reflète rien.
  motif("marsh_fountain_vasque", { type: "eau_calme", nom: "vasque de la fontaine", dessins: ["marsh_fountain_vasque"],
    pos: [0.5, 0.5], miroir: false, reflet: false });

  // Lot 1 : un décor provisoire, la roselière, qui pousse dans l'eau peu profonde et ne se traverse pas ; elle prend
  // les oyats de la côte en attendant ses roseaux et ses massettes (lot 4).
  // La flore du marais (lot 4 ; cahier, « La faune et la flore » ; art/pieces/marsh_plants.py, marsh_vivid.py, marsh_banks.py,
  // marsh_trees.py). Le générateur la pose case par case (D22, art/maps/flora.py) ; le type de chaque végétal est son
  // rôle : sur l'eau (eau_calme : la case reste de l'eau), bloque (mur), se traverse (herbe_haute). Le populage et la
  // cardamine sont semés dans les sols (berge, sol de roselière, prairie humide, ci-dessus).
  // Sur l'eau : les nénuphars et la morène à plat sur l'eau, la sagittaire et le butome debout dans l'eau.
  motif("marsh_white_lily", { type: "eau_calme", nom: "nénuphars blancs", tuileSur: ["marsh_white_lily_a", "marsh_white_lily_b"], deTravers: true });
  motif("marsh_yellow_lily", { type: "eau_calme", nom: "nénuphars jaunes", tuileSur: ["marsh_yellow_lily_a", "marsh_yellow_lily_b"], deTravers: true });
  motif("marsh_frogbit", { type: "eau_calme", nom: "morène", tuileSur: ["marsh_frogbit_a", "marsh_frogbit_b"], deTravers: true });
  motif("marsh_arrowhead", { type: "eau_calme", nom: "sagittaire", dessins: ["marsh_arrowhead"], vent: 0.5 });
  motif("marsh_flowering_rush", { type: "eau_calme", nom: "butome en ombelle", dessins: ["marsh_flowering_rush"], vent: 0.9 });
  // Les cinq espèces de réserve (D53) : trois debout dans l'eau, deux sur la berge (plus bas).
  motif("marsh_narrow_bulrush", { type: "eau_calme", nom: "massette à feuilles étroites", dessins: ["marsh_narrow_bulrush"], vent: 1.2 });
  motif("marsh_club_rush", { type: "eau_calme", nom: "scirpe des lacs", dessins: ["marsh_club_rush"], vent: 1.1 });
  motif("marsh_water_violet", { type: "eau_calme", nom: "hottonie des marais", dessins: ["marsh_water_violet"], vent: 0.4 });
  // La roselière : des roseaux, et par massifs les massettes, les iris, les rubaniers, les touradons de laîche.
  motif("marsh_reeds", { type: "mur", nom: "roselière", touffes: ["marsh_reed_a", "marsh_reed_b", "marsh_reed_c"], grandesTouffes: 2, ventTouffes: 2.3 });
  motif("marsh_bulrush", { type: "mur", nom: "massettes", dessins: ["marsh_bulrush"], vent: 1.2 });
  motif("marsh_iris", { type: "mur", nom: "iris des marais", dessins: ["marsh_iris_a", "marsh_iris_b"], vent: 0.9, epars: 0.5 });
  motif("marsh_bur_reed", { type: "mur", nom: "rubanier", dessins: ["marsh_bur_reed"], vent: 1 });
  motif("marsh_tussock", { type: "mur", nom: "touradon de laîche", dessins: ["marsh_tussock"], vent: 0.6 });
  // Ce qui se traverse : le jonc épars de la berge, l'herbe haute (la canche cespiteuse) de la prairie.
  motif("marsh_soft_rush", { type: "herbe_haute", nom: "jonc épars", touffes: ["marsh_soft_rush_a", "marsh_soft_rush_b"], grandesTouffes: 1 });
  motif("marsh_tall_grass", { type: "herbe_haute", nom: "herbe haute", touffes: ["marsh_tall_grass_a", "marsh_tall_grass_b"], grandesTouffes: 1 });
  // Les hautes fleurs de la berge, et les arbres : le saule têtard le long des canaux, l'aulne et le saule cendré au bois.
  motif("marsh_loosestrife", { type: "mur", nom: "salicaire", dessins: ["marsh_loosestrife_a", "marsh_loosestrife_b"], vent: 1, epars: 0.5 });
  motif("marsh_meadowsweet", { type: "mur", nom: "reine-des-prés", dessins: ["marsh_meadowsweet_a", "marsh_meadowsweet_b"], vent: 1, epars: 0.5 });
  motif("marsh_hemp_agrimony", { type: "mur", nom: "eupatoire chanvrine", dessins: ["marsh_hemp_agrimony"], vent: 0.9, epars: 0.5 });
  motif("marsh_yellow_loosestrife", { type: "mur", nom: "lysimaque commune", dessins: ["marsh_yellow_loosestrife"], vent: 0.9, epars: 0.5 });
  motif("marsh_water_mint", { type: "herbe_haute", nom: "menthe aquatique", dessins: ["marsh_water_mint"], vent: 0.6, epars: 0.5 });
  motif("marsh_pollard_willow", { type: "mur", nom: "saule têtard", dessins: ["marsh_pollard_willow_a", "marsh_pollard_willow_b"], vent: 0.6, revers: 1, miroir: false });
  motif("marsh_alder", { type: "mur", nom: "aulne", dessins: ["marsh_alder_a", "marsh_alder_b"], vent: 0.5, miroir: false });
  motif("marsh_grey_willow", { type: "mur", nom: "saule cendré", dessins: ["marsh_grey_willow_a", "marsh_grey_willow_b"], vent: 0.7, revers: 0.7, miroir: false });
  // Les potagers (art/pieces/marsh_gardens.py) : un bout de rang de légumes par case, qui se traverse (D24 : on y
  // cueillera) ; l'arrosoir.
  motif("marsh_carrots", { type: "sol", nom: "carottes", dessins: ["marsh_carrots"], vent: 0.3 });
  motif("marsh_cauliflowers", { type: "sol", nom: "choux-fleurs", dessins: ["marsh_cauliflowers"], vent: 0.2 });
  motif("marsh_leeks", { type: "sol", nom: "poireaux", dessins: ["marsh_leeks"], vent: 0.3 });
  motif("marsh_lettuces", { type: "sol", nom: "salades", dessins: ["marsh_lettuces"], vent: 0.2 });
  motif("marsh_pumpkins", { type: "sol", nom: "potirons", dessins: ["marsh_pumpkins"], vent: 0.2 });
  motif("marsh_beans", { type: "sol", nom: "haricots à rames", dessins: ["marsh_beans"], vent: 0.4 });
  motif("marsh_watering_can", { type: "mur", nom: "arrosoir", dessins: ["marsh_watering_can"], miroir: false });
  // Les ouvrages de bois (art/pieces/marsh_piers.py), posés dans leur sens (D22) : le ponton, planches nues au ras de
  // l'eau (D23 : pas de rambarde), son plancher d'un seul tenant et un longeron sur ses seuls bords dehors (`rives` :
  // le moteur choisit la variante selon les cases voisines) ; le bout du ponton de pêche ; le pont des canaux et son
  // garde-corps. Chacun a son motif couché (`…_eo`), qu'on traverse d'est en ouest : le générateur écrit le sens de
  // chaque case.
  motif("marsh_pier", { type: "pont", nom: "ponton", pont: { tuile: "marsh_pier", rives: true, h: 1.1 } });
  motif("marsh_pier_eo", { type: "pont", nom: "ponton", pont: { tuile: "marsh_pier_eo", rives: true, couche: true, h: 1.1 } });
  // Le bout d'un ponton de pêche, tourné vers le large : un dessin par sens, le sens est une donnée de la carte (D22).
  motif("marsh_pier_end_n", { type: "pont", nom: "bout du ponton", pont: { tuile: "marsh_pier_end_n", h: 1.1 } });
  motif("marsh_pier_end_s", { type: "pont", nom: "bout du ponton", pont: { tuile: "marsh_pier_end_s", h: 1.1 } });
  motif("marsh_pier_end_e", { type: "pont", nom: "bout du ponton", pont: { tuile: "marsh_pier_end_e", couche: true, h: 1.1 } });
  motif("marsh_pier_end_w", { type: "pont", nom: "bout du ponton", pont: { tuile: "marsh_pier_end_w", couche: true, h: 1.1 } });
  // Les vannes à volant en travers des canaux (lot 7, D32 ; art/pieces/marsh_sluices.py) : posées sur l'eau, dont la
  // case reste de l'eau ; le pied de l'ouvrage au bas de sa case.
  motif("marsh_sluice_ns", { type: "eau_calme", nom: "vanne à volant", dessins: ["marsh_sluice_ns"], pos: [0.5, 1], miroir: false });
  motif("marsh_sluice_we", { type: "eau_calme", nom: "vanne à volant", dessins: ["marsh_sluice_we"], pos: [0.5, 1], miroir: false });
  // L'épave sous les nénuphars (coin G, lot 7, D32 ; art/pieces/marsh_landmarks_more.py), posée sur l'eau.
  motif("marsh_wreck", { type: "eau_calme", nom: "épave", dessins: ["marsh_wreck"], pos: [0.5, 0.5], miroir: false });
  // Les objets posés du foisonnement (lot 8, D33, art/maps/objects.py) : « mur » bloque, « sol » se traverse.
  motif("marsh_crates_cauliflower", { type: "mur", nom: "cageots de choux-fleurs", dessins: ["marsh_crates_cauliflower"], miroir: false });
  motif("marsh_crate_empty", { type: "mur", nom: "cageot vide", dessins: ["marsh_crate_empty"], miroir: false });
  motif("marsh_basket_leeks", { type: "mur", nom: "panier de poireaux", dessins: ["marsh_basket_leeks"], miroir: false });
  motif("marsh_wheelbarrow", { type: "mur", nom: "brouette", dessins: ["marsh_wheelbarrow"], miroir: false });
  motif("marsh_spade_fork", { type: "mur", nom: "bêche et fourche", dessins: ["marsh_spade_fork"], miroir: false });
  motif("marsh_seed_frame", { type: "mur", nom: "châssis de semis", dessins: ["marsh_seed_frame"], miroir: false });
  motif("marsh_haycock", { type: "mur", nom: "meulon de foin", dessins: ["marsh_haycock"], miroir: false });
  motif("marsh_windrow", { type: "sol", nom: "andain", dessins: ["marsh_windrow"], miroir: false });
  motif("marsh_eel_traps", { type: "mur", nom: "nasses", dessins: ["marsh_eel_traps"], miroir: false });
  motif("marsh_net_drying", { type: "mur", nom: "filet qui sèche", dessins: ["marsh_net_drying"], miroir: false });
  motif("marsh_oars", { type: "mur", nom: "rames", dessins: ["marsh_oars"], miroir: false });
  motif("marsh_fish_basket", { type: "mur", nom: "bourriche et seau", dessins: ["marsh_fish_basket"], miroir: false });
  motif("marsh_stop_planks", { type: "mur", nom: "potrelles", dessins: ["marsh_stop_planks"], miroir: false });
  motif("marsh_decoy_ducks", { type: "eau_calme", nom: "canards appelants", dessins: ["marsh_decoy_ducks"], miroir: false });
  motif("marsh_mooring_post", { type: "mur", nom: "pieu d'amarrage", dessins: ["marsh_mooring_post"], miroir: false });
  motif("marsh_flemish_gate", { type: "mur", nom: "barrière flamande", dessins: ["marsh_flemish_gate"], miroir: false });
  motif("marsh_fence", { type: "mur", nom: "clôture", dessins: ["marsh_fence"], miroir: false });
  motif("marsh_stork_platform", { type: "mur", nom: "plateforme à cigogne", dessins: ["marsh_stork_platform"], miroir: false });
  motif("marsh_hand_pump", { type: "mur", nom: "pompe à bras", dessins: ["marsh_hand_pump"], miroir: false });
  motif("marsh_willow_faggots", { type: "mur", nom: "fagots de saule", dessins: ["marsh_willow_faggots"], miroir: false });
  motif("marsh_log_pile", { type: "mur", nom: "tas de bûches", dessins: ["marsh_log_pile"], miroir: false });
  motif("marsh_dredge_mound", { type: "mur", nom: "vase du curage", dessins: ["marsh_dredge_mound"], miroir: false });
  motif("marsh_milestone", { type: "mur", nom: "borne", dessins: ["marsh_milestone"], miroir: false });
  motif("marsh_barrels", { type: "mur", nom: "tonneaux", dessins: ["marsh_barrels"], miroir: false });
  motif("marsh_handcart", { type: "mur", nom: "charrette à bras", dessins: ["marsh_handcart"], miroir: false });
  motif("marsh_bench", { type: "mur", nom: "banc", dessins: ["marsh_bench"], miroir: false });
  motif("marsh_flower_tub", { type: "mur", nom: "jardinière", dessins: ["marsh_flower_tub"], miroir: false });
  motif("marsh_crates_stack", { type: "mur", nom: "caisses", dessins: ["marsh_crates_stack"], miroir: false });
  motif("marsh_skep_hive", { type: "mur", nom: "ruche de paille", dessins: ["marsh_skep_hive"], miroir: false });
  motif("marsh_big_nest", { type: "sol", nom: "grand nid", dessins: ["marsh_big_nest"], miroir: false });
  motif("marsh_mossy_chest", { type: "mur", nom: "coffre moussu", dessins: ["marsh_mossy_chest"], miroir: false });
  motif("marsh_upturned_boat", { type: "mur", nom: "barque retournée", dessins: ["marsh_upturned_boat"], miroir: false });
  motif("marsh_bridge", { type: "pont", nom: "pont", pont: { tuile: "marsh_bridge", rambarde: "marsh_bridge_rail", h: 1.3 } });
  motif("marsh_bridge_eo", { type: "pont", nom: "pont", pont: { tuile: "marsh_bridge_eo", rambarde: "marsh_bridge_rail_eo", couche: true, h: 1.3 } });
  // Les remparts et la porte du Marais (lot 5, D25 ; art/pieces/marsh_ramparts.py, marsh_gates.py), posés case par case
  // par le générateur (art/maps/ramparts.py). Une colonne de courtine par couple de matières à ses joints (ouest, est) :
  // deux colonnes voisines se raccordent par leur joint commun. Son détail est tiré par case : nue une fois sur deux,
  // sinon lierre, giroflée et coulures, ou fente de tir. Rien n'y est en miroir : le joint ouest passerait à l'est et la
  // lumière viendrait de l'est.
  motif("marsh_curtain_00", { type: "mur", nom: "courtine", dessins: ["marsh_curtain_00_0", "marsh_curtain_00_0", "marsh_curtain_00_0", "marsh_curtain_00_1", "marsh_curtain_00_2", "marsh_curtain_00_3"], pos: [0.5, 1], miroir: false, percee: true });
  motif("marsh_curtain_01", { type: "mur", nom: "courtine", dessins: ["marsh_curtain_01_0", "marsh_curtain_01_0", "marsh_curtain_01_0", "marsh_curtain_01_1", "marsh_curtain_01_2", "marsh_curtain_01_3"], pos: [0.5, 1], miroir: false, percee: true });
  motif("marsh_curtain_10", { type: "mur", nom: "courtine", dessins: ["marsh_curtain_10_0", "marsh_curtain_10_0", "marsh_curtain_10_0", "marsh_curtain_10_1", "marsh_curtain_10_2", "marsh_curtain_10_3"], pos: [0.5, 1], miroir: false, percee: true });
  motif("marsh_curtain_11", { type: "mur", nom: "courtine", dessins: ["marsh_curtain_11_0", "marsh_curtain_11_0", "marsh_curtain_11_0", "marsh_curtain_11_1", "marsh_curtain_11_2", "marsh_curtain_11_3"], pos: [0.5, 1], miroir: false, percee: true });
  // Les bouts d'un front du fossé à un angle saillant sans tour (D29 ; art/pieces/marsh_walls.py) : la colonne du bout,
  // ses pierres d'angle sur l'arête, et sa voisine ; leur dessus tourne le chemin de ronde vers le mur qui monte au nord.
  motif("marsh_curtain_end_w", { type: "mur", nom: "courtine", dessins: ["marsh_curtain_end_w"], pos: [0.5, 1], miroir: false, percee: true });
  motif("marsh_curtain_turn_w", { type: "mur", nom: "courtine", dessins: ["marsh_curtain_turn_w"], pos: [0.5, 1], miroir: false, percee: true });
  motif("marsh_curtain_turn_e", { type: "mur", nom: "courtine", dessins: ["marsh_curtain_turn_e"], pos: [0.5, 1], miroir: false, percee: true });
  motif("marsh_curtain_end_e", { type: "mur", nom: "courtine", dessins: ["marsh_curtain_end_e"], pos: [0.5, 1], miroir: false, percee: true });
  // Chaque pièce dessinée du rempart est « percee » (D26) : quand elle cache le héros, elle s'ouvre autour de lui.
  // Le cœur du mur et ce que son image couvre au nord : bloqué, sans dessin à lui.
  motif("marsh_rampart", { type: "mur", nom: "rempart" });
  // Le reste de l'enceinte (lot 5, tâche 34 ; art/pieces/marsh_walls.py) : la colonne du dedans, face d'un mur du nord
  // vue de la ville (son pied sec sur le pavé ; quatre tirages, le dernier un rapiéçage, relecture du lot 5) ; le
  // dessus seul d'un mur, relevé de 3 cases, dont le nom dit les bords qui donnent sur le fossé (moat) ou la ville
  // (town) ; ceux de l'est sont les miroirs de ceux de l'ouest (retourne).
  motif("marsh_curtain_inner_00", { type: "mur", nom: "courtine", dessins: ["marsh_curtain_inner_00_0", "marsh_curtain_inner_00_0", "marsh_curtain_inner_00_1", "marsh_curtain_inner_00_2", "marsh_curtain_inner_00_3"], pos: [0.5, 1], miroir: false, percee: true });
  motif("marsh_curtain_inner_01", { type: "mur", nom: "courtine", dessins: ["marsh_curtain_inner_01_0", "marsh_curtain_inner_01_0", "marsh_curtain_inner_01_1", "marsh_curtain_inner_01_2", "marsh_curtain_inner_01_3"], pos: [0.5, 1], miroir: false, percee: true });
  motif("marsh_curtain_inner_10", { type: "mur", nom: "courtine", dessins: ["marsh_curtain_inner_10_0", "marsh_curtain_inner_10_0", "marsh_curtain_inner_10_1", "marsh_curtain_inner_10_2", "marsh_curtain_inner_10_3"], pos: [0.5, 1], miroir: false, percee: true });
  motif("marsh_curtain_inner_11", { type: "mur", nom: "courtine", dessins: ["marsh_curtain_inner_11_0", "marsh_curtain_inner_11_0", "marsh_curtain_inner_11_1", "marsh_curtain_inner_11_2", "marsh_curtain_inner_11_3"], pos: [0.5, 1], miroir: false, percee: true });
  // Les colonnes des coudes des redans (tâche 34) : leur dessus continue le chemin de ronde du mur qui arrive du nord.
  motif("marsh_curtain_inner_corner_nw", { type: "mur", nom: "courtine", dessins: ["marsh_curtain_inner_corner_nw"], pos: [0.5, 1], miroir: false, percee: true });
  motif("marsh_curtain_inner_corner_ne", { type: "mur", nom: "courtine", dessins: ["marsh_curtain_inner_corner_ne"], pos: [0.5, 1], miroir: false, percee: true });
  motif("marsh_curtain_inner_lip_e", { type: "mur", nom: "courtine", dessins: ["marsh_curtain_inner_lip_e"], pos: [0.5, 1], miroir: false, percee: true });
  motif("marsh_curtain_inner_lip_w", { type: "mur", nom: "courtine", dessins: ["marsh_curtain_inner_lip_w"], pos: [0.5, 1], miroir: false, percee: true });
  motif("marsh_wall_top_moat_w", { type: "mur", nom: "chemin de ronde", dessins: ["marsh_wall_top_moat"], pos: [0.5, 1], miroir: false, haut: 3, ombre: false, percee: true });
  motif("marsh_wall_top_moat_e", { type: "mur", nom: "chemin de ronde", dessins: ["marsh_wall_top_moat"], pos: [0.5, 1], miroir: false, retourne: true, haut: 3, ombre: false, percee: true });
  motif("marsh_wall_top_town_w", { type: "mur", nom: "chemin de ronde", dessins: ["marsh_wall_top_town"], pos: [0.5, 1], miroir: false, haut: 3, ombre: false, percee: true });
  motif("marsh_wall_top_town_e", { type: "mur", nom: "chemin de ronde", dessins: ["marsh_wall_top_town"], pos: [0.5, 1], miroir: false, retourne: true, haut: 3, ombre: false, percee: true });
  motif("marsh_wall_top_town_n", { type: "mur", nom: "chemin de ronde", dessins: ["marsh_wall_top_town_n"], pos: [0.5, 1], miroir: false, haut: 3, ombre: false, percee: true });
  motif("marsh_wall_top_town_nw", { type: "mur", nom: "chemin de ronde", dessins: ["marsh_wall_top_town_nw"], pos: [0.5, 1], miroir: false, haut: 3, ombre: false, percee: true });
  motif("marsh_wall_top_town_ne", { type: "mur", nom: "chemin de ronde", dessins: ["marsh_wall_top_town_nw"], pos: [0.5, 1], miroir: false, retourne: true, haut: 3, ombre: false, percee: true });
  motif("marsh_wall_top_moat_corner_sw", { type: "mur", nom: "chemin de ronde", dessins: ["marsh_wall_top_moat_corner"], pos: [0.5, 1], miroir: false, haut: 3, ombre: false, percee: true });
  motif("marsh_wall_top_moat_corner_se", { type: "mur", nom: "chemin de ronde", dessins: ["marsh_wall_top_moat_corner"], pos: [0.5, 1], miroir: false, retourne: true, haut: 3, ombre: false, percee: true });
  // Les coins du nord des angles saillants sans tour (D29) : le coin du fossé, ses voisines du côté ville du mur,
  // retournées à l'ouest comme ce côté-là du mur.
  motif("marsh_wall_top_moat_nw", { type: "mur", nom: "chemin de ronde", dessins: ["marsh_wall_top_moat_nw"], pos: [0.5, 1], miroir: false, haut: 3, ombre: false, percee: true });
  motif("marsh_wall_top_moat_ne", { type: "mur", nom: "chemin de ronde", dessins: ["marsh_wall_top_moat_nw"], pos: [0.5, 1], miroir: false, retourne: true, haut: 3, ombre: false, percee: true });
  motif("marsh_wall_top_moat_n_w", { type: "mur", nom: "chemin de ronde", dessins: ["marsh_wall_top_moat_n"], pos: [0.5, 1], miroir: false, retourne: true, haut: 3, ombre: false, percee: true });
  motif("marsh_wall_top_moat_n_e", { type: "mur", nom: "chemin de ronde", dessins: ["marsh_wall_top_moat_n"], pos: [0.5, 1], miroir: false, haut: 3, ombre: false, percee: true });
  motif("marsh_wall_top_town_corner_se", { type: "mur", nom: "chemin de ronde", dessins: ["marsh_wall_top_town_corner"], pos: [0.5, 1], miroir: false, retourne: true, haut: 3, ombre: false, percee: true });
  motif("marsh_wall_top_town_corner_sw", { type: "mur", nom: "chemin de ronde", dessins: ["marsh_wall_top_town_corner"], pos: [0.5, 1], miroir: false, haut: 3, ombre: false, percee: true });
  // L'habillage des faces (D29, tâche 40 ; art/pieces/marsh_wall_dressing.py), posé par le générateur
  // (art/maps/wall_dressing.py) sur la case devant une colonne de courtine : les nappes de lierre de 1, 2 et 3 colonnes,
  // les fissures sur les joints. Le pied de l'image au pied de la face (pos y 0,002 : le haut de la case de devant, un
  // rien plus bas, dessiné juste après la colonne). Une pièce garde le type de sa case : « _eau » sur le fossé, « _sol »
  // sur le talus ; la fissure du fossé suit l'appareil de la courtine, celle du talus celui de la face de la ville.
  motif("marsh_wall_ivy_1_eau", { type: "eau_calme", nom: "lierre", dessins: ["marsh_wall_ivy_1_0", "marsh_wall_ivy_1_1"], pos: [0.5, 0.002], miroir: false, ombre: false, percee: true });
  motif("marsh_wall_ivy_1_sol", { type: "sol", nom: "lierre", dessins: ["marsh_wall_ivy_1_0", "marsh_wall_ivy_1_1"], pos: [0.5, 0.002], miroir: false, ombre: false, percee: true });
  motif("marsh_wall_ivy_2_eau", { type: "eau_calme", nom: "lierre", dessins: ["marsh_wall_ivy_2_0", "marsh_wall_ivy_2_1"], pos: [0.5, 0.002], miroir: false, ombre: false, percee: true });
  motif("marsh_wall_ivy_2_sol", { type: "sol", nom: "lierre", dessins: ["marsh_wall_ivy_2_0", "marsh_wall_ivy_2_1"], pos: [0.5, 0.002], miroir: false, ombre: false, percee: true });
  motif("marsh_wall_ivy_3_eau", { type: "eau_calme", nom: "lierre", dessins: ["marsh_wall_ivy_3_0", "marsh_wall_ivy_3_1"], pos: [0.5, 0.002], miroir: false, ombre: false, percee: true });
  motif("marsh_wall_ivy_3_sol", { type: "sol", nom: "lierre", dessins: ["marsh_wall_ivy_3_0", "marsh_wall_ivy_3_1"], pos: [0.5, 0.002], miroir: false, ombre: false, percee: true });
  motif("marsh_wall_crack_eau", { type: "eau_calme", nom: "fissure", dessins: ["marsh_wall_crack_outer_0", "marsh_wall_crack_outer_1", "marsh_wall_crack_outer_2"], pos: [0.5, 0.002], miroir: false, ombre: false, percee: true });
  motif("marsh_wall_crack_sol", { type: "sol", nom: "fissure", dessins: ["marsh_wall_crack_inner_0", "marsh_wall_crack_inner_1", "marsh_wall_crack_inner_2"], pos: [0.5, 0.002], miroir: false, ombre: false, percee: true });
  // Une tour se pose sur la case de son pied, au bas de son disque ; pos est la place du pied dans la case (le centre
  // d'une tour d'angle tombe sur un coin de case, celui d'une tour de porte à 0,4 case du bord : art/maps/terrain.py).
  // Une tour d'angle (une par coin, D29) est portée par la case au nord de son pied (art/maps/ramparts.py) : pos y entre 1 et 2.
  motif("marsh_tower_corner", { type: "mur", nom: "tour d'angle", dessins: ["marsh_tower_corner", "marsh_tower_corner_2"], pos: [0, 1.2], miroir: false, percee: true });
  // D30 : deux dessins par sorte de tour ; la tour de l'est ou du sud d'une porte prend le second : deux tours d'une
  // porte ne sont plus jumelles.
  motif("marsh_tower_gate_w", { type: "mur", nom: "tour de porte", dessins: ["marsh_tower_gate"], pos: [0.4, 0.6], miroir: false, percee: true });
  motif("marsh_tower_gate_e", { type: "mur", nom: "tour de porte", dessins: ["marsh_tower_gate_2"], pos: [0.6, 0.6], miroir: false, percee: true });
  // Les mêmes au pied sur le pavé (la porte du nord) : sans la vase du fossé (relecture du lot 5, art/maps/ramparts.py).
  motif("marsh_tower_gate_w_dry", { type: "mur", nom: "tour de porte", dessins: ["marsh_tower_gate_dry"], pos: [0.4, 0.6], miroir: false, percee: true });
  motif("marsh_tower_gate_e_dry", { type: "mur", nom: "tour de porte", dessins: ["marsh_tower_gate_dry_2"], pos: [0.6, 0.6], miroir: false, percee: true });
  // Les tours d'une porte de l'ouest ou de l'est (tâche 35), au nord et au sud de son passage : leur pied tombe sur le
  // mur, elles sont posées sur la case au nord de lui, comme une tour d'angle (art/maps/ramparts.py).
  motif("marsh_tower_gate_n", { type: "mur", nom: "tour de porte", dessins: ["marsh_tower_gate"], pos: [0, 2], miroir: false, percee: true });
  motif("marsh_tower_gate_s", { type: "mur", nom: "tour de porte", dessins: ["marsh_tower_gate_2"], pos: [0, 1.2], miroir: false, percee: true });
  // La porte, sur la dernière case de son passage, qu'on traverse : le héros passe sous l'arche, le haut de la porte se
  // dessine par-dessus lui. Puis le pont de pierre et son parapet.
  motif("marsh_gate_south", { type: "sol", nom: "porte du Marais", dessins: ["marsh_gate_south"], pos: [0, 1], miroir: false, percee: true });
  // La porte du nord vue de la ville (tâche 35), sur la case ouest du rang sud de son passage : son pied au milieu.
  motif("marsh_gate_north", { type: "sol", nom: "porte du nord", dessins: ["marsh_gate_north"], pos: [1, 1], miroir: false, percee: true });
  motif("marsh_stone_bridge", { type: "pont", nom: "pont de pierre", pont: { tuile: "marsh_stone_bridge", rambarde: "marsh_stone_bridge_rail", h: 1.1 } });
  // Les seize bâtiments de la ville (lot 6, D31 ; art/pieces/marsh_houses.py), chacun par sa fiche : son dessin,
  // ses lampes (dans sa pièce, PIECE_LAMPS). Le générateur les pose sur leur emprise du plan (art/maps/town.py).
  batiment("marsh_house_minot", { dessin: "marsh_house_minot" });
  batiment("marsh_house_epicerie", { dessin: "marsh_house_epicerie" });
  batiment("marsh_house_mairie", { dessin: "marsh_house_mairie" });
  batiment("marsh_house_estaminet", { dessin: "marsh_house_estaminet" });
  batiment("marsh_house_poste", { dessin: "marsh_house_poste" });
  batiment("marsh_house_herboristerie", { dessin: "marsh_house_herboristerie" });
  batiment("marsh_house_quinquin", { dessin: "marsh_house_quinquin" });
  batiment("marsh_house_atelier", { dessin: "marsh_house_atelier" });
  batiment("marsh_house_habitant", { dessin: "marsh_house_habitant" });
  batiment("marsh_house_refuge", { dessin: "marsh_house_refuge" });
  batiment("marsh_house_fumoir", { dessin: "marsh_house_fumoir" });
  batiment("marsh_house_maraicher", { dessin: "marsh_house_maraicher" });
  batiment("marsh_house_chantier", { dessin: "marsh_house_chantier" });
  batiment("marsh_house_chapelle", { dessin: "marsh_house_chapelle" });
  batiment("marsh_house_ecole", { dessin: "marsh_house_ecole" });
  batiment("marsh_house_boulangerie", { dessin: "marsh_house_boulangerie" });
  // Les petites constructions et les repères des lieux (lot 7, D32 ; art/pieces/marsh_mills*.py, marsh_cabins*.py,
  // marsh_landmarks*.py) : leurs emprises sont celles du plan (CONSTRUCTION_PIECES) ; leurs ailes et leurs roues
  // tournent (PIECE_TURNS, src/app/ambiance.js).
  batiment("marsh_mill_post", { dessin: "marsh_mill_post" });
  batiment("marsh_mill_pump", { dessin: "marsh_mill_pump" });
  batiment("marsh_mill_water", { dessin: "marsh_mill_water" });
  batiment("marsh_cabin_fisher", { dessin: "marsh_cabin_fisher" });
  batiment("marsh_cabin_ferry", { dessin: "marsh_cabin_ferry" });
  batiment("marsh_cabin_keeper", { dessin: "marsh_cabin_keeper" });
  batiment("marsh_cabin_ruin", { dessin: "marsh_cabin_ruin" });
  batiment("marsh_cabin_mud", { dessin: "marsh_cabin_mud" });
  batiment("marsh_shelter_brick", { dessin: "marsh_shelter_brick" });
  batiment("marsh_shelter_planks", { dessin: "marsh_shelter_planks" });
  batiment("marsh_observatory", { dessin: "marsh_observatory" });
  batiment("marsh_washhouse", { dessin: "marsh_washhouse" });
  // Le grand arbre (D58) : ses couches de feuillage se posent au même pied que lui, chacune prend le vent à son rythme
  // (vent, phase, revers : comme un décor ; bas : le vent et la phase du bas de l'image, un rameau pleureur bouge du bout ;
  // derriere : sous le tronc). percee : il s'ouvre autour du héros qu'il cache. feuillu : src/app/great_tree.js l'anime.
  batiment("marsh_great_tree", { dessin: "marsh_great_tree", percee: true, feuillu: true, couches: [
    { dessin: "marsh_great_tree_back", vent: 0.1, phase: 0.4, revers: 0.25, derriere: true },
    { dessin: "marsh_great_tree_veil_w", vent: 0.2, phase: 1.1, bas: [3.6, 2.3], revers: 0.5 },
    { dessin: "marsh_great_tree_veil_e", vent: 0.2, phase: 2.6, bas: [3.6, 3.9], revers: 0.5 },
    { dessin: "marsh_great_tree_crown_w", vent: 0.22, phase: 1.1, revers: 0.35 },
    { dessin: "marsh_great_tree_crown_e", vent: 0.22, phase: 2.6, revers: 0.35 },
    { dessin: "marsh_great_tree_crown", vent: 0.17, phase: 0, revers: 0.35 }] });
  batiment("marsh_flower_arbor", { dessin: "marsh_flower_arbor" });
  batiment("marsh_heronry", { dessin: "marsh_heronry" });
