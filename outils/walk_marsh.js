// La promenade du marais (D19), par les vraies règles du jeu, dans la page : le héros part devant la maison de
// Quinquin et va, comme au toucher, jusqu'à chacun des neuf lieux de la carte, lit le panneau de la sortie vers la
// côte, et s'arrête au bord ouest de la carte (aucun vide à l'écran). Il relève le temps d'un toucher (la recherche de
// chemin parcourt toute la carte), les images par seconde en marchant, et les sommets du sol dessinés. Captures aux
// deux tailles de l'iPad dans .superpowers/marais/captures/, dont les zones témoins des sols peints (lot 2) et de l'eau (lot 3). Il
// vérifie D20 : aucun carreau plein de sol identique à son voisin.
// Usage : node outils/run_page.cjs outils/walk_marsh.js 2. Rend { ok, failed, steps, measures, errors }.
async (page, site) => {
  const errors = [];
  page.on("console", (message) => { if (message.type() === "error" && !/favicon\.ico/.test(message.location()?.url ?? "")) errors.push(message.text()); });
  page.on("pageerror", (error) => errors.push(String(error)));
  const shots = site.path.join(site.root, ".superpowers/marais/captures");
  site.fs.mkdirSync(shots, { recursive: true });
  const steps = [], measures = {};
  const check = (name, ok, seen) => steps.push({ name, ok: !!ok, seen });

  // Une étape : viser la case (x, y), marcher jusqu'au bout en lisant les panneaux qui s'ouvrent. Rend la position,
  // les répliques lues et le temps du toucher (viser : la recherche de chemin), en millisecondes.
  const walk = (x, y) => page.evaluate(([x, y]) => {
    const demo = window.__demo, game = demo.partie, hero = game.heros, read = [];
    const begin = performance.now(), found = demo.goTo(x, y), tapMs = performance.now() - begin;
    if (!found) return { path: false, x: hero.x, y: hero.y, floor: hero.etage, space: game.espace, read, tapMs };
    // Par paquets de 20 pas : avance() redessine l'image à chaque appel, et un trajet fait jusqu'à 300 cases.
    for (let batch = 0; batch < 2000; batch++) {
      if (game.dialogue) {
        const line = game.dialogue.lignes[game.dialogue.i];
        if (read[read.length - 1] !== line) read.push(line);
        demo.avance(1, null, true);
        continue;
      }
      if (!game.trajet && !game.transition && !hero.mouv) break;
      demo.avance(20);
    }
    return { path: true, x: hero.x, y: hero.y, floor: hero.etage, space: game.espace, read, tapMs };
  }, [x, y]);

  // La case où l'on marche la plus proche d'un lieu (les lieux d'eau se visitent depuis leur rive).
  const nearestWalkable = (x, y) => page.evaluate(([x, y]) => {
    const game = window.__demo.partie, space = game.espaces[game.espace];
    for (let radius = 0; radius <= 10; radius++) {
      for (let dy = -radius; dy <= radius; dy++) for (let dx = -radius; dx <= radius; dx++) {
        if (Math.abs(dx) + Math.abs(dy) !== radius) continue;
        const cellX = x + dx, cellY = y + dy;
        if (cellX < 0 || cellY < 0 || cellX >= space.l || cellY >= space.h) continue;
        const cell = space.cases[cellY * space.l + cellX];
        if (!cell.bloque && !cell.type.startsWith("eau_")) return [cellX, cellY];
      }
    }
    return null;
  }, [x, y]);

  for (const [name, width, height] of [["paysage", 1180, 820], ["portrait", 820, 1180]]) {
    await page.setViewportSize({ width, height });
    const begin = Date.now();
    // n= : une adresse neuve à chaque passage, pour ne jamais rejouer une page gardée en cache par le navigateur.
    await page.goto(`${site.page}?h=12&fige=1&n=${Date.now()}`);
    await page.waitForFunction(() => window.__pret === true, null, { timeout: 60000 });
    measures[`page prête, ${name} (ms)`] = Date.now() - begin;
    await page.waitForTimeout(400);
    // Devant la maison de Quinquin : sur la case au sud de sa porte (D31, la porte de la maison posée par la ville).
    const start = await page.evaluate(() => {
      const game = window.__demo.partie, hero = game.heros;
      const door = game.espaces.marsh.objets.find((thing) => thing.genre === "porte" && thing.nom === "Maison de Quinquin");
      return { space: game.espace, x: hero.x, y: hero.y, floor: hero.etage, door: door && [door.x, door.y] };
    });
    check(`${name} : départ devant la maison de Quinquin`, start.space === "marsh" && start.door && start.x === start.door[0] && start.y === start.door[1] + 1 && start.floor === 3, start);
    await page.screenshot({ path: `${shots}/marais-${name}-depart.png` });
    if (name === "portrait") {
      // Le bord ouest, aux deux tailles : la carte s'arrête sur son décor du dehors, jamais sur du vide.
      const edge = await walk(...(await nearestWalkable(1, 96)));
      check("portrait : au bord ouest", edge.x <= 3, edge);
      await page.waitForTimeout(300);
      await page.screenshot({ path: `${shots}/marais-${name}-bord-ouest.png` });
      continue;
    }

    // D20 : sur toute la carte, aucun carreau plein à parité n'a un voisin identique (par les règles du rendu).
    const parity = await page.evaluate(() => window.__demo.identicalGroundNeighbours());
    check("D20 : aucun carreau plein de sol identique à son voisin", parity.parityTiles > 1000 && parity.identical === 0, parity);
    // Les zones témoins des sols peints (lot 2) : la place et ses rues, puis un coin de campagne où la gadoue, la
    // berge, le chemin et la prairie se touchent ; celle de l'eau (lot 3) : la vanne du grand canal et sa mare.
    for (const [label, x, y] of [["ville", 100, 100], ["campagne", 134, 132], ["eau", 60, 66]]) {
      const seen = await walk(...(await nearestWalkable(x, y)));
      check(`zone témoin : ${label}`, seen.path && Math.abs(seen.x - x) + Math.abs(seen.y - y) <= 10, seen);
      await page.waitForTimeout(300);
      await page.screenshot({ path: `${shots}/marais-${name}-temoin-${label}.png` });
    }

    // Les neuf lieux, lus sur la carte.
    const places = await page.evaluate(() => { const game = window.__demo.partie; return game.espaces[game.espace].objets.filter((thing) => thing.genre === "lieu"); });
    check("neuf lieux sur la carte", places.length === 9, { count: places.length });
    const taps = [];
    for (const place of places) {
      const target = await nearestWalkable(place.x, place.y);
      const seen = target ? await walk(...target) : { path: false };
      taps.push(seen.tapMs ?? 0);
      const distance = Math.abs(seen.x - place.x) + Math.abs(seen.y - place.y);
      check(`${place.lettre} · ${place.nom}`, seen.path && distance <= 10, { target, x: seen.x, y: seen.y, distance });
      if ("ABCI".includes(place.lettre)) {
        await page.waitForTimeout(250);
        await page.screenshot({ path: `${shots}/marais-${name}-lieu-${place.lettre}.png` });
      }
    }
    measures["toucher : recherche de chemin, pire (ms)"] = Math.round(Math.max(...taps) * 10) / 10;
    measures["toucher : recherche de chemin, moyenne (ms)"] = Math.round(taps.reduce((sum, tap) => sum + tap, 0) / taps.length * 10) / 10;

    // Le panneau de la sortie, lu en allant dessus.
    const exitSign = await page.evaluate(() => { const game = window.__demo.partie; return game.espaces[game.espace].objets.find((thing) => thing.genre === "panneau" && thing.texte[0].startsWith("Vers la Côte")); });
    const signRead = exitSign ? await walk(exitSign.x, exitSign.y) : { read: [] };
    check("panneau de la sortie : « Vers la Côte d'Opale. »", signRead.read.some((line) => line.startsWith("Vers la Côte d'Opale.")), { read: signRead.read });
    const edge = await walk(...(await nearestWalkable(1, 96)));
    check("paysage : au bord ouest", edge.x <= 3, edge);
    await page.waitForTimeout(300);
    await page.screenshot({ path: `${shots}/marais-${name}-bord-ouest.png` });

    // Les images par seconde en marchant, au vrai rythme de la page : du bord ouest vers la ville. (Dans un Chrome
    // sans carte graphique, le rendu est logiciel : à relire sur l'iPad.)
    measures.marche = await page.evaluate(() => new Promise((resolve) => {
      const demo = window.__demo;
      demo.goTo(40, 100);
      const gaps = [], drawn = [];
      let last = performance.now();
      const until = last + 4000;
      const frame = (now) => {
        gaps.push(now - last);
        drawn.push(demo.rendu.solDessine);
        last = now;
        if (now < until) return requestAnimationFrame(frame);
        gaps.sort((first, second) => first - second);
        resolve({ images: gaps.length, "intervalle médian (ms)": Math.round(gaps[gaps.length >> 1] * 10) / 10,
                  "pire 5 % (ms)": Math.round(gaps[Math.floor(gaps.length * 0.95)] * 10) / 10,
                  "sommets du sol dessinés, au plus": Math.max(...drawn), "sommets du sol en tout": demo.rendu.lotSol.n });
      };
      requestAnimationFrame(frame);
    }));

    // Le calcul d'une image (cahier, critère 3 : sous 2 ms en médiane sur le PC) : le temps du script pour un pas et une
    // image, 300 fois en marchant vers la ville ; et la préparation de la carte, refaite une fois.
    measures.calcul = await page.evaluate(() => {
      const demo = window.__demo, game = demo.partie, costs = [];
      const targets = [[150, 100], [79, 103], [100, 160], [79, 103]];
      let next = 0;
      for (let frame = 0; frame < 300; frame++) {
        if (!game.trajet && !game.heros.mouv) demo.goTo(...targets[next++ % targets.length]);
        const begin = performance.now();
        demo.avance(1);
        costs.push(performance.now() - begin);
      }
      costs.sort((first, second) => first - second);
      const begin = performance.now();
      demo.rendu.definirEspace(game.espaces[game.espace]);
      const preparation = performance.now() - begin;
      return { images: costs.length, "médiane (ms)": Math.round(costs[costs.length >> 1] * 100) / 100,
               "pire 5 % (ms)": Math.round(costs[Math.floor(costs.length * 0.95)] * 100) / 100,
               "préparation de la carte (ms)": Math.round(preparation) };
    });
    check("calcul d'une image : médiane sous 2 ms (cahier, critère 3)", measures.calcul["médiane (ms)"] < 2, measures.calcul);
  }
  const ok = steps.every((step) => step.ok) && errors.length === 0;
  return { ok, failed: steps.filter((step) => !step.ok), steps: steps.map((step) => `${step.ok ? "ok " : "RATÉ"} ${step.name}`), measures, errors };
}
