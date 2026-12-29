  // src/tilesets/house_interior.js
  // Le jeu de tuiles « Intérieur de maison du Nord » (lot 4, D15) : les sols et les murs des pièces, réutilisables
  // par toutes les maisons du chapitre 1. Une carte d'intérieur (src/biomes/) nomme ici son sol (la lettre du
  // plancher) et son mur (la lettre des cloisons) ; le moteur pose un carreau du sol tiré au hasard de la case,
  // le `seuil` sous la porte, et l'une des `faces` du mur au fond de la pièce (src/rendu/pose.js). Les dessins sont
  // des pièces de art/pieces/interior_room.py.
  // Les meubles se posent sur la carte par leur nom de pièce (genre « meuble », emprise l × h ; `mural` : accroché
  // au mur du fond, sans ombre au sol ; genre « tapis » : à plat, on marche dessus) :
  //   art/pieces/interior_furniture.py — shop_counter 3×1, shop_shelves_a et _b 2×1, grain_sacks 1×1,
  //     fireplace 2×1 (sa flamme est une lampe), dining_table 3×1, dresser 2×1, quilt_bed 1×2, stone_stair 2×2,
  //     logbook_desk 2×1, oil_cans 1×1, cot 1×2 ;
  //   art/pieces/workshop_furniture.py — workbench 3×1, scrap_pile 2×1, anvil 1×1, creature_basket 1×1,
  //     water_tub 2×1, hay_bale 1×1, medicine_cabinet 1×1, stool 1×1, crate_stack 1×1, potted_hydrangea 1×1 ;
  //     tapis : oval_rug 3×2, runner_rug 1×3 ;
  //   art/pieces/interior_room.py, muraux sur la rangée du mur — wall_window 1×1, wall_shelf 2×1, wall_chart 1×1,
  //     wall_painting 1×1, wall_tools 2×1.

  // Les sols : leurs carreaux se raccordent entre eux dans n'importe quel ordre.
  motif("oak_floor", { couche: "sol", type: "sol", nom: "parquet de chêne", carreaux: ["oak_floor_a", "oak_floor_b", "oak_floor_c", "oak_floor_d"], seuil: "oak_floor_mat" });
  motif("terracotta_floor", { couche: "sol", type: "sol", nom: "tomettes", carreaux: ["terracotta_floor_a", "terracotta_floor_b", "terracotta_floor_c", "terracotta_floor_d"], seuil: "terracotta_floor_mat" });
  motif("flagstone_floor", { couche: "sol", type: "sol", nom: "dalles de pierre", carreaux: ["flagstone_floor_a", "flagstone_floor_b", "flagstone_floor_c", "flagstone_floor_d"], seuil: "flagstone_floor_mat" });
  // Les sols du marais (lot 6, D31 ; art/pieces/marsh_interior_room.py).
  motif("herringbone_floor", { couche: "sol", type: "sol", nom: "parquet en point de Hongrie", carreaux: ["herringbone_floor_a", "herringbone_floor_b", "herringbone_floor_c", "herringbone_floor_d"], seuil: "herringbone_floor_mat" });
  motif("checker_floor", { couche: "sol", type: "sol", nom: "damier noir et blanc", carreaux: ["checker_floor_a", "checker_floor_b", "checker_floor_c", "checker_floor_d"], seuil: "checker_floor_mat" });
  motif("cement_tile_floor", { couche: "sol", type: "sol", nom: "carreaux de ciment", carreaux: ["cement_tile_floor_a", "cement_tile_floor_b", "cement_tile_floor_c", "cement_tile_floor_d"], seuil: "cement_tile_floor_mat" });
  motif("pine_plank_floor", { couche: "sol", type: "sol", nom: "planches de sapin", carreaux: ["pine_plank_floor_a", "pine_plank_floor_b", "pine_plank_floor_c", "pine_plank_floor_d"], seuil: "pine_plank_floor_mat" });
  motif("brick_floor", { couche: "sol", type: "sol", nom: "briques en épi", carreaux: ["brick_floor_a", "brick_floor_b", "brick_floor_c", "brick_floor_d"], seuil: "brick_floor_mat" });
  motif("hex_tomette_floor", { couche: "sol", type: "sol", nom: "tomettes hexagonales", carreaux: ["hex_tomette_floor_a", "hex_tomette_floor_b", "hex_tomette_floor_c", "hex_tomette_floor_d"], seuil: "hex_tomette_floor_mat" });

  // Les murs : ils bloquent ; le fond de la pièce montre l'une de leurs faces, les côtés et le devant leur dessus
  // (D31, src/rendu/pose.js).
  motif("plaster_wall", { couche: "sol", type: "mur", nom: "mur blanchi à la chaux", faces: ["plaster_wall_a", "plaster_wall_b", "plaster_wall_c"], dessus: "plaster_wall_cap" });
  motif("faience_wall", { couche: "sol", type: "mur", nom: "mur de faïence", faces: ["faience_wall_a", "faience_wall_b", "faience_wall_c"], dessus: "faience_wall_cap" });
  motif("brick_wall", { couche: "sol", type: "mur", nom: "mur de briques", faces: ["brick_wall_a", "brick_wall_b", "brick_wall_c"], dessus: "brick_wall_cap" });
  motif("stone_wall", { couche: "sol", type: "mur", nom: "mur de pierre", faces: ["stone_wall_a", "stone_wall_b", "stone_wall_c"], dessus: "stone_wall_cap" });
  // Les murs du marais (lot 6, D31 ; art/pieces/marsh_interior_room_2.py) : leur face fait 2,5 cases de haut.
  motif("panelled_wall", { couche: "sol", type: "mur", nom: "lambris vert", faces: ["panelled_wall_a", "panelled_wall_b", "panelled_wall_c"], dessus: "panelled_wall_cap" });
  motif("wallpaper_wall", { couche: "sol", type: "mur", nom: "papier peint à fleurs", faces: ["wallpaper_wall_a", "wallpaper_wall_b", "wallpaper_wall_c"], dessus: "wallpaper_wall_cap" });
  motif("ochre_wall", { couche: "sol", type: "mur", nom: "enduit ocre", faces: ["ochre_wall_a", "ochre_wall_b", "ochre_wall_c"], dessus: "ochre_wall_cap" });
  motif("tiled_wall", { couche: "sol", type: "mur", nom: "carreaux bleus et blancs", faces: ["tiled_wall_a", "tiled_wall_b", "tiled_wall_c"], dessus: "tiled_wall_cap" });
  motif("whitebrick_wall", { couche: "sol", type: "mur", nom: "brique blanchie", faces: ["whitebrick_wall_a", "whitebrick_wall_b", "whitebrick_wall_c"], dessus: "whitebrick_wall_cap" });
  motif("timber_wall", { couche: "sol", type: "mur", nom: "colombages", faces: ["timber_wall_a", "timber_wall_b", "timber_wall_c"], dessus: "timber_wall_cap" });
  // Le dedans du grand arbre (D58 ; art/pieces/marsh_tree_room.py) : le bois de cœur et la paroi.
  motif("heartwood_floor", { couche: "sol", type: "sol", nom: "bois de cœur", carreaux: ["heartwood_floor_a", "heartwood_floor_b", "heartwood_floor_c", "heartwood_floor_d"], seuil: "heartwood_floor_mat" });
  motif("bark_wall", { couche: "sol", type: "mur", nom: "paroi du grand arbre", faces: ["bark_wall_a", "bark_wall_b", "bark_wall_c"], dessus: "bark_wall_cap" });
