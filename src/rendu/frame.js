  // src/rendu/frame.js
  // Une image du monde, étape par étape (sorti de monde.js, D78) : la vue, les décors qu'on y voit, les lots de dessins, puis l'eau,
  // le sol, les ombres, la lumière et la finition. `rd` est le rendu (monde.js), `sc` la scène du moment (src/app/picture.js).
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
  // Les tailles et le coin de l'image, en cases ; crée ou reprend les images de travail à cette taille.
  function frameView(rd, sc) {
    const gl = rd.gl, hab = rd.hab, R = hab.reglages;
    const { vw, vh, px, ech } = rd.mesurer();
    const vl = vw / px, vhc = vh / px, W = rd.canvas.width, H = rd.canvas.height;
    const lisse = !R.pixelNet;
    // L'image de relief de la scène (D11) se dessine avec la planche de relief.
    rd.cScene = cible(gl, vw, vh, lisse, rd.cScene, Boolean(hab.plancheRelief));
    rd.cReflet = cible(gl, vw, vh, true, rd.cReflet);
    rd.cOmbre = cible(gl, vw, vh, lisse, rd.cOmbre);
    rd.cLit = cible(gl, vw, vh, lisse, rd.cLit);
    const dw = Math.max(1, vw >> 1), dh = Math.max(1, vh >> 1), qw = Math.max(1, vw >> 2), qh = Math.max(1, vh >> 2);
    rd.cDemi = cible(gl, dw, dh, true, rd.cDemi);
    rd.cQuartA = cible(gl, qw, qh, true, rd.cQuartA);
    rd.cQuartB = cible(gl, qw, qh, true, rd.cQuartB);
    let cx = sc.camX - W / ech / px / 2, cy = sc.camY - H / ech / px / 2, rx = 0, ry = 0;
    if (R.pixelNet) {
      const fx = cx * px, fy = cy * px, ix = Math.floor(fx), iy = Math.floor(fy);
      rx = fx - ix;
      ry = fy - iy;
      cx = ix / px;
      cy = iy / px;
    }
    rd.vue = { l: W / ech / px, h: H / ech / px, px: px * ech / rd.densite, ech, camX: cx + rx / px, camY: cy + ry / px };
    return { W, H, vw, vh, px, ech, vl, vhc, dw, dh, qw, qh, cx, cy, rx, ry,
      x0: cx - DECOR_REACH_SIDE, x1: cx + vl + DECOR_REACH_SIDE, y0: cy - DECOR_REACH_ABOVE, y1: cy + vhc + DECOR_REACH_BELOW };
  }
  // Les décors fixes de l'espace qui se voient dans l'image.
  function visibleDecors(rd, view) {
    const { cx, cy, vl, vhc, x0, x1, y0, y1 } = view, P = rd.hab.places;
    const vus = [];
    const [fixFrom, fixTo] = windowByKey(rd.fixes, "y", y0, y1);
    for (let i = fixFrom; i < fixTo; i++) {
      const s = rd.fixes[i];
      if (s.grand || s.x < x0 || s.x > x1) continue;
      if (s.froisse) {
        const f = rd.froisse.get(Math.floor(s.y - 0.01) * 4096 + Math.floor(s.x));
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
    const tall = rd.tallestFix, wide = rd.widestFix, vueX0 = cx, vueX1 = cx + vl, vueY0 = cy, vueY1 = cy + vhc;
    const [bigFrom, bigTo] = windowByKey(rd.grandsFixes, "y", vueY0 - tall, vueY1 + tall);
    for (let i = bigFrom; i < bigTo; i++) {
      const s = rd.grandsFixes[i], p = P[s.nom];
      if (s.x < vueX0 - wide || s.x > vueX1 + wide) continue;
      const k = s.ech ?? 1, left = s.x - p.ax * k, top = s.y - p.ay * k - (s.haut ?? 0), rise = s.y - top;
      const across = left + p.l * k >= vueX0 && left <= vueX1;
      const image = top + p.hc * k >= vueY0 && top <= vueY1;
      const mirrored = s.reflet && s.y + rise >= vueY0 && s.y <= vueY1;
      if (across && (image || mirrored)) vus.push(s);
    }
    return vus;
  }
  // Range dans les lots ce que l'image montre : décors et personnages par profondeur, traits, traces, lueurs.
  function fillLots(rd, view, sc) {
    const P = rd.hab.places;
    const { lotSprites: lS, lotOmbres: lO, lotOmbresEau: lE, lotReflets: lR, lotLueurs: lL, lotDecalques: lD } = rd;
    lS.vider();
    lO.vider();
    lE.vider();
    lR.vider();
    lL.vider();
    lD.vider();
    const vus = visibleDecors(rd, view);
    rd.percee = perceeAutourDuHeros(vus, sc.heros, P);
    for (const s of sc.sprites) {
      if (s.tri === void 0) s.tri = s.y;
      vus.push(s);
    }
    vus.sort((a, b) => a.tri - b.tri);
    for (const s of vus) {
      rd.poser(lS, s);
      if (s.ombre) rd.poser(lO, s);
      if (s.reflet) rd.poser(lR, s);
    }
    const blanc = P.blanc;
    for (const t of sc.traits) {
      const dx = t.x1 - t.x0, dy = t.y1 - t.y0, n = Math.hypot(dx, dy) || 1, ex = -dy / n * t.ep / 2, ey = dx / n * t.ep / 2;
      lS.libre([t.x0 - ex, t.y0 - ey, t.x1 - ex, t.y1 - ey, t.x1 + ex, t.y1 + ey, t.x0 + ex, t.y0 + ey], blanc, t.coul);
    }
    for (const s of sc.decalques) rd.poser(lD, s);
    fillCastShadows(rd, view, sc);
    for (const s of sc.lueurs) rd.poser(lL, s);
  }
  // Dehors : les ombres des bords et des pontons, et les lueurs des vitres la nuit.
  function fillCastShadows(rd, view, sc) {
    const { x0, x1, y0, y1 } = view, { lotOmbres: lO, lotOmbresEau: lE, lotLueurs: lL } = rd, amb = sc.amb, blanc = rd.hab.places.blanc;
    const ox = amb.ombre[0], oy = amb.ombre[1];
    if (rd.esp.interieur) return;
    const [edgeFrom, edgeTo] = windowByKey(rd.aretes, "y0", y0 - 2, y1 + 2);
    for (let i = edgeFrom; i < edgeTo; i++) {
      const a = rd.aretes[i], vx = ox * a.d, vy = oy * a.d;
      if (vx * a.nx + vy * a.ny <= 0.02 || a.x0 < x0 - 2 || a.x0 > x1 + 2 || a.y0 < y0 - 2 || a.y0 > y1 + 2) continue;
      lO.libre([a.x0, a.y0, a.x1, a.y1, a.x1 + vx, a.y1 + vy, a.x0 + vx, a.y0 + vy], blanc, [1, 1, 1, 1]);
    }
    const [pierFrom, pierTo] = windowByKey(rd.structures, "y", y0 - 8, y1 + 8);
    for (let i = pierFrom; i < pierTo; i++) {
      const s = rd.structures[i];
      lE.libre([s.x + ox * s.h, s.y + oy * s.h, s.x + 1 + ox * s.h, s.y + oy * s.h, s.x + 1 + ox * s.h, s.y + 1 + oy * s.h, s.x + ox * s.h, s.y + 1 + oy * s.h], blanc, [1, 1, 1, 1]);
    }
    if (amb.nuit > 0.05) for (const s of rd.lueursFixes) rd.poser(lL, { ...s, a: amb.nuit });
  }
  // Les gestes communs aux étapes, réglés pour cette image.
  function createPasses(rd, view, sc) {
    const { W, H, vl, vhc, px, cx, cy } = view, gl = rd.gl, hab = rd.hab, R = hab.reglages, amb = sc.amb, [ox, oy] = amb.ombre;
    const lot = (mode, variation) => {
      const u = rd.pLot.u;
      gl.useProgram(rd.pLot.p);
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
      gl.bindTexture(gl.TEXTURE_2D, rd.tPlanche);
      gl.uniform1i(u.uTex, 0);
      gl.activeTexture(gl.TEXTURE1);
      gl.bindTexture(gl.TEXTURE_2D, rd.tBruit);
      gl.uniform1i(u.uBruit, 1);
      gl.activeTexture(gl.TEXTURE2);
      gl.bindTexture(gl.TEXTURE_2D, rd.tRelief);
      gl.uniform1i(u.uReliefAtlas, 2);
    };
    // Dans l'image de la scène, seuls les dessins écrivent le relief ; les ombres ne touchent qu'à la couleur ; l'eau
    // n'y écrit que l'éclat de la lune et des étoiles, son code lumière froid (lot 10, D37, FS_EAU).
    const hasReliefImage = Boolean(rd.cScene.reliefTex);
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
      vers(rd.cOmbre);
      gl.clearColor(0, 0, 0, 0);
      gl.clear(gl.COLOR_BUFFER_BIT);
      gl.enable(gl.BLEND);
      gl.blendEquation(gl.MAX);
      gl.blendFunc(gl.ONE, gl.ONE);
      lot(2, 0);
      l.dessiner();
      vers(rd.cScene);
      reliefWritten(false);
      gl.blendEquation(gl.FUNC_ADD);
      gl.blendFunc(gl.DST_COLOR, gl.ZERO);
      const u = rd.pOmbre.u;
      gl.useProgram(rd.pOmbre.p);
      tex(0, rd.cOmbre.tex, u.uOmbres);
      tex(1, rd.tChamp, u.uChamp);
      gl.uniform3fv(u.uTeinte, amb.teinteOmbre);
      gl.uniform1f(u.uForce, amb.forceOmbre);
      gl.uniform1f(u.uSurEau, surEau ? 1 : 0);
      gl.uniform2f(u.uCam, cx, cy);
      gl.uniform2f(u.uVue, vl, vhc);
      gl.uniform4fv(u.uChampRect, rd.champRect);
      rd.ecran();
      reliefWritten(true);
    };
    return { lot, hasReliefImage, reliefWritten, vers, tex, melange, ombres };
  }
  // Le fond : l'eau et ses reflets dehors, le noir dedans.
  function drawWater(rd, view, sc, passes) {
    const { vl, vhc, px, cx, cy } = view, { lot, hasReliefImage, reliefWritten, vers, tex, melange } = passes;
    const gl = rd.gl, R = rd.hab.reglages, amb = sc.amb;
    vers(rd.cReflet);
    gl.clearColor(0, 0, 0, 0);
    gl.clear(gl.COLOR_BUFFER_BIT);
    melange();
    lot(1, 0);
    rd.lotReflets.dessiner();
    vers(rd.cScene);
    reliefWritten(true);
    if (hasReliefImage) gl.clearBufferfv(gl.COLOR, 1, [0, 0, 0, 0]);
    reliefWritten(false);
    gl.disable(gl.BLEND);
    if (rd.esp.interieur) {
      gl.clearColor(0.05, 0.05, 0.08, 1);
      gl.clear(gl.COLOR_BUFFER_BIT);
    } else {
      const u = rd.pEau.u;
      gl.useProgram(rd.pEau.p);
      gl.uniform2f(u.uCam, cx, cy);
      gl.uniform2f(u.uVue, vl, vhc);
      gl.uniform1f(u.uPx, px);
      gl.uniform1f(u.uNet, R.pixelNet ? 1 : 0);
      gl.uniform1f(u.uTemps, sc.temps);
      gl.uniform1f(u.uPaliers, R.eauPaliers);
      gl.uniform1f(u.uJour, amb.jour);
      gl.uniform1f(u.uRasant, Math.min(1, Math.abs(amb.ombre[0]) / 1.9) ** 2 * Math.min(1, amb.jour * 1.4));
      tex(0, rd.tChamp, u.uChamp);
      tex(1, rd.tBruit, u.uBruit);
      tex(2, rd.cReflet.tex, u.uReflet);
      tex(3, rd.tStyleA, u.uStyleA);
      tex(4, rd.tStyleB, u.uStyleB);
      tex(5, rd.tFlux, u.uFlux);
      tex(6, rd.tStyleC, u.uStyleC);
      gl.uniform1f(u.uNuages, amb.nuages * R.nuages);
      gl.uniform1f(u.uBrume, amb.brume ?? 0);
      gl.uniform4fv(u.uChampRect, rd.champRect);
      gl.uniform3fv(u.uEcume, hexVersRvb(R.ecume));
      gl.uniform3fv(u.uCiel, amb.ciel);
      gl.uniform3fv(u.uSoleil, amb.soleil);
      reliefWritten(true);
      rd.ecran();
    }
  }
  // Le sol, ses ombres, puis les décors et les personnages.
  function drawWorld(rd, view, passes) {
    const { vl, vhc, cx, cy } = view, { lot, reliefWritten, melange, ombres } = passes, gl = rd.gl, R = rd.hab.reglages;
    reliefWritten(true);
    melange();
    lot(0, R.variationSol);
    rd.solDessine = rd.lotSol.drawVisible(cx, cy, cx + vl, cy + vhc);
    ombres(rd.lotOmbresEau, true);
    melange();
    lot(0, 0);
    rd.lotSurSol.dessiner();
    rd.lotDecalques.dessiner();
    ombres(rd.lotOmbres, false);
    melange();
    lot(0, 0);
    const percee = rd.percee;
    if (percee) gl.uniform4f(rd.pLot.u.uPercee, percee.x, percee.y, percee.pied, 1);
    rd.lotSprites.dessiner();
  }
  // Les seize lampes de l'image, au plus.
  function lampsInView(rd, view, sc) {
    const { vl, vhc, cx, cy } = view, amb = sc.amb, lampes = [];
    // Lampes fixes (maisons, braseros, torches) : celles de la vue d'abord, les plus proches du centre ;
    // une flamme vacille. Seize au plus, la place des lampes du jeu (héros, lucioles) comprise.
    if (!rd.esp.interieur && amb.nuit > 0.05) {
      const mx = cx + vl / 2, my = cy + vhc / 2, vues = [];
      for (const l of rd.lampesFixes) {
        const rayon = l.rayon ?? 2.7;
        if (l.x < cx - rayon || l.x > cx + vl + rayon || l.y < cy - rayon || l.y > cy + vhc + rayon) continue;
        const vac = l.flamme ? 0.86 + 0.14 * Math.sin(sc.temps * 9.1 + l.x * 3.7) * Math.sin(sc.temps * 5.3 + l.y * 2.1) : 1;
        vues.push({ x: l.x, y: l.y, rayon, force: amb.nuit * (l.force ?? 0.62) * vac, coul: l.coul ?? [1, 0.74, 0.42], haut: l.haut, devant: l.devant, d: (l.x - mx) ** 2 + (l.y - my) ** 2 });
      }
      vues.sort((a, b) => a.d - b.d);
      for (const l of vues) if (lampes.length < 16 - Math.min(4, sc.lampes.length)) lampes.push(l);
    }
    for (const l of sc.lampes) if (lampes.length < 16) lampes.push(l);
    return lampes;
  }
  // La lumière de l'heure et des lampes, posée sur la scène.
  function drawLight(rd, view, sc, passes) {
    const { vl, vhc, px, cx, cy } = view, { vers, tex } = passes, gl = rd.gl, R = rd.hab.reglages, amb = sc.amb;
    vers(rd.cLit);
    gl.disable(gl.BLEND);
    const u = rd.pLum.u, lampes = lampsInView(rd, view, sc);
    const pos = new Float32Array(64), coul = new Float32Array(48), offsets = new Float32Array(32);
    lampes.forEach((l, i) => {
      pos.set([l.x, l.y, l.rayon, l.force], i * 4);
      coul.set(l.coul, i * 3);
      offsets.set([l.haut ?? LAMP_HEIGHT, l.devant ?? 0], i * 2);
    });
    gl.useProgram(rd.pLum.p);
    tex(0, rd.cScene.tex, u.uScene);
    tex(1, rd.tBruit, u.uBruit);
    gl.uniform2f(u.uCam, cx, cy);
    gl.uniform2f(u.uVue, vl, vhc);
    gl.uniform1f(u.uPx, px);
    gl.uniform1f(u.uNet, R.pixelNet ? 1 : 0);
    gl.uniform1f(u.uTemps, sc.temps);
    gl.uniform1f(u.uNuages, rd.esp.interieur ? 0 : amb.nuages * R.nuages);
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
    tex(2, rd.cScene.reliefTex ?? rd.tRelief, u.uReliefMap);   // sans image de relief : la planche vide d'un point, aucun relief
    gl.uniform1f(u.uReliefOn, rd.reliefOn ? 1 : 0);
    gl.uniform3f(u.uSunDirection, -shadowX * sunScale, -shadowY * sunScale, PAINTED_LIGHT[2]);
    gl.uniform3fv(u.uPaintedLight, PAINTED_LIGHT);
    gl.uniform1f(u.uSunGain, RELIEF_SUN_GAIN);
    gl.uniform1f(u.uDaylight, amb.jour);
    gl.uniform1f(u.uLampWrap, RELIEF_LAMP_WRAP);
    gl.uniform2fv(u.uLampOffsets, offsets);
    rd.ecran();
  }
  // Les lueurs, le flou de leur halo, puis l'image finale à l'écran.
  function drawFinish(rd, view, sc, passes) {
    const { W, H, vw, vh, dw, dh, qw, qh, ech, rx, ry } = view, { lot, vers, tex } = passes, gl = rd.gl, R = rd.hab.reglages, amb = sc.amb;
    gl.enable(gl.BLEND);
    gl.blendEquation(gl.FUNC_ADD);
    gl.blendFunc(gl.ONE, gl.ONE);
    lot(0, 0);
    rd.lotLueurs.dessiner();
    gl.disable(gl.BLEND);
    const passe = (p, src, dst, f) => {
      vers(dst);
      gl.useProgram(p.p);
      tex(0, src.tex, p.u.uTex);
      f(p.u);
      rd.ecran();
    };
    passe(rd.pRed, rd.cLit, rd.cDemi, (u) => gl.uniform2f(u.uTexel, 1 / vw, 1 / vh));
    passe(rd.pRed, rd.cDemi, rd.cQuartA, (u) => gl.uniform2f(u.uTexel, 1 / dw, 1 / dh));
    passe(rd.pFlou, rd.cQuartA, rd.cQuartB, (u) => gl.uniform2f(u.uPas, 1 / qw, 0));
    passe(rd.pFlou, rd.cQuartB, rd.cQuartA, (u) => gl.uniform2f(u.uPas, 0, 1 / qh));
    vers(null);
    const u = rd.pFinal.u;
    gl.useProgram(rd.pFinal.p);
    tex(0, rd.cLit.tex, u.uImage);
    tex(1, rd.cQuartA.tex, u.uFlou);
    gl.uniform2f(u.uTailleV, vw, vh);
    gl.uniform2f(u.uEcran, W, H);
    gl.uniform1f(u.uEchelle, ech);
    gl.uniform2f(u.uReste, rx, ry);
    gl.uniform1f(u.uHalo, R.halo * (0.75 + amb.nuit * 0.6));
    gl.uniform1f(u.uMaquette, R.maquette * sc.maquette);
    gl.uniform1f(u.uVignette, R.vignette + amb.nuit * 0.12);
    gl.uniform1f(u.uSat, R.saturation);
    gl.uniform1f(u.uFondu, sc.fondu);
    rd.ecran();
  }
