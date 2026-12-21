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
    // Libellules, papillons, canards, poisson qui saute (lot 8, D33, src/app/faune.js).
    faune: true,
    // Les bacôves menées par leur batelier sur les longs biefs (lot 10, D37, src/app/boats.js).
    barques: true,
    // Ses habitants (lot 9, D35) : la distribution, src/biomes/marsh_people.js ; le moteur, src/core/residents.js.
    habitants: MARSH_PEOPLE,
    // Les intérieurs des seize bâtiments de la ville (lot 6, D31), deux niveaux chacun : art/maps/marsh_interiors.py.
    cartes: [{ id: "marsh", nom: "Le marais", ...MAP_DATA.marsh }, ...(MAP_DATA.marsh_interiors?.cartes ?? [])]
  });
