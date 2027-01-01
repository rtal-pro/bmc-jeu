// Le retour à la carte (D84), joué par les vrais boutons : l'animation passe une fois, et une seule, quand un combat est gagné, perdu
// ou quitté, quand le duel du Minot finit et quand on laisse une bestiole ; l'ancien écran s'en va iris fermé, la partie l'attend, et
// toucher l'écran la passe.
// Usage : node outils/run_page.cjs outils/check_map_return.js [échelle largeur hauteur]
// SHOTS=<dossier> : des captures d'écran de l'animation après une victoire.
async (page, site) => {
  const problems = [], errors = [], runs = {}, MOVIE = 1450;
  const check = (ok, text) => ok || problems.push(text);
  page.on("pageerror", (error) => errors.push(error.message));
  await page.goto(`${site.page}?sac=neuf&carte=marsh&outils=tous`);
  await page.waitForFunction(() => window.__pret === true, null, { timeout: 90000 });
  // Un témoin, image par image : l'animation à l'écran, le combat ou la rencontre encore là, l'horloge de la partie.
  await page.evaluate(() => {
    const demo = window.__demo, canvas = document.getElementById("mapReturn");
    window.__watch = { plays: [] };
    let play = null;
    const look = (time) => {
      if (canvas.hidden) play = null;
      else {
        const pixels = canvas.getContext("2d").getImageData(canvas.width >> 1, canvas.height >> 1, 1, 1).data, behind = demo.fight.isOpen() || demo.meeting.isOpen();
        if (!play) window.__watch.plays.push(play = { start: time, clock: demo.profile.clock, closedAt: null, dark: false, painted: 0 });
        play.painted += pixels[3] > 0 ? 1 : 0;
        if (!demo.fight.isOpen() && play.closedAt === null) play.closedAt = time - play.start;
        if (!behind && play.goneAt === undefined) play.goneAt = Math.round(time - play.start);
        play.lasted = Math.round(time - play.start);
        play.stopped = demo.profile.clock === play.clock;
      }
      requestAnimationFrame(look);
    };
    requestAnimationFrame(look);
  });
  const plays = () => page.evaluate(() => window.__watch.plays.splice(0));
  const meet = () => page.evaluate(() => {
    const demo = window.__demo, hero = demo.partie.heros, wild = () => demo.wildlife.all().find((one) => !one.quest && !one.gone && !one.outcome);
    for (const one of demo.profile.creatures) delete one.hurt;                    // son équipe est soignée
    Object.assign(demo.partie, { dialogue: null, trajet: null });
    // Les sauvages ne vivent qu'autour de Quinquin : il se pose de place en place jusqu'à en voir une.
    for (let i = 0; !wild() && i < 300; i++) {
      Object.assign(hero, { x: 20 + i * 37 % 160, y: 20 + i * 23 % 160, mouv: null });
      demo.avance(2);
    }
    const actor = wild();
    Object.assign(hero, { x: actor.x, y: actor.y + 1, mouv: null });
    demo.meeting.open(actor);
  });
  const duel = () => page.evaluate(() => {
    const demo = window.__demo, hero = demo.partie.heros;
    window.__result = null;
    demo.fight.open({ kind: { code: "BMC-001", name: "Marmotte d’eau" }, x: hero.x, y: hero.y, forme: 100, duel: { first: 0 } }, (result) => { window.__result = result; });
  });
  // Le combat présente ses deux bestioles à la partie (rested, tired) : on les garde pour régler leur Forme. Branché dès que son cadre
  // paraît, avant qu'il ne démarre : plus tard, il aurait parfois déjà parlé.
  await page.evaluate(() => new MutationObserver(() => {
    const game = document.querySelector("#fight iframe")?.game;
    if (!game || game.watched) return;
    const { rested, tired } = game;
    window.__sides = [];
    game.watched = true;
    game.rested = (friend) => { window.__sides[0] = friend; rested(friend); };
    game.tired = (rival) => { window.__sides[1] = rival; tired(rival); };
  }).observe(document.getElementById("fight"), { childList: true, subtree: true }));
  // Entre dans le cadre du combat.
  const cage = async () => {
    const frame = await (await page.waitForSelector("#fight iframe", { state: "attached" })).contentFrame();
    await frame.waitForSelector("#passer:not([hidden])", { timeout: 30000 });
    await frame.click("#passer");
    await frame.waitForSelector("#attaquer", { state: "visible", timeout: 30000 });
    return frame;
  };
  // Un côté n'a plus qu'un point de Forme, et les attaques portent : le combat finit au tour suivant, par ses propres règles.
  async function finish(frame, weak) {
    for (let turn = 0; turn < 8; turn++) {
      await page.evaluate((side) => {
        const [weakest, other] = [window.__sides[side], window.__sides[1 - side]];
        weakest.forme = 1;
        other.forme = other.formeMax;
      }, weak);
      await frame.click("#attaquer");
      await page.waitForTimeout(600);                      // le menu ignore un appui trop rapproché du premier
      await frame.click(weak ? "#coups button:not([disabled]):not([hidden])" : "#passerTour");
      await frame.waitForFunction(() => document.querySelector("#terrain.termine") || document.getElementById("attaquer").offsetParent, null, { timeout: 30000 });
      if (await frame.evaluate(() => !!document.querySelector("#terrain.termine"))) return;
    }
    problems.push("le combat ne finit pas");
  }
  async function ended(name, skipped = false) {
    await page.waitForFunction(() => window.__watch.plays.length, null, { timeout: 20000 }).catch(() => {});
    if (skipped) await page.locator("#mapReturn").click({ timeout: 3000 }).catch(() => problems.push(`${name} : l'écran ne se touche pas`));
    await page.waitForFunction(() => document.getElementById("mapReturn").hidden && !window.__demo.fight.isOpen(), null, { timeout: 20000 });
    await page.waitForTimeout(400);
    const seen = await plays(), [one] = seen;
    runs[name] = one && { duree: one.lasted, ecranParti: one.goneAt, dessinee: one.painted };
    check(seen.length === 1, `${name} : jouée ${seen.length} fois`);
    if (!one) return;
    check(skipped || one.painted > 2, `${name} : rien ne se dessine`);
    check(one.stopped, `${name} : la partie avance pendant l'animation`);
    if (skipped) check(one.lasted < MOVIE, `${name} : la toucher ne la passe pas`);
    else check(one.lasted > MOVIE * 0.8 && one.lasted < MOVIE * 2 && (one.goneAt === undefined || one.goneAt > MOVIE * 0.4), `${name} : ${JSON.stringify(one)}`);
  }

  await meet();
  await page.click('#meeting [data-id="fight"]');
  await finish(await cage(), 1);
  if (process.env.SHOTS) {
    await page.waitForFunction(() => !document.getElementById("mapReturn").hidden, null, { timeout: 20000 });
    for (let i = 0; i < 16; i++) await page.screenshot({ path: site.path.join(process.env.SHOTS, `retour_${i}.png`), timeout: 60000 });
  }
  await ended("gagné");
  check(!await page.evaluate(() => window.__demo.meeting.isOpen()), "gagné : la rencontre reste ouverte");

  await duel();                                          // battu par une sauvage, Quinquin est recueilli au refuge (D116, check_defeat.js)
  await finish(await cage(), 0);
  await ended("perdu");

  await meet();
  await page.click('#meeting [data-id="fight"]');
  const left = await cage();
  await left.click("#nouveau");
  await left.click("#quitter");
  await ended("quitté");
  check(await page.evaluate(() => window.__demo.meeting.isOpen()), "quitté : on ne se retrouve pas face à la bestiole");
  await page.click('#meeting [data-id="quit"]');
  await ended("bestiole laissée");

  await duel();
  await finish(await cage(), 1);
  await ended("duel du Minot, passé", true);
  check(await page.evaluate(() => window.__result) === "won", "duel du Minot : l'issue n'arrive pas au jeu");
  return { ok: !problems.length && !errors.length, problems, errors, runs };
}
