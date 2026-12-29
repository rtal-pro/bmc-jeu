// Contrôle de l'eau de chaque case (D21). Usage : node outils/run_page.cjs outils/check_water.js
// 1. Le marais : chaque case d'eau prend le style de son sol, tel que le jeu de tuiles l'écrit (levels/marsh/tileset.js,
//    waterSoil) ; les huit eaux sont là. Les canaux coulent vers le sud-est, les mares et l'étang dorment, les fossés
//    de la ville tournent : le courant de la carte arrive bien sur les cases.
//    Les décors du bord d'une eau calme s'y reflètent (les roseaux). La règle « eau magnifique » (cahier) : la carte
//    découpée en écrans d'iPad en paysage, chaque écran où l'eau couvre un quart au moins y montre une eau qui reflète
//    (miroir, ou un décor qui s'y reflète), une eau où quelque chose flotte (flotte, lentilles) et une eau qui bouge (courant, ronds, bulles).
//    La grande fontaine jaillit : près d'elle, des gouttes tombent de sa vasque et des ondes s'ouvrent sur son bassin.
// 2. La Côte d'Opale ne change pas : chaque case d'eau y garde le style de son biome (src/biomes/opal_coast.js), et
//    seules les rambardes du ponton s'y reflètent, comme avant le lot 3.
async (page, site) => {
  const errors = [];
  page.on("pageerror", (error) => errors.push(String(error)));
  page.on("console", (message) => { if (message.type() === "error") errors.push(message.text()); });
  const read = (file) => site.fs.readFileSync(site.path.join(site.root, file), "utf8");
  // Les styles écrits : un objet littéral par eau, lu dans le texte du jeu de tuiles et du biome.
  const literal = (text) => Function(`return (${text});`)();
  const tilesetStyles = Object.fromEntries([...read("levels/marsh/tileset.js").matchAll(/waterSoil\("([a-z_]+)", \{.*?eau: (\{[^}]*\})/g)]
    .map(([, name, style]) => [name, literal(style)]));
  const coastStyle = literal(read("src/biomes/opal_coast.js").match(/\n    eau: (\{[^}]*\})/)[1]);
  const same = (a, b) => JSON.stringify(Object.entries(a).sort()) === JSON.stringify(Object.entries(b).sort());
  const open = async (query) => {
    await page.goto(`${site.page}?${query}pause=1&n=${Date.now()}`);
    await page.waitForFunction(() => window.__pret === true, null, { timeout: 15000 });
    return page.evaluate(() => window.__demo.waters());
  };
  // Les noms des décors fixes qui se reflètent dans l'espace ouvert.
  const reflected = () => page.evaluate(() => [...new Set(window.__demo.rendu.fixes.filter((s) => s.reflet).map((s) => s.nom))]);
  const steps = [];
  const check = (label, ok, detail = "") => steps.push(`${ok ? "ok " : "ÉCHEC"} ${label}${ok ? "" : ` : ${detail}`}`);

  await page.setViewportSize({ width: 1180, height: 820 });
  const marsh = await open("");
  const bySoil = {};
  for (const cell of marsh) (bySoil[cell.sol] ??= []).push(cell);
  check("marais : les huit eaux du jeu de tuiles sont posées", Object.keys(tilesetStyles).length === 8
    && Object.keys(tilesetStyles).every((name) => bySoil[name]?.length), JSON.stringify(Object.keys(bySoil)));
  const wrongStyle = marsh.filter((cell) => !tilesetStyles[cell.sol] || !same(cell.style, tilesetStyles[cell.sol]));
  check("marais : chaque case d'eau a le style de son sol", wrongStyle.length === 0,
    `${wrongStyle.length} cases, dont ${JSON.stringify(wrongStyle.slice(0, 2))}`);
  const canal = bySoil.marsh_canal ?? [];
  check("marais : les canaux coulent vers le sud-est", canal.length > 0
    && canal.every((cell) => cell.flux[0] + cell.flux[1] > 0), `${canal.filter((cell) => !(cell.flux[0] + cell.flux[1] > 0)).length} cases`);
  const still = [...bySoil.marsh_pond ?? [], ...bySoil.marsh_deep_pond ?? []];
  check("marais : les mares et l'étang dorment", still.length > 0 && still.every((cell) => !cell.flux[0] && !cell.flux[1]));
  const moat = bySoil.marsh_moat ?? [];
  check("marais : les fossés de la ville coulent", moat.length > 0 && moat.every((cell) => Math.hypot(...cell.flux) > 0));
  check("marais : les vannes bouillonnent", canal.some((cell) => cell.remous >= 0.5));
  const [viewWidth, viewHeight] = await page.evaluate(() => { const { vw, vh, px } = window.__demo.rendu.mesurer(); return [vw / px, vh / px]; });
  const waterAt = new Map(marsh.map((cell) => [`${cell.x},${cell.y}`, cell]));
  // Un décor qui se reflète dans l'écran compte pour un reflet, comme le ciel dans une eau calme.
  const reflectedFixes = await page.evaluate(() => window.__demo.rendu.fixes.filter((s) => s.reflet).map((s) => [s.x, s.y]));
  const dull = [];
  let screens = 0;
  for (let top = 0; top < 200; top += Math.floor(viewHeight)) for (let left = 0; left < 200; left += Math.floor(viewWidth)) {
    const seen = [];
    for (let y = top; y < top + viewHeight && y < 200; y++) for (let x = left; x < left + viewWidth && x < 200; x++) {
      const cell = waterAt.get(`${x},${y}`);
      if (cell) seen.push(cell);
    }
    if (seen.length < 0.25 * viewWidth * viewHeight) continue;
    screens++;
    const mirrors = seen.some((cell) => (cell.style.miroir ?? 0) >= 0.5)
      || reflectedFixes.some(([x, y]) => x >= left && x < left + viewWidth && y >= top && y < top + viewHeight);
    const floats = seen.some((cell) => (cell.style.flotte ?? 0) >= 0.2 || (cell.style.lentilles ?? 0) >= 0.5);
    const moves = seen.some((cell) => Math.hypot(...cell.flux) > 0 || (cell.style.miroir ?? 0) > 0 || (cell.style.bulles ?? 0) > 0);
    if (!(mirrors && floats && moves)) dull.push({ left, top, mirrors, floats, moves });
  }
  check("marais : eau magnifique, sur chaque écran d'eau un reflet, une chose qui flotte, une qui bouge", screens > 10 && dull.length === 0,
    `${dull.length} écrans sur ${screens} : ${JSON.stringify(dull.slice(0, 3))}`);
  const marshReflected = await reflected();
  check("marais : les roseaux du bord de l'eau s'y reflètent", marshReflected.some((name) => /^marsh_reed_/.test(name)), JSON.stringify(marshReflected));

  await open("x=100&y=106&z=3&");
  const drops = await page.evaluate(() => {
    window.__demo.avance(60);
    return window.__demo.particules().filter((p) => p.retard === 0);
  });
  const near = (p, reach) => Math.hypot(p.x - 100.5, p.y - 100.5) < reach;
  const fountainDrops = drops.filter((p) => p.nom === "goutte" && near(p, 3.2)).length;
  const fountainRipples = drops.filter((p) => p.nom === "onde" && near(p, 4.2)).length;
  check("marais : la grande fontaine jaillit (gouttes, ondes)", fountainDrops >= 40 && fountainRipples >= 3,
    `${fountainDrops} gouttes, ${fountainRipples} ondes`);

  const coast = await open("carte=opal-coast-village&");
  const coastWrong = coast.filter((cell) => !same(cell.style, coastStyle));
  check("côte : chaque case d'eau garde le style de son biome", coast.length > 0 && coastWrong.length === 0,
    `${coastWrong.length} cases sur ${coast.length}`);
  const coastReflected = await reflected();
  check("côte : seules les rambardes du ponton se reflètent", coastReflected.every((name) => name === "opal_pier_rail"), JSON.stringify(coastReflected));
  const failed = steps.filter((step) => step.startsWith("ÉCHEC"));
  return { ok: failed.length === 0 && errors.length === 0, failed, steps, errors, cells: { marsh: marsh.length, coast: coast.length } };
}
