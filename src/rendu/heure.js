  // src/rendu/heure.js
  var CLES = [
    { h: 0, ambiant: [0.27, 0.34, 0.62], ciel: [0.08, 0.12, 0.3], soleil: [0.55, 0.66, 0.95], ox: 0.5, force: 0.14, nuit: 1 },
    { h: 5, ambiant: [0.3, 0.36, 0.64], ciel: [0.12, 0.15, 0.34], soleil: [0.55, 0.66, 0.95], ox: 0.7, force: 0.12, nuit: 1 },
    { h: 6.3, ambiant: [0.86, 0.66, 0.66], ciel: [0.98, 0.62, 0.56], soleil: [1, 0.72, 0.5], ox: -1.9, force: 0.26, nuit: 0.3 },
    { h: 7.5, ambiant: [1, 0.88, 0.78], ciel: [0.85, 0.8, 0.86], soleil: [1, 0.86, 0.66], ox: -1.5, force: 0.36, nuit: 0 },
    { h: 10, ambiant: [1.02, 1, 0.95], ciel: [0.62, 0.82, 1], soleil: [1, 0.98, 0.9], ox: -0.7, force: 0.42, nuit: 0 },
    { h: 13, ambiant: [1.06, 1.04, 1], ciel: [0.6, 0.82, 1], soleil: [1, 1, 0.94], ox: 0.15, force: 0.44, nuit: 0 },
    { h: 16.5, ambiant: [1.04, 0.98, 0.88], ciel: [0.66, 0.8, 0.96], soleil: [1, 0.92, 0.74], ox: 0.95, force: 0.4, nuit: 0 },
    { h: 18.7, ambiant: [1, 0.72, 0.52], ciel: [1, 0.58, 0.36], soleil: [1, 0.62, 0.3], ox: 1.9, force: 0.3, nuit: 0.25 },
    { h: 20, ambiant: [0.5, 0.44, 0.68], ciel: [0.3, 0.24, 0.5], soleil: [0.7, 0.6, 0.8], ox: 1.2, force: 0.12, nuit: 0.8 },
    { h: 21.5, ambiant: [0.27, 0.34, 0.62], ciel: [0.08, 0.12, 0.3], soleil: [0.55, 0.66, 0.95], ox: 0.5, force: 0.14, nuit: 1 },
    { h: 24, ambiant: [0.27, 0.34, 0.62], ciel: [0.08, 0.12, 0.3], soleil: [0.55, 0.66, 0.95], ox: 0.5, force: 0.14, nuit: 1 }
  ];
  var mel = (a, b, k) => a.map((v, i) => v + (b[i] - v) * k);
  function ambiance(heure) {
    const h = (heure % 24 + 24) % 24;
    let i = 0;
    while (i < CLES.length - 2 && CLES[i + 1].h <= h) i++;
    const a = CLES[i], b = CLES[i + 1], q = (h - a.h) / (b.h - a.h), k = q * q * (3 - 2 * q);
    const nuit = a.nuit + (b.nuit - a.nuit) * k;
    return {
      ambiant: mel(a.ambiant, b.ambiant, k),
      ciel: mel(a.ciel, b.ciel, k),
      soleil: mel(a.soleil, b.soleil, k),
      ombre: [a.ox + (b.ox - a.ox) * k, 0.36],
      forceOmbre: a.force + (b.force - a.force) * k,
      teinteOmbre: [0.36 - nuit * 0.12, 0.38 - nuit * 0.1, 0.62],
      heure: h,                      // l'heure du jour, de 0 à 24 (les lampes des maisons, lot 10)
      jour: 1 - nuit,
      nuit,
      nuages: 0.2 * (1 - nuit),
      // La brume du matin (lot 3) : elle monte de l'eau calme à l'aube, la plus épaisse vers 6 h 30, partie à 9 h.
      brume: Math.max(0, 1 - Math.abs(h - 6.5) / 2.5) ** 1.5
    };
  }
  var AMBIANCE_INTERIEUR = {
    ambiant: [0.98, 0.9, 0.78],
    ciel: [0.5, 0.5, 0.5],
    soleil: [1, 1, 1],
    ombre: [0.25, 0.2],
    forceOmbre: 0.22,
    teinteOmbre: [0.4, 0.36, 0.5],
    jour: 1,
    nuit: 0,
    nuages: 0
  };

