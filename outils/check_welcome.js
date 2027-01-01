// L'arrivée d'une bestiole (D118), par les vrais boutons : prise à l'épuisette ou offerte d'un plat sur la carte, ou recrutée au combat, la scène livrée
// passe ; la première de son espèce a sa fiche, aux chiffres et aux attaques du jeu, une autre non ; équipe pleine, la question revient
// derrière ; mouvements réduits, la fiche vient d'emblée ; une ancienne partie connaît déjà les espèces qu'elle a.
// Usage : node outils/run_page.cjs outils/check_welcome.js
// SHOTS=<dossier> : des captures, sur ordinateur et téléphone.
async (page, site) => {
  const problems = [], errors = [], check = (ok, text) => ok || problems.push(text);
  page.on("pageerror", (error) => errors.push(error.message));
  const shot = (name) => process.env.SHOTS && page.screenshot({ path: site.path.join(process.env.SHOTS, `bienvenue_${name}.png`) });
  page.setDefaultTimeout(15000);
  const load = async (address) => {
    await page.goto(address);
    await page.waitForFunction(() => window.__pret === true, null, { timeout: 90000 });
  };
  // Une bestiole de la carte, choisie par son espèce, face à Quinquin et fatiguée ; le hasard est toujours favorable.
  const meet = (code, team = 1) => page.evaluate(([wanted, size]) => {
    const { profile, wildlife, meeting, partie } = window.__demo, hero = partie.heros;
    Math.random = () => 0;
    profile.tools.net = true;
    profile.slots = [{ id: "merveilleux", count: 9 }, { id: "cage_metallique", count: 1 }];
    const spare = profile.creatures[0];
    while (profile.creatures.length < size) profile.creatures.push({ ...spare, id: 1 + Math.max(...profile.creatures.map((one) => one.id)) });
    profile.team = profile.creatures.slice(0, size).map((one) => one.id);
    const species = wildlife.data.species.findIndex((kind) => kind.code === wanted);
    const actor = wildlife.invite(species, [[hero.x, hero.y]], false);
    actor.forme = 30;
    meeting.open(actor);
  }, [code, team]);
  const act = (id) => page.evaluate((name) => {
    document.querySelector(`#meeting [data-id="${name}"]`).click();
    window.__demo.avance(120);
  }, id);
  const quit = async () => {                                         // le retour à la carte (D84) se joue avant la rencontre suivante
    await act("quit");
    await page.waitForFunction(() => document.getElementById("mapReturn").hidden && document.getElementById("meeting").hidden);
  };
  const scene = page.locator("dialog[aria-label='Bienvenue dans le bestiaire']"), button = scene.locator("footer button");
  const open = () => page.evaluate(() => window.BMCAccueil?.isOpen() ?? false);
  const ended = () => page.waitForFunction(() => !window.BMCAccueil.isOpen(), null, { timeout: 12000 });
  const card = async () => {
    await scene.locator("article").waitFor({ timeout: 12000 });
    return scene.evaluate((dialog) => ({
      title: dialog.querySelector("header strong").textContent, name: dialog.querySelector("h2").textContent,
      button: dialog.querySelector("footer button").textContent,
      stats: [...dialog.querySelectorAll("aside b")].map((one) => Number(one.textContent)),
      moves: [...dialog.querySelectorAll("li")].map((one) => one.firstChild.textContent),
      fits: dialog.scrollWidth <= dialog.clientWidth + 1, shown: [...dialog.querySelectorAll("figure img")].every((image) => image.naturalWidth > 0)
    }));
  };
  const html = site.fs.readFileSync(site.path.join(site.root, "dist/bmc-jeu.html"), "utf8");
  const { stats, book, names } = JSON.parse(html.split('id="bag-screen">')[1].split("</script>")[0]);
  const last = async () => {
    const one = await page.evaluate(() => {
      const { creatures, team } = window.__demo.profile;
      return { ...creatures.at(-1), inTeam: team.includes(creatures.at(-1).id) };
    });
    return { ...one, name: names[one.code], moves: book.forms[one.code].spells.filter((spell) => spell.level <= one.level).map((spell) => spell.name),
      stats: stats[Number(one.code.slice(4))].base.map((value) => Math.round(value + (one.level - 1) * Math.max(1, value * 0.04))) };
  };
  const same = (left, right) => JSON.stringify(left) === JSON.stringify(right);
  async function first(label, { full = false } = {}) {
    const seen = await card(), one = await last();
    await shot(`${label}_fiche`);
    check(seen.title === "Nouvelle fiche !" && seen.name === one.name && seen.fits && seen.shown, `${label} : ${JSON.stringify(seen)}`);
    check(same(seen.stats, one.stats) && same(seen.moves, one.moves), `${label} : la fiche dit ${seen.stats} ${seen.moves}, le jeu ${one.stats} ${one.moves}`);
    check(seen.button === (full ? "Choisir" : "Continuer") && one.inTeam === !full, `${label} : bouton « ${seen.button} », dans l'équipe : ${one.inTeam}`);
    await button.click();
    check(!await open(), `${label} : la fiche ne se ferme pas`);
    return one;
  }

  await load(`${site.page}?sac=neuf&carte=marsh`);
  await meet("BMC-005");
  await act("net");
  check(await open(), "prise à l'épuisette, pas de scène");
  const clock = await page.evaluate(() => window.__demo.profile.clock);
  await page.waitForTimeout(900);
  await shot("epuisette_film");
  check(await page.evaluate(() => window.__demo.profile.clock) === clock, "le jeu avance derrière la scène");
  check((await first("epuisette")).caught === true, "prise à l'épuisette, notée adoptée");
  await quit();

  await meet("BMC-005");                                             // la même espèce : la scène courte, sans fiche
  await act("net");
  check(await open() && !await scene.locator("article").count(), "une deuxième : pas de scène courte");
  await ended();
  await quit();

  await meet("BMC-190", 6);                                          // équipe pleine, offrir un plat
  await act("feed");
  await act("merveilleux");
  await page.waitForTimeout(2900);
  await shot("plat_film");
  await button.click();                                              // « Passer » mène droit à la fiche
  await first("plat", { full: true });
  check(await page.locator('#meeting [data-id="take"]').isVisible(), "équipe pleine : la question n'est plus là");
  await act("refuge");
  await quit();

  // Au combat, à la cage.
  await meet("BMC-017");
  await act("fight");
  const frame = await (await page.waitForSelector("#fight iframe", { state: "attached" })).contentFrame();
  await frame.waitForSelector("#passer:not([hidden])", { timeout: 30000 });
  await frame.click("#passer");
  await frame.waitForSelector("#capturer", { state: "visible", timeout: 30000 });
  await frame.evaluate(() => { Math.random = () => 0; });
  await frame.click("#capturer");
  await frame.click("#optionsApproche button:last-child");
  await frame.click("#tenter");
  await frame.waitForSelector("#passer:not([hidden])", { timeout: 15000 });
  await frame.click("#passer");
  await scene.waitFor({ timeout: 15000 });
  await page.waitForTimeout(700);
  await shot("combat_film");
  await first("combat");
  await page.waitForFunction(() => !document.querySelector("#fight iframe"), null, { timeout: 15000 });
  check(await page.evaluate(() => !window.__demo.fight.isOpen()), "après la fiche, on reste au combat");

  // Une ancienne partie, sans la liste : les espèces qu'elle a sont connues, les autres non.
  const key = await page.evaluate(() => Object.keys(localStorage).find((name) => localStorage.getItem(name).includes('"welcomed"')));
  check(key, "la liste des espèces accueillies n'est pas enregistrée");
  const before = await page.evaluate((name) => {
    const saved = JSON.parse(localStorage.getItem(name));
    delete saved.wild.welcomed;
    return JSON.stringify(saved);
  }, key);
  await page.addInitScript(([name, text]) => {                       // la page, en partant, enregistre encore
    if (!location.search) localStorage.setItem(name, text);
  }, [key, before]);
  await load(site.page);
  const known = await page.evaluate(() => window.__demo.profile.wild.welcomed);
  const had = [...new Set(JSON.parse(before).creatures.map((one) => one.code))];
  check(had.includes("BMC-005") && same(known, had), `ancienne partie : elle a ${had}, et connaît ${known}`);

  // Mouvements réduits, sur un téléphone.
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.setViewportSize({ width: 740, height: 340 });
  await load(`${site.page}?sac=neuf&carte=marsh`);
  await meet("BMC-006");
  await act("net");
  check(await scene.locator("article").count() === 1, "mouvements réduits : la fiche ne vient pas d'emblée");
  await first("telephone");
  return { ok: !problems.length && !errors.length, problems, errors };
}
