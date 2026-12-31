  // src/core/harvest.js
  // Ce qui se casse, se coupe ou se fouille (D39) : une règle par décor, la seule liste. Un décor absent d'ici ne se
  // touche pas. gesture : strike (casser, au manche), cut (couper, à la serpe), search (fouiller, à la main) ; hits : les
  // coups qu'il faut ; remains : ce qui reste (art/pieces/remains.py), sinon le décor garde son dessin et reste vide un
  // temps ; shard : ses éclats ; back : au bout de combien d'images du jeu il revient (null : jamais) ; loot :
  // [objet, au moins, au plus, chance]. Depuis D47, tout ce qui a l'air de se casser se casse, et la serpe coupe tout ce qui
  // pousse, sauf les arbres ; soft : une herbe où l'on passe, coupée seulement la serpe en main.
  // Les légumes des potagers se coupent dès qu'il a la serpe (D60). Une plante donne toujours la sienne, jamais des briques (D70).
  var GAME_DAY = 72000;                         // une journée du jeu, en images (20 minutes, D35)
  var GESTURE_LABELS = { strike: "Casser", cut: "Couper", search: "Fouiller" };
  // Les règles de la zone : levels/<zone>/harvest.json, où back est en heures du jeu (D75).
  var HARVEST = Object.fromEntries(Object.entries(LEVEL.harvest).map(([decor, rule]) =>
    [decor, { ...rule, back: rule.back === null ? null : rule.back * GAME_DAY / 24 }]));

  // Ce qui reste d'un décor que seule une cachette rend cassable (D41) : du bois. Un décor posé à plat ou en
  // touffes (nénuphars, joncs) n'a pas de restes : il est secoué.
  function brokenRule(decor) {
    if (HARVEST[decor]?.remains || !decor) return HARVEST[decor];
    return MOTIFS[decor]?.dessins ? { remains: "crate" } : { remains: null };
  }

  // Le butin d'une règle : [[objet, nombre], …].
  function rollLoot(rule, random) {
    const found = [];
    for (const [id, least, most, chance] of rule.loot) {
      if (random() < chance) found.push([id, least + Math.floor(random() * (most - least + 1))]);
    }
    return worth(found);
  }
