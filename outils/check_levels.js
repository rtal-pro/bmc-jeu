// Les niveaux de départ (D92, D96) : une partie neuve commence avec une bestiole de niveau 3, une ancienne garde les siens. Les sauvages ont
// chacune un niveau tiré dans les bornes de levels/<zone>/creatures.json : le même sur leur carte, au combat et une fois recrutées.
// Usage : node outils/run_page.cjs outils/check_levels.js
async (page, site) => {
  const problems = [], errors = [], KEY = "bmc-jeu-sac-2";
  const check = (ok, text) => ok || problems.push(text);
  page.on("pageerror", (error) => errors.push(error.message));
  const [least, most] = JSON.parse(site.fs.readFileSync(site.path.join(site.root, "levels/marsh/creatures.json"), "utf8")).levels;
  const load = async (address) => {
    await page.goto(address);
    await page.waitForFunction(() => window.__pret === true, null, { timeout: 90000 });
  };
  await load(`${site.page}?sac=neuf&carte=marsh&outils=tous`);
  const starter = await page.evaluate(() => window.__demo.profile.creatures.map((one) => one.level));
  check(starter.length === 1 && starter[0] === 3, `la première bestiole n'est pas au niveau 3 : ${starter}`);

  // Une centaine de bestioles, à leur place ou invitées (l'appât, la ligne, les quêtes passent par là).
  const seen = await page.evaluate(() => {
    const demo = window.__demo, hero = demo.partie.heros, wildlife = demo.wildlife, home = { x: hero.x, y: hero.y }, placed = [], invited = [], known = new Set();
    const { places } = wildlife.data, map = wildlife.space.cartes.find((one) => one.id === "marsh");
    for (let i = 0; placed.length < 60 && i < 150; i++) {            // Quinquin passe près de leurs places : elles paraissent
      const [, , x, y] = places[i * 7 % places.length];
      Object.assign(hero, { x: x + map.ox, y: y + map.oy, mouv: null });
      demo.avance(20);
      for (const one of wildlife.all()) if (!known.has(one)) {
        known.add(one);
        placed.push(one.level);
      }
    }
    Object.assign(hero, { ...home, mouv: null });
    for (let i = 0; i < 60; i++) {
      const guest = wildlife.invite(i % wildlife.data.species.length, [[hero.x, hero.y + 1]], false);
      invited.push(guest.level);
      wildlife.adopted(guest);
    }
    return { placed, invited };
  });
  for (const [name, levels] of Object.entries(seen)) {
    check(levels.length >= 40, `${name} : trop peu de bestioles vues (${levels.length})`);
    check(levels.every((level) => Number.isInteger(level) && level >= least && level <= most), `${name} : un niveau sort de ${least} à ${most} : ${[...new Set(levels)]}`);
    for (let level = least; level <= most; level++) check(levels.includes(level), `${name} : jamais de niveau ${level}`);
  }

  // Une rencontre, au plus haut niveau de la zone : la carte le montre, le combat s'en sert, et l'épuisette le garde.
  await page.evaluate((level) => {
    const demo = window.__demo, hero = demo.partie.heros, guest = demo.wildlife.invite(0, [[hero.x, hero.y + 1]], false);
    window.__guest = Object.assign(guest, { level });
    demo.avance(60);
    demo.meeting.open(guest);
  }, most);
  const card = await page.evaluate(() => [...document.querySelectorAll(".plaques .plaque")].map((one) => one.textContent));
  check(card.includes(`Niv. ${most}`), `la carte ne montre pas « Niv. ${most} » : ${card}`);
  const fight = await page.evaluate(async () => {
    const demo = window.__demo, foes = [];
    demo.fight.open(window.__guest, () => {});
    for (let i = 0; i < 300 && !foes.length; i++) {
      await new Promise((done) => setTimeout(done, 50));
      const game = document.querySelector("#fight iframe")?.game;
      if (game?.tired && !game.watched) {
        const { tired } = game;
        Object.assign(game, { watched: true, tired: (rival) => { foes.push(rival.niveau); tired(rival); } });
      }
    }
    return foes;
  });
  check(fight[0] === most, `au combat, elle est au niveau ${fight[0]} au lieu de ${most}`);

  // Une ancienne partie garde ses niveaux.
  await load(`${site.page}?sac=neuf&carte=marsh`);
  await page.evaluate(() => { window.__demo.profile.creatures[0].level = 5; });
  await load(site.page);
  const kept = await page.evaluate((key) => [window.__demo.profile.creatures[0].level, JSON.parse(localStorage.getItem(key))?.creatures?.[0]?.level], KEY);
  check(kept[0] === 5, `une partie enregistrée au niveau 5 revient au niveau ${kept[0]}`);
  return { ok: !problems.length && !errors.length, problems, errors, starter, card, fight, kept };
}
