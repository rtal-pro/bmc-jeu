// Ce que l'honneur change au village (D125), par les vrais boutons : un habitant accueille Quinquin selon son rang, puis dit ce qu'il avait à dire ; Félix le
// fait à sa table ; Ginette fait payer 10 % de moins dès 60, 20 % dès 80, et rachète au même prix.
// Usage : node outils/run_page.cjs outils/check_honor.js
// SHOTS=<dossier> : des captures, sur ordinateur et téléphone.
async (page, site) => {
  const problems = [], errors = [], check = (ok, text) => ok || problems.push(text);
  page.on("pageerror", (error) => errors.push(error.message));
  page.setDefaultTimeout(15000);
  const shot = (name) => process.env.SHOTS && page.screenshot({ path: site.path.join(process.env.SHOTS, `honneur_${name}.png`) });
  await page.goto(`${site.page}?sac=neuf&carte=estaminet-bas&x=3&y=8&h=20&compagnon=0`);
  await page.waitForFunction(() => window.__pret === true && !LOADING.isOpen(), null, { timeout: 90000 });
  const honor = (score) => page.evaluate((value) => { window.__demo.profile.wild.respect = value; }, score);
  // Se mettre devant lui et lui parler, à la touche ; rend ses répliques.
  async function talk(who) {
    await page.evaluate((id) => {
      const { partie, avance } = window.__demo, { heros, pnjs } = partie, one = pnjs.find((other) => other.id === id);
      const space = partie.espaces[partie.espace], map = space.cartes?.[0] ?? { ox: 0, oy: 0 };
      const free = [[0, 1, 1], [1, 0, 2], [-1, 0, 3], [0, -1, 0]].find(([dx, dy]) => {
        const at = (one.y + dy) * space.l + one.x + dx;
        return space.cases[at] && one.x + dx >= map.ox && !pnjs.some((other) => other.espace === one.espace && other.x === one.x + dx && other.y === one.y + dy) && !space.cases[at].bloque;
      });
      Object.assign(heros, { x: one.x + free[0], y: one.y + free[1], dir: free[2], mouv: null, etage: one.etage, etagePrec: one.etage });
      avance(1);
    }, who);
    await page.keyboard.press("Space");
    await page.waitForTimeout(300);
    return page.evaluate(() => window.__demo.partie.dialogue && { who: window.__demo.partie.dialogue.nom, lines: window.__demo.partie.dialogue.lignes });
  }
  const hush = () => page.evaluate(() => { window.__demo.partie.dialogue = null; });
  const wanted = { 10: /souris du comptoir/, 30: /course aux bestioles/, 50: null, 70: /coin tranquille/, 90: /oublient de râler/ };
  let usual = null;
  for (const score of [50, 10, 30, 70, 90]) {
    await honor(score);
    const said = await talk("jojo");
    if (!said) {
      problems.push(`Jojo ne répond pas à ${score}`);
      continue;
    }
    usual ??= said.lines;
    if (wanted[score]) check(wanted[score].test(said.lines[0]) && said.lines.length === usual.length + 1, `Jojo, ${score} : ${said.lines}`);
    else check(!Object.values(wanted).some((one) => one?.test(said.lines[0])), `Jojo, ${score} : ${said.lines}`);
    if (score === 90) {
      await page.waitForTimeout(1500);
      await shot("jojo");
    }
    await hush();
  }
  await talk("felix421");
  const table = await page.locator("#des421").textContent();
  check(/Ah, mon champion/.test(table) && !/saveWins|undefined/.test(table), `Félix : ${table.slice(0, 200)}`);
  await shot("felix");
  await page.locator("#leave421").click();

  // L'épicerie : le prix affiché, le prix payé, la revente.
  const seen = [];
  for (const [score, cut] of [[59, 0], [60, 10], [80, 20]]) {
    await honor(score);
    await page.evaluate(() => {
      window.__demo.profile.bricks = 100;
      window.__demo.satchel.toggle(true, "boutique");
    });
    const frame = await (await page.waitForSelector('iframe[title="Le sac de Quinquin"]')).contentFrame();
    await frame.waitForSelector("#m-grille button");
    const hello = await frame.locator("#m-msg").textContent();
    check(hello.includes(cut ? `−${cut} %` : "Dès 60 d’honneur"), `${score} : ${hello}`);
    for (const [width, height] of cut === 20 ? [[1180, 820], [1180, 640], [844, 390], [667, 375]] : []) {
      await page.setViewportSize({ width, height });
      await page.waitForTimeout(300);
      await shot(`epicerie_${width}_${height}`);
      check(await frame.evaluate(() => {
        const { bottom, right } = document.querySelector("#m-fiche [data-a=ok]").getBoundingClientRect();
        const chips = [...document.querySelectorAll(".top .bourse, .top .sw")].map((one) => one.getBoundingClientRect()).filter((one) => one.width);
        const tabs = document.querySelector(".nav").getBoundingClientRect();
        return bottom <= innerHeight && right <= innerWidth && chips.every((one) => one.left >= 0 && (one.right <= tabs.left || one.top >= tabs.bottom));
      }), `${width} × ${height} : le bouton d'achat ou un encart du haut dépasse`);
    }
    await page.setViewportSize({ width: 1180, height: 820 });
    await frame.locator("#m-fiche [data-a=ok]").click();
    const paid = 100 - await page.evaluate(() => window.__demo.profile.bricks), price = await frame.evaluate(() => OBJ.gau[3]);
    check(paid === Math.max(1, Math.round(price * (100 - cut) / 100)), `${score} : ${paid} briques payées pour ${price}`);
    await frame.click("#m-vente");
    const back = await frame.locator("#m-grille").innerText();
    seen.push({ score, paid, price, back: back.trim().replace(/\s+/g, " ") });
    await page.evaluate(() => window.__demo.satchel.toggle(false));
  }
  check(new Set(seen.map((one) => one.back.split(" ")[1])).size === 1, `la revente change : ${JSON.stringify(seen)}`);
  return { ok: !problems.length && !errors.length, problems, errors, usual, seen };
}
