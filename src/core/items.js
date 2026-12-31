  // src/core/items.js
  // Les objets du décor (D39), à côté des 42 de Rodolphe (src/core/bmc_objects.js) : son sac ne les montre pas, ils valent des
  // briques (D44), sauf les plantes, qui ont leur poche (D70). L'image d'un objet est la pièce item_<id>
  // (art/pieces/items.py). tab : l'onglet du sac ; price : ce qu'il vaudra en briques chez un marchand ; rare : une
  // trouvaille qu'il brandit. bait : ce qu'on peut mettre à l'hameçon.
  // Communs à toutes les zones : levels/common/items.json ; ceux de la zone : levels/<zone>/items.json (D75).
  var ITEMS = { ...LEVEL_DATA.common.items, ...LEVEL.items };
