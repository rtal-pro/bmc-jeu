// Peut-on vraiment attraper une bête (D39) ? Un joueur automatique ne connaît que ce que l'écran montre : il s'approche en
// courant, en marchant ou à pas de loup, abat le filet quand la bête est à portée, et pêche à la canne avec un temps de
// réaction humain. Rend, par bête et par allure, les réussites sur les essais. Échoue si une bête ne se prend jamais à pas
// de loup, ou si courir vaut mieux que se faire discret.
async (page, site) => {
  const errors = [];
  page.on("pageerror", (error) => errors.push(String(error)));
  await page.addInitScript(() => {
    window.requestAnimationFrame = () => 0;                                        // le contrôle fait avancer le jeu lui-même
    // Rien n'est dessiné : on ne mesure que des places et des temps, et la carte graphique logicielle y passerait tout.
    for (const name of ["drawArrays", "drawElements", "drawArraysInstanced", "drawElementsInstanced", "bufferData", "bufferSubData"]) {
      WebGL2RenderingContext.prototype[name] = () => {};
    }
  });
  await page.goto(`${site.page}?outils=tous&sac=neuf`);
  await page.waitForFunction(() => window.__pret === true, null, { timeout: 60000, polling: 100 });
  const run = (species, gait, budget) => page.evaluate(([kind, pace, milliseconds]) => {
    const demo = window.__demo, game = demo.partie, hero = game.heros, space = game.espaces[game.espace];
    const DELTA = [[0, 1], [0, -1], [-1, 0], [1, 0]], PICTURES = { dragonfly: "marsh_dragonfly", butterfly: "marsh_butterfly", frog: "marsh_frog", fish: "fxs_" };
    const ITEMS_OF = { dragonfly: ["dragonfly"], butterfly: ["butterfly"], frog: ["frog"], fish: ["bleak", "roach", "rudd"] };
    let seed = 11;
    const random = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    const cellAt = (x, y) => space.cases[y * space.l + x];
    const dry = (x, y) => { const cell = cellAt(x, y); return cell && !cell.bloque && !/eau/.test(cell.type) && cell.type !== "porte" && !cell.decor; };
    const starts = [];
    for (let y = 8; y < space.cases.length / space.l - 8; y++) for (let x = 8; x < space.l - 8; x++) {
      if (dry(x, y) && dry(x + 1, y) && dry(x, y + 1) && [[4, 0], [-4, 0], [0, 4], [0, -4]].some(([dx, dy]) => /eau/.test(cellAt(x + dx, y + dy)?.type))) starts.push([x, y]);
    }
    // Le premier pas vers une case d'où le filet atteint la bête, en contournant ce qui bloque ; sur place, le côté où se tourner.
    const route = (target) => {
      const facing = (x, y) => DELTA.findIndex(([dx, dy]) => Math.hypot(target.x - x - 0.5 - dx * 1.2, target.y - y - 0.55 - dy * 1.2) < 0.85);
      const seen = new Map([[`${hero.x},${hero.y}`, null]]), queue = [[hero.x, hero.y, null]];
      while (queue.length && seen.size < 400) {
        const [x, y, first] = queue.shift(), side = facing(x, y);
        if (side >= 0) return first ?? side;
        DELTA.forEach(([dx, dy], dir) => {
          const key = `${x + dx},${y + dy}`;
          if (seen.has(key) || !dry(x + dx, y + dy)) return;
          seen.set(key, dir);
          queue.push([x + dx, y + dy, first ?? dir]);
        });
      }
      return null;
    };
    const owned = () => ITEMS_OF[kind].reduce((sum, id) => sum + (demo.profile.caught[id] ?? 0), 0);
    const visible = () => demo.images().filter((image) => image.nom.startsWith(PICTURES[kind]) && image.a > 0.4)
      .map((image) => ({ ...image, away: Math.hypot(image.x - hero.x - 0.5, image.y - hero.y - 0.5) })).sort((one, other) => one.away - other.away);
    demo.heure(11);
    demo.profile.equipped = "net";
    let tries = 0, caught = 0, swings = 0, interrupted = 0;
    const end = performance.now() + milliseconds;
    while (performance.now() < end && tries < 30) {
      const [x, y] = starts[Math.floor(random() * starts.length)];
      Object.assign(hero, { x, y, mouv: null, etagePrec: cellAt(x, y).etage });
      game.dialogue = null; game.trajet = null;
      // Une rencontre ou une pêche ouverte par un appui de l'essai d'avant (D42, D43) arrêterait tout : il la quitte.
      if (demo.meeting.isOpen() || demo.actions.angling.isOpen()) { interrupted++; demo.meeting.close(); demo.actions.angling.close(); }
      demo.avance(90);
      // Une bête au milieu de l'eau ne se prend pas, et c'est normal : l'essai ne compte que si l'on peut se tenir près d'elle.
      const bankNear = (image) => { for (let j = -1; j <= 1; j++) for (let i = -1; i <= 1; i++) if (dry(Math.floor(image.x) + i, Math.floor(image.y) + j)) return true; return false; };
      if (hero.x !== x || !visible().some((image) => image.away > 2.2 && image.away < 6 && bankNear(image))) continue;
      tries++;
      const before = owned();
      let left = 3, last = 0;
      for (let time = 0; time < 1500 && left && owned() === before; time += 4) {
        const target = visible().find(bankNear), sneaking = pace === "sneak";
        demo.entrees.course = pace === "run";
        if (!target || target.away > 8) { demo.avance(4, null, false, false); if (++last > 90) break; continue; }
        const dx = target.x - hero.x - 0.5, dy = target.y - hero.y - 0.5, [aheadX, aheadY] = DELTA[hero.dir];
        const inReach = Math.hypot(target.x - hero.x - 0.5 - aheadX * 1.2, target.y - hero.y - 0.55 - aheadY * 1.2) < 0.95;
        if (inReach && (sneaking || !hero.mouv)) {                 // à portée : il lâche le bouton
          swings++; left--;
          if (!demo.actions.busy()) { demo.avance(3, null, true, true); }
          for (let wait = 0; wait < 160 && (wait < 8 || demo.actions.busy()); wait += 4) demo.avance(4);
          continue;
        }
        const dir = route(target);
        if (dir === null) { demo.avance(4, null, false, sneaking); if (++last > 60) break; continue; }
        demo.avance(4, dir, sneaking && !demo.actions.busy(), sneaking);
      }
      caught += owned() > before;
      demo.entrees.course = false;
      for (let wait = 0; wait < 200 && demo.actions.busy(); wait += 10) demo.avance(10);
    }
    return { tries, caught, swings, interrupted };
  }, [species, gait, budget]);
  const rod = () => page.evaluate(() => {
    const demo = window.__demo, game = demo.partie, hero = game.heros, space = game.espaces[game.espace];
    demo.profile.equipped = "rod";
    const spots = [], DELTA = [[0, 1], [0, -1], [-1, 0], [1, 0]];
    space.cases.forEach((cell, index) => {
      const x = index % space.l, y = Math.floor(index / space.l);
      if (cell.bloque || /eau|porte/.test(cell.type) || cell.decor) return;
      DELTA.forEach(([dx, dy], dir) => {
        if ([1, 2, 3, 4].every((far) => { const water = space.cases[(y + dy * far) * space.l + x + dx * far]; return water && /eau/.test(water.type) && !water.decor; })) spots.push([x, y, dir]);
      });
    });
    const report = {};
    let casts = 0;
    const started = performance.now();
    for (const hold of [2, 70]) {
      const found = report[hold === 2 ? "appui court" : "appui long"] = { essais: 0, lancers: 0, pris: 0, prises: {}, distances: {} };
      for (let i = 0; i < 12 && performance.now() < started + (hold === 2 ? 22000 : 44000); i++) {
        const [x, y, dir] = spots[(i * 7919 + 13) % spots.length];
        Object.assign(hero, { x, y, dir, mouv: null, etagePrec: space.cases[y * space.l + x].etage });
        demo.avance(60);
        found.essais++;
        demo.avance(hold, null, true, true);
        const line = () => demo.actions.angling.state();
        if (!demo.actions.angling.isOpen()) { demo.meeting.close(); demo.avance(60); continue; }   // une bestiole était là : c’est elle qu’il a engagée
        found.lancers++;
        casts++;
        let last = null, reaction = 0, holding = true;
        for (let time = 0; time < 3600 && demo.actions.angling.isOpen(); time += 2) {
          const now = line();
          last = now;
          if (now.stage === "bite") { reaction += 2; demo.avance(2, null, reaction >= 16 + casts % 5 * 3); continue; }
          if (now.stage === "reel") {
            if (now.pulling || now.tension > 0.72) holding = false; else if (now.tension < 0.35) holding = true;
            demo.avance(2, null, false, holding);
          } else if (now.stage === "aim") demo.avance(1, null, now.time > 12 && now.cursor > now.round.low + 0.03 && now.cursor < now.round.high - 0.03);
          else demo.avance(2);
        }
        found.distances[last.distance] = (found.distances[last.distance] ?? 0) + 1;
        if (!last.failure) {
          found.pris++;
          const name = last.round?.pick.item ?? last.round?.pick.kind.name;
          found.prises[name] = (found.prises[name] ?? 0) + 1;
        }
        if (demo.meeting.isOpen()) demo.meeting.close();
        demo.avance(60);
      }
    }
    report.sac = Object.entries(demo.profile.caught).map(([id, count]) => `${id} ×${count}`).join(", ");
    report.records = { ...demo.profile.records };
    return report;
  });
  const only = process.env.SPECIES?.split(",") ?? ["dragonfly", "butterfly", "frog", "fish"], result = {};
  let ok = true;
  for (const species of only) {
    if (species === "rod") { result.rod = await rod(); ok &&= Object.values(result.rod).some((one) => one.pris > 0); continue; }
    const scores = result[species] = {};
    for (const gait of ["run", "walk", "sneak"]) scores[gait] = await run(species, gait, 9000);
    const share = ({ tries, caught }) => tries ? caught / tries : 0;
    ok &&= scores.sneak.caught > 0 && share(scores.sneak) >= share(scores.run);
  }
  return { ok: ok && !errors.length, errors, ...result };
}
