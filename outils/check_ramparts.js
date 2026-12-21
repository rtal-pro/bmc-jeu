// Contrôle de la porte témoin du marais (lot 5, D25) : le front sud est posé (courtine, tours, porte, pont de pierre) ;
// le héros passe la porte du Marais à pied, du pont à la rue de la ville, par le passage ; une tour dont le pied sort
// de la vue reste dessinée, son image et son reflet (la fenêtre des décors, src/rendu/monde.js). Puis le reste de
// l'enceinte (tâche 34) : les dessus de mur relevés, les colonnes vues de la ville, une tour par coin (D29). Enfin
// les trois autres portes (tâche 35) : leurs tours, la porte du nord, la traversée à pied, la fenêtre.
// Usage : node outils/run_page.cjs outils/check_ramparts.js 2 1180 820
//         CAPTURES=dossier node outils/run_page.cjs …   → les captures du front, de jour et de nuit, et du passage.
async (page, site) => {
  const steps = [];
  const check = (label, ok, detail = "") => steps.push(`${ok ? "ok    " : "ÉCHEC "} ${label}${detail ? ` : ${detail}` : ""}`);
  const errors = [];
  page.on("pageerror", (error) => errors.push(String(error)));
  const captures = process.env.CAPTURES;
  const shot = async (name) => { if (captures) await page.screenshot({ path: `${captures}/${name}.png` }); };
  const go = async (x, y, hour) => {
    await page.goto(`${site.page}?x=${x}&y=${y}&h=${hour}&pause=1&n=${Date.now()}`);
    await page.waitForFunction(() => window.__pret === true, null, { timeout: 30000 });
    await page.evaluate(() => window.__demo.avance(2));
  };
  const hero = () => page.evaluate(() => ({ x: window.__demo.partie.heros.x, y: window.__demo.partie.heros.y }));
  // Les dessins posés dans l'image suivante : rendu.poser, observé le temps d'une image.
  const drawn = () => page.evaluate(() => {
    const rendu = window.__demo.rendu, names = new Set(), poser = rendu.poser;
    rendu.poser = function (lot, s) { names.add(s.nom); return poser.call(this, lot, s); };
    window.__demo.avance(1);
    rendu.poser = poser;
    return [...names];
  });

  // 1. Le front sud vu du fossé, le héros au bout sud du pont de pierre.
  await go(101, 131, 15.5);
  // Le front sud seul (son rang 125, ses tours au pied dans le fossé) : depuis la tâche 34, toute l'enceinte est posée.
  const front = await page.evaluate(() => window.__demo.rendu.fixes
    .filter((fix) => /^marsh_(tower|gate|curtain|stone_bridge)/.test(fix.nom) && fix.y > 124.5 && fix.y < 132)
    .map((fix) => fix.nom));
  const count = (pattern) => front.filter((name) => pattern.test(name)).length;
  // Une tour par coin (D29) : les angles du front sud n'ont plus de tour, ses deux bouts finissent en colonnes d'angle.
  check("le front sud est posé", count(/^marsh_curtain_/) >= 40 && count(/^marsh_tower_gate(_2)?$/) === 2
    && count(/^marsh_tower_corner$/) === 0 && count(/^marsh_curtain_(end|turn)_[ew]$/) === 4
    && count(/^marsh_gate_south$/) === 1 && count(/^marsh_stone_bridge_rail$/) >= 4,
    `${count(/^marsh_curtain_/)} colonnes dont ${count(/^marsh_curtain_(end|turn)_[ew]$/)} d'angle, `
    + `${count(/^marsh_tower_/)} tours, ${count(/^marsh_gate_south$/)} porte, ${count(/^marsh_stone_bridge_rail$/)} parapets`);
  await shot("front-sud");

  // 2. Le héros passe la porte : du pont à la rue, quatre cases au nord du mur, par le passage (x de 100 à 104).
  const target = await page.evaluate(() => window.__demo.goTo(101, 118));
  const path = [await hero()];
  const shotsAt = { 127: "passage-pont", 125: "passage-arche", 122: "passage-rue" };
  for (let i = 0; i < 120 && path[path.length - 1].y > 118.2; i++) {
    await page.evaluate(() => window.__demo.avance(3));
    const where = await hero();
    for (const [row, name] of Object.entries(shotsAt)) {
      if (where.y <= Number(row) + 0.5 && path[path.length - 1].y > Number(row) + 0.5) await shot(name);
    }
    path.push(where);
  }
  const last = path[path.length - 1];
  const strayed = path.filter((where) => where.y < 126.5 && where.y > 121 && (where.x < 99.9 || where.x > 104.1));
  check("le héros passe la porte du sud", target && last.y <= 118.5 && !strayed.length,
    `arrivé en (${last.x.toFixed(1)}, ${last.y.toFixed(1)}) en ${path.length - 1} relevés${strayed.length ? `, ${strayed.length} hors du passage` : ""}`);

  // 2 bis. Dans la rue de la porte, la porte couvre le héros : elle s'ouvre autour de lui (la percée, D26) ; sur le pont,
  // devant elle, et loin derrière elle, rien ne s'ouvre.
  const opened = async (x, y) => {
    await go(x, y, 15.5);
    return page.evaluate(() => Boolean(window.__demo.rendu.percee));
  };
  const street = await opened(101, 122), bridge = await opened(101, 131), square = await opened(101, 111);
  check("la porte s'ouvre autour du héros qu'elle cache", street && !bridge && !square,
    `rue ${street ? "ouverte" : "fermée"}, pont ${bridge ? "ouvert" : "fermé"}, place ${square ? "ouverte" : "fermée"}`);
  await go(101, 122, 15.5);
  await shot("percee-rue");

  // 3. Une tour dont le pied est sous le bas de la vue : son haut se voit, elle est dessinée.
  await go(101, 111, 15.5);
  const names = await drawn();
  check("une tour au pied hors de la vue reste dessinée", names.includes("marsh_tower_gate"),
    `${names.filter((name) => /^marsh_(tower|gate)/.test(name)).join(", ") || "aucune tour"}`);
  await shot("tours-hautes");

  // 4. La nuit sur le front sud.
  await go(101, 131, 22.5);
  await shot("front-sud-nuit");

  // 5. Le reste de l'enceinte (lot 5, tâche 34) : les dessus de mur relevés de 3 cases, sans ombre portée, ceux du
  // fossé retournés à l'est de la ville (le mur de l'est est le miroir de celui de l'ouest) ; les colonnes vues de la
  // ville et les tours des coins posées (une par coin, D29). Captures : un angle de redan, le mur du nord, l'angle sud-ouest.
  await go(72, 86, 15.5);
  const walls = await page.evaluate(() => window.__demo.rendu.fixes
    .filter((fix) => /^marsh_(wall_top|curtain_inner|curtain_(end|turn)|tower_corner)/.test(fix.nom))
    .map((fix) => ({ nom: fix.nom, x: fix.x, haut: fix.haut, ombre: fix.ombre, miroir: fix.miroir })));
  const tops = walls.filter((fix) => fix.nom.startsWith("marsh_wall_top_"));
  const moatTops = tops.filter((fix) => fix.nom === "marsh_wall_top_moat");
  const wrongSide = moatTops.filter((fix) => fix.miroir !== fix.x > 100);
  check("les dessus de mur sont relevés de 3 cases, sans ombre, retournés à l'est",
    tops.length >= 100 && tops.every((fix) => fix.haut === 3 && fix.ombre === false) && moatTops.length >= 40 && !wrongSide.length,
    `${tops.length} dessus, ${moatTops.length} côté fossé, ${wrongSide.length} du mauvais côté`);
  const posed = (pattern) => walls.filter((fix) => pattern.test(fix.nom)).length;
  check("les colonnes du dedans et les tours des angles sont posées",
    posed(/^marsh_curtain_inner_/) >= 40 && posed(/^marsh_tower_corner(_2)?$/) === 4,       // une tour par coin (D29)
    `${posed(/^marsh_curtain_inner_/)} colonnes du dedans, ${posed(/^marsh_tower_corner(_2)?$/)} tours d'angle`);
  await shot("angle-redan");
  await go(90, 80, 15.5);
  await shot("mur-nord");
  await go(78, 114, 15.5);
  await shot("angle-sud-ouest");

  // 6. Les trois autres portes (tâche 35) : leurs tours et la porte du nord posées ; le héros les passe à pied, du
  // dehors à la ville, sans sortir de leur passage ; caché par la tour du sud d'une porte de l'ouest ou de l'est, ou
  // par le haut de la porte du nord, il se voit par la fenêtre (D26). Captures : chaque porte, du dehors et du dedans.
  const gateParts = await page.evaluate(() => window.__demo.rendu.fixes
    .filter((fix) => /^marsh_(tower_gate|gate_north)/.test(fix.nom)).map((fix) => fix.nom));
  // Une tour de porte au pied sur le pavé (la porte du nord) a son dessin sans vase (relecture du lot 5, D29).
  const gateTowers = gateParts.filter((name) => /^marsh_tower_gate(_dry)?(_2)?$/.test(name));
  check("les huit tours de porte et la porte du nord sont posées",
    gateTowers.length === 8 && gateParts.filter((name) => name === "marsh_gate_north").length === 1,
    `${gateTowers.length} tours de porte, dont ${gateTowers.filter((name) => name.includes("_dry")).length} au pied sec, `
    + `${gateParts.filter((name) => name === "marsh_gate_north").length} porte du nord`);
  const gates = [
    { name: "ouest", label: "de l'ouest", from: [61, 98], to: [71, 98], passage: (where) => where.x < 64 || where.x > 68 || (where.y > 96.6 && where.y < 101.4), hidden: [66, 99] },
    { name: "est", label: "de l'est", from: [138, 101], to: [128, 101], passage: (where) => where.x < 132 || where.x > 136 || (where.y > 99.6 && where.y < 104.4), hidden: [134, 102] },
    { name: "nord", label: "du nord", from: [104, 70], to: [104, 83], passage: (where) => where.y < 74 || where.y > 79 || (where.x > 103.6 && where.x < 106.4), hidden: [104, 74] },
  ];
  for (const gate of gates) {
    await go(gate.from[0], gate.from[1], 15.5);
    await shot(`porte-${gate.name}-dehors`);
    const reached = await page.evaluate(([x, y]) => window.__demo.goTo(x, y), gate.to);
    const walk = [await hero()];
    const arrived = (where) => Math.abs(where.x - gate.to[0]) < 0.6 && Math.abs(where.y - gate.to[1]) < 0.6;
    for (let i = 0; i < 160 && !arrived(walk[walk.length - 1]); i++) {
      await page.evaluate(() => window.__demo.avance(3));
      walk.push(await hero());
    }
    const end = walk[walk.length - 1], outside = walk.filter((where) => !gate.passage(where));
    check(`le héros passe la porte ${gate.label}`,
      reached && arrived(end) && !outside.length,
      `arrivé en (${end.x.toFixed(1)}, ${end.y.toFixed(1)}) en ${walk.length - 1} relevés${outside.length ? `, ${outside.length} hors du passage` : ""}`);
    await shot(`porte-${gate.name}-ville`);
    const open = await opened(gate.hidden[0], gate.hidden[1]);
    check(`caché par la porte ${gate.label}, le héros se voit`, open,
      `en (${gate.hidden[0]}, ${gate.hidden[1]}) : fenêtre ${open ? "ouverte" : "fermée"}`);
    await shot(`porte-${gate.name}-percee`);
  }

  check("la page ne lève aucune erreur", !errors.length, errors.slice(0, 3).join(" | "));
  return { ok: steps.every((step) => step.startsWith("ok")), steps };
}
