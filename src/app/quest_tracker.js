  // src/app/quest_tracker.js
  // Les quêtes à l'écran (D60, D61) : la principale, puis la secondaire suivie, chacune avec son étape et sa consigne ; toucher l'une
  // l'ouvre au journal. Pour la suivie, ce qui reste à récolter et le chemin — une flèche autour de
  // Quinquin et une étoile sur la mini-carte. Le but est le décor attendu le plus proche, ou l'habitant à qui parler ; s'il
  // est dans une maison, sa porte. Les règles sont dans src/core/quests.js.
  function createQuestTracker(game, profile, onOpen) {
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
        const x = index % space.l, y = Math.floor(index / space.l), away = Math.hypot(x - hero.x, y - hero.y);
        if (away < least) [least, best] = [away, { x: x + 0.5, y: y + 0.5 }];
      });
      return best;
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
      if (step.near) return nearestDecor(step.near);
      const missing = (step.needs ?? []).filter((need) => itemCount(profile, need.item) < need.count).map((need) => need.decor);
      return missing.length ? nearestDecor(missing) : resident(step.who ?? QUESTS[id].giver);
    }

    function fill(page, now, list) {
      const box = part(page);
      box.hidden = !now;
      if (!now) return;
      const [kind, title, text] = ["small", "b", "p"].map((name) => document.createElement(name));
      kind.textContent = `${page === "story" ? "Quête principale" : "Quête secondaire"} · ${now.step}`;
      title.textContent = now.title;
      text.textContent = now.text;
      box.replaceChildren(kind, title, text, ...list ? [list] : []);
    }
    function write(id) {
      const step = id && questStep(profile, id), needs = step?.kind === "gather" ? questNeeds(profile, id) : [];
      const token = JSON.stringify([profile.story, id, profile.quests[id]?.step, needs.map((need) => itemCount(profile, need.item))]);
      if (token === shown) return;
      shown = token;
      const list = document.createElement("ul");
      fill("story", storyNow(profile));
      list.append(...needs.map(({ item, count }) => {
        const line = document.createElement("li"), name = document.createElement("span"), number = document.createElement("span"), had = Math.min(count, itemCount(profile, item));
        name.textContent = count > 1 ? ITEMS[item].many ?? ITEMS[item].name : ITEMS[item].name;
        number.textContent = `${had}/${count}`;
        line.classList.toggle("fait", had === count);
        line.append(name, number);
        return line;
      }));
      fill("side", id && { title: QUESTS[id].title, step: `Étape ${profile.quests[id].step + 1} / ${QUESTS[id].steps.length}`, text: questObjective(profile, id) }, needs.length ? list : null);
    }

    function draw(context, view, hero, time, away) {
      const id = trackedQuest(profile);
      panel.hidden = away;
      if (!id) goal = null;
      if (away) return;
      write(id);
      if (!id) return;
      if (profile.clock - looked >= 30 || profile.clock < looked) [looked, goal] = [profile.clock, find(id)];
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
