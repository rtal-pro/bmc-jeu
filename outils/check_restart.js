// Rejouer (D82) : le bouton demande confirmation ; « Continuer » garde la partie, « Tout recommencer » l'efface et ramène au
// réveil, même après le dernier enregistrement de la page qui se ferme. Rien ne s'ouvre pendant une parole.
// Usage : node outils/run_page.cjs outils/check_restart.js
async (page, site) => {
  const KEY = "bmc-jeu-sac-2", problems = [], errors = [];
  const check = (ok, text) => ok || problems.push(text);
  page.on("pageerror", (error) => errors.push(error.message));
  const ready = () => page.waitForFunction(() => window.__pret === true, null, { timeout: 90000 });
  const state = () => page.evaluate((key) => ({
    asking: document.querySelector("#dialogue").classList.contains("decision") && !document.querySelector("#dialogue").hidden,
    saved: JSON.parse(localStorage.getItem(key) ?? "null"), bricks: window.__demo.profile.bricks, bag: window.__demo.profile.story.bag, map: window.__demo.partie.espace
  }), KEY);
  const answer = (name) => page.locator("#dialogue .choix-rencontre button", { hasText: name }).click();

  // Une partie avancée, enregistrée par le jeu lui-même en quittant la page.
  await page.goto(`${site.page}?sac=neuf`);
  await ready();
  await page.evaluate(() => { window.__demo.profile.bricks = 777; });
  await page.goto(site.page);
  await ready();
  let now = await state();
  check(now.bricks === 777 && now.map === "marsh", `la partie avancée n'est pas reprise : ${JSON.stringify([now.bricks, now.map])}`);

  await page.evaluate(() => { window.__demo.partie.dialogue = { nom: "Papa", lignes: ["…"], i: 0 }; });
  await page.click("#settings");
  await page.click("#restart");
  check(!(await state()).asking, "la question s'ouvre pendant une parole");
  await page.evaluate(() => { window.__demo.partie.dialogue = null; });

  await page.click("#settings");
  await page.click("#restart");
  check((await state()).asking, "la question ne s'ouvre pas");
  await answer("Continuer");
  now = await state();
  check(!now.asking && now.bricks === 777 && now.saved?.bricks === 777, "« Continuer » a touché à la partie");

  await page.click("#settings");
  await page.click("#restart");
  await page.evaluate(() => { window.__pret = false; });
  await answer("Tout recommencer");
  await ready();
  now = await state();
  check(now.bricks === 0 && now.bag === false && now.map === "quinquin-haut", `la partie neuve ne part pas du réveil : ${JSON.stringify([now.bricks, now.bag, now.map])}`);
  check(now.saved?.bricks !== 777, "l'ancienne partie est encore enregistrée");

  // La roue dentée tient dans l'écran d'un téléphone, sans couvrir le nom du lieu.
  const boxes = {};
  for (const [name, width, height] of [["portrait", 390, 844], ["paysage", 844, 390]]) {
    await page.setViewportSize({ width, height });
    const [title, gear] = await page.evaluate(() => [".marque", "#settings"].map((one) => { const { left, right } = document.querySelector(one).getBoundingClientRect(); return [left, right]; }));
    boxes[name] = [title, gear];
    check(title[1] <= gear[0] && gear[1] <= width, `${name} : l'en-tête se chevauche ou déborde`);
  }
  return { ok: !problems.length && !errors.length, problems, errors, boxes };
}
