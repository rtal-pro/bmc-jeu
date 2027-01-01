// Le jeu sur un téléphone (D104) : le premier toucher demande le plein écran, une seule fois, et le bouton du haut aussi ; l'image du
// jeu, l'animation du début et le combat vont jusqu'aux bords ; couché ou droit, ni l'en-tête ni le panneau des quêtes ne se
// chevauchent avec les flèches, et la leçon des cadeaux y tient. Un ordinateur n'a pas le bouton et ne passe pas en plein écran.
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
  await phone.locator("#fullscreen").tap();
  check(await asked(phone) === 1, `le bouton : ${await asked(phone)} demande(s) de plein écran`);
  for (const [width, height] of [[915, 412], [815, 360], [800, 300], [390, 844]]) {
    await phone.setViewportSize({ width, height });
    await phone.waitForTimeout(300);
    const [game, title, full, restart, open, tracker, arrows] = await boxes(["#jeu", ".marque", "#fullscreen", "#restart", "#ouvrir", "#tracker", ".croix"]);
    check(covers(game, width, height), `${width} × ${height} : l'image ne va pas jusqu'aux bords`);
    check(title.right <= full.left && full.right <= restart.left && restart.right <= open.left && open.right <= width, `${width} × ${height} : l'en-tête se chevauche`);
    check(tracker.bottom <= arrows.top, `${width} × ${height} : les quêtes passent sous les flèches (${tracker.bottom} / ${arrows.top})`);
  }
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
