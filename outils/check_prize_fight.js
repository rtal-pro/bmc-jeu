// Le combat de Dédou (D121), et celui de Lumibave (D126) avec BEAST=193, par les vrais boutons : ses quatre premières attaques, la relève, la victoire et son expérience.
// Usage : node outils/run_page.cjs outils/check_prize_fight.js
// SHOTS=<dossier> : des captures, sur ordinateur et téléphone.
async (page, site) => {
  const [CODE, NAMES] = process.env.BEAST === "193"
    ? ["BMC-193", "Coup de coquille,Bave phosphorescente,Rempart de roseaux,Reflet trompeur"] : ["BMC-192", "Coup de dé,Double six,Face cachée,Ricochet"];
  const problems = [], errors = [], check = (ok, text) => ok || problems.push(text);
  page.on("pageerror", (error) => errors.push(error.message));
  page.setDefaultTimeout(20000);
  const shot = (name) => process.env.SHOTS && page.screenshot({ path: site.path.join(process.env.SHOTS, `prize_${name}.png`) });
  await page.goto(`${site.page}?sac=neuf&carte=marsh`);
  await page.waitForFunction(() => window.__pret === true && !LOADING.isOpen(), null, { timeout: 90000 });
  await page.evaluate((code) => {
    const demo = window.__demo, { profile, partie } = demo, one = { id: 1, code, level: 20, xp: 0, trust: 50 };
    profile.creatures = [one, { id: 2, code: "BMC-003", level: 20, xp: 0, trust: 50 }];
    Object.assign(profile, { team: [1, 2], starter: 2 });
    const duel = { first: 0, name: "Essai", level: 20, place: "bois" };
    demo.fight.open({ kind: { code: "BMC-001", name: "Marmouille" }, x: partie.heros.x, y: partie.heros.y, forme: 100, duel },
      (result) => { window.__result = result; });
  }, CODE);
  const element = await page.waitForSelector("#fight iframe", { state: "attached" });
  const frame = await element.contentFrame();
  await frame.waitForSelector("#passer:not([hidden])", { timeout: 30000 });
  await shot("presentation");
  await frame.click("#passer");
  const ready = () => frame.waitForFunction(() => document.querySelector("#terrain.termine") || document.getElementById("attaquer").offsetParent,
    null, { timeout: 30000 });
  // Chaque tour rend un nouvel état : on garde le dernier, pour soigner les deux bestioles entre deux attaques.
  await frame.evaluate(() => {
    for (const name of ["jouer", "riposte"]) {
      const usual = Duel[name];
      Duel[name] = (...given) => {
        const played = usual(...given);
        if (played) window.__state = played.etat;
        return played;
      };
    }
  });
  const heal = (left) => frame.evaluate((rival) => window.__state?.acteurs.forEach((one, side) => {
    one.forme = side && rival ? rival : one.formeMax;
  }), left);
  await ready();
  await shot("combat");
  await page.setViewportSize({ width: 844, height: 390 });
  await page.waitForTimeout(300);
  await shot("combat_844");
  await page.setViewportSize({ width: 1180, height: 820 });
  const told = [];
  for (let index = 0; index < 4; index++) {
    await heal();
    await frame.click("#attaquer");
    await page.waitForTimeout(600);
    const blow = frame.locator("#coups button:not([hidden])").nth(index);
    await blow.waitFor();
    if (!index) await shot("attaques");
    const pictures = await blow.locator("svg, img, canvas").count(), name = (await blow.innerText()).split("\n")[0];
    check(pictures > 0, `${name} : pas d'icône`);
    check(await blow.isEnabled(), `${name} : ne se choisit pas`);
    await blow.click();
    await page.waitForTimeout(900);
    await shot(`coup_${index}`);
    told.push(name);
    await ready();
    await page.waitForTimeout(600);
  }
  check(told.join() === NAMES, `attaques : ${told}`);
  for (const index of [1, 0]) {                                      // il sort, puis revient
    await heal();
    await frame.click("#equipeInactive");
    await frame.locator("#equipiers button").nth(index).click();
    await page.waitForTimeout(1900);
    if (!index) await shot("releve");
    await ready();
  }
  for (let turn = 0; turn < 8 && !await frame.evaluate(() => !!document.querySelector("#terrain.termine")); turn++) {
    await heal(1);
    await frame.click("#attaquer");
    await page.waitForTimeout(600);
    await frame.locator("#coups button:not([hidden])").first().click();
    await page.waitForTimeout(600);
    await ready();
  }
  check(await frame.evaluate(() => !!document.querySelector("#terrain.termine")), "le combat ne se gagne pas");
  await shot("victoire");
  const gained = await page.evaluate((code) => window.__demo.profile.creatures.find((one) => one.code === code), CODE);
  await page.waitForFunction(() => window.__result, null, { timeout: 20000 }).catch(() => problems.push("le combat ne se ferme pas"));
  check(await page.evaluate(() => window.__demo.profile.records.battleWins) === 1, "la victoire ne compte pas dans la fiche de dresseur (D124)");
  check(gained.xp > 0 || gained.level > 20, `aucune expérience : ${JSON.stringify(gained)}`);
  return { ok: !problems.length && !errors.length, problems, errors, told, gained };
}
