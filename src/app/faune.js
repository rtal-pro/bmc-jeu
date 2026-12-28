  // src/app/faune.js
  // La faune qui bouge (lot 8, D33) : libellules au-dessus du bord de l'eau, papillons sur les fleurs, canards qui
  // nagent sur l'eau libre, un poisson qui saute de temps en temps. Rien de neuf au moteur : des images posées près du
  // champ (leurs pièces : art/pieces/marsh_fauna.py) et des rides (la particule « onde »). Seul un biome qui porte le
  // drapeau « faune » (src/biomes/*.js) en a ; ce module ne nomme aucun biome.
  // Le marais est découpé en blocs de BLOCK cases : chaque bloc tire sa faune de son numéro et du temps (hacher), sans
  // état ; ses cases d'eau, de bord et de fleurs sont relevées une fois, à sa première vue. Une bête reste donc à sa
  // place quand le héros marche. Noms selon D7 (en anglais) ; l'interface avec ambiance.js : createFauna, step, image.
  // Le lot 10 (D37) : le marais réagit au héros. Le canard qu'il approche s'envole et ne revient qu'une demi-minute
  // plus tard ; la grenouille du bord ou du nénuphar plonge (« ploc ») ; libellules et papillons s'écartent de lui.
  // Seules les bêtes dérangées gardent une date (scared), le temps de leur fuite et de leur absence. La nuit, les
  // lucioles clignotent au-dessus du bord de l'eau (la couche des lueurs). Images : art/pieces/marsh_fauna_frights.py.
  // D39 : l'épuisette. nearest dit quelle bête est à portée du filet ; prise (take), elle disparaît le temps de son
  // passage. Les bêtes réagissent à l'allure du héros, lue dans son déplacement : elles fuient de plus loin s'il court, se
  // calment quand il ne bouge plus, et le laissent venir tout près à pas de loup ; un coup de filet dans le vide les alarme
  // toutes. Le canard, en pleine eau, reste hors d'atteinte. Près des berges, l'ombre d'un poisson se devine : on peut
  // l'approcher et le prendre au filet, ou lancer sa ligne à côté.
  function createFauna(semer) {
    const BLOCK = 8;
    // Les décors sur lesquels on voit des fleurs, ou qui laissent l'eau libre dessous.
    const FLOWERY = new Set(["marsh_loosestrife", "marsh_meadowsweet", "marsh_hemp_agrimony", "marsh_iris", "marsh_carrots",
      "marsh_cauliflowers", "marsh_leeks", "marsh_lettuces", "marsh_pumpkins", "marsh_beans", "marsh_flowering_rush",
      "marsh_yellow_loosestrife", "marsh_water_mint", "marsh_water_violet"]);
    const FLOATING = new Set(["marsh_white_lily", "marsh_yellow_lily", "marsh_frogbit"]);
    const LILIES = new Set(["marsh_white_lily", "marsh_yellow_lily"]);
    const BUTTERFLIES = ["white", "yellow", "peacock"];
    let blocks = new Map(), scared = new Map(), taken = new Map(), spaceSeen = null, quiet = 1, lastX = 0, lastY = 0;
    const wet = (space, x, y) => {
      const cell = caseEn(space, x, y);
      return !!cell && !!liquide(cell) && (!cell.decor || FLOATING.has(cell.decor));
    };
    // Les cases d'un bloc : le bord de l'eau (libellules), l'eau libre (canards, poisson), les fleurs (papillons).
    function survey(space, blockX, blockY) {
      const key = blockY * 1000 + blockX;
      if (blocks.has(key)) return blocks.get(key);
      const found = { edges: [], open: [], flowers: [], lilies: [], banks: [] };
      for (let y = blockY * BLOCK; y < (blockY + 1) * BLOCK; y++) for (let x = blockX * BLOCK; x < (blockX + 1) * BLOCK; x++) {
        const cell = caseEn(space, x, y);
        if (!cell || !biomeDe(cell).faune) continue;
        if (wet(space, x, y)) {
          let water = 0;
          for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) water += wet(space, x + dx, y + dy);
          (water === 9 ? found.open : found.edges).push([x, y]);
          if (LILIES.has(cell.decor)) found.lilies.push([x, y]);
        } else if (FLOWERY.has(cell.decor) || cell.sol === "marsh_meadow_flowers") found.flowers.push([x, y]);
        else if (!cell.decor) {
          // Un bord de berge nu, l'eau à côté : une grenouille peut s'y tenir, tournée vers l'eau.
          const side = [[1, 0], [-1, 0], [0, 1], [0, -1]].find(([dx, dy]) => wet(space, x + dx, y + dy));
          if (side) found.banks.push([x, y, side[0], side[1]]);
        }
      }
      blocks.set(key, found);
      return found;
    }
    const pick = (list, blockX, blockY, salt) => list[Math.floor(hacher(blockX, blockY, salt) * list.length)];
    // Chaque bloc en vue (à une case près), et ce qu'il a.
    function* blocksInView(space, view) {
      if (spaceSeen !== space) { blocks = new Map(); scared = new Map(); taken = new Map(); spaceSeen = space; }
      for (let blockY = Math.floor((view.camY - 1) / BLOCK); blockY <= Math.floor((view.camY + view.h + 1) / BLOCK); blockY++) {
        for (let blockX = Math.floor((view.camX - 1) / BLOCK); blockX <= Math.floor((view.camX + view.l + 1) / BLOCK); blockX++) {
          if (blockX >= 0 && blockY >= 0) yield [blockX, blockY, survey(space, blockX, blockY)];
        }
      }
    }
    // Un canard (un bloc sur trois qui a de l'eau libre) va et vient sur trois cases, lentement, toute la journée.
    const DUCK_SWIM = 3, DUCK_FRAMES = 1800;
    function duckOf(space, blockX, blockY, found, frames) {
      if (!found.open.length || hacher(blockX, blockY, 61) > 0.34) return null;
      const [startX, startY] = pick(found.open, blockX, blockY, 62);
      const heading = [1, -1].find((side) => wet(space, startX + side * DUCK_SWIM, startY) && wet(space, startX + side * 2, startY));
      const phase = ((frames + Math.floor(hacher(blockX, blockY, 63) * DUCK_FRAMES)) % DUCK_FRAMES) / DUCK_FRAMES;
      const along = heading ? (phase < 0.5 ? phase * 2 : 2 - phase * 2) * DUCK_SWIM * heading : 0;
      const east = heading ? (phase < 0.5) === (heading > 0) : true;
      return { x: startX + 0.5 + along, y: startY + 0.6 + Math.sin(frames / 40 + blockX) * 0.04, east, kind: hacher(blockX, blockY, 64) < 0.5 ? "drake" : "hen" };
    }
    // Un poisson saute (un bloc d'eau libre sur deux), toutes les FISH_EVERY images : 4 images de 6 images du jeu.
    const FISH_EVERY = 420, FISH_STEP = 6;
    function fishOf(blockX, blockY, found, frames) {
      if (!found.open.length || hacher(blockX, blockY, 71) > 0.5 || taken.get(`p${blockY * 1000 + blockX}`) > frames) return null;
      const shifted = frames + Math.floor(hacher(blockX, blockY, 72) * FISH_EVERY), local = shifted % FISH_EVERY;
      if (local >= 4 * FISH_STEP) return null;
      const [x, y] = pick(found.open, blockX, Math.floor(shifted / FISH_EVERY), 73 + blockY);
      return { x: x + 0.5, y: y + 0.6, local };
    }
    // Le héros dérange (lot 10) : à moins de DUCK_FEAR cases d'un canard, celui-ci s'envole, loin de lui, et ne revient
    // nager qu'au bout de DUCK_AWAY images, quand le héros s'est éloigné ; la grenouille plonge vers l'eau. 3,2 cases :
    // le canard qui nage au milieu d'un canal de quatre cases reste à portée du héros sur la berge (2,3 ne l'était pas).
    const DUCK_FEAR = 3.2, DUCK_FLIGHT = 150, DUCK_AWAY = 2400, RETURN = 90;
    const FROG_FEAR = 2, FROG_LEAP = 16, FROG_AWAY = 1800, FROG_PASS = 7200;
    const near = (thing, x, y, reach) => Math.hypot(thing.x - x, thing.y - y) < reach;
    function away(thing, x, y) {
      const dx = thing.x - x, dy = thing.y - y, length = Math.hypot(dx, dy) || 1;
      return { dirX: dx / length, dirY: dy / length };
    }
    function splash(x, y, frames, drops) {
      semer({ nom: "onde", x, y, duree: 60, ech0: 0.2, ech1: 1, a: 0.6, couche: "sol" });
      semer({ nom: "onde", x, y, retard: 10, duree: 60, ech0: 0.15, ech1: 0.7, a: 0.45, couche: "sol" });
      for (let i = 0; i < drops; i++) {
        semer({ nom: "goutte", x, y: y - 0.1, vx: (hacher(i, frames, 161) - 0.5) * 0.06, vy: -0.035 - hacher(i, frames, 162) * 0.04,
          grav: 5e-3, duree: 26, a: 0.9, teinte: [0.85, 0.95, 1], tri: y + 0.02 });
      }
    }
    // Une grenouille (un bloc sur deux et demi qui a des nénuphars ou une berge nue) : sur un nénuphar ou au bord,
    // tournée vers l'eau, où elle plongera ; elle change de place toutes les deux minutes.
    function frogOf(blockX, blockY, found, frames) {
      const pass = Math.floor((frames + hacher(blockX, blockY, 140) * FROG_PASS) / FROG_PASS);
      if (hacher(blockX * 3 + pass, blockY, 141) > 0.4) return null;
      if (found.lilies.length && hacher(blockX, blockY + pass, 142) < 0.6) {
        const [x, y] = pick(found.lilies, blockX + pass * 7, blockY, 143), east = hacher(x, y + pass, 144) < 0.5;
        return { x: x + 0.5, y: y + 0.52, tri: y + 0.99, east, toX: x + 0.5 + (east ? 0.8 : -0.8), toY: y + 0.7, seed: x * 7 + y };
      }
      if (!found.banks.length) return null;
      const [x, y, dx, dy] = pick(found.banks, blockX + pass * 11, blockY, 145);
      const east = dx > 0 || (dx === 0 && hacher(x, y, 146) < 0.5);
      return { x: x + 0.5 + dx * 0.3, y: y + 0.6 + dy * 0.3, tri: y + 0.6 + dy * 0.3, east, toX: x + 0.5 + dx * 1.1, toY: y + 0.6 + dy * 1.0, seed: x * 7 + y };
    }
    // La distance de fuite selon l'allure : il court, il marche, il est immobile, il va à pas de loup (en cases par image).
    const GAITS = [[0.004, 0.42], [0.045, 0.38], [0.085, 1], [Infinity, 1.3]], ALARM = 1.9;
    function listen(heroX, heroY) {
      const speed = Math.hypot(heroX - lastX, heroY - lastY), fear = GAITS.find(([most]) => speed < most)[1];
      [lastX, lastY] = [heroX, heroY];
      quiet += (fear - quiet) * (fear > quiet ? 0.12 : 0.045);       // vite effrayées, plus longues à se calmer
    }
    // L'ombre d'un poisson sous la surface, le long d'une berge nue (un bloc sur deux) : elle va et vient dans sa case ; approchée trop
    // vite, elle file au large et ne revient qu'au bout de SHOAL_AWAY images.
    const SHOAL_FEAR = 1.75, SHOAL_DART = 26, SHOAL_AWAY = 900, SHOAL_PASS = 5400;
    function shoalOf(blockX, blockY, found, frames) {
      const pass = Math.floor(frames / SHOAL_PASS + hacher(blockX, blockY, 180));
      if (!found.banks.length || hacher(blockX * 5 + pass, blockY, 181) > 0.55) return null;
      const [bankX, bankY, dx, dy] = pick(found.banks, blockX + pass * 3, blockY, 182), x = bankX + dx, y = bankY + dy, phase = hacher(x, y, 183) * 6.283, swim = frames * 0.013 + phase;
      return { x: x + 0.5 + Math.sin(swim) * 0.26, y: y + 0.55 + Math.sin(swim * 0.7) * 0.12, west: Math.cos(swim) < 0,
        id: ["bleak", "bleak", "bleak", "roach", "rudd"][Math.floor(hacher(x, y + pass, 184) * 5)] };
    }
    // Les rides : sous le canard qui nage, là où le poisson sort et retombe ; l'eau gicle à l'envol d'un canard et fait
    // « ploc » au plongeon d'une grenouille.
    function step(space, frames, view, heroX, heroY) {
      listen(heroX, heroY);
      if (space.interieur) return;
      for (const [blockX, blockY, found] of blocksInView(space, view)) {
        const key = blockY * 1000 + blockX, duck = duckOf(space, blockX, blockY, found, frames), flight = scared.get(`d${key}`);
        if (flight) {
          const time = frames - flight.start;
          if (time >= DUCK_AWAY && near(duck ?? flight, heroX, heroY, DUCK_FEAR + 1.5)) flight.start = frames - DUCK_FLIGHT;
          else if (time >= DUCK_AWAY + RETURN) scared.delete(`d${key}`);
        } else if (duck && near(duck, heroX, heroY, DUCK_FEAR * quiet)) {
          scared.set(`d${key}`, { start: frames, x: duck.x, y: duck.y, kind: duck.kind, east: duck.east, ...away(duck, heroX, heroY) });
          splash(duck.x, duck.y, frames, 7);
        } else if (duck && frames % 36 === 0) {
          semer({ nom: "onde", x: duck.x + (duck.east ? -0.25 : 0.25), y: duck.y, duree: 70, ech0: 0.15, ech1: 0.6, a: 0.35, couche: "sol" });
        }
        const frog = frogOf(blockX, blockY, found, frames), jump = scared.get(`f${key}`);
        if (jump) {
          const time = frames - jump.start;
          if (time === FROG_LEAP) splash(jump.toX, jump.toY, frames, 3);
          if (time >= FROG_AWAY && !(frog && near(frog, heroX, heroY, FROG_FEAR + 1))) scared.delete(`f${key}`);
        } else if (frog && near(frog, heroX, heroY, FROG_FEAR * quiet)) scared.set(`f${key}`, { start: frames, ...frog });
        const shoal = shoalOf(blockX, blockY, found, frames), dart = scared.get(`s${key}`);
        if (dart) {
          if (frames - dart.start > SHOAL_AWAY && !(shoal && near(shoal, heroX, heroY, SHOAL_FEAR + 1))) scared.delete(`s${key}`);
        } else if (shoal && near(shoal, heroX, heroY, SHOAL_FEAR * quiet)) {
          scared.set(`s${key}`, { start: frames, ...shoal, ...away(shoal, heroX, heroY) });
          semer({ nom: "onde", x: shoal.x, y: shoal.y, duree: 40, ech0: 0.15, ech1: 0.7, a: 0.5, couche: "sol" });
        }
        const fish = fishOf(blockX, blockY, found, frames);
        if (fish && (fish.local === 0 || fish.local === 2 * FISH_STEP + 3)) {
          semer({ nom: "onde", x: fish.x, y: fish.y, duree: 60, ech0: 0.12, ech1: 0.75, a: 0.5, couche: "sol" });
        }
      }
    }
    // Le canard qui nage, qui s'envole (il prend de la hauteur en s'éloignant du héros et s'efface au loin), ou qui
    // revient en fondu.
    function duckSprite(duck, flight, frames) {
      const time = flight ? frames - flight.start : Infinity;
      if (time < DUCK_FLIGHT) {
        const travel = 0.04 * time + 0.00035 * time * time, rising = 1 - (1 - time / DUCK_FLIGHT) ** 2;
        const east = Math.abs(flight.dirX) > 0.2 ? flight.dirX > 0 : flight.east, y = flight.y + flight.dirY * travel * 0.4;
        return { nom: `marsh_duck_flying_${flight.kind}_${(time >> 2) & 1}`, x: flight.x + flight.dirX * travel, y, haut: 3 * rising,
          miroir: !east, a: Math.min(1, (DUCK_FLIGHT - time) / 40), tri: y };
      }
      if (!duck || time < DUCK_AWAY) return null;
      return { nom: `marsh_duck_${duck.kind}_${Math.floor(frames / 24) % 2}`, x: duck.x, y: duck.y, miroir: !duck.east, reflet: true, tri: duck.y,
        a: Math.min(1, (time - DUCK_AWAY) / RETURN) };
    }
    // La grenouille assise (sa gorge se gonfle de temps en temps), en plein saut vers l'eau, ou qui revient en fondu.
    function frogSprite(frog, jump, frames) {
      const time = jump ? frames - jump.start : Infinity;
      if (time < FROG_LEAP) {
        const along = time / FROG_LEAP;
        return { nom: "marsh_frog_2", x: jump.x + (jump.toX - jump.x) * along, y: jump.y + (jump.toY - jump.y) * along,
          haut: Math.sin(Math.PI * along) * 0.55, miroir: !jump.east, tri: Math.max(jump.tri, jump.toY) };
      }
      if (!frog || time < FROG_AWAY) return null;
      const croak = (frames + frog.seed * 37) % 260 < 22;
      return { nom: `marsh_frog_${croak ? 1 : 0}`, x: frog.x, y: frog.y, miroir: !frog.east, tri: frog.tri,
        a: jump ? Math.min(1, (time - FROG_AWAY) / RETURN) : 1 };
    }
    // Les lucioles (un bloc sur deux et demi qui a un bord d'eau, de 21 h à 2 h) : quatre points qui errent au-dessus
    // du bord et s'allument par éclats.
    const FIREFLY_GLOW = [0.7, 1, 0.3], FIREFLY_CORE = [0.95, 1, 0.7];
    function fireflyAt(blockX, blockY, found, frames, i) {
      if (!found.edges.length || hacher(blockX, blockY, 151) > 0.6 || taken.get(`l${blockX},${blockY},${i}`) > frames) return null;
      const [anchorX, anchorY] = pick(found.edges, blockX + i * 5, blockY, 152), phase = hacher(blockX * 4 + i, blockY, 153) * 6.283, seconds = frames / 60;
      return { phase, x: anchorX + 0.5 + Math.sin(seconds * 0.31 + phase) * 1.3 + Math.sin(seconds * 0.83 + phase * 2) * 0.3,
        y: anchorY + 0.5 + Math.sin(seconds * 0.23 + phase * 1.3) * 0.9 };
    }
    function fireflies(blockX, blockY, found, frames, glows, strength) {
      const seconds = frames / 60;
      for (let i = 0; i < 4; i++) {
        const fly = fireflyAt(blockX, blockY, found, frames, i);
        if (!fly) continue;
        const { x, y, phase } = fly, haut = 0.55 + Math.sin(seconds * 0.6 + phase) * 0.25;
        const blink = strength * Math.max(0, Math.sin(seconds * 1.7 + phase * 3)) ** 3;
        if (blink < 0.02) continue;
        glows.push({ nom: "light_soft_dot", x, y, haut, ech: 0.34, a: 0.4 * blink, teinte: FIREFLY_GLOW });
        glows.push({ nom: "light_soft_dot", x, y, haut, ech: 0.09, a: blink, teinte: FIREFLY_CORE });
      }
    }
    function shoalSprite(shoal, dart, frames) {
      const time = dart ? frames - dart.start : Infinity, wag = Math.floor(frames / (dart ? 3 : 9)) % 4;
      if (time < SHOAL_DART) return { nom: `fxs_${wag === 3 ? 1 : wag}`, x: dart.x + dart.dirX * time * 0.07, y: dart.y + dart.dirY * time * 0.06, miroir: dart.dirX > 0,
        a: 0.85 * (1 - time / SHOAL_DART), tri: dart.y - 0.6 };
      return shoal && !dart ? { nom: `fxs_${wag === 3 ? 1 : wag}`, x: shoal.x, y: shoal.y, miroir: !shoal.west, a: 0.85, tri: shoal.y - 0.6 } : null;
    }
    // Une bête volante s'écarte du héros : à moins de 1,8 case, elle est repoussée d'autant.
    function dodge(sprite, heroX, heroY) {
      const dx = sprite.x - heroX, dy = sprite.y - heroY, distance = Math.hypot(dx, dy);
      const shy = 1.8 * quiet;
      if (distance >= shy || distance < 1e-3) return sprite;
      const push = (shy - distance) * 1.2 / distance;
      return { ...sprite, x: sprite.x + dx * push, y: sprite.y + dy * push, tri: sprite.y + dy * push };
    }
    const nightStrength = (ambience) => {
      const hour = ambience.heure ?? 12;
      return ambience.nuit < 0.6 ? 0 : hour >= 21 ? Math.min(1, (hour - 21) / 0.5) : hour < 2 ? Math.min(1, (2 - hour) / 0.5) : 0;
    };
    // La bête à portée du filet, la plus proche du point (x, y) : { id: l'objet, x, y, height, away,
    // take() : elle quitte le marais }, ou null.
    function nearest(space, ambience, frames, view, x, y, reach, heroX, heroY) {
      if (space.interieur) return null;
      let best = null, bestAway = reach;
      const offer = (id, thing, key, take) => {
        const away = thing ? Math.hypot(thing.x - x, thing.y - y) : Infinity;
        if (away < bestAway) [best, bestAway] = [{ id, x: thing.x, y: thing.y, height: thing.haut ?? 0, away, take }, away];
      };
      const gone = (key, until) => () => taken.set(key, until);
      const daylight = ambience.jour > 0.3, night = nightStrength(ambience) > 0.2;
      for (const [blockX, blockY, found] of blocksInView(space, view)) {
        const block = blockY * 1000 + blockX, frog = frogOf(blockX, blockY, found, frames);
        if (frog && !scared.has(`f${block}`)) offer("frog", frog, `f${block}`, () => scared.set(`f${block}`, { start: frames - FROG_LEAP - 1, ...frog }));
        const shoal = shoalOf(blockX, blockY, found, frames);
        if (shoal && !scared.has(`s${block}`)) offer(shoal.id, shoal, `s${block}`, () => scared.set(`s${block}`, { start: frames - SHOAL_DART, ...shoal, dirX: 0, dirY: 0 }));
        const fish = fishOf(blockX, blockY, found, frames);
        if (fish) offer("bleak", fish, `p${block}`, gone(`p${block}`, frames + FISH_EVERY));
        if (night) for (let i = 0; i < 4; i++) offer("firefly", fireflyAt(blockX, blockY, found, frames, i), `l${blockX},${blockY},${i}`, gone(`l${blockX},${blockY},${i}`, frames + FROG_AWAY));
        if (!daylight) continue;
        const dragonfly = dragonflyOf(blockX, blockY, found, frames), butterfly = butterflyOf(blockX, blockY, found, frames);
        if (dragonfly?.a > 0.5) offer("dragonfly", dodge(dragonfly, heroX, heroY), `g${block}`, gone(`g${block}`, frames + DRAGONFLY_FRAMES));
        if (butterfly?.a > 0.5) offer("butterfly", dodge(butterfly, heroX, heroY), `b${block}`, gone(`b${block}`, frames + BUTTERFLY_FRAMES));
      }
      return best;
    }
    // Les images : les canards, le poisson et les grenouilles jour et nuit ; les libellules et les papillons le jour ;
    // les lucioles la nuit.
    function image(space, ambience, frames, view, sprites, glows, heroX, heroY) {
      if (space.interieur) return;
      const daylight = ambience.jour > 0.3, night = nightStrength(ambience);
      for (const [blockX, blockY, found] of blocksInView(space, view)) {
        const key = blockY * 1000 + blockX;
        const duck = duckSprite(duckOf(space, blockX, blockY, found, frames), scared.get(`d${key}`), frames);
        if (duck) sprites.push(duck);
        const frog = frogSprite(frogOf(blockX, blockY, found, frames), scared.get(`f${key}`), frames);
        if (frog) sprites.push(frog);
        const shoal = shoalSprite(shoalOf(blockX, blockY, found, frames), scared.get(`s${key}`), frames);
        if (shoal) sprites.push(shoal);
        const fish = fishOf(blockX, blockY, found, frames);
        if (fish) sprites.push({ nom: `marsh_fish_jump_${Math.floor(fish.local / FISH_STEP)}`, x: fish.x, y: fish.y, reflet: true, tri: fish.y });
        if (night > 0) fireflies(blockX, blockY, found, frames, glows, night);
        if (!daylight) continue;
        const dragonfly = dragonflyOf(blockX, blockY, found, frames);
        if (dragonfly) sprites.push(dodge(dragonfly, heroX, heroY));
        const butterfly = butterflyOf(blockX, blockY, found, frames);
        if (butterfly) sprites.push(dodge(butterfly, heroX, heroY));
      }
    }
    // Une libellule (un bloc sur deux qui a un bord d'eau) : elle se tient au-dessus d'un point, puis file vers le
    // suivant, six fois par passage de DRAGONFLY_FRAMES images ; elle paraît et s'efface aux bouts du passage.
    const DRAGONFLY_FRAMES = 840, HOLD = DRAGONFLY_FRAMES / 6, DART = 12;
    function dragonflyOf(blockX, blockY, found, frames) {
      if (!found.edges.length || taken.get(`g${blockY * 1000 + blockX}`) > frames) return null;
      const shifted = frames + Math.floor(hacher(blockX, blockY, 81) * DRAGONFLY_FRAMES), pass = Math.floor(shifted / DRAGONFLY_FRAMES);
      if (hacher(blockX * 7 + pass, blockY, 82) > 0.55) return null;
      const local = shifted % DRAGONFLY_FRAMES, stop = Math.floor(local / HOLD), held = local % HOLD;
      const [anchorX, anchorY] = pick(found.edges, blockX + pass * 13, blockY, 83);
      const point = (index) => [anchorX + 0.5 + (hacher(pass, index, 84 + blockX) - 0.5) * 3, anchorY + 0.5 + (hacher(pass, index, 85 + blockY) - 0.5) * 2];
      const [fromX, fromY] = point(stop), [toX, toY] = point(stop + 1);
      const move = held < HOLD - DART ? 0 : (held - (HOLD - DART)) / DART, ease = move * move * (3 - 2 * move);
      const fade = Math.min(1, local / 24, (DRAGONFLY_FRAMES - local) / 24);
      const kind = hacher(blockX, blockY, 86) < 0.6 ? "blue" : "red";
      return { nom: `marsh_dragonfly_${kind}_${(frames >> 1) & 1}`, x: fromX + (toX - fromX) * ease + Math.sin(frames / 9) * 0.03,
        y: fromY + (toY - fromY) * ease, haut: 0.8 + Math.sin(frames / 13) * 0.06, a: fade, miroir: toX < fromX, tri: fromY + (toY - fromY) * ease };
    }
    // Un papillon (un bloc fleuri sur deux) volette autour d'une fleur, en boucles lentes.
    const BUTTERFLY_FRAMES = 600;
    function butterflyOf(blockX, blockY, found, frames) {
      if (!found.flowers.length || taken.get(`b${blockY * 1000 + blockX}`) > frames) return null;
      const shifted = frames + Math.floor(hacher(blockX, blockY, 91) * BUTTERFLY_FRAMES), pass = Math.floor(shifted / BUTTERFLY_FRAMES);
      if (hacher(blockX * 5 + pass, blockY, 92) > 0.5) return null;
      const local = shifted % BUTTERFLY_FRAMES, seconds = shifted / 60;
      const [anchorX, anchorY] = pick(found.flowers, blockX + pass * 17, blockY, 93);
      const x = anchorX + 0.5 + Math.cos(seconds * 0.9) * 1.1 + Math.sin(seconds * 2.3) * 0.25;
      const y = anchorY + 0.6 + Math.sin(seconds * 0.7) * 0.7;
      const kind = BUTTERFLIES[Math.floor(hacher(blockX, blockY + pass, 94) * BUTTERFLIES.length)];
      // Les ailes ouvertes 9 images sur 12 : fermées, à taille réelle, elles ne font qu'une tache.
      return { nom: `marsh_butterfly_${kind}_${frames % 12 < 9 ? 0 : 1}`, x, y, haut: 0.45 + Math.abs(Math.sin(seconds * 3.1)) * 0.3,
        a: Math.min(1, local / 30, (BUTTERFLY_FRAMES - local) / 30), miroir: Math.sin(seconds * 0.9) > 0, tri: y };
    }
    return { step, image, nearest, alarm: () => { quiet = ALARM; },
      shoalNear: (space, frames, view, x, y) => [...blocksInView(space, view)].some(([blockX, blockY, found]) => {
        const shoal = shoalOf(blockX, blockY, found, frames);
        return shoal && !scared.has(`s${blockY * 1000 + blockX}`) && near(shoal, x, y, 1.3);
      }) };
  }
