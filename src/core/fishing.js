  // src/core/fishing.js
  // La pêche de Rodolphe (D43) : ses règles, ses tirages et sa jauge, repris de BMC_Quinquin_Peche_V03.zip
  // (sources/peche/peche.js). Tout le temps est en secondes. Depuis D47, plus la prise est rare, plus elle tend le fil
  // (strength) et plus le curseur change d'allure (sway).
  var FISHING = {
    waitMin: 2, waitMax: 5, hookWindow: 1.5, treasure: 0.1,
    tiers: ["Commune", "Peu commune", "Rare", "Très rare"],
    weights: [55, 25, 15, 5],
    widths: [0.39, 0.31, 0.235, 0.17], speeds: [0.6, 0.77, 0.94, 1.1],
    strengths: [0.8, 1, 1.2, 1.4], sways: [0.05, 0.12, 0.2, 0.28],
    // Sa répartition de test : ces deux-là sont peu communes à la pêche, communes au registre.
    temporary: { "BMC-008": "Peu commune", "BMC-014": "Peu commune" },
    // Ce que ramène une ligne sans appât : ses deux exemples d'abord, puis les objets de sa liste du même genre.
    useful: ["gaufre_lilloise", "gaufre_lilloise", "gaufre_lilloise", "flamiche", "soupe_poireaux", "moules_marinieres", "tarte_sucre", "pain_epices", "betises_cambrai"],
    treasures: ["coquille_nacree", "etoile_mer", "fossile_fougere", "clochette_doree", "ambre_moustique", "piece_or_ancienne"]
  };
  var fishingRank = (kind) => FISHING.temporary[kind.code] ?? kind.rarity;
  // Le tirage : { item } sans appât, { species } avec ; la largeur de la zone verte et la vitesse du curseur.
  function drawCatch(kinds, random) {
    const pick = (list) => list[Math.floor(random() * list.length)];
    if (!kinds) return random() < FISHING.treasure ? { item: pick(FISHING.treasures), width: 0.255, speed: 0.9, strength: 1, sway: 0.12 } : { item: pick(FISHING.useful), width: 0.4, speed: 0.6, strength: 0.7, sway: 0.04 };
    const pools = FISHING.tiers.map((name, tier) => ({ tier, weight: FISHING.weights[tier], pool: kinds.filter((kind) => fishingRank(kind) === name) })).filter((one) => one.pool.length);
    let left = random() * pools.reduce((total, one) => total + one.weight, 0);
    const { pool, tier } = pools.find((one) => (left -= one.weight) < 0) ?? pools.at(-1), kind = pick(pool);
    const power = Math.min(1, Math.max(0, (kind.stats.reduce((total, value) => total + value, 0) - 32) / 16));
    return { kind, width: FISHING.widths[tier] - 0.025 * power, speed: FISHING.speeds[tier] + 0.07 * power, strength: FISHING.strengths[tier] + 0.1 * power, sway: FISHING.sways[tier] };
  }
  function newCast(kinds, random) {
    const pick = drawCatch(kinds, random);
    const low = 0.04 + random() * (0.92 - pick.width);
    return { pick, low, high: low + pick.width, reverse: random() < 0.5, drift: random() * 6.283 };
  }
  function fishingCursor(cast, time) {
    const { speed, sway } = cast.pick, run = time * speed + sway * (Math.sin(time * 2.7 + cast.drift) + 0.5 * Math.sin(time * 5.3 + cast.drift * 2)) + 2;
    const place = 1 - Math.abs(1 - run % 2);
    return cast.reverse ? 1 - place : place;
  }
