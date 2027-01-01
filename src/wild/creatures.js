  // src/wild/creatures.js
  // Les bestioles sauvages du marais (D42), là où Rodolphe les a zonées (MAP_DATA[<carte>].wild, maquettes/zonage-marais/
  // habitats.py). Seules vivent celles qui sont près de l'écran. À terre, elles se promènent ; les Verdure se cachent : le
  // fourré tremble, elles sortent toutes seules, puis y retournent ; dans l'eau, une tache sans visage et des ronds (D47). Les pas du joueur ne
  // déclenchent rien : l'horloge de chacune est la sienne. Engager vient toujours de lui (src/wild/meeting.js).
  // context : { game, profile, renderer, decors, sow, hour(), lives(eau) }.
  function createWildlife(context) {
    const { game, profile, renderer, decors, sow } = context, hero = game.heros, MAP = LEVEL.map, LAND = 0, HIDDEN = 1, WATER = 2, SLOTS = 8;
    const data = MAP_DATA[MAP]?.wild ?? { species: [], zones: [], places: [] };
    const space = game.espaces[game.espaceDe[MAP]], map = space?.cartes.find((placed) => placed.id === MAP);
    const actors = new Map();
    let clock = 0, guests = 0;
    // Le niveau d'une sauvage est celui de sa zone, tiré entre les deux bornes de levels/<zone>/creatures.json (D92). share : de 0 à 1.
    const [lowest, highest] = LEVEL.creatures.levels, levelAt = (share) => lowest + Math.floor(share * (highest - lowest + 1));
    const night = () => context.hour() >= WILD.dusk || context.hour() < WILD.dawn;
    const awake = (kind) => !(kind.night || LEVEL.creatures.nocturnal.includes(kind.code)) || night();
    const present = (index, kind) => {
      if (!context.lives(data.places[index][1] === WATER)) return false;      // pendant le prologue, le marais attend (D62)
      const until = profile.wild.gone[index];
      if (until > profile.clock) return false;
      return awake(kind) && hacher(index, Math.floor(profile.clock / WILD.period), 211) < WILD.presence[kind.rarity];
    };
    const walkable = (x, y) => {
      const cell = caseEn(space, x, y);
      return !!cell && !cell.bloque && !TYPES[cell.type].eau && cell.type !== "porte" && !cell.decor;
    };
    const within = (view, x, y, margin) => x > view.x0 - margin && x < view.x1 + margin && y > view.y0 - margin && y < view.y1 + margin + 1;

    function born(index, view) {
      const [species, mode, x, y, outX, outY] = data.places[index], kind = data.species[species];
      const actor = { index, species, kind, mode, home: { x: x + map.ox, y: y + map.oy }, exit: { x: outX + map.ox, y: outY + map.oy }, x: x + map.ox, y: y + map.oy,
        move: null, rest: 30 + Math.floor(Math.random() * 120), left: hacher(index, 5) < 0.5, age: Math.floor(hacher(index, 7) * 600), held: false, seen: mode !== HIDDEN, fade: 1 };
      actor.phase = Math.floor(hacher(index, 9) * WILD.hide.cycle);
      actor.level = levelAt(hacher(index, Math.floor(profile.clock / WILD.period), 223));      // le même si on s'éloigne et qu'on revient
      // Née sous les yeux du joueur (il vient d'arriver, ou la nuit tombe) : elle apparaît en douceur.
      if (within(view, actor.x, actor.y, 0)) actor.fade = 0;
      actors.set(index, actor);
    }

    // Un pas de promenade, sans quitter les environs de sa place.
    function stroll(actor) {
      if (actor.held || actor.path) return;
      if (--actor.rest > 0) return;
      const start = Math.floor(Math.random() * 4);
      for (let i = 0; i < 4; i++) {
        const dir = (start + i) % 4, x = actor.x + DX[dir], y = actor.y + DY[dir];
        if (!walkable(x, y) || Math.abs(x - actor.home.x) + Math.abs(y - actor.home.y) > WILD.roam) continue;
        if (game.heros.x === x && game.heros.y === y || [...actors.values()].some((other) => other !== actor && other.x === x && other.y === y)) continue;
        go(actor, x, y);
        break;
      }
      const [least, most] = WILD.rest;
      actor.rest = Math.random() < 0.55 ? 1 : least + Math.floor(Math.random() * (most - least));
    }
    function go(actor, x, y, frames = WILD.step, hop = 0) {
      if (x !== actor.x) actor.left = x < actor.x;
      actor.move = { x0: actor.x, y0: actor.y, t: 0, frames, hop };
      actor.x = x;
      actor.y = y;
    }

    // Une cachée : [caché][le fourré tremble][dehors][elle rentre], à son rythme à elle.
    function lurk(actor) {
      const { cycle, rustle, hop, out } = WILD.hide;
      if (actor.held) return;
      const time = (clock + actor.phase) % cycle, opens = cycle - out - rustle;
      if (time >= opens && time < opens + rustle && !actor.seen) {
        shake(actor.home, time - opens);
      } else if (time === opens + rustle && !actor.seen) {
        leaves(actor.home, 7);
        actor.seen = true;
        [actor.x, actor.y] = [actor.home.x, actor.home.y];
        go(actor, actor.exit.x, actor.exit.y, hop, 0.7);
      } else if (actor.seen && !actor.move && time < opens) {
        if (actor.x === actor.home.x && actor.y === actor.home.y) {
          actor.seen = false;
          leaves(actor.home, 4);
        } else go(actor, actor.home.x, actor.home.y, hop, 0.7);
      }
    }
    function shake(spot, time) {
      renderer.froisse.set(spot.y * 4096 + spot.x, 24);
      if (time % 14 === 0) decors.shake(space, spot.x, spot.y);
      if (time % 26 === 0) leaves(spot, 1);
    }
    function leaves(spot, count) {
      for (let i = 0; i < count; i++) sow({ nom: "shard_leaf", x: spot.x + 0.5 + (Math.random() - 0.5) * 0.6, y: spot.y + 0.4, vx: (Math.random() - 0.5) * 0.06, vy: -0.03 - Math.random() * 0.04, grav: 0.0035, duree: 34, a: 1.4, ech0: 0.9, ech1: 0.6, tri: spot.y + 1.3 });
    }
    function ripple(actor) {
      if ((clock + actor.phase) % 75 === 0) sow({ nom: "onde", x: actor.x + 0.5, y: actor.y + 0.6, duree: 60, ech0: 0.3, ech1: 1.5, a: 1, couche: "sol" });
    }
    function swim(actor) {
      ripple(actor);
      if (actor.held || actor.path || actor.hooked || --actor.rest > 0) return;
      const dir = Math.floor(Math.random() * 4), x = actor.x + DX[dir], y = actor.y + DY[dir], cell = caseEn(space, x, y);
      if (cell && TYPES[cell.type].eau && !cell.decor && !cell.bloque && Math.abs(x - actor.home.x) + Math.abs(y - actor.home.y) <= (actor.feeding ? 1 : WILD.roam)) go(actor, x, y, WILD.step * 2);
      actor.rest = 60 + Math.floor(Math.random() * 160);
    }

    function step(view) {
      clock++;
      if (espaceCourant(game) !== space) {
        actors.clear();
        return;
      }
      if (clock % 20 === 1) for (let index = 0; index < data.places.length; index++) {
        const [species, , x, y] = data.places[index], here = within(view, x + map.ox, y + map.oy, WILD.near);
        if (here && !actors.has(index) && present(index, data.species[species])) born(index, view);
      }
      for (const [index, actor] of actors) {
        actor.age++;
        const wanted = !actor.leaving && (actor.guest || awake(actor.kind));
        actor.fade = Math.max(0, Math.min(1, actor.fade + (wanted || actor.held ? 0.03 : -0.03)));
        const far = !within(view, actor.x, actor.y, WILD.near + 2);
        if (!actor.held && (far && !actor.path || !wanted && actor.fade === 0)) {
          actors.delete(index);
          continue;
        }
        if (actor.move) {
          if (++actor.move.t >= actor.move.frames) actor.move = null;
        } else if (actor.path?.length && !actor.held) {
          const [x, y] = actor.path.shift();
          go(actor, x, y, Math.round(WILD.step * 0.6));
          if (!actor.path.length) actor.path = null;
        }
        if (actor.guest) {
          if (actor.mode === WATER) ripple(actor);
        } else if (actor.mode === LAND) !actor.move && stroll(actor);
        else if (actor.mode === HIDDEN) lurk(actor);
        else !actor.move && swim(actor);
      }
    }

    // La tache d'une bestiole de l'eau : grosse comme elle et comme elle est rare, à peu près. Jamais sa forme.
    const bulks = new Map();
    function bulk(kind) {
      if (!bulks.has(kind)) {
        const canvas = document.createElement("canvas"), image = PIECE_IMAGES[`wild_${kind.code.slice(4)}`];
        canvas.width = canvas.height = WILD_FRAME;
        const pen = canvas.getContext("2d");
        if (image) pen.drawImage(image, 0, 0, image.height, image.height, 0, 0, WILD_FRAME, WILD_FRAME);
        const solid = pen.getImageData(0, 0, WILD_FRAME, WILD_FRAME).data.filter((value, i) => i % 4 === 3 && value > 100).length;
        bulks.set(kind, Math.max(0, Math.min(1, (solid - 230) / 300)));
      }
      return bulks.get(kind);
    }
    function blob(kind, age, phase = 0) {
      const size = 0.32 + 0.16 * FISHING.tiers.indexOf(fishingRank(kind)) + 0.12 * bulk(kind) + 0.08 * (hacher(phase, 31) - 0.5);
      return { nom: `water_blob${[0, 1, 2, 1][Math.floor(age / 14) % 4]}`, ech: size * (1 + Math.sin(age / 19) * 0.04), a: 0.85, teinte: [0.02, 0.09, 0.13] };
    }

    // Où elle est à l'image près.
    function spot(actor) {
      const move = actor.move, share = move ? move.t / move.frames : 1;
      return { x: (move ? move.x0 + (actor.x - move.x0) * share : actor.x) + 0.5, y: (move ? move.y0 + (actor.y - move.y0) * share : actor.y) + 0.86,
        haut: move?.hop ? Math.sin(Math.PI * share) * move.hop : 0 };
    }
    function frame(actor) {
      const { idle, times, walk } = actor.kind;
      if (actor.move && !actor.move.hop) return walk[Math.floor(actor.age / 5) % walk.length];
      let left = actor.age * 1000 / 60 % times.reduce((total, time) => total + time, 0), index = 0;
      while (index < times.length - 1 && left >= times[index]) left -= times[index++];
      return idle[index % idle.length];
    }
    function draw(view, sprites) {
      if (espaceCourant(game) !== space) return;
      let slot = 0;
      for (const actor of [...actors.values()].filter((one) => one.seen && !one.netted && within(view, one.x, one.y, 1)).slice(0, SLOTS)) {
        if (actor.mode !== WATER && actor.fade === 1 && !profile.wild.seen.includes(actor.kind.code)) profile.wild.seen.push(actor.kind.code);      // aperçue (D46)
        const at = spot(actor), wet = actor.mode === WATER, name = wet ? "" : wildSlot(actor.kind.code, `${WILD_SLOT}${slot++}`);
        if (!wet) renderer.showStrip(name, `wild_${actor.kind.code.slice(4)}`, frame(actor));
        if (wet) {
          const shape = blob(actor.kind, actor.age, actor.phase);
          sprites.push({ ...shape, x: at.x, y: at.y - 0.24, a: shape.a * actor.fade, miroir: actor.left, tri: at.y - 0.9 });
        } else sprites.push({ nom: name, ...at, miroir: actor.left && !!actor.move && !actor.move.hop, a: actor.fade, ombre: true, reflet: true });
      }
    }

    // La plus proche que le joueur peut engager.
    function nearest(x, y, reach) {
      let best = null, bestAway = reach;
      for (const actor of actors.values()) {
        if (!actor.seen || actor.mode === WATER || actor.fade < 0.5 || espaceCourant(game) !== space) continue;
        const at = spot(actor), away = Math.hypot(at.x - x, at.y - 0.35 - y);
        if (away < bestAway) [best, bestAway] = [actor, away];
      }
      return best;
    }

    // Celles qu'un appât en (x, y) peut attirer : leur zone couvre l'endroit, leur type l'aime, et l'endroit leur va.
    function drawn(x, y, types, wet) {
      if (!profile.story.given) return [];
      const near = new Set(data.zones.filter(([, zoneX, zoneY, r]) => (x - map.ox - zoneX) ** 2 + (y - map.oy - zoneY) ** 2 <= r * r).map(([species]) => species));
      return [...near].filter((species) => types.includes(data.species[species].type) && awake(data.species[species])
        && data.places.some(([other, mode]) => other === species && (mode === WATER) === wet));
    }
    // Le chemin d'une case à l'autre, tiré de proche en proche depuis l'appât ; elle part de la plus éloignée du héros.
    function pathTo(x, y, isWet, most = WILD.bait.walk) {
      const from = new Map([[`${x},${y}`, null]]), queue = [[x, y, 0]];
      let start = null, best = -1;
      const open = (nextX, nextY) => {
        const cell = caseEn(space, nextX, nextY);
        return isWet ? !!cell && TYPES[cell.type].eau && !cell.bloque && !cell.decor : walkable(nextX, nextY);
      };
      while (queue.length) {
        const [hereX, hereY, far] = queue.shift(), score = far * 2 + Math.hypot(hereX - hero.x, hereY - hero.y) + Math.random();
        if (far && score > best) [best, start] = [score, [hereX, hereY]];
        if (far >= most) continue;
        for (let dir = 0; dir < 4; dir++) {
          const nextX = hereX + DX[dir], nextY = hereY + DY[dir], key = `${nextX},${nextY}`;
          if (from.has(key) || !open(nextX, nextY)) continue;
          from.set(key, [hereX, hereY]);
          queue.push([nextX, nextY, far + 1]);
        }
      }
      const path = [];
      for (let here = start; here; here = from.get(`${here[0]},${here[1]}`)) path.push(here);
      if (path.length > 2) path.pop();                 // elle s'arrête juste devant, l'appât reste visible
      return path;
    }
    // Une invitée : elle arrive par `path` (cases à suivre), et repart quand on la congédie.
    function invite(species, path, wet) {
      const [x, y] = path.shift(), index = `guest${guests++}`, actor = { index, species, kind: data.species[species], mode: wet ? WATER : LAND, home: { x, y }, x, y,
        move: null, rest: 60, left: false, age: 0, phase: Math.floor(Math.random() * 1500), held: false, seen: true, fade: 0, guest: true, level: levelAt(Math.random()), path: path.length ? path : null };
      actors.set(index, actor);
      return actor;
    }
    // La pêche (D43) : ce qui vit dans cette eau d'après les zones ; l'ombre la plus proche du bouchon, qui s'en approche ; et
    // la prise, posée sur la berge près du héros, en pleine Forme (D56).
    const fishable = (x, y, bait) => espaceCourant(game) !== space ? [] : data.zones.filter(([, zoneX, zoneY, r]) => (x - map.ox - zoneX) ** 2 + (y - map.oy - zoneY) ** 2 <= r * r)
      .map(([species]) => species).filter((species, index, all) => all.indexOf(species) === index && data.places.some(([other, mode]) => other === species && mode === WATER)).map((species) => data.species[species])
      .concat(data.species.filter((kind) => kind.bait === bait)).filter(awake);     // et celles qui ne vont qu'à un appât, partout dans l'eau (D50)
    // Celles qui tournent autour de l'appât ne le quittent que pour un bouchon tombé tout près (D54).
    function shadowNear(x, y) {
      const away = (actor) => Math.hypot(actor.x + 0.5 - x, actor.y + 0.5 - y);
      return [...actors.values()].filter((actor) => actor.mode === WATER && !actor.leaving && !actor.hooked && actor.fade > 0.3 && away(actor) <= (actor.feeding ? WILD.bait.water.near : WILD.shadow)).sort((one, other) => away(one) - away(other))[0] ?? null;
    }
    function lure(actor, x, y) {
      const path = [];
      let [hereX, hereY] = [actor.x, actor.y];
      while (hereX !== x || hereY !== y) {
        const wide = Math.abs(x - hereX) >= Math.abs(y - hereY);
        if (wide) hereX += Math.sign(x - hereX);
        else hereY += Math.sign(y - hereY);
        if (!TYPES[caseEn(space, hereX, hereY)?.type]?.eau) break;
        path.push([hereX, hereY]);
      }
      if (path.length) actor.path = path;
    }
    function land(kind, from) {
      const sides = hero.dir < 2 ? [3, 2] : [0, 1], dir = [...sides, OPPOSE[hero.dir], hero.dir].find((one) => walkable(hero.x + DX[one], hero.y + DY[one])) ?? hero.dir;
      const wide = wildSlot(kind.code, "") === WILD_LARGE ? [[-2, 0], [2, 0]].filter(([x, y]) => walkable(hero.x + x, hero.y + y)).map(([x, y]) => [hero.x + x, hero.y + y]) : [];   // une grande prise se pose à côté de lui, pas derrière
      const actor = invite(data.species.indexOf(kind), [...wide, [hero.x + DX[dir], hero.y + DY[dir]]].slice(0, 1), false);
      Object.assign(actor, { fade: 1, fished: true, left: dir === 3 });
      if (from) {
        actor.level = from.level;
        if (!from.guest) {
          actor.origin = from.index;
          profile.wild.gone[from.index] = profile.clock + 1200;    // on ne la voit plus nager tout de suite
        }
        actors.delete(from.index);
      }
      return actor;
    }
    const CATCH_SLOT = `${WILD_SLOT}8`;
    function showCatch(kind, age) {
      const slot = wildSlot(kind.code, CATCH_SLOT);
      renderer.showStrip(slot, `wild_${kind.code.slice(4)}`, frame({ kind, age }));
      return slot;
    }
    function dismiss(actor) {
      if (actor.guest) actor.leaving = true;
      actor.held = false;
    }
    // Elle s'enfuit, et ne revient pas tout de suite.
    function flee(actor) {
      dismiss(actor);
      actor.leaving = true;
      if (!actor.guest) profile.wild.gone[actor.index] = profile.clock + 1200;
    }
    function adopted(actor) {
      const place = actor.guest ? actor.origin : actor.index;
      if (place !== void 0) profile.wild.gone[place] = profile.clock + WILD.back;
      actors.delete(actor.index);
    }
    return { blob, pathTo, fishable, shadowNear, lure, land, showCatch, step, draw, nearest, drawn, invite, dismiss, flee, adopted, spot, walkable, space, data, all: () => [...actors.values()] };
  }
