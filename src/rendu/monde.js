  // src/rendu/monde.js
  var BORD = 14;
  var BLANC = [1, 1, 1];
  var relief = (c) => c.etage >= 4 && c.etage !== ETAGE_PONT ? c.etage - 3 : 0;
  // La lumière en relief (D11, lot 2). La lumière peinte dans les pièces, PAINTED_LIGHT, vient de
  // src/da/painted_light.js (fabriqué par art/build.py) ; les gains se règlent à l'œil sur la place (tâche 2.5).
  var RELIEF_SUN_GAIN = 0.5;       // part de la lumière peinte que le soleil de l'heure fait varier
  var RELIEF_LAMP_WRAP = 0.4;      // lumière d'une lampe sur une face tournée de côté (1 : comme la lumière plate)
  var LAMP_HEIGHT = 0.5;           // hauteur d'une lampe qui n'en donne pas, en cases
  // La fenêtre des décors autour de la vue, en cases : un décor dont le pied tombe jusqu'à 4 cases sous le bas de la vue,
  // 1 case au-dessus de son haut, 3 cases de côté, peut s'y voir. Un décor plus haut ou plus large est un « grand »
  // décor (rendu/pose.js), cherché dans une fenêtre à sa mesure.
  var DECOR_REACH_BELOW = 4;
  var DECOR_REACH_ABOVE = 1;
  var DECOR_REACH_SIDE = 3;
  // D34 : ce que construireEspace (rendu/pose.js) écrit sur le rendu, rangé quand on quitte un espace et repris au retour.
  var FIXED_GEOMETRY_TEXTURES = ["tChamp", "tStyleA", "tStyleB", "tFlux", "tStyleC"];
  var FIXED_GEOMETRY_KEYS = ["lotSol", "lotSurSol", "fixes", "aretes", "structures", "lampesFixes", "lueursFixes", "grandsFixes",
    "tallestFix", "widestFix", "champRect", ...FIXED_GEOMETRY_TEXTURES];
  // La percée (D26). La boîte du corps du héros, en cases : celle que le générateur garde hors des remparts
  // (art/maps/ramparts.py, HERO_LEFT, HERO_RIGHT, HERO_TALL).
  var HERO_HALF_WIDTH = 0.3;
  var HERO_HEIGHT = 1.55;
  var PERCEE_COVER = 0.33;          // part du corps cachée au-delà de laquelle le décor s'ouvre
  var PERCEE_FRONT = 0.25;          // un décor s'ouvre s'il se tient au moins à ce pas devant le héros, en cases
  // Le décor « percee » posé devant le héros qui cache le plus de son corps, s'il en cache plus du tiers : la fenêtre
  // s'ouvre alors sur le centre du corps ({ x, y } dans l'image, en cases ; pied : le pied du héros, les dessins posés
  // derrière lui ne s'ouvrent pas). Sinon null.
  function perceeAutourDuHeros(vus, heros, places) {
    if (!heros) return null;
    const left = heros.x - HERO_HALF_WIDTH, right = heros.x + HERO_HALF_WIDTH, bottom = heros.y - heros.haut, top = bottom - HERO_HEIGHT;
    let best = 0;
    for (const s of vus) {
      if (!s.percee || s.y < heros.y + PERCEE_FRONT) continue;
      const p = places[s.nom];
      if (!p) continue;
      const k = s.ech ?? 1, imageLeft = s.x - p.ax * k, imageTop = s.y - p.ay * k - (s.haut ?? 0);
      const across = Math.min(right, imageLeft + p.l * k) - Math.max(left, imageLeft);
      const down = Math.min(bottom, imageTop + p.hc * k) - Math.max(top, imageTop);
      if (across > 0 && down > 0) best = Math.max(best, across * down / (2 * HERO_HALF_WIDTH * HERO_HEIGHT));
    }
    return best > PERCEE_COVER ? { x: heros.x, y: bottom - HERO_HEIGHT / 2, pied: heros.y } : null;
  }
  var Rendu = class {
    constructor(canvas) {
      this.canvas = canvas;
      __publicField(this, "gl");
      __publicField(this, "pLot");
      __publicField(this, "pEau");
      __publicField(this, "pOmbre");
      __publicField(this, "pLum");
      __publicField(this, "pRed");
      __publicField(this, "pFlou");
      __publicField(this, "pFinal");
      __publicField(this, "ecran");
      __publicField(this, "tBruit");
      __publicField(this, "tPlanche", null);
      __publicField(this, "tChamp", null);
      __publicField(this, "champRect", [0, 0, 1, 1]);
      __publicField(this, "cScene");
      __publicField(this, "cReflet");
      __publicField(this, "cOmbre");
      __publicField(this, "cLit");
      __publicField(this, "cDemi");
      __publicField(this, "cQuartA");
      __publicField(this, "cQuartB");
      __publicField(this, "keptSpaces", new Map());   // D34 : la géométrie fixe des espaces quittés
      __publicField(this, "lotSol");
      __publicField(this, "lotSurSol");
      __publicField(this, "lotSprites");
      __publicField(this, "lotOmbres");
      __publicField(this, "lotOmbresEau");
      __publicField(this, "lotReflets");
      __publicField(this, "lotLueurs");
      __publicField(this, "lotDecalques");
      __publicField(this, "fixes", []);
      __publicField(this, "aretes", []);
      __publicField(this, "structures", []);
      __publicField(this, "lampesFixes", []);
      __publicField(this, "lueursFixes", []);
      __publicField(this, "hab");
      __publicField(this, "esp");
      // géométrie de la dernière image, pour convertir écran <-> cases
      __publicField(this, "vue", { l: 20, h: 11, px: 32, ech: 1, camX: 0, camY: 0 });
      __publicField(this, "froisse", /* @__PURE__ */ new Map());
      // herbes hautes qui frémissent : case -> trames restantes
      __publicField(this, "densite", 1);
      const gl = canvas.getContext("webgl2", { antialias: false, alpha: false, powerPreference: "high-performance" });
      if (!gl) throw new Error("WebGL2 indisponible");
      this.gl = gl;
      this.reliefOn = true;
      this.startGpu();
      // L'iPad peut reprendre la carte graphique à une page en arrière-plan (D76) : tout ce qu'elle gardait est refait à son retour.
      this.lost = false;
      canvas.addEventListener("webglcontextlost", (event) => {
        event.preventDefault();                          // sans quoi elle n'est jamais rendue
        this.lost = true;
      });
      canvas.addEventListener("webglcontextrestored", () => {
        for (const key of ["tPlanche", "tRelief", "cScene", "cReflet", "cOmbre", "cLit", "cDemi", "cQuartA", "cQuartB", ...FIXED_GEOMETRY_TEXTURES]) this[key] = null;
        this.keptSpaces.clear();
        this.startGpu();
        if (this.hab) this.definirHabillage(this.hab);
        this.lost = false;
      });
    }
    // Les programmes, les lots et les textures qui ne dépendent ni de l'habillage ni de l'espace.
    startGpu() {
      const gl = this.gl;
      this.pLot = programme(gl, VS_LOT, FS_LOT, ATTRIBUTS);
      const plein = (fs) => programme(gl, VS_ECRAN, fs, ["aPos"]);
      this.pEau = plein(FS_EAU);
      this.pOmbre = plein(FS_OMBRE);
      this.pLum = plein(FS_LUMIERE);
      this.pRed = plein(FS_REDUIRE);
      this.pFlou = plein(FS_FLOU);
      this.pFinal = plein(FS_FINAL);
      this.ecran = pleinEcran(gl);
      this.tBruit = this.bruit();
      this.lotSol = new ChunkedLot(gl, 4096);
      this.lotSurSol = new Lot(gl, 256, true);
      this.lotSprites = new Lot(gl, 1024);
      this.lotOmbres = new Lot(gl, 1024);
      this.lotOmbresEau = new Lot(gl, 64);
      this.lotReflets = new Lot(gl, 64);
      this.lotLueurs = new Lot(gl, 64);
      this.lotDecalques = new Lot(gl, 128);
      gl.disable(gl.DEPTH_TEST);
    }
    // Bruit lissé, répétable, quatre canaux indépendants : sert à l'eau, aux nuages, à la nuance du sol.
    bruit() {
      const N = 256, d = new Uint8Array(N * N * 4);
      for (let c = 0; c < 4; c++) {
        const octave = (n, sel) => {
          const g = new Float32Array(n * n);
          for (let i = 0; i < n * n; i++) g[i] = hacher(i % n, i / n | 0, sel);
          return (x, y) => {
            const fx = x / N * n, fy = y / N * n, xi = Math.floor(fx), yi = Math.floor(fy), tx = fx - xi, ty = fy - yi;
            const sx = tx * tx * (3 - 2 * tx), sy = ty * ty * (3 - 2 * ty);
            const a = g[yi % n * n + xi % n], b = g[yi % n * n + (xi + 1) % n], e = g[(yi + 1) % n * n + xi % n], f = g[(yi + 1) % n * n + (xi + 1) % n];
            return a + (b - a) * sx + (e - a) * sy + (a - b - e + f) * sx * sy;
          };
        };
        const o1 = octave(8, 11 + c * 7), o2 = octave(16, 23 + c * 7), o3 = octave(32, 37 + c * 7), o4 = octave(64, 53 + c * 7);
        for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
          const v = c === 3 ? o3(x, y) * 0.45 + o4(x, y) * 0.55 : o1(x, y) * 0.5 + o2(x, y) * 0.27 + o3(x, y) * 0.15 + o4(x, y) * 0.08;
          d[(y * N + x) * 4 + c] = Math.max(0, Math.min(255, Math.round((v - 0.5) * 1.7 * 255 + 127.5)));
        }
      }
      return texture(this.gl, null, N, N, true, true, d);
    }
    definirHabillage(h) {
      const gl = this.gl;
      if (this.tPlanche) gl.deleteTexture(this.tPlanche);
      this.hab = h;
      this.shownFrame = null;
      this.shownStrips = null;
      this.tPlanche = texture(gl, h.planche, 0, 0, !h.reglages.pixelNet);
      if (this.tRelief) gl.deleteTexture(this.tRelief);
      this.tRelief = h.plancheRelief ? texture(gl, h.plancheRelief, 0, 0, false) : texture(gl, null, 1, 1, false, false, new Uint8Array(4));
      this.forgetKeptSpaces();
      if (this.esp) this.construire();
    }
    // Pose à l'emplacement du personnage hors planche l'image `name`, couleur et relief (D39, src/da/pieces.js).
    showFrame(name) {
      if (this.shownFrame === name) return;
      this.shownFrame = name;
      const gl = this.gl, place = this.hab.places[LOOSE_FIGURE], piece = LOOSE_FRAMES.get(name), style = this.hab.style;
      gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, 1);
      for (const [sheet, drawing] of [[this.tPlanche, drawPiece(piece, style)], [this.tRelief, drawPieceRelief(piece, style) ?? blankPiece(piece, style)]]) {
        gl.bindTexture(gl.TEXTURE_2D, sheet);
        gl.texSubImage2D(gl.TEXTURE_2D, 0, place.x, place.y, gl.RGBA, gl.UNSIGNED_BYTE, drawing);
      }
    }
    // L'image `frame` de la bande `strip`, à l'emplacement `slot` (D42).
    showStrip(slot, strip, frame) {
      this.showPicture(slot, `${strip}:${frame}`, PIECE_IMAGES[strip], [frame * PIECE_IMAGES[strip].height, 0, PIECE_IMAGES[strip].height], [0, 0, PIECE_IMAGES[strip].height / WILD_FRAME], PIECE_IMAGES[strip].height / WILD_FRAME);
    }
    // from : le carré de l'image, en points ; to : le carré du dessin et sa taille, en cases ; span : le côté de l'emplacement.
    showPicture(slot, key, image, from, to, span) {
      const shown = this.shownStrips ?? (this.shownStrips = new Map());
      if (shown.get(slot) === key) return;
      const place = this.hab.places[slot], tile = this.hab.style.tuile;
      if (!image) return;
      shown.set(slot, key);
      const canvas = this.stripCanvas ?? (this.stripCanvas = document.createElement("canvas")), gl = this.gl;
      canvas.width = canvas.height = Math.round(span * tile);
      const context = canvas.getContext("2d");
      context.imageSmoothingEnabled = from[2] > to[2] * tile;                // réduite, elle se lisse
      context.imageSmoothingQuality = "high";
      context.drawImage(image, from[0], from[1], from[2], from[2], ...to.map((value) => Math.round(value * tile)), Math.round(to[2] * tile));
      gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, 1);
      gl.bindTexture(gl.TEXTURE_2D, this.tPlanche);
      gl.texSubImage2D(gl.TEXTURE_2D, 0, place.x, place.y, gl.RGBA, gl.UNSIGNED_BYTE, canvas);
    }
    // La lumière en relief (D11) : coupée, chaque point suit la lumière plate d'avant (comparaison, tests).
    definirRelief(actif) {
      this.reliefOn = actif;
    }
    // D34 : quitter un espace range sa géométrie fixe ; y revenir la reprend (le marais : 1,9 s épargnées à chaque
    // sortie d'un bâtiment). Redéfinir l'espace courant le reconstruit.
    definirEspace(e) {
      const leaving = Boolean(this.hab && this.esp && this.esp !== e);
      if (leaving) this.keptSpaces.set(this.esp, this.fixedGeometry());
      this.esp = e;
      this.froisse.clear();
      if (!this.hab) return;
      const kept = this.keptSpaces.get(e);
      if (kept) {
        this.keptSpaces.delete(e);
        Object.assign(this, kept);
        return;
      }
      if (leaving) this.freshGeometry();
      this.construire();
    }
    fixedGeometry() {
      return Object.fromEntries(FIXED_GEOMETRY_KEYS.map((key) => [key, this[key]]));
    }
    // Des lots et des textures neufs pour l'espace qu'on va construire : ceux de l'espace quitté restent gardés.
    freshGeometry() {
      this.lotSol = new ChunkedLot(this.gl, 4096);
      this.lotSurSol = new Lot(this.gl, 256, true);
      for (const key of FIXED_GEOMETRY_TEXTURES) this[key] = null;
    }
    // Un nouvel habillage rend fausse toute géométrie gardée : ses lots et ses textures sont libérés.
    forgetKeptSpaces() {
      const gl = this.gl;
      for (const kept of this.keptSpaces.values()) {
        for (const lot of [kept.lotSol, kept.lotSurSol]) {
          gl.deleteBuffer(lot.tampon);
          gl.deleteVertexArray(lot.vao);
        }
        for (const key of FIXED_GEOMETRY_TEXTURES) if (kept[key]) gl.deleteTexture(kept[key]);
      }
      this.keptSpaces.clear();
    }
    // ---------------------------------------------------------------- géométrie fixe d'un espace (rendu/pose.js)
    construire() {
      construireEspace(this);
    }
    // ---------------------------------------------------------------- tailles
    redimensionner(largeurCss, hauteurCss, dpr) {
      let k = Math.min(dpr, 2);
      const surface = largeurCss * hauteurCss * k * k, plafond = 34e5;
      if (surface > plafond) k *= Math.sqrt(plafond / surface);
      const w = Math.max(2, Math.round(largeurCss * k)), h = Math.max(2, Math.round(hauteurCss * k));
      this.densite = k;
      if (this.canvas.width !== w || this.canvas.height !== h) {
        this.canvas.width = w;
        this.canvas.height = h;
      }
    }
    mesurer() {
      const W = this.canvas.width, H = this.canvas.height, R = this.hab.reglages, T = this.hab.style.tuile;
      // Au moins 16 cases de haut en paysage, 13 de large en portrait (Rodolphe, 18/12 : « dézoomer un petit peu » ; avant :
      // 12,5 et 10,5). En pixels nets, l'échelle s'arrondit à l'entier : sur l'iPad, un pixel du dessin fait 3 pixels
      // d'écran en paysage (avant : 4) et 4 en portrait (avant : 5).
      const pxCase = W >= H ? Math.max(W / 28, H / 16) : Math.max(W / 13, H / 24);
      if (R.pixelNet) {
        const ech = Math.max(1, Math.round(pxCase / T));
        return { vw: Math.ceil(W / ech) + 1, vh: Math.ceil(H / ech) + 1, px: T, ech };
      }
      return { vw: W, vh: H, px: pxCase, ech: 1 };
    }
    // Cases visibles à l'écran (sans la marge d'un pixel calculé).
    champVisible() {
      const m = this.mesurer();
      return { l: this.canvas.width / m.ech / m.px, h: this.canvas.height / m.ech / m.px };
    }
    poser(lot, s) {
      const p = this.hab.places[s.nom];
      if (!p) return;
      const k = s.ech ?? 1, t = s.teinte ?? BLANC;
      lot.quad(s.x - p.ax * k, s.y - p.ay * k - (s.haut ?? 0), p.l * k, p.hc * k, p, [t[0], t[1], t[2], s.a ?? 1], s.y, s.vent ?? 0, s.phase ?? 0, s.miroir, s.revers ?? 0, s.bas);
    }
    // ---------------------------------------------------------------- une image
    dessiner(sc) {
      if (this.lost) return;
      const gl = this.gl, hab = this.hab, R = hab.reglages, P = hab.places, e = this.esp, amb = sc.amb;
      const { vw, vh, px, ech } = this.mesurer();
      const vl = vw / px, vhc = vh / px, W = this.canvas.width, H = this.canvas.height;
      const lisse = !R.pixelNet;
      // L'image de relief de la scène (D11) se dessine avec la planche de relief.
      this.cScene = cible(gl, vw, vh, lisse, this.cScene, Boolean(hab.plancheRelief));
      this.cReflet = cible(gl, vw, vh, true, this.cReflet);
      this.cOmbre = cible(gl, vw, vh, lisse, this.cOmbre);
      this.cLit = cible(gl, vw, vh, lisse, this.cLit);
      const dw = Math.max(1, vw >> 1), dh = Math.max(1, vh >> 1), qw = Math.max(1, vw >> 2), qh = Math.max(1, vh >> 2);
      this.cDemi = cible(gl, dw, dh, true, this.cDemi);
      this.cQuartA = cible(gl, qw, qh, true, this.cQuartA);
      this.cQuartB = cible(gl, qw, qh, true, this.cQuartB);
      let cx = sc.camX - W / ech / px / 2, cy = sc.camY - H / ech / px / 2, rx = 0, ry = 0;
      if (R.pixelNet) {
        const fx = cx * px, fy = cy * px, ix = Math.floor(fx), iy = Math.floor(fy);
        rx = fx - ix;
        ry = fy - iy;
        cx = ix / px;
        cy = iy / px;
      }
      this.vue = { l: W / ech / px, h: H / ech / px, px: px * ech / this.densite, ech, camX: cx + rx / px, camY: cy + ry / px };
      const { lotSprites: lS, lotOmbres: lO, lotOmbresEau: lE, lotReflets: lR, lotLueurs: lL, lotDecalques: lD } = this;
      lS.vider();
      lO.vider();
      lE.vider();
      lR.vider();
      lL.vider();
      lD.vider();
      const x0 = cx - DECOR_REACH_SIDE, x1 = cx + vl + DECOR_REACH_SIDE, y0 = cy - DECOR_REACH_ABOVE, y1 = cy + vhc + DECOR_REACH_BELOW;
      const vus = [];
      const [fixFrom, fixTo] = windowByKey(this.fixes, "y", y0, y1);
      for (let i = fixFrom; i < fixTo; i++) {
        const s = this.fixes[i];
        if (s.grand || s.x < x0 || s.x > x1) continue;
        if (s.froisse) {
          const f = this.froisse.get(Math.floor(s.y - 0.01) * 4096 + Math.floor(s.x));
          if (f) {
            vus.push({ ...s, x: s.x + Math.sin(f * 1.3 + (s.phase ?? 0)) * 0.07 * (f / 24) });
            continue;
          }
        }
        vus.push(s);
      }
      // Un grand décor (une tour du marais, 12 cases de haut) se voit dès que son image ou son reflet entre dans la vue,
      // son pied loin au-dessous ou au-dessus d'elle : on le cherche dans la fenêtre élargie du plus haut et du plus
      // large posés (pose.js), puis chacun est gardé sur sa propre image et son reflet (lot 5).
      const tall = this.tallestFix, wide = this.widestFix, vueX0 = cx, vueX1 = cx + vl, vueY0 = cy, vueY1 = cy + vhc;
      const [bigFrom, bigTo] = windowByKey(this.grandsFixes, "y", vueY0 - tall, vueY1 + tall);
      for (let i = bigFrom; i < bigTo; i++) {
        const s = this.grandsFixes[i], p = P[s.nom];
        if (s.x < vueX0 - wide || s.x > vueX1 + wide) continue;
        const k = s.ech ?? 1, left = s.x - p.ax * k, top = s.y - p.ay * k - (s.haut ?? 0), rise = s.y - top;
        const across = left + p.l * k >= vueX0 && left <= vueX1;
        const image = top + p.hc * k >= vueY0 && top <= vueY1;
        const mirrored = s.reflet && s.y + rise >= vueY0 && s.y <= vueY1;
        if (across && (image || mirrored)) vus.push(s);
      }
      this.percee = perceeAutourDuHeros(vus, sc.heros, P);
      for (const s of sc.sprites) {
        if (s.tri === void 0) s.tri = s.y;
        vus.push(s);
      }
      vus.sort((a, b) => a.tri - b.tri);
      for (const s of vus) {
        this.poser(lS, s);
        if (s.ombre) this.poser(lO, s);
        if (s.reflet) this.poser(lR, s);
      }
      const blanc = P.blanc;
      for (const t of sc.traits) {
        const dx = t.x1 - t.x0, dy = t.y1 - t.y0, n = Math.hypot(dx, dy) || 1, ex = -dy / n * t.ep / 2, ey = dx / n * t.ep / 2;
        lS.libre([t.x0 - ex, t.y0 - ey, t.x1 - ex, t.y1 - ey, t.x1 + ex, t.y1 + ey, t.x0 + ex, t.y0 + ey], blanc, t.coul);
      }
      for (const s of sc.decalques) this.poser(lD, s);
      const ox = amb.ombre[0], oy = amb.ombre[1];
      if (!e.interieur) {
        const [edgeFrom, edgeTo] = windowByKey(this.aretes, "y0", y0 - 2, y1 + 2);
        for (let i = edgeFrom; i < edgeTo; i++) {
          const a = this.aretes[i], vx = ox * a.d, vy = oy * a.d;
          if (vx * a.nx + vy * a.ny <= 0.02 || a.x0 < x0 - 2 || a.x0 > x1 + 2 || a.y0 < y0 - 2 || a.y0 > y1 + 2) continue;
          lO.libre([a.x0, a.y0, a.x1, a.y1, a.x1 + vx, a.y1 + vy, a.x0 + vx, a.y0 + vy], blanc, [1, 1, 1, 1]);
        }
        const [pierFrom, pierTo] = windowByKey(this.structures, "y", y0 - 8, y1 + 8);
        for (let i = pierFrom; i < pierTo; i++) {
          const s = this.structures[i];
          lE.libre([s.x + ox * s.h, s.y + oy * s.h, s.x + 1 + ox * s.h, s.y + oy * s.h, s.x + 1 + ox * s.h, s.y + 1 + oy * s.h, s.x + ox * s.h, s.y + 1 + oy * s.h], blanc, [1, 1, 1, 1]);
        }
        if (amb.nuit > 0.05) for (const s of this.lueursFixes) this.poser(lL, { ...s, a: amb.nuit });
      }
      for (const s of sc.lueurs) this.poser(lL, s);
      const lot = (mode, variation) => {
        const u = this.pLot.u;
        gl.useProgram(this.pLot.p);
        gl.uniform2f(u.uCam, cx, cy);
        gl.uniform2f(u.uVue, vl, vhc);
        gl.uniform1f(u.uPx, px);
        gl.uniform1f(u.uNet, R.pixelNet ? 1 : 0);
        gl.uniform1f(u.uTemps, sc.temps);
        gl.uniform1i(u.uMode, mode);
        gl.uniform2f(u.uOmbre, ox, oy);
        gl.uniform2f(u.uPlanche, hab.planche.width, hab.planche.height);
        gl.uniform1f(u.uVent, sc.vent);
        gl.uniform1f(u.uVariation, variation);
        gl.uniform4f(u.uPercee, 0, 0, 0, 0);
        gl.activeTexture(gl.TEXTURE0);
        gl.bindTexture(gl.TEXTURE_2D, this.tPlanche);
        gl.uniform1i(u.uTex, 0);
        gl.activeTexture(gl.TEXTURE1);
        gl.bindTexture(gl.TEXTURE_2D, this.tBruit);
        gl.uniform1i(u.uBruit, 1);
        gl.activeTexture(gl.TEXTURE2);
        gl.bindTexture(gl.TEXTURE_2D, this.tRelief);
        gl.uniform1i(u.uReliefAtlas, 2);
      };
      // Dans l'image de la scène, seuls les dessins écrivent le relief ; les ombres ne touchent qu'à la couleur ; l'eau
      // n'y écrit que l'éclat de la lune et des étoiles, son code lumière froid (lot 10, D37, FS_EAU).
      const hasReliefImage = Boolean(this.cScene.reliefTex);
      const reliefWritten = (written) => gl.drawBuffers([gl.COLOR_ATTACHMENT0, written && hasReliefImage ? gl.COLOR_ATTACHMENT1 : gl.NONE]);
      const vers = (c) => {
        gl.bindFramebuffer(gl.FRAMEBUFFER, c ? c.fbo : null);
        gl.viewport(0, 0, c ? c.w : W, c ? c.h : H);
      };
      const tex = (unite, t, u) => {
        gl.activeTexture(gl.TEXTURE0 + unite);
        gl.bindTexture(gl.TEXTURE_2D, t);
        gl.uniform1i(u, unite);
      };
      const melange = () => {
        gl.enable(gl.BLEND);
        gl.blendEquation(gl.FUNC_ADD);
        gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
      };
      const ombres = (l, surEau) => {
        if (!l.n || amb.forceOmbre < 0.02) return;
        vers(this.cOmbre);
        gl.clearColor(0, 0, 0, 0);
        gl.clear(gl.COLOR_BUFFER_BIT);
        gl.enable(gl.BLEND);
        gl.blendEquation(gl.MAX);
        gl.blendFunc(gl.ONE, gl.ONE);
        lot(2, 0);
        l.dessiner();
        vers(this.cScene);
        reliefWritten(false);
        gl.blendEquation(gl.FUNC_ADD);
        gl.blendFunc(gl.DST_COLOR, gl.ZERO);
        const u = this.pOmbre.u;
        gl.useProgram(this.pOmbre.p);
        tex(0, this.cOmbre.tex, u.uOmbres);
        tex(1, this.tChamp, u.uChamp);
        gl.uniform3fv(u.uTeinte, amb.teinteOmbre);
        gl.uniform1f(u.uForce, amb.forceOmbre);
        gl.uniform1f(u.uSurEau, surEau ? 1 : 0);
        gl.uniform2f(u.uCam, cx, cy);
        gl.uniform2f(u.uVue, vl, vhc);
        gl.uniform4fv(u.uChampRect, this.champRect);
        this.ecran();
        reliefWritten(true);
      };
      vers(this.cReflet);
      gl.clearColor(0, 0, 0, 0);
      gl.clear(gl.COLOR_BUFFER_BIT);
      melange();
      lot(1, 0);
      lR.dessiner();
      vers(this.cScene);
      reliefWritten(true);
      if (hasReliefImage) gl.clearBufferfv(gl.COLOR, 1, [0, 0, 0, 0]);
      reliefWritten(false);
      gl.disable(gl.BLEND);
      if (e.interieur) {
        gl.clearColor(0.05, 0.05, 0.08, 1);
        gl.clear(gl.COLOR_BUFFER_BIT);
      } else {
        const u = this.pEau.u;
        gl.useProgram(this.pEau.p);
        gl.uniform2f(u.uCam, cx, cy);
        gl.uniform2f(u.uVue, vl, vhc);
        gl.uniform1f(u.uPx, px);
        gl.uniform1f(u.uNet, R.pixelNet ? 1 : 0);
        gl.uniform1f(u.uTemps, sc.temps);
        gl.uniform1f(u.uPaliers, R.eauPaliers);
        gl.uniform1f(u.uJour, amb.jour);
        gl.uniform1f(u.uRasant, Math.min(1, Math.abs(amb.ombre[0]) / 1.9) ** 2 * Math.min(1, amb.jour * 1.4));
        tex(0, this.tChamp, u.uChamp);
        tex(1, this.tBruit, u.uBruit);
        tex(2, this.cReflet.tex, u.uReflet);
        tex(3, this.tStyleA, u.uStyleA);
        tex(4, this.tStyleB, u.uStyleB);
        tex(5, this.tFlux, u.uFlux);
        tex(6, this.tStyleC, u.uStyleC);
        gl.uniform1f(u.uNuages, amb.nuages * R.nuages);
        gl.uniform1f(u.uBrume, amb.brume ?? 0);
        gl.uniform4fv(u.uChampRect, this.champRect);
        gl.uniform3fv(u.uEcume, hexVersRvb(R.ecume));
        gl.uniform3fv(u.uCiel, amb.ciel);
        gl.uniform3fv(u.uSoleil, amb.soleil);
        reliefWritten(true);
        this.ecran();
      }
      reliefWritten(true);
      melange();
      lot(0, R.variationSol);
      this.solDessine = this.lotSol.drawVisible(cx, cy, cx + vl, cy + vhc);
      ombres(lE, true);
      melange();
      lot(0, 0);
      this.lotSurSol.dessiner();
      lD.dessiner();
      ombres(lO, false);
      melange();
      lot(0, 0);
      const percee = this.percee;
      if (percee) gl.uniform4f(this.pLot.u.uPercee, percee.x, percee.y, percee.pied, 1);
      lS.dessiner();
      vers(this.cLit);
      gl.disable(gl.BLEND);
      {
        const u = this.pLum.u, lampes = [];
        // Lampes fixes (maisons, braseros, torches) : celles de la vue d'abord, les plus proches du centre ;
        // une flamme vacille. Seize au plus, la place des lampes du jeu (héros, lucioles) comprise.
        if (!e.interieur && amb.nuit > 0.05) {
          const mx = cx + vl / 2, my = cy + vhc / 2, vues = [];
          for (const l of this.lampesFixes) {
            const rayon = l.rayon ?? 2.7;
            if (l.x < cx - rayon || l.x > cx + vl + rayon || l.y < cy - rayon || l.y > cy + vhc + rayon) continue;
            const vac = l.flamme ? 0.86 + 0.14 * Math.sin(sc.temps * 9.1 + l.x * 3.7) * Math.sin(sc.temps * 5.3 + l.y * 2.1) : 1;
            vues.push({ x: l.x, y: l.y, rayon, force: amb.nuit * (l.force ?? 0.62) * vac, coul: l.coul ?? [1, 0.74, 0.42], haut: l.haut, devant: l.devant, d: (l.x - mx) ** 2 + (l.y - my) ** 2 });
          }
          vues.sort((a, b) => a.d - b.d);
          for (const l of vues) if (lampes.length < 16 - Math.min(4, sc.lampes.length)) lampes.push(l);
        }
        for (const l of sc.lampes) if (lampes.length < 16) lampes.push(l);
        const pos = new Float32Array(64), coul = new Float32Array(48), offsets = new Float32Array(32);
        lampes.forEach((l, i) => {
          pos.set([l.x, l.y, l.rayon, l.force], i * 4);
          coul.set(l.coul, i * 3);
          offsets.set([l.haut ?? LAMP_HEIGHT, l.devant ?? 0], i * 2);
        });
        gl.useProgram(this.pLum.p);
        tex(0, this.cScene.tex, u.uScene);
        tex(1, this.tBruit, u.uBruit);
        gl.uniform2f(u.uCam, cx, cy);
        gl.uniform2f(u.uVue, vl, vhc);
        gl.uniform1f(u.uPx, px);
        gl.uniform1f(u.uNet, R.pixelNet ? 1 : 0);
        gl.uniform1f(u.uTemps, sc.temps);
        gl.uniform1f(u.uNuages, e.interieur ? 0 : amb.nuages * R.nuages);
        gl.uniform3fv(u.uAmbiant, amb.ambiant);
        gl.uniform4fv(u.uLampes, pos);
        gl.uniform3fv(u.uLampesCoul, coul);
        gl.uniform1i(u.uNbLampes, lampes.length);
        // D11 : le soleil vient à l'opposé des ombres portées de l'heure (amb.ombre : déplacement par case de hauteur),
        // à la hauteur de la lumière peinte : un sol, même bosselé, garde alors sa luminosité peinte à toute heure,
        // et seul le côté d'où vient le soleil tourne (relecture du lot 2 : un soleil plus haut éclaircissait tout
        // le pavé de la place à midi).
        const [shadowX, shadowY] = amb.ombre;
        const sunScale = Math.hypot(PAINTED_LIGHT[0], PAINTED_LIGHT[1]) / Math.hypot(shadowX, shadowY);
        tex(2, this.cScene.reliefTex ?? this.tRelief, u.uReliefMap);   // sans image de relief : la planche vide d'un point, aucun relief
        gl.uniform1f(u.uReliefOn, this.reliefOn ? 1 : 0);
        gl.uniform3f(u.uSunDirection, -shadowX * sunScale, -shadowY * sunScale, PAINTED_LIGHT[2]);
        gl.uniform3fv(u.uPaintedLight, PAINTED_LIGHT);
        gl.uniform1f(u.uSunGain, RELIEF_SUN_GAIN);
        gl.uniform1f(u.uDaylight, amb.jour);
        gl.uniform1f(u.uLampWrap, RELIEF_LAMP_WRAP);
        gl.uniform2fv(u.uLampOffsets, offsets);
        this.ecran();
      }
      gl.enable(gl.BLEND);
      gl.blendEquation(gl.FUNC_ADD);
      gl.blendFunc(gl.ONE, gl.ONE);
      lot(0, 0);
      lL.dessiner();
      gl.disable(gl.BLEND);
      const passe = (p, src, dst, f) => {
        vers(dst);
        gl.useProgram(p.p);
        tex(0, src.tex, p.u.uTex);
        f(p.u);
        this.ecran();
      };
      passe(this.pRed, this.cLit, this.cDemi, (u) => gl.uniform2f(u.uTexel, 1 / vw, 1 / vh));
      passe(this.pRed, this.cDemi, this.cQuartA, (u) => gl.uniform2f(u.uTexel, 1 / dw, 1 / dh));
      passe(this.pFlou, this.cQuartA, this.cQuartB, (u) => gl.uniform2f(u.uPas, 1 / qw, 0));
      passe(this.pFlou, this.cQuartB, this.cQuartA, (u) => gl.uniform2f(u.uPas, 0, 1 / qh));
      vers(null);
      {
        const u = this.pFinal.u;
        gl.useProgram(this.pFinal.p);
        tex(0, this.cLit.tex, u.uImage);
        tex(1, this.cQuartA.tex, u.uFlou);
        gl.uniform2f(u.uTailleV, vw, vh);
        gl.uniform2f(u.uEcran, W, H);
        gl.uniform1f(u.uEchelle, ech);
        gl.uniform2f(u.uReste, rx, ry);
        gl.uniform1f(u.uHalo, R.halo * (0.75 + amb.nuit * 0.6));
        gl.uniform1f(u.uMaquette, R.maquette * sc.maquette);
        gl.uniform1f(u.uVignette, R.vignette + amb.nuit * 0.12);
        gl.uniform1f(u.uSat, R.saturation);
        gl.uniform1f(u.uFondu, sc.fondu);
        this.ecran();
      }
      for (const [k, v] of this.froisse) {
        if (v <= 1) this.froisse.delete(k);
        else this.froisse.set(k, v - 1);
      }
    }
  };

