// Changer de bestiole en plein combat (D54, D117), par les vrais boutons : le film livré passe une fois, l'adversaire riposte à un échange choisi et pas
// à un remplacement après un K.-O. ; celle qui sort garde Forme, Jus et maux, pas ses bonus, et les retrouve en revenant ; l'Enracinement
// l'interdit ; mouvements réduits, pas de film. L'équipe mêle toutes les sortes de dessins : carnet, atlas, animée, fixe, évoluée.
// Usage : node outils/run_page.cjs outils/check_relay.js
// SHOTS=<dossier> : des captures du film, sur ordinateur et téléphone.
async (page, site) => {
  const problems = [], errors = [], check = (ok, text) => ok || problems.push(text);
  page.on("pageerror", (error) => errors.push(error.message));
  page.on("console", (message) => /rel[eè]ve|remplacement/i.test(message.text()) && errors.push(message.text()));
  const shot = (name) => process.env.SHOTS && page.screenshot({ path: site.path.join(process.env.SHOTS, `relais_${name}.png`) });
  await page.goto(`${site.page}?sac=neuf&carte=marsh`);
  await page.waitForFunction(() => window.__pret === true, null, { timeout: 90000 });
  await page.evaluate(() => {
    const demo = window.__demo, hero = demo.partie.heros, codes = ["BMC-003", "BMC-191", "BMC-190", "BMC-144", "BMC-106", "BMC-017"];
    demo.profile.creatures = codes.map((code, index) => ({ id: index + 1, code, level: 20, xp: 0, trust: 50 }));
    Object.assign(demo.profile, { team: [1, 2, 3, 4, 5, 6], starter: 1 });
    new MutationObserver(() => {                                     // le combat présente ses bestioles à la partie : on les garde
      const game = document.querySelector("#fight iframe")?.game;
      if (!game || game.watched) return;
      const { rested, tired } = game;
      Object.assign(game, { watched: true, sides: [], rested: (friend) => {
        if (friend.un === 1) game.sides[0] = friend;
        rested(friend);
      }, tired: (rival) => {
        game.sides[1] = rival;
        tired(rival);
      } });
    }).observe(document.getElementById("fight"), { childList: true, subtree: true });
    const duel = { first: 0, name: "Essai", level: 5, place: "bois" };
    demo.fight.open({ kind: { code: "BMC-001", name: "Marmotte d’eau" }, x: hero.x, y: hero.y, forme: 100, duel }, () => {});
  });
  const element = await page.waitForSelector("#fight iframe", { state: "attached" }), frame = await element.contentFrame();
  await frame.waitForSelector("#passer:not([hidden])", { timeout: 30000 });
  await frame.click("#passer");
  await frame.waitForSelector("#attaquer", { state: "visible", timeout: 30000 });
  // Un témoin : les films joués, les ripostes, et celle qui entre, telle qu'elle est avant que l'adversaire ne réponde.
  await frame.evaluate(() => {
    const { riposte, jouer } = Duel;
    const keep = (played) => {                                       // chaque tour rend un nouvel état
      if (played) window.__friend = played.etat.acteurs[0];
      return played;
    };
    Duel.jouer = (...given) => keep(jouer(...given));
    window.__seen = { films: 0, answers: 0 };
    Duel.riposte = (state) => {
      const { un, forme, jus, statuts, effets, prep } = state.acteurs[0];
      const ails = statuts.map((one) => [one.nom, one.tours].join()).join(" ");
      Object.assign(window.__seen, { un, forme, jus, statuts: ails, effets: Object.keys(effets).length, prep: !!prep });
      window.__seen.answers++;
      return keep(riposte(state));
    };
    new MutationObserver((changes) => {
      for (const { addedNodes } of changes) for (const node of addedNodes) if (node.id === "relaisBMC") window.__seen.films++;
    }).observe(document.getElementById("terrain"), { childList: true });
  });
  const look = () => frame.evaluate(() => {
    const seen = window.__seen;
    window.__seen = { films: 0, answers: 0 };
    return seen;
  });
  const choose = (un) => frame.locator("#equipiers button").nth(un - 1).click();
  const ready = () => frame.waitForSelector("#attaquer", { state: "visible", timeout: 20000 });
  async function swap(un, name) {
    await frame.click("#equipeInactive");
    await choose(un);
    if (name) for (const [step, wait] of [["rappel", 700], ["lancer", 800], ["arrivee", 350]]) {
      await page.waitForTimeout(wait);
      await shot(`${name}_${step}`);
    }
    await ready();
    return look();
  }

  const before = await frame.evaluate(() => {
    const one = JEU.sides[0];
    Object.assign(one, { forme: one.forme - 7, jus: one.jus - 3, effets: { patate: 2 } });
    one.statuts = [{ nom: "Sommeil", tours: 2 }, { nom: "Brûlure", tours: null }, { nom: "Protection", tours: 2 }];
    return { forme: one.forme, jus: one.jus };
  });
  for (const un of [2, 3, 4, 5, 6]) {
    const now = await swap(un, { 2: "samarou", 3: "silurne", 4: "marmousse" }[un]);
    check(now.un === un && now.films === 1 && now.answers === 1, `vers la bestiole ${un} : ${JSON.stringify(now)}`);
  }
  const back = await swap(1);
  check(back.forme === before.forme && back.jus === before.jus && back.statuts === "Sommeil,2 Brûlure," && !back.effets && !back.prep,
    `revenue du banc : ${JSON.stringify(back)}, partie avec ${JSON.stringify(before)}`);
  await swap(6);

  const held = async (statuts) => {                                  // l'accueil se redessine en revenant des attaques
    await frame.evaluate((list) => { window.__friend.statuts = list; }, statuts);
    await frame.click("#attaquer");
    await frame.click("#retour");
    return frame.locator("#equipeInactive").isDisabled();
  };
  check(await held([{ nom: "Enracinement", tours: 3 }]), "enracinée, elle peut partir");
  check(!await held([]), "libre, elle ne peut pas partir");

  for (let turn = 0; turn < 8; turn++) {                             // elle tombe : un remplacement, sans riposte
    await frame.evaluate(() => { window.__friend.forme = 1; });
    await frame.click("#attaquer");
    await page.waitForTimeout(600);
    await frame.click("#passerTour");
    await frame.waitForFunction(() => document.getElementById("equipiers") || document.getElementById("attaquer").offsetParent, null, { timeout: 30000 });
    if (await frame.locator("#equipiers").count()) break;
  }
  check(await frame.locator("#equipiers button").nth(5).isDisabled(), "une bestiole K.-O. peut être choisie");
  await look();
  await page.setViewportSize({ width: 844, height: 390 });
  await choose(2);
  await page.waitForTimeout(700);
  await shot("ko_844");
  await page.setViewportSize({ width: 390, height: 800 });
  await page.waitForTimeout(900);
  await shot("ko_390");
  await ready();
  const after = await look();
  const named = await frame.evaluate(() => document.getElementById("terrain").textContent.includes("Samarou"));
  check(named && after.films === 1 && !after.answers, `après un K.-O. : ${JSON.stringify(after)}`);
  check(await page.evaluate(() => window.__demo.profile.creatures[5].hurt?.down), "la bestiole tombée n'est pas K.-O. dans la partie");

  await page.emulateMedia({ reducedMotion: "reduce" });
  const calm = await swap(4);
  check(calm.un === 4 && !calm.films && calm.answers === 1, `mouvements réduits : ${JSON.stringify(calm)}`);
  return { ok: !problems.length && !errors.length, problems, errors };
}
