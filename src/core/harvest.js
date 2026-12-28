  // src/core/harvest.js
  // Ce qui se casse, se coupe ou se fouille (D39) : une règle par décor, la seule liste. Un décor absent d'ici ne se
  // touche pas. gesture : strike (casser, au manche), cut (couper, à la serpe), search (fouiller, à la main) ; hits : les
  // coups qu'il faut ; remains : ce qui reste (art/pieces/remains.py), sinon le décor garde son dessin et reste vide un
  // temps ; shard : ses éclats ; back : au bout de combien d'images du jeu il revient (null : jamais) ; loot :
  // [objet, au moins, au plus, chance]. Depuis D47, tout ce qui a l'air de se casser se casse, et la serpe coupe tout ce qui
  // pousse, sauf les arbres ; soft : une herbe où l'on passe, coupée seulement la serpe en main.
  var GAME_DAY = 72000;                         // une journée du jeu, en images (20 minutes, D35)
  var GESTURE_LABELS = { strike: "Casser", cut: "Couper", search: "Fouiller" };
  var HARVEST = {
    marsh_crate_empty: { gesture: "strike", hits: 2, remains: "crate", shard: "wood", back: GAME_DAY, loot: [["plank", 1, 2, 1], ["nail", 1, 3, 0.8]] },
    marsh_crates_stack: { gesture: "strike", hits: 3, remains: "crates", shard: "wood", back: GAME_DAY, loot: [["plank", 2, 4, 1], ["nail", 2, 4, 1], ["string", 1, 1, 0.4], ["brick", 1, 4, 0.3]] },
    marsh_barrels: { gesture: "strike", hits: 4, remains: "barrel", shard: "wood", back: GAME_DAY, loot: [["plank", 2, 3, 1], ["hoop", 1, 2, 1], ["nail", 1, 2, 0.5], ["brick", 1, 5, 0.3]] },
    marsh_bulrush: { gesture: "cut", hits: 1, remains: "reeds", shard: "leaf", back: GAME_DAY / 2, loot: [["fiber", 1, 2, 1], ["down", 1, 2, 0.7]] },
    marsh_iris: { gesture: "cut", hits: 1, remains: "reeds", shard: "leaf", back: GAME_DAY / 2, loot: [["iris", 1, 2, 1]] },
    marsh_meadowsweet: { gesture: "cut", hits: 1, remains: "flowers", shard: "leaf", back: GAME_DAY / 2, loot: [["meadowsweet", 1, 2, 1]] },
    marsh_loosestrife: { gesture: "cut", hits: 1, remains: "flowers", shard: "leaf", back: GAME_DAY / 2, loot: [["loosestrife", 1, 2, 1]] },
    marsh_hemp_agrimony: { gesture: "cut", hits: 1, remains: "flowers", shard: "leaf", back: GAME_DAY / 2, loot: [["agrimony", 1, 2, 1], ["butterfly", 1, 1, 0.1]] },
    marsh_willow_faggots: { gesture: "cut", hits: 2, remains: "faggots", shard: "wood", back: GAME_DAY, loot: [["osier", 2, 5, 1], ["string", 1, 1, 0.5]] },
    marsh_log_pile: { gesture: "search", shard: "wood", back: GAME_DAY, loot: [["log", 1, 3, 1], ["worm", 1, 1, 0.3]] },
    marsh_haycock: { gesture: "search", shard: "hay", back: GAME_DAY / 2, loot: [["hay", 1, 3, 1], ["grasshopper", 1, 2, 0.7], ["coin", 1, 1, 0.03]] },
    marsh_windrow: { gesture: "search", shard: "hay", back: GAME_DAY / 4, loot: [["hay", 1, 2, 1], ["grasshopper", 1, 1, 0.5]] },
    marsh_dredge_mound: { gesture: "search", shard: "mud", back: GAME_DAY / 3, loot: [["worm", 1, 3, 1], ["clay", 1, 2, 0.7], ["scrap", 1, 1, 0.4], ["boot", 1, 1, 0.08], ["coin", 1, 1, 0.05], ["pipe", 1, 1, 0.04]] },
    marsh_eel_traps: { gesture: "search", shard: "hay", back: GAME_DAY / 2, loot: [["bleak", 1, 2, 0.8], ["string", 1, 1, 0.5], ["eel", 1, 1, 0.12]] },
    marsh_wreck: { gesture: "search", shard: "wood", back: null, loot: [["compass", 1, 1, 1], ["scrap", 2, 3, 1], ["brick", 20, 20, 1]] },
    // Les nids, les paniers, les bricoles des maraîchers (D47) : on y trouve à manger, parfois un trésor de pie.
    marsh_big_nest: { gesture: "strike", hits: 1, remains: "hay", shard: "hay", back: GAME_DAY, loot: [["brick", 3, 8, 1], ["clochette_doree", 1, 1, 0.12], ["coquille_nacree", 1, 1, 0.12]] },
    marsh_fish_basket: { gesture: "strike", hits: 2, remains: "crate", shard: "wood", back: GAME_DAY, loot: [["brick", 2, 5, 1], ["moules_marinieres", 1, 1, 0.35]] },
    marsh_crates_cauliflower: { gesture: "strike", hits: 2, remains: "crate", shard: "wood", back: GAME_DAY, loot: [["plank", 1, 3, 1], ["flamiche", 1, 1, 0.25]] },
    marsh_basket_leeks: { gesture: "strike", hits: 1, remains: "crate", shard: "leaf", back: GAME_DAY, loot: [["brick", 1, 3, 1], ["soupe_poireaux", 1, 1, 0.4]] },
    marsh_flower_tub: { gesture: "strike", hits: 2, remains: "crate", shard: "wood", back: GAME_DAY, loot: [["brick", 1, 4, 1]] },
    marsh_seed_frame: { gesture: "strike", hits: 2, remains: "crate", shard: "wood", back: GAME_DAY, loot: [["plank", 1, 3, 1], ["brick", 1, 3, 0.6]] },
    marsh_wheelbarrow: { gesture: "strike", hits: 3, remains: "crates", shard: "wood", back: GAME_DAY, loot: [["plank", 2, 4, 1], ["nail", 2, 4, 1]] },
    marsh_handcart: { gesture: "strike", hits: 4, remains: "crates", shard: "wood", back: GAME_DAY, loot: [["plank", 3, 5, 1], ["hoop", 1, 2, 1], ["tarte_sucre", 1, 1, 0.2]] },
    marsh_watering_can: { gesture: "strike", hits: 1, remains: "crate", shard: "mud", back: GAME_DAY, loot: [["scrap", 1, 2, 1]] },
    marsh_oars: { gesture: "strike", hits: 2, remains: "faggots", shard: "wood", back: GAME_DAY, loot: [["plank", 1, 2, 1]] },
    marsh_net_drying: { gesture: "strike", hits: 2, remains: "faggots", shard: "wood", back: GAME_DAY, loot: [["string", 1, 3, 1]] },
    marsh_skep_hive: { gesture: "strike", hits: 2, remains: "hay", shard: "hay", back: GAME_DAY, loot: [["brick", 2, 5, 1], ["pain_epices", 1, 1, 0.5]] },
    // La serpe ouvre un chemin (D47). Coupés sur l'eau, les roseaux font un tapis de tiges où l'on passe.
    marsh_reeds: { gesture: "cut", hits: 1, remains: "reeds", shard: "leaf", back: GAME_DAY / 2, loot: [["fiber", 1, 1, 0.3]] },
    marsh_bur_reed: { gesture: "cut", hits: 1, remains: "reeds", shard: "leaf", back: GAME_DAY / 2, loot: [["fiber", 1, 1, 0.5]] },
    marsh_tussock: { gesture: "cut", hits: 1, remains: "flowers", shard: "leaf", back: GAME_DAY / 2, loot: [["hay", 1, 2, 0.6]] },
    marsh_arrowhead: { gesture: "cut", soft: true, hits: 1, remains: "flowers", shard: "leaf", back: GAME_DAY / 2, loot: [["fiber", 1, 1, 0.3]] },
    marsh_flowering_rush: { gesture: "cut", soft: true, hits: 1, remains: "flowers", shard: "leaf", back: GAME_DAY / 2, loot: [["fiber", 1, 1, 0.3]] },
    marsh_narrow_bulrush: { gesture: "cut", soft: true, hits: 1, remains: "flowers", shard: "leaf", back: GAME_DAY / 2, loot: [["fiber", 1, 2, 0.8], ["down", 1, 1, 0.5]] },
    marsh_club_rush: { gesture: "cut", soft: true, hits: 1, remains: "flowers", shard: "leaf", back: GAME_DAY / 2, loot: [["fiber", 1, 2, 0.8]] },
    marsh_water_violet: { gesture: "cut", soft: true, hits: 1, remains: "flowers", shard: "leaf", back: GAME_DAY / 2, loot: [["brick", 1, 2, 0.6]] },
    marsh_yellow_loosestrife: { gesture: "cut", hits: 1, remains: "flowers", shard: "leaf", back: GAME_DAY / 2, loot: [["brick", 1, 2, 0.8]] },
    marsh_water_mint: { gesture: "cut", soft: true, hits: 1, remains: "flowers", shard: "leaf", back: GAME_DAY / 2, loot: [["brick", 1, 2, 0.6]] },
    marsh_soft_rush: { gesture: "cut", soft: true, hits: 1, remains: "flowers", shard: "leaf", back: GAME_DAY / 2, loot: [["hay", 1, 1, 0.3]] },
    marsh_tall_grass: { gesture: "cut", soft: true, hits: 1, remains: "flowers", shard: "leaf", back: GAME_DAY / 2, loot: [["hay", 1, 1, 0.3]] },
    marsh_carrots: { gesture: "cut", soft: true, hits: 1, remains: "flowers", shard: "leaf", back: GAME_DAY / 2, loot: [["brick", 1, 2, 0.6]] },
    marsh_cauliflowers: { gesture: "cut", soft: true, hits: 1, remains: "flowers", shard: "leaf", back: GAME_DAY / 2, loot: [["brick", 1, 2, 0.6]] },
    marsh_leeks: { gesture: "cut", soft: true, hits: 1, remains: "flowers", shard: "leaf", back: GAME_DAY / 2, loot: [["brick", 1, 2, 0.6], ["soupe_poireaux", 1, 1, 0.08]] },
    marsh_lettuces: { gesture: "cut", soft: true, hits: 1, remains: "flowers", shard: "leaf", back: GAME_DAY / 2, loot: [["brick", 1, 2, 0.6]] },
    marsh_pumpkins: { gesture: "cut", soft: true, hits: 1, remains: "flowers", shard: "leaf", back: GAME_DAY / 2, loot: [["brick", 1, 2, 0.6]] },
    marsh_beans: { gesture: "cut", soft: true, hits: 1, remains: "flowers", shard: "leaf", back: GAME_DAY / 2, loot: [["brick", 1, 2, 0.6]] },
    marsh_mossy_chest: { gesture: "search", shard: "leaf", back: null, loot: [["medal", 1, 1, 1], ["bottle", 1, 1, 1], ["brick", 40, 40, 1]] }
  };

  // Ce qui reste d'un décor que seule une cachette rend cassable (D41) : du bois, ou des tiges. Un décor posé à plat ou en
  // touffes (nénuphars, joncs) n'a pas de restes : il est secoué.
  var SOFT_DECORS = /arrowhead|bur_reed|flowering_rush|beans|carrots|cauliflowers$|leeks$|lettuces|pumpkins|tussock|big_nest/;
  function brokenRule(decor) {
    if (HARVEST[decor]?.remains || !decor) return HARVEST[decor];
    return MOTIFS[decor]?.dessins ? { remains: SOFT_DECORS.test(decor) ? "flowers" : "crate" } : { remains: null };
  }

  // Le butin d'une règle : [[objet, nombre], …].
  function rollLoot(rule, random) {
    const found = [];
    for (const [id, least, most, chance] of rule.loot) {
      if (random() < chance) found.push([id, least + Math.floor(random() * (most - least + 1))]);
    }
    return worth(found);
  }
