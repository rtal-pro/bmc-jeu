// La promenade du village, par les vraies règles du jeu, dans la page : le héros marche (chemin calculé comme pour
// un toucher), descend puis remonte CHACUN des deux escaliers de la falaise en passant par ses marches, va au bout
// des deux pontons, entre et ressort des 5 intérieurs par la bonne porte, parle au poissonnier, lit les panneaux
// des deux sorties. Usage : node outils/run_page.cjs outils/walk_village.js. Rend { ok, failed, steps, errors }.
async (page, site) => {
  const errors = [];
  page.on("console", (message) => { if (message.type() === "error" && !/favicon\.ico/.test(message.location()?.url ?? "")) errors.push(message.text()); });
  page.on("pageerror", (error) => errors.push(String(error)));
  await page.setViewportSize({ width: 1180, height: 820 });
  // n= : une adresse neuve à chaque passage, pour ne jamais rejouer une page gardée en cache par le navigateur.
  await page.goto(`${site.page}?carte=opal-coast-village&h=12&fige=1&n=${Date.now()}`);
  await page.waitForFunction(() => window.__pret === true, null, { timeout: 5000 });

  // Une étape : viser la case (x, y) de l'espace courant, marcher jusqu'au bout (en refermant les dialogues qui
  // s'ouvrent en route), repartir si un déclencheur a coupé le trajet. Rend la position, les cases traversées
  // et les répliques lues.
  const walk = (x, y) => page.evaluate(([x, y]) => {
    const demo = window.__demo, game = demo.partie, hero = game.heros, read = [], visited = [];
    for (let attempt = 0; attempt < 3; attempt++) {
      const space = game.espace, flags = Object.keys(game.drapeaux).length;
      if (!demo.goTo(x, y)) return { path: false, space: game.espace, x: hero.x, y: hero.y, floor: hero.etage, read, visited };
      for (let frame = 0; frame < 30000; frame++) {
        if (game.dialogue) {
          const line = (game.dialogue.nom ? game.dialogue.nom + " : " : "") + game.dialogue.lignes[game.dialogue.i];
          if (read[read.length - 1] !== line) read.push(line);
          demo.avance(1, null, true);
          continue;
        }
        if (!game.trajet && !game.transition && !hero.mouv) break;
        demo.avance(1);
        const last = visited[visited.length - 1];
        if (!last || last[0] !== hero.x || last[1] !== hero.y) visited.push([hero.x, hero.y]);
      }
      // Un déclencheur (un drapeau de plus) a coupé le trajet sans changer d'espace : on repart vers la case.
      if (game.espace !== space || Object.keys(game.drapeaux).length === flags) break;
    }
    return { path: true, space: game.espace, x: hero.x, y: hero.y, floor: hero.etage, read, visited };
  }, [x, y]);

  const steps = [];
  const check = (name, seen, expected) => {
    const ok = Object.entries(expected).every(([key, value]) => (typeof value === "function" ? value(seen[key]) : seen[key] === value));
    steps.push({ name, ok, seen: { space: seen.space, x: seen.x, y: seen.y, floor: seen.floor, read: seen.read.slice(0, 2) } });
  };
  const hasRead = (start) => (read) => read.some((line) => line.startsWith(start));

  check("arrivée par les dunes", await walk(48, 18), { space: "opal-coast-village", read: hasRead("Quinquin arrive par les dunes du sud.") });
  check("parler au poissonnier", await walk(25, 23), { read: hasRead("Le poissonnier : ") });

  // Les escaliers lus sur la carte : les cases de type escalier, groupées par côté de la falaise.
  const stairCells = await page.evaluate(() => {
    const space = window.__demo.partie.espaces["opal-coast-village"], cells = [];
    for (let y = 0; y < space.h; y++) for (let x = 0; x < space.l; x++) if (space.cases[y * space.l + x].type === "escalier") cells.push([x, y]);
    return cells;
  });
  const staircases = { ouest: stairCells.filter(([x]) => x < 31), est: stairCells.filter(([x]) => x >= 31) };
  for (const [side, cells] of Object.entries(staircases)) {
    if (!cells.length) { steps.push({ name: `escalier ${side} : absent de la carte`, ok: false, seen: {} }); continue; }
    const column = Math.min(...cells.map(([x]) => x)), top = Math.min(...cells.map(([, y]) => y)) - 1, bottom = Math.max(...cells.map(([, y]) => y)) + 1;
    const usesThisStaircase = (visited) => visited.some(([x, y]) => cells.some(([cellX, cellY]) => cellX === x && cellY === y));
    check(`en haut de l'escalier ${side}`, await walk(column, top), { x: column, y: top, floor: 4 });
    check(`descendre l'escalier ${side} par ses marches`, await walk(column, bottom), { x: column, y: bottom, floor: 3, visited: usesThisStaircase });
    check(`remonter l'escalier ${side} par ses marches`, await walk(column, top), { x: column, y: top, floor: 4, visited: usesThisStaircase });
  }
  check("bout du ponton ouest", await walk(26, 52), { x: 26, y: 52 });
  check("bout du ponton est", await walk(44, 47), { x: 44, y: 47 });
  const doors = [["Épicerie", 15, 31, "interior-grocery"], ["Maison du chef", 11, 21, "interior-chief"],
    ["Atelier des récupérateurs", 24, 10, "interior-workshop"], ["Refuge", 33, 16, "interior-refuge"], ["Vieux phare", 5, 43, "interior-lighthouse"]];
  for (const [name, x, y, interior] of doors) {
    check(`entrer : ${name}`, await walk(x, y), { space: interior, x: 4, y: 6 });
    check(`ressortir : ${name}`, await walk(4, 7), { space: "opal-coast-village", x, y: y + 1 });
  }
  check("sortie de Gravelines (panneau)", await walk(1, 3), { read: hasRead("Vers Gravelines.") });
  check("sortie des dunes du sud (panneau)", await walk(58, 14), { read: hasRead("Les dunes du sud.") });
  const ok = steps.every((step) => step.ok) && errors.length === 0;
  return { ok, failed: steps.filter((step) => !step.ok), steps: steps.map((step) => `${step.ok ? "ok " : "RATÉ"} ${step.name}`), errors };
}
