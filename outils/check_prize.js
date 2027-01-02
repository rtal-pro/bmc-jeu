// Dédou, gagné au 421 (D121), par les vrais boutons : un abandon ou une défaite remet la série à zéro ; trois victoires de suite, rechargement compris, le
// donnent une seule fois ; équipe pleine, il attend au refuge. Sa fiche le montre dans le sac. Son combat : outils/check_prize_fight.js.
// Usage : node outils/run_page.cjs outils/check_prize.js
// SHOTS=<dossier> : des captures, sur ordinateur et téléphone.
async (page, site) => {
  const CODE = "BMC-192", KEY = "bmc-jeu-sac-2", problems = [], errors = [], check = (ok, text) => ok || problems.push(text);
  page.on("pageerror", (error) => errors.push(error.message));
  page.setDefaultTimeout(20000);
  await page.emulateMedia({ reducedMotion: "reduce" });                // les dés se posent sans rouler : check_pastime.js les regarde
  const shot = (name) => process.env.SHOTS && page.screenshot({ path: site.path.join(process.env.SHOTS, `prize_${name}.png`) });
  const load = async (query) => {
    await page.goto(`${site.page}?${query}carte=estaminet-bas&x=3&y=8&h=20&compagnon=0`);
    await page.waitForFunction(() => window.__pret === true && !LOADING.isOpen(), null, { timeout: 90000 });
  };
  const table = page.locator("#des421"), button = (id) => table.locator(`#${id}`);
  const owned = () => page.evaluate((code) => {
    const { creatures, team, records, wild } = window.__demo.profile, all = creatures.filter((one) => one.code === code);
    return { count: all.length, level: all[0]?.level,
      inTeam: all.some((one) => team.includes(one.id)), streak: records.felix421, seen: wild.seen.includes(code) };
  }, CODE);
  // Les dés sont vrais ; seul le hasard est choisi : 421 pour celui qui doit gagner, 322 pour l'autre.
  const luck = (player) => page.evaluate((wins) => {
    let turn = 0;
    Math.random = () => {
      const felix = /\bopponent\b/.test(new Error().stack), dice = felix === wins ? [3, 2, 2] : [4, 2, 1];
      return (dice[turn++ % 3] - 0.5) / 6;
    };
  }, player);
  async function sit() {
    await page.evaluate(() => {
      const { partie, avance } = window.__demo, map = partie.espaces[partie.espace].cartes[0];
      Object.assign(partie.heros, { x: 2 + map.ox, y: 8 + map.oy, dir: 2, mouv: null });
      avance(1200);
    });
    await page.keyboard.press("Space");
    await table.waitFor();
  }
  async function play(win) {
    await luck(win);
    for (let i = 0; i < 90; i++) {
      const text = await table.textContent();
      if (text.includes("Partie terminée")) return text;
      const next = text.includes("Le défi de Félix") ? ["start421"] : ["next421", "stop421", "roll421"];
      for (const id of next) if (await button(id).count()) { await button(id).click(); break; }
    }
    problems.push("la partie ne finit pas");
    return "";
  }
  const again = () => button("next421").click();

  // La série : une victoire, puis un abandon.
  await load("sac=neuf&");
  await sit();
  const saying = await table.locator(".welcome p").last().textContent();
  check(/^« .+ »$/.test(saying), `pas de dicton (D127) : ${saying}`);
  await shot("dicton");
  await play(true);
  check((await owned()).streak === 1, `une victoire : série ${(await owned()).streak}`);
  await again();
  await button("roll421").click();
  await button("leave421").click();
  check(/remise à zéro/.test(await table.textContent()), "l'abandon ne prévient pas");
  await button("quit421").click();
  check((await owned()).streak === 0, `abandon : série ${(await owned()).streak}`);
  // Une défaite aussi ; puis deux victoires, la partie rechargée, et la troisième.
  await sit();
  await play(true);
  await again();
  await play(false);
  check((await owned()).streak === 0, `défaite : série ${(await owned()).streak}`);
  await again();
  await play(true);
  await again();
  await play(true);
  check((await owned()).streak === 2 && (await owned()).count === 0, `deux victoires : ${JSON.stringify(await owned())}`);
  await page.keyboard.press("Escape");
  const before = await page.evaluate(() => window.__demo.profile.creatures.map((one) => one.level));
  await load("");
  await sit();
  check(/Série 2\/3/.test(await table.textContent()), "la série ne survit pas au rechargement");
  const said = await play(true), won = await owned();
  check(/rejoint ton équipe/.test(said) && /Dédou/.test(said), `annonce : ${said.slice(0, 200)}`);
  check(won.count === 1 && won.inTeam && won.seen && won.level === (before[0] ?? won.level), `reçu : ${JSON.stringify(won)}`);
  await page.waitForFunction(() => document.querySelector("#des421 img")?.naturalWidth > 0, null, { timeout: 5000 })
    .catch(() => problems.push("son image manque"));
  await shot("gagne");
  for (const [width, height] of [[915, 412], [390, 800]]) {
    await page.setViewportSize({ width, height });
    await shot(`gagne_${width}`);
    const out = await table.evaluate((one) => [one, ...one.querySelectorAll("button, img")].some((part) => {
      const { top, bottom, left, right } = part.getBoundingClientRect();
      return top < 0 || left < 0 || bottom > innerHeight || right > innerWidth;
    }));
    check(!out, `${width} × ${height} : la victoire dépasse de l'écran`);
  }
  await page.setViewportSize({ width: 1180, height: 820 });
  await again();
  await play(true);
  check((await owned()).count === 1, "une quatrième victoire en donne un deuxième");
  await page.keyboard.press("Escape");
  await load("");
  check((await owned()).count === 1 && (await owned()).inTeam, "il n'est plus là après rechargement");

  // Le sac : son dessin et ses attaques.
  const bag = async (...given) => {
    await page.evaluate((list) => window.__demo.satchel.toggle(true, ...list), given);
    return (await page.waitForSelector('iframe[title="Le sac de Quinquin"]')).contentFrame();
  };
  let frame = await bag("bestiaire");
  await frame.waitForFunction(() => window.BESTIAIRE || typeof BESTIAIRE !== "undefined");
  await frame.evaluate(() => BESTIAIRE.va(192));
  await page.waitForTimeout(700);
  await shot("bestiaire");
  const card = await frame.evaluate(() => document.body.innerText);
  check(/Dédou/i.test(card) && /Farfelu/i.test(card), "sa fiche ne le montre pas");
  await page.evaluate(() => window.__demo.satchel.toggle(false));

  // Équipe pleine : au refuge.
  await load("sac=neuf&");
  await page.evaluate(() => {
    const { profile } = window.__demo;
    profile.creatures = [1, 2, 3, 4, 5, 6].map((id) => ({ id, code: "BMC-005", level: 9, xp: 0, trust: 50 }));
    Object.assign(profile, { team: [1, 2, 3, 4, 5, 6], starter: 1, records: { felix421: 2 } });
  });
  await sit();
  const full = await play(true), stored = await owned();
  check(/refuge/.test(full) && stored.count === 1 && !stored.inTeam && stored.level === 9, `équipe pleine : ${JSON.stringify(stored)}`);
  const saved = await page.evaluate((key) => localStorage.getItem(key), KEY);
  check(saved.includes(CODE), "il n'est pas enregistré");
  return { ok: !problems.length && !errors.length, problems, errors, won };
}
