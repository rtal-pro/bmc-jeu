// L'animation du début d'une partie (D103) : une partie neuve la joue, une partie commencée non ; le jeu se charge derrière sans bouger ;
// « Passer », Échap et sa fin rendent la main tout de suite ; passée avant que le jeu soit prêt, elle laisse l'écran de chargement ;
// « Tout recommencer » la rejoue ; le bouton coupe et remet le son.
// Usage : node outils/run_page.cjs outils/check_intro.js 1 1180 620
async (page, site) => {
  const problems = [], errors = [], check = (ok, text) => ok || problems.push(text);
  page.on("pageerror", (error) => errors.push(error.message));
  await page.addInitScript(() => { window.__withoutLoading = false; });
  const state = () => page.evaluate(() => {
    const video = document.querySelector("#intro video");
    return { open: INTRO.isOpen(), at: video?.currentTime, muted: video?.muted, paused: video?.paused, sound: document.getElementById("introSound")?.textContent, clock: window.__demo?.profile.clock };
  });
  const ready = () => page.waitForFunction(() => window.__pret === true, null, { timeout: 60000 });
  const moves = async (name) => {
    const from = (await state()).clock;
    await page.waitForFunction((was) => window.__demo.profile.clock > was, from, { timeout: 2000 }).catch(() => problems.push(`${name} : la partie ne commence pas`));
  };
  const open = () => page.goto(site.page, { waitUntil: "commit" });

  // Jusqu'au bout : le jeu est prêt derrière, et rien n'y bouge.
  await open();
  await page.waitForFunction(() => document.querySelector("#intro video")?.currentTime > 0.3, null, { timeout: 20000 });
  const playing = await state();
  await ready();
  await page.waitForFunction(() => !document.getElementById("charge"), null, { timeout: 30000 });
  const before = await state();
  await page.keyboard.press("ArrowRight", { delay: 60 });
  await page.waitForTimeout(400);
  const after = await state();
  check(after.open && after.at > playing.at && after.clock === before.clock, `le jeu n'attend pas l'animation : ${JSON.stringify([before, after])}`);
  await page.locator("#introSound").click();
  const turned = await state();
  check(turned.muted !== after.muted && turned.sound !== after.sound, `le bouton du son : ${JSON.stringify([after, turned])}`);
  const length = await page.evaluate(() => document.querySelector("#intro video").duration);
  check(length > 53 && length < 54, `la vidéo dure ${length} s`);
  await page.evaluate(() => { const video = document.querySelector("#intro video"); video.currentTime = video.duration - 0.5; });
  await page.waitForFunction(() => !INTRO.isOpen(), null, { timeout: 5000 });
  await moves("à la fin");
  await page.waitForFunction(() => !document.getElementById("intro"), null, { timeout: 5000 }).catch(() => problems.push("l'animation reste dans la page"));

  // Quitter la page enregistre la partie : commencée, elle ne la revoit pas ; recommencer, si.
  await open();
  await page.waitForFunction(() => typeof INTRO === "object");
  check(!(await state()).open, "une partie commencée rejoue l'animation");
  await ready();
  await page.waitForFunction(() => !LOADING.isOpen(), null, { timeout: 30000 });
  await page.evaluate(() => { window.__demo.partie.dialogue = null; });      // « Rejouer » attend la fin d'une parole
  await page.locator("#settings").click();
  await page.locator("#restart").click();
  await Promise.all([page.waitForNavigation({ waitUntil: "commit" }), page.locator(".decision button", { hasText: "Tout recommencer" }).click()]);
  await page.waitForFunction(() => typeof INTRO === "object" && typeof LOADING === "object");
  check((await state()).open, "une partie recommencée ne joue pas l'animation");

  // Passée tout de suite : l'écran de chargement prend le relais, puis le jeu. Passée une fois le jeu prêt : on joue aussitôt.
  await page.keyboard.press("Escape");
  const early = await page.evaluate(() => ({ open: INTRO.isOpen(), loading: LOADING.isOpen(), pret: !!window.__pret }));
  check(!early.open && early.loading && !early.pret, `passée trop tôt : ${JSON.stringify(early)}`);
  await ready();
  await page.waitForFunction(() => !LOADING.isOpen(), null, { timeout: 30000 });
  await moves("passée tôt");
  await page.goto(`${site.page}?prologue=1`, { waitUntil: "commit" });
  await ready();
  await page.waitForFunction(() => !document.getElementById("charge"), null, { timeout: 30000 });
  await page.locator("#introSkip").click();
  await moves("passée quand le jeu est prêt");
  return { ok: !problems.length && !errors.length, problems, errors, playing };
}
