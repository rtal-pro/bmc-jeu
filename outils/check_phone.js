// Le jeu sur un téléphone (D104) : le premier toucher demande le plein écran, une seule fois, et le bouton du haut aussi ; l'image du
// jeu, l'animation du début et le combat vont jusqu'aux bords ; couché ou droit, ni l'en-tête ni le panneau des quêtes ne se
// chevauchent avec les flèches, l'encart du lieu se réduit au toucher et devant la jauge de pêche (D119), et la leçon des cadeaux y tient. Un ordinateur n'a pas le bouton et ne passe pas en plein écran.
// Usage : node outils/run_page.cjs outils/check_phone.js
async (page, site) => {
  const problems = [], errors = [], check = (ok, text) => ok || problems.push(text);
  const browser = page.context().browser(), context = await browser.newContext({ viewport: { width: 915, height: 412 }, isMobile: true, hasTouch: true });
  const phone = await context.newPage();
  const watch = () => { window.__asked = 0; Element.prototype.requestFullscreen = () => Promise.resolve(window.__asked++); };      // compté, pas appliqué : Chrome n'a pas d'écran ici
  for (const one of [page, phone]) {
    one.on("pageerror", (error) => errors.push(error.message));
    await one.addInitScript(watch);
  }
  await page.addInitScript(() => { window.__withoutLoading = false; window.__withoutIntro = true; });
  const asked = (one) => one.evaluate(() => window.__asked);
  const boxes = (names, one = phone) => one.evaluate((list) => list.map((name) => { const { left, right, top, bottom } = document.querySelector(name).getBoundingClientRect(); return { left, right, top, bottom }; }), names);
  const covers = (box, width, height) => box.left <= 0 && box.top <= 0 && box.right >= width && box.bottom >= height;

  await phone.goto(site.page, { waitUntil: "commit" });
  await phone.waitForFunction(() => document.querySelector("#intro video")?.currentTime > 0.3, null, { timeout: 20000 });
  check(await asked(phone) === 0, "le plein écran est demandé sans toucher");
  await phone.touchscreen.tap(450, 200);
  await phone.touchscreen.tap(450, 200);
  check(await asked(phone) === 1, `le premier toucher : ${await asked(phone)} demande(s) de plein écran`);
  check(covers((await boxes(["#intro canvas"]))[0], 915, 412), "l'animation ne va pas jusqu'aux bords");

  await phone.goto(`${site.page}?sac=neuf&carte=marsh`, { waitUntil: "commit" });
  await phone.waitForFunction(() => window.__pret && !LOADING.isOpen(), null, { timeout: 60000 });
  await phone.locator("#settings").tap();
  await phone.locator("#fullscreen").tap();
  check(await asked(phone) === 1, `le bouton : ${await asked(phone)} demande(s) de plein écran`);
  for (const [width, height] of [[915, 412], [815, 360], [800, 300], [390, 844]]) {
    await phone.setViewportSize({ width, height });
    await phone.waitForTimeout(300);
    const [game, title, gear, map, tracker, arrows, buttons] = await boxes(["#jeu", ".marque", "#settings", "#minimap", "#tracker", ".croix", ".boutons"]);
    check(covers(game, width, height), `${width} × ${height} : l'image ne va pas jusqu'aux bords`);
    check(title.right <= gear.left && gear.right <= width && gear.bottom <= map.top && map.bottom <= buttons.top, `${width} × ${height} : l'en-tête, la carte et les boutons se chevauchent`);
    check(tracker.bottom <= arrows.top, `${width} × ${height} : les quêtes passent sous les flèches (${tracker.bottom} / ${arrows.top})`);
  }
  // L'encart du lieu : un toucher le réduit à son nom, et la partie suivante s'en souvient.
  const details = () => phone.locator("#lecture").isVisible();
  check(await details(), "l'encart du lieu part réduit");
  await phone.locator("#place").tap();
  check(!await details() && await phone.locator("#nomCarte").isVisible(), "l'encart ne se réduit pas au nom du lieu");
  await phone.reload({ waitUntil: "commit" });
  await phone.waitForFunction(() => window.__pret && !LOADING.isOpen(), null, { timeout: 60000 });
  check(!await details(), "l'encart réduit ne le reste pas");
  await phone.locator("#place").tap();
  check(await details(), "l'encart ne se rouvre pas");
  // Le menu se ferme quand on touche ailleurs ; Atelier ouvert, la roue dentée le referme.
  const menu = () => phone.locator("#settingsMenu").isVisible();
  await phone.locator("#settings").tap();
  check(await menu() && await phone.locator("#restart").isVisible(), "la roue dentée n'ouvre pas le menu");
  await phone.touchscreen.tap(195, 500);
  check(!await menu(), "le menu reste ouvert quand on touche ailleurs");
  await phone.locator("#settings").tap();
  await phone.locator("#ouvrir").tap();
  check(!await menu() && await phone.locator("#atelier").isVisible(), "l'Atelier ne s'ouvre pas depuis le menu");
  await phone.locator("#settings").tap();
  check(!await menu() && !await phone.locator("#atelier").isVisible(), "la roue dentée ne referme pas l'Atelier");
  // À la pêche, la jauge est en haut d'un écran bas : l'encart se réduit à son nom ; un écran haut garde les deux.
  const header = () => phone.evaluate(() => {
    const { partie, actions, avance } = window.__demo, hero = partie.heros, space = partie.espaces[partie.espace], STEPS = [[0, 1], [0, -1], [-1, 0], [1, 0]];
    const water = (x, y) => /eau/.test(space.cases[y * space.l + x]?.type) && !space.cases[y * space.l + x].decor;
    if (!actions.angling.isOpen()) {
      window.__demo.profile.equipped = "rod";
      const free = (cell) => !cell.bloque && !cell.decor && !/eau|porte/.test(cell.type);
      for (let index = 0, open = false; !open && index < space.cases.length; index++) {
        const x = index % space.l, y = Math.floor(index / space.l), dir = STEPS.findIndex(([dx, dy]) => [1, 2, 3].every((far) => water(x + dx * far, y + dy * far)));
        if (dir < 0 || !free(space.cases[index])) continue;
        Object.assign(hero, { x, y, dir, mouv: null, etagePrec: space.cases[index].etage });
        avance(60);
        avance(20, null, true, true);
        open = actions.angling.isOpen();
      }
    }
    return [actions.angling.isOpen(), document.getElementById("lecture").offsetHeight > 0];
  });
  await phone.setViewportSize({ width: 915, height: 412 });
  const fished = await header();
  await phone.setViewportSize({ width: 390, height: 844 });
  const upright = await header();
  check(`${[fished, upright]}` === "true,false,true,true", `l'encart du lieu à la pêche : ${JSON.stringify([fished, upright])}`);
  // La leçon des cadeaux, couché (D107) : à chaque page, tout est dans l'écran.
  await phone.setViewportSize({ width: 815, height: 360 });
  await phone.evaluate(() => BMCAdoption.ouvrir());
  for (const key of ["next", "next", "next", "next", "next", "next", "next", "adopt", "food0"]) {
    const out = await phone.evaluate(() => [...document.querySelectorAll("#bmc-adoption :is(.ba-nav button, .ba-nom, .ba-choice, .ba-talk p)")]
      .filter((one) => one.getBoundingClientRect().bottom > innerHeight || one.getBoundingClientRect().top < 0).map((one) => one.textContent.slice(0, 30)));
    check(!out.length, `leçon des cadeaux, avant « ${key} » : hors de l'écran ${out}`);
    await phone.locator(`#bmc-adoption [data-ba="${key}"]`).tap();
  }
  await phone.evaluate(() => BMCAdoption.fermer());
  await phone.setViewportSize({ width: 915, height: 412 });
  await phone.evaluate(() => { const { fight, wildlife } = window.__demo; fight.open(wildlife.all()[0], () => {}); });
  await phone.waitForFunction(() => document.querySelector("#fight iframe")?.contentDocument?.getElementById("edges")?.naturalWidth > 0, null, { timeout: 15000 }).catch(() => problems.push("le décor du combat ne va pas jusqu'aux bords"));
  await context.close();

  await page.goto(`${site.page}?sac=neuf&carte=marsh`, { waitUntil: "commit" });
  await page.waitForFunction(() => window.__pret && !LOADING.isOpen(), null, { timeout: 60000 });
  await page.mouse.click(500, 300);
  check(await asked(page) === 0 && await page.evaluate(() => document.getElementById("fullscreen").hidden), "un ordinateur passe en plein écran");
  return { ok: !problems.length && !errors.length, problems, errors };
}
