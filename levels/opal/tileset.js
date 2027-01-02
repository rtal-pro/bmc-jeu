  // levels/opal/tileset.js
  // Le jeu de tuiles de la Côte d'Opale, zone 2 (D129). Ses sols, ses plantes et ses maisons sont ceux du premier village, gardés à la demande de
  // l'utilisateur et déclarés dans src/tilesets/opal_coast.js ; ce que la zone ajoute se déclare ici, jalon par jalon.

  // Les sols du jalon 2 (D130, art/pieces/opal_soils.py), du plus bas au plus haut. Les humeurs (D20) d'abord : elles se fondent dans le sable et l'herbe.
  paintedTerrain("opal_wet_sand", { nom: "sable mouillé", type: "sable", coins: true, traces: [0.36, 0.31, 0.3] });
  paintedTerrain("opal_turf", { nom: "pelouse rase", coins: true, semis: { p: 0.07, noms: ["opal_thrift", "opal_daisies", "opal_buttercups"], vent: 0.5 } });
  paintedTerrain("opal_bare_chalk", { nom: "craie à nu", coins: true });
  // Les galets recouvrent le pied de la falaise et le haut de la plage ; les parcelles, coupées net, recouvrent l'herbe.
  paintedTerrain("opal_shingle", { nom: "galets", coins: true });
  paintedTerrain("opal_plough", { nom: "labour", coins: true, traces: [0.25, 0.18, 0.15] });
  paintedTerrain("opal_stubble", { nom: "chaume", coins: true });
