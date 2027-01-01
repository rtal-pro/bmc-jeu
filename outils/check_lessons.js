// Les leçons des habitants (D97, D100, D107) : proposées après le premier remède et pas avant, annoncées par une bulle jusqu'à la première écoute,
// jouées jusqu'au bout sans rien changer au sac ni à l'équipe, et rejouables. La grande sœur montre les valeurs que le combat utilise.
// Les autres parlent dans l'encart : une mauvaise réponse repose la question ; une quête refusée laisse place à la leçon (D101, D102).
// Usage : node outils/run_page.cjs outils/check_lessons.js
async (page, site) => {
  const problems = [], errors = [], KEY = "bmc-jeu-sac-2", ready = () => page.waitForFunction(() => window.__pret === true, null, { timeout: 90000 });
  const check = (ok, text) => ok || problems.push(text);
  page.on("pageerror", (error) => errors.push(error.message));
  await page.emulateMedia({ reducedMotion: "reduce" });

  // Une partie après le prologue, avec un Cerf-volant blessé, de niveau 7, qui a mangé un trésor.
  const open = async (given) => {
    await page.goto(`${site.page}?sac=neuf&carte=marsh`);
    await ready();
    await page.evaluate(([key, done]) => {
      const { profile } = window.__demo, [one] = profile.creatures;
      Object.assign(one, { code: "BMC-004", level: 7, plus: { patate: 2 }, hurt: { left: 50, at: profile.clock } });
      const story = { path: 3, way: "adoption", outcome: "victoire", given: done, bag: true, recipe: 0 };
      localStorage.setItem(key, JSON.stringify({ ...profile, story }));
      addEventListener("pagehide", () => localStorage.setItem(key, JSON.stringify({ ...profile, story })));
    }, [KEY, given]);
    await page.goto(site.page);
    await ready();
  };
  const talkTo = (id) => page.evaluate((who) => {
    const demo = window.__demo, game = demo.partie, one = game.pnjs.find((other) => other.id === who);
    Object.assign(game, { espace: one.espace, trajet: null, dialogue: null });
    Object.assign(game.heros, { x: one.x, y: one.y + 1, etage: one.etage, etagePrec: one.etage, dir: 1, mouv: null });
    const called = demo.prologue.calls(who);
    demo.avance(1, null, true);
    for (let i = 0; i < 2000 && game.dialogue; i++) demo.avance(1, null, true);
    demo.avance(3);
    return { called, answers: [...document.querySelectorAll(".decision button")].map((button) => button.firstChild.textContent) };
  }, id);
  const state = () => page.evaluate(() => {
    const { slots, creatures, team, wild, quests, bricks } = window.__demo.profile;
    return JSON.stringify({ slots, creatures, team, respect: wild.respect, quests, bricks });      // sans les bestioles aperçues : il en passe
  });
  const isOpen = (name) => page.evaluate((module) => window[module].estOuvert(), name);

  await open(false);
  check(!(await talkTo("grand-pere")).answers.length, "Grand-père donne sa leçon avant la fin du prologue");
  await open(true);
  // Ce que la scène reçoit, et ce que le moteur du combat calcule pour la même bestiole (dans l'écran du sac).
  await page.evaluate(() => {
    const play = window.BMCFamille.interagir;
    window.BMCFamille.interagir = (id, options) => {
      window.__given = options;
      return play(id, options);
    };
  });
  // Les réponses à donner, dans l'ordre, jusqu'à la fin de chaque leçon.
  const lessons = [["grande-soeur", "BMCFamille", ["next", "next", "next", "next", "next", "next", "next", "frite", "end"]],
    ["grand-pere", "BMCFamille", ["next", "next", "next", "catch", "next", "net", "food", "end"]], ["m-delattre", "BMCEcole", []]];
  for (const [who, name, keys] of lessons) {
    const id = who === "m-delattre" ? await page.evaluate(() => window.__demo.partie.pnjs.find((one) => one.nom.includes("Delattre")).id) : who;
    if (who === "m-delattre") await page.evaluate((teacher) => {
      const game = window.__demo.partie, one = game.pnjs.find((other) => other.id === teacher);
      Object.assign(one, { espace: game.espaceDe["ecole-bas"], x: 3, y: 1 });
    }, id);
    const before = await state(), talk = await talkTo(id);
    check(talk.answers.length === (who === "grand-pere" ? 3 : 2), `${who} ne propose pas sa leçon : ${JSON.stringify(talk)}`);
    check(talk.called === (who !== "m-delattre"), `${who} : bulle ${talk.called}`);
    await page.locator(".decision button").first().click();
    await page.waitForFunction((module) => window[module].estOuvert(), name, { timeout: 5000 });
    if (who === "grande-soeur") {
      const { bestiole, painted } = await page.evaluate(() => {
        const { bestiole: shown, sprite } = window.__given, { data } = sprite.getContext("2d").getImageData(0, 0, sprite.width, sprite.height);
        return { bestiole: shown, painted: data.some((value, index) => index % 4 === 3 && value) };
      });
      check(painted, "la bestiole de la fiche n'a pas d'image");
      check(bestiole.nom === "Cerf-volant" && bestiole.type === "Air" && bestiole.niveau === 7 && Math.abs(bestiole.forme - bestiole.formeMax / 2) <= 2, `la fiche : ${JSON.stringify(bestiole)}`);
      await page.evaluate((shown) => { window.__shown = shown; }, bestiole);
    }
    for (const key of keys) {
      await page.locator(`dialog button[data-id="${key}"]`).click({ timeout: 4000 });
      await page.waitForTimeout(120);
    }
    if (!keys.length) await page.keyboard.press("Escape");
    await page.waitForTimeout(150);
    check(!await isOpen(name), `${who} : la leçon ne se ferme pas à la fin`);
    check(await state() === before, `${who} : la leçon a changé la partie`);
    const frame = await page.evaluate(() => window.__demo.partie.trame);
    await page.waitForFunction((was) => window.__demo.partie.trame > was, frame, { timeout: 4000 }).catch(() => problems.push(`${who} : le jeu ne repart pas`));
    const again = await talkTo(id);
    check(!again.called && again.answers.length === talk.answers.length, `${who} : la leçon ne se redemande pas : ${JSON.stringify(again)}`);
    await page.locator(".decision button").last().click();
  }
  // Les cadeaux d'adoption, la deuxième leçon de Grand-père (D107) : jusqu'au bout, un plat raté compris, et ses goûts sont ceux du jeu.
  const unchanged = await state();
  await talkTo("grand-pere");
  await page.locator(".decision button", { hasText: "Quels cadeaux" }).click();
  const press = (key) => page.locator(`#bmc-adoption button[data-ba="${key}"]`).click({ timeout: 4000 });
  for (let i = 0; i < 7; i++) await press("next");
  for (const [round, food] of [0, 1, 2, 3].entries()) {
    const name = await page.locator("#bmc-adoption .ba-nom").textContent();
    await press("adopt");
    if (!round) {
      await press("food3");
      check(await page.locator("#bmc-adoption .ba-feedback.no").waitFor({ timeout: 4000 }).then(() => true, () => false), "un mauvais plat est accepté");
    }
    await press(`food${food}`);
    await press("next").catch(() => problems.push(`${name} refuse son plat préféré`));
  }
  const tastes = await page.locator("#bmc-adoption .ba-recap .ba-row").evaluateAll((rows) => rows.map((row) => [row.querySelector("strong").textContent, [...row.querySelectorAll(".ba-type")].map((one) => one.textContent)]));
  await press("finish");
  check(!await isOpen("BMCAdoption") && await state() === unchanged, "la leçon des cadeaux ne se ferme pas, ou a changé la partie");
  const plain = (text) => text.replace(/’/g, "'").toLowerCase(), html = site.fs.readFileSync(site.path.join(site.root, "dist/bmc-jeu.html"), "utf8");
  const foods = JSON.parse(html.split('id="level-data">')[1].split("</script>")[0]).common.things.filter((one) => one.categorie === "nourriture");
  for (const [name, types] of tastes) {
    const food = foods.find((one) => plain(one.nom) === plain(name));
    check(food && types.every((type) => food.types.includes(type)) && food.types.length === types.length, `${name} : ${types} dans la leçon, ${food?.types} dans le jeu`);
  }
  // Comme il le dit, un plat refusé est perdu, sur la carte aussi (D108).
  const wrong = await page.evaluate(() => {
    const { partie, profile, wildlife, meeting, avance } = window.__demo, hero = partie.heros;
    const disliked = (one) => one.kind.type !== "Crasse" && one.kind.type !== "Farfelu", guest = () => wildlife.all().find((one) => !one.hidden && disliked(one));
    Object.assign(partie, { espace: partie.espaceDe.marsh, dialogue: null, trajet: null });
    for (let i = 0; !guest() && i < 300; i++) {
      Object.assign(hero, { x: 20 + i * 37 % 160, y: 20 + i * 23 % 160, mouv: null });
      avance(2);
    }
    const kept = JSON.stringify(profile.slots);
    profile.slots[0] = { ...profile.slots[0], id: "betises_cambrai", count: 2 };
    meeting.open(guest());
    const { temper } = meeting.state();
    document.querySelector('#meeting [data-id="feed"]').click();
    document.querySelector('#meeting [data-id="betises_cambrai"]').click();
    avance(120);
    const after = { left: profile.slots[0].count, calm: meeting.state()?.temper === temper, text: meeting.state()?.text };
    meeting.close();
    profile.slots = JSON.parse(kept);
    return after;
  });
  check(wrong.left === 1 && wrong.calm && wrong.text.includes("perdu"), `un plat refusé sur la carte : ${JSON.stringify(wrong)}`);
  // Les leçons dites dans l'encart de parole.
  const answers = () => page.evaluate(() => [...document.querySelectorAll(".decision button")].map((button) => button.firstChild.textContent));
  const finishTalk = () => page.evaluate(() => {
    const demo = window.__demo, read = [];
    for (let i = 0; i < 4000 && (!read.length || demo.partie.dialogue); i++) {
      const talk = demo.partie.dialogue, line = talk?.lignes[talk.i];
      if (line && read.at(-1) !== line) read.push(line);
      demo.avance(1, null, true);
    }
    demo.avance(3);
    return read;
  });
  const reply = async (text) => {
    await page.locator(".decision button", { hasText: text }).click();
    return finishTalk();
  };
  await page.evaluate(() => { window.__demo.profile.story.recipe = 2; });
  for (const [who, wrong, right] of [["pecheur-2", "La Bouillette", "maroilles"], ["ginette", "40 briques", "20 briques"],
    ["minot", "J’abandonne", "Je passe mon tour"], ["solange", "Au refuge", "Dans mon équipe"]]) {
    await page.evaluate((id) => {
      const { partie, profile } = window.__demo;
      if (id === "pecheur-2") Object.assign(partie.pnjs.find((one) => one.id === id), { espace: partie.espaceDe.marsh });
      profile.tools.rod = true;
    }, who);
    const before = await state(), talk = await talkTo(who);
    check(talk.called, `${who} : pas de bulle`);
    if (["pecheur-2", "solange"].includes(who)) {
      check(talk.answers.includes("Refuser"), `${who} ne propose pas sa quête d'abord : ${talk.answers}`);
      await page.locator(".decision button", { hasText: "Refuser" }).click();
    }
    const offered = await answers();
    check(offered.length === (who === "solange" ? 4 : who === "ginette" ? 3 : 2), `${who} ne propose pas sa leçon : ${offered}`);
    const said = await reply(offered[who === "solange" ? 2 : 0]);      // ses soins et l'équipe passent avant sa leçon (D110, D115)
    check(said.length === 5 && (await answers()).length === 2, `${who} : ${said.length} répliques, puis ${await answers()}`);
    check((await reply(wrong)).length === 1 && (await answers()).length === 2, `${who} : une mauvaise réponse ne repose pas la question`);
    check((await reply(right)).length === 1 && !(await answers()).length, `${who} : la bonne réponse ne finit pas la leçon`);
    check(await state() === before, `${who} : la leçon a changé la partie`);
  }
  await talkTo("ginette");
  await page.locator(".decision button", { hasText: "Faire mes courses" }).click();
  await page.waitForTimeout(400);
  check(await page.evaluate(() => window.__demo.satchel.isOpen()), "Ginette n'ouvre plus l'épicerie");
  await page.evaluate(() => window.__demo.satchel.toggle(false));
  check(await page.evaluate((key) => JSON.parse(localStorage.getItem(key)).story.told.length, KEY) === 6, "les leçons écoutées ne sont pas enregistrées");
  await page.evaluate(() => window.__demo.satchel.toggle(true, "bestiaire"));
  await page.frameLocator("#satchel iframe").locator("body").waitFor();
  await page.waitForTimeout(800);
  const gaps = await page.frames().at(-1).evaluate((shown) => {
    const fighter = BETE.combat(4);      // le calcul de la fiche du bestiaire : le moteur du combat, et les trésors
    return ["formeMax", "patate", "couenne", "frite", "pif", "jusMax"].filter((stat) => fighter[stat] !== shown[stat]).map((stat) => `${stat} ${shown[stat]} au lieu de ${fighter[stat]}`);
  }, await page.evaluate(() => window.__shown));
  check(!gaps.length, `la fiche n'a pas les valeurs du combat : ${gaps}`);
  return { ok: !problems.length && !errors.length, problems, errors };
}
