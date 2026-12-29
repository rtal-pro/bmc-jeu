  // src/app/stash.js
  // Les objets cachés par Rodolphe (D41) : chacun est dans ce qui se casse à l'endroit précis où il l'a posé — le décor déjà
  // là, un arbre que l'on secoue, ou son tonneau (art/pieces/hero_pack.py). La liste : MAP_DATA[<carte>].stashes, faite par
  // art/maps/generate.py. La casse suit son dessin et ses durées (sources/peche/world.js, barrel) : fendu un instant, en
  // morceaux, douze éclats, deux étoiles, et l'objet qui bondit puis vient au sac (D68) ; le sac plein, il attend là.
  // profile.stashes[<identifiant>] : 1 ouvert, l'objet attend ; 2 ramassé.
  function createStashes(game, profile, renderer, collect) {
    const MAP = LEVEL.map, SHOWN = 0.74, PACK_CELL = 48;              // ses points d'écran par case : 32 × 1,5
    const byKey = new Map();
    let time = 0;
    const space = game.espaces[game.espaceDe[MAP]], map = space?.cartes.find((placed) => placed.id === MAP);
    if (map) for (const [id, x, y, item, kind] of MAP_DATA[MAP].stashes ?? []) {
      const cell = caseEn(space, x + map.ox, y + map.oy), state = profile.stashes[id] ?? 0;
      const stash = { id, item, kind, x: x + map.ox, y: y + map.oy, state, opened: state ? -99 : null, wet: !!TYPES[cell.type].eau, free: cell.bloque };
      byKey.set(stash.y * space.l + stash.x, stash);
      if (kind === "barrel" && !state && !stash.wet) cell.bloque = true;          // sur l'eau, rien à barrer : on n'y marche pas
    }
    const at = (here, x, y) => here === space && byKey.get(y * space.l + x) || null;
    const age = (stash) => time - stash.opened;

    // Un coup : la cachette s'ouvre. Rend vrai si c'était son premier.
    function open(stash) {
      if (stash.state) return false;
      stash.state = profile.stashes[stash.id] = 1;
      stash.opened = time;
      if (stash.kind === "barrel") caseEn(space, stash.x, stash.y).bloque = stash.free;
      return true;
    }
    // À portée, l'objet vient tout seul. Pas la place : on le dit une fois par passage.
    const NEAR = 1.7;
    function step() {
      time += 1 / 60;
      if (espaceCourant(game) !== space || game.dialogue) return;
      for (const stash of byKey.values()) {
        if (stash.state !== 1 || age(stash) < SHOWN) continue;
        if (Math.hypot(game.heros.x - stash.x, game.heros.y - stash.y) > NEAR) stash.told = false;
        else if (roomFor(profile, stash.item) > 0) {
          stash.state = profile.stashes[stash.id] = 2;
          collect.drop([[stash.item, 1]], stash.x, stash.y);
        } else if (!stash.told) {
          stash.told = true;
          collect.full(stash.item);
        }
      }
    }

    // L'étincelle en croix, ses tailles en points de son écran.
    function spark(lines, x, y, size, colour = [1, 0.965, 0.67, 1]) {
      if (size <= 0) return;
      const reach = size / PACK_CELL, ep = 2 / PACK_CELL;
      lines.push({ x0: x, y0: y - reach, x1: x, y1: y + reach, ep, coul: colour }, { x0: x - reach, y0: y, x1: x + reach, y1: y, ep, coul: colour });
    }
    const CHIP = [[[-3, -6, 6, 12], [0.263, 0.122, 0.149, 1]], [[-2, -5, 4, 10], null], [[-2, -4, 1, 8], [1, 0.91, 0.596, 1]]];
    const WOOD = [0.855, 0.459, 0.196, 1], IRON = [0.439, 0.741, 0.78, 1], LEAF = [0.42, 0.68, 0.24, 1];
    function chips(lines, stash, x, y, t) {
      for (let j = 0; j < 12; j++) {
        const share = t / (0.46 + (j % 4) * 0.08);
        if (share > 1) continue;
        const middleX = x + (j % 2 ? -1 : 1) * (11 + (j * 19) % 35) * share / PACK_CELL;
        const middleY = y - (17 * (1 - share) + Math.sin(share * Math.PI) * (19 + j * 3)) / PACK_CELL;
        const turn = share * (j % 2 ? 7 : -8), cos = Math.cos(turn) / PACK_CELL, sin = Math.sin(turn) / PACK_CELL;
        for (const [[left, top, width, height], colour] of CHIP) {
          const centre = left + width / 2, point = (down) => [middleX + centre * cos - down * sin, middleY + centre * sin + down * cos];
          const [x0, y0] = point(top), [x1, y1] = point(top + height);
          lines.push({ x0, y0, x1, y1, ep: width / PACK_CELL, coul: colour ?? (stash.kind === "barrel" ? (j % 3 ? WOOD : IRON) : j % 3 ? LEAF : WOOD) });
        }
      }
    }

    // Ce qu'il faut dessiner dans la vue : les tonneaux, leurs morceaux, les objets qui attendent.
    function draw(here, view, sprites, lines) {
      if (here !== space) return;
      for (const stash of byKey.values()) {
        if (stash.x < view.x0 - 2 || stash.x > view.x1 + 2 || stash.y < view.y0 - 2 || stash.y > view.y1 + 3) continue;
        const x = stash.x + 0.5, y = stash.y + 0.86, clock = time;
        const barrel = (name, shift = 0) => sprites.push({ nom: `stash_${name}`, x: x + shift / PACK_CELL, y, ombre: name !== "broken", reflet: stash.wet, tri: name === "broken" ? stash.y + 0.1 : y });
        if (!stash.state) {
          if (stash.kind === "barrel") barrel("barrel");
          spark(lines, x + 9 / PACK_CELL, y - 49 / PACK_CELL, 3 + Math.sin(clock * 6) * 2);
          continue;
        }
        const t = age(stash);
        if (stash.kind === "barrel") barrel(t < 0.09 ? "cracked" : "broken", t < 0.09 ? 4 : 0);
        if (t < SHOWN) chips(lines, stash, x, y, t);
        if (t < 0.18) {
          spark(lines, x - 13 / PACK_CELL, y - 25 / PACK_CELL, 17 - t * 74, [1, 1, 1, 1]);
          spark(lines, x + 9 / PACK_CELL, y - 39 / PACK_CELL, 10 - t * 45);
        }
        if (stash.state === 1 && t >= 0.08) {
          const share = Math.min(1, (t - 0.08) / 0.65), lift = (6 + 44 * Math.sin(share * Math.PI) + 2 * Math.sin(clock * 5)) / PACK_CELL;
          sprites.push({ nom: `bmc_${stash.item}`, x, y, haut: lift, ombre: !stash.wet, tri: y + 0.02 });
          spark(lines, x + 12 / PACK_CELL, y - lift - 18 / PACK_CELL, 3 + Math.sin(clock * 7));
        }
      }
    }
    return { at, open, draw, step, all: () => [...byKey.values()] };
  }
