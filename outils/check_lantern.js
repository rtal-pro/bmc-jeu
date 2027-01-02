// La lanterne du marais (D126), par les vrais boutons : Léon la propose à 80 d'honneur, puis Albert, Mémère Germaine, les trois lueurs dans le désordre et
// rechargement compris, Léon trop tôt, l'approche ratée puis réussie ; Lumibave rejoint l'équipe une seule fois.
// Usage : node outils/run_page.cjs outils/check_lantern.js
// SHOTS=<dossier> : des captures, sur ordinateur et téléphone.
async (page, site) => {
  const CODE = "BMC-193", problems = [], errors = [], check = (ok, text) => ok || problems.push(text);
  page.on("pageerror", (error) => errors.push(error.message));
  page.setDefaultTimeout(15000);
  const shot = (name) => process.env.SHOTS && page.screenshot({ path: site.path.join(process.env.SHOTS, `lantern_${name}.png`) });
  const load = async (query) => {
    await page.goto(`${site.page}?${query}&compagnon=0`);
    await page.waitForFunction(() => window.__pret === true && !LOADING.isOpen(), null, { timeout: 90000 });
  };
  const quest = () => page.evaluate(() => window.__demo.profile.quests.lantern);
  const said = () => page.evaluate(() => window.__demo.partie.dialogue?.lignes.join(" ") ?? "");
  const answers = page.locator("#dialogue .choix-rencontre button");
  // Se mettre devant lui et lui parler, à la touche ; rend ses répliques.
  async function talk(who) {
    await page.evaluate((id) => {
      const { partie, avance } = window.__demo, { heros, pnjs } = partie, one = pnjs.find((other) => other.id === id), space = partie.espaces[partie.espace];
      const [dx, dy, dir] = [[0, 1, 1], [1, 0, 2], [-1, 0, 3], [0, -1, 0]].find(([x, y]) => {
        const cell = space.cases[(one.y + y) * space.l + one.x + x];
        return cell && !cell.bloque && !pnjs.some((other) => other.espace === one.espace && other.x === one.x + x && other.y === one.y + y);
      });
      Object.assign(heros, { x: one.x + dx, y: one.y + dy, dir, mouv: null, etage: one.etage, etagePrec: one.etage });
      avance(1);
    }, who);
    await page.keyboard.press("Space");
    await page.waitForFunction(() => window.__demo.partie.dialogue, null, { timeout: 5000 }).catch(() => problems.push(`${who} ne répond pas`));
    await page.waitForTimeout(100);
    return said();
  }
  async function hearOut() {
    for (let i = 0; i < 24 && await said(); i++) {
      await page.keyboard.press("Space");
      await page.waitForTimeout(90);
    }
  }
  const honor = (score) => page.evaluate((value) => { window.__demo.profile.wild.respect = value; }, score);

  await load("sac=neuf&carte=marsh&x=165&y=53&h=10");
  await honor(79);
  check(!/tenir sa langue/.test(await talk("leon")), "proposée à 79");
  await hearOut();
  await honor(80);
  await page.waitForTimeout(400);
  await shot("bulle");
  check(/tenir sa langue/.test(await talk("leon")), "Léon ne la propose pas");
  await hearOut();
  await answers.first().click();
  check((await quest())?.step === 0, `acceptée : ${JSON.stringify(await quest())}`);

  await load("carte=chantier-bas&x=5&y=6&h=10");
  check(/ruban d’argent/.test(await talk("albert")), "Albert se tait");
  await hearOut();
  await load("carte=herboristerie-bas&x=2&y=3&h=10");
  check(/bave de Lumibave/.test(await talk("memere-germaine")), "Germaine se tait");
  await hearOut();
  check((await quest()).step === 2, `après Germaine : ${JSON.stringify(await quest())}`);

  // Les lueurs, la dernière d'abord.
  await load("carte=marsh&x=165&y=53&h=15");
  await page.waitForTimeout(600);
  await shot("traces");
  check(/à l’ouest de la cabane/.test(await talk("leon")), "Léon ne donne pas l'indice");
  await hearOut();
  const walk = (x, y) => page.evaluate(([a, b]) => {
    Object.assign(window.__demo.partie.heros, { x: a, y: b, mouv: null });
    window.__demo.avance(25);
  }, [x, y]);
  await walk(169, 54);
  check((await quest()).lights?.join() === "2", `première lueur : ${JSON.stringify(await quest())}`);
  await load("carte=marsh&x=165&y=53&h=15");
  check((await quest()).lights?.join() === "2", "la lueur trouvée est oubliée");
  await walk(161, 53);
  await walk(165, 56);
  check((await quest()).step === 3, `trois lueurs : ${JSON.stringify(await quest())}`);
  check(/Reviens près d’ma cabane/.test(await talk("leon")), "Léon n'attend pas le soir");
  await hearOut();
  check(!await page.locator("#approche").count(), "l'approche s'ouvre trop tôt");

  // Le soir : un pas de travers, puis les cinq pas.
  await load("carte=marsh&x=165&y=53&h=23");
  await page.evaluate(() => window.__demo.avance(2));
  check(/Éteindre ma lampe/.test(await talk("leon")), "Léon n'est pas là à 23 h");
  await hearOut();
  const box = page.locator("#approche"), press = box.locator(".pas"), state = (key) => page.waitForSelector(`#approche[data-state=${key}]`);
  await box.waitFor();
  const clock = () => page.evaluate(() => window.__demo.profile.clock), before = await clock();
  const fits = (name) => box.evaluate((one) => [one, ...one.querySelectorAll("button, strong, p")].every((part) => {
    const { top, bottom, left, right } = part.getBoundingClientRect();
    return top >= 0 && left >= 0 && bottom <= innerHeight && right <= innerWidth;
  })).then((ok) => check(ok, `${name} : la scène dépasse de l'écran`));
  for (const [width, height] of [[667, 375], [390, 800], [1180, 820]]) {
    await page.setViewportSize({ width, height });
    await page.waitForTimeout(350);
    await fits(`${width} × ${height}`);
    await shot(`approche_${width}`);
  }
  await press.click();
  await state("stop");
  await press.click();
  check(await box.getAttribute("data-state") === "retry", "un pas de travers passe");
  await page.keyboard.press("Space");
  for (let i = 0; i < 5; i++) {
    await state("go");
    await page.keyboard.press("Space");
    if (i === 2) {
      await state("stop");
      await shot("approche_stop");
    }
  }
  await state("hand");
  await shot("approche_main");
  check((await quest()).step === 3, "la bestiole est donnée avant la main tendue");
  await page.keyboard.press("Space");
  await state("done");
  check(/Lumibave rejoint ton équipe/.test(await box.textContent()), `annonce : ${await box.textContent()}`);
  check(await clock() === before, "le jeu continue sous la scène");
  await page.keyboard.press("Space");
  await box.waitFor({ state: "detached" });
  const owned = () => page.evaluate((code) => {
    const { creatures, team, wild, quests } = window.__demo.profile, all = creatures.filter((one) => one.code === code);
    return { count: all.length, inTeam: all.every((one) => team.includes(one.id)), seen: wild.seen.includes(code), done: quests.lantern.done > 0 };
  }, CODE);
  const wanted = JSON.stringify({ count: 1, inTeam: true, seen: true, done: true });
  check(JSON.stringify(await owned()) === wanted, `reçu : ${JSON.stringify(await owned())}`);
  await load("carte=marsh&x=165&y=53&h=23");
  check(JSON.stringify(await owned()) === wanted, `après rechargement : ${JSON.stringify(await owned())}`);
  check(!/Éteindre ma lampe/.test(await talk("leon")), "Léon la redonne");
  await hearOut();

  // Le sac : sa fiche, et le défi réussi au profil.
  const bag = async (...given) => {
    await page.evaluate((list) => window.__demo.satchel.toggle(true, ...list), given);
    return (await page.waitForSelector('iframe[title="Le sac de Quinquin"]')).contentFrame();
  };
  const frame = await bag("bestiaire");
  await frame.waitForFunction(() => typeof BESTIAIRE !== "undefined");
  await frame.evaluate(() => BESTIAIRE.va(193));
  await page.waitForTimeout(600);
  await shot("bestiaire");
  check(/Lumibave/i.test(await frame.evaluate(() => document.body.innerText)), "sa fiche manque");
  await frame.locator(".nav a", { hasText: "Profil" }).click();
  await page.waitForTimeout(400);
  const card = await frame.evaluate(() => document.body.textContent);
  check(/La lanterne du marais\s*Réussie/.test(card), "le défi n'est pas réussi au profil");
  await shot("profil");
  return { ok: !problems.length && !errors.length, problems, errors };
}
