  // src/rendu/monde.js
  var BORD = 14;
  var BLANC = [1, 1, 1];
  var relief = (c) => c.etage >= 4 && c.etage !== ETAGE_PONT ? c.etage - 3 : 0;
  // D34 : ce que construireEspace (rendu/pose.js) écrit sur le rendu, rangé quand on quitte un espace et repris au retour.
  var FIXED_GEOMETRY_TEXTURES = ["tChamp", "tStyleA", "tStyleB", "tFlux", "tStyleC"];
  var FIXED_GEOMETRY_KEYS = ["lotSol", "lotSurSol", "fixes", "aretes", "structures", "lampesFixes", "lueursFixes", "grandsFixes",
    "tallestFix", "widestFix", "champRect", ...FIXED_GEOMETRY_TEXTURES];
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
      const view = frameView(this, sc);
      fillLots(this, view, sc);
      const passes = createPasses(this, view, sc);
      drawWater(this, view, sc, passes);
      drawWorld(this, view, passes);
      drawLight(this, view, sc, passes);
      drawFinish(this, view, sc, passes);
      for (const [k, v] of this.froisse) {
        if (v <= 1) this.froisse.delete(k);
        else this.froisse.set(k, v - 1);
      }
    }
  };

