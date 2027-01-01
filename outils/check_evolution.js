// L'évolution dans la fiche du bestiaire (D48, D113), par les vrais boutons : chaque bestiole de départ joue sa cinématique, entière ou passée par
// « Passer » ou Échap, sans fermer le sac ; les autres gardent leur animation ; l'espèce change une seule fois, le niveau et le numéro restent, et la forme
// suivante attend son niveau.
// Usage : node outils/run_page.cjs outils/check_evolution.js
// SHOTS=<dossier> : des captures des quatre cinématiques, et sur téléphone.
async (page, site) => {
  const problems = [], errors = [], check = (ok, text) => ok || problems.push(text);
  page.on("pageerror", (error) => errors.push(error.message));
  await page.goto(`${site.page}?sac=neuf&carte=quinquin-bas&x=5&y=4&h=10`);
  await page.waitForFunction(() => window.__pret === true, null, { timeout: 90000 });
  const PAIRS = [["BMC-001", "BMC-144", "all"], ["BMC-002", "BMC-146", "button"], ["BMC-003", "BMC-148", "Escape"], ["BMC-004", "BMC-150", "button"], ["BMC-005", null, "old"]];
  const shot = (name) => process.env.SHOTS && page.screenshot({ path: site.path.join(process.env.SHOTS, `evolution_${name}.png`) });
  for (const [from, to, way] of PAIRS) {
    await page.evaluate((code) => {
      const { profile, satchel } = window.__demo;
      Object.assign(profile, { creatures: [{ id: 1, code, level: 30, xp: 5, trust: 50 }], team: [1], starter: 1 });
      satchel.toggle(true);
    }, from);
    const frame = await (await page.waitForSelector('iframe[title="Le sac de Quinquin"]')).contentFrame();
    await frame.getByText("Bestiaire", { exact: true }).first().click();
    await frame.locator(`[data-n="${Number(from.slice(4))}"]:visible`).first().click();
    await frame.locator('[data-volet="evo"]').click();
    await frame.locator('[data-sur="oui"]').click();
    await frame.locator("[data-mue]").click();
    const movie = frame.locator(".bmc-evolution-v02");
    if (way === "old") check(await movie.count() === 0, `${from} : une cinématique qui n'est pas la sienne`);
    else {
      await movie.waitFor({ timeout: 4000 }).catch(() => problems.push(`${from} : pas de cinématique`));
      if (process.env.SHOTS) await page.waitForTimeout(3300);
      await shot(`${from}_a`);
      if (way === "all") await page.waitForTimeout(process.env.SHOTS ? 2400 : 5600);
      await shot(`${from}_b`);
      if (way === "button") await movie.locator("button").click();
      if (way === "Escape") await page.keyboard.press("Escape");
    }
    await frame.waitForFunction(() => !document.querySelector(".bmc-evolution-v02, #b-fiche.mue"), null, { timeout: 9000 }).catch(() => problems.push(`${from} : l'évolution ne finit pas`));
    check(await page.locator('iframe[title="Le sac de Quinquin"]').count() === 1, `${from} : le sac s'est fermé`);
    const [one, ...others] = await page.evaluate(() => window.__demo.profile.creatures);
    check(!others.length && one.id === 1 && one.level === 30 && one.xp === 5 && (to ? one.code === to : one.code !== from), `${from} : ${JSON.stringify([one, ...others])}`);
    check(await frame.locator('[data-sur="oui"]').count() === 0, `${from} : la forme suivante est offerte dès le niveau 30`);
    await shot(`${from}_c`);
    await page.evaluate(() => window.__demo.satchel.toggle(false));
  }
  return { ok: !problems.length && !errors.length, problems, errors };
}
