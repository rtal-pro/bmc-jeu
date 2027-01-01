// Le défi d'Émile (D112), joué par les vrais boutons : une mauvaise réponse se retente ; les trois énigmes réussies restent acquises ; un duel perdu ne donne
// rien et se rejoue sans les énigmes ; gagné, Samarou est à Quinquin, celui du duel, une seule fois, et c'est enregistré ; équipe pleine, il part au
// refuge ; le jeu attend dessous ; le clavier suffit ; rien ne sort de l'écran, téléphone couché compris.
// Usage : node outils/run_page.cjs outils/check_challenge.js
// SHOTS=<dossier> : des captures de la scène, du duel, de la fiche du bestiaire.
async (page, site) => {
  const problems = [], errors = [], check = (ok, text) => ok || problems.push(text);
  const ANSWERS = ["Le vent", "L’ombre", "Un écho"], CODE = "BMC-191", LEVEL = 8;
  page.on("pageerror", (error) => errors.push(error.message));
  page.on("console", (message) => message.type() === "error" && errors.push(message.text()));
  await page.goto(`${site.page}?sac=neuf&carte=grand_arbre-bas&x=8&y=6&h=10`);
  await page.waitForFunction(() => window.__pret === true, null, { timeout: 90000 });
  const scene = page.locator(".bmc-emile"), button = (text) => scene.locator(".actions button", { hasText: text });
  const shot = (name) => process.env.SHOTS && page.screenshot({ path: site.path.join(process.env.SHOTS, `emile_${name}.png`), timeout: 60000 });
  const talk = async () => {
    await page.evaluate(() => {
      const demo = window.__demo, game = demo.partie, one = game.pnjs.find((other) => other.id === "emile");
      Object.assign(game.heros, { x: one.x, y: one.y + 1, etage: one.etage, etagePrec: one.etage, dir: 1, mouv: null });
      demo.avance(1, null, true);
    });
    await scene.waitFor({ timeout: 5000 });
  };
  const closed = () => page.waitForFunction(() => !document.querySelector(".bmc-emile"), null, { timeout: 4000 });
  const samarous = () => page.evaluate((code) => window.__demo.profile.creatures.filter((one) => one.code === code).map(({ id, level }) => ({ level, team: window.__demo.profile.team.includes(id) })), CODE);
  const told = () => page.evaluate(() => window.__demo.profile.story.told.filter((mark) => mark.startsWith("emile-")).join());
  // Six bestioles : Samarou n'aura pas de place dans l'équipe.
  await page.evaluate(() => {
    const { profile } = window.__demo, codes = ["BMC-003", "BMC-005", "BMC-011", "BMC-013", "BMC-016", "BMC-020"];
    profile.creatures = codes.map((code, index) => ({ id: index + 1, code, level: 9, xp: 0, trust: 50, hurt: { left: 10, at: profile.clock, down: !index } }));
    Object.assign(profile, { team: [1, 2, 3, 4, 5, 6], starter: 1 });
  });

  await talk();
  const clock = () => page.evaluate(() => window.__demo.profile.clock), before = await clock();
  const size = page.viewportSize();
  const inside = async (name) => {
    for (const [width, height] of [[1000, 620], [915, 412], [740, 340], [390, 800], [360, 640]]) {
      await page.setViewportSize({ width, height });
      const out = await page.evaluate(() => [...document.querySelectorAll(".bmc-emile :is(button, canvas, .dialogue, .panel)")].filter((one) => {
        const { left, right, top, bottom } = one.getBoundingClientRect();
        return left < 0 || top < 0 || right > innerWidth || bottom > innerHeight;
      }).map((one) => one.className || one.textContent || one.tagName));
      check(!out.length, `${name}, ${width} × ${height} : hors de l'écran ${out}`);
      await shot(`${name}_${width}`);
    }
    await page.setViewportSize(size);
  };
  await inside("accueil");
  await page.keyboard.press("KeyE");
  await inside("enigme");
  await scene.locator(".actions button").filter({ hasNotText: ANSWERS[0] }).first().click();
  check(await button("Réessayer").count() === 1, "une mauvaise réponse ne se retente pas");
  await page.keyboard.press("Enter");
  for (const answer of ANSWERS) {
    for (let i = 0; i < 4 && (await page.evaluate(() => document.activeElement.matches("button") && document.activeElement.textContent)) !== answer; i++) await page.keyboard.press("ArrowDown");
    await page.keyboard.press("Enter");
    await page.keyboard.press("Space");
  }
  await button("Lancer le combat").waitFor({ timeout: 3000 });
  check(await told() === "emile-enigmes", `les énigmes ne sont pas gardées : ${await told()}`);
  check(await clock() - before < 60, "le jeu a avancé pendant la scène");
  await page.keyboard.press("Escape");
  await closed();

  // Le combat montre ses deux bestioles à la partie : on les garde pour n'en laisser qu'une debout.
  await page.evaluate(() => new MutationObserver(() => {
    const game = document.querySelector("#fight iframe")?.game;
    if (!game || game.watched) return;
    const { rested, tired } = game;
    window.__sides = [];
    game.watched = true;
    game.rested = (friend) => { window.__sides[0] = friend; rested(friend); };
    game.tired = (rival) => { window.__sides[1] = rival; tired(rival); };
  }).observe(document.getElementById("fight"), { childList: true, subtree: true }));
  async function fight(weak, name) {
    const frame = await (await page.waitForSelector("#fight iframe", { state: "attached" })).contentFrame();
    await frame.waitForSelector("#passer:not([hidden])", { timeout: 30000 });
    check(!await scene.isVisible(), "la scène reste devant le duel");
    await frame.click("#passer");
    await frame.waitForSelector("#attaquer", { state: "visible", timeout: 30000 });
    const [friend, rival] = await page.evaluate(() => window.__sides.map(({ nom, niveau, forme, formeMax }) => ({ nom, niveau, forme, formeMax })));
    check(rival.nom === "Samarou" && rival.niveau === LEVEL && rival.forme === rival.formeMax, `le duel oppose ${JSON.stringify(rival)}`);
    check(friend.forme === friend.formeMax, "l'équipe n'est pas soignée avant le duel");
    await shot(`duel_${name}`);
    for (let turn = 0; turn < 10; turn++) {
      await page.evaluate((side) => {
        window.__sides[side].forme = 1;
        window.__sides[1 - side].forme = window.__sides[1 - side].formeMax;
      }, weak);
      await frame.click("#attaquer");
      await page.waitForTimeout(600);                      // le menu ignore un appui trop rapproché du premier
      await frame.click(weak ? "#coups button:not([disabled]):not([hidden])" : "#passerTour");
      await frame.waitForFunction(() => document.querySelector("#terrain.termine") || document.getElementById("attaquer").offsetParent, null, { timeout: 30000 });
      if (await frame.evaluate(() => !!document.querySelector("#terrain.termine"))) break;
    }
    await page.waitForTimeout(700);
    await shot(`fin_${name}`);
    await page.waitForFunction(() => !document.getElementById("mapReturn").hidden, null, { timeout: 20000 });
    await page.locator("#mapReturn").click({ timeout: 3000 });
    await scene.waitFor({ state: "visible", timeout: 20000 });
  }
  // Perdu : une seule bestiole engagée, pour finir au premier K.-O.
  await page.evaluate(() => { window.__demo.profile.team = [1]; });
  await talk();
  await button("Lancer le combat").click();
  await fight(0, "perdu");
  check(await button("Recommencer le combat").count() === 1, "une défaite ne se rejoue pas");
  check(await told() === "emile-enigmes" && !(await samarous()).length, `une défaite a donné ${await told()} ${JSON.stringify(await samarous())}`);
  await page.evaluate(() => { window.__demo.profile.team = [1, 2, 3, 4, 5, 6]; });
  await button("Recommencer le combat").click();
  await fight(1, "gagne");
  await button("Reprendre").waitFor({ timeout: 4000 });
  await shot("remise");
  check((await scene.locator(".dialogue").textContent()).includes("Samarou"), "Émile ne nomme pas sa bestiole");
  await page.keyboard.press("Enter");
  await closed();
  const got = await samarous();
  check(got.length === 1 && got[0].level === LEVEL && !got[0].team, `reçu, équipe pleine : ${JSON.stringify(got)}`);
  check(/refuge/.test(await page.locator("#annonce").textContent()), "rien ne dit qu'il est au refuge");
  const saved = await page.evaluate(() => JSON.parse(localStorage.getItem("bmc-jeu-sac-2") ?? "null")), stored = !!saved;
  if (saved) check(saved.creatures.some((one) => one.code === CODE) && saved.story.told.includes("emile-bestiole"), "Samarou n'est pas enregistré");
  await talk();
  await button("Reprendre").click();
  await closed();
  check((await samarous()).length === 1, "Samarou est donné deux fois");
  const was = await clock();
  await page.waitForFunction((time) => window.__demo.profile.clock > time, was, { timeout: 4000 }).catch(() => problems.push("le jeu ne repart pas"));
  return { ok: !problems.length && !errors.length, problems, errors, stored, got };
}
