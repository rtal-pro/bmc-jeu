// Une attaque apprise en gagnant un niveau (D52, D114), après de vrais combats : équipée au clavier à la place d'une autre, reportée, l'ultime ;
// ce qui est choisi est gardé, ce qui est reporté reste marqué nouveau, et le combat ne se ferme qu'après la fiche. Deux attaques d'un coup
// n'arrivent pas : une victoire donne au plus 280 XP, et leurs niveaux sont trop écartés.
// Usage : node outils/run_page.cjs outils/check_skills.js
// SHOTS=<dossier> : des captures de la fiche, sur ordinateur et téléphone.
async (page, site) => {
  const problems = [], errors = [], seen = {}, check = (ok, text) => ok || problems.push(text);
  page.on("pageerror", (error) => errors.push(error.message));
  await page.goto(`${site.page}?sac=neuf&carte=marsh`);
  await page.waitForFunction(() => window.__pret === true, null, { timeout: 90000 });
  await page.evaluate(() => new MutationObserver(() => {
    const game = document.querySelector("#fight iframe")?.game;
    if (!game || game.watched) return;
    const { rested, tired } = game;
    window.__sides = [];
    game.watched = true;
    game.rested = (friend) => { window.__sides[0] = friend; rested(friend); };
    game.tired = (rival) => { window.__sides[1] = rival; tired(rival); };
  }).observe(document.getElementById("fight"), { childList: true, subtree: true }));
  const shot = (name) => process.env.SHOTS && page.screenshot({ path: site.path.join(process.env.SHOTS, `skill_${name}.png`) });
  const record = () => page.evaluate(() => window.__demo.profile.creatures[0]);
  // Un duel gagné au premier coup, contre une bestiole assez forte pour faire monter la sienne ; rend la fiche affichée.
  async function win(level, xp, foe) {
    await page.evaluate(({ level, xp, foe }) => {
      const demo = window.__demo, hero = demo.partie.heros;
      Object.assign(demo.profile, { creatures: [{ id: 1, code: "BMC-003", level, xp, trust: 50 }], team: [1], starter: 1 });
      window.__result = null;
      const duel = { first: 0, name: "Essai", level: foe, place: "bois" }, kind = { code: "BMC-001", name: "Marmotte d’eau" };
      demo.fight.open({ kind, x: hero.x, y: hero.y, forme: 100, duel }, (result) => { window.__result = result; });
    }, { level, xp, foe });
    const frame = await (await page.waitForSelector("#fight iframe", { state: "attached" })).contentFrame();
    await frame.waitForSelector("#passer:not([hidden])", { timeout: 30000 });
    await frame.click("#passer");
    await frame.waitForSelector("#attaquer", { state: "visible", timeout: 30000 });
    for (let turn = 0; turn < 8; turn++) {
      await page.evaluate(() => {
        window.__sides[1].forme = 1;
        window.__sides[0].forme = window.__sides[0].formeMax;
      });
      await frame.click("#attaquer");
      await page.waitForTimeout(600);
      await frame.click("#coups button:not([disabled]):not([hidden])");
      await frame.waitForFunction(() => document.querySelector("#terrain.termine") || document.getElementById("attaquer").offsetParent,
        null, { timeout: 30000 });
      if (await frame.evaluate(() => !!document.querySelector("#terrain.termine"))) break;
    }
    const outcome = await frame.evaluate(() => document.getElementById("recit").textContent).catch(() => "");
    await frame.waitForSelector("#bmcLearn[open]", { timeout: 15000 }).catch(() => { throw new Error(`pas de fiche au niveau ${level} : ${outcome}`); });
    return frame;
  }
  const title = (frame) => frame.locator("#bmcTitle").textContent();
  async function left(name) {
    await page.waitForFunction(() => window.__result, null, { timeout: 15000 }).catch(() => problems.push(`${name} : le combat ne se ferme pas`));
    await page.waitForSelector("#fight iframe", { state: "detached", timeout: 15000 });   // l'ancien combat est vraiment parti
  }

  // Niveau 10 : équipée au clavier, à la place de la troisième.
  let frame = await win(9, 259, 9);
  seen.learnt = await title(frame);
  await page.waitForTimeout(2500);
  check(!await page.evaluate(() => window.__result), "le combat se ferme pendant la fiche");
  const size = page.viewportSize();
  for (const [width, height] of [[1000, 620], [844, 390], [390, 800]]) {
    await page.setViewportSize({ width, height });
    await page.waitForTimeout(150);
    const out = await frame.evaluate(() => [...document.querySelectorAll("#bmcLearn, #bmcLearn button")].filter((one) => {
      const { left: x, right, top, bottom } = one.getBoundingClientRect();
      return x < 0 || top < 0 || right > innerWidth || bottom > innerHeight;
    }).map((one) => one.textContent.slice(0, 20)));
    check(!out.length, `${width} × ${height} : hors de l'écran ${out}`);
    await shot(`fiche_${width}`);
  }
  await page.setViewportSize(size);
  await frame.locator("#bmcLearn .gold").focus();
  await page.keyboard.press("Enter");
  check(/remplacer/.test(await title(frame)), "Équiper ne demande pas quoi remplacer");
  await shot("remplacer");
  await frame.locator("#bmcLearn .moves button").nth(2).click();
  await shot("confirmer");
  await frame.locator("#bmcLearn .gold").click();
  await left("équipée");
  let one = await record();
  check(one.spells?.length === 4 && one.spells[2] === 6 && !one.fresh?.includes(6), `équipée : ${JSON.stringify(one)}`);

  // Reportée avec Échap : rien ne change, elle reste marquée nouvelle.
  frame = await win(2, 119, 3);
  seen.postponed = await title(frame);
  await page.keyboard.press("Escape");
  await left("reportée");
  one = await record();
  check(one.fresh?.length === 1 && !one.spells?.length, `reportée : ${JSON.stringify(one)}`);

  // L'ultime a sa place à elle : rien à remplacer.
  frame = await win(49, 1e9, 50);
  seen.ultimate = await title(frame);
  check(await frame.locator("#bmcLearn .actions button").count() === 1, "l'ultime demande quoi remplacer");
  await frame.locator("#bmcLearn .gold").click();
  await left("ultime");
  return { ok: !problems.length && !errors.length, problems, errors, seen };
}
