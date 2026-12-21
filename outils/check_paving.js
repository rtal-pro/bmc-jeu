// Contrôle de la ville pavée (lot 5, tâche 36) : le pavé herbu borde le talus au pied des murs (art/maps/soils.py), le
// moteur sème ses touffes au hasard de la case (le semis, src/rendu/pose.js), environ 4 cases sur 10 ; son second rang,
// plus léger (tâche 41), 2 sur 10 ; leurs carreaux, posés par-dessus la cour (leur humeur, D20), se jugent sur la capture.
// Usage : node outils/run_page.cjs outils/check_paving.js 2 1180 820
//         CAPTURES=dossier node outils/run_page.cjs …   → la rue au pied du mur, dans l'angle nord-ouest de la ville.
async (page, site) => {
  const steps = [];
  const check = (label, ok, detail = "") => steps.push(`${ok ? "ok    " : "ÉCHEC "} ${label}${detail ? ` : ${detail}` : ""}`);
  const errors = [];
  page.on("pageerror", (error) => errors.push(String(error)));
  const captures = process.env.CAPTURES;
  await page.goto(`${site.page}?x=82&y=84&h=15.5&pause=1&n=${Date.now()}`);
  await page.waitForFunction(() => window.__pret === true, null, { timeout: 30000 });
  await page.evaluate(() => window.__demo.avance(2));

  // 1. Le sol : les cases de pavé herbu de la carte, de ses deux rangs, et celles où l'on marche.
  const ground = await page.evaluate(() => {
    const space = window.__demo.partie.espaces[window.__demo.partie.espace];
    const count = (sol) => {
      const cells = space.cases.filter((cell) => cell.sol === sol);
      return { all: cells.length, open: cells.filter((cell) => !cell.bloque && !cell.decor).length };
    };
    return { first: count("marsh_weedy_yard"), second: count("marsh_weedy_yard_light") };
  });
  check("le pavé herbu est posé", ground.first.all >= 100, `${ground.first.all} cases, ${ground.first.open} libres`);
  check("son second rang est posé (tâche 41)", ground.second.all >= 100, `${ground.second.all} cases, ${ground.second.open} libres`);

  // 2. Le semis : une touffe sur environ 4 cases libres du premier rang (p = 0,4), 2 du second (p = 0,2).
  const tufts = await page.evaluate(() => window.__demo.rendu.fixes.filter((fix) => /^marsh_joint_grass_[ab]$/.test(fix.nom)).length);
  const expected = 0.4 * ground.first.open + 0.2 * ground.second.open;
  check("les touffes sont semées", tufts >= 0.5 * expected && tufts <= 1.5 * expected,
    `${tufts} touffes pour ${ground.first.open} + ${ground.second.open} cases libres (attendu ${Math.round(expected)})`);

  // 3. Dans l'image : les touffes sont dessinées. Le sol est dessiné en un seul lot (src/rendu/monde.js, lotSol), pas
  // pièce par pièce : ses carreaux se jugent sur la capture.
  const names = await page.evaluate(() => {
    const rendu = window.__demo.rendu, seen = new Set(), poser = rendu.poser;
    rendu.poser = function (lot, s) { seen.add(s.nom); return poser.call(this, lot, s); };
    window.__demo.avance(1);
    rendu.poser = poser;
    return [...seen];
  });
  const sown = names.filter((name) => name.startsWith("marsh_joint_grass_")).length;
  check("l'image dessine les touffes", sown >= 1, `${sown} sortes de touffes`);
  if (captures) await page.screenshot({ path: `${captures}/pave-herbe.png` });
  check("aucune erreur de page", !errors.length, errors.slice(0, 3).join(" | "));
  return { ok: steps.every((step) => step.startsWith("ok")), steps };
}
