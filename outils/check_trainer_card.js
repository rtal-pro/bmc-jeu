// La fiche de dresseur et le guide de l'honneur (D124), par les vrais boutons : l'onglet Profil du sac, ses chiffres, les deux défis ; Échap ferme la fiche
// sans fermer le sac ; le guide s'ouvre pendant une rencontre, et l'honneur bouge de deux points, sauf pour un doublon.
// Usage : node outils/run_page.cjs outils/check_trainer_card.js
// SHOTS=<dossier> : des captures, sur ordinateur et téléphone.
async (page, site) => {
  const problems = [], errors = [], check = (ok, text) => ok || problems.push(text);
  page.on("pageerror", (error) => errors.push(error.message));
  page.setDefaultTimeout(15000);
  const shot = (name) => process.env.SHOTS && page.screenshot({ path: site.path.join(process.env.SHOTS, `fiche_${name}.png`) });
  const SIZES = [[1180, 820], [844, 390], [667, 375], [390, 800]];
  await page.goto(`${site.page}?sac=neuf&carte=marsh`);
  await page.waitForFunction(() => window.__pret === true && !LOADING.isOpen(), null, { timeout: 90000 });
  const load = (change) => page.evaluate((given) => Object.assign(window.__demo.profile, given), change);
  await load({
    creatures: [["BMC-003", false], ["BMC-005", false], ["BMC-005", false], ["BMC-011", true], ["BMC-191", false], ["BMC-192", false]]
      .map(([code, caught], index) => ({ id: index + 1, code, caught, level: 8, xp: 0, trust: 50 })),
    team: [1, 2, 3, 4, 5, 6], starter: 1, records: { felix421: 3, battleWins: 12 }
  });
  await page.evaluate(() => {
    const { profile } = window.__demo;
    profile.wild.respect = 64;
    profile.quests["don-solange"] = { step: 0 };
  });
  const bag = async () => {
    await page.evaluate(() => window.__demo.satchel.toggle(true));
    return (await page.waitForSelector('iframe[title="Le sac de Quinquin"]')).contentFrame();
  };
  let frame = await bag();
  for (const [width, height] of SIZES) {
    await page.setViewportSize({ width, height });
    await page.waitForTimeout(250);
    if (height > width) await frame.click("#t-droit");               // le sac demande de tourner le téléphone : on reste debout
    await shot(`sac_${width}`);
    const boxes = await frame.evaluate(() => [...document.querySelectorAll(".nav a")].filter((one) => one.offsetParent).map((one) => {
      const { left, right, top, bottom } = one.getBoundingClientRect(), title = document.querySelector(".bourse").getBoundingClientRect();
      return { name: one.textContent, out: left < 0 || right > innerWidth || top < 0 || bottom > innerHeight,
        over: title.right > left + 1 && title.left < right && title.bottom > top + 1 && title.top < bottom };
    }));
    check(boxes.length === 5 && !boxes.some((one) => one.out || one.over), `${width} × ${height} : onglets ${JSON.stringify(boxes)}`);
    await frame.click("#profil");
    await frame.waitForSelector("#dresseur[open]");
    const card = await frame.evaluate(() => {
      const one = document.getElementById("dresseur"), { left, right, top, bottom } = one.getBoundingClientRect();
      return { text: one.innerText.replace(/\s+/g, " "), inside: left >= 0 && top >= 0 && right <= innerWidth && bottom <= innerHeight && one.scrollWidth <= one.clientWidth,
        pictures: [...one.querySelectorAll("img")].every((image) => image.naturalWidth > 0) };
    });
    check(card.inside && card.pictures, `${width} × ${height} : la fiche dépasse, ou il manque une image`);
    for (const wanted of ["Ami des bestioles", "64 / 100", "Adoptées 2", "Capturées 1", "En équipe 6/6", "Victoires 12", "421 de Félix Réussi", "Solange En cours", "1/2"]) {
      check(card.text.includes(wanted), `${width} : « ${wanted} » manque dans ${card.text}`);
    }
    await shot(`fiche_${width}`);
    await page.keyboard.press("Escape");
    check(await frame.locator("#dresseur[open]").count() === 0 && await page.locator("#satchel iframe").count() === 1, "Échap ferme aussi le sac");
  }
  await page.setViewportSize({ width: 1180, height: 820 });
  await page.evaluate(() => window.__demo.satchel.toggle(false));

  // Une rencontre, comme outils/check_welcome.js : le guide, une adoption, un doublon, une capture.
  const meet = (code) => page.evaluate((wanted) => {
    const { profile, wildlife, meeting, partie } = window.__demo, hero = partie.heros;
    Math.random = () => 0;
    profile.tools.net = true;
    profile.slots = [{ id: "merveilleux", count: 9 }];
    profile.team = [1];
    const actor = wildlife.invite(wildlife.data.species.findIndex((kind) => kind.code === wanted), [[hero.x, hero.y]], false);
    actor.forme = 30;
    meeting.open(actor);
  }, code);
  const act = (id) => page.evaluate((name) => {
    document.querySelector(`#meeting [data-id="${name}"]`).click();
    window.__demo.avance(120);
  }, id);
  const panel = page.locator("#meeting"), honor = () => page.evaluate(() => window.__demo.profile.wild.respect);
  const quit = async () => {
    const scene = page.locator("dialog[aria-label='Bienvenue dans le bestiaire'] footer button");
    if (await page.evaluate(() => window.BMCAccueil?.isOpen() ?? false)) await scene.click({ timeout: 12000 });
    await act("quit");
    await page.waitForFunction(() => document.getElementById("mapReturn").hidden && document.getElementById("meeting").hidden);
  };
  await meet("BMC-006");
  check(/Honneur 64\/100 · Ami des bestioles/.test(await panel.textContent()), "la rencontre ne dit pas l'honneur");
  for (const [width, height] of SIZES) {
    await page.setViewportSize({ width, height });
    await page.waitForTimeout(150);
    const fits = (selector) => panel.evaluate((box, wanted) => [box, ...box.querySelectorAll(wanted)].every((one) => {
      const { left, right, top, bottom } = one.getBoundingClientRect();
      return left >= 0 && top >= 0 && right <= innerWidth && bottom <= innerHeight;
    }), selector);
    check(await fits("summary, .choix-rencontre button"), `${width} × ${height} : la rencontre dépasse`);
    await shot(`rencontre_${width}`);
    await panel.locator("summary").click();
    await page.waitForTimeout(150);
    check(await fits("summary"), `${width} × ${height} : le guide dépasse`);
    await shot(`guide_${width}`);
    await panel.locator("details button").click();
    check(await panel.locator(".choix-rencontre").isVisible(), "le guide ne se referme pas");
  }
  await page.setViewportSize({ width: 1180, height: 820 });
  await panel.locator("summary").click();
  await page.keyboard.press("Escape");
  check(await panel.isVisible() && !await panel.locator("details[open]").count(), "Échap ne ferme pas d'abord le guide");
  const seen = [];
  for (const [code, way, expected] of [["BMC-006", "feed", 66], ["BMC-006", "feed", 66], ["BMC-013", "net", 64]]) {
    if (seen.length) await meet(code);
    await act(way);
    if (way === "feed") await act("merveilleux");
    const text = await panel.locator(".texte").textContent(), change = expected - (seen.at(-1)?.honor ?? 64);
    seen.push({ text, honor: await honor() });
    check(seen.at(-1).honor === expected && text.includes("Honneur") === !!change, `${code} : ${JSON.stringify(seen.at(-1))}`);
    await quit();
  }
  return { ok: !problems.length && !errors.length, problems, errors, seen };
}
