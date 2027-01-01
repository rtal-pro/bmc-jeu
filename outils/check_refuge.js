// Les soins de Solange (D110) : proposés au refuge après le premier remède, ils rendent sa Forme et ôtent ses maux à toute l'équipe, pas
// aux bestioles du refuge, et c'est enregistré ; la présentation ne se dit qu'une fois ; partir avant ne soigne personne ; une équipe en
// forme repart ; le jeu attend dessous ; le clavier suffit ; rien ne sort de l'écran, téléphone couché compris.
// Usage : node outils/run_page.cjs outils/check_refuge.js
async (page, site) => {
  const problems = [], errors = [], check = (ok, text) => ok || problems.push(text);
  page.on("pageerror", (error) => errors.push(error.message));
  await page.goto(`${site.page}?sac=neuf&carte=refuge-bas&x=3&y=3&h=10`);
  await page.waitForFunction(() => window.__pret === true, null, { timeout: 90000 });
  // Six bestioles et une au refuge, toutes blessées ; la première est K.-O. avec un mal.
  const hurt = () => page.evaluate(() => {
    const { profile } = window.__demo, codes = ["BMC-003", "BMC-005", "BMC-011", "BMC-013", "BMC-016", "BMC-020", "BMC-017"];
    profile.creatures = codes.map((code, index) => ({ id: index + 1, code, level: 5, xp: 0, trust: 50, hurt: { left: index * 10, at: profile.clock, down: !index }, ailments: index ? [] : ["Poison"] }));
    Object.assign(profile, { team: [1, 2, 3, 4, 5, 6], starter: 1 });
    Object.assign(profile.quests, { "don-solange": { step: 99, done: true } });
  });
  const state = () => page.evaluate(() => window.__demo.profile.creatures.map((one) => [one.hurt ? Math.round(one.hurt.left) : 100, one.ailments?.length ?? 0].join()));
  const talk = (who = "solange") => page.evaluate((id) => {
    const demo = window.__demo, game = demo.partie, one = game.pnjs.find((other) => other.id === id);
    Object.assign(game.heros, { x: one.x, y: one.y + 1, etage: one.etage, etagePrec: one.etage, dir: 1, mouv: null });
    demo.avance(1, null, true);
    for (let i = 0; i < 2000 && game.dialogue; i++) demo.avance(1, null, true);
    demo.avance(3);
    return [...document.querySelectorAll(".decision button")].map((button) => button.firstChild.textContent);
  }, who);
  const ask = async () => {
    let answers = await talk();
    if (answers.includes("Refuser")) {
      await page.locator(".decision button", { hasText: "Refuser" }).click();
      answers = await page.evaluate(() => [...document.querySelectorAll(".decision button")].map((button) => button.firstChild.textContent));
    }
    check(answers.length === 3 && answers[0].includes("soigner"), `les réponses : ${answers}`);
    await page.locator(".decision button", { hasText: "soigner" }).click();
    await page.locator(".bmc-refuge").waitFor({ timeout: 5000 });
  };
  const inside = async (name) => {
    const out = await page.evaluate(() => [...document.querySelectorAll(".bmc-refuge :is(button, canvas, .refuge-dialogue, .refuge-panel)")].filter((one) => {
      const { left, right, top, bottom } = one.getBoundingClientRect();
      return left < 0 || top < 0 || right > innerWidth || bottom > innerHeight;
    }).map((one) => one.className || one.textContent || one.tagName));
    check(!out.length, `${name} : hors de l'écran ${out}`);
  };
  const gold = page.locator(".bmc-refuge .refuge-actions button:not(.secondary)"), closed = () => page.waitForFunction(() => !document.querySelector(".bmc-refuge"), null, { timeout: 4000 });

  await hurt();
  const before = await state(), clock = () => page.evaluate(() => window.__demo.profile.clock);
  await ask();
  const at = await clock();
  let lines = 0;
  for (; lines < 9; lines++) {
    await gold.waitFor({ timeout: 8000 });
    if ((await gold.textContent()).includes("soigner")) break;
    await page.keyboard.press("KeyE");
  }
  check(lines === 4, `la première visite : ${lines} répliques`);
  check(await page.locator(".bmc-refuge .refuge-card").count() === 6, "les six bestioles de l'équipe ne sont pas là");
  check(await page.evaluate(() => [...document.querySelectorAll(".bmc-refuge .refuge-card img")].every((one) => one.naturalWidth > 0)), "une bestiole n'a pas d'image");
  const size = page.viewportSize();
  for (const [width, height] of [[1000, 620], [915, 412], [740, 340], [390, 800]]) {
    await page.setViewportSize({ width, height });
    await inside(`${width} × ${height}`);
  }
  await page.setViewportSize(size);
  await page.keyboard.press("Escape");
  await closed();
  check(JSON.stringify(await state()) === JSON.stringify(before), "partir sans soin a changé l'équipe");
  check(await clock() - at < 60, "le jeu a avancé pendant la scène");

  await ask();
  await gold.waitFor({ timeout: 8000 });
  check((await gold.textContent()).includes("soigner"), "la présentation se répète");
  await page.keyboard.press("Enter");
  await gold.waitFor({ timeout: 8000 });
  const after = await state();
  check(after.slice(0, 6).every((one) => one === "100,0") && after[6] === before[6], `après le soin : ${after}`);
  await gold.click();
  await closed();
  const saved = await page.evaluate(() => JSON.parse(localStorage.getItem("bmc-jeu-sac-2") ?? "null"));
  if (saved) check(saved.creatures.filter((one) => one.hurt).length === 1 && saved.story.told.includes("refuge"), "le soin n'est pas enregistré");
  const was = await clock();
  await page.waitForFunction((time) => window.__demo.profile.clock > time, was, { timeout: 4000 }).catch(() => problems.push("le jeu ne repart pas"));

  await ask();
  await gold.waitFor({ timeout: 8000 });
  check((await gold.textContent()).includes("Reprendre"), "une équipe en forme est soignée de nouveau");
  await gold.click();
  await closed();
  return { ok: !problems.length && !errors.length, problems, errors, saved: !!saved };
}
