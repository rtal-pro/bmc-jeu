// La quête principale (D83) : à chaque moment de l'histoire, une et une seule est en cours ; une partie enregistrée avant la suite la
// reprend depuis Maman ; parler à Maman, puis à Ginette, la fait avancer, et sa dernière étape reste ouverte. Après le remède, chacun à la
// maison explique la suite une fois, sans la faire avancer (D98) ; les leçons ont leur contrôle, check_lessons.js.
// Usage : node outils/run_page.cjs outils/check_story.js
async (page, site) => {
  const KEY = "bmc-jeu-sac-2", problems = [], errors = [];
  const check = (ok, text) => ok || problems.push(text);
  page.on("pageerror", (error) => errors.push(error.message));
  const open = async (story) => {
    await page.goto(`${site.page}?sac=neuf`);
    await page.waitForFunction(() => window.__pret === true, null, { timeout: 90000 });
    await page.evaluate((changes) => {
      Object.assign(window.__demo.profile.story, changes);
      if (changes.recipe === null) delete window.__demo.profile.story.recipe;
    }, story);
    await page.goto(site.page);
    await page.waitForFunction(() => window.__pret === true, null, { timeout: 90000 });
  };
  // Les lignes de la page « Quêtes », telles que le joueur les lit, poche par poche.
  const pockets = async () => {
    await page.evaluate(() => window.__demo.satchel.toggle(true, "quetes"));
    const frame = page.frameLocator("#satchel iframe"), read = {};
    for (const pocket of ["cours", "fini"]) {
      await frame.locator(`#q-poches [data-poche="${pocket}"]`).click();
      read[pocket] = await frame.locator("#q-grille .ligne").evaluateAll((rows) => rows.filter((row) => row.textContent.includes("Quête principale")).map((row) => row.querySelector("strong").textContent));
    }
    await page.evaluate(() => window.__demo.satchel.toggle(false));
    return read;
  };
  // Quinquin se met devant l'habitant et lui parle jusqu'au bout.
  const talkTo = (id) => page.evaluate((who) => {
    const demo = window.__demo, game = demo.partie, hero = game.heros, one = game.pnjs.find((other) => other.id === who), read = [];
    Object.assign(game, { espace: one.espace, trajet: null, dialogue: null });
    Object.assign(hero, { x: one.x, y: one.y + 1, etage: one.etage, etagePrec: one.etage, dir: 1, mouv: null });
    const called = demo.prologue.calls(who);
    demo.avance(1, null, true);
    for (let i = 0; i < 2000 && game.dialogue; i++) {
      const line = game.dialogue.lignes[game.dialogue.i];
      if (read.at(-1) !== line) read.push(line);
      demo.avance(1, null, true);
    }
    demo.avance(5);
    if (demo.satchel.isOpen()) demo.satchel.toggle(false);
    return { called, read, recipe: demo.profile.story.recipe, tracker: document.querySelector('#tracker [data-page="story"]').textContent };
  }, id);

  const none = { path: -1, way: "", outcome: "", given: false, bag: true };
  const moments = [["le départ", none], ["l'ingrédient", { ...none, path: 0 }], ["le retour", { ...none, path: 0, way: "adoption" }], ["la remise", { ...none, path: 0, way: "adoption", outcome: "victoire" }]];
  for (const [name, story] of moments) {
    await open(story);
    const { cours } = await pockets();
    check(cours.join() === "Le premier remède", `${name} : en cours, ${JSON.stringify(cours)}`);
  }
  await open({ path: 0, way: "adoption", outcome: "victoire", given: true, recipe: null });
  const after = await pockets();
  check(after.cours.join() === "Les sept ingrédients" && after.fini.join() === "Le premier remède", `après le remède : ${JSON.stringify(after)}`);
  const talks = [];
  for (const [who, recipe] of [["maman", 1], ["ginette", 2]]) {
    const talk = await talkTo(who);
    talks.push(talk);
    check(talk.called && talk.recipe === recipe && talk.read.length === 3, `${who} : ${JSON.stringify(talk)}`);
    check((await pockets()).cours.join() === "Les sept ingrédients", `après ${who}, plus de quête principale en cours`);
  }
  for (const who of ["petite-soeur"]) {
    const first = await talkTo(who), second = await talkTo(who);
    check(first.called && first.read.length === 3 && first.recipe === 2, `${who} n'explique pas la suite : ${JSON.stringify(first)}`);
    check(!second.called && second.read.length && !second.read.some((line) => first.read.includes(line)), `${who} répète son explication : ${JSON.stringify(second)}`);
    talks.push(first);
  }
  const again = await talkTo("maman");
  check(!again.called && again.recipe === 2, `Maman répète la quête : ${JSON.stringify(again)}`);
  await page.goto(site.page);
  await page.waitForFunction(() => window.__pret === true, null, { timeout: 90000 });
  check(await page.evaluate((key) => JSON.parse(localStorage.getItem(key)).story.recipe, KEY) === 2, "l'avancée n'est pas enregistrée");
  check(await page.evaluate(() => window.__demo.profile.story.told.length) === 1 && !(await talkTo("petite-soeur")).called, "la famille recommence après un rechargement");
  return { ok: !problems.length && !errors.length, problems, errors, talks };
}
