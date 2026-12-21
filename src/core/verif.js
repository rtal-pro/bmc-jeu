  // src/core/verif.js
  // Le vérificateur de cartes : il dit, pour chaque carte, ce qui ne va pas et où. Ses cartes faussées, qui prouvent
  // qu'il voit chaque sorte de faute, sont dans le rejeu (outils/replay.mjs).
  var praticable = (c) => !c.bloque && !TYPES[c.type].eau;
  function regions(cases) {
    const reste = new Map(cases.map((c) => [`${c.x},${c.y}`, c]));
    const out = [];
    for (const c of cases) {
      if (!reste.has(`${c.x},${c.y}`)) continue;
      const pile = [c];
      reste.delete(`${c.x},${c.y}`);
      let n = 0;
      while (pile.length) {
        const q = pile.pop();
        n++;
        for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
          const k = `${q.x + dx},${q.y + dy}`, v = reste.get(k);
          if (v) {
            reste.delete(k);
            pile.push(v);
          }
        }
      }
      out.push({ x: c.x, y: c.y, n });
    }
    return out;
  }
  function verifier(sources, id) {
    const src = sources.find((s) => s.id === id);
    if (!src) return { carte: id, nom: id, fautes: [{ code: "sans-type", x: 0, y: 0, quoi: `carte \xAB ${id} \xBB`, pourquoi: "introuvable" }] };
    const fautes = [];
    const esp = assembler(sources, id);
    const pl = esp.cartes.find((c) => c.id === id);
    const local = (x, y) => ({ x: x - pl.ox, y: y - pl.oy });
    const ici = (x, y) => x >= pl.ox && y >= pl.oy && x < pl.ox + pl.l && y < pl.oy + pl.h;
    const chaque = (f) => {
      for (let y = pl.oy; y < pl.oy + pl.h; y++) for (let x = pl.ox; x < pl.ox + pl.l; x++) f(esp.cases[y * esp.l + x], x, y);
    };
    const nomMotif = (c) => MOTIFS[c.decor ?? c.sol]?.nom ?? (c.decor ?? c.sol);
    chaque((c, x, y) => {
      if (c.inconnu) fautes.push({ code: "sans-type", ...local(x, y), quoi: `motif \xAB ${c.inconnu} \xBB`, pourquoi: "absent du catalogue : aucun type" });
    });
    // D4 : un bâtiment se dessine par sa fiche ; sans fiche, il bloque ses cases sans rien montrer.
    for (const o of src.objets) {
      if (o.genre === "batiment" && !BATIMENTS[o.motif]) fautes.push({ code: "sans-type", x: o.x, y: o.y, quoi: `b\xE2timent \xAB ${o.motif} \xBB`, pourquoi: "aucune fiche : invisible mais bloquant" });
    }
    for (const e of src.exceptions ?? []) {
      if (e.raison) continue;
      const c = caseEn(esp, e.x + pl.ox, e.y + pl.oy);
      if (!c) continue;
      const defaut = TYPES[c.type].bloque;
      if (e.bloque === defaut) continue;
      fautes.push({
        code: "blocage",
        x: e.x,
        y: e.y,
        quoi: nomMotif(c),
        pourquoi: e.bloque ? "mur invisible : bloque sans raison d\xE9clar\xE9e" : "se traverse sans raison d\xE9clar\xE9e"
      });
    }
    const d = id === esp.id && src.objets.some((o) => o.genre === "depart") ? depart(esp) : null;
    const entrees = d ? [{ x: d.x, y: d.y }] : [];
    for (const s of sources) {
      for (const o of s.objets) if (o.genre === "porte" && o.vers && o.vers.carte === id) entrees.push({ x: o.vers.x + pl.ox, y: o.vers.y + pl.oy });
      for (const l of s.liens ?? []) {
        if (l.vers !== id || s.id === id) continue;
        const v = esp.cartes.find((c) => c.id === s.id);
        if (!v) continue;
        voisine: for (let y = v.oy; y < v.oy + v.h; y++) for (let x = v.ox; x < v.ox + v.l; x++) {
          if (praticable(esp.cases[y * esp.l + x])) {
            entrees.push({ x, y });
            break voisine;
          }
        }
      }
    }
    const pnjs = esp.objets.filter((o) => o.genre === "pnj");
    const occupe = (x, y) => pnjs.some((o) => o.x === x && o.y === y);
    const explos = entrees.map((e) => explorer(esp, e.x, e.y, caseEn(esp, e.x, e.y)?.etage ?? 3, occupe));
    const atteint = (x, y) => explos.some((e) => e.atteint(x, y));
    const declare = (x, y) => esp.inaccessibles.some((q) => x >= q.rect.x && y >= q.rect.y && x < q.rect.x + q.rect.l && y < q.rect.y + q.rect.h);
    if (!entrees.length) fautes.push({ code: "inatteignable", x: 0, y: 0, quoi: "carte enti\xE8re", pourquoi: "aucun point de d\xE9part, aucune porte, aucune carte voisine n'y m\xE8ne" });
    else {
      const perdues = [];
      chaque((c, x, y) => {
        if (praticable(c) && !atteint(x, y) && !declare(x, y) && !occupe(x, y)) perdues.push({ x, y });
      });
      for (const r of regions(perdues)) {
        fautes.push({ code: "inatteignable", ...local(r.x, r.y), quoi: nomMotif(esp.cases[r.y * esp.l + r.x]), pourquoi: `inatteignable et non d\xE9clar\xE9 (${r.n} case${r.n > 1 ? "s" : ""})` });
      }
      for (const o of esp.objets) {
        if (o.carte !== id) continue;
        if (o.genre !== "pnj" && o.genre !== "panneau" && o.genre !== "declencheur") continue;
        const ok = o.genre === "declencheur" ? atteint(o.x, o.y) : atteint(o.x + 1, o.y) || atteint(o.x - 1, o.y) || atteint(o.x, o.y + 1) || atteint(o.x, o.y - 1);
        if (!ok) {
          const quoi = o.genre === "pnj" ? `personnage \xAB ${o.nom} \xBB` : o.genre;
          fautes.push({ code: "inatteignable", ...local(o.x, o.y), quoi, pourquoi: "personne ne pourra l'approcher" });
        }
      }
    }
    // Les postes des habitants (D35, src/core/resident_posts.js), avec le même parcours depuis les entrées.
    const reachWith = (held) => {
      const searches = entrees.map((entry) => explorer(esp, entry.x, entry.y, caseEn(esp, entry.x, entry.y)?.etage ?? 3, (x, y) => occupe(x, y) || held(x, y)));
      return (x, y) => searches.some((search) => search.atteint(x, y));
    };
    fautes.push(...verifyPosts(sources, id, esp, reachWith));
    for (const o of src.objets) {
      if (o.genre !== "porte") continue;
      const quoi = `porte \xAB ${o.nom} \xBB`;
      if (!o.vers) {
        fautes.push({ code: "porte", x: o.x, y: o.y, quoi, pourquoi: "aucune destination" });
        continue;
      }
      const cible2 = sources.find((s) => s.id === o.vers?.carte);
      if (!cible2) {
        fautes.push({ code: "porte", x: o.x, y: o.y, quoi, pourquoi: `destination inconnue \xAB ${o.vers.carte} \xBB` });
        continue;
      }
      const ce = assembler(sources, cible2.id), cp = ce.cartes.find((c) => c.id === cible2.id);
      const arrivee = caseEn(ce, o.vers.x + cp.ox, o.vers.y + cp.oy);
      if (!arrivee || !praticable(arrivee)) fautes.push({ code: "porte", x: o.x, y: o.y, quoi, pourquoi: `arriv\xE9e impraticable dans \xAB ${cible2.id} \xBB` });
      if (!cible2.objets.some((q) => q.genre === "porte" && q.vers && q.vers.carte === id)) {
        fautes.push({ code: "porte", x: o.x, y: o.y, quoi, pourquoi: `aucun retour depuis \xAB ${cible2.id} \xBB` });
      }
    }
    for (const l of src.liens ?? []) {
      const v = esp.cartes.find((c) => c.id === l.vers);
      const nomBord = { N: "nord", S: "sud", O: "ouest", E: "est" }[l.bord];
      if (!v) {
        fautes.push({ code: "bord", x: 0, y: 0, quoi: `bord ${nomBord}`, pourquoi: `carte voisine inconnue \xAB ${l.vers} \xBB` });
        continue;
      }
      const horizontal = l.bord === "E" || l.bord === "O";
      const n = horizontal ? pl.h : pl.l;
      for (let i = 0; i < n; i++) {
        const ax = horizontal ? l.bord === "E" ? pl.ox + pl.l - 1 : pl.ox : pl.ox + i;
        const ay = horizontal ? pl.oy + i : l.bord === "S" ? pl.oy + pl.h - 1 : pl.oy;
        const bx = ax + (l.bord === "E" ? 1 : l.bord === "O" ? -1 : 0), by = ay + (l.bord === "S" ? 1 : l.bord === "N" ? -1 : 0);
        const a = caseEn(esp, ax, ay), b = caseEn(esp, bx, by);
        if (!a || !praticable(a)) continue;
        if (!b || b.carte !== l.vers) {
          fautes.push({ code: "bord", ...local(ax, ay), quoi: `bord ${nomBord}`, pourquoi: "le chemin sort de la carte voisine" });
          continue;
        }
        if (!praticable(b)) fautes.push({ code: "bord", ...local(ax, ay), quoi: `bord ${nomBord}`, pourquoi: `le chemin bute sur \xAB ${nomMotif(b)} \xBB dans \xAB ${v.nom} \xBB` });
        else if (etageIncompatible(a.etage, b.etage)) fautes.push({ code: "bord", ...local(ax, ay), quoi: `bord ${nomBord}`, pourquoi: `\xE9tage ${a.etage} ici, \xE9tage ${b.etage} dans \xAB ${v.nom} \xBB` });
      }
    }
    const seches = [];
    chaque((c, x, y) => {
      if (!TYPES[c.type].eau || c.bloque) return;
      const z = esp.zones.find((q) => q.rects.some((r) => x >= r.x && y >= r.y && x < r.x + r.l && y < r.y + r.h));
      if (!z) seches.push({ x, y });
    });
    for (const r of regions(seches)) {
      fautes.push({ code: "eau", ...local(r.x, r.y), quoi: "eau p\xEAchable", pourquoi: `hors de toute zone de p\xEAche (${r.n} case${r.n > 1 ? "s" : ""})` });
    }
    for (const z of src.zonesPeche) {
      if (!z.liste) fautes.push({ code: "eau", x: z.rects[0]?.x ?? 0, y: z.rects[0]?.y ?? 0, quoi: `zone \xAB ${z.nom} \xBB`, pourquoi: "aucune liste de poissons" });
    }
    return { carte: id, nom: src.nom, fautes };
  }
  function formater(r, nom = r.carte) {
    const n = r.fautes.length;
    const tete = `${nom}   ${n ? "REFUS\xC9E" : "ACCEPT\xC9E"}   ${n} faute${n > 1 ? "s" : ""}`;
    return [tete, ...r.fautes.map((f) => `  case (${f.x}, ${f.y})   ${f.quoi}   ${f.pourquoi}`)].join("\n");
  }
