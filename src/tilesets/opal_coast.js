  // src/tilesets/opal_coast.js
  // Le jeu de tuiles « Côte d'Opale » (D15) : le catalogue des sols, des décors et des bâtiments que posent les
  // cartes du chapitre 1. Une carte (src/biomes/) ne dessine rien : elle nomme ce qui est ici. Les dessins sont
  // des pièces de art/pieces/ (opal_ground.py, opal_cliff.py, opal_plants.py, opal_shore.py, cobble_square.py,
  // houses.py, opal_lighthouse.py, opal_trees.py, opal_pier.py, market.py…) ; chaque élément porte ici ses propriétés : ce qui bloque (son type), le vent, les
  // semis, la lumière. Finition : la référence est Sea of Stars (couleurs franches, détail), jamais ses dessins.

  // Les sols peints, du plus bas au plus haut : chacun recouvre le bord de ceux d'avant (ORDRE_TERRAINS).
  // coins : deux matières mêlées de case en case au hasard, 16 carreaux pleins (art/piece_index.py).
  // Le sable, avec ses coquillages, ses galets, ses étoiles de mer et ses laisses d'algues semés au hasard.
  paintedTerrain("opal_sand", { nom: "sable", type: "sable", coins: true,
    semis: { p: 0.2, noms: ["opal_shell_cockle", "opal_shell_mussel", "opal_shell_whelk", "opal_pebbles", "opal_starfish", "opal_wrack", "opal_shell_cockle", "opal_pebbles"] } });
  // La falaise de craie : elle bloque, et ses carreaux dessinent eux-mêmes sa face, son pied et leur ombre.
  paintedTerrain("opal_rock", { nom: "falaise de craie", type: "mur", falaise: true, coins: true, bords: true });
  paintedTerrain("opal_path", { nom: "chemin de terre", coins: true });
  // L'herbe recouvre le bord du chemin : ses brins débordent dessus.
  paintedTerrain("opal_grass", { nom: "herbe", coins: true,
    semis: { p: 0.24, noms: ["opal_daisies", "opal_clover", "opal_thrift", "opal_buttercups", "opal_daisies"], vent: 0.8 } });
  // La place pavée (lot 2) : ses pavés portent leur propre liseré d'herbe.
  paintedTerrain("cobble_square", { nom: "pavé de grès" });

  // Les décors : les herbes hautes du plateau, l'oyat des dunes (des touffes ; pièces à relief, donc jamais en
  // miroir), l'escalier taillé dans la craie.
  motif("opal_tall_grass", { type: "herbe_haute", nom: "herbe haute", touffes: ["opal_tuft_a", "opal_tuft_b"], miroirTouffes: false });
  motif("opal_marram", { type: "herbe_haute", nom: "oyat", touffes: ["opal_marram_a", "opal_marram_b"], ventTouffes: 2.3, miroirTouffes: false });
  motif("opal_stairs", { type: "escalier", nom: "escalier", tuileSur: "opal_stairs" });
  // Les arbres couchés par le vent du large (art/pieces/opal_trees.py) : ils bloquent, bougent au vent, et leur
  // lumière vient du nord-ouest, donc jamais en miroir. Ils bordent aussi la carte (hors du biome).
  motif("opal_tree", { type: "mur", nom: "arbre", dessins: ["opal_tree_a", "opal_tree_b", "opal_tree_c"], vent: 0.8, miroir: false });
  // L'argousier des dunes, épineux, chargé de baies orange.
  motif("opal_buckthorn", { type: "mur", nom: "argousier", dessins: ["opal_buckthorn"], pos: [0.5, 0.95], vent: 0.5, miroir: false });
  // Le ponton (art/pieces/opal_pier.py), du nord au sud : une planche par case et sa rambarde le long de chaque bord
  // (rendu/pose.js) ; on y marche au-dessus de l'eau.
  motif("opal_pier", { type: "pont", nom: "ponton", pont: { tuile: "opal_pier", rambarde: "opal_pier_rail", h: 1.1 } });

  // Les bâtiments, chacun par sa fiche : son dessin (une pièce), ses lampes (dans sa pièce, PIECE_LAMPS).
  batiment("house_epicerie", { dessin: "house_epicerie" });
  batiment("house_mairie", { dessin: "house_mairie" });
  batiment("house_maison_jaune", { dessin: "house_maison_jaune" });
  batiment("house_maison_bleue", { dessin: "house_maison_bleue" });
  batiment("house_maisonnette", { dessin: "house_maisonnette" });
  batiment("house_atelier", { dessin: "house_atelier" });
  batiment("house_refuge", { dessin: "house_refuge" });
  batiment("house_maison_blanche_est", { dessin: "house_maison_blanche_est" });
  batiment("house_maison_rouge", { dessin: "house_maison_rouge" });
  batiment("house_maison_sud_est", { dessin: "house_maison_sud_est" });
  batiment("house_maison_gardien", { dessin: "house_maison_gardien" });
  batiment("lighthouse", { dessin: "lighthouse" });

