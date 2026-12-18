  // src/tilesets/marsh.js
  // Le jeu de tuiles du marais audomarois (D15, D19). Ses dessins sont des pièces de art/pieces/ : les prairies
  // (marsh_meadows.py), la gadoue et la berge (marsh_mud.py), les terres (marsh_earth.py), les sols humides
  // (marsh_wetland.py), les pavages de la ville (marsh_paving.py), les briques, dalles et planches (marsh_built.py).
  // Ses sols sont à parité (D20) : jamais deux carreaux pleins pareils côte à côte.
  // Une humeur (D20) est une variante d'un sol posée par plaques sur lui : le sol de base est peint dessous sans bord,
  // l'humeur s'y fond, sans liseré ni ombre. Son sol de base est écrit dans sa pièce (mood_of, art/pieces/) et lu dans
  // l'index (src/biomes/registre.js) ; elle est déclarée juste après lui : gadoue craquelée, chemin herbu, pavé herbu
  // (le long des murs, tâche 36), dalles, prairies fleurie et fauchée, pâture.

  // Les sols peints, du plus bas au plus haut : chacun recouvre le bord de ceux d'avant (ORDRE_TERRAINS).
  // La gadoue est le fond du biome (src/biomes/marsh.js) : sous toute la terre ferme, sa frange paraît au bord de l'eau.
  paintedTerrain("marsh_mud", { nom: "gadoue", coins: true });
  paintedTerrain("marsh_cracked_mud", { nom: "gadoue craquelée", coins: true });
  paintedTerrain("marsh_bank", { nom: "berge", coins: true, semis: { p: 0.12, noms: ["marsh_marigold", "marsh_marigold", "marsh_cuckooflower"], vent: 0.5 } });
  paintedTerrain("marsh_reed_ground", { nom: "sol de roselière", coins: true, semis: { p: 0.1, noms: ["marsh_marigold"], vent: 0.5 } });
  paintedTerrain("marsh_path", { nom: "chemin de terre", coins: true });
  paintedTerrain("marsh_track", { nom: "chemin herbu", coins: true });
  paintedTerrain("marsh_wall_walk", { nom: "chemin de ronde", coins: true });
  // Les pavages de la ville : les cours, puis les rues par-dessus, puis la place, bordée de briques.
  paintedTerrain("marsh_yard", { nom: "cour pavée", coins: true });
  paintedTerrain("marsh_weedy_yard", { nom: "pavé herbu", coins: true, semis: { p: 0.4, noms: ["marsh_joint_grass_a", "marsh_joint_grass_b"], vent: 0.4 } });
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
  paintedTerrain("marsh_garden_soil", { nom: "terre de potager", coins: true });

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
  // La flore du marais (lot 4 ; cahier, « La faune et la flore » ; art/pieces/marsh_plants.py, marsh_banks.py,
  // marsh_trees.py). Le générateur la pose case par case (D22, art/maps/flora.py) ; le type de chaque végétal est son
  // rôle : sur l'eau (eau_calme : la case reste de l'eau), bloque (mur), se traverse (herbe_haute). Le populage et la
  // cardamine sont semés dans les sols (berge, sol de roselière, prairie humide, ci-dessus).
  // Sur l'eau : les nénuphars et la morène à plat sur l'eau, la sagittaire et le butome debout dans l'eau.
  motif("marsh_white_lily", { type: "eau_calme", nom: "nénuphars blancs", tuileSur: ["marsh_white_lily_a", "marsh_white_lily_b"], deTravers: true });
  motif("marsh_yellow_lily", { type: "eau_calme", nom: "nénuphars jaunes", tuileSur: ["marsh_yellow_lily_a", "marsh_yellow_lily_b"], deTravers: true });
  motif("marsh_frogbit", { type: "eau_calme", nom: "morène", tuileSur: ["marsh_frogbit_a", "marsh_frogbit_b"], deTravers: true });
  motif("marsh_arrowhead", { type: "eau_calme", nom: "sagittaire", dessins: ["marsh_arrowhead"], vent: 0.5 });
  motif("marsh_flowering_rush", { type: "eau_calme", nom: "butome en ombelle", dessins: ["marsh_flowering_rush"], vent: 0.9 });
  // La roselière : des roseaux, et par massifs les massettes, les iris, les rubaniers, les touradons de laîche.
  motif("marsh_reeds", { type: "mur", nom: "roselière", touffes: ["marsh_reed_a", "marsh_reed_b", "marsh_reed_c"], ventTouffes: 2.3, miroirTouffes: false, bordsDefaits: true });
  motif("marsh_bulrush", { type: "mur", nom: "massettes", dessins: ["marsh_bulrush"], vent: 1.2 });
  motif("marsh_iris", { type: "mur", nom: "iris des marais", dessins: ["marsh_iris_a", "marsh_iris_b"], vent: 0.9 });
  motif("marsh_bur_reed", { type: "mur", nom: "rubanier", dessins: ["marsh_bur_reed"], vent: 1 });
  motif("marsh_tussock", { type: "mur", nom: "touradon de laîche", dessins: ["marsh_tussock"], vent: 0.6 });
  // Ce qui se traverse : le jonc épars de la berge, l'herbe haute (la canche cespiteuse) de la prairie.
  motif("marsh_soft_rush", { type: "herbe_haute", nom: "jonc épars", touffes: ["marsh_soft_rush_a", "marsh_soft_rush_b"], miroirTouffes: false });
  motif("marsh_tall_grass", { type: "herbe_haute", nom: "herbe haute", touffes: ["marsh_tall_grass_a", "marsh_tall_grass_b"], miroirTouffes: false });
  // Les hautes fleurs de la berge, et les arbres : le saule têtard le long des canaux, l'aulne et le saule cendré au bois.
  motif("marsh_loosestrife", { type: "mur", nom: "salicaire", dessins: ["marsh_loosestrife_a", "marsh_loosestrife_b"], vent: 1 });
  motif("marsh_meadowsweet", { type: "mur", nom: "reine-des-prés", dessins: ["marsh_meadowsweet_a", "marsh_meadowsweet_b"], vent: 1 });
  motif("marsh_hemp_agrimony", { type: "mur", nom: "eupatoire chanvrine", dessins: ["marsh_hemp_agrimony"], vent: 0.9 });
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
  // Chaque pièce dessinée du rempart est « percee » (D26) : quand elle cache le héros, elle s'ouvre autour de lui.
  // Le cœur du mur et ce que son image couvre au nord : bloqué, sans dessin à lui.
  motif("marsh_rampart", { type: "mur", nom: "rempart" });
  // Le reste de l'enceinte (lot 5, tâche 34 ; art/pieces/marsh_walls.py) : la colonne du dedans, face d'un mur du nord
  // vue de la ville (son pied sec sur le pavé) ; le dessus seul d'un mur, relevé de 3 cases, dont le nom dit les bords
  // qui donnent sur le fossé (moat) ou la ville (town) ; ceux de l'est sont les miroirs de ceux de l'ouest (retourne).
  motif("marsh_curtain_inner_00", { type: "mur", nom: "courtine", dessins: ["marsh_curtain_inner_00_0", "marsh_curtain_inner_00_0", "marsh_curtain_inner_00_1", "marsh_curtain_inner_00_2"], pos: [0.5, 1], miroir: false, percee: true });
  motif("marsh_curtain_inner_01", { type: "mur", nom: "courtine", dessins: ["marsh_curtain_inner_01_0", "marsh_curtain_inner_01_0", "marsh_curtain_inner_01_1", "marsh_curtain_inner_01_2"], pos: [0.5, 1], miroir: false, percee: true });
  motif("marsh_curtain_inner_10", { type: "mur", nom: "courtine", dessins: ["marsh_curtain_inner_10_0", "marsh_curtain_inner_10_0", "marsh_curtain_inner_10_1", "marsh_curtain_inner_10_2"], pos: [0.5, 1], miroir: false, percee: true });
  motif("marsh_curtain_inner_11", { type: "mur", nom: "courtine", dessins: ["marsh_curtain_inner_11_0", "marsh_curtain_inner_11_0", "marsh_curtain_inner_11_1", "marsh_curtain_inner_11_2"], pos: [0.5, 1], miroir: false, percee: true });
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
  // Une tour se pose sur la case de son pied, au bas de son disque ; pos est la place du pied dans la case (le centre
  // d'une tour d'angle tombe sur un coin de case, celui d'une tour de porte à 0,4 case du bord : art/maps/terrain.py).
  // Une tour d'angle ou de redan est portée par la case au nord de son pied (art/maps/ramparts.py) : pos y entre 1 et 2.
  motif("marsh_tower_corner", { type: "mur", nom: "tour d'angle", dessins: ["marsh_tower_corner"], pos: [0, 1.2], miroir: false, percee: true });
  motif("marsh_tower_redan", { type: "mur", nom: "tour de redan", dessins: ["marsh_tower_redan"], pos: [0, 1.7], miroir: false, percee: true });
  motif("marsh_tower_gate_w", { type: "mur", nom: "tour de porte", dessins: ["marsh_tower_gate"], pos: [0.4, 0.6], miroir: false, percee: true });
  motif("marsh_tower_gate_e", { type: "mur", nom: "tour de porte", dessins: ["marsh_tower_gate"], pos: [0.6, 0.6], miroir: false, percee: true });
  // Les tours d'une porte de l'ouest ou de l'est (tâche 35), au nord et au sud de son passage : leur pied tombe sur le
  // mur, elles sont posées sur la case au nord de lui, comme une tour d'angle (art/maps/ramparts.py).
  motif("marsh_tower_gate_n", { type: "mur", nom: "tour de porte", dessins: ["marsh_tower_gate"], pos: [0, 2], miroir: false, percee: true });
  motif("marsh_tower_gate_s", { type: "mur", nom: "tour de porte", dessins: ["marsh_tower_gate"], pos: [0, 1.2], miroir: false, percee: true });
  // La porte, sur la dernière case de son passage, qu'on traverse : le héros passe sous l'arche, le haut de la porte se
  // dessine par-dessus lui. Puis le pont de pierre et son parapet.
  motif("marsh_gate_south", { type: "sol", nom: "porte du Marais", dessins: ["marsh_gate_south"], pos: [0, 1], miroir: false, percee: true });
  // La porte du nord vue de la ville (tâche 35), sur la case ouest du rang sud de son passage : son pied au milieu.
  motif("marsh_gate_north", { type: "sol", nom: "porte du nord", dessins: ["marsh_gate_north"], pos: [1, 1], miroir: false, percee: true });
  motif("marsh_stone_bridge", { type: "pont", nom: "pont de pierre", pont: { tuile: "marsh_stone_bridge", rambarde: "marsh_stone_bridge_rail", h: 1.1 } });
