// Contrôle des ouvrages de bois du marais (D22) : chacun se pose dans son sens, même large de deux cases.
// Usage : node outils/run_page.cjs outils/check_works.js
// Pour chaque pont de la carte (les planches sur les canaux et les douves, lues dans la couche de décors), sa forme
// dit son sens : plus large que haut, on le traverse d'est en ouest, et ses rambardes sont couchées (`…_rail_eo`) ;
// plus haut que large, du nord au sud, et ses rambardes sont debout — toutes : un pont est un seul ouvrage, même en
// escalier (une route courbe). Aucune rambarde ne se dresse entre deux cases d'ouvrage (pont, ponton, passerelle).
// Sur toute la carte, aucune rambarde (pont, ponton) ne se dresse face à une case où l'on marche : une rambarde borde
// l'eau, elle ne barre jamais un chemin (relecture du lot 4 : 279 rambardes face à la terre, dont la porte est).
async (page, site) => {
  const steps = [];
  const check = (label, ok, detail = "") => steps.push(`${ok ? "ok    " : "ÉCHEC "} ${label}${detail ? ` : ${detail}` : ""}`);
  const maps = JSON.parse(site.fs.readFileSync(site.path.join(site.root, "levels/marsh/level.json"), "utf8")).maps;
  const marsh = JSON.parse(site.fs.readFileSync(site.path.join(site.root, maps.marsh), "utf8"));
  // Une case d'ouvrage : son décor propre (D22) ou celui de sa légende (les pontons, BOARDWALK) est un ouvrage de bois,
  // dans un sens ou dans l'autre (« …_eo »).
  const works = new Set(["marsh_bridge", "marsh_pier", "marsh_pier_end"]);
  const decorAt = (x, y) => marsh.decors.legende[marsh.decors.grille[y]?.[x]] ?? marsh.legende[marsh.grille[y]?.[x]]?.decor ?? "";
  // L'ouvrage d'une case, sans son sens : « …_eo » couché, « …_n », « …_s », « …_e », « …_w » pour le bout d'un ponton.
  const isWork = (x, y) => works.has(decorAt(x, y).replace(/_(eo|n|s|e|w)$/, ""));
  const isBridge = (x, y) => decorAt(x, y).replace(/_eo$/, "") === "marsh_bridge";
  // Les ponts : les groupes de cases « marsh_bridge » qui se touchent par un côté.
  const seen = new Set(), bridges = [];
  marsh.decors.grille.forEach((row, y) => [...row].forEach((letter, x) => {
    if (!isBridge(x, y) || seen.has(`${x},${y}`)) return;
    const cells = [], queue = [[x, y]];
    seen.add(`${x},${y}`);
    while (queue.length) {
      const [cx, cy] = queue.pop();
      cells.push([cx, cy]);
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
        const nx = cx + dx, ny = cy + dy;
        if (isBridge(nx, ny) && !seen.has(`${nx},${ny}`)) { seen.add(`${nx},${ny}`); queue.push([nx, ny]); }
      }
    }
    const xs = cells.map((cell) => cell[0]), ys = cells.map((cell) => cell[1]);
    bridges.push({ x0: Math.min(...xs), y0: Math.min(...ys), x1: Math.max(...xs), y1: Math.max(...ys), cells: cells.length });
  }));
  const shaped = bridges.filter((bridge) => (bridge.x1 - bridge.x0) !== (bridge.y1 - bridge.y0));
  check("la carte a des ponts des deux sens", shaped.some((bridge) => bridge.x1 - bridge.x0 > bridge.y1 - bridge.y0)
    && shaped.some((bridge) => bridge.x1 - bridge.x0 < bridge.y1 - bridge.y0),
    `${bridges.length} ponts`);
  for (const bridge of shaped) {
    const eastWest = bridge.x1 - bridge.x0 > bridge.y1 - bridge.y0;
    const centreX = Math.round((bridge.x0 + bridge.x1) / 2), centreY = Math.round((bridge.y0 + bridge.y1) / 2);
    await page.goto(`${site.page}?x=${centreX}&y=${centreY}&z=3&pause=1&n=${Date.now()}`);
    await page.waitForFunction(() => window.__pret === true, null, { timeout: 15000 });
    const rails = await page.evaluate(({ x0, y0, x1, y1 }) => window.__demo.rendu.fixes
      .filter((fix) => /^marsh_bridge_rail/.test(fix.nom) && fix.x >= x0 - 0.01 && fix.x <= x1 + 1.01 && fix.y >= y0 - 0.01 && fix.y <= y1 + 1.01)
      .map((fix) => [fix.nom, +fix.x.toFixed(2), +fix.y.toFixed(2)]), bridge);
    const wrong = rails.filter(([name]) => /_eo$/.test(name) !== eastWest);
    const rectangle = bridge.cells === (bridge.x1 - bridge.x0 + 1) * (bridge.y1 - bridge.y0 + 1);
    // Une rambarde entre deux ouvrages. Debout en x + 0,1 : le bord ouest de sa case ; en x + 0,9 : le bord est.
    // Couchée en y + 0,12 : le bord nord de sa case ; en y + 1 : le bord sud de la case au-dessus.
    const between = rails.filter(([name, x, y]) => {
      if (/_eo$/.test(name)) {
        const cellX = Math.round(x), north = Math.abs(y - Math.floor(y) - 0.12) < 0.02, cellY = north ? Math.floor(y) : Math.round(y) - 1;
        return isWork(cellX, cellY) && isWork(cellX, north ? cellY - 1 : cellY + 1);
      }
      const cellX = Math.floor(x), cellY = Math.round(y) - 1, west = x - cellX < 0.5;
      return isWork(cellX, cellY) && isWork(west ? cellX - 1 : cellX + 1, cellY);
    });
    check(`pont ${bridge.x0},${bridge.y0}–${bridge.x1},${bridge.y1} ${eastWest ? "d'est en ouest" : "du nord au sud"}${rectangle ? "" : " (en escalier)"} : rambardes dans son sens, aucune entre deux ouvrages`,
      rails.length >= 2 && !wrong.length && !between.length,
      JSON.stringify({ rails: rails.length, wrong: wrong.slice(0, 3), between: between.slice(0, 3) }));
  }
  // Toutes les rambardes de la carte (le rendu pose la carte entière) : la case qu'elles bordent, côté dehors.
  await page.goto(`${site.page}?x=100&y=100&z=3&pause=1&n=${Date.now()}`);
  await page.waitForFunction(() => window.__pret === true, null, { timeout: 15000 });
  const facingLand = await page.evaluate(() => {
    const space = window.__demo.partie.espaces[window.__demo.partie.espace];
    const walkable = (x, y) => {
      const cell = space.cases[y * space.l + x];
      return !!cell && !cell.bloque && cell.type !== "eau_calme" && cell.type !== "eau_profonde";
    };
    return window.__demo.rendu.fixes.filter((fix) => /_rail/.test(fix.nom)).map((fix) => {
      // Couchée (« _eo ») : en y + 0,12 le bord nord de sa case, en y + 1 le bord sud. Debout : en x + 0,1 le bord ouest,
      // en x + 0,9 le bord est (pose.js).
      if (/_eo$/.test(fix.nom)) {
        const north = Math.abs(fix.y - Math.floor(fix.y) - 0.12) < 0.02, cellX = Math.round(fix.x);
        const cellY = north ? Math.floor(fix.y) : Math.round(fix.y) - 1;
        return [fix.nom, cellX, north ? cellY - 1 : cellY + 1];
      }
      const cellX = Math.floor(fix.x), cellY = Math.round(fix.y) - 1, west = fix.x - cellX < 0.5;
      return [fix.nom, west ? cellX - 1 : cellX + 1, cellY];
    }).filter(([, x, y]) => walkable(x, y));
  });
  check("aucune rambarde ne barre un chemin", facingLand.length === 0, `${facingLand.length} face à une case praticable, dont ${JSON.stringify(facingLand.slice(0, 4))}`);
  // D23 (Rodolphe : « c'est pas logique d'avoir juste la corde et que ce soit pas tenu ») : les pontons sont des
  // planches nues, aucune corde ne pend nulle part.
  const ropes = await page.evaluate(() => window.__demo.rendu.fixes.filter((fix) => /^marsh_pier_rail/.test(fix.nom)).length);
  check("aucune corde sur les pontons", ropes === 0, `${ropes} rambardes de corde`);
  return { ok: steps.every((line) => line.startsWith("ok")), steps };
}
