  // src/core/regles.ts
  var MARCHE = 16;
  var COURSE = 8;
  var SAUT = 32;
  var TOURNE = 6;
  var BUTE = 16;
  var FENETRE_FERRAGE = 36;
  var espaceCourant = (p) => p.espaces[p.espace];
  function creerPartie(sources, graine2 = 2026) {
    const espaces = {}, espaceDe = {};
    for (const s of sources) {
      if (espaceDe[s.id]) continue;
      const e = assembler(sources, s.id);
      espaces[e.id] = e;
      for (const pl of e.cartes) espaceDe[pl.id] = e.id;
    }
    const racine = sources[0].id, esp = espaces[racine], d = depart(esp);
    const z = caseEn(esp, d.x, d.y)?.etage ?? ETAGE_SOL;
    const pnjs = [];
    for (const e of Object.values(espaces)) {
      for (const o of e.objets) {
        if (o.genre !== "pnj") continue;
        const zz = caseEn(e, o.x, o.y)?.etage ?? ETAGE_SOL;
        pnjs.push({
          id: o.id,
          genre: "pnj",
          espace: e.id,
          x: o.x,
          y: o.y,
          dir: o.dir,
          etage: zz,
          etagePrec: zz,
          mouv: null,
          nom: o.nom,
          tenue: o.tenue,
          texte: o.texte,
          regard: 180,
          pas: 0
        });
      }
    }
    return {
      espaces,
      espaceDe,
      espace: racine,
      heros: { id: "heros", genre: "heros", espace: racine, x: d.x, y: d.y, dir: d.dir, etage: z, etagePrec: z || ETAGE_SOL, mouv: null, tenue: "heros", regard: 0, pas: 0 },
      pnjs,
      trame: 0,
      alea: creerAlea(graine2),
      drapeaux: {},
      peche: null,
      dialogue: null,
      transition: null,
      trajet: null,
      pecheStricte: false
    };
  }
  var etageIncompatible = (etage, etageCase) => etage !== ETAGE_LIBRE && etageCase !== ETAGE_LIBRE && etageCase !== ETAGE_PONT && etageCase !== etage;
  function etageApres(etage, etageCase, etageCasePrec) {
    if (etageCase === ETAGE_PONT || etageCasePrec === ETAGE_PONT) return etage;
    return etageCase;
  }
  // Un habitant qui marche (src/core/residents.js, D35) tient aussi la case où il va ; ceux de la Côte ne bougent pas.
  var pnjEn = (p, x, y) => p.pnjs.find((q) => q.espace === p.espace && (q.x === x && q.y === y || !!q.mouv?.cases && q.mouv.x0 + DX[q.mouv.dir] === x && q.mouv.y0 + DY[q.mouv.dir] === y)) ?? null;
  // Les mêmes cases, rangées une fois (y * l + x) : la recherche de chemin en interroge des milliers, et les 24
  // habitants du marais rendaient chaque question plus longue (D35, mesuré par outils/walk_marsh.js).
  function pnjCells(p, esp) {
    const held = /* @__PURE__ */ new Set();
    for (const npc of p.pnjs) {
      if (npc.espace !== p.espace) continue;
      held.add(npc.y * esp.l + npc.x);
      if (npc.mouv?.cases) held.add((npc.mouv.y0 + DY[npc.mouv.dir]) * esp.l + npc.mouv.x0 + DX[npc.mouv.dir]);
    }
    return held;
  }
  function collision(esp, etage, x, y, occupe) {
    const c = caseEn(esp, x, y);
    if (!c || c.bloque) return 2;
    if (etageIncompatible(etage, c.etage)) return 3;
    if (occupe(x, y)) return 4;
    return 0;
  }
  function pasPossible(esp, etage, x, y, dir, occupe) {
    const nx = x + DX[dir], ny = y + DY[dir];
    const c = caseEn(esp, nx, ny);
    const ici = caseEn(esp, x, y);
    if (c && c.type === "rebord" && dir === SUD) {
      const ax = nx + DX[dir], ay = ny + DY[dir];
      if (collision(esp, etage, ax, ay, occupe) === 0) {
        const a = caseEn(esp, ax, ay);
        return { cases: 2, saut: true, x: ax, y: ay, etage: etageApres(etage, a ? a.etage : etage, c.etage) };
      }
    }
    if (c && collision(esp, etage, nx, ny, occupe) === 0) {
      return { cases: 1, saut: false, x: nx, y: ny, etage: etageApres(etage, c.etage, ici ? ici.etage : c.etage) };
    }
    return { cases: 0, saut: false, x, y, etage };
  }
  function peutPecher(p) {
    const h = p.heros, esp = espaceCourant(p), x = h.x + DX[h.dir], y = h.y + DY[h.dir];
    const c = caseEn(esp, x, y);
    const non = (raison) => ({ ok: false, raison, nomZone: "", x, y });
    if (!c || !TYPES[c.type].eau || c.bloque) return non("Il n'y a pas d'eau devant toi.");
    if (p.pecheStricte) {
      if (h.etagePrec !== ETAGE_SOL || !etageIncompatible(h.etagePrec, c.etage)) {
        return non(`R\xE8gle de Saphir : on ne p\xEAche que depuis l'\xE9tage 3. Tu es \xE0 l'\xE9tage ${h.etagePrec}.`);
      }
    } else if (!(c.etage < h.etagePrec)) {
      return non("Cette eau n'est pas en contrebas : la ligne ne peut pas y tomber.");
    }
    const z = zoneEn(esp, x, y);
    if (!z || !z.liste) return non("Cette eau n'appartient \xE0 aucune zone de p\xEAche : rien ne peut y mordre.");
    return { ok: true, raison: "", nomZone: z.nom, x, y };
  }
  function avancer(p, entree) {
    const evts = [];
    p.trame++;
    regarderAutour(p);
    if (p.transition) {
      const tr = p.transition;
      tr.t++;
      if (!tr.fait && tr.t >= tr.duree / 2) {
        tr.fait = true;
        teleporter(p, tr.vers);
        evts.push({ t: "espace", id: p.espace });
      }
      if (tr.t >= tr.duree) p.transition = null;
      return evts;
    }
    if (p.dialogue) {
      if (entree.action && ++p.dialogue.i >= p.dialogue.lignes.length) p.dialogue = null;
      return evts;
    }
    if (p.peche) {
      avancerPeche(p, entree, evts);
      return evts;
    }
    const h = p.heros;
    let arrive = false;
    if (h.mouv) {
      if (++h.mouv.t < h.mouv.duree) return evts;
      arrive = terminer(p, h, evts);
      if (p.transition || p.dialogue) return evts;
    }
    let dir = entree.dir, guide = false;
    if (dir !== null) p.trajet = null;
    else if (p.trajet) {
      const tj = p.trajet;
      if (tj.dirs.length) {
        dir = tj.dirs.shift();
        guide = true;
      } else {
        if (tj.dirFinale !== null) h.dir = tj.dirFinale;
        p.trajet = null;
        if (tj.agir) agirDevant(p, evts);
        return evts;
      }
    }
    if (dir === null) {
      if (entree.action) agirDevant(p, evts);
      return evts;
    }
    if (dir !== h.dir && !arrive && !guide) {
      h.dir = dir;
      h.mouv = { genre: "tourne", dir, t: 0, duree: TOURNE, cases: 0, x0: h.x, y0: h.y };
      return evts;
    }
    h.dir = dir;
    const pas = pasPossible(espaceCourant(p), h.etage, h.x, h.y, dir, (x, y) => !!pnjEn(p, x, y));
    if (pas.saut) {
      h.mouv = { genre: "saut", dir, t: 0, duree: SAUT, cases: 2, x0: h.x, y0: h.y };
      evts.push({ t: "saut", x: h.x, y: h.y });
    } else if (pas.cases === 1) {
      const course = entree.courir && !guide;
      h.mouv = { genre: course ? "course" : "marche", dir, t: 0, duree: course ? COURSE : MARCHE, cases: 1, x0: h.x, y0: h.y };
    } else {
      h.mouv = { genre: "bute", dir, t: 0, duree: BUTE, cases: 0, x0: h.x, y0: h.y };
      p.trajet = null;
      evts.push({ t: "bute", dir });
    }
    return evts;
  }
  function terminer(p, h, evts) {
    const m = h.mouv;
    h.mouv = null;
    if (m.cases === 0) return false;
    const esp = espaceCourant(p), ax = h.x, ay = h.y;
    h.x = m.x0 + DX[m.dir] * m.cases;
    h.y = m.y0 + DY[m.dir] * m.cases;
    h.pas++;
    const c = caseEn(esp, h.x, h.y), prec = caseEn(esp, h.x - DX[m.dir], h.y - DY[m.dir]), avant = caseEn(esp, ax, ay);
    if (!c) return true;
    h.etage = etageApres(h.etage, c.etage, prec ? prec.etage : c.etage);
    if (h.etage !== ETAGE_LIBRE && h.etage !== ETAGE_PONT) h.etagePrec = h.etage;
    evts.push(m.genre === "saut" ? { t: "atterri", x: h.x, y: h.y } : { t: "pas", x: h.x, y: h.y, type: c.type, course: m.genre === "course" });
    if (c.type === "herbe_haute") evts.push({ t: "herbe", x: h.x, y: h.y });
    if (avant && avant.carte !== c.carte) {
      const pl = esp.cartes.find((q) => q.id === c.carte);
      if (pl) evts.push({ t: "carte", nom: pl.nom });
    }
    const porte = objetsEn(esp, "porte", h.x, h.y)[0];
    if (porte && porte.vers && p.espaceDe[porte.vers.carte]) {
      p.transition = { t: 0, duree: 40, vers: porte.vers, fait: false };
      p.trajet = null;
      return true;
    }
    const d = objetsEn(esp, "declencheur", h.x, h.y)[0];
    if (d && !p.drapeaux[d.id]) {
      p.drapeaux[d.id] = true;
      p.dialogue = { lignes: d.texte, i: 0 };
      p.trajet = null;
      evts.push({ t: "dialogue" });
    }
    return true;
  }
  function teleporter(p, vers) {
    const id = p.espaceDe[vers.carte], esp = p.espaces[id], pl = esp.cartes.find((q) => q.id === vers.carte);
    const h = p.heros;
    p.espace = id;
    h.espace = id;
    h.x = vers.x + (pl ? pl.ox : 0);
    h.y = vers.y + (pl ? pl.oy : 0);
    h.dir = vers.dir;
    h.mouv = null;
    const z = caseEn(esp, h.x, h.y)?.etage ?? ETAGE_SOL;
    h.etage = z;
    h.etagePrec = z === ETAGE_LIBRE || z === ETAGE_PONT ? ETAGE_SOL : z;
  }
  function agirDevant(p, evts) {
    const h = p.heros, esp = espaceCourant(p), x = h.x + DX[h.dir], y = h.y + DY[h.dir];
    const pnj = pnjEn(p, x, y);
    if (pnj) {
      if (!pnj.mouv) pnj.dir = OPPOSE[h.dir];                    // un habitant en plein pas le finit d'abord (D35)
      pnj.regard = p.trame + 300;
      if (pnj.routine) pnj.routine.talking = true;               // un habitant se tait et se fige (D35, residents.js)
      p.dialogue = { nom: pnj.nom, lignes: pnj.texte ?? ["\u2026"], i: 0 };
      evts.push({ t: "dialogue" });
      return;
    }
    const pan = objetsEn(esp, "panneau", x, y)[0];
    if (pan) {
      p.dialogue = { lignes: pan.texte, i: 0 };
      evts.push({ t: "dialogue" });
      return;
    }
    const c = caseEn(esp, x, y);
    if (c && TYPES[c.type].eau) {
      const avis = peutPecher(p);
      if (!avis.ok) {
        p.dialogue = { lignes: [avis.raison], i: 0 };
        evts.push({ t: "dialogue" });
        return;
      }
      p.peche = { etape: "lancer", t: 0, x, y, nomZone: avis.nomZone, attente: 60 + entier(p.alea, 0, 150) };
      evts.push({ t: "peche", etape: "lancer", x, y });
    }
  }
  function avancerPeche(p, entree, evts) {
    const f = p.peche;
    f.t++;
    const finir = (ligne, etape) => {
      p.peche = null;
      evts.push({ t: "peche", etape, x: f.x, y: f.y });
      if (ligne) {
        p.dialogue = { lignes: [ligne], i: 0 };
        evts.push({ t: "dialogue" });
      }
    };
    if (entree.dir !== null && f.etape !== "ferre") {
      finir("", "range");
      return;
    }
    if (f.etape === "lancer") {
      if (f.t >= 24) {
        f.etape = "attente";
        f.t = 0;
      }
    } else if (f.etape === "attente") {
      if (entree.action) finir("Trop t\xF4t. La ligne revient vide.", "rate");
      else if (f.t >= f.attente) {
        f.etape = "touche";
        f.t = 0;
        evts.push({ t: "peche", etape: "touche", x: f.x, y: f.y });
      }
    } else if (f.etape === "touche") {
      if (entree.action) {
        f.etape = "ferre";
        f.t = 0;
        evts.push({ t: "peche", etape: "prise", x: f.x, y: f.y });
      } else if (f.t >= FENETRE_FERRAGE) finir("Trop tard. Le poisson est parti.", "rate");
    } else if (f.t >= 48) {
      p.peche = null;
      p.dialogue = { lignes: [`\xC7a mord ! Un poisson de la zone \xAB ${f.nomZone} \xBB.`, "Les esp\xE8ces de chaque zone arriveront avec la p\xEAche, au jalon 7."], i: 0 };
      evts.push({ t: "dialogue" });
    }
  }
  function regarderAutour(p) {
    if (p.dialogue) return;
    for (const q of p.pnjs) {
      // Les habitants regardent autour d'eux avec leur propre hasard (src/core/residents.js, D35) : p.alea reste aux règles.
      if (q.routine || p.trame < q.regard) continue;
      q.dir = entier(p.alea, 0, 3);
      q.regard = p.trame + 150 + entier(p.alea, 0, 210);
    }
  }
  function position(e) {
    const m = e.mouv;
    if (!m || m.cases === 0) return { x: e.x, y: e.y, haut: 0, f: m ? m.t / m.duree : 0, bouge: false };
    const f = m.t / m.duree;
    return {
      x: m.x0 + DX[m.dir] * m.cases * f,
      y: m.y0 + DY[m.dir] * m.cases * f,
      haut: m.genre === "saut" ? Math.sin(Math.PI * f) * 0.75 : 0,
      f,
      bouge: true
    };
  }

