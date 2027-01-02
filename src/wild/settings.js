  // src/wild/settings.js
  // Les réglages des bestioles sauvages (D42), tous provisoires, tous ici. Durées en images du jeu (60 par seconde),
  // distances en cases.
  var WILD = {
    period: 18000,                                  // au bout de ce temps, hors de vue, on retire qui est là
    presence: { "Commune": 0.85, "Rare": 0.5, "Très rare": 0.2 },
    weight: { "Commune": 55, "Rare": 15, "Très rare": 5 },   // qui vient à l'appât
    dusk: 20, dawn: 6,                              // celles qui ne sortent que la nuit : levels/<zone>/creatures.json (D75)
    near: 5,                                        // elles vivent jusqu'à cette distance hors de l'écran
    step: 34, rest: [70, 260], roam: 4,             // un pas, une pause, l'écart à sa place
    hide: { cycle: 1500, rustle: 150, hop: 20, out: 620 },   // le fourré tremble, elle bondit dehors, reste, rentre
    reach: 2.3, touch: 0.9,                         // engager : assez près ; toucher du doigt
    back: 36000,                                    // une adoptée : une autre vient à sa place après une demi-journée
    // L'épuisette (V18 : à 50 % de Forme ou moins ; un raté l'énerve de 20 points). chance, en %, [ordinaire, rare], selon les niveaux
    // (D95) : la sauvage est plus forte que celle qui combat ; elle ne l'est pas ; elle a au moins `gap` niveaux de moins.
    net: { most: 50, gap: 5, chance: { stronger: [30, 25], usual: [50, 40], weaker: [70, 50] }, anger: 20, flee: 0.3 },
    shadow: 4, surprise: 15,
    bait: { longPress: 14, flight: 26, size: 0.34, wait: [150, 330], eat: 540, empty: 240, walk: 8, water: { near: 1.6, shadows: 3, every: [150, 420], last: 3600 } }
  };
  // La chance de l'épuisette, en %, la même sur la carte et en combat (D95). La rareté est celle que montre la carte de la rencontre.
  function netChance(kind, wildLevel, fighterLevel) {
    const { gap, chance } = WILD.net, rare = ["Commune", "Peu commune"].includes(kind.rarity) ? 0 : 1;
    return (wildLevel > fighterLevel ? chance.stronger : fighterLevel - wildLevel >= gap ? chance.weaker : chance.usual)[rare];
  }
  // Adopter (règles de la V18) : ce que chaque rôle a d'agressivité au départ ; un rôle inconnu vaut 48.
  var TEMPER = { "Attaque": 61, "Protection": 45, "Vitesse": 53, "Soutien": 35, "Perturbation": 57 };
  // Les cinq paliers, de 0 à 4, du respect (l'honneur de Quinquin, D124) comme de l'humeur.
  var respectTier = (value) => Math.min(4, Math.floor(value / 20));
  var tierBonus = (value) => 5 * (respectTier(value) - 2);
