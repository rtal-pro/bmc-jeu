  // src/app/loot.js
  // Le butin au sol et les décors cassés (D39).

  // Les décors cassés, coupés ou fouillés : un état de la partie, jamais de la carte. Le décor laisse ses restes, sur
  // lesquels on passe ; il revient à l'heure dite, hors de l'écran, et jamais sur quelqu'un.
  function createDecorState(game, profile, renderer) {
    const intact = new Map(), hits = new Map(), shaken = new Map();
    let fixesByCell = new Map();
    const keyOf = (space, x, y) => {
      const map = space.cartes.find((placed) => placed.id === caseEn(space, x, y)?.carte);
      return map ? `${map.id}:${x - map.ox}:${y - map.oy}` : null;
    };
    const spotOf = (key) => {
      const [mapId, x, y] = key.split(":"), space = game.espaces[game.espaceDe[mapId]];
      const map = space?.cartes.find((placed) => placed.id === mapId);
      return map ? { space, x: Number(x) + map.ox, y: Number(y) + map.oy } : null;
    };
    const decorAt = (key, cell) => intact.get(key)?.decor ?? cell.decor;

    // La case perd son décor : elle redevient son sol (de la terre où l'on passe, ou de l'eau).
    function open(key, space, x, y) {
      const cell = caseEn(space, x, y), rule = brokenRule(cell.decor);
      if (!rule?.remains || intact.has(key)) return;
      intact.set(key, { decor: cell.decor, type: cell.type, bloque: cell.bloque, etage: cell.etage });
      // Des tiges coupées sur l'eau flottent en tapis : la serpe se fraie un chemin (D47). Ailleurs, le sol d'avant.
      const mat = rule.gesture === "cut" && cell.bloque && TYPES[MOTIFS[cell.sol].type]?.eau, type = mat ? "sol" : MOTIFS[cell.sol].type ?? "sol";
      Object.assign(cell, { decor: null, type, bloque: TYPES[type].bloque, etage: mat ? ETAGE_SOL : TYPES[type].etage ?? cell.etage });
      if (space === renderer.esp) dressAll(y * space.l + x, rule.remains);
    }
    // Un décor en touffes a plusieurs images par case : deux portent les restes, les autres s'effacent.
    function dressAll(cell, remains) {
      const tufts = fixesByCell.get(cell) ?? [];
      tufts.forEach((fix, i) => dress(fix, tufts.length === 1 || i === 1 || i === tufts.length - 2 ? remains : null));
    }
    function undress(fix) {
      if (!fix.whole) return;
      Object.assign(fix, fix.whole);
      delete fix.whole;
    }
    function dress(fix, remains) {
      fix.whole = fix.whole ?? { nom: fix.nom, vent: fix.vent, ombre: fix.ombre, x: fix.home ?? fix.x };
      Object.assign(fix, { nom: remains ? `remains_${remains}` : "", vent: 0, ombre: false, x: fix.whole.x });
    }
    function restore(key, spot) {
      const cell = caseEn(spot.space, spot.x, spot.y), whole = intact.get(key);
      if (whole) Object.assign(cell, whole);
      intact.delete(key);
      if (spot.space === renderer.esp) fixesByCell.get(spot.y * spot.space.l + spot.x)?.forEach(undress);
    }

    // À l'entrée d'un espace : les décors posés, par case, et chacun dans l'état où on l'a laissé.
    function attach(space) {
      fixesByCell = new Map();
      shaken.clear();
      for (const fix of renderer.fixes) if (fix.cell !== void 0) fixesByCell.has(fix.cell) ? fixesByCell.get(fix.cell).push(fix) : fixesByCell.set(fix.cell, [fix]);
      for (const [cell, tufts] of fixesByCell) {
        const x = cell % space.l, y = Math.floor(cell / space.l), key = keyOf(space, x, y), whole = key && intact.get(key);
        if (whole) dressAll(cell, brokenRule(whole.decor).remains);
        else tufts.forEach(undress);
      }
    }

    // La règle du décor d'une case, s'il lui reste quelque chose à donner.
    function ruleAt(space, x, y) {
      const cell = caseEn(space, x, y), rule = cell && HARVEST[cell.decor];
      if (!rule || rule.soft && profile.equipped !== "sickle" && !(TYPES[cell.type].eau && !profile.equipped && profile.tools.sickle)) return null;      // au bord de l'eau, « Auto » les coupe (D68)
      return profile.harvested[keyOf(space, x, y)] === void 0 ? rule : null;
    }

    // Un coup sur une case : vrai si elle cède.
    function hit(space, x, y, strength) {
      const key = keyOf(space, x, y), rule = ruleAt(space, x, y);
      if (!rule) return false;
      const total = (hits.get(key) ?? 0) + strength;
      hits.set(key, total);
      if (rule.gesture !== "search") shaken.set(y * space.l + x, 14);
      if (total < (rule.hits ?? 1)) return false;
      hits.delete(key);
      profile.harvested[key] = rule.back === null ? -1 : profile.clock + rule.back;
      open(key, space, x, y);
      return true;
    }

    const occupied = (spot) => spot.space.id === game.espace && game.heros.x === spot.x && game.heros.y === spot.y
      || game.pnjs.some((npc) => npc.espace === spot.space.id && Math.abs(npc.x - spot.x) + Math.abs(npc.y - spot.y) < 2);

    function step(view) {
      for (const [cell, left] of shaken) {
        for (const fix of fixesByCell.get(cell) ?? []) {
          const home = fix.whole?.x ?? (fix.home = fix.home ?? fix.x);
          fix.x = left > 1 ? home + Math.sin(left * 1.9) * 0.05 * (left / 14) : home;
        }
        if (left > 1) shaken.set(cell, left - 1);
        else shaken.delete(cell);
      }
      if (profile.clock % 60) return;
      for (const [key, until] of Object.entries(profile.harvested)) {
        if (until < 0 || until > profile.clock) continue;
        const spot = spotOf(key);
        const seen = spot && spot.space.id === game.espace && spot.x > view.x0 - 2 && spot.x < view.x1 + 2 && spot.y > view.y0 - 2 && spot.y < view.y1 + 3;
        if (spot && intact.has(key) && (seen || occupied(spot))) continue;
        if (spot) restore(key, spot);
        delete profile.harvested[key];
      }
    }

    // Ce qui était cassé dans la sauvegarde.
    for (const key of Object.keys(profile.harvested)) {
      const spot = spotOf(key), cell = spot && caseEn(spot.space, spot.x, spot.y);
      if (cell && decorAt(key, cell)) open(key, spot.space, spot.x, spot.y);
      else delete profile.harvested[key];
    }
    // Le décor où un objet était caché (D41) cède d'un coup, quel qu'il soit, et repousse comme les autres.
    function shatter(space, x, y) {
      const key = keyOf(space, x, y), cell = caseEn(space, x, y);
      if (!cell.decor || !brokenRule(cell.decor).remains) return;
      profile.harvested[key] = profile.clock + (HARVEST[cell.decor]?.back ?? GAME_DAY);
      open(key, space, x, y);
    }
    // Un arbre ou un décor qui tremble.
    const shake = (space, x, y) => shaken.set(y * space.l + x, 14);
    return { attach, ruleAt, hit, step, intact, shatter, shake };
  }

  // Le butin : il saute de l'objet, rebondit, puis vient à Quinquin dès qu'il est assez près. Le sac plein, il reste là.
  function createLoot(game, profile, sow, onTake) {
    const PULL_REACH = 1.7, TAKE_REACH = 0.34, REST = 26;
    let pieces = [], seed = 0;
    const random = () => hacher(++seed, profile.clock, 171);

    // owned : déjà au sac (la récompense d'une quête, D76) ; ce qui saute n'est que l'image.
    function drop(found, x, y, owned = false) {
      for (const [id, count] of found) {
        // Un tas de briques ou de vers ne fait pas plus de quatre images au sol.
        const parts = Math.min(count, 4);
        for (let i = 0; i < parts; i++) {
          const angle = random() * 6.283, speed = 0.012 + random() * 0.022;
          pieces.push({ id, owned, count: Math.floor(count / parts) + (i < count % parts ? 1 : 0), x: x + 0.5, y: y + 0.62, height: 0.45,
            driftX: Math.cos(angle) * speed, driftY: Math.sin(angle) * speed * 0.7, rise: 0.07 + random() * 0.035, age: 0, pull: 0 });
        }
      }
    }
    function shards(kind, x, y, count) {
      for (let i = 0; i < count; i++) {
        sow({ nom: `shard_${kind}`, x: x + 0.5 + (random() - 0.5) * 0.4, y: y + 0.55, vx: (random() - 0.5) * 0.09, vy: -0.04 - random() * 0.06,
          grav: 0.0052, duree: 26 + Math.floor(random() * 12), a: 1.6, ech0: 1, ech1: 0.7, tri: y + 1.4 });
      }
    }

    function step() {
      const hero = position(game.heros), heroX = hero.x + 0.5, heroY = hero.y + 0.72;
      for (let i = pieces.length - 1; i >= 0; i--) {
        const piece = pieces[i];
        piece.age++;
        if (piece.height > 0 || piece.rise > 0) {
          piece.x += piece.driftX;
          piece.y += piece.driftY;
          piece.rise -= 0.0062;
          piece.height += piece.rise;
          if (piece.height <= 0) {
            piece.height = 0;
            piece.rise = piece.rise < -0.045 ? -piece.rise * 0.42 : 0;
            piece.driftX *= 0.5;
            piece.driftY *= 0.5;
          }
        }
        const away = Math.hypot(heroX - piece.x, heroY - piece.y);
        if (away > PULL_REACH) piece.told = false;
        if (piece.age < REST || away > PULL_REACH && !piece.pull) continue;
        if (!piece.owned && roomFor(profile, piece.id) <= 0) {                             // on le dit une fois par passage
          if (!piece.told) onTake(piece.id, 0);
          piece.told = true;
          piece.pull = 0;
          continue;
        }
        piece.pull = Math.min(0.24, (piece.pull || 0.02) + 0.012);
        const move = Math.min(1, piece.pull / Math.max(away, 1e-3));
        piece.x += (heroX - piece.x) * move;
        piece.y += (heroY - piece.y) * move;
        piece.height = Math.max(piece.height, 0.28 * Math.min(1, away));
        if (away > TAKE_REACH) continue;
        take(piece);
        if (!piece.count) pieces.splice(i, 1);
      }
    }
    function take(piece) {
      const taken = piece.owned ? piece.count : addItem(profile, piece.id, piece.count);
      piece.count -= taken;
      if (taken) onTake(piece.id, taken);
    }

    return {
      drop,
      shards,
      step,
      // En quittant un espace, il emporte ce qui restait au sol, si son sac le permet.
      gather: () => {
        for (const piece of pieces) take(piece);
        pieces = [];
      },
      sprites: () => pieces.map((piece) => ({ nom: itemPicture(piece.id), x: piece.x, y: piece.y, haut: piece.height, ech: 0.62, ombre: true, tri: piece.y })),
      count: () => pieces.length
    };
  }
