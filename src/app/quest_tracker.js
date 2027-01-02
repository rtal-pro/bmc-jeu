  // src/app/quest_tracker.js
  // Les quêtes à l'écran (D60, D61) : la principale, puis la secondaire suivie, chacune avec son étape et sa consigne ; toucher l'une
  // l'ouvre dans la page des quêtes. L'habillage est celui de l'inventaire (D68) : les étapes se cochent, et ce qu'on cherche a son image dans une
  // case, avec son compte. Pour la suivie, le chemin — une flèche autour de
  // Quinquin et une étoile sur la mini-carte. Le but est le décor attendu le plus proche, ou l'habitant à qui parler ; s'il
  // est dans une maison, sa porte. Les règles sont dans src/core/quests.js.
  function createQuestTracker(game, profile, icons, onOpen, storyGoal) {
    const panel = el("tracker"), ARROW_FROM = 5;             // à moins de cinq cases, le but se voit : plus de flèche
    let goal = null, looked = -Infinity, shown = "";
    const part = (page) => panel.querySelector(`[data-page="${page}"]`);
    panel.addEventListener("pointerdown", (event) => event.stopPropagation());
    panel.addEventListener("click", (event) => {
      event.stopPropagation();
      const page = event.target.closest("button")?.dataset.page;
      if (!page) return;
      document.activeElement?.blur();
      onOpen(page);
    });

    function nearestDecor(decors) {
      const space = espaceCourant(game), hero = game.heros;
      let best = null, least = Infinity;
      space.cases.forEach((cell, index) => {
        if (!decors.includes(cell.decor)) return;
        // En pleine eau, une plante ne compte que s'il n'y en a pas à portée de main (D72).
        const dry = [1, -1, space.l, -space.l].some((side) => { const by = space.cases[index + side]; return by && !by.bloque && !TYPES[by.type].eau; });
        const x = index % space.l, y = Math.floor(index / space.l), away = Math.hypot(x - hero.x, y - hero.y) + (dry ? 0 : 1e3);
        if (away < least) [least, best] = [away, { x: x + 0.5, y: y + 0.5 }];
      });
      return best;
    }
    // Le milieu de la zone la plus proche où vit l'une de ces bestioles.
    function nearestWater(codes) {
      const { species, zones } = MAP_DATA[LEVEL.map].wild, placed = espaceCourant(game).cartes.find((map) => map.id === LEVEL.map), hero = game.heros;
      if (!placed) return null;
      const spots = zones.filter(([kind]) => codes.includes(species[kind].code)).map(([, x, y]) => ({ x: x + placed.ox + 0.5, y: y + placed.oy + 0.5 }));
      const away = (spot) => Math.hypot(spot.x - hero.x, spot.y - hero.y);
      return spots.sort((one, other) => away(one) - away(other))[0] ?? null;
    }
    function closest(spots) {
      const hero = game.heros, away = (spot) => Math.hypot(spot.x - hero.x, spot.y - hero.y);
      const [best] = [...spots].sort((one, other) => away(one) - away(other));
      return best ? { x: best.x + 0.5, y: best.y + 0.5 } : null;
    }
    function resident(id) {
      const one = game.pnjs.find((other) => other.id === id);
      if (!one?.espace) return null;
      if (one.espace === game.espace) return { x: one.x + 0.5, y: one.y + 0.5 };
      const door = espaceCourant(game).objets.find((thing) => thing.genre === "porte" && thing.vers && game.espaceDe[thing.vers.carte] === one.espace);
      return door ? { x: door.x + 0.5, y: door.y + 0.5 } : null;
    }
    function find(id) {
      const step = questStep(profile, id);
      const missing = (step.needs ?? []).filter((need) => itemCount(profile, need.item) < need.count).map((need) => need.decor), beast = questBeast(profile, id);
      if (step.near) return nearestDecor(step.near);
      const spot = beast ? { x: profile.quests[id].at?.[0] ?? step.x, y: profile.quests[id].at?.[1] ?? step.y } : step.clues ? questClue(profile, id) : ["haul", "dig"].includes(step.kind) ? step : null;
      if (step.lights) return game.espace === game.espaceDe[LEVEL.map] ? closest(lightsLeft(profile, id)) : null;
      if (spot) return game.espace === game.espaceDe[LEVEL.map] ? { x: spot.x + 0.5, y: spot.y + 0.5 } : null;
      if (step.fish) return nearestWater(step.fish.filter(({ code }) => !profile.quests[id].fished?.includes(code)).map(({ code }) => code));
      return missing.length ? nearestDecor(missing) : resident(step.who ?? QUESTS[id].giver);
    }

    // La principale mène à un endroit, ou à quelqu'un (D83).
    function mainGoal() {
      const spot = storyGoal();
      return spot?.who ? resident(spot.who) : spot;
    }

    for (const [style, file] of [["--cadre", "cadre"], ["--case", "c0"], ["--parchemin", "par"]]) panel.style.setProperty(style, `url(${bagImage(`img/${file}.png`)})`);
    // now : { title, steps, at, text, targets } ; at, le rang de l'étape en cours (au bout : tout est fait).
    function fill(page, now) {
      const box = part(page);
      box.hidden = !now;
      if (!now) return;
      const { title, steps, at, text, targets } = now, over = at >= steps.length;
      const { make } = icons;
      const head = make("span", "bandeau", make("i", "rouleau"), page === "story" ? "Quête principale" : "Quête secondaire", make("small", "", over ? "Finie" : `${at + 1}/${steps.length}`));
      box.replaceChildren(head, make("b", "titre", title), icons.steps(now), ...over ? [make("p", "", text)] : []);
    }
    function write(id) {
      const targets = id ? questTargets(profile, id) : [], main = storyNow(profile);
      const seen = [...targets, ...main?.targets ?? []].map(({ beast }) => beast && icons.known(beast));
      const token = JSON.stringify([main, id, profile.quests[id], targets, seen]);
      if (token === shown) return;
      shown = token;
      fill("story", main);
      fill("side", id && { title: QUESTS[id].title, steps: QUESTS[id].objectives, at: profile.quests[id].step, text: questObjective(profile, id), targets });
    }

    function draw(context, view, hero, time, away) {
      const id = trackedQuest(profile);
      panel.hidden = away;
      if (away) return;
      write(id);
      if (profile.clock - looked >= 30 || profile.clock < looked) [looked, goal] = [profile.clock, id ? find(id) : mainGoal()];
      if (!goal || espaceCourant(game).interieur) return;
      const angle = Math.atan2(goal.y - hero.y, goal.x - hero.x), far = Math.hypot(goal.x - hero.x, goal.y - hero.y);
      if (far < ARROW_FROM) return;
      const reach = view.px * (2.1 + 0.12 * Math.sin(time * 5)), size = view.px * 0.34;
      context.save();
      context.translate((hero.x - view.camX) * view.px + Math.cos(angle) * reach, (hero.y - 0.7 - view.camY) * view.px + Math.sin(angle) * reach);
      context.rotate(angle);
      context.beginPath();
      context.moveTo(size, 0);
      context.lineTo(-size * 0.7, size * 0.8);
      context.lineTo(-size * 0.25, 0);
      context.lineTo(-size * 0.7, -size * 0.8);
      context.closePath();
      context.fillStyle = "#ffd35a";
      context.strokeStyle = "#171324";
      context.lineWidth = 3;
      context.lineJoin = "round";
      context.stroke();
      context.fill();
      context.restore();
    }
    return { draw, target: () => goal };
  }
