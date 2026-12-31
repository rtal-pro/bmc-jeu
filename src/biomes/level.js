  // src/biomes/level.js
  // Le biome du niveau joué (D19, D75) : ses réglages (levels/<zone>/level.json, biome), ses habitants (residents.json) et ses
  // cartes fabriquées (art/maps/generate.py). Le jeu commence ici ; l'Atelier mène à la Côte d'Opale.
  biome({
    id: LEVEL.id,
    nom: LEVEL.name,
    depart: true,
    ...LEVEL.biome,
    habitants: LEVEL.residents,
    cartes: [{ id: LEVEL.map, nom: LEVEL.mapName, ...MAP_DATA[LEVEL.map] }, ...(MAP_DATA[LEVEL.interiors]?.cartes ?? [])]
  });
