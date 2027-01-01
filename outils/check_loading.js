// L'écran de chargement (D91), en 1180 × 620, puis en mouvement réduit : il s'affiche avant les données, il avance sans revenir en
// arrière ni se figer longtemps, il cache le jeu qui l'attend sans bouger, aucune touche n'y arrive, puis il s'en va ; une page en
// panne le retire tout de suite.
// Usage : node outils/run_page.cjs outils/check_loading.js 1 1180 620
async (page, site) => {
  const problems = [], errors = [], runs = {};
  const check = (ok, text) => ok || problems.push(text);
  page.on("pageerror", (error) => errors.push(error.message));
  await page.addInitScript(() => {
    window.__withoutLoading = false;
    window.__withoutIntro = true;                        // l'animation du début a son contrôle, check_intro.js
    const seen = window.__seen = { first: null, last: null, longest: 0, shares: [], texts: new Set(), gone: null, startedAt: null, stepsBehind: 0 };
    const look = (time) => {
      const screen = document.getElementById("charge");
      if (screen) {
        seen.first ??= time;
        if (seen.last !== null) seen.longest = Math.max(seen.longest, time - seen.last);
        seen.last = time;
        seen.shares.push(Number(screen.style.getPropertyValue("--p")));
        seen.texts.add(screen.querySelector(".pct")?.textContent);
        if (window.__pret) {
          seen.startedAt ??= window.__demo.partie.temps ?? window.__demo.profile.clock;
          seen.stepsBehind = (window.__demo.partie.temps ?? window.__demo.profile.clock) - seen.startedAt;
        }
      } else if (seen.first !== null) seen.gone ??= time;
      requestAnimationFrame(look);
    };
    requestAnimationFrame(look);
  });
  const load = async (name) => {
    await page.goto(site.page, { waitUntil: "commit" });
    await page.waitForFunction(() => window.__pret === true, null, { timeout: 90000 });
    const before = await page.evaluate(() => ({ x: window.__demo.partie.heros.x, line: window.__demo.partie.dialogue?.i, open: LOADING.isOpen() }));
    check(before.open, `${name} : le jeu est prêt et l'écran déjà parti`);
    for (const key of ["d", "ArrowRight", "Enter", "Space"]) await page.keyboard.press(key, { delay: 60 });
    const after = await page.evaluate(() => ({ x: window.__demo.partie.heros.x, line: window.__demo.partie.dialogue?.i, open: LOADING.isOpen() }));
    check(!after.open || before.x === after.x && before.line === after.line, `${name} : une touche a atteint le jeu`);
    await page.waitForFunction(() => window.__seen.gone !== null, null, { timeout: 60000 });
    const seen = await page.evaluate(() => ({ ...window.__seen, texts: [...window.__seen.texts], script: performance.getEntriesByName("first-contentful-paint")[0]?.startTime }));
    const { shares, texts, ...rest } = seen;
    runs[name] = { ...rest, images: shares.length };
    check(seen.script < 1500, `${name} : premier dessin à ${seen.script} ms`);
    check(shares.every((share, index) => !index || share >= shares[index - 1]) && shares.at(-1) === 1, `${name} : la barre recule ou ne finit pas`);
    check(!texts.some((text) => text?.startsWith("-")), `${name} : une avancée négative`);
    check(seen.stepsBehind === 0, `${name} : la partie avance derrière l'écran (${seen.stepsBehind})`);
    const clock = () => page.evaluate(() => window.__demo.profile.clock);
    const at = await clock();
    await page.waitForTimeout(1000);
    check(await clock() > at, `${name} : la partie ne commence pas`);
  };
  await load("normal");
  await page.emulateMedia({ reducedMotion: "reduce" });
  await load("mouvement réduit");
  await page.addInitScript(() => { HTMLCanvasElement.prototype.getContext = ((get) => function (kind, ...rest) { return kind === "webgl2" ? null : get.call(this, kind, ...rest); })(HTMLCanvasElement.prototype.getContext); });
  await page.goto(site.page, { waitUntil: "commit" });
  await page.waitForFunction(() => document.getElementById("panne")?.hidden === false, null, { timeout: 90000 });
  check(await page.evaluate(() => !document.getElementById("charge")), "la panne reste cachée sous l'écran de chargement");
  return { ok: !problems.length && !errors.length, problems, errors, runs };
}
