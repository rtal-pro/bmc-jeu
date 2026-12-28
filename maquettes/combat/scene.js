// La scène : le fond du lieu, l'eau qui ondule, le temps qu'il fait, les dresseurs, les bestioles et les effets.
// Tout est dessiné en points du jeu sur un petit canevas que la page agrandit d'un nombre entier.
const D = JSON.parse(document.getElementById("donnees").textContent);
const CALME = matchMedia("(prefers-reduced-motion: reduce)").matches;
const image = (src) => { const i = new Image(); i.src = src; return i; };
const IMG = {
  figures: Object.fromEntries(Object.entries(D.figures).map(([nom, f]) => [nom, image(f.src)])),
  fonds: Object.fromEntries(Object.entries(D.fonds).map(([nom, src]) => [nom, image(src)])),
  socles: Object.fromEntries(Object.entries(D.socles).map(([nom, src]) => [nom, image(src)])),
  ailes: D.ailes.map(image), roseaux: D.roseaux.map(image), libellule: D.libellule.map(image)
};
const toutes = () => Object.values(IMG).flatMap((groupe) => Object.values(groupe));

const Scene = (() => {
  const toile = document.getElementById("scene"), c = toile.getContext("2d");
  const dock = document.getElementById("dock");
  const etat = { lieu: "marais", moment: "jour", meteo: "clair" };
  let S = 4, W = 0, H = 0, horizon = 0, secousse = 0, eclair = 0, temps = 0;
  const places = {};                                             // où se tient chacun, selon l'écran
  const neuf = (x) => ({ figure: null, dx: x, dy: 0, alpha: 1, blanc: 0, anim: "idle", debut: 0, ecrase: 1, boucle: true });
  const acteurs = { moi: neuf(0), lui: neuf(0), quinquin: { ...neuf(0), figure: "quinquin" }, minot: { ...neuf(0), figure: "minot" } };
  let particules = [], actif = null;
  const gouttes = Array.from({ length: 90 }, () => [Math.random(), Math.random(), 0.7 + Math.random() * 0.6]);
  const lucioles = Array.from({ length: 16 }, () => [Math.random(), Math.random(), Math.random() * 6]);

  function cadrer() {
    const large = innerWidth, haut = dock.offsetTop, portrait = innerHeight > innerWidth;
    S = Math.max(1, Math.ceil(large / 480), Math.floor(Math.min(large / (portrait ? 190 : 230), haut / (portrait ? 180 : 135))));
    W = Math.ceil(large / S); H = Math.ceil(haut / S);
    toile.width = W; toile.height = H;
    toile.style.width = `${W * S}px`; toile.style.height = `${H * S}px`;
    horizon = Math.min(138, Math.round(H * (portrait ? 0.46 : 0.5)));
    const sol = H - horizon, milieu = W / 2;
    if (portrait) {
      places.lui = [Math.min(W - 62, milieu + 34), horizon + Math.round(sol * 0.42)];
      places.minot = [W - 18, places.lui[1] - 7];
      places.moi = [Math.max(64, milieu - 34), H - 13];
      places.quinquin = [19, H - 22];
    } else {
      const ecart = Math.min(78, W * 0.2);
      places.lui = [milieu + ecart - 8, horizon + Math.round(sol * 0.53)];
      places.minot = [milieu + ecart + 46, places.lui[1] - 5];
      places.moi = [milieu - ecart + 2, H - 12];
      places.quinquin = [milieu - ecart - 54, H - 19];
    }
    c.imageSmoothingEnabled = false;
  }

  // Chaque image est teintée une fois par moment du jour, puis gardée : aucun filtre pendant le dessin (Safari n'a pas
  // toujours celui des canevas). Les figures ne prennent que la moitié de la lumière : elles restent lisibles la nuit.
  const teintes = new Map();
  const VOILES = { figure: { soir: "rgba(255, 120, 60, 0.16)", nuit: "rgba(24, 38, 110, 0.30)" }, decor: { soir: "rgba(150, 50, 60, 0.20)", nuit: "rgba(14, 24, 74, 0.56)" } };
  function teinte(source, genre = "decor") {
    if (etat.moment === "jour") return source;
    if (!teintes.has(source)) teintes.set(source, {});
    const faites = teintes.get(source);
    if (!faites[etat.moment]) {
      const copie = faites[etat.moment] = document.createElement("canvas"), k = copie.getContext("2d");
      copie.width = source.width; copie.height = source.height;
      k.drawImage(source, 0, 0);
      k.globalCompositeOperation = "source-atop";
      k.fillStyle = VOILES[genre][etat.moment];
      k.fillRect(0, 0, copie.width, copie.height);
    }
    return faites[etat.moment];
  }

  function pose(a) {
    const f = D.figures[a.figure], nom = f.anims[a.anim] ? a.anim : "idle", [depart, nombre] = f.anims[nom];
    let t = temps - a.debut, i;
    if (nom === "idle" && f.durees) {
      t = (t * 1000) % f.durees.reduce((s, d) => s + d, 0);
      for (i = 0; t > f.durees[i]; i++) t -= f.durees[i];
    } else {
      const cadence = nom === "idle" ? (nombre === 8 ? 8 : 4) : nom === "attack" ? nombre / 0.62 : nom === "hurt" ? 8 : 12;
      i = Math.floor(t * cadence);
      i = a.boucle ? i % nombre : Math.min(i, nombre - 1);
    }
    return [f, depart + i];
  }

  const PORTE_SON_OMBRE = new Set(["chauvelune", "briquol", "moustikik", "quinquin", "minot"]);
  const silhouette = document.createElement("canvas");
  function figurer(a, [x, y]) {
    if (!a.figure || a.alpha <= 0) return;
    const [f, i] = pose(a), px = Math.round(x + a.dx), py = Math.round(y + a.dy), pied = f.l === 64 && !["quinquin", "minot"].includes(a.figure) ? 58 : 59;
    if (!PORTE_SON_OMBRE.has(a.figure)) {
      c.fillStyle = `rgba(16, 20, 50, ${0.34 * a.alpha})`;
      for (const [dy, r] of [[-2, 14], [-1, 19], [0, 21], [1, 19], [2, 14]]) c.fillRect(px - r, Math.round(y) + dy, r * 2, 1);
    }
    c.globalAlpha = a.alpha;
    const haut = Math.round(f.h * a.ecrase);
    c.drawImage(teinte(IMG.figures[a.figure], "figure"), i * f.l, 0, f.l, f.h, px - 32, py - Math.round(pied * a.ecrase), f.l, haut);
    if (a.blanc > 0) {                                           // touché : tout blanc un instant
      silhouette.width = f.l; silhouette.height = f.h;
      const k = silhouette.getContext("2d");
      k.drawImage(IMG.figures[a.figure], i * f.l, 0, f.l, f.h, 0, 0, f.l, f.h);
      k.globalCompositeOperation = "source-in";
      k.fillStyle = "#fffdf0"; k.fillRect(0, 0, f.l, f.h);
      c.globalAlpha = a.alpha * a.blanc;
      c.drawImage(silhouette, px - 32, py - Math.round(pied * a.ecrase), f.l, haut);
    }
    c.globalAlpha = 1;
  }

  function fond() {
    const source = IMG.fonds[`${etat.lieu}-${etat.moment}`], x = Math.round(W / 2 - 240), y = horizon - 140;
    c.drawImage(source, x, y);
    nuages(x);
    const eau = D.eau[etat.lieu];
    if (eau) for (let r = eau[0]; r < eau[1] - 4; r++) {         // chaque rangée d'eau glisse un peu, plus près de nous
      const pres = (r - eau[0]) / (eau[1] - eau[0]);
      const glisse = Math.round(Math.sin(temps * 1.7 + r * 0.75) * (0.5 + pres * 1.5));
      if (glisse) c.drawImage(source, 0, r, 480, 1, x + glisse, y + r, 480, 1);
    }
    if (etat.lieu === "marais") {
      const aile = IMG.ailes[Math.floor(temps * 7) % 6];
      c.drawImage(teinte(aile), x + 361 - (aile.width >> 1), y + 74 - (aile.height >> 1));
      const vol = [x + 200 + Math.sin(temps * 0.5) * 90, horizon + 22 + Math.sin(temps * 1.3) * 9];
      if (etat.moment !== "nuit") c.drawImage(IMG.libellule[Math.floor(temps * 14) % 2], Math.round(vol[0]), Math.round(vol[1]));
    }
    if (etat.lieu === "ville") fanions(x, y);
    if (etat.lieu === "cote") mouettes();
    if (etat.moment === "nuit") for (const [u, v, p] of lucioles) {
      const force = Math.max(0, Math.sin(temps * 1.4 + p));
      if (etat.lieu === "cote" || force < 0.2) continue;
      c.fillStyle = `rgba(220, 255, 130, ${force})`;
      c.fillRect(Math.round(u * W + Math.sin(temps * 0.7 + p) * 9), Math.round(horizon + 12 + v * (H - horizon - 20) + Math.cos(temps + p) * 5), 1, 1);
    }
  }

  const NUAGES = [[0.1, 0.18, 34, 1.5], [0.45, 0.42, 24, 2.4], [0.78, 0.12, 42, 1.1], [0.95, 0.5, 20, 3]];
  function nuages() {
    const teint = { jour: ["#ffffff", "#d3e8f4"], soir: ["#ffc6a0", "#d97a86"], nuit: ["#34477c", "#28386a"] }[etat.moment];
    const gris = etat.meteo === "pluie" && etat.moment !== "nuit" ? ["#a7b6c4", "#7f90a4"] : teint;
    for (const [u, v, l, vitesse] of NUAGES) {
      const x = Math.round(((u * (W + 120) + temps * vitesse) % (W + 120)) - 60), y = Math.round(v * horizon * 0.7) + 6;
      if (etat.lieu === "ville" && v > 0.3) continue;
      [[0, 0.62, 3], [0.1, 0.3, 6], [0.4, 0.28, 8], [0.6, 0.3, 5]].forEach(([d, w, h]) => {
        c.fillStyle = gris[0]; c.fillRect(x + Math.round(d * l), y - h, Math.round(w * l), h);
        c.fillRect(x + Math.round(d * l) + 1, y - h - 1, Math.round(w * l) - 2, 1);
      });
      c.fillStyle = gris[0]; c.fillRect(x - 3, y - 2, l + 4, 3);
      c.fillStyle = gris[1]; c.fillRect(x - 1, y + 1, l, 1);
    }
  }
  function fanions(x, y) {                                       // la ducasse : des fanions entre les réverbères
    const teint = ["#d8432f", "#ffd23a", "#3f6fb3", "#fff6df", "#4fa34a"];
    for (const [a, b] of [[100, 196], [196, 292], [292, 388], [4, 100], [388, 476]]) for (let i = 0; i <= b - a; i++) {
      const u = i / (b - a), px = x + a + i, py = Math.round(y + 116 + Math.sin(u * Math.PI) * 9 + Math.sin(temps * 2 + u * 5) * 0.8);
      c.fillStyle = "#2a2a40"; c.fillRect(px, py, 1, 1);
      if (i % 9 === 4) { c.fillStyle = teint[((a + i) / 9 | 0) % 5]; c.fillRect(px - 2, py + 1, 5, 2); c.fillRect(px - 1, py + 3, 3, 1); c.fillRect(px, py + 4, 1, 1); }
    }
  }
  function mouettes() {
    for (let i = 0; i < 4; i++) {
      const x = Math.round((temps * (7 + i * 2) + i * 90) % (W + 40)) - 20, y = Math.round(horizon * (0.28 + i * 0.12) + Math.sin(temps + i) * 4), bat = Math.sin(temps * 7 + i * 2) > 0 ? 1 : -1;
      c.fillStyle = etat.moment === "nuit" ? "#7f92c4" : "#ffffff";
      c.fillRect(x - 3, y - bat, 2, 1); c.fillRect(x - 1, y, 3, 1); c.fillRect(x + 2, y - bat, 2, 1);
      c.fillStyle = "#4a5570"; c.fillRect(x - 4, y - bat * 2, 1, 1); c.fillRect(x + 4, y - bat * 2, 1, 1);
    }
  }
  function roseaux() {                                           // au premier plan, dans les coins, qui plient au vent
    if (etat.lieu !== "marais") return;
    for (const [n, x, bas] of [[0, 1, 22], [1, 17, 34], [1, W - 2, 14], [0, W - 20, 28]]) {
      const r = teinte(IMG.roseaux[n]);
      for (let y = 0; y < r.height; y += 2) {
        const plie = Math.round(Math.sin(temps * 1.2 + x) * 2.4 * (1 - y / r.height) ** 1.6);
        c.drawImage(r, 0, y, r.width, 2, x - (r.width >> 1) + plie, H + bas - r.height + y, r.width, 2);
      }
    }
  }
  function pluie() {
    if (etat.meteo !== "pluie") return;
    c.fillStyle = "rgba(30, 44, 84, 0.24)"; c.fillRect(0, 0, W, H);
    c.fillStyle = "rgba(214, 234, 255, 0.55)";
    for (const [u, v, w] of gouttes) {
      const t = (v + temps * 1.5 * w) % 1, x = Math.round(((u + 1 - t * 0.12) % 1) * W), y = Math.round(t * H);
      c.fillRect(x, y, 1, 4); c.fillRect(x - 1, y + 4, 1, 3);
      if (w > 1) { const s = (v * 7 + temps * 2) % 1, sx = Math.round(((u * 13) % 1) * W), sy = Math.round(horizon + 8 + ((v * 11) % 1) * (H - horizon - 10)); if (s < 0.3) c.fillRect(sx - 1, sy, 3, 1); }
    }
  }

  function socle(cle) {
    const [x, y] = places[cle], im = teinte(IMG.socles[etat.lieu]);
    c.drawImage(im, Math.round(x - im.width / 2), Math.round(y - 16));
  }
  function halo(cle) {                                           // à qui c'est : un anneau clair tourne sous la bestiole active
    const [x, y] = places[cle], couleur = cle === "moi" ? "#ffe07a" : "#8fd0ff";
    c.fillStyle = couleur;
    for (let i = 0; i < 56; i++) {
      if ((i + Math.floor(temps * 9)) % 7 > 3) continue;
      const a = (i / 56) * Math.PI * 2;
      c.fillRect(Math.round(x + Math.cos(a) * 45), Math.round(y - 1 + Math.sin(a) * 12), 2, 1);
    }
  }
  function fleche(cle) {
    const a = acteurs[cle], [x, y] = places[cle], b = Math.round(y - 62 + Math.sin(temps * 6) * 2), px = Math.round(x + a.dx);
    [["#1b2036", 5, 0, 5], ["#1b2036", 4, 5, 1], ["#1b2036", 3, 6, 1], ["#1b2036", 2, 7, 1], ["#1b2036", 1, 8, 1]].forEach(([k, r, dy, h]) => { c.fillStyle = k; c.fillRect(px - r, b + dy, r * 2 + 1, h); });
    c.fillStyle = cle === "moi" ? "#ffd23a" : "#6cbcf6";
    [[4, 1, 3], [3, 4, 1], [2, 5, 1], [1, 6, 1], [0, 7, 1]].forEach(([r, dy, h]) => c.fillRect(px - r, b + dy, r * 2 + 1, h));
  }

  // Un effet est une nuée de grains ; chacun a sa vitesse, sa pesanteur, sa durée et sa forme.
  function grain(p) { particules.push({ vx: 0, vy: 0, g: 0, vie: 0.6, age: 0, forme: "carre", taille: 2, ...p }); }
  const hasard = (a, b) => a + Math.random() * (b - a);
  const choix = (liste) => liste[Math.floor(Math.random() * liste.length)];
  const centre = (cle) => [places[cle][0] + acteurs[cle].dx, places[cle][1] - 24];
  function peindre(p) {
    const u = p.age / p.vie, x = Math.round(p.x), y = Math.round(p.y);
    if (p.age < 0) return;
    c.globalAlpha = u > 0.7 ? (1 - u) / 0.3 : 1;
    c.fillStyle = p.couleur;
    if (p.forme === "feuille") { c.fillRect(x - 2, y, 4, 2); c.fillRect(x - 1, y - 1, 4, 1); c.fillStyle = "#1f4a2c"; c.fillRect(x - 3, y + 1, 1, 1); }
    else if (p.forme === "flamme") { const r = Math.max(1, Math.round(p.taille * (1 - u * 0.6))); c.fillRect(x - r, y - r, r * 2, r * 2); c.fillStyle = "#ffe98a"; c.fillRect(x - (r >> 1), y - (r >> 1) + 1, r, r); }
    else if (p.forme === "bulle") { const r = p.taille; c.fillRect(x - r + 1, y - r, r * 2 - 2, 1); c.fillRect(x - r + 1, y + r - 1, r * 2 - 2, 1); c.fillRect(x - r, y - r + 1, 1, r * 2 - 2); c.fillRect(x + r - 1, y - r + 1, 1, r * 2 - 2); c.fillStyle = "#ffffff"; c.fillRect(x - 1, y - 1, 1, 1); }
    else if (p.forme === "vent") { const l = 12; for (let i = 0; i < l; i++) c.fillRect(x + i, y + Math.round(Math.sin((i + p.age * 40) * 0.5) * 2), 1, 1); }
    else if (p.forme === "etoile") { const r = Math.round(p.taille * (0.4 + u)); c.fillRect(x - r, y, r * 2 + 1, 1); c.fillRect(x, y - r, 1, r * 2 + 1); const q = r >> 1; for (const [i, j] of [[1, 1], [1, -1], [-1, 1], [-1, -1]]) c.fillRect(x + i * q, y + j * q, 1, 1); }
    else if (p.forme === "plus") { c.fillRect(x - 2, y, 5, 1); c.fillRect(x, y - 2, 1, 5); }
    else if (p.forme === "z") { c.fillRect(x, y, 5, 1); c.fillRect(x + 3, y + 1, 1, 1); c.fillRect(x + 2, y + 2, 1, 1); c.fillRect(x + 1, y + 3, 1, 1); c.fillRect(x, y + 4, 5, 1); }
    else c.fillRect(x, y, p.taille, p.taille);
    c.globalAlpha = 1;
  }
  const FORMES = { Verdure: "feuille", Braise: "flamme", Flotte: "bulle", Gadoue: "carre", Bourrasque: "vent", Brut: "etoile" };
  function projeter(type, de, vers, duree = 0.5) {
    const [ax, ay] = centre(de), [bx, by] = centre(vers), sens = Math.sign(bx - ax), teint = ECLATS[type];
    const nombre = type === "Bourrasque" ? 16 : 26;
    for (let i = 0; i < nombre; i++) {
      const retard = (i / nombre) * 0.32, y0 = ay + hasard(-4, 4), x0 = ax + sens * 20, g = type === "Gadoue" ? 260 : type === "Flotte" ? 120 : 0;
      grain({ x: x0, y: y0, age: -retard, vie: duree, vx: (bx - x0) / duree, vy: (by + hasard(-10, 10) - y0) / duree - (g * duree) / 2, g, couleur: choix(teint), forme: FORMES[type], taille: Math.round(hasard(2, 4)) });
    }
  }
  function eclater(type, vers, fort) {
    const [x, y] = centre(vers), teint = ECLATS[type];
    grain({ x, y, vie: 0.28, forme: "etoile", taille: fort ? 26 : 17, couleur: "#fffdf0" });
    for (let i = 0; i < (fort ? 34 : 20); i++) {
      const a = hasard(0, Math.PI * 2), v = hasard(30, fort ? 130 : 90);
      grain({ x: x + Math.cos(a) * 6, y: y + Math.sin(a) * 6, vx: Math.cos(a) * v, vy: Math.sin(a) * v - 20, g: 190, vie: hasard(0.35, 0.75), couleur: choix(teint), forme: type === "Bourrasque" ? "carre" : type === "Brut" ? "carre" : FORMES[type], taille: Math.round(hasard(1, 3)) });
    }
  }
  function monter(cle, couleurs, forme = "plus", nombre = 16) {
    const [x, y] = centre(cle);
    for (let i = 0; i < nombre; i++) grain({ x: x + hasard(-24, 24), y: y + hasard(6, 24), vy: hasard(-46, -22), vie: hasard(0.6, 1.1), age: -hasard(0, 0.4), couleur: choix(couleurs), forme });
  }

  let avant = 0;
  function image1(maintenant) {
    const dt = Math.min(0.05, (maintenant - avant) / 1000 || 0);
    avant = maintenant; temps += dt;
    c.setTransform(1, 0, 0, 1, 0, 0);
    if (secousse > 0 && !CALME) { c.translate(Math.round(hasard(-secousse, secousse)), Math.round(hasard(-secousse, secousse) / 2)); }
    secousse = Math.max(0, secousse - dt * 14);
    fond();
    socle("lui"); if (actif === "lui") halo("lui");
    figurer(acteurs.minot, places.minot); figurer(acteurs.lui, places.lui);
    socle("moi"); if (actif === "moi") halo("moi");
    figurer(acteurs.quinquin, places.quinquin); figurer(acteurs.moi, places.moi);
    for (const p of particules) { p.age += dt; if (p.age > 0) { p.vy += p.g * dt; p.x += p.vx * dt; p.y += p.vy * dt; } peindre(p); }
    particules = particules.filter((p) => p.age < p.vie);
    roseaux(); pluie();
    if (actif && acteurs[actif].alpha === 1) fleche(actif);
    if (eclair > 0) { c.fillStyle = `rgba(255, 253, 240, ${eclair * 0.5})`; c.fillRect(-9, -9, W + 18, H + 18); eclair -= dt * 5; }
    requestAnimationFrame(image1);
  }

  // Fait varier des grandeurs d'un acteur dans le temps ; rend une promesse.
  function mener(a, vers, duree, courbe = (t) => t * (2 - t)) {
    const de = Object.fromEntries(Object.keys(vers).map((k) => [k, a[k]])), t0 = temps;
    return new Promise((fini) => (function pas() {
      const u = Math.min(1, (temps - t0) / duree);
      for (const k in vers) a[k] = de[k] + (vers[k] - de[k]) * courbe(u);
      u < 1 ? requestAnimationFrame(pas) : fini();
    })());
  }
  const jouer = (cle, anim, boucle = false) => Object.assign(acteurs[cle], { anim, debut: temps, boucle });
  return {
    etat, acteurs, cadrer, mener, jouer, projeter, eclater, monter,
    demarrer: () => { cadrer(); requestAnimationFrame(image1); },
    secouer: (n) => { secousse = n; }, flasher: () => { if (!CALME) eclair = 1; },
    activer: (cle) => { actif = cle; },
    ecran: (cle, haut = 40) => [(places[cle][0] + acteurs[cle].dx) * S, (places[cle][1] - haut) * S],
    mesures: () => ({ S, W, H, horizon, places })
  };
})();
