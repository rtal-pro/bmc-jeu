  // src/core/types.ts
  var SUD = 0;
  var NORD = 1;
  var DX = [0, 0, -1, 1];
  var DY = [1, -1, 0, 0];
  var OPPOSE = [1, 0, 3, 2];
  var ETAGE_LIBRE = 0;
  var ETAGE_EAU = 1;
  var ETAGE_SOL = 3;
  var ETAGE_PONT = 15;
  var TYPES = {
    sol: { nom: "sol", bloque: false, etage: null, eau: false },
    sable: { nom: "sable", bloque: false, etage: null, eau: false },
    herbe_haute: { nom: "herbe haute", bloque: false, etage: null, eau: false },
    ponton: { nom: "ponton", bloque: false, etage: ETAGE_SOL, eau: false },
    escalier: { nom: "escalier", bloque: false, etage: ETAGE_LIBRE, eau: false },
    pont: { nom: "pont", bloque: false, etage: ETAGE_PONT, eau: false },
    eau_calme: { nom: "eau calme", bloque: false, etage: ETAGE_EAU, eau: true },
    eau_profonde: { nom: "eau profonde", bloque: false, etage: ETAGE_EAU, eau: true },
    mur: { nom: "mur", bloque: true, etage: null, eau: false },
    rebord: { nom: "rebord", bloque: true, etage: null, eau: false },
    porte: { nom: "porte", bloque: false, etage: null, eau: false },
    vide: { nom: "vide", bloque: true, etage: ETAGE_EAU, eau: false }
  };
  // Les motifs que le moteur connaît sans jeu de tuiles : l'eau. Les autres viennent des jeux de tuiles (src/tilesets/,
  // D15) ; les types de case ci-dessus sont la grammaire des cartes, que tout jeu de tuiles emploie.
  var MOTIFS = {
    eau: { type: "eau_calme", couche: "sol", nom: "eau calme" },
    eau_profonde: { type: "eau_profonde", couche: "sol", nom: "eau profonde" }
  };

