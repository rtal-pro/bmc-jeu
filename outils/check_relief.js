// Contrôle de l'image et de la lumière en relief (D11). Usage : node outils/run_page.cjs outils/check_relief.js
// 1. Non-régression : quatre scènes de la côte, figées (les dunes du départ à 10 h et à 22 h, devant l'épicerie à
//    17 h, l'intérieur de l'épicerie), comparées aux images de outils/references/relief/ (empreintes dans
//    outils/references/relief.json) : au plus 0,05 % des points s'en écartent de plus de 8 niveaux sur 255, et
//    l'écart moyen reste sous 0,05 niveau. Pas au point près : chaque pièce ajoutée réorganise la planche, et
//    quelques points tombent alors sur le point voisin de la planche. Une dérive uniforme de la lumière, même de 2 %,
//    dépasse l'écart moyen permis. Sans références, le contrôle les prend et le dit (mode « reference ») : à ne
//    refaire qu'après un changement voulu de l'image.
// 2. Sur la place du village : le soleil du matin éclaire le pan est du toit de l'épicerie, celui du soir le pan
//    ouest ; la nuit, sa lanterne éclaire la façade autrement que la lumière plate ; la prairie loin de toute
//    lampe ne change pas ; aucune pièce à relief n'est posée en miroir.
// 3. Le réverbère (29, 28) éclaire l'herbe à son pied, pas derrière sa lanterne : la lumière qu'il ajoute
//    (capture avec, moins capture sans ses lampes) est plus forte sur l'herbe à hauteur de son pied qu'à hauteur
//    de sa lanterne, 2,5 cases plus haut ; et un point à relief à hauteur de lanterne (la lanterne elle-même,
//    peinte en relief) reçoit sa lumière : la distance d'un point à relief à la lampe se compte dans l'espace.
// 4. À 13 h, un sol à relief (le pavé de la place) garde la luminosité d'un sol plat : le soleil ne fait varier
//    que les faces qu'il prend de côté, il n'éclaircit pas tout ce qui regarde le ciel.
// 5. La scène porte son image de relief.
async (page, site) => {
  const errors = [];
  page.on("pageerror", (error) => errors.push(String(error)));
  page.on("console", (message) => { if (message.type() === "error") errors.push(message.text()); });
  await page.setViewportSize({ width: 1180, height: 820 });
  const open = async (query) => {
    await page.goto(`${site.page}?carte=opal-coast-village&compagnon=0&${query}&pause=1&t=0&n=${Date.now()}`);
    await page.waitForFunction(() => window.__pret === true, null, { timeout: 10000 });
    // Ce contrôle juge l'image du jeu : l'interface posée dessus (en-tête, aide, manette) est masquée.
    await page.addStyleTag({ content: "#app > :not(#jeu):not(#calque) { visibility: hidden !important; }" });
    await page.waitForTimeout(250);
  };
  const MAX_FAR_SHARE = 0.0005, FAR_LEVELS = 8, MAX_MEAN_LEVELS = 0.05;
  const hashOf = (png) => {
    let hash = 2166136261;
    for (const byte of png) hash = Math.imul(hash ^ byte, 16777619) >>> 0;
    return hash.toString(16);
  };
  const capture = async () => {
    const png = await page.locator("#jeu").screenshot();
    return { png, hash: hashOf(png) };
  };
  // Moyenne des couleurs d'un carré de 7 × 7 points autour d'un point du monde (en cases), lue sur la capture.
  const sample = async (png, points) => page.evaluate(async ({ source, points }) => {
    const image = new Image();
    image.src = `data:image/png;base64,${source}`;
    await image.decode();
    const canvas = document.createElement("canvas");
    canvas.width = image.width;
    canvas.height = image.height;
    const context = canvas.getContext("2d", { willReadFrequently: true });
    context.drawImage(image, 0, 0);
    const view = window.__demo.rendu.vue;
    return points.map(([worldX, worldY]) => {
      const x = Math.round((worldX - view.camX) * view.px), y = Math.round((worldY - view.camY) * view.px);
      const data = context.getImageData(x - 3, y - 3, 7, 7).data;
      let red = 0, green = 0, blue = 0;
      for (let i = 0; i < data.length; i += 4) { red += data[i]; green += data[i + 1]; blue += data[i + 2]; }
      const count = data.length / 4;
      return [red / count, green / count, blue / count];
    });
  }, { source: png.toString("base64"), points });
  const luminance = ([red, green, blue]) => 0.299 * red + 0.587 * green + 0.114 * blue;

  const problems = [];

  // 1. Non-régression
  // L'intérieur de l'épicerie : on y entre à pied par sa porte (15, 31), comme le joueur.
  const enterGrocery = () => page.evaluate(() => {
    const demo = window.__demo, game = demo.partie;
    demo.goTo(15, 31);
    for (let frame = 0; frame < 3000 && game.espace !== "interior-grocery"; frame++) demo.avance(1);
    for (let frame = 0; frame < 120 && (game.transition || game.heros.mouv); frame++) demo.avance(1);
    return game.espace;
  });
  const scenes = {
    "dunes-10h": { query: "h=10" },
    "dunes-22h": { query: "h=22" },
    "epicerie-dehors-17h": { query: "x=15&y=33&z=4&d=1&h=17" },
    "epicerie-dedans": { query: "x=15&y=33&z=4&d=1&h=12", enter: enterGrocery },
  };
  const images = {};
  for (const [name, scene] of Object.entries(scenes)) {
    await open(scene.query);
    if (scene.enter) {
      const space = await scene.enter();
      if (space !== "interior-grocery") problems.push(`${name} : le héros n'est pas entré (${space})`);
      await page.waitForTimeout(250);
    }
    images[name] = (await capture()).png;
  }
  const referenceDirectory = site.path.join(site.root, "outils/references/relief");
  const referenceFile = site.path.join(site.root, "outils/references/relief.json");
  if (!site.fs.existsSync(referenceFile)) {
    site.fs.mkdirSync(referenceDirectory, { recursive: true });
    const hashes = {};
    for (const [name, png] of Object.entries(images)) {
      site.fs.writeFileSync(site.path.join(referenceDirectory, `${name}.png`), png);
      hashes[name] = hashOf(png);
    }
    site.fs.writeFileSync(referenceFile, JSON.stringify(hashes, null, 2) + "\n");
    return { mode: "reference", ok: problems.length === 0 && errors.length === 0, written: hashes, problems, errors };
  }
  const reference = JSON.parse(site.fs.readFileSync(referenceFile, "utf8"));
  const far = {};
  for (const name of Object.keys(scenes)) {
    const file = site.path.join(referenceDirectory, `${name}.png`);
    const before = site.fs.existsSync(file) ? site.fs.readFileSync(file) : null;
    if (!before || hashOf(before) !== reference[name]) {
      problems.push(`${name} : image de référence absente ou changée`);
      continue;
    }
    far[name] = await page.evaluate(async ({ now, before, levels }) => {
      const pixels = async (source) => {
        const image = new Image();
        image.src = `data:image/png;base64,${source}`;
        await image.decode();
        const canvas = document.createElement("canvas");
        canvas.width = image.width;
        canvas.height = image.height;
        const context = canvas.getContext("2d", { willReadFrequently: true });
        context.drawImage(image, 0, 0);
        return context.getImageData(0, 0, image.width, image.height).data;
      };
      const [current, old] = await Promise.all([pixels(now), pixels(before)]);
      if (current.length !== old.length) return { count: Infinity, total: old.length / 4 };
      let count = 0, sum = 0;
      for (let i = 0; i < current.length; i += 4) {
        const gap = Math.max(Math.abs(current[i] - old[i]), Math.abs(current[i + 1] - old[i + 1]), Math.abs(current[i + 2] - old[i + 2]));
        sum += gap;
        if (gap > levels) count++;
      }
      return { count, total: old.length / 4, mean: sum / (old.length / 4) };
    }, { now: images[name].toString("base64"), before: before.toString("base64"), levels: FAR_LEVELS });
    if (far[name].count > MAX_FAR_SHARE * far[name].total) problems.push(`${name} : ${far[name].count} points s'écartent de la référence`);
    if (!(far[name].mean <= MAX_MEAN_LEVELS)) problems.push(`${name} : écart moyen de ${far[name].mean.toFixed(3)} niveau avec la référence`);
  }
  const hasSwitch = async () => page.evaluate(() => typeof window.__demo.relief === "function");

  // 2. La place du village, devant l'épicerie (emprise 12..17 × 27..31, image de 6 × 7 cases, pied en 31,96).
  // Pans du toit : 50 et 141 points depuis le bord ouest de l'image, 110 points sous son haut (le haut est à 25,21).
  const roofWest = [12 + 50 / 32, 25.21 + 110 / 32], roofEast = [12 + 141 / 32, 25.21 + 110 / 32];
  const facadeNearLantern = [12 + 133 / 32, 25.21 + 195 / 32], meadow = [6.5, 25.5];
  const ratioAt = async (hour, on) => {
    await open(`x=15&y=33&z=4&d=1&h=${hour}`);
    if (!(await hasSwitch())) return null;
    await page.evaluate((on) => window.__demo.relief(on), on);
    await page.waitForTimeout(150);
    const [west, east] = await sample((await capture()).png, [roofWest, roofEast]);
    return luminance(east) / luminance(west);
  };
  const morning = await ratioAt(8, true), evening = await ratioAt(17, true);
  const flatMorning = await ratioAt(8, false), flatEvening = await ratioAt(17, false);
  if (morning === null) problems.push("__demo.relief absent : pas de lumière en relief");
  else {
    if (!(morning > evening * 1.15)) problems.push(`soleil : pan est / pan ouest ${morning.toFixed(3)} le matin, ${evening.toFixed(3)} le soir`);
    if (Math.abs(flatMorning - flatEvening) > 0.01) problems.push(`lumière plate : le rapport bouge (${flatMorning.toFixed(3)}, ${flatEvening.toFixed(3)})`);
    const night = {};
    for (const on of [true, false]) {
      await open("x=15&y=33&z=4&d=1&h=22");
      await page.evaluate((on) => window.__demo.relief(on), on);
      await page.waitForTimeout(150);
      night[on] = await sample((await capture()).png, [facadeNearLantern, meadow]);
    }
    const gap = (first, second) => Math.max(...first.map((value, i) => Math.abs(value - second[i])));
    if (gap(night[true][0], night[false][0]) < 2) problems.push("lanterne : la façade est éclairée comme en lumière plate");
    if (gap(night[true][1], night[false][1]) > 0) problems.push("prairie : la lumière a changé loin de toute lampe");
    const pieceNames = new Set(await page.evaluate(() => window.__demo.pieces()));   // sols peints dépliés (D15)
    const mirrored = await page.evaluate((names) => window.__demo.rendu.fixes.filter((fixe) => fixe.miroir && names.includes(fixe.nom)).map((fixe) => fixe.nom), [...pieceNames]);
    if (mirrored.length) problems.push(`pièces à relief en miroir : ${mirrored.join(", ")}`);
  }

  // 3. Le réverbère de la place (meuble en 29, 28 ; pied en 28,94, lanterne 2,53 cases plus haut).
  const grassAtFoot = [30.6, 28.6], grassAtLantern = [30.6, 25.9], lanternGlass = [29 + 15.5 / 32, 26 + 13 / 32];
  await open("x=26&y=29&z=4&d=1&h=22");
  const lit = await sample((await capture()).png, [grassAtFoot, grassAtLantern, lanternGlass]);
  const removed = await page.evaluate(() => {
    const lamps = window.__demo.rendu.lampesFixes, before = lamps.length;
    for (let i = lamps.length - 1; i >= 0; i--) if (Math.abs(lamps[i].x - 29.5) < 0.01) lamps.splice(i, 1);
    return before - lamps.length;
  });
  await page.waitForTimeout(150);
  const unlit = await sample((await capture()).png, [grassAtFoot, grassAtLantern, lanternGlass]);
  const streetLamp = { atFoot: luminance(lit[0]) - luminance(unlit[0]), atLantern: luminance(lit[1]) - luminance(unlit[1]), glass: luminance(lit[2]) - luminance(unlit[2]), removed };
  if (removed !== 1) problems.push(`réverbère (29, 28) : ${removed} lampe(s) trouvée(s) au lieu d'une`);
  else {
    if (!(streetLamp.atFoot > streetLamp.atLantern + 2)) problems.push(`réverbère : il éclaire l'herbe derrière sa lanterne (pied +${streetLamp.atFoot.toFixed(1)}, lanterne +${streetLamp.atLantern.toFixed(1)})`);
    if (!(streetLamp.glass > 2)) problems.push(`réverbère : le relief à hauteur de lanterne ne reçoit pas sa lumière (+${streetLamp.glass.toFixed(1)})`);
  }
  // 4. Le pavé de la place, loin des objets et des habitants, relief actif contre relief coupé, à 13 h.
  const paving = [[21.5, 23.5], [27.5, 21.5], [20.5, 29.5], [26.5, 27.5], [29.5, 23.5]];
  const middayPaving = {};
  for (const on of [true, false]) {
    await open("x=24&y=26&z=4&d=1&h=13");
    await page.evaluate((on) => window.__demo.relief(on), on);
    await page.waitForTimeout(150);
    middayPaving[on] = (await sample((await capture()).png, paving)).map(luminance);
  }
  const pavingRatio = middayPaving[true].reduce((sum, value) => sum + value, 0) / middayPaving[false].reduce((sum, value) => sum + value, 0);
  if (Math.abs(pavingRatio - 1) > 0.05) problems.push(`midi : le pavé à relief est ${pavingRatio.toFixed(3)} fois le sol plat`);

  // 5. La scène porte son image de relief (D11).
  await open("h=10");
  const sceneHasRelief = await page.evaluate(() => Boolean(window.__demo.rendu.cScene.reliefTex));
  if (!sceneHasRelief) problems.push("village : la scène n'a pas d'image de relief");

  return { ok: problems.length === 0 && errors.length === 0, problems, errors, far, ratios: { morning, evening, flatMorning, flatEvening, pavingRatio }, streetLamp };
}
