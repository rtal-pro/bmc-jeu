// Le 421 de Félix (D120), par les vrais boutons : lui parler ouvre la table, sa bulle s'efface ensuite ; une partie va jusqu'au bout, toujours à 21 jetons ;
// le jeu attend dessous ; un dé gardé ne bouge pas ; les dés roulent (D123) ;
// quitter en pleine partie se confirme ; sur téléphone, les boutons se touchent sans défiler ; il ne quitte pas sa place.
// Usage : node outils/run_page.cjs outils/check_pastime.js
// SHOTS=<dossier> : des captures, sur ordinateur et téléphone.
async (page, site) => {
  const problems = [], errors = [], check = (ok, text) => ok || problems.push(text);
  page.on("pageerror", (error) => errors.push(error.message));
  page.setDefaultTimeout(15000);
  const shot = (name) => process.env.SHOTS && page.screenshot({ path: site.path.join(process.env.SHOTS, `felix_${name}.png`) });
  await page.goto(`${site.page}?sac=neuf&carte=estaminet-bas&x=3&y=8&h=20&compagnon=0`);
  await page.waitForFunction(() => window.__pret === true && !LOADING.isOpen(), null, { timeout: 90000 });
  const table = page.locator("#des421"), button = (id) => table.locator(`#${id}`);
  const felix = () => page.evaluate(() => {
    const { partie, profile } = window.__demo, one = partie.pnjs.find(({ id }) => id === "felix421"), map = partie.espaces[partie.espace].cartes[0];
    return { here: one.espace === partie.espace, x: one.x - map.ox, y: one.y - map.oy, played: profile.story.told.includes("felix421"), clock: profile.clock };
  });
  const stand = (x, y, dir) => page.evaluate(([toX, toY, facing]) => {
    const { partie, avance } = window.__demo, map = partie.espaces[partie.espace].cartes[0];
    Object.assign(partie.heros, { x: toX + map.ox, y: toY + map.oy, dir: facing, mouv: null });
    avance(1200);
  }, [x, y, dir]);

  await stand(5, 8, 2);
  const first = await felix();
  await shot("auberge");
  check(first.here && first.x === 1 && first.y === 8 && !first.played, `Félix n'est pas à sa place : ${JSON.stringify(first)}`);
  await stand(2, 8, 2);
  await page.keyboard.press("Space");                                // le vrai bouton : il parle, puis ouvre
  await table.waitFor();
  await shot("accueil");
  const opened = await felix();
  check(opened.played, "sa bulle reste après la première partie");
  await page.waitForTimeout(500);
  check((await felix()).clock === opened.clock, "le jeu avance derrière la table");

  // À chaque étape, sur téléphone : rien ne dépasse, et les boutons se touchent sans défiler.
  const fits = async (step) => {
    for (const [width, height] of [[915, 412], [740, 340], [390, 800]]) {
      await page.setViewportSize({ width, height });
      const inside = await table.evaluate((one) => [one, ...one.querySelectorAll("button")].every((part) => {
        const { left, top, right, bottom } = part.getBoundingClientRect();
        return left >= 0 && top >= 0 && right <= innerWidth && bottom <= innerHeight;
      }) && one.scrollWidth <= one.clientWidth);
      check(inside, `${step}, ${width} × ${height} : la table dépasse de l'écran`);
      await shot(`${step}_${width}`);
    }
    await page.setViewportSize({ width: 1180, height: 820 });
  };
  await fits("accueil");
  const still = () => page.waitForFunction(() => !document.querySelector("#des421").hasAttribute("aria-busy"));
  await button("rules421").click();
  await page.setViewportSize({ width: 740, height: 340 });           // trop longues pour un téléphone couché : elles défilent, retour compris
  await button("back421").scrollIntoViewIfNeeded();
  check(await button("back421").evaluate((one) => one.getBoundingClientRect().bottom <= innerHeight), "les règles ne défilent pas jusqu'au retour");
  await page.setViewportSize({ width: 1180, height: 820 });
  await shot("regles");
  await button("back421").click();
  // Une partie entière ; on garde le premier dé au deuxième lancer, dès que l'on peut. Les dés roulent pendant la première manche, puis sans animation.
  await button("start421").focus();
  await page.keyboard.press("Enter");
  let held = false, rounds = 0, rolled = false;
  const faces = () => table.evaluate((box) => [...box.querySelectorAll(".lane:last-child .die")].map((die) => die.querySelectorAll("i").length));
  for (let i = 0; i < 400; i++) {
    await still();
    const now = await table.evaluate((box) => {
      const roll = box.querySelector("#roll421")?.textContent, pot = box.querySelector(".bank").textContent.match(/Pot · (\d+)/);
      return { over: box.textContent.includes("Partie terminée"), roll: !!roll, again: roll === "Relancer",
        chips: [...box.querySelectorAll(".amount")].reduce((sum, one) => sum + Number(one.textContent), Number(pot?.[1] ?? 0)) };
    });
    if (now.over) break;
    if (now.again && !held) {
      await table.locator("[data-index='0']").click();
      check(await table.locator("[data-index='0']").getAttribute("aria-pressed") === "true", "un dé touché n'est pas gardé");
      await fits("decharge");
      const [kept] = await faces();
      await button("roll421").click();
      await still();
      check((await faces())[0] === kept, `le dé gardé a changé : ${kept}, puis ${await faces()}`);
      held = true;
    } else if (now.roll) {
      await button("roll421").click();
      if (!rolled) {
        rolled = await table.locator(".cube").count() > 0;
        await page.waitForTimeout(180);
        await shot("lancer");
      }
    } else {
      rounds++;
      check(now.chips === 21, `manche ${rounds} : ${now.chips} jetons`);
      if (rounds === 1) await fits("manche");
      await page.emulateMedia({ reducedMotion: "reduce" });
      await button("next421").click();
    }
  }
  check(rolled, "les dés ne roulent pas");
  check(held, "la décharge n'a jamais laissé relancer");
  check(/Partie terminée/.test(await table.textContent()), "la partie ne finit pas");
  await shot("fin");
  await fits("fin");
  // En pleine partie, Échap demande d'abord ; on peut reprendre, ou abandonner.
  await button("next421").click();
  await button("roll421").click();
  await page.keyboard.press("Escape");
  check(/Quitter la table/.test(await table.textContent()), "Échap quitte sans demander");
  await fits("quitter");
  await button("back421").click();
  check(await table.locator(".lane").count() === 2, "on ne reprend pas la partie");
  await button("leave421").click();
  await button("quit421").click();
  check(!await table.isVisible(), "on ne quitte pas la table");
  await page.waitForFunction((before) => window.__demo.profile.clock > before, opened.clock);
  const after = await felix();
  check(after.x === 1 && after.y === 8, `Félix a bougé : ${after.x}, ${after.y}`);
  return { ok: !problems.length && !errors.length, problems, errors, rounds };
}
