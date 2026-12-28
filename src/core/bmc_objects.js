  // src/core/bmc_objects.js
  // Les 42 objets de Rodolphe (D41) au sac. Leur liste arrive avec la carte (MAP_DATA.marsh.things, lue par
  // art/maps/generate.py dans BMC_Objets_Carte_V01.zip, seule source) ; leur image est la pièce bmc_<id>.
  for (const thing of MAP_DATA.marsh?.things ?? []) ITEMS[thing.id] = { name: thing.nom, about: thing.effet, kind: thing.categorie, types: thing.types, picture: `bmc_${thing.id}` };
  // L'image d'un objet du sac.
  var itemPicture = (id) => ITEMS[id]?.picture ?? `item_${id}`;
