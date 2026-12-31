  // src/rendu/pose.js
  // La géométrie fixe d'un espace : carreaux du sol, décors posés, arêtes d'ombre, champ d'eau. Elle lit les registres
  // TERRAINS, MOTIFS, BATIMENTS et BIOMES (src/biomes/registre.js) et ne nomme aucun biome ni aucun jeu de tuiles.
  // Sortie de monde.js pour qu'aucun des deux ne dépasse 600 lignes.
  var WALL_LAMP_BRACKET = 0.35;   // avancée d'une lanterne de façade devant son mur, en cases (D11)
  var PLEIN = [1, 1, 1, 1];
  var TEINTE_SOL = [1, 1, 0.98, 1];   // les sols perdent 2 % de bleu : un rien plus chauds que leurs pièces
  // Un sol peint à coins (D15, art/piece_index.py) : chaque case porte la matière 0 ou 1, tirée au hasard ; une
  // case au bord du sol (une de ses huit voisines n'en est pas) porte toujours la 0, celle des carreaux de bord.
  // Le carreau plein dont les coins sont les cases (i, j) à (i + 1, j + 1) est 15_k, k les bits des matières 1.
  // Les matières des quatre coins d'un carreau d'un sol à coins (art/piece_index.py) : 1 si le hasard le veut et
  // si le coin est sur le sol ; sans bords, il faut de plus que ses 8 voisins y soient (seuls les pleins varient).
  function matieresDesCoins(c, dedans, i, j, bords) {
    let k = 0;
    [[0, 0], [1, 0], [0, 1], [1, 1]].forEach(([dx, dy], bit) => {
      const x = i + dx, y = j + dy;
      if (hacher(x, y, 7) >= 0.5 || !dedans(c(x, y))) return;
      if (!bords) for (let oy = -1; oy <= 1; oy++) for (let ox = -1; ox <= 1; ox++) if (!dedans(c(x + ox, y + oy))) return;
      k |= 1 << bit;
    });
    return k;
  }
  function grilleEtendue(e, m) {
    const x0 = -m, y0 = -m, l = e.l + 2 * m, h = e.h + 2 * m, g = new Array(l * h);
    for (let y = 0; y < h; y++) for (let x = 0; x < l; x++) g[y * l + x] = caseEtendue(e, x + x0, y + y0);
    return (x, y) => {
      const i = x - x0, j = y - y0;
      return i < 0 || j < 0 || i >= l || j >= h ? caseEtendue(e, x, y) : g[j * l + i];
    };
  }
  function construireEspace(rd) {
    const e = rd.esp, P = rd.hab.places, B = e.interieur ? 6 : BORD;
    const c = grilleEtendue(e, B + 2);
    const sol = rd.lotSol, sur = rd.lotSurSol;
    sol.vider();
    sur.vider();
    rd.fixes = [];
    rd.aretes = [];
    rd.structures = [];
    rd.lampesFixes = [];
    rd.lueursFixes = [];
    if (e.interieur) poserInterieur(rd, c);
    else poserTerrains(rd, B, c);
    for (let y = -B; y < e.h + B; y++) for (let x = -B; x < e.l + B; x++) {
      const k = c(x, y), h1 = hacher(x, y, 1), h2 = hacher(x, y, 2), h3 = hacher(x, y, 4);
      const md = k.decor ? MOTIFS[k.decor] : null;
      if (md?.pont) {
        // Un ouvrage (ponton, pont) : une tuile par case ; sa rambarde, s'il en a une, le long des bords qui donnent sur l'eau
        // (la case voisine a un sol liquide et n'est d'aucun ouvrage) : jamais face à la terre, où elle barrerait le
        // chemin (D22). Son sens est une donnée de la carte (D22) : un ouvrage `couche`, qu'on traverse d'est en ouest, a
        // ses rambardes couchées au nord et au sud ; les autres, debout à l'est et à l'ouest.
        const pc = md.pont, facesWater = (cellX, cellY) => {
          const near = c(cellX, cellY);
          return !!liquide(near) && !(near.decor && MOTIFS[near.decor]?.pont);
        };
        // Un plancher à rives (D23) : un longeron sur chaque bord que ne prolonge aucun ouvrage, à l'ouest et à l'est
        // (`_w`, `_e`, `_we`) ou, couché, au nord et au sud (`_n`, `_s`, `_ns`) ; d'une case à l'autre, rien ne coupe
        // les planches.
        let tuile = pc.tuile;
        if (pc.rives) {
          const isWork = (cellX, cellY) => !!(c(cellX, cellY).decor && MOTIFS[c(cellX, cellY).decor]?.pont);
          const [openBefore, openAfter] = pc.couche ? [!isWork(x, y - 1), !isWork(x, y + 1)] : [!isWork(x - 1, y), !isWork(x + 1, y)];
          const [firstSide, secondSide] = pc.couche ? ["_n", "_s"] : ["_w", "_e"];
          tuile += openBefore && openAfter ? firstSide + secondSide.slice(1) : openBefore ? firstSide : openAfter ? secondSide : "";
        }
        sur.quad(x, y, 1, 1, P[tuile], PLEIN);
        rd.structures.push({ x, y, h: pc.h });
        if (pc.rambarde && pc.couche) {
          if (facesWater(x, y - 1)) rd.fixes.push({ nom: pc.rambarde, x, y: y + 0.12, reflet: true });
          if (facesWater(x, y + 1)) rd.fixes.push({ nom: pc.rambarde, x, y: y + 1, reflet: true });
        } else if (pc.rambarde) {
          if (facesWater(x - 1, y)) rd.fixes.push({ nom: pc.rambarde, x: x + 0.1, y: y + 1, reflet: true });
          if (facesWater(x + 1, y)) rd.fixes.push({ nom: pc.rambarde, x: x + 0.9, y: y + 1, reflet: true });
        }
      } else if (md?.tuileSur) {
        // Un carreau à plat sur l'eau ou le sol (les nénuphars) : l'une de ses variantes, tirée au hasard de la case. Un
        // décor `deTravers` (D23, avis 3) glisse d'un rien et se retourne d'une case à l'autre : l'herbier ne se lit pas
        // en damier (il flotte sur l'eau libre, ses 8 voisines sont de l'eau : le glissement reste sur l'eau).
        const flat = Array.isArray(md.tuileSur) ? md.tuileSur[Math.floor(h1 * md.tuileSur.length)] : md.tuileSur;
        const [slideX, slideY] = md.deTravers ? [(h3 - 0.5) * 0.3, (hacher(x, y, 6) - 0.5) * 0.24] : [0, 0];
        sur.quad(x + slideX, y + slideY, 1, 1, P[flat], PLEIN, NaN, 0, 0, !!md.deTravers && h2 < 0.5);
      }
      if (md?.grandesTouffes) {
        // Des touffes larges d'une case, cernées (D53) : une ou deux par case, décalées au hasard, sinon elles se brouillent.
        for (let i = 0; i < md.grandesTouffes; i++) {
          const hh = hacher(x, y * 2 + i, 9), foot = y + (md.grandesTouffes > 1 ? 0.42 + i * 0.5 : 0.8 + hacher(x, y, 14) * 0.18);
          rd.fixes.push({ nom: md.touffes[Math.floor(hh * md.touffes.length)], x: x + (md.grandesTouffes > 1 ? 0.28 + i * 0.44 : 0.5) + (hacher(x, y * 2 + i, 13) - 0.5) * 0.36,
            y: foot, miroir: false, vent: md.ventTouffes ?? 1.7, phase: hh * 6.28, tri: foot, froisse: true, cell: y * e.l + x });
        }
      } else if (md?.touffes) {
        // Les herbes hautes : six touffes par case, qui ploient quand on les traverse (froisse).
        const noms = md.touffes;
        for (let r = 0; r < 2; r++) for (let i = 0; i < 3; i++) {
          const hh = hacher(x * 3 + i, y * 2 + r, 9);
          rd.fixes.push({ nom: noms[Math.floor(hh * noms.length)], x: x + 0.18 + i * 0.32, y: y + (r ? 0.995 : 0.52), miroir: md.miroirTouffes !== false && hh > 0.5, vent: md.ventTouffes ?? 1.7, phase: hh * 6.28, tri: y + (r ? 0.995 : 0.52), froisse: true, cell: y * e.l + x });
        }
      } else if (md?.dessins) poserDecor(rd, md, x, y, h1, h2, h3);
      else if (!k.decor && !k.bloque && k.carte !== "" && k.type !== "porte") {
        // Le semis d'un sol (coquillages sur le sable, fleurs dans l'herbe), tiré au hasard de la case.
        const se = TERRAINS[MOTIFS[k.sol]?.terrain]?.semis;
        if (se && h1 < se.p) {
          const s = { nom: se.noms[Math.floor(h2 * se.noms.length)], x: x + 0.2 + h3 * 0.6, y: y + 0.35 + h2 * 0.5 };
          if (se.vent) {
            s.vent = se.vent;
            s.phase = h3 * 6.28;
          }
          rd.fixes.push(s);
        }
      }
      // Les arêtes d'ombre : le bord d'une case haute au-dessus d'une plus basse (l'ombre portée du relief).
      const r0 = relief(k);
      if (r0 > 0) for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
        const v = c(x + dx, y + dy), r1 = relief(v);
        if (r1 >= r0 || v.decor && MOTIFS[v.decor]?.type === "pont" || escalier(v) || escalier(k)) continue;
        const d = (r0 - r1) * 0.55 + (liquide(v) ? 0.5 : 0);
        rd.aretes.push(dx === 1 ? { x0: x + 1, y0: y, x1: x + 1, y1: y + 1, nx: 1, ny: 0, d } : dx === -1 ? { x0: x, y0: y, x1: x, y1: y + 1, nx: -1, ny: 0, d } : dy === 1 ? { x0: x, y0: y + 1, x1: x + 1, y1: y + 1, nx: 0, ny: 1, d } : { x0: x, y0: y, x1: x + 1, y1: y, nx: 0, ny: -1, d });
      }
    }
    // Les tapis se posent sur le sol, après lui (une couche à eux).
    sol.layer();
    for (const o of e.objets) {
      if (o.genre === "batiment") {
        const f = BATIMENTS[o.motif];
        if (!f) continue;
        // D11, la lumière en relief place la lampe dans l'espace : haut, sa hauteur au-dessus du pied de la façade ;
        // devant, la potence qui la tient en avant du mur. Une maison déclare sa lanterne dans sa pièce (PIECE_LAMPS).
        const foot = o.y + o.h - 0.04, lamp = PIECE_LAMPS[f.dessin];
        rd.fixes.push({ nom: f.dessin, x: o.x, y: foot, ombre: true, percee: f.percee });
        // Ses couches (D58, un grand arbre) : au même pied, triées juste derrière ou juste devant lui, dans leur ordre.
        (f.couches ?? []).forEach(({ dessin, derriere, ...wind }, rank) => rd.fixes.push({ nom: dessin, x: o.x, y: foot, ombre: true, percee: f.percee,
          tri: foot + (derriere ? -1 : 1) * (0.003 + rank * 1e-4), ...wind }));
        if (lamp) rd.lampesFixes.push({ x: o.x + lamp[0], y: foot + lamp[1], haut: Math.max(0, -lamp[1]), devant: WALL_LAMP_BRACKET });
      } else if (o.genre === "meuble") {
        const foot = o.y + o.h - 0.06, lamp = PIECE_LAMPS[o.motif];
        // Un meuble accroché au mur (fenêtre, étagère, carte : `mural`) ne porte pas d'ombre au sol.
        rd.fixes.push({ nom: o.motif, x: o.x, y: foot, ombre: !o.mural });
        // Un meuble qui éclaire (un réverbère) : sa lumière part de son pied, son halo luit sur sa lanterne.
        // La lumière plate s'étale autour du point posé (le pied : le sol s'éclaire sous le réverbère, pas
        // derrière lui) ; le relief place la lanterne à `haut` cases au-dessus, en (x, y + haut + devant) :
        // devant = −haut garde cet aplomb sur le pied.
        if (lamp) {
          const height = Math.max(0, -lamp[1]);
          rd.lampesFixes.push({ x: o.x + lamp[0], y: foot, haut: height, devant: -height });
          rd.lueursFixes.push({ nom: "halo", x: o.x + lamp[0], y: foot + lamp[1], ech: 0.45 });
        }
      }
      // Un tapis : une image posée à plat sur le sol, sur laquelle on marche (il ne bloque rien).
      else if (o.genre === "tapis") sol.quad(o.x, o.y, o.l, o.h, P[o.motif], PLEIN);
      else if (o.genre === "panneau" && !e.interieur) rd.fixes.push({ nom: "panneau", x: o.x + 0.5, y: o.y + 0.95, ombre: true });
    }
    sol.seal();
    // Les décors et les arêtes se lisent par fenêtre (rendu/carres.js, windowByKey) : rangés par y. L'ordre de dessin
    // se refait à chaque image, par tri (frame.js) ; tri vaut y pour tout décor fixe.
    for (const s of rd.fixes) if (s.tri === void 0) s.tri = s.y;
    // Les décors du bord d'une eau calme s'y reflètent (lot 3, une eau qui déclare un miroir, D21) : une touffe de
    // roseaux dans l'eau, un arbre ou une maison dont le pied touche l'eau ou la surplombe de moins de deux cases (le
    // reflet descend sous le pied).
    const miroir = (k) => liquide(k) && (MOTIFS[k.sol]?.eau?.miroir ?? 0) > 0;
    if (!e.interieur) for (const s of rd.fixes) {
      if (s.reflet === false) continue;
      const x = Math.floor(s.x), y = Math.floor(s.y - 0.01);
      for (let dx = 0; dx < 3 && !s.reflet; dx++) for (let dy = 0; dy < 3 && !s.reflet; dy++) if (miroir(c(x + dx, y + dy))) s.reflet = true;
    }
    rd.fixes.sort((a, b) => a.y - b.y);
    // Les grands décors (D26 ; une tour fait 12 cases de haut, une maison 8 de large) dépassent les marges de la
    // fenêtre des décors (frame.js, DECOR_REACH_BELOW, DECOR_REACH_SIDE). Marqués « grand », ils restent dans fixes et
    // sont rangés aussi à part, triés par y : on les cherche dans une fenêtre élargie à la mesure du plus grand d'entre
    // eux, et la fenêtre étroite, moins chère, garde les autres.
    rd.grandsFixes = [];
    rd.tallestFix = 0;
    rd.widestFix = 0;
    for (const s of rd.fixes) {
      const p = P[s.nom];
      if (!p) continue;
      const k = s.ech ?? 1, tall = p.hc * k + (s.haut ?? 0), wide = Math.max(p.ax, p.l - p.ax) * k;
      if (tall <= DECOR_REACH_BELOW && wide <= DECOR_REACH_SIDE) continue;
      s.grand = true;
      rd.grandsFixes.push(s);
      rd.tallestFix = Math.max(rd.tallestFix, tall);
      rd.widestFix = Math.max(rd.widestFix, wide);
    }
    rd.aretes.sort((a, b) => a.y0 - b.y0);
    rd.structures.sort((a, b) => a.y - b.y);
    champEau(rd, B, c);
  }
  // Un intérieur (D15) : le sol d'une case est l'un des `carreaux` de son motif, tiré au hasard de la case (le `seuil`
  // sous la porte) ; le mur du fond, l'une des `faces` du motif de la première rangée, aussi haute que sa pièce (1,5
  // case pour les murs de la Côte, 2,5 pour ceux du marais, D31). Les murs de côté et de devant se voient par leur
  // `dessus` (D31) : un carreau par case de mur, et aux deux coins du fond une colonne qui monte jusqu'au haut de la face.
  function poserInterieur(rd, c) {
    const e = rd.esp, P = rd.hab.places, sol = rd.lotSol;
    const tileOf = (list, x, y, salt) => list[Math.floor(hacher(x, y, salt) * list.length)];
    sol.layer();
    for (let y = 0; y < e.h; y++) for (let x = 0; x < e.l; x++) {
      const k = c(x, y), floor = MOTIFS[k.sol]?.carreaux;
      if (floor) sol.quad(x, y, 1, 1, P[k.type === "porte" ? MOTIFS[k.sol].seuil ?? floor[0] : tileOf(floor, x, y, 5)], PLEIN);
    }
    sol.layer();
    let top = 1;
    for (let x = 1; x < e.l - 1; x++) {
      const faces = MOTIFS[c(x, 0).sol]?.faces, face = faces && P[tileOf(faces, x, 0, 6)];
      if (!face) continue;
      sol.quad(x, 1 - face.hc, 1, face.hc, face, PLEIN);
      top = Math.min(top, 1 - face.hc);
    }
    for (let y = 0; y < e.h; y++) for (let x = 0; x < e.l; x++) {
      const k = c(x, y), cap = MOTIFS[k.sol]?.dessus && P[MOTIFS[k.sol].dessus];
      if (!cap || (y === 0 && x > 0 && x < e.l - 1)) continue;
      if (y === 0) for (let up = top; up < 0; up += 1) sol.quad(x, up, 1, 1, cap, PLEIN);
      sol.quad(x, y, 1, 1, cap, PLEIN);
    }
  }
  // Les sols peints d'un dehors (D15), du plus bas au plus haut (ORDRE_TERRAINS) : chacun recouvre le bord des
  // précédents. Le fond du biome (son sable) passe d'abord, sous toute la terre ferme ; puis les berges ; puis les autres.
  function poserTerrains(rd, B, c) {
    const { under, over } = groundLayers(rd.esp);
    for (const [nom, dedans] of under) poserCouche(rd, B, c, nom, dedans);
    poserBerges(rd, B, c);
    for (const [nom, dedans] of over) poserCouche(rd, B, c, nom, dedans);
  }
  // Les couches de sol peint d'un dehors, [nom, dedans(case)] : sous les berges (les fonds), puis par-dessus.
  function groundLayers(esp) {
    const fondDe = (k) => biomeDe(k).fond;
    const rang = (n) => ORDRE_TERRAINS.indexOf(n);
    const fonds = [...new Set(esp.cases.map(fondDe).filter(Boolean))].sort((a, b) => rang(a) - rang(b)), fond0 = fonds[0];
    // Une case porte son sol, et le sol dont ce sol est l'humeur (posé dessous).
    const porte = (nom) => (k) => {
      const terrain = MOTIFS[k.sol]?.terrain;
      return terrain === nom || (terrain !== undefined && TERRAINS[terrain]?.humeurDe === nom);
    };
    return {
      under: fonds.map((nom) => [nom, (k) => !liquide(k) && (nom === fond0 || fondDe(k) === nom) || porte(nom)(k)]),
      over: ORDRE_TERRAINS.filter((nom) => !fonds.includes(nom)).map((nom) => [nom, porte(nom)])
    };
  }
  // Le contrôle de D20, par les règles du rendu (outils/walk_marsh.js) : sur toute la carte d'un dehors, combien de
  // carreaux pleins à parité ont un voisin (à gauche, au-dessus) qui porte exactement le même carreau.
  function identicalGroundNeighbours(esp) {
    const c = grilleEtendue(esp, BORD + 2), { under, over } = groundLayers(esp);
    let parityTiles = 0, identical = 0;
    for (const [nom, dedans] of [...under, ...over]) {
      if (!PARITY_GROUNDS.has(nom)) continue;
      let above = new Array(esp.l + 1).fill(null);
      for (let j = -1; j < esp.h; j++) {
        const row = new Array(esp.l + 1).fill(null);
        for (let i = -1; i < esp.l; i++) {
          const name = groundTileName(nom, c, dedans, i, j);
          if (!name || !name.startsWith(`${nom}_15_`)) continue;
          parityTiles++;
          if (row[i] === name || above[i + 1] === name) identical++;
          row[i + 1] = name;
        }
        above = row;
      }
    }
    return { parityTiles, identical };
  }
  // Un sol posé par la grille décalée : un carreau à chaque coin de quatre cases, choisi par celles qui sont dedans.
  function poserCouche(rd, B, c, nom, dedans) {
    const e = rd.esp, P = rd.hab.places, sol = rd.lotSol;
    sol.layer();
    for (let j = -B - 1; j < e.h + B; j++) for (let i = -B - 1; i < e.l + B; i++) {
      const name = groundTileName(nom, c, dedans, i, j);
      if (name) sol.quad(i + 0.5, j + 0.5, 1, 1, P[name], TEINTE_SOL);
    }
  }
  // Le carreau du sol peint `nom` au coin des cases (i, j) à (i + 1, j + 1), ou null s'il n'y en a pas. Un plein à
  // parité (D20) prend la parité de sa case : deux voisins n'ont jamais le même (walk_marsh le vérifie) ; le plein sans
  // matière, seul plein d'un ruban étroit, prend en plus un de ses tirages au hasard de la case.
  function groundTileName(nom, c, dedans, i, j) {
    const t = TERRAINS[nom];
    const m = (dedans(c(i, j)) ? 1 : 0) | (dedans(c(i + 1, j)) ? 2 : 0) | (dedans(c(i, j + 1)) ? 4 : 0) | (dedans(c(i + 1, j + 1)) ? 8 : 0);
    if (!m) return null;
    const draws = PARITY_GROUNDS.get(nom);
    if (m === 15 && draws) {
      const labels = matieresDesCoins(c, dedans, i, j, false);
      return `${nom}_15_${labels}_${((i + j) & 1) + (labels ? 0 : 2 * Math.floor(hacher(i, j, 9) * draws))}`;
    }
    const v = t.coins && t.bords ? `_${matieresDesCoins(c, dedans, i, j, true)}` : m !== 15 ? "" : t.coins ? `_${matieresDesCoins(c, dedans, i, j, false)}` : ["", "b", "c", "d"][Math.floor(hacher(i, j, 3) * 4)];
    return `${nom}_${m}${v}`;
  }
  // Un décor dessiné (un arbre, un argousier) : l'un de ses dessins, tiré au hasard de la case.
  function poserDecor(rd, md, x, y, h1, h2, h3) {
    const [px, py] = md.pos ?? [0.5, 0.93];
    // Un décor `retourne` est toujours vu en miroir (le dessus d'un mur de l'est, celui de l'ouest retourné) ; un décor
    // relevé de `haut` cases (le dessus d'un mur, lot 5, tâche 34) est peint au-dessus de son pied, sans ombre portée.
    const s = { nom: md.dessins[Math.floor(h1 * md.dessins.length)], x: x + px, y: y + py,
      miroir: md.retourne === true || md.miroir !== false && h2 < 0.5, ombre: md.ombre !== false,
      cell: y * rd.esp.l + x };                          // sa case : un décor cassé change de dessin (D39, src/app/loot.js)
    if (md.epars) {                                      // une fleur pousse où elle veut dans sa case, pas en rang (D58)
      s.x += (hacher(x, y, 181) - 0.5) * md.epars;
      s.y += (hacher(x, y, 182) - 0.6) * md.epars * 0.7;
    }
    if (md.haut) s.haut = md.haut;
    if (md.reflet === false) s.reflet = false;          // un décor qui refuse son reflet (une eau qu'il bat lui-même)
    if (md.percee) s.percee = true;                      // un décor qui s'ouvre autour du héros qu'il cache (D26)
    if (md.vent) {
      s.vent = md.vent;
      s.phase = h3 * 6.28;
      if (md.revers) s.revers = md.revers;         // le feuillage que la rafale retourne (lot 4, les saules)
    }
    rd.fixes.push(s);
    // La lanterne d'un décor jamais vu en miroir (une porte de la ville, D33), comptée depuis son ancre : comme celle
    // d'un bâtiment, accrochée à son mur.
    const lamp = !s.miroir && PIECE_LAMPS[s.nom];
    if (lamp) rd.lampesFixes.push({ x: s.x + lamp[0], y: s.y + lamp[1], haut: Math.max(0, -lamp[1]) + (md.haut ?? 0), devant: WALL_LAMP_BRACKET });
  }
  // Les berges : la terre ferme haute qui surplombe une case d'eau, au nord ou sur ses côtés (src/da/motifs.js).
  function poserBerges(rd, B, c) {
    const e = rd.esp, P = rd.hab.places, sol = rd.lotSol;
    sol.layer();
    for (let y = -B; y < e.h + B; y++) for (let x = -B; x < e.l + B; x++) {
      if (!liquide(c(x, y))) continue;
      const haut = (dx, dy) => {
        const v = c(x + dx, y + dy);
        return !liquide(v) && relief(v) > 0;
      };
      if (haut(0, -1)) sol.quad(x, y, 1, 0.75, P.berge_s, PLEIN);
      if (haut(-1, 0)) sol.quad(x, y, 0.5, 1, P.berge_e, PLEIN);
      if (haut(1, 0)) sol.quad(x + 0.5, y, 0.5, 1, P.berge_o, PLEIN);
    }
  }
  // Le champ d'eau. Texture fine (4 points par case) : distance à la rive, profondeur. Textures par case,
  // lissées d'une case à l'autre : couleur et clarté de l'eau, couleur du fond, gouffre, courant, remous,
  // écume — l'eau de la case (eauDeCase, src/biomes/registre.js : son sol, sa carte, D5 et D21).
  function champEau(rd, B, c) {
    const e = rd.esp, gl = rd.gl, R = 4, b = B + 1, L = (e.l + 2 * b) * R, H = (e.h + 2 * b) * R;
    const terre = (x, y) => !liquide(c(x, y));
    const profond = (x, y) => MOTIFS[c(Math.floor(x), Math.floor(y)).sol]?.profond ? 1 : 0;
    const d = new Uint8Array(L * H * 4);
    for (let sy = 0; sy < H; sy++) for (let sx = 0; sx < L; sx++) {
      const wx = -b + (sx + 0.5) / R, wy = -b + (sy + 0.5) / R, cx = Math.floor(wx), cy = Math.floor(wy);
      let dist = 3;
      if (terre(cx, cy)) dist = 0;
      else for (let j = -3; j <= 3; j++) for (let i = -3; i <= 3; i++) {
        if (!terre(cx + i, cy + j)) continue;
        const ex = Math.max(cx + i - wx, 0, wx - (cx + i + 1)), ey = Math.max(cy + j - wy, 0, wy - (cy + j + 1));
        dist = Math.min(dist, Math.hypot(ex, ey));
      }
      let p = 0;
      for (let j = -2; j <= 2; j++) for (let i = -2; i <= 2; i++) p += profond(wx + i * 0.7, wy + j * 0.7);
      p /= 25;
      const k = (sy * L + sx) * 4;
      d[k] = Math.round(dist / 3 * 255);
      d[k + 1] = Math.round(p * 255);
      d[k + 3] = 255;
    }
    if (rd.tChamp) gl.deleteTexture(rd.tChamp);
    rd.tChamp = texture(gl, null, L, H, true, false, d);
    rd.champRect = [-b, -b, e.l + 2 * b, e.h + 2 * b];
    const CL = e.l + 2 * b, CH = e.h + 2 * b, N = 16, brut = new Float32Array(CL * CH * N), R0 = rd.hab.reglages;
    for (let cy = 0; cy < CH; cy++) for (let cx = 0; cx < CL; cx++) {
      const { style: st, flux, remous } = eauDeCase(e, c(cx - b, cy - b), cx - b, cy - b);
      const peu = hexVersRvb(st.peu ?? R0.eauPeu), fond = hexVersRvb(st.profond ?? R0.eauProfond);
      // D21 : miroir, herbier, lentilles, bulles, flotte valent 0 pour une eau qui n'en déclare pas (la mer de la côte).
      brut.set([...peu, st.clarte ?? 0, ...fond, flux[0], flux[1], remous, st.ecume ?? 1, st.miroir ?? 0, st.herbier ?? 0,
        st.lentilles ?? 0, st.bulles ?? 0, st.flotte ?? 0], (cy * CL + cx) * N);
    }
    const out = Array.from({ length: 4 }, () => new Uint8Array(CL * CH * 4));
    for (let cy = 0; cy < CH; cy++) for (let cx = 0; cx < CL; cx++) {
      const s = new Float32Array(N);
      let n = 0;
      for (let j = -1; j <= 1; j++) for (let i = -1; i <= 1; i++) {
        const x = cx + i, y = cy + j;
        if (x < 0 || y < 0 || x >= CL || y >= CH) continue;
        const w = i === 0 && j === 0 ? 2 : 1;
        for (let q = 0; q < N; q++) s[q] += brut[(y * CL + x) * N + q] * w;
        n += w;
      }
      for (let q = 0; q < N; q++) s[q] /= n;
      const o = (cy * CL + cx) * 4;
      const oct = (v) => Math.max(0, Math.min(255, Math.round(v * 255)));
      out[0].set([oct(s[0]), oct(s[1]), oct(s[2]), oct(s[3])], o);
      out[1].set([oct(s[4]), oct(s[5]), oct(s[6]), oct(s[11])], o);
      out[2].set([oct(s[7] / VITESSE_MAX * 0.5 + 0.5), oct(s[8] / VITESSE_MAX * 0.5 + 0.5), oct(s[9]), oct(s[10])], o);
      out[3].set([oct(s[12]), oct(s[13]), oct(s[14]), oct(s[15])], o);
    }
    for (const [cle, i] of [["tStyleA", 0], ["tStyleB", 1], ["tFlux", 2], ["tStyleC", 3]]) {
      if (rd[cle]) gl.deleteTexture(rd[cle]);
      rd[cle] = texture(gl, null, CL, CH, true, false, out[i]);
    }
  }
