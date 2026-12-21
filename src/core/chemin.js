  // src/core/chemin.ts
  // Le parcours en largeur de tout l'espace depuis le héros. Sur les 40 000 cases du marais, un toucher doit tenir
  // dans une image (D19) : les cases vues sont rangées dans des tableaux d'entiers, une couche par étage rencontré,
  // et la réponse d'`occupe` est gardée par case. L'ordre de visite est celui d'une file : les trajets sont les mêmes
  // qu'avec le parcours par vagues d'avant (le rejeu, outils/replay.mjs, le prouve).
  function explorer(esp, x0, y0, etage0, occupe) {
    const cellCount = esp.l * esp.h;
    const levels = [], layerOfLevel = new Map(), cameFrom = [], cameDirection = [];
    const layerOf = (level) => {
      let layer = layerOfLevel.get(level);
      if (layer === void 0) {
        layer = levels.length;
        layerOfLevel.set(level, layer);
        levels.push(level);
        cameFrom.push(new Int32Array(cellCount).fill(-2));
        cameDirection.push(new Int8Array(cellCount));
      }
      return layer;
    };
    const occupancy = new Uint8Array(cellCount);
    const isOccupied = (x, y) => {
      const cell = y * esp.l + x;
      if (!occupancy[cell]) occupancy[cell] = occupe(x, y) ? 2 : 1;
      return occupancy[cell] === 2;
    };
    // Pour chaque case, le premier état (étage et case) qui l'a atteinte : c'est lui que suit le trajet.
    const firstReach = new Int32Array(cellCount).fill(-1);
    const startState = layerOf(etage0) * cellCount + y0 * esp.l + x0;
    cameFrom[0][y0 * esp.l + x0] = -1;
    firstReach[y0 * esp.l + x0] = startState;
    const queue = [startState];
    for (let head = 0; head < queue.length; head++) {
      const state = queue[head], fromCell = state % cellCount, x = fromCell % esp.l, y = (fromCell - x) / esp.l;
      const level = levels[(state - fromCell) / cellCount];
      for (let direction = 0; direction < 4; direction = direction + 1) {
        const step = pasPossible(esp, level, x, y, direction, isOccupied);
        if (!step.cases) continue;
        const layer = layerOf(step.etage), cell = step.y * esp.l + step.x;
        if (cameFrom[layer][cell] !== -2) continue;
        cameFrom[layer][cell] = state;
        cameDirection[layer][cell] = direction;
        if (firstReach[cell] < 0) firstReach[cell] = layer * cellCount + cell;
        queue.push(layer * cellCount + cell);
      }
    }
    // Comme avant la réécriture, une case hors de l'espace n'est pas bornée : (−1, y) lit la dernière case de la
    // rangée du dessus (défaut gardé, il change le rejeu : voir le journal du marais, tâche 7).
    return {
      atteint: (x, y) => firstReach[y * esp.l + x] >= 0,
      trajetVers: (x, y) => {
        if (!(firstReach[y * esp.l + x] >= 0)) return null;
        const directions = [];
        for (let state = firstReach[y * esp.l + x]; ; ) {
          const cell = state % cellCount, layer = (state - cell) / cellCount;
          if (cameFrom[layer][cell] < 0) break;
          directions.push(cameDirection[layer][cell]);
          state = cameFrom[layer][cell];
        }
        return directions.reverse();
      }
    };
  }
  function viser(p, cx, cy) {
    const esp = espaceCourant(p), h = p.heros, walking = pnjEn(p, cx, cy)?.mouv;
    // Un habitant en marche (D35) : on vise la case où il va, il s'y arrête pour attendre le héros (residents.js).
    if (walking?.cases) [cx, cy] = [walking.x0 + DX[walking.dir], walking.y0 + DY[walking.dir]];
    const c = caseEn(esp, cx, cy);
    if (!c) return null;
    const held = pnjCells(p, esp), exp = explorer(esp, h.x, h.y, h.etage, (x, y) => x >= 0 && x < esp.l && held.has(y * esp.l + x));
    const direct = pnjEn(p, cx, cy) ? null : exp.trajetVers(cx, cy);
    if (direct) return { dirs: direct, agir: false, dirFinale: null };
    const interactif = TYPES[c.type].eau || !!pnjEn(p, cx, cy) || objetsEn(esp, "panneau", cx, cy).length > 0;
    let mieux = null;
    for (let d = 0; d < 4; d = d + 1) {
      const dirs = exp.trajetVers(cx - DX[d], cy - DY[d]);
      if (dirs && (!mieux || dirs.length < mieux.dirs.length)) mieux = { dirs, agir: interactif, dirFinale: d };
    }
    return mieux;
  }

