  // src/biomes/marsh.js
  // Le biome « Marais audomarois » (zone 1, D19) : ses réglages seulement. Sa carte de 200 × 200 cases est fabriquée
  // par art/maps/generate.py depuis le plan de masse art/maps/marsh_plan.py : on la retouche là, jamais ici.
  // Cahier : docs/conception/2026-12-18-marais-audomarois.md. Ses sols sont peints (lot 2, src/tilesets/marsh.js) ;
  // l'eau, les plantes, les ouvrages et les maisons du marais viennent aux lots 3 à 7 (d'ici là, ceux de la côte).
  biome({
    id: "marsh",
    nom: "Marais audomarois",
    // Le jeu commence ici (D19), devant la maison de Quinquin ; l'Atelier mène à la Côte d'Opale.
    depart: true,
    fond: "marsh_mud",
    hors: { sol: "marsh_meadow", decor: "marsh_alder", etage: 3 },
    // L'eau d'une case vient de son sol (les huit eaux, src/tilesets/marsh.js, D21) ; celle-ci ne sert qu'à une eau
    // sans style. Sans écume : l'écume de la mer, en marches de pixels, faisait une bande blanche « comme de la
    // neige » le long des berges (relecture du lot 2).
    eau: { peu: "#5a8f6a", profond: "#1f4a44", clarte: 0.5, ecume: 0 },
    feuilles: 20,
    cartes: [{ id: "marsh", nom: "Le marais", ...MAP_DATA.marsh }]
  });
