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

  // Les murs : ils bloquent ; le fond de la pièce montre l'une de leurs faces.
  motif("plaster_wall", { couche: "sol", type: "mur", nom: "mur blanchi à la chaux", faces: ["plaster_wall_a", "plaster_wall_b", "plaster_wall_c"] });
  motif("faience_wall", { couche: "sol", type: "mur", nom: "mur de faïence", faces: ["faience_wall_a", "faience_wall_b", "faience_wall_c"] });
  motif("brick_wall", { couche: "sol", type: "mur", nom: "mur de briques", faces: ["brick_wall_a", "brick_wall_b", "brick_wall_c"] });
  motif("stone_wall", { couche: "sol", type: "mur", nom: "mur de pierre", faces: ["stone_wall_a", "stone_wall_b", "stone_wall_c"] });
