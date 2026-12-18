  // src/biomes/registre.js
  // Le registre des biomes (D2, D4, D15, D17). Un biome est un fichier src/biomes/<id>.js qui appelle biome() ; un jeu
  // de tuiles (src/tilesets/) y déclare ses sols peints, ses décors et ses bâtiments. Le moteur lit ces registres et
  // ne nomme aucun biome lui-même.
  var BIOMES = {};
  var CARTES_BAC = [];
  // Les cartes fabriquées (D19) : art/maps/generate.py les écrit, l'assemblage les met dans la page (bloc
  // « map-data ») ; le rejeu (outils/replay.mjs), qui n'a pas de page, les donne par MAP_DATA_SOURCE.
  var MAP_DATA = (() => {
    try {
      const block = document.getElementById("map-data");
      if (block) return JSON.parse(block.textContent);
    } catch (error) {
      // pas de page : le rejeu
    }
    return globalThis.MAP_DATA_SOURCE ?? {};
  })();
  // Les sols peints (D15), dans l'ordre de leur déclaration : un sol posé plus tard recouvre le bord des précédents.
  var TERRAINS = {};
  var ORDRE_TERRAINS = [];
  MOTIFS.eau.liquide = "eau";
  MOTIFS.eau_profonde.liquide = "eau";
  MOTIFS.eau_profonde.profond = 1;
  var liquide = (c) => c && MOTIFS[c.sol]?.liquide || null;
  var falaise = (c) => !!(c && MOTIFS[c.sol]?.falaise);
  var escalier = (c) => !!(c && c.decor && MOTIFS[c.decor]?.type === "escalier");
  // Une case qui n'est d'aucun biome (le pourtour d'un intérieur) n'a ni eau ni fond à elle.
  var biomeDe = (c) => BIOMES[c && c.biome] ?? {};
  // Un sol d'eau (D21), déclaré par un jeu de tuiles : liquide, calme ou profond, et son style (peu, profond : les
  // couleurs de l'eau peu profonde et profonde ; clarte : 0 trouble, 1 on voit le fond ; ecume : 0 ou 1 au bord).
  function waterSoil(name, def) {
    MOTIFS[name] = { type: def.profond ? "eau_profonde" : "eau_calme", couche: "sol", nom: def.nom ?? name, liquide: "eau",
      ...def.profond ? { profond: 1 } : {}, eau: def.eau };
  }
  // L'eau d'une case (D21) : son style vient de son sol, à défaut de son biome ; son courant et son remous de la
  // carte (case par case), à défaut de la zone de pêche, à défaut du style. Une case qui n'est pas de l'eau ne coule pas.
  function eauDeCase(e, c, x, y) {
    const style = MOTIFS[c && c.sol]?.eau ?? biomeDe(c).eau ?? {};
    if (liquide(c) !== "eau") return { style, flux: [0, 0], remous: 0 };
    if (c.courant) return { style, flux: c.courant, remous: c.remous ?? 0 };
    const z = zoneEn(e, Math.max(0, Math.min(e.l - 1, x)), Math.max(0, Math.min(e.h - 1, y)));
    const flux = z && z.courant ? z.courant === true ? [0, 0.55] : z.courant : style.flux ?? [0, 0];
    return { style, flux, remous: z?.remous ?? style.remous ?? 0 };
  }
  // Un biome : ses cartes, son entrée, son fond (le sol peint sous toute la terre ferme), son pourtour (hors : ce qui
  // remplit le dehors de la carte), son eau, ses feuilles au vent.
  function biome(def) {
    BIOMES[def.id] = def;
    // Une carte fabriquée absente n'a pas de grille : elle n'entre pas dans le jeu.
    for (const c of def.cartes ?? []) if (c.grille) CARTES_BAC.push({ biome: def.id, ...c });
    return def;
  }
  // Un sol peint (D15) : ses carreaux, <name>_1 à <name>_15 et leurs variantes (art/piece_index.py), sont des pièces
  // dessinées par art/ (src/da/pieces_index.js) ; le moteur les pose par la grille décalée et n'en dessine aucun.
  // Une humeur est une variante d'un sol posée par taches (D20) : ses cases sont aussi celles du sol de base, posé
  // dessous, et son dessin se fond dans la base sans liseré. Le sol de base est écrit une fois, dans la pièce
  // (art/kit/terrain.py, mood_of) : l'index le porte (« humeurDe ») et on le lit ici, jamais dans un jeu de tuiles.
  function paintedTerrain(name, def = {}) {
    if ("humeurDe" in def) throw new Error(`sol ${name} : son sol de base se lit dans l'index des pièces, pas dans le jeu de tuiles`);
    const humeurDe = PIECE_INDEX.find((piece) => piece.terrain === name)?.humeurDe;
    if (humeurDe && !TERRAINS[humeurDe]) throw new Error(`sol ${name} : humeur de ${humeurDe}, qui n'est pas déclaré avant lui`);
    TERRAINS[name] = humeurDe ? { ...def, humeurDe } : def;
    ORDRE_TERRAINS.push(name);
    MOTIFS[name] = MOTIFS[name] ?? { type: def.type ?? "sol", couche: "sol", nom: def.nom ?? name, terrain: name, ...def.falaise ? { falaise: true } : {} };
  }
  // Un motif de la légende : un sol (couche « sol ») ou un décor (couche « decor »), avec son type de case.
  // Un décor dessiné porte ses dessins et sa façon de se poser (lus par src/rendu/pose.js) : dessins, pos [x, y] du
  // pied dans la case, miroir, vent (revers : la part du feuillage que la rafale retourne, son envers d'argent), touffes (six brins semés dans la case ; miroirTouffes, ventTouffes), tuileSur
  // (carreau posé à plat, ou la liste de ses variantes), pont { tuile, rambarde, h ; couche : on le traverse d'est
  // en ouest, ses rambardes sont couchées au nord et au sud, D22 }. Chaque décor a son ombre.
  function motif(nom, def) {
    MOTIFS[nom] = { nom, couche: "decor", ...def };
  }
  // Les fiches de bâtiments (D4) : leur dessin ; leur lanterne est dans leur pièce (PIECE_LAMPS).
  var BATIMENTS = {};
  function batiment(nom, fiche) {
    BATIMENTS[nom] = { nom, dessin: nom, ...fiche };
  }
  // Le halo qui luit la nuit sur la lanterne d'un réverbère.
  effet("halo", 2, 2, (t) => {
    for (let i = 0; i < 8; i++) t.alpha(0.09).e(1, 1, 0.95 - i * 0.11, 0.95 - i * 0.11, "braise", 0.9).alpha(1);
  });
