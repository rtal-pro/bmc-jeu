  // src/app/actions.js
  // Les gestes de Quinquin (D39) : un seul bouton, l'outil choisi selon ce qu'il a devant lui, ou à la main. Un appui
  // court fait le geste simple, un appui long le geste fort. Tant qu'un geste dure, les règles de marche attendent
  // (src/core/regles.js n'en sait rien). Un geste est une suite d'images du personnage heros_act, chacune avec sa durée ;
  // un effet part à une image précise (le coup porte à l'impact, pas à l'appui).
  // Une proie sait elle-même ce qui se passe quand le filet la prend (prey.caught) : la libellule va au sac, une bestiole
  // ouvrira sa rencontre. Le geste est le même et n'en sait rien. preySources : ceux qui en proposent, chacun avec
  // nearest(x, y, reach, heroX, heroY) → { id, x, y, away, picture, label, caught({ surprised }) } ou null.
  // context : { game, profile, decors, loot, sow, fauna, preySources, say(texte), took(objet, nombre) }.
  function createActions(context) {
    const { game, profile, decors, loot, sow, fauna, preySources, stashes, took, meet } = context;
    const hero = game.heros;
    const LONG_PRESS = 24, PRESS_MEMORY = 14, SNEAK_FRAMES = 30, FLOURISH = [6, 5, 34, 20];
    const NET_AHEAD = 1.2, NET_REACH = 1.05, SWING_HOLD = 6, HIT_HOLD = 3;
    let act = null, press = 0, seed = 0, jolt = 0, held = null, freeze = 0;
    const shows = [];
    const random = () => hacher(++seed, profile.clock + 13, 191);
    const fx = createActionFx({ sow, random });
    const space = () => espaceCourant(game);
    const front = (ahead = 1, side = 0) => {
      const across = hero.dir < 2 ? [1, 0] : [0, 1];
      return [hero.x + DX[hero.dir] * ahead + across[0] * side, hero.y + DY[hero.dir] * ahead + across[1] * side];
    };
    const netPoint = () => ({ x: hero.x + 0.5 + DX[hero.dir] * NET_AHEAD, y: hero.y + 0.55 + DY[hero.dir] * NET_AHEAD });

    // Joue une animation : les durées de ses images, ce qui se passe à l'entrée de certaines, et la suite.
    function play(clip, durations, effects = {}, next = null, more = {}) {
      act = { clip, durations, index: 0, time: 0, effects, next, ...more };
      effects[0]?.();
    }
    function finish() {
      const queued = act?.queued;
      act = null;
      if (queued) start();
    }
    function advance(input) {
      if (input.action && act.index >= 3) act.queued = true;           // l'appui d'avance : les gestes s'enchaînent
      if (++act.time < act.durations[act.index]) return;
      act.time = 0;
      if (++act.index < act.durations.length) {
        act.effects[act.index]?.();
        return;
      }
      act.index = act.durations.length - 1;
      const next = act.next;
      if (next) next();
      else finish();
    }

    const release = () => {
      act = null;
    };
    const angling = createAngling({ ...context, fx, play, finish, random, release, show: (id, text) => shows.push({ id, text }) });

    // Tenir l'élan : l'image de départ, qui tremble quand l'appui est assez long, puis le geste au lâcher.
    function wind(clip, release) {
      act = { clip, index: 0, time: 0, charge: 0, release };
    }
    function charge(input) {
      act.charge++;
      if (input.held && act.charge < LONG_PRESS * 2.2 || act.charge < 4) return;
      act.release(act.charge >= LONG_PRESS);
    }

    function strike(tool) {
      const clip = tool === "net" ? "hitnet" : "hitrod";
      wind(clip, (strong) => play(clip, [3, 4, 3, 7, 5, 5], {
        3: () => {
          const [x, y] = front(), rule = decors.ruleAt(space(), x, y);
          if (!rule) return;
          jolt = strong ? 7 : 3;
          freeze = HIT_HOLD;
          fx.burst(x + 0.5, y + 0.45, strong ? 7 : 4);
          loot.shards(rule.shard, x, y, strong ? 7 : 4);
          if (!decors.hit(space(), x, y, strong ? 2 : 1)) return;
          loot.shards(rule.shard, x, y, 9);
          fx.dust(x + 0.5, y + 0.8, 7);
          loot.drop(rollLoot(rule, random), x, y);
        }
      }));
    }

    function cut() {
      wind("cut", (strong) => play("cut", [3, 5, 3, 4, 8, 5], {
        2: () => {
          let bounty = 0;
          for (const side of strong ? [0, -1, 1] : [0]) {
            const [x, y] = front(1, side), rule = decors.ruleAt(space(), x, y);
            if (rule?.gesture !== "cut") continue;
            loot.shards(rule.shard, x, y, 6);
            if (!decors.hit(space(), x, y, strong ? 2 : 1)) continue;
            bounty++;
            loot.drop(context.reap(rule, x, y) ?? rollLoot(rule, random), x, y);
          }
          if (bounty) jolt = 2;
        }
      }));
    }

    function search() {
      const [x, y] = front(), rule = decors.ruleAt(space(), x, y);
      const dig = () => loot.shards(rule.shard, x, y, 2);
      play("search", [8, 7, 7, 7, 8, 8], { 1: dig, 3: dig, 4: dig }, () => {
        decors.hit(space(), x, y, rule.hits ?? 1);
        loot.drop(rollLoot(rule, random), x, y);
        play("pick", [6, 9, 7, 7]);
      });
    }

    // L'épuisette : levée tant que le bouton est tenu, il avance à pas de loup ; lâchée, elle s'abat.
    function raiseNet() {
      act = { clip: "ready", index: 0, time: 0, stalking: true };
    }
    function stalk(input) {
      act.time++;
      if (hero.mouv || input.held && act.time > 5) {
        // Les règles de marche mènent ses pas ; seule leur durée change.
        const events = avancer(game, { dir: input.held ? input.dir : null, courir: false, action: false });
        if (hero.mouv?.genre === "marche" && hero.mouv.t === 0) hero.mouv.duree = SNEAK_FRAMES;
        for (const event of events) context.handle(event);
        if (game.transition || game.dialogue) {
          act = null;
          return;
        }
      } else {
        game.trame++;
        regarderAutour(game);
      }
      if (!input.held && !hero.mouv) swingNet();
    }
    const SWING = [6, 5, 5, 8, 7, 6], CATCH = [8, 10, 12, 16];
    function swingNet() {
      // Approchée à pas de loup, la proie est surprise : l'avantage du duel (D40).
      const surprised = Boolean(act?.stalking && act.time >= SNEAK_FRAMES);
      let prey = null;
      play("swing", SWING, {
        3: () => {
          const { x, y } = netPoint(), [cellX, cellY] = front(), rule = decors.ruleAt(space(), cellX, cellY), cell = caseEn(space(), cellX, cellY);
          prey = findPrey(NET_REACH);
          if (cell && TYPES[cell.type].eau) fx.splash(cellX + 0.5, cellY + 0.6, prey ? 1 : 0.7);
          else if (!prey) fx.dust(x, y + 0.2);
          if (rule?.shard === "leaf") loot.shards("leaf", cellX, cellY, 3);
          if (!prey) {
            fauna.alarm();
            return;
          }
          if (prey.wild) {                                   // une bestiole ne se prend pas d'un coup : la rencontre s'ouvre (D40)
            freeze = SWING_HOLD;
            jolt = 3;
            fx.burst(prey.x, prey.y);
            return;
          }
          // Prise : tout s'arrête un instant, l'éclat, puis elle se débat dans la poche.
          freeze = SWING_HOLD;
          jolt = 3;
          fx.burst(prey.x, prey.y - (prey.height ?? 0));
          held = { picture: prey.picture, x: prey.x, y: prey.y - (prey.height ?? 0), age: 0, inNet: true };
          prey.take();
        }
      }, () => {
        if (prey?.wild) {
          finish();
          prey.caught({ surprised });
        } else if (prey) play("catch", CATCH, {}, () => {
          held = null;
          prey.caught({ surprised });
          finish();
        });
        else if (act.queued) finish();
        else play("empty", [8, 11, 10]);
      });
    }
    // La proie la plus proche du filet, d'où qu'elle vienne.
    function findPrey(reach) {
      const { x, y } = netPoint();
      return preySources.map((source) => source.nearest(x, y, reach, hero.x + 0.5, hero.y + 0.5)).filter(Boolean).sort((one, other) => one.away - other.away)[0] ?? null;
    }

    // La cachette (D41) : un coup de pied, de canne ou d'épuisette, selon ce qu'il tient ; puis l'objet se ramasse. Les
    // durées du coup de pied et du ramassage sont celles de son dessinateur (world.js : 0,14 s, 0,15 s, l'impact à 0,31 s…).
    function smash(stash, tool) {
      const { x, y } = stash, blow = () => {
        jolt = 5;
        freeze = HIT_HOLD;
        fx.dust(x + 0.5, y + 0.85, 6);
        if (!stashes.open(stash)) return;
        if (stash.kind === "decor") decors.shatter(space(), x, y);
        else if (stash.kind === "tree") decors.shake(space(), x, y);
      };
      if (tool === "foot") play("kick", [8, 10, 11, 10], { 2: blow });
      else play(tool === "net" ? "hitnet" : "hitrod", [5, 6, 4, 8, 6, 5], { 3: blow });
    }
    function gather(stash) {
      play("gather", [11, 11, 11, 11, 11, 25], { 2: () => {
        const count = addItem(profile, stash.item, 1);
        if (count) stashes.take(stash);
        took(stash.item, count);
        if (count) context.say(`${ITEMS[stash.item].name} × 1 dans le sac.`);
      } });
    }

    // Ce que le bouton ferait ici, sans le faire : { gesture, tool, x, y } ou null. Sert au geste et à son étiquette.
    function plan() {
      const wild = meet?.near();
      if (wild) return { gesture: "meet", wild, x: wild.x, y: wild.y };
      const [x, y] = front(), rule = decors.ruleAt(space(), x, y), held = profile.equipped, stash = stashes.at(space(), x, y);
      if (stash && stash.state < 2) return { gesture: stash.state ? "gather" : "smash", tool: held === "rod" || held === "net" ? held : "foot", stash, x, y };
      if (rule?.gesture === "search") return { gesture: "search", x, y };
      if (rule?.gesture === "cut" && held !== "net" && profile.tools.sickle) return { gesture: "cut", x, y };
      if (rule?.gesture === "strike" && held !== "sickle") return { gesture: "strike", tool: held ?? (profile.tools.net ? "net" : "rod"), x, y };
      if (rule && held !== "net") return { gesture: "refuse", x, y, text: rule.gesture === "cut" ? "Il faudrait une serpe." : "La serpe n’y fait rien." };
      if (held === "net") return { gesture: "net", x, y };
      if (held === "sickle") return { gesture: "cut", x, y };
      if (!held && profile.tools.net && !space().interieur && !peutPecher(game).ok) {   // face à l'eau, « Auto » pêche (D43)
        const prey = findPrey(NET_REACH);
        return { gesture: "net", x: prey ? prey.x - 0.5 : x, y: prey ? prey.y - 0.5 : y, prey };   // rien devant : il guette
      }
      return null;
    }
    function start() {
      const planned = plan();
      if (!planned) return false;
      if (planned.gesture === "meet") meet.open(planned.wild.actor);
      else if (planned.gesture === "smash") smash(planned.stash, planned.tool);
      else if (planned.gesture === "gather") gather(planned.stash);
      else if (planned.gesture === "search") search();
      else if (planned.gesture === "cut") cut();
      else if (planned.gesture === "strike") strike(planned.tool);
      else if (planned.gesture === "net") raiseNet();
      else context.say(planned.text);
      return true;
    }

    const free = () => !hero.mouv && !game.dialogue && !game.peche && !game.transition && !game.trajet;

    // Avant les règles : l'appui est retenu un instant, pour qu'il compte même en fin de pas.
    function before(input) {
      if (input.action) press = game.dialogue ? 0 : PRESS_MEMORY;
      else if (press) press--;
      const landing = press && hero.mouv?.cases && hero.mouv.t + 1 >= hero.mouv.duree;
      return landing ? { ...input, dir: null, action: true } : input;
    }
    // Après elles : la pêche qu'elles ouvrent devient la nôtre (peutPecher reste la seule règle), sinon le geste commence.
    // arrived : un trajet touché du doigt vient de mener devant sa cible.
    function after(arrived) {
      if (game.dialogue || game.transition) press = 0;
      if (game.peche) {
        game.peche = null;
        press = 0;
        if (plan()?.stash || plan()?.wild) start();
        else if (profile.equipped === "net") raiseNet();
        else if (profile.equipped === "sickle") cut();
        else if (context.mayFish()) angling.begin();
        return;
      }
      if (shows.length && free() && !act) {
        const { id, text } = shows.shift();
        hero.dir = SUD;
        play("show", FLOURISH, { 0: () => context.say(text) }, null, { shown: id });
        return;
      }
      if ((press || arrived) && free() && start()) press = 0;
    }

    function step(input) {
      if (held) held.age++;
      if (act.shown) act.age = (act.age ?? 0) + 1;
      if (freeze > 0) {                                                // l'arrêt bref à l'impact
        freeze--;
        game.trame++;
        return;
      }
      const tip = (act.clip === "swing" && act.index >= 1 && act.index <= 3) || (act.clip === "cut" && !act.release && act.index >= 1 && act.index <= 3)
        ? toolTip(hero.dir, act.clip, frame().index) : null;
      if (tip) fx.follow(hero.x + 0.5 + tip[0], hero.y + 0.86 + tip[1]);
      else fx.fade();
      if (act.stalking) {
        stalk(input);
        return;
      }
      game.trame++;
      regarderAutour(game);
      if (act.release) charge(input);
      else if (act.fishing) angling.step(act, input);
      else advance(input);
    }

    // L'image du héros pendant un geste.
    function frame() {
      let clip = act.clip, index = act.index;
      if (act.stalking) {
        const move = hero.mouv;
        if (move?.cases) {
          clip = "sneak";
          index = Math.floor(((hero.pas & 1) + move.t / move.duree) / 2 * 8) % FIGURES.heros_act.poses.sneak;
        } else index = Math.floor(act.time / 6) % FIGURES.heros_act.poses.ready;
      } else if (act.durations && !act.fishing) index = clipFrame(clip, act.durations, act.index, act.time);
      else if (act.release) index = Math.min(1, Math.floor(act.charge / 6));
      return { clip, index, nom: `heros_act_${"snoe"[hero.dir]}_${clip}${index}` };
    }

    // Ce qui vient à lui : la proie du filet saute dans la poche, s'y débat, puis file au sac.
    function drawHeld(clip, index, footX, footY, sprites) {
      const { picture, x, y, age } = held, ease = (share) => share * share * (3 - 2 * share);
      const [tipX, tipY] = toolTip(hero.dir, clip, index) ?? [0, -0.8], into = ease(Math.min(1, age / 10));
      const leaving = clip === "catch" && act.index === 3 ? ease(Math.min(1, act.time / CATCH[3])) : 0;
      const wriggleX = Math.sin(age * 1.1) * 0.07 * into, wriggleY = Math.sin(age * 1.7) * 0.05 * into;
      const netX = footX + tipX + wriggleX, netY = footY + tipY + 0.3 + wriggleY;
      sprites.push({ nom: picture, x: x + (netX - x) * into + (footX - netX) * leaving, y: y + (netY - y) * into + (footY - 0.7 - netY) * leaving - Math.sin(Math.PI * leaving) * 0.7,
        ech: 0.7 * (1 - 0.6 * leaving), miroir: (age >> 2) % 2 === 1, tri: 1e5 });
    }

    return {
      busy: () => !!act,
      before,
      after,
      step,
      // Un geste demandé d'ailleurs (l'appât, la rencontre) ; `next` à la fin.
      perform: (clip, durations, effects = {}, next = null) => play(clip, durations, effects, () => {
        finish();
        next?.();
      }),
      angling,
      show: (id, text) => shows.push({ id, text }),
      plan: () => free() && !act ? plan() : null,
      // Le tremblement de l'écran, en cases : une secousse brève à l'impact.
      jolt: () => {
        if (jolt > 0) jolt--;
        return jolt > 0 ? (jolt % 2 ? 1 : -1) * jolt * 0.006 : 0;
      },
      // Le héros, son fil, ce qu'il brandit.
      sprites: (footX, footY, lift, time) => {
        const { clip, index, nom } = frame(), full = act.charge >= LONG_PRESS;
        context.showFrame(nom);
        const sprites = [{ nom: LOOSE_FIGURE, x: footX + (full ? Math.sin(time * 60) * 0.02 : 0), y: footY, haut: lift, ombre: true, reflet: true }], lines = [];
        if (act.shown && act.index >= 1) fx.trophy(act.shown, footX, footY, act.age - FLOURISH[0], sprites);
        if (held) drawHeld(clip, index, footX, footY, sprites);
        fx.trail(lines);
        if (act.fishing) angling.draw(act, clip, index, footX, footY, time, sprites, lines);
        return { sprites, lines };
      },
      // Les jauges : l'élan (0 à 1), la tension du fil.
      gauges: () => act?.release && act.charge > 7 ? { power: Math.min(1, act.charge / LONG_PRESS) } : null,
      state: () => act && { clip: act.clip, index: act.index, stage: act.stage ?? null, fishing: !!act.fishing }
    };
  }
