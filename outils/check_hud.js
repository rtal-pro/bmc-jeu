// Contrôle de l'interface posée sur le jeu (D19) : la mini-carte (visible dehors, cachée dedans, agrandie puis
// refermée, le héros au bon endroit), le compteur d'images de l'Atelier, les boutons de voyage entre biomes, et le sol
// rangé par carrés (sommets dessinés). Aux deux tailles de l'iPad : 0 défilement, 0 erreur.
// Usage : node outils/run_page.cjs outils/check_hud.js 2
async (page, site) => {
  const problems = [], errors = [], report = {};
  page.on("pageerror", (error) => errors.push(String(error)));
  page.on("console", (message) => { if (message.type() === "error") errors.push(message.text()); });
  const shots = site.path.join(site.root, ".superpowers/marais/captures");
  site.fs.mkdirSync(shots, { recursive: true });
  for (const [name, width, height] of [["paysage", 1180, 820], ["portrait", 820, 1180]]) {
    await page.setViewportSize({ width, height });
    await page.goto(`${site.page}?h=12&fige=1&mesure=3`);
    await page.waitForFunction(() => window.__pret === true);
    await page.waitForTimeout(400);
    const seen = {};
    const box = await page.$eval("#minimap", (element) => { const bounds = element.getBoundingClientRect(); return { right: innerWidth - bounds.right, bottom: innerHeight - bounds.bottom, width: bounds.width, height: bounds.height, hidden: element.hidden }; });
    seen.minimap = box;
    if (box.hidden || box.width !== 160 || box.right > 40 || box.bottom > 170) problems.push(`${name} : mini-carte absente ou mal placée ${JSON.stringify(box)}`);
    // Le point du héros : la case du héros, convertie en points de la mini-carte, doit être rouge (il clignote : on
    // attend une phase allumée).
    await page.waitForTimeout(500);
    seen.dot = await page.evaluate(async () => {
      const space = window.__demo.partie.espaces[window.__demo.partie.espace], hero = window.__demo.partie.heros;
      const canvas = document.querySelector("#minimap canvas"), context = canvas.getContext("2d");
      for (let tries = 0; tries < 20; tries++) {
        const scale = Math.min(canvas.width / space.l, canvas.height / space.h), left = (canvas.width - space.l * scale) / 2, top = (canvas.height - space.h * scale) / 2;
        const dotX = Math.round(left + (hero.x + 0.5) * scale), dotY = Math.round(top + (hero.y + 0.5) * scale), [red, green, blue] = context.getImageData(dotX, dotY, 1, 1).data;
        if (red > 200 && green < 140 && blue < 120) return { dotX, dotY, red, green, blue, found: true };
        await new Promise((resolve) => setTimeout(resolve, 120));
      }
      return { found: false };
    });
    if (!seen.dot.found) problems.push(`${name} : point du héros introuvable sur la mini-carte`);
    seen.ground = await page.evaluate(() => ({ drawn: window.__demo.rendu.solDessine, total: window.__demo.rendu.lotSol.n }));
    await page.screenshot({ path: `${shots}/hud-${name}-dehors.png` });
    await page.click("#minimap");
    await page.waitForTimeout(300);
    seen.large = await page.$eval("#minimap", (element) => { const bounds = element.getBoundingClientRect(); return { width: bounds.width, height: bounds.height, expanded: element.getAttribute("aria-expanded") }; });
    if (seen.large.width !== width || seen.large.expanded !== "true") problems.push(`${name} : la mini-carte ne s'agrandit pas ${JSON.stringify(seen.large)}`);
    // Agrandie, chaque nom de lieu tient en entier dans la mini-carte.
    await page.waitForTimeout(200);
    seen.labels = await page.evaluate(() => window.__demo.minimap.labels);
    const cut = seen.labels.filter((label) => label.left < 0 || label.right > label.canvasWidth);
    if (!seen.labels.length || cut.length) problems.push(`${name} : noms de lieux coupés sur la grande mini-carte : ${cut.map((label) => label.name).join(", ") || "aucun nom écrit"}`);
    await page.screenshot({ path: `${shots}/hud-${name}-grande.png` });
    await page.click("#minimap");
    await page.waitForTimeout(200);
    if (await page.$eval("#minimap", (element) => element.getBoundingClientRect().width) !== 160) problems.push(`${name} : la mini-carte ne se referme pas`);
    // L'Atelier : le compteur, la mesure raccourcie, les voyages, sans défiler.
    await page.click("#settings");
    await page.click("#ouvrir");
    await page.waitForTimeout(1300);
    seen.fps = await page.$eval("#fps", (element) => element.textContent);
    if (!/^\d+$/.test(seen.fps)) problems.push(`${name} : compteur d'images vide (${seen.fps})`);
    await page.click("#mesurer");
    await page.waitForTimeout(4300);
    seen.measure = await page.$eval("#mesureLue", (element) => element.textContent);
    // Le temps de page prête d'abord (relecture du lot 2 : il se lit sur l'iPad), puis la mesure.
    if (!/^Page prête en \d+,\d s\. Sur 3 s : \d+ en moyenne, pire seconde \d+/.test(seen.measure)) problems.push(`${name} : mesure non rendue (${seen.measure})`);
    seen.atelier = await page.$eval("#atelier", (element) => ({ over: element.scrollHeight - element.clientHeight }));
    if (seen.atelier.over > 0) problems.push(`${name} : l'Atelier défile de ${seen.atelier.over} points`);
    // Les voyages : seuls ceux vers un autre biome se montrent ; on en fait quatre, chacun doit changer de biome.
    seen.voyages = await page.$$eval("#voyages button:not([hidden])", (list) => list.map((button) => button.textContent));
    if (seen.voyages.length < 1) problems.push(`${name} : aucun bouton de voyage`);
    await page.screenshot({ path: `${shots}/hud-${name}-atelier.png` });
    const biome = () => page.evaluate(() => window.__demo.partie.espaces[window.__demo.partie.espace].biome);
    seen.travels = [await biome()];
    for (let trip = 0; trip < 4 && seen.voyages.length; trip++) {
      await page.click("#voyages button:not([hidden])");
      await page.waitForTimeout(250);
      seen.travels.push(await biome());
      if (seen.travels[trip + 1] === seen.travels[trip]) problems.push(`${name} : le voyage ${trip + 1} reste dans ${seen.travels[trip]}`);
    }
    seen.atelierAfter = await page.$eval("#atelier", (element) => element.scrollHeight - element.clientHeight);
    if (seen.atelierAfter > 0) problems.push(`${name} : après les voyages, l'Atelier défile de ${seen.atelierAfter} points`);
    seen.after = await page.evaluate(() => ({ space: window.__demo.partie.espace, x: window.__demo.partie.heros.x, y: window.__demo.partie.heros.y }));
    await page.click("#settings");
    // Dedans : la mini-carte se cache (l'épicerie, par sa porte).
    await page.goto(`${site.page}?carte=opal-coast-village&h=12&fige=1&x=52&y=18&z=4&d=0`);
    await page.waitForFunction(() => window.__pret === true);
    await page.evaluate(() => {
      const demo = window.__demo, game = demo.partie;
      demo.goTo(15, 31);
      for (let frame = 0; frame < 3000 && game.espace !== "interior-grocery"; frame++) demo.avance(1);
      demo.avance(90);
    });
    seen.inside = await page.evaluate(() => ({ interior: window.__demo.partie.espaces[window.__demo.partie.espace].interieur, hidden: document.getElementById("minimap").hidden }));
    if (!seen.inside.interior || !seen.inside.hidden) problems.push(`${name} : dans l'épicerie, la mini-carte ${seen.inside.hidden ? "est cachée" : "reste visible"} (dedans : ${seen.inside.interior})`);
    seen.scroll = await page.evaluate(() => ({ x: document.scrollingElement.scrollWidth - innerWidth, y: document.scrollingElement.scrollHeight - innerHeight }));
    if (seen.scroll.x > 0 || seen.scroll.y > 0) problems.push(`${name} : la page défile ${JSON.stringify(seen.scroll)}`);
    report[name] = seen;
  }
  return { ok: problems.length === 0 && errors.length === 0, problems, errors, report };
};
