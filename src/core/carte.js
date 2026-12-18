  // src/core/carte.js
  // Une carte (src/biomes/) : grille de lettres, légende (lettre → sol, décor, étage), objets, zones de pêche, liens
  // vers les cartes voisines. resoudre() en tire ses cases ; assembler() pose côte à côte les cartes liées en un espace.
  function resoudre(src) {
    const h = src.grille.length, l = src.grille[0].length;
    const cases = [];
    // Le courant de chaque case (D21), écrit par le générateur comme la grille : [x, y, remous] ; « . » : l'eau dort.
    const courants = src.courants;
    // Le décor propre de chaque case (D22), écrit par le générateur comme les courants ; « . » : celui de la légende.
    const decors = src.decors;
    for (let y = 0; y < h; y++) {
      for (let x = 0; x < l; x++) {
        const leg = src.legende[src.grille[y][x]] ?? { sol: "?" };
        const courant = courants?.legende[courants.grille[y][x]];
        const decor = decors?.legende[decors.grille[y][x]] ?? leg.decor;
        const mSol = MOTIFS[leg.sol], mDecor = decor ? MOTIFS[decor] : void 0;
        let inconnu;
        if (!mSol) inconnu = leg.sol;
        if (decor && !mDecor) inconnu = decor;
        const type = (mDecor ?? mSol)?.type ?? "sol";
        cases.push({
          sol: leg.sol,
          decor: decor ?? null,
          type,
          etage: TYPES[type].etage ?? leg.etage ?? ETAGE_SOL,
          bloque: TYPES[type].bloque,
          carte: src.id,
          biome: leg.biome ?? src.biome,
          inconnu,
          ...courant ? { courant: [courant[0], courant[1]], remous: courant[2] ?? 0 } : {}
        });
      }
    }
    const poser = (x, y, type) => {
      if (x < 0 || y < 0 || x >= l || y >= h) return;
      const c = cases[y * l + x];
      c.type = type;
      c.bloque = TYPES[type].bloque;
      if (TYPES[type].etage !== null) c.etage = TYPES[type].etage;
    };
    for (const o of src.objets) {
      if (o.genre === "batiment" || o.genre === "meuble") {
        for (let j = 0; j < o.h; j++) for (let i = 0; i < o.l; i++) poser(o.x + i, o.y + j, "mur");
      }
    }
    for (const o of src.objets) {
      if (o.genre === "panneau") poser(o.x, o.y, "mur");
      if (o.genre === "porte") poser(o.x, o.y, "porte");
    }
    for (const e of src.exceptions ?? []) {
      if (e.x >= 0 && e.y >= 0 && e.x < l && e.y < h) cases[e.y * l + e.x].bloque = e.bloque;
    }
    return { l, h, cases };
  }
  function assembler(sources, racine) {
    const parId = new Map(sources.map((s) => [s.id, s]));
    const src0 = parId.get(racine);
    if (!src0) throw new Error(`carte inconnue : ${racine}`);
    const poses = /* @__PURE__ */ new Map([[racine, { ox: 0, oy: 0 }]]);
    const file = [racine];
    while (file.length) {
      const id = file.shift(), s = parId.get(id), p = poses.get(id);
      const h = s.grille.length, l = s.grille[0].length;
      for (const lien of s.liens ?? []) {
        const v = parId.get(lien.vers);
        if (!v || poses.has(lien.vers)) continue;
        const vh = v.grille.length, vl = v.grille[0].length;
        const q = lien.bord === "E" ? { ox: p.ox + l, oy: p.oy + lien.decalage } : lien.bord === "O" ? { ox: p.ox - vl, oy: p.oy + lien.decalage } : lien.bord === "S" ? { ox: p.ox + lien.decalage, oy: p.oy + h } : { ox: p.ox + lien.decalage, oy: p.oy - vh };
        poses.set(lien.vers, q);
        file.push(lien.vers);
      }
    }
    let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
    for (const [id, p] of poses) {
      const s = parId.get(id);
      x0 = Math.min(x0, p.ox);
      y0 = Math.min(y0, p.oy);
      x1 = Math.max(x1, p.ox + s.grille[0].length);
      y1 = Math.max(y1, p.oy + s.grille.length);
    }
    const L = x1 - x0, H = y1 - y0;
    // Le dehors de la carte se remplit du pourtour de son biome (hors : sol, décor, étage).
    const biomeRacine = src0.biome, hors = BIOMES[biomeRacine].hors;
    const vide = { sol: hors.sol, decor: hors.decor ?? null, type: "mur", etage: hors.etage ?? ETAGE_SOL, bloque: true, carte: "", biome: biomeRacine };
    const esp = {
      id: racine,
      biome: biomeRacine,
      l: L,
      h: H,
      cases: Array.from({ length: L * H }, () => ({ ...vide })),
      objets: [],
      zones: [],
      inaccessibles: [],
      cartes: [],
      interieur: !!src0.interieur
    };
    for (const [id, p] of poses) {
      const s = parId.get(id), r = resoudre(s), ox = p.ox - x0, oy = p.oy - y0;
      const pl = { id, nom: s.nom, ox, oy, l: r.l, h: r.h };
      esp.cartes.push(pl);
      for (let y = 0; y < r.h; y++) for (let x = 0; x < r.l; x++) esp.cases[(oy + y) * L + ox + x] = r.cases[y * r.l + x];
      for (const o of s.objets) esp.objets.push({ ...o, x: o.x + ox, y: o.y + oy, carte: id });
      for (const z of s.zonesPeche) {
        esp.zones.push({ ...z, carte: id, rects: z.rects.map((q) => ({ ...q, x: q.x + ox, y: q.y + oy })) });
      }
      for (const q of s.inaccessibles ?? []) {
        esp.inaccessibles.push({ nom: q.nom, carte: id, rect: { ...q.rect, x: q.rect.x + ox, y: q.rect.y + oy } });
      }
    }
    esp.cartes.sort((a, b) => a.id === racine ? -1 : b.id === racine ? 1 : 0);
    return esp;
  }
  var caseEn = (e, x, y) => x < 0 || y < 0 || x >= e.l || y >= e.h ? null : e.cases[y * e.l + x];
  function caseEtendue(e, x, y) {
    const c = caseEn(e, x, y);
    if (c) return c;
    const b = e.cases[Math.max(0, Math.min(e.h - 1, y)) * e.l + Math.max(0, Math.min(e.l - 1, x))];
    // Autour d'un intérieur, le mur ; dehors, l'eau se prolonge (un pont ou un ponton passe au-dessus de l'eau) et la
    // terre ferme devient le pourtour du biome.
    if (e.interieur) return { sol: null, decor: null, type: "mur", etage: ETAGE_SOL, bloque: true, carte: "" };
    const hors = BIOMES[b.biome].hors;
    const eau = TYPES[b.type].eau || !!(b.decor && MOTIFS[b.decor]?.type === "pont");
    if (!eau) return { sol: hors.sol, decor: hors.decor ?? null, type: "mur", etage: hors.etage ?? (b.etage || ETAGE_SOL), bloque: true, carte: "", biome: b.biome };
    // L'eau du bord se prolonge avec son sol (D21) : son style ne change pas au bord de la carte.
    return { sol: MOTIFS[b.sol]?.liquide ? b.sol : "eau", decor: null, type: "eau_calme", etage: 1, bloque: true, carte: "", biome: b.biome };
  }
  function zoneEn(e, x, y) {
    for (const z of e.zones) for (const r of z.rects) if (x >= r.x && y >= r.y && x < r.x + r.l && y < r.y + r.h) return z;
    return null;
  }
  function objetsEn(e, genre, x, y) {
    return e.objets.filter((o) => o.genre === genre && o.x === x && o.y === y);
  }
  var depart = (e) => {
    const d = e.objets.find((o) => o.genre === "depart");
    return d ? { x: d.x, y: d.y, dir: d.dir } : { x: 1, y: 1, dir: SUD };
  };

