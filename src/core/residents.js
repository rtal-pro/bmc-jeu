  // src/core/residents.js
  // Les habitants (lot 9, D35). Chacun suit son emploi du temps (levels/<zone>/residents.json) : à chaque heure du jeu,
  // un poste, qu'il rejoint hors de la vue du joueur ; à son poste, quelques pas, puis il regarde autour de lui. Les
  // habitants sont des pnj de la partie (le blocage, la parole et le dessin de ceux de la Côte les servent tels quels)
  // qui portent une routine. Leur hasard est un hachage de leur nom et de l'image, jamais p.alea : les tirages des
  // règles ne changent pas, le rejeu de la Côte garde son empreinte (D17).
  //
  // Un emploi du temps est une liste triée de { from: heure, post, lines } lue en boucle sur la journée : avant la
  // première heure, c'est la dernière entrée qui vaut. post null : l'habitant n'est pas dans le monde (chez lui, on ne
  // le voit jamais). Un poste se nomme :
  //   { map: "<intérieur>", x, y }       une case d'un intérieur ;
  //   { door: "<maison>", dx, dy }        à côté de la porte de cette maison, dehors (dy 1 : sur la rue) ;
  //   { landmark: "<repère>", dx, dy }    près d'un repère de la carte : porte-ouest, porte-potagers, porte-marais,
  //                                       porte-eau, place, cabane-garde, potager-0 … potager-5, ponton-est, ponton-nord, ponton-sud (art/maps/landmarks.py).
  // lines nomme la liste de répliques de l'entrée (deux à quatre, en ch'ti qui se lit sans dictionnaire) ; une quête
  // pourra plus tard les remplacer, d'où l'identifiant stable de chacun. light : une lumière le suit la nuit.
  // role : ce que le moteur attend de lui (« grocer » ouvre l'étal, « keeper » tient le refuge) ; challenge : son défi (D112) ; face : son portrait, s'il ne porte pas son nom (D66, D75).
  var RESIDENT_STEP_FRAMES = 24;           // une case au pas : 0,4 s (le héros marche une case en 16 images)
  var RESIDENT_WAIT_FRAMES = [240, 600];   // l'attente entre deux promenades : de 4 à 10 s
  var RESIDENT_REACH_OUTSIDE = 3;          // à combien de cases de son poste il flâne, dehors
  var RESIDENT_REACH_INSIDE = 1;           // dans un intérieur, où les meubles du lot 6 laissent peu de place
  var RESIDENT_VIEW_MARGIN = 3;            // une case à moins de 3 cases du bord de l'écran se voit encore
  var RESIDENT_CUT_REACH = 3;              // la fenêtre (7 × 7 cases) où une case occupée ne doit rien couper
  var RESIDENT_PASSAGE_TYPES = ["porte", "escalier", "pont", "ponton"];
  var residentGrounds = /* @__PURE__ */ new WeakMap();   // espace → ce qu'un habitant y foule (residentGround)

  // Un nombre de [0, 1) tiré du nom d'un habitant, d'une image et d'un sel.
  function residentRandom(id, frame, salt) {
    let seed = 7;
    for (const character of String(id)) seed = Math.imul(seed, 31) + character.charCodeAt(0) >>> 0;
    return hacher(seed, frame, salt);
  }

  // L'entrée de l'emploi du temps à une heure : la dernière commencée ; avant la première, la dernière de la veille.
  function scheduleEntry(schedule, hour) {
    let found = schedule[schedule.length - 1];
    for (const entry of schedule) if (entry.from <= hour) found = entry;
    return found;
  }

  // Les habitants des biomes d'une liste de cartes, chacun avec son biome.
  function residentsOf(sources) {
    const biomes = [...new Set(sources.map((source) => source.biome))];
    return biomes.flatMap((biome) => (BIOMES[biome]?.habitants ?? []).map((resident) => ({ biome, resident })));
  }

  // Où tombe un poste : { map, x, y } dans les coordonnées de sa carte, ou { missing } quand ce qu'il nomme manque.
  // { map, x, y } : une case d'une carte ; { door, dx, dy } : la porte du dehors qui mène à « <door>-bas » ;
  // { landmark, dx, dy } : un repère du dehors (art/maps/landmarks.py).
  function resolvePost(sources, post) {
    if (post.map) return sources.some((source) => source.id === post.map) ? { map: post.map, x: post.x, y: post.y } : { missing: `carte \xAB ${post.map} \xBB introuvable` };
    for (const source of sources) {
      if (source.interieur) continue;
      const anchor = source.objets.find((thing) => post.door ? thing.genre === "porte" && thing.vers?.carte === `${post.door}-bas` : thing.genre === "repere" && thing.id === post.landmark);
      if (anchor) return { map: source.id, x: anchor.x + (post.dx ?? 0), y: anchor.y + (post.dy ?? 0) };
    }
    return { missing: post.door ? `porte \xAB ${post.door} \xBB introuvable` : `rep\xE8re \xAB ${post.landmark} \xBB introuvable` };
  }

  // Ce qu'un habitant peut fouler dans un espace : les seuils (les cases où l'on arrive en passant une porte), les
  // rues des portes de la ville (leur passage et la rue où le héros passe caché, D26), les cases qu'une maison cache
  // (`behindBuildings`, art/maps/landmarks.py) ou le toit d'une tour de porte (`underTowers`, D36), et, case par
  // case, la raison de ne pas s'y tenir, gardée une fois calculée.
  function residentGround(sources, esp) {
    let ground = residentGrounds.get(esp);
    if (ground) return ground;
    const thresholds = /* @__PURE__ */ new Set(), streets = [], hidden = /* @__PURE__ */ new Map();
    for (const source of sources) {
      const own = esp.cartes.find((map) => map.id === source.id);
      const hide = (cells, why) => { for (const [x, y] of own ? cells ?? [] : []) hidden.set((y + own.oy) * esp.l + x + own.ox, why); };
      hide(source.behindBuildings, "caché derrière une maison");
      hide(source.underTowers, "caché sous le toit d'une tour");
      for (const thing of source.objets) {
        if (thing.genre !== "porte" || !thing.vers) continue;
        const placed = esp.cartes.find((map) => map.id === thing.vers.carte);
        if (placed) thresholds.add((thing.vers.y + placed.oy) * esp.l + thing.vers.x + placed.ox);
      }
    }
    for (const thing of esp.objets) {
      if (thing.genre !== "repere" || !thing.street) continue;
      const placed = esp.cartes.find((map) => map.id === thing.carte);
      streets.push({ ...thing.street, x: thing.street.x + placed.ox, y: thing.street.y + placed.oy });
    }
    ground = { esp, thresholds, streets, hidden, faults: /* @__PURE__ */ new Map() };
    residentGrounds.set(esp, ground);
    return ground;
  }

  // Pourquoi un habitant ne peut pas se tenir sur une case ("" : il le peut). La promenade et le contrôle des postes
  // (src/core/resident_posts.js) s'en servent : une seule règle.
  function standingFault(ground, x, y) {
    const esp = ground.esp;
    if (x < 0 || y < 0 || x >= esp.l || y >= esp.h) return "hors de la carte";
    const key = y * esp.l + x;
    let fault = ground.faults.get(key);
    if (fault === void 0) {
      fault = standingFaultOf(ground, x, y);
      ground.faults.set(key, fault);
    }
    return fault;
  }
  function standingFaultOf(ground, x, y) {
    const esp = ground.esp, cell = caseEn(esp, x, y);
    if (cell.bloque) return "case bloqu\xE9e";
    if (TYPES[cell.type].eau) return "dans l'eau";
    if (RESIDENT_PASSAGE_TYPES.includes(cell.type)) return `sur un passage (${TYPES[cell.type].nom})`;
    if (ground.thresholds.has(y * esp.l + x)) return "sur un seuil";
    const hiddenBy = ground.hidden.get(y * esp.l + x);
    if (hiddenBy) return hiddenBy;
    if (ground.streets.some((rect) => x >= rect.x && y >= rect.y && x < rect.x + rect.l && y < rect.y + rect.h)) return "dans la rue d'une porte de la ville";
    if (cutsAround(esp, x, y)) return "coupe le passage entre ses voisines";
    return "";
  }

  // Occupée, la case couperait-elle ses voisines praticables les unes des autres, dans une fenêtre de 7 × 7 cases ?
  // closed : les cases (y * l + x) que d'autres habitants tiennent, comptées fermées (null : la carte seule).
  function cutsAround(esp, x, y, closed = null) {
    const open = (cx, cy) => {
      if (Math.abs(cx - x) > RESIDENT_CUT_REACH || Math.abs(cy - y) > RESIDENT_CUT_REACH || cx === x && cy === y) return false;
      if (closed?.has(cy * esp.l + cx)) return false;
      const cell = caseEn(esp, cx, cy);
      return !!cell && !cell.bloque && !TYPES[cell.type].eau;
    };
    const neighbours = [0, 1, 2, 3].map((direction) => [x + DX[direction], y + DY[direction]]).filter(([cx, cy]) => open(cx, cy));
    if (neighbours.length < 2) return false;
    const seen = /* @__PURE__ */ new Set([`${neighbours[0][0]},${neighbours[0][1]}`]), stack = [neighbours[0]];
    while (stack.length) {
      const [cx, cy] = stack.pop();
      for (let direction = 0; direction < 4; direction++) {
        const nx = cx + DX[direction], ny = cy + DY[direction], key = `${nx},${ny}`;
        if (seen.has(key) || !open(nx, ny)) continue;
        seen.add(key);
        stack.push([nx, ny]);
      }
    }
    return !neighbours.every(([cx, cy]) => seen.has(`${cx},${cy}`));
  }

  // Les habitants entrent dans la partie, chacun déjà au poste de l'heure.
  function addResidents(game, sources, hour) {
    for (const esp of Object.values(game.espaces)) residentGround(sources, esp);
    for (const { resident } of residentsOf(sources)) {
      const posts = /* @__PURE__ */ new Map();
      for (const entry of resident.schedule) {
        const resolved = entry.post ? resolvePost(sources, entry.post) : null;
        posts.set(entry, resolved && !resolved.missing ? postInGame(game, resolved) : null);
      }
      const npc = {
        id: resident.id,
        genre: "pnj",
        espace: null,
        x: 0,
        y: 0,
        dir: SUD,
        etage: ETAGE_SOL,
        etagePrec: ETAGE_SOL,
        mouv: null,
        nom: resident.nom,
        tenue: resident.tenue,
        texte: null,
        regard: 0,
        pas: 0,
        routine: { resident, posts, entry: null, post: null, route: [], wait: 0, talking: false, light: !!resident.light }
      };
      game.pnjs.push(npc);
      takePost(game, npc, scheduleEntry(resident.schedule, hour));
    }
  }
  function postInGame(game, resolved) {
    const espaceId = game.espaceDe[resolved.map], placed = game.espaces[espaceId].cartes.find((map) => map.id === resolved.map);
    return { espace: espaceId, x: resolved.x + placed.ox, y: resolved.y + placed.oy };
  }

  // Un habitant prend le poste d'une entrée de son emploi du temps (null : chez lui, hors du monde).
  function takePost(game, npc, entry) {
    const routine = npc.routine, post = routine.posts.get(entry);
    takeLines(npc, entry);
    routine.post = post;
    routine.route = [];
    routine.wait = game.trame + waitFrames(npc, game.trame);
    npc.mouv = null;
    if (!post) {
      npc.espace = null;
      return;
    }
    const level = caseEn(game.espaces[post.espace], post.x, post.y)?.etage ?? ETAGE_SOL;
    Object.assign(npc, { espace: post.espace, x: post.x, y: post.y, dir: SUD, etage: level, etagePrec: level, regard: game.trame + 150 });
  }
  // Les répliques d'une entrée, sans changer de place : un habitant que l'on voit, au même poste d'un moment à l'autre
  // (un garde à 22 h), dit tout de suite celles du nouveau moment.
  function takeLines(npc, entry) {
    const lines = entry.lines ? npc.routine.resident.lines[entry.lines] : null;
    npc.routine.entry = entry;
    npc.texte = lines?.length ? lines : null;
  }
  var samePost = (one, other) => one === other || !!one && !!other && one.espace === other.espace && one.x === other.x && one.y === other.y;
  var waitFrames = (npc, frame) => RESIDENT_WAIT_FRAMES[0] + Math.floor(residentRandom(npc.id, frame, 1) * (RESIDENT_WAIT_FRAMES[1] - RESIDENT_WAIT_FRAMES[0] + 1));

  // Une fois par image, après avancer : les habitants changent de poste hors de vue, flânent, regardent autour
  // d'eux. view : ce que montre l'écran, { espace, x0, y0, x1, y1 } en cases (null : rien).
  function updateResidents(game, hour, view) {
    for (const npc of game.pnjs) {
      const routine = npc.routine;
      if (!routine) continue;
      if (npc.mouv) {
        stepOn(game, npc);
        continue;
      }
      if (routine.talking) {
        if (game.dialogue) continue;
        routine.talking = false;
        routine.route = [];
        routine.wait = game.trame + waitFrames(npc, game.trame);
      }
      const entry = scheduleEntry(routine.resident.schedule, hour);
      if (entry !== routine.entry && samePost(routine.post, routine.posts.get(entry))) takeLines(npc, entry);
      else if (entry !== routine.entry && canSwitch(game, npc, entry, view)) {
        takePost(game, npc, entry);
        continue;
      }
      if (npc.espace === null) continue;
      if (routine.resident.fixed || game.trame < routine.wait || awaitedByHero(game, npc)) {      // fixed : il ne quitte pas sa place (D120)
        lookAround(game, npc);
        continue;
      }
      if (!routine.route.length) routine.route = wanderRoute(game, npc);
      if (routine.route.length) startStep(game, npc);
      else routine.wait = game.trame + waitFrames(npc, game.trame);
    }
  }

  // Il ne quitte son poste ni n'arrive au nouveau sous les yeux du joueur, et n'arrive que sur une case libre.
  function canSwitch(game, npc, entry, view) {
    const post = npc.routine.posts.get(entry);
    if (npc.espace !== null && inView(view, npc.espace, npc.x, npc.y)) return false;
    if (post && inView(view, post.espace, post.x, post.y)) return false;
    return !post || !occupied(game, npc, post.espace, post.x, post.y) && !cutsAround(game.espaces[post.espace], post.x, post.y, residentCells(game, npc, post.espace));
  }
  var inView = (view, espace, x, y) => !!view && view.espace === espace && x >= view.x0 - RESIDENT_VIEW_MARGIN && x <= view.x1 + RESIDENT_VIEW_MARGIN && y >= view.y0 - RESIDENT_VIEW_MARGIN && y <= view.y1 + RESIDENT_VIEW_MARGIN;

  // Une case est prise par un autre pnj (sur elle ou en route vers elle), par le héros, la case où il va, ou une case
  // du trajet qu'il suit (un toucher sur l'iPad) : un habitant ne coupe pas ce trajet.
  function occupied(game, npc, espace, x, y) {
    for (const other of game.pnjs) {
      if (other === npc || other.espace !== espace) continue;
      if (other.x === x && other.y === y) return true;
      const move = other.mouv;
      if (move && move.cases && moveEnd(move)[0] === x && moveEnd(move)[1] === y) return true;
    }
    if (game.espace !== espace) return false;
    return heroCells(game).some(([hx, hy]) => hx === x && hy === y);
  }
  // Les cases que tiennent les autres habitants d'un espace (celle où ils sont, celle où ils vont), en y * l + x.
  function residentCells(game, npc, espace) {
    const width = game.espaces[espace].l, cells = /* @__PURE__ */ new Set();
    for (const other of game.pnjs) {
      if (other === npc || other.espace !== espace || !other.routine) continue;
      cells.add(other.y * width + other.x);
      const move = other.mouv;
      if (move && move.cases) cells.add(moveEnd(move)[1] * width + moveEnd(move)[0]);
    }
    return cells;
  }
  // Le héros, la case où il va, et chaque case du trajet qu'il suit, dans l'ordre : la dernière est celle où il s'arrête.
  function heroCells(game) {
    const hero = game.heros, move = hero.mouv, cells = [[hero.x, hero.y]];
    let [x, y] = move && move.cases ? moveEnd(move) : [hero.x, hero.y];
    if (move && move.cases) cells.push([x, y]);
    for (const direction of game.trajet?.dirs ?? []) {
      x += DX[direction];
      y += DY[direction];
      cells.push([x, y]);
    }
    return cells;
  }
  var moveEnd = (move) => [move.x0 + DX[move.dir] * move.cases, move.y0 + DY[move.dir] * move.cases];
  // Le héros vient lui parler (un toucher sur lui) : il l'attend à sa place.
  function awaitedByHero(game, npc) {
    const route = game.trajet;
    if (!route?.agir || route.dirFinale === null || game.espace !== npc.espace) return false;
    const cells = heroCells(game), [x, y] = cells[cells.length - 1];
    return x + DX[route.dirFinale] === npc.x && y + DY[route.dirFinale] === npc.y;
  }

  // Entre deux promenades, il se tourne de temps en temps, comme ceux de la Côte (regarderAutour), sans p.alea.
  function lookAround(game, npc) {
    if (game.trame < npc.regard || npc.routine.talking) return;
    npc.dir = Math.floor(residentRandom(npc.id, game.trame, 2) * 4);
    npc.regard = game.trame + 150 + Math.floor(residentRandom(npc.id, game.trame, 4) * 211);
  }

  // Le chemin vers une case libre tirée à quelques cases de son poste, sans quitter cette distance ni son étage.
  function wanderRoute(game, npc) {
    const routine = npc.routine, post = routine.post, esp = game.espaces[npc.espace], ground = residentGrounds.get(esp);
    if (!post || !ground) return [];
    const reach = esp.interieur ? RESIDENT_REACH_INSIDE : RESIDENT_REACH_OUTSIDE;
    const start = npc.y * esp.l + npc.x, came = /* @__PURE__ */ new Map([[start, null]]), queue = [start], ends = [];
    for (let head = 0; head < queue.length; head++) {
      const cell = queue[head], x = cell % esp.l, y = (cell - x) / esp.l, level = caseEn(esp, x, y).etage;
      for (let direction = 0; direction < 4; direction++) {
        const nx = x + DX[direction], ny = y + DY[direction], next = ny * esp.l + nx;
        if (came.has(next) || Math.abs(nx - post.x) + Math.abs(ny - post.y) > reach) continue;
        if (standingFault(ground, nx, ny) || caseEn(esp, nx, ny).etage !== level || occupied(game, npc, npc.espace, nx, ny)) continue;
        came.set(next, [cell, direction]);
        queue.push(next);
        ends.push(next);
      }
    }
    // Une case où il couperait le passage avec les autres habitants ne se prend pas : à deux, ils ne font pas un mur.
    const others = residentCells(game, npc, npc.espace), free = ends.filter((cell) => !others.size || !cutsAround(esp, cell % esp.l, Math.floor(cell / esp.l), others));
    if (!free.length) return [];
    const directions = [];
    for (let cell = free[Math.floor(residentRandom(npc.id, game.trame, 3) * free.length)]; came.get(cell); cell = came.get(cell)[0]) directions.push(came.get(cell)[1]);
    return directions.reverse();
  }

  // Un pas d'une case, si la case est encore libre ; sinon il s'arrête là et attend.
  function startStep(game, npc) {
    const routine = npc.routine, direction = routine.route.shift();
    if (occupied(game, npc, npc.espace, npc.x + DX[direction], npc.y + DY[direction])) {
      routine.route = [];
      routine.wait = game.trame + waitFrames(npc, game.trame);
      return;
    }
    npc.dir = direction;
    npc.mouv = { genre: "marche", dir: direction, t: 0, duree: RESIDENT_STEP_FRAMES, cases: 1, x0: npc.x, y0: npc.y };
  }
  function stepOn(game, npc) {
    const move = npc.mouv, routine = npc.routine;
    if (++move.t < move.duree) return;
    npc.mouv = null;
    npc.x = move.x0 + DX[move.dir];
    npc.y = move.y0 + DY[move.dir];
    npc.pas++;
    if (routine.talking) faceHero(game, npc);
    if (routine.route.length && !routine.talking && !awaitedByHero(game, npc)) {
      startStep(game, npc);
      return;
    }
    routine.route = [];
    routine.wait = game.trame + waitFrames(npc, game.trame);
  }
  // Parlé en plein pas, il a fini son pas (regles.js, agirDevant) ; puis il se tourne vers le héros, s'il est à côté.
  function faceHero(game, npc) {
    const dx = game.heros.x - npc.x, dy = game.heros.y - npc.y, facing = [0, 1, 2, 3].find((direction) => DX[direction] === dx && DY[direction] === dy);
    if (facing !== void 0) npc.dir = facing;
  }
