// Toute l'équipe tombée face à une bestiole sauvage (D116) : la scène livrée passe une fois, Quinquin arrive au refuge, son équipe est soignée, pas
// les autres bestioles, et rien ne se perd ; la passer soigne aussi ; les touches n'atteignent pas le jeu ; un duel perdu ne l'ouvre pas.
// Usage : node outils/run_page.cjs outils/check_defeat.js
// SHOTS=<dossier> : des captures de la scène, sur ordinateur et téléphone.
async (page, site) => {
  const problems = [], errors = [], check = (ok, text) => ok || problems.push(text);
  page.on("pageerror", (error) => errors.push(error.message));
  const shot = (name) => process.env.SHOTS && page.screenshot({ path: site.path.join(process.env.SHOTS, `defaite_${name}.png`) });
  await page.goto(`${site.page}?sac=neuf&carte=marsh&outils=tous`);
  await page.waitForFunction(() => window.__pret === true, null, { timeout: 90000 });
  await page.evaluate(() => new MutationObserver(() => {
    const game = document.querySelector("#fight iframe")?.game;
    if (!game || game.watched) return;
    const { rested } = game;
    game.watched = true;
    game.rested = (friend) => { window.__friend = friend; rested(friend); };
  }).observe(document.getElementById("fight"), { childList: true, subtree: true }));
  // Le starter est déjà K.-O. ; la deuxième se bat ; la troisième, blessée, est au refuge.
  const start = (duel) => page.evaluate((isDuel) => {
    const demo = window.__demo, { profile, partie: game, wildlife } = demo, hero = game.heros;
    profile.creatures = [["BMC-003", 0], ["BMC-190", 100], ["BMC-017", 40]].map(([code, left], index) => ({ id: index + 1, code, level: 5, xp: 7,
      trust: 50, ...left < 100 ? { hurt: { left, at: profile.clock, down: !left } } : {}, ailments: left ? [] : ["Poison"] }));
    Object.assign(profile, { team: [1, 2], starter: 1, bricks: 33 });
    window.__result = null;
    if (isDuel) {
      const foe = { kind: { code: "BMC-001", name: "Marmotte d’eau" }, x: hero.x, y: hero.y, forme: 100, duel: { first: 1 } };
      return demo.fight.open(foe, (result) => { window.__result = result; });
    }
    const actor = wildlife.invite(0, [[hero.x, hero.y + 1]], false);
    demo.avance(60);
    demo.meeting.open(actor);
  }, duel);
  async function lose() {
    const frame = await (await page.waitForSelector("#fight iframe", { state: "attached" })).contentFrame();
    await frame.waitForSelector("#passer:not([hidden])", { timeout: 30000 });
    await frame.click("#passer");
    await frame.waitForSelector("#attaquer", { state: "visible", timeout: 30000 });
    for (let turn = 0; turn < 8; turn++) {
      await page.evaluate(() => { window.__friend.forme = 1; });
      await frame.click("#attaquer");
      await page.waitForTimeout(600);
      await frame.click("#passerTour");
      await frame.waitForFunction(() => document.querySelector("#terrain.termine") || document.getElementById("attaquer").offsetParent,
        null, { timeout: 30000 });
      if (await frame.evaluate(() => !!document.querySelector("#terrain.termine"))) return;
    }
    problems.push("le combat ne finit pas");
  }
  const state = () => page.evaluate(() => {
    const { profile, partie: game, fight, meeting } = window.__demo;
    return { forme: profile.creatures.map((one) => one.hurt ? Math.round(one.hurt.left) : 100).join(),
      ailments: profile.creatures.flatMap((one) => one.ailments ?? []).length, xp: profile.creatures.map((one) => one.xp).join(),
      bricks: profile.bricks, space: game.espace === game.espaceDe["refuge-bas"], open: fight.isOpen() || meeting.isOpen() };
  });
  const healed = (now, name) => check(
    now.forme === "100,100,40" && !now.ailments && now.xp === "7,7,7" && now.bricks === 33 && now.space && !now.open, `${name} : ${JSON.stringify(now)}`);
  const scene = page.locator(".bmc-refuge"), gold = scene.locator(".refuge-actions button:not(.secondary)");

  await start(false);
  await page.click('#meeting [data-id="fight"]');
  await lose();
  await page.waitForSelector("#bmc-defaite", { timeout: 20000 });
  const clock = await page.evaluate(() => window.__demo.profile.clock);
  check(/Silurne/.test(await page.locator("#bmc-defaite .parole").textContent()), "ce n'est pas la dernière tombée");
  await page.waitForTimeout(2600);
  await shot("berge");
  await page.keyboard.press("KeyI");
  await scene.waitFor({ timeout: 10000 });
  await gold.waitFor({ timeout: 8000 });
  check(await scene.locator(".refuge-card").count() === 2, "ses deux bestioles ne sont pas là");
  check(await scene.evaluate((root) => [...root.querySelectorAll(".refuge-card img")].every((one) => one.naturalWidth)), "une bestiole n'a pas d'image");
  await page.keyboard.press("KeyI");
  await page.keyboard.press("KeyE");                                // Continuer
  const size = page.viewportSize();
  for (const [width, height] of [[1000, 620], [844, 390], [390, 800]]) {
    await page.setViewportSize({ width, height });
    await page.waitForTimeout(150);
    const out = await scene.evaluate((root) => [...root.querySelectorAll("button, canvas, .refuge-dialogue, .refuge-panel")].filter((one) => {
      const { left, right, top, bottom } = one.getBoundingClientRect();
      return one.offsetParent && (left < 0 || top < 0 || right > innerWidth || bottom > innerHeight);
    }).map((one) => one.className || one.textContent || one.tagName));
    check(!out.length, `${width} × ${height} : hors de l'écran ${out}`);
    await shot(`soin_${width}`);
  }
  await page.setViewportSize(size);
  await scene.getByText("Reprendre l’aventure").waitFor({ timeout: 10000 });
  check(await page.evaluate(() => window.__demo.profile.clock) === clock, "la partie avance pendant la scène");
  await shot("fin");
  await page.keyboard.press("Enter");
  await scene.waitFor({ state: "detached", timeout: 4000 });
  healed(await state(), "après la scène");
  check(await page.evaluate(() => !window.__demo.satchel.isOpen() && document.getElementById("mapReturn").hidden),
    "le sac ou le retour à la carte s'est ouvert");
  await page.waitForFunction((before) => window.__demo.profile.clock > before, clock, { timeout: 4000 }).catch(() => problems.push("la partie ne repart pas"));
  await page.waitForTimeout(400);
  await shot("refuge");

  await start(false);                                               // tout passer
  await page.click('#meeting [data-id="fight"]');
  await lose();
  await page.click("#bmc-defaite button", { timeout: 20000 });
  await gold.click({ timeout: 8000 });
  await scene.getByText("Passer l’animation").click();
  await gold.click({ timeout: 8000 });
  await scene.waitFor({ state: "detached", timeout: 4000 });
  healed(await state(), "scène passée");

  await start(true);                                                // un duel : le retour à la carte, comme avant
  await lose();
  await page.waitForFunction(() => window.__result, null, { timeout: 20000 });
  check(await page.evaluate(() => window.__result) === "lost" && !await page.locator("#bmc-defaite, .bmc-refuge").count(), "un duel perdu ouvre la scène");
  return { ok: !problems.length && !errors.length, problems, errors };
}
