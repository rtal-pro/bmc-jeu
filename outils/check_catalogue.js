// Contrôle de l'Atelier et du catalogue qu'il ouvre (D18), aux deux tailles de l'iPad, paysage et portrait :
// - l'Atelier tient sans défiler et donne la position du joueur : X, Y, Z et le lieu, dehors puis dans l'épicerie ;
// - le catalogue couvre l'écran, rien ne défile, la barre d'onglets, la planche et la légende ne bougent pas d'un point
//   quand on change d'onglet ou qu'on touche une pièce, et toucher une pièce affiche son nom ;
// - catalogue ouvert, le jeu s'arrête : une touche de direction tenue ne fait pas marcher le héros ;
// - le fermer ramène à l'Atelier, le héros à sa place ; dans une maison, il s'ouvre sur les intérieurs ;
// - dans le marais, il s'ouvre sur ses sols (Terres) et ses dix-sept onglets tiennent de même (Remparts depuis le lot 5 ;
//   Bâtiments, Intérieurs, Boutiques et Logis depuis le lot 6, D31 ; Constructions depuis le lot 7, D32 ; Objets et
//   Faune depuis le lot 8, D33 ; Habitants et Marche depuis le lot 9, D35).
// Usage : node outils/run_page.cjs outils/check_catalogue.js 2   (2 : la densité de l'écran de l'iPad)
// Les captures sont écrites dans le dossier donné par CAPTURES (aucune sinon).
async (page, site) => {
  const errors = [];
  page.on("pageerror", (error) => errors.push(String(error)));
  page.on("console", (message) => { if (message.type() === "error") errors.push(message.text()); });
  const problems = [], scales = {};
  const capture = async (name) => {
    if (process.env.CAPTURES) await page.screenshot({ path: site.path.join(process.env.CAPTURES, `${name}.png`) });
  };
  const box = (selector) => page.evaluate((selector) => {
    const rect = document.querySelector(selector).getBoundingClientRect();
    return [rect.x, rect.y, rect.width, rect.height].map((value) => Math.round(value * 10) / 10);
  }, selector);
  const overflow = (selector) => page.evaluate((selector) => {
    const node = selector ? document.querySelector(selector) : document.scrollingElement;
    return [node.scrollHeight - node.clientHeight, node.scrollWidth - node.clientWidth];
  }, selector);
  const visible = (selector) => page.evaluate((selector) => {
    const node = document.querySelector(selector);
    return !!node && !node.hidden && node.getBoundingClientRect().width > 0;
  }, selector);
  const readout = () => page.evaluate(() => Object.fromEntries(["playerX", "playerY", "playerZ", "playerPlace"]
    .map((id) => [id, document.getElementById(id)?.textContent ?? null])));
  const hero = () => page.evaluate(() => ({ x: window.__demo.partie.heros.x, y: window.__demo.partie.heros.y }));
  const pressedTab = () => page.locator("#catalogueTabs button[aria-pressed=true]").textContent().catch(() => null);
  const layout = async () => ({ page: await overflow(), catalogue: await overflow("#catalogue"),
    tabs: await box("#catalogueTabs"), sheet: await box("#catalogueSheet"), caption: await box("#catalogueFooter") });
  // Chaque onglet du catalogue d'un biome : rien ne défile, rien ne bouge, toucher la première et la dernière pièce
  // affiche leur nom.
  const walkTabs = async (orientation, biome) => {
    const first = await layout();
    const labels = await page.locator("#catalogueTabs button[data-tab]").allTextContents();
    for (const [index, label] of labels.entries()) {
      await page.locator("#catalogueTabs button[data-tab]").nth(index).click();
      const targets = await page.evaluate((biome) => {
        const catalogues = JSON.parse(document.getElementById("catalogue-layout").textContent);
        const tabId = document.querySelector("#catalogueTabs button[aria-pressed=true]").dataset.tab;
        const tab = catalogues[biome].tabs.find((candidate) => candidate.id === tabId);
        const sheet = tab.views[matchMedia("(orientation: portrait)").matches ? "portrait" : "landscape"];
        const view = document.getElementById("catalogueView").getBoundingClientRect(), scale = view.width / sheet.width;
        return [sheet.places[0], sheet.places[sheet.places.length - 1]].map(([name, x, y, width, height]) => ({ name, x: view.left + (x + width / 2) * scale, y: view.top + (y + height / 2) * scale, scale }));
      }, biome);
      for (const target of targets) {
        await page.mouse.move(target.x, target.y);
        await page.mouse.down();
        await page.mouse.up();
        const shown = await page.locator("#catalogueCaption b").textContent().catch(() => null);
        if (shown !== target.name) problems.push(`${orientation} ${label} : toucher ${target.name} affiche ${shown}`);
      }
      scales[`${orientation} ${label}`] = Math.round(targets[0].scale * 100) / 100;
      const now = await layout();
      if ([...now.page, ...now.catalogue].some((value) => value !== 0)) problems.push(`${orientation} ${label} : ça défile (${now.page} ; ${now.catalogue})`);
      for (const part of ["tabs", "sheet", "caption"]) if (JSON.stringify(now[part]) !== JSON.stringify(first[part])) problems.push(`${orientation} ${label} : ${part} a bougé`);
      await capture(`catalogue-${biome}-${orientation}-${index}`);
    }
    return labels;
  };

  for (const [orientation, width, height] of [["paysage", 1180, 820], ["portrait", 820, 1180]]) {
    await page.setViewportSize({ width, height });
    await page.goto(`${site.page}?carte=opal-coast-village&x=52&y=18&z=4&d=0&h=12&n=${Date.now()}`);
    await page.waitForFunction(() => window.__pret === true, null, { timeout: 15000 });
    await page.locator("#settings").click();
    await page.locator("#ouvrir").click();
    // 1. La position du joueur, dehors.
    const outside = await readout();
    const expected = { playerX: "52", playerY: "18", playerZ: "4" };
    for (const [id, value] of Object.entries(expected)) if (outside[id] !== value) problems.push(`${orientation} : ${id} vaut ${outside[id]}, attendu ${value}`);
    if (!/Dehors/.test(outside.playerPlace ?? "") || !/Village Côte d'Opale/.test(outside.playerPlace ?? "")) problems.push(`${orientation} : lieu dehors lu « ${outside.playerPlace} »`);
    if ((await overflow("#atelier")).some((value) => value !== 0)) problems.push(`${orientation} : l'Atelier défile (${await overflow("#atelier")})`);
    await capture(`atelier-${orientation}`);
    // 2. Le catalogue, ouvert depuis l'Atelier.
    const before = await hero();
    if (!(await visible("#openCatalogue"))) { problems.push(`${orientation} : pas de bouton catalogue dans l'Atelier`); continue; }
    await page.locator("#openCatalogue").click();
    if (!(await visible("#catalogue"))) { problems.push(`${orientation} : le catalogue ne s'ouvre pas`); continue; }
    if (JSON.stringify(await box("#catalogue")) !== JSON.stringify([0, 0, width, height])) problems.push(`${orientation} : le catalogue ne couvre pas l'écran (${await box("#catalogue")})`);
    if ((await pressedTab()) !== "Sols") problems.push(`${orientation} : dehors, le catalogue s'ouvre sur ${await pressedTab()}`);
    await page.keyboard.down("ArrowDown");
    await page.waitForTimeout(600);
    await page.keyboard.up("ArrowDown");
    await walkTabs(orientation, "opal_coast");
    // 3. Fermer : retour à l'Atelier, le héros n'a pas bougé pendant que le catalogue était ouvert.
    await page.locator("#catalogueClose").click();
    if (await visible("#catalogue")) problems.push(`${orientation} : le catalogue ne se ferme pas`);
    if (!(await visible("#atelier"))) problems.push(`${orientation} : l'Atelier n'est plus ouvert après le catalogue`);
    const after = await hero();
    if (after.x !== before.x || after.y !== before.y) problems.push(`${orientation} : le héros a marché pendant le catalogue (${before.x},${before.y} → ${after.x},${after.y})`);
    // 4. Dans l'épicerie : le lieu le dit, et le catalogue s'ouvre sur les intérieurs.
    const space = await page.evaluate(() => {
      const demo = window.__demo, game = demo.partie;
      demo.goTo(15, 31);
      for (let frame = 0; frame < 3000 && game.espace !== "interior-grocery"; frame++) demo.avance(1);
      demo.avance(90);
      return game.espace;
    });
    if (space !== "interior-grocery") { problems.push(`${orientation} : le héros n'est pas entré dans l'épicerie (${space})`); continue; }
    const inside = await readout();
    if (!/Dans une maison/.test(inside.playerPlace ?? "") || !/Épicerie/.test(inside.playerPlace ?? "")) problems.push(`${orientation} : lieu dedans lu « ${inside.playerPlace} »`);
    await capture(`atelier-epicerie-${orientation}`);
    await page.locator("#openCatalogue").click();
    if ((await pressedTab()) !== "Intérieurs") problems.push(`${orientation} : dans l'épicerie, le catalogue s'ouvre sur ${await pressedTab()}`);
    await page.locator("#catalogueClose").click();
    // 5. Dans le marais (lot 2) : le catalogue s'ouvre sur ses sols, et ses onglets tiennent comme ceux de la côte.
    await page.goto(`${site.page}?h=12&fige=1&n=${Date.now()}`);
    await page.waitForFunction(() => window.__pret === true, null, { timeout: 30000 });
    await page.locator("#settings").click();
    await page.locator("#ouvrir").click();
    await page.locator("#openCatalogue").click();
    if ((await pressedTab()) !== "Terres") problems.push(`${orientation} : dans le marais, le catalogue s'ouvre sur ${await pressedTab()}`);
    const marshTabs = await walkTabs(orientation, "marsh");
    // Remparts : les pièces du lot 5 (D25), courtines, tours, porte et pont de pierre. Les quatre du lot 6 (D31) : les
    // façades, les sols et murs des intérieurs, les meubles des boutiques et ateliers, ceux des logis et des lieux publics.
    if (marshTabs.join() !== "Terres,Herbes,Pavés,Eau,Plantes,Potagers,Pontons,Remparts,Bâtiments,Intérieurs,Boutiques,Logis,Constructions,Objets,Faune,Habitants,Sac,Lumières,Marche") problems.push(`${orientation} : onglets du marais ${marshTabs}`);
    await page.locator("#catalogueClose").click();
  }
  // scales : l'agrandissement de chaque planche à l'écran (1 = un point de pièce par point CSS).
  return { ok: problems.length === 0 && errors.length === 0, problems, errors, scales };
}
