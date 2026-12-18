  // src/biomes/opal_coast.js
  // Le biome « Village Côte d'Opale » (D10, D12) : le village de la zone 02 du document BMC_Histoire_01_V05,
  // jouable en entier. Conception : docs/conception/2026-12-17-village-cote-opale.md. Finition : la référence est
  // Sea of Stars, le jeu : Rubis ; jamais leurs dessins ni leurs plans.
  // La grille du village a été relevée une fois sur le plan du document (× 2,2, la mer en bas) ; c'est elle la source
  // désormais, retouchée à la main ici. Un bâtiment porte le nom de sa pièce peinte (art/pieces/houses.py).
  biome({
    id: "opal_coast",
    nom: "Village Côte d'Opale",
    // Le jeu commençait ici (D10) ; il commence désormais au marais (D19), et l'Atelier mène ici.
    // Le jeu de tuiles du village (D15) : src/tilesets/opal_coast.js. Cette carte n'en dessine rien.
    fond: "opal_sand",
    hors: { sol: "opal_grass", decor: "opal_tree", etage: 4 },
    eau: { peu: "#5ccfc4", profond: "#1d5d8c", clarte: 0.8, ecume: 1 },
    feuilles: 20,
    cartes: [{
      id: "opal-coast-village",
      nom: "Village Côte d'Opale",
      // 62 × 58 cases. g, f : plateau ; p : chemin ; q : pavé de grès (la place) ; u, v : dunes ; C : falaise ;
      // E : escalier ; s : plage ; w : eau ; ~ : eau profonde ; | : ponton ; t : arbre ; a : argousier (lot 3).
      grille: [
        "fggggggggggggggggggggggggggfgggggggggggggggfguuuuvuuuuvuuvuuvu",
        "gggggggfggggggggggggggggggggggggggggggggggggggvuuuuvuuuuuvuuuu",
        "gggggtggggggggggggggggggggggggggggfggggtggtggfuuvuuuuvuuvuavuv",
        "gggggggggfgggggggggggggggfgggggggggggggggggggguvauuuuvuuuuvuuu",
        "pggggggtgggggggggggggggggggggggggggggggggggggguuuvuuvuuvuuuuvu",
        "pppgggggggggggggfggggggggggfggggfggggggggggtguvuuvuuuavuuvuvvu",
        "pppppggfgggggggggggggggfgggggggggggggggggggggvuuuuuvuuuuvuuuuu",
        "gpppppggggggggggggggggggggggggggggfggggggggggguuvuvuuvuuuuuuuv",
        "gggpppppggggggfgggggggggggggggfggggggggggfgggguvuuuuvuuuuuvuuu",
        "gggggpppppggggggggggggggggggggggggggggggggggguuuuvauuuuvuuuuvu",
        "ggggggpppppppppppgggggggggggggggfggggggggggguuvuvuuuuuvuauuvuu",
        "ggggggggppppppppppppggggggggggggggggggggtgguuvuuuuuvuuuuvuuuuu",
        "ggtggggggggppppppppppggggggggggggggggggfggguuuuvvuvuuvuuuuvuuv",
        "gggfggggggggggfgggpppppgggggggfgggggggggggguvuuauuuuvuuuuvvuuu",
        "ggggggggggggggggggggpqqqqqqqgggggggggggggtgvvuuuuvuuuavuuvuuvu",
        "gggggggggggggggggggqqqqqqqqqqggggggggfgggggvuuvuvuuvuuvuuupppp",
        "gfggggggggggfggggtgqqqqqqqqqqqgggggggggggggguvuuuuvuuuuupppppp",
        "gggtgggggggggggggggqqqqqqqqqqqqqqqqqqqqfgggguuuvuuvuuvuppppppp",
        "gggfgggggggggggggggqqqqqqqqqqqqqqqqqqqqpppgguuvuuuupppppppuuuu",
        "ggggggggggfggggggggqqqqqqqqqqqqqqqqqqqqpppppuuuupppppppppuuuvu",
        "gggggggggggggggggggqqqqqqqqqqqqqqggggfgppppppuuppppppppuvuuauu",
        "gfgggggggggggggggfqqqqqqqqqqqqqggggggggggpppppppppvuuuuuvuuuuv",
        "ggtggggggggggggggggqqqqqqqqqqqqggggggggggggpppppppuuvvuvuuvuuu",
        "ggggggggfggggggggggqqqqqqqqqqqqggggfggggtgggpppppppppuuauvuuuu",
        "gggggggggggggggggggqqqqqqqqqqqqgggggggggggggggppppppppvuuuuvuu",
        "gggggggggggggggggggqqqqqqqqqqqqgggggggggggfggguuvpppppppvuvvuu",
        "ggggggfggggggggggfgqqqqqqqqqqqgggfggggggggtgguuuuuvuppppppuuuv",
        "ggggggtggggggggggggqqqqqqqqqqqggggggggggggggfuuvuuuuvppppppppp",
        "ggggggggfggggggggggqqqqqqqqqqqggggggggggfgggguvuauuvuuuppppppp",
        "ggggtgggtgggggggggpqqqqqqqqqqqppgggggggggtggguuuvuuuuuvuuppppp",
        "ggggggggggggggggpppppqqqqqqqqqppppggggggggfggvuuuuuuavuuvuvuup",
        "ggggggfgggggggpppppppgfqqqgggggpppppggggggggvuuuuuvuuuuvuuuuuv",
        "ggggggggggggpppppppppgggggggggggppppppggCCCCCCCvuvuuvuuuuvuuvu",
        "ggggggggggppppppggpppggtfggtgfggggpCCEECCCCCCCCuuuuvuuvuuauuuu",
        "ggggfgggggppppggggpppggggggggggCCCCCCEECsssssssCvuuuuvvuuuuvuu",
        "ggggggggggppggggggpppgggggggCCCCCCCssssssssssssCCuvuuvuuuuvuuv",
        "gggggggggpppggtgggpppgggCCCCCCCsssssssssssssssssCCuuuuuvuuauvu",
        "ggfggggggpppggggggpppCCCCCCCsssssssssssssssssssssCCuvauuuvuuuu",
        "ggfggggggpppgfgggCCEECCCssssssssssssssssssssssssssCCuuuuvuuuuu",
        "ggggggggpppgggggCCCEEssssssssssssssssssssssssssssssCCvuuuuuvuu",
        "ggggggggpppgggCCCsssssssssssssssssssssssssssssswssssCCuuuuvuuv",
        "fggggggppppfgCCCssssssssssssssssssssssssssss|wwwwssssCCCCCCCCC",
        "ggggggppppgggCssssssssssssssssssssssssssssww|wwwwwssssCCCCCCCC",
        "gggggppppgggCssssssssssssssssssssssssswwwwww|ww~wwwsssssssssss",
        "ggggggpggfgCCsssssssssssssssssssssswwwwwwwww|~~~~wwwssssssssss",
        "ggggggggggCCssswwwwwwwsssssssswwwwwwwwwwww~~|~~~~~wwwsssssssss",
        "CCCCCCCCCCCsswwwwwwwwwwwww|wwwwwwwwwww~~~~~~|~~~~~~wwwssssssss",
        "CCCCCCCCCCwwwwwwwwwwwwwwww|wwwwwwww~~~~~~~~~|~~~~~~~wwwwwwwwww",
        "wwwwwwwwwwwwwww~~~~~~~wwww|www~~~~~~~~~~~~~~~~~~~~~~~wwwwwwwww",
        "wwwwwwwwwwwww~~~~~~~~~~~~~|~~~~~~~~~~~~~~~~~~~~~~~~~~~wwwwwwww",
        "wwwwwwwwwww~~~~~~~~~~~~~~~|~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~",
        "~~~~~~~~~~~~~~~~~~~~~~~~~~|~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~",
        "~~~~~~~~~~~~~~~~~~~~~~~~~~|~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~",
        "~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~",
        "~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~",
        "~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~",
        "~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~",
        "~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~"
      ],
      legende: {
        g: { sol: "opal_grass", etage: 4 },
        f: { sol: "opal_grass", decor: "opal_tall_grass", etage: 4 },
        p: { sol: "opal_path", etage: 4 },
        q: { sol: "cobble_square", etage: 4 },
        u: { sol: "opal_sand", etage: 4 },
        v: { sol: "opal_sand", decor: "opal_marram", etage: 4 },
        C: { sol: "opal_rock", etage: 4 },
        E: { sol: "opal_rock", decor: "opal_stairs" },
        s: { sol: "opal_sand" },
        w: { sol: "eau" },
        "~": { sol: "eau_profonde" },
        "|": { sol: "eau", decor: "opal_pier" },
        t: { sol: "opal_grass", decor: "opal_tree", etage: 4 },
        a: { sol: "opal_sand", decor: "opal_buckthorn", etage: 4 }
      },
      objets: [
        // Quinquin arrive par les dunes du sud (document, zone 02).
        { genre: "depart", x: 52, y: 18, dir: 2 },
        { genre: "batiment", motif: "house_epicerie", x: 12, y: 27, l: 6, h: 5 },  // Épicerie
        { genre: "porte", nom: "Épicerie", x: 15, y: 31, vers: { carte: "interior-grocery", x: 4, y: 6, dir: NORD } },
        { genre: "batiment", motif: "house_mairie", x: 7, y: 17, l: 8, h: 5 },  // Maison du chef
        { genre: "porte", nom: "Maison du chef", x: 11, y: 21, vers: { carte: "interior-chief", x: 4, y: 6, dir: NORD } },
        { genre: "batiment", motif: "house_maison_jaune", x: 10, y: 8, l: 5, h: 4 },  // Maison jaune
        { genre: "batiment", motif: "house_maison_bleue", x: 11, y: 1, l: 5, h: 4 },  // Maison blanche aux volets bleus
        { genre: "batiment", motif: "house_maisonnette", x: 17, y: 7, l: 4, h: 4 },  // Maisonnette
        { genre: "batiment", motif: "house_atelier", x: 21, y: 6, l: 7, h: 5 },  // Atelier des récupérateurs
        { genre: "porte", nom: "Atelier des récupérateurs", x: 24, y: 10, vers: { carte: "interior-workshop", x: 4, y: 6, dir: NORD } },
        { genre: "batiment", motif: "house_refuge", x: 30, y: 12, l: 6, h: 5 },  // Refuge
        { genre: "porte", nom: "Refuge", x: 33, y: 16, vers: { carte: "interior-refuge", x: 4, y: 6, dir: NORD } },
        { genre: "batiment", motif: "house_maison_blanche_est", x: 32, y: 20, l: 5, h: 3 },  // Maison blanche
        { genre: "batiment", motif: "house_maison_rouge", x: 32, y: 26, l: 5, h: 4 },  // Maison rouge
        { genre: "batiment", motif: "house_maison_sud_est", x: 31, y: 1, l: 5, h: 5 },  // Maison du sud-est
        { genre: "batiment", motif: "house_maison_gardien", x: 5, y: 36, l: 4, h: 4 },  // Maison du gardien
        { genre: "batiment", motif: "lighthouse", x: 4, y: 41, l: 3, h: 3 },  // Vieux phare
        { genre: "porte", nom: "Vieux phare", x: 5, y: 43, vers: { carte: "interior-lighthouse", x: 4, y: 6, dir: NORD } },
        // Les deux narrations du document qui suivent Quinquin : l'arrivée, puis le marché devant le poissonnier.
        { genre: "declencheur", id: "arrivee-dunes", x: 51, y: 18, texte: ["Quinquin arrive par les dunes du sud."] },
        { genre: "declencheur", id: "recette-au-marche", x: 25, y: 24, texte: ["Au marché, il déplie sa recette. Le poissonnier pose aussitôt le doigt sur une algue aux reflets turquoise."] },
        // Les habitants du document (zone 02) ; sources : quote et narration = mot pour mot, reported = reformulé.
        // Leurs tenues sont des personnages peints (D16, art/pieces/characters.py) : la côte a les siennes.
        { genre: "pnj", id: "poissonnier", x: 25, y: 23, dir: SUD, nom: "Le poissonnier", tenue: "pecheur",
          texte: ["« L’algue luminescente, cha, j’connais ! Elle pousse tout au fond des grottes, sous l’eau. On en remontait des paniers entiers. Mais depuis quelques jours, ces fichues bestioles ont décidé de faire grève ! »","« Va donc faire un tour sur la plage, tu comprendras vite… »"],
          sources: ["quote","quote"] },
        { genre: "pnj", id: "recuperateur-1", x: 31, y: 42, dir: SUD, nom: "Le premier récupérateur", tenue: "recuperateur",
          texte: ["Le propriétaire de la bestiole lui montre le large. Il veut la faire plonger.","« Elle connaît le chemin ! Elle a plongé ici des centaines de fois. »"],
          sources: ["narration","reported"] },
        { genre: "pnj", id: "bestiole", x: 33, y: 41, dir: SUD, nom: "La bestiole marine", tenue: "seal",
          texte: ["Elle se tasse sur elle-même, tremble de tout son corps et tente de s’éloigner du rivage."],
          sources: ["narration"] },
        { genre: "pnj", id: "recuperateur-2", x: 35, y: 40, dir: 2, nom: "Le second récupérateur", tenue: "recuperateur",
          texte: ["Il insiste. L’autre récupérateur s’interpose.","« Regarde-la, voyons. Il faut la laisser tranquille. »"],
          sources: ["narration","reported"] },
        { genre: "pnj", id: "responsable", x: 39, y: 7, dir: SUD, nom: "La responsable du refuge", tenue: "meuniere",
          texte: ["Elle a observé les mêmes tremblements chez les bestioles de toutes les familles, même chez celles qui se précipitaient autrefois à l’eau.","« Nos bestioles ont peur de quelque chose, au large. »"],
          sources: ["narration","reported"] },
        { genre: "pnj", id: "gardien", x: 7, y: 44, dir: 2, nom: "Le vieux gardien", tenue: "pecheur",
          texte: ["Certaines bestioles, dit-on, vivaient déjà dans la Manche bien avant que la mer engloutisse les premières maisons.","Une vieille histoire du village raconte que les anciens avaient installé dans une grotte un mécanisme capable de la faire fuir.","« Elles sont retournées à l’eau, gamin ! Toutes, sans exception ! Tiens, c’est bien cha que tu cherchais pour ta petite sœur ? »","« Va savoir… Certaines histoires méritent peut-être de rester des légendes. »"],
          sources: ["narration","narration","quote","quote"] },
        { genre: "pnj", id: "mecanicien", x: 25, y: 12, dir: SUD, nom: "Le mécanicien", tenue: "mecanicien",
          texte: ["À l’atelier des récupérateurs, le mécanicien possède la clé à molette dont Quinquin a besoin. Quinquin doit le battre en duel pour l’obtenir.","« La clé à molette ? Bats-moi en duel, et elle est à toi. »"],
          sources: ["narration","reported"] },
        { genre: "pnj", id: "villageoise", x: 28, y: 27, dir: SUD, nom: "Une villageoise", tenue: "meuniere",
          texte: ["Aujourd’hui, tous les paniers sont vides."],
          sources: ["narration"] },
        { genre: "pnj", id: "enfant", x: 21, y: 18, dir: SUD, nom: "Un enfant du village", tenue: "guetteuse",
          texte: ["Dans chaque famille, les enfants apprennent à travailler avec des bestioles marines."],
          sources: ["narration"] },
        { genre: "pnj", id: "ancien", x: 37, y: 29, dir: SUD, nom: "Un ancien", tenue: "pecheur",
          texte: ["Quand les eaux sont montées, les familles se sont installées sur les hauteurs, autour des caps Blanc-Nez et Gris-Nez."],
          sources: ["narration"] },
        // Les habitants des maisons fermées, sur le seuil : répliques provisoires (pas dans le document).
        { genre: "pnj", id: "voisine-jaune", x: 12, y: 12, dir: SUD, nom: "La voisine", tenue: "meuniere", texte: ["Les paniers sont vides depuis que les bestioles refusent de plonger."], provisional: true },
        { genre: "pnj", id: "voisin-bleu", x: 13, y: 5, dir: SUD, nom: "Le pêcheur à pied", tenue: "pecheur", texte: ["Mes volets bleus ? Repeints chaque printemps, à cause du sel."], provisional: true },
        { genre: "pnj", id: "voisine-maisonnette", x: 19, y: 11, dir: SUD, nom: "La vieille dame", tenue: "vieille", texte: ["Ma maisonnette est la plus petite du village, et la plus chaude l'hiver."], provisional: true },
        { genre: "pnj", id: "voisin-blanc", x: 34, y: 23, dir: SUD, nom: "Le voisin", tenue: "recuperateur", texte: ["D'ici, on entend la mer jusque dans la cuisine."], provisional: true },
        { genre: "pnj", id: "voisine-rouge", x: 34, y: 30, dir: SUD, nom: "La ravaudeuse", tenue: "meuniere", texte: ["Je ravaude les filets du port. Il y en a moins à ravauder, ces temps-ci."], provisional: true },
        { genre: "pnj", id: "voisin-sud-est", x: 33, y: 6, dir: SUD, nom: "Le jardinier", tenue: "forestier", texte: ["Le vent du large couche mes haricots. Il faut des haies partout."], provisional: true },
        { genre: "pnj", id: "niece-gardien", x: 7, y: 40, dir: SUD, nom: "La nièce du gardien", tenue: "guetteuse", texte: ["Mon oncle ? Il est au phare, comme toujours."], provisional: true },
        // Le marché, les barques tirées sur la plage, les deux grottes au pied de la pointe sud-ouest.
        // La place du marché (lot 2, art/pieces/market.py) : trois étals, le poissonnier devant le sien, la pompe
        // au milieu, trois réverbères (leur lanterne est dans leur pièce).
        { genre: "meuble", motif: "stall_grocery", x: 22, y: 18, l: 2, h: 1 },
        { genre: "meuble", motif: "barrels", x: 24, y: 18, l: 1, h: 1 },
        { genre: "meuble", motif: "stall_fish", x: 24, y: 22, l: 2, h: 1 },
        { genre: "meuble", motif: "fish_crates", x: 26, y: 22, l: 1, h: 1 },
        { genre: "meuble", motif: "stall_baskets", x: 22, y: 27, l: 2, h: 1 },
        { genre: "meuble", motif: "hand_pump", x: 27, y: 25, l: 1, h: 1 },
        { genre: "meuble", motif: "bench", x: 26, y: 30, l: 2, h: 1 },
        { genre: "meuble", motif: "street_lamp", x: 20, y: 15, l: 1, h: 1 },
        { genre: "meuble", motif: "street_lamp", x: 29, y: 28, l: 1, h: 1 },
        { genre: "meuble", motif: "street_lamp", x: 31, y: 17, l: 1, h: 1 },
        { genre: "meuble", motif: "boat", x: 24, y: 42, l: 2, h: 1 },
        { genre: "meuble", motif: "boat_green", x: 27, y: 43, l: 2, h: 1 },
        { genre: "meuble", motif: "cave_mouth", x: 54, y: 41, l: 2, h: 2 },
        { genre: "meuble", motif: "cave_mouth", x: 58, y: 41, l: 2, h: 2 },
        { genre: "declencheur", id: "grotte-nord", x: 54, y: 43, texte: ["La grotte s'enfonce sous la falaise. L'eau monte jusqu'au fond.", "(La grotte se visitera plus tard.)"], provisional: true },
        { genre: "declencheur", id: "grotte-sud", x: 58, y: 43, texte: ["Une seconde grotte, plus basse. On entend la mer cogner au fond.", "(La grotte se visitera plus tard.)"], provisional: true },
        { genre: "panneau", x: 1, y: 3, texte: ["Vers Gravelines.", "(Sortie du village : la route n'est pas encore faite.)"] },
        { genre: "panneau", x: 58, y: 14, texte: ["Les dunes du sud.", "(Sortie du village : c'est par là qu'arrive Quinquin.)"] }
      ],
      // Le bord de mer jusqu'au rang 47, le large au-delà : le bout des deux pontons donne sur le large.
      zonesPeche: [
        { id: "shore", nom: "Bord de mer", liste: "mer-bord", rects: [{ x: 0, y: 38, l: 62, h: 10 }] },
        { id: "open-sea", nom: "Le large", liste: "mer-large", rects: [{ x: 0, y: 48, l: 62, h: 10 }] }
      ]
    }, {
      id: "interior-grocery",
      nom: "Épicerie",
      interieur: true,
      grille: ["##########", "#........#", "#........#", "#........#", "#........#", "#........#", "#........#", "####.#####"],
      legende: { "#": { sol: "faience_wall" }, ".": { sol: "terracotta_floor" } },
      objets: [
        { genre: "porte", nom: "sortie", x: 4, y: 7, vers: { carte: "opal-coast-village", x: 15, y: 32, dir: SUD } },
        { genre: "tapis", motif: "runner_rug", x: 4, y: 4, l: 1, h: 3 },
        { genre: "meuble", motif: "shop_shelves_a", x: 1, y: 1, l: 2, h: 1 },
        { genre: "meuble", motif: "shop_shelves_b", x: 7, y: 1, l: 2, h: 1 },
        { genre: "meuble", motif: "wall_shelf", x: 3, y: 0, l: 2, h: 1, mural: true },
        { genre: "meuble", motif: "wall_window", x: 5, y: 0, l: 1, h: 1, mural: true },
        { genre: "meuble", motif: "wall_painting", x: 6, y: 0, l: 1, h: 1, mural: true },
        { genre: "meuble", motif: "shop_counter", x: 3, y: 3, l: 3, h: 1 },
        { genre: "meuble", motif: "potted_hydrangea", x: 6, y: 3, l: 1, h: 1 },
        { genre: "meuble", motif: "grain_sacks", x: 1, y: 4, l: 1, h: 1 },
        { genre: "meuble", motif: "grain_sacks", x: 1, y: 5, l: 1, h: 1 },
        { genre: "meuble", motif: "crate_stack", x: 8, y: 4, l: 1, h: 1 },
        { genre: "meuble", motif: "barrels", x: 8, y: 5, l: 1, h: 1 }
      ],
      zonesPeche: []
    }, {
      id: "interior-chief",
      nom: "Maison du chef",
      interieur: true,
      grille: ["##########", "#........#", "#........#", "#........#", "#........#", "#........#", "#........#", "####.#####"],
      legende: { "#": { sol: "plaster_wall" }, ".": { sol: "oak_floor" } },
      objets: [
        { genre: "porte", nom: "sortie", x: 4, y: 7, vers: { carte: "opal-coast-village", x: 11, y: 22, dir: SUD } },
        { genre: "tapis", motif: "oval_rug", x: 3, y: 4, l: 3, h: 2 },
        { genre: "meuble", motif: "quilt_bed", x: 1, y: 1, l: 1, h: 2 },
        { genre: "meuble", motif: "fireplace", x: 4, y: 1, l: 2, h: 1 },
        { genre: "meuble", motif: "dresser", x: 7, y: 1, l: 2, h: 1 },
        { genre: "meuble", motif: "wall_window", x: 2, y: 0, l: 1, h: 1, mural: true },
        { genre: "meuble", motif: "wall_painting", x: 6, y: 0, l: 1, h: 1, mural: true },
        { genre: "meuble", motif: "dining_table", x: 3, y: 4, l: 3, h: 1 },
        { genre: "meuble", motif: "stool", x: 1, y: 5, l: 1, h: 1 },
        { genre: "meuble", motif: "potted_hydrangea", x: 8, y: 5, l: 1, h: 1 }
      ],
      zonesPeche: []
    }, {
      id: "interior-workshop",
      nom: "Atelier des récupérateurs",
      interieur: true,
      grille: ["##########", "#........#", "#........#", "#........#", "#........#", "#........#", "#........#", "####.#####"],
      legende: { "#": { sol: "brick_wall" }, ".": { sol: "flagstone_floor" } },
      objets: [
        { genre: "porte", nom: "sortie", x: 4, y: 7, vers: { carte: "opal-coast-village", x: 24, y: 11, dir: SUD } },
        { genre: "meuble", motif: "workbench", x: 1, y: 1, l: 3, h: 1 },
        { genre: "meuble", motif: "wall_tools", x: 1, y: 0, l: 2, h: 1, mural: true },
        { genre: "meuble", motif: "wall_window", x: 4, y: 0, l: 1, h: 1, mural: true },
        { genre: "meuble", motif: "scrap_pile", x: 6, y: 1, l: 2, h: 1 },
        { genre: "meuble", motif: "barrels", x: 8, y: 1, l: 1, h: 1 },
        { genre: "meuble", motif: "stool", x: 2, y: 3, l: 1, h: 1 },
        { genre: "meuble", motif: "crate_stack", x: 8, y: 3, l: 1, h: 1 },
        { genre: "meuble", motif: "anvil", x: 5, y: 4, l: 1, h: 1 },
        { genre: "meuble", motif: "crate_stack", x: 1, y: 5, l: 1, h: 1 }
      ],
      zonesPeche: []
    }, {
      id: "interior-refuge",
      nom: "Refuge",
      interieur: true,
      grille: ["##########", "#........#", "#........#", "#........#", "#........#", "#........#", "#........#", "####.#####"],
      legende: { "#": { sol: "plaster_wall" }, ".": { sol: "terracotta_floor" } },
      objets: [
        { genre: "porte", nom: "sortie", x: 4, y: 7, vers: { carte: "opal-coast-village", x: 33, y: 17, dir: SUD } },
        { genre: "tapis", motif: "oval_rug", x: 3, y: 4, l: 3, h: 2 },
        { genre: "meuble", motif: "creature_basket", x: 1, y: 1, l: 1, h: 1 },
        { genre: "meuble", motif: "creature_basket", x: 2, y: 1, l: 1, h: 1 },
        { genre: "meuble", motif: "medicine_cabinet", x: 4, y: 1, l: 1, h: 1 },
        { genre: "meuble", motif: "water_tub", x: 6, y: 1, l: 2, h: 1 },
        { genre: "meuble", motif: "hay_bale", x: 8, y: 1, l: 1, h: 1 },
        { genre: "meuble", motif: "wall_window", x: 2, y: 0, l: 1, h: 1, mural: true },
        { genre: "meuble", motif: "wall_shelf", x: 6, y: 0, l: 2, h: 1, mural: true },
        { genre: "meuble", motif: "hay_bale", x: 8, y: 2, l: 1, h: 1 },
        { genre: "meuble", motif: "stool", x: 5, y: 3, l: 1, h: 1 },
        { genre: "meuble", motif: "creature_basket", x: 1, y: 3, l: 1, h: 1 },
        { genre: "meuble", motif: "potted_hydrangea", x: 8, y: 5, l: 1, h: 1 }
      ],
      zonesPeche: []
    }, {
      id: "interior-lighthouse",
      nom: "Vieux phare",
      interieur: true,
      grille: ["##########", "#........#", "#........#", "#........#", "#........#", "#........#", "#........#", "####.#####"],
      legende: { "#": { sol: "stone_wall" }, ".": { sol: "flagstone_floor" } },
      objets: [
        { genre: "porte", nom: "sortie", x: 4, y: 7, vers: { carte: "opal-coast-village", x: 5, y: 44, dir: SUD } },
        { genre: "tapis", motif: "runner_rug", x: 4, y: 4, l: 1, h: 3 },
        { genre: "meuble", motif: "logbook_desk", x: 1, y: 1, l: 2, h: 1 },
        { genre: "meuble", motif: "wall_window", x: 1, y: 0, l: 1, h: 1, mural: true },
        { genre: "meuble", motif: "wall_chart", x: 3, y: 0, l: 1, h: 1, mural: true },
        { genre: "meuble", motif: "stone_stair", x: 6, y: 1, l: 2, h: 2 },
        { genre: "meuble", motif: "crate_stack", x: 8, y: 1, l: 1, h: 1 },
        { genre: "meuble", motif: "stool", x: 2, y: 3, l: 1, h: 1 },
        { genre: "meuble", motif: "oil_cans", x: 1, y: 4, l: 1, h: 1 },
        { genre: "meuble", motif: "cot", x: 8, y: 4, l: 1, h: 2 }
      ],
      zonesPeche: []
    }]
  });

