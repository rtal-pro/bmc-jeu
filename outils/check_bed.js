// Dormir (D129), par les vrais boutons : au lit de Quinquin, jusqu'au matin et jusqu'au soir ; l'équipe ne guérit pas, l'heure est gardée, et le lit ne sert
// ni pendant le prologue, ni chez sa sœur.
// Usage : node outils/run_page.cjs outils/check_bed.js
// SHOTS=<dossier> : des captures, sur ordinateur et téléphone.
async (page, site) => {
  const problems = [], errors = [], check = (ok, text) => ok || problems.push(text);
  page.on("pageerror", (error) => errors.push(error.message));
  page.setDefaultTimeout(15000);
  const shot = (name) => process.env.SHOTS && page.screenshot({ path: site.path.join(process.env.SHOTS, `lit_${name}.png`) });
  const load = async (query) => {
    await page.goto(`${site.page}?${query}&compagnon=0`);
    await page.waitForFunction(() => window.__pret === true && !LOADING.isOpen(), null, { timeout: 90000 });
  };
  const hour = () => page.evaluate(() => JSON.parse(localStorage.getItem("bmc-jeu") ?? "{}").heure);
  const answers = page.locator("#dialogue .choix-rencontre button");
  const stand = (x, y, dir) => page.evaluate((place) => {
    Object.assign(window.__demo.partie.heros, { ...place, mouv: null });
    window.__demo.avance(2);
  }, { x, y, dir });
  async function sleep(which) {
    await page.keyboard.press("Space");
    await answers.first().waitFor();
    await page.waitForTimeout(400);
    await answers.nth(which).click();
    await page.waitForFunction(() => window.__demo.partie.transition);
  }
  const woken = () => page.waitForFunction(() => !window.__demo.partie.transition, null, { timeout: 15000 });

  await load("sac=neuf&carte=quinquin-haut&x=2&y=5&h=22");
  const hurt = await page.evaluate(() => {
    const { profile } = window.__demo;
    profile.creatures[0].health = 40;
    return JSON.stringify(profile.creatures);
  });
  await stand(2, 5, 2);
  await page.waitForTimeout(300);
  await shot("devant");
  await page.keyboard.press("Space");
  await answers.first().waitFor();
  check(/Il est 22 h/.test(await page.locator("#dialogue").textContent()), `question : ${await page.locator("#dialogue").textContent()}`);
  for (const [width, height] of [[667, 375], [390, 800], [1180, 820]]) {
    await page.setViewportSize({ width, height });
    await page.waitForTimeout(250);
    await shot(`choix_${width}`);
    check(await answers.evaluateAll((all) => all.length === 3 && all.every((one) => {
      const { top, bottom, left, right } = one.getBoundingClientRect();
      return top >= 0 && left >= 0 && bottom <= innerHeight && right <= innerWidth;
    })), `${width} × ${height} : un choix dépasse`);
  }
  await answers.nth(2).click();
  await page.waitForTimeout(300);
  check(await page.evaluate(() => !window.__demo.partie.transition), "rester debout l'endort");
  await sleep(0);
  await page.waitForTimeout(1100);
  await shot("nuit");
  await woken();
  await shot("matin");
  check(Math.abs(await hour() - 7) <= 0.25, `le matin : ${await hour()} h`);
  const where = await page.evaluate(() => [window.__demo.partie.espace, window.__demo.partie.heros.x, window.__demo.partie.heros.y]);
  check(where.join() === "quinquin-haut,2,5", `réveillé en ${where}`);
  check(await page.evaluate(() => JSON.stringify(window.__demo.profile.creatures)) === hurt, "dormir change les bestioles");
  check(await page.evaluate(() => window.__demo.partie.pnjs.some((one) => one.id === "solange" && one.espace)), "Solange n'est pas revenue");
  await sleep(1);
  await woken();
  check(Math.abs(await hour() - 18) <= 0.25, `le soir : ${await hour()} h`);
  await load("carte=quinquin-haut&x=2&y=5");
  check(Math.abs(await hour() - 18) <= 0.5, `après rechargement : ${await hour()} h`);

  // Au doigt, de loin.
  await stand(5, 6, 0);
  const box = await page.evaluate(() => {
    const view = window.__demo.rendu.vue, { left, top } = document.querySelector("canvas").getBoundingClientRect();
    return [left + (1.5 - view.camX) * view.px, top + (6.5 - view.camY) * view.px];
  });
  await page.mouse.click(...box);
  await answers.first().waitFor().catch(() => problems.push("le lit ne se touche pas"));
  await answers.nth(2).click().catch(() => {});

  // Le lit de sa sœur, puis le prologue.
  await stand(8, 5, 3);
  await page.keyboard.press("Space");
  await page.waitForTimeout(400);
  const sisters = await page.evaluate(() => !document.getElementById("dialogue").hidden && /Dormir/.test(document.querySelector("#dialogue .qui").textContent));
  check(!sisters, "il dort chez sa sœur");
  await page.evaluate(() => { window.__demo.profile.story.given = false; window.__demo.partie.dialogue = null; });
  await stand(2, 5, 2);
  await page.keyboard.press("Space");
  await page.waitForTimeout(400);
  check(!await answers.count(), "il dort pendant le prologue");
  return { ok: !problems.length && !errors.length, problems, errors };
}
