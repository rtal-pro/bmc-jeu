// Ranger son équipe chez Solange (D115) : demandé à elle ou par « Gérer » dans le sac ; échanger équipe pleine, déposer, reprendre, changer la tête,
// défaire, annuler ; deux bestioles pareilles restent distinctes ; la dernière debout ne part pas ; c'est enregistré ; nulle part ailleurs.
// Usage : node outils/run_page.cjs outils/check_refuge_team.js
// SHOTS=<dossier> : des captures de l'écran, sur ordinateur et téléphone.
async (page, site) => {
  const problems = [], errors = [], check = (ok, text) => ok || problems.push(text);
  page.on("pageerror", (error) => errors.push(error.message));
  const load = async (place) => {
    await page.goto(`${site.page}?sac=neuf&${place}`);
    await page.waitForFunction(() => window.__pret === true, null, { timeout: 90000 });
  };
  const team = () => page.evaluate(() => window.__demo.profile.team.join());
  const shot = (name) => process.env.SHOTS && page.screenshot({ path: site.path.join(process.env.SHOTS, `refuge_${name}.png`) });
  const inside = async () => (await page.waitForSelector('iframe[title="Le sac de Quinquin"]')).contentFrame();
  const closed = () => page.waitForFunction(() => !document.querySelector("#satchel iframe"), null, { timeout: 5000 });
  // Six bestioles, deux au refuge ; les numéros 2 et 7 sont deux Boucassin ; les autres de l'équipe, sauf la première, sont K.-O.
  const fill = () => page.evaluate(() => {
    const { profile } = window.__demo, codes = ["BMC-003", "BMC-005", "BMC-011", "BMC-013", "BMC-016", "BMC-017", "BMC-005", "BMC-190"];
    profile.creatures = codes.map((code, index) => ({ id: index + 1, code, level: 5 + index, xp: 0, trust: 50,
      ...index && index < 6 ? { hurt: { left: 0, at: profile.clock, down: true } } : {} }));
    Object.assign(profile, { team: [1, 2, 3, 4, 5, 6], starter: 1 });
    Object.assign(profile.quests, { "don-solange": { step: 99, done: true } });
  });
  async function ask() {
    await page.evaluate(() => {
      const demo = window.__demo, game = demo.partie, one = game.pnjs.find((other) => other.id === "solange");
      Object.assign(game.heros, { x: one.x, y: one.y + 1, etage: one.etage, etagePrec: one.etage, dir: 1, mouv: null });
      demo.avance(1, null, true);
      for (let i = 0; i < 2000 && game.dialogue; i++) demo.avance(1, null, true);
      demo.avance(3);
    });
    const refuse = page.locator(".decision button", { hasText: "Refuser" });
    if (await refuse.count()) await refuse.click();
    await shot("solange");
    await page.locator(".decision button", { hasText: "Gérer mon équipe" }).click();
    const frame = await inside();
    await frame.waitForSelector("#bmcR[open]", { timeout: 10000 });
    return frame;
  }
  const press = (frame, op) => frame.locator(`#bmcR [data-op=${op}]`).first().click();
  const pick = (frame, side, index) => frame.locator(`#bmcR ${side} [data-op=pick]`).nth(index).click();

  await load("carte=refuge-bas&x=3&y=3&h=10");
  await fill();
  let frame = await ask();
  check(await frame.locator("#rTeam [data-op=pick]").count() === 6 && await frame.locator("#rList [data-op=pick]").count() === 2,
    "six dans l'équipe et deux au refuge ne se voient pas");
  const size = page.viewportSize();
  for (const [width, height] of [[1000, 620], [844, 390], [390, 800]]) {
    await page.setViewportSize({ width, height });
    await page.waitForTimeout(200);
    const out = await frame.evaluate(() => [...document.querySelectorAll("#bmcR, #bmcR .headR button, #bmcR .opsR button, #bmcR .paneR")].filter((one) => {
      const { left, right, top, bottom } = one.getBoundingClientRect();
      return left < 0 || top < 0 || right > innerWidth || bottom > innerHeight;
    }).map((one) => one.textContent.slice(0, 20)));
    check(!out.length, `${width} × ${height} : hors de l'écran ${out}`);
    await shot(width);
  }
  await page.setViewportSize(size);

  await press(frame, "drop");                                       // la seule debout
  check(/en forme/.test(await frame.locator("#bmcR .msgR").textContent()), "la dernière debout peut partir");
  await pick(frame, "#rTeam", 1);                                   // le premier Boucassin contre le second, équipe pleine
  await press(frame, "swap");
  await pick(frame, "#rList", await frame.evaluate(() => [...document.querySelectorAll("#rList .nameR")].findIndex((one) => one.textContent === "Boucassin")));
  await press(frame, "first");
  check(await team() === "1,2,3,4,5,6", "l'équipe change avant d'être validée");
  await press(frame, "ok");
  await closed();
  check(await team() === "7,1,3,4,5,6", `échangée puis en tête : ${await team()}`);
  await page.waitForTimeout(300);
  await page.evaluate(() => window.__demo.avance(400));
  const kept = await page.evaluate(() => Object.values(localStorage).some((text) => text.includes('"team":[7,1,3,4,5,6]')));
  check(kept, "l'équipe n'est pas enregistrée");

  frame = await ask();                                              // déposer, défaire, puis annuler
  await pick(frame, "#rTeam", 5);
  await press(frame, "drop");
  check(await frame.locator("#rTeam [data-op=pick]").count() === 5, "déposer ne libère pas de place");
  await press(frame, "undo");
  check(await frame.locator("#rTeam [data-op=pick]").count() === 6, "défaire ne rend pas la bestiole");
  await press(frame, "drop");
  await press(frame, "cancel");
  await closed();
  check(await team() === "7,1,3,4,5,6", `annulée, l'équipe a changé : ${await team()}`);

  await page.evaluate(() => window.__demo.satchel.toggle(true, "bestiaire"));      // par le sac : il reste ouvert
  frame = await inside();
  await frame.locator('#b-mode [data-o="equipe"]').click();
  await shot("gerer");
  await frame.locator("#e-gerer").click();
  await pick(frame, "#rTeam", 2);
  await press(frame, "drop");
  await press(frame, "take");
  await press(frame, "ok");
  check(await team() === "7,1,4,5,6,3", `déposée puis reprise : ${await team()}`);
  check(await frame.locator("#e-places .place.s").count() === 6, "le sac ne montre plus l'équipe");
  await page.evaluate(() => window.__demo.satchel.toggle(false));

  await load("carte=marsh");                                        // ailleurs : pas de bouton
  await fill();
  await page.evaluate(() => window.__demo.satchel.toggle(true, "bestiaire", "refuge"));
  frame = await inside();
  await frame.locator('#b-mode [data-o="equipe"]').click();
  check(!await frame.locator("#e-gerer, #bmcR").count(), "l'équipe se range hors du refuge");
  return { ok: !problems.length && !errors.length, problems, errors };
}
