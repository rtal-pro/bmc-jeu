  // src/da/motifs.js
  // Les petits dessins du moteur, tracés au pinceau (src/da/pinceau.js) à la fabrication de la planche : les berges
  // au pied de la terre ferme, le panneau, et les effets (pêche, pas dans le sable, fumée, feuilles). Tout le reste
  // de ce que montre le jeu est peint par art/ (src/da/pieces.js, D12, D15, D16).
  var liste = [];
  var graine = (nom) => {
    let h = 7;
    for (let i = 0; i < nom.length; i++) h = Math.imul(h, 31) + nom.charCodeAt(i) >>> 0;
    return h;
  };
  function objet(nom, l, h, ax, ay, f, fini = { contour: true, volume: true }, jointif = false) {
    liste.push({
      nom,
      l,
      h,
      ax,
      ay,
      jointif,
      dessin: (st, pal) => {
        const t = new Toile(st, pal, l, h);
        f(t, creerAlea(graine(nom)));
        return t.finir(fini);
      }
    });
  }
  var tuile = (nom, f, l = 1, h = 1) => objet(nom, l, h, 0, 0, f, { grain: 4 }, true);
  // Les berges : la terre ferme qui surplombe l'eau, au nord (s) ou sur les côtés (e, o) d'une case d'eau.
  tuile("berge_e", (t, a) => {
    t.r(0, 0, 0.26, 1, "roche", 0.34);
    t.r(0.2, 0, 0.1, 1, "roche", 0.12);
    for (let i = 0; i < 2 + t.detail; i++) t.r(0.03, suivant(a) * 0.85, 0.12, 0.07, "roche", 0.6);
    t.alpha(0.35).r(0.3, 0, 0.16, 1, "noir", 0.1).alpha(1);
  }, 0.5, 1);
  tuile("berge_o", (t, a) => {
    t.alpha(0.35).r(0.04, 0, 0.16, 1, "noir", 0.1).alpha(1);
    t.r(0.24, 0, 0.26, 1, "roche", 0.5);
    t.r(0.2, 0, 0.1, 1, "roche", 0.16);
    for (let i = 0; i < 2 + t.detail; i++) t.r(0.34, suivant(a) * 0.85, 0.12, 0.07, "roche", 0.78);
  }, 0.5, 1);
  tuile("berge_s", (t, a) => {
    t.r(0, 0, 1, 0.62, "roche", 0.4);
    t.r(0, 0.5, 1, 0.14, "roche", 0.14);
    for (let i = 0; i < 3 + t.detail; i++) {
      const x = suivant(a) * 0.8, y = 0.08 + suivant(a) * 0.36;
      t.r(x, y, 0.16, 0.06, "roche", 0.66);
      t.r(x, y + 0.06, 0.16, 0.04, "roche", 0.2);
    }
    t.alpha(0.3).r(0, 0.64, 1, 0.1, "noir", 0.1).alpha(1);
  }, 1, 0.75);
  objet("panneau", 1, 1.25, 0.5, 1.16, (t) => {
    t.alpha(0.25).e(0.5, 1.15, 0.24, 0.06, "noir", 0.1).alpha(1);
    t.r(0.44, 0.6, 0.12, 0.56, "bois", 0.3);
    t.r(0.44, 0.6, 0.04, 0.56, "bois", 0.55);
    t.rr(0.1, 0.14, 0.8, 0.54, 0.05, "bois", 0.24);
    t.rr(0.15, 0.19, 0.7, 0.44, 0.03, "bois", 0.62);
    t.r(0.15, 0.19, 0.7, 0.06, "bois", 0.86);
    t.tr(0.25, 0.36, 0.75, 0.36, 0.035, "bois", 0.26);
    t.tr(0.25, 0.48, 0.62, 0.48, 0.035, "bois", 0.26);
  });
  var effet = (nom, l, h, f) => objet(nom, l, h, l / 2, h / 2, f, { contour: false, volume: false, doux: 0, grain: 0 });
  effet("blanc", 0.25, 0.25, (t) => t.r(0, 0, 0.25, 0.25, "blanc", 1));
  effet("goutte", 0.25, 0.25, (t) => t.e(0.125, 0.125, 0.06, 0.07, "blanc", 1));
  effet("bouchon", 0.5, 0.5, (t) => {
    t.e(0.25, 0.27, 0.11, 0.11, "blanc", 0.95);
    t.p([[0.14, 0.27], [0.36, 0.27], [0.33, 0.17], [0.25, 0.14], [0.17, 0.17]], "rouge", 0.6);
    t.tr(0.25, 0.16, 0.25, 0.06, 0.03, "noir", 0.2);
  });
  effet("onde", 1, 0.5, (t) => {
    t.anneau(0.5, 0.25, 0.42, 0.18, 0.04, "blanc", 1);
  });
  // La tache sous l'eau (D47) : quelqu'un nage là, on ne sait pas qui. Trois images, son contour ondule.
  for (let i = 0; i < 3; i++) effet(`water_blob${i}`, 2, 1.25, (t) => {
    const lean = (i - 1) * 0.05;
    for (const [alpha, wide, high] of [[0.3, 0.92, 0.5], [0.45, 0.76, 0.38], [0.6, 0.55, 0.26]]) {
      t.alpha(alpha).e(1, 0.625, wide * 0.86, high, "blanc", 1).e(0.72 + lean, 0.6 - lean, wide * 0.6, high * 0.82, "blanc", 1).e(1.28 + lean, 0.65 + lean, wide * 0.6, high * 0.82, "blanc", 1);
    }
    t.alpha(1);
  });
  effet("bulle", 1, 1, (t) => {
    t.rr(0.16, 0.1, 0.68, 0.62, 0.16, "noir", 0.2);
    t.p([[0.4, 0.68], [0.5, 0.92], [0.6, 0.68]], "noir", 0.2);
    t.rr(0.2, 0.14, 0.6, 0.54, 0.13, "blanc", 1);
    t.p([[0.44, 0.66], [0.5, 0.84], [0.56, 0.66]], "blanc", 1);
    t.rr(0.455, 0.2, 0.09, 0.28, 0.04, "rouge", 0.5);
    t.e(0.5, 0.58, 0.05, 0.05, "rouge", 0.5);
  });
  effet("feuille", 0.5, 0.5, (t) => {
    t.p([[0.12, 0.3], [0.26, 0.16], [0.4, 0.24], [0.3, 0.38]], "feuille", 0.62);
    t.tr(0.14, 0.3, 0.38, 0.25, 0.02, "feuille", 0.24);
  });
  effet("fumee", 0.5, 0.5, (t) => {
    t.alpha(0.6).e(0.25, 0.27, 0.18, 0.16, "blanc", 0.7).e(0.22, 0.23, 0.12, 0.1, "blanc", 1).alpha(1);
  });
  effet("trace", 0.5, 0.5, (t) => {
    t.alpha(0.5).e(0.17, 0.25, 0.06, 0.09, "sable", 0.1).e(0.33, 0.25, 0.06, 0.09, "sable", 0.1).alpha(1);
  });
  var EMPLACEMENTS = liste;
