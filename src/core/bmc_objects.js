  // src/core/bmc_objects.js
  // Les 42 objets de Rodolphe (D41) au sac. Leur liste est commune à toutes les zones (LEVEL_DATA.common.things, lue par
  // outils/levels.py dans BMC_Objets_Carte_V01.zip, seule source) ; leur image est la pièce bmc_<id>.
  for (const thing of LEVEL_DATA.common.things) ITEMS[thing.id] = { name: thing.nom, about: thing.effet, kind: thing.categorie, types: thing.types, picture: `bmc_${thing.id}` };
  // L'image d'un objet du sac.
  var itemPicture = (id) => ITEMS[id]?.picture ?? `item_${id}`;
