// Rejeu de contrôle (D7) : prouve qu'un changement du code ne change pas le comportement des règles.
// Charge core/, da/, tilesets/ et biomes/ dans node (sans rendu ni page) et :
//   1. relit chaque carte du jeu au vérificateur ;
//   2. fausse le village de six façons, une par sorte de faute, et exige que le vérificateur nomme chacune ;
//   3. joue des parties aux touches tirées d'une graine fixe depuis le départ du village et l'entrée de chaque
//      intérieur, dans les deux règles de pêche, et relève tout ce que les règles produisent (événements,
//      positions, pêche, dialogues, trajets, cases hors carte).
// De tous ces relevés il tire une empreinte, comparée à outils/references/empreinte-rejeu.txt. Il ne joue que les
// cartes de la Côte d'Opale (D19) ; les cartes fabriquées (le marais, art/maps/generate.py) sont relues au
// vérificateur et doivent y être acceptées, hors empreinte.
// Usage : node outils/replay.mjs              → compare à l'empreinte de référence (code 1 si elle diffère)
//         node outils/replay.mjs --record     → écrit la nouvelle référence (après un changement voulu des règles)
//         node outils/replay.mjs journal.txt  → écrit aussi le journal des relevés, pour comparer deux versions
// Les noms français et anglais sont tous deux reconnus, pour comparer avant et après un renommage (D7).
import fs from "node:fs";
import path from "node:path";
import vm from "node:vm";
import crypto from "node:crypto";

const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const referencePath = path.join(root, "outils/references/empreinte-rejeu.txt");
const order = JSON.parse(fs.readFileSync(path.join(root, "src/ordre.json"), "utf8"));
// Le dossier de la zone jouée (D75) : celui de levels/start.json, ou celui que nomme BMC_LEVEL (outils/levels.py).
const levels = path.join(root, "levels");
const zone = path.resolve(levels, process.env.BMC_LEVEL ?? JSON.parse(fs.readFileSync(path.join(levels, "start.json"), "utf8")).start);
const readJson = (file, folder = zone) => JSON.parse(fs.readFileSync(path.join(folder, file), "utf8"));
const zoneFiles = fs.readdirSync(zone).filter((file) => file.endsWith(".json") && file !== "level.json");
// Les jeux de tuiles (src/tilesets/, D15) portent les types et les blocages des sols et décors : des règles.
const rulesFiles = order.filter((file) => file.endsWith(".js") && /^(core|da|tilesets|level|biomes)\//.test(file));

// Chaque entrée de l'API : son nom français, puis son nom anglais.
const API = {
  createGame: ["creerPartie", "createGame"],
  updateGame: ["avancer", "updateGame"],
  teleport: ["teleporter", "teleport"],
  planRoute: ["viser", "planRoute"],
  interpolatedPosition: ["position", "interpolatedPosition"],
  verifyMap: ["verifier", "verifyMap"],
  formatReport: ["formater", "formatReport"],
  extendedCellAt: ["caseEtendue", "extendedCellAt"],
  canFish: ["peutPecher", "canFish"],
  biomes: ["BIOMES", "BIOMES"],
  gameMaps: ["CARTES_BAC", "GAME_MAPS"],
};
const exportLine = `globalThis.__api = {${Object.entries(API)
  .map(([key, names]) => `${key}: ${names.map((name) => `typeof ${name} !== "undefined" ? ${name} : `).join("")}undefined`)
  .join(", ")}};`;

const context = vm.createContext({ console, Math, JSON, Map, Set, WeakMap, Array, Object, Number, String, Error, Infinity });
// Les cartes fabriquées, que la page lit dans son bloc « map-data » (src/biomes/registre.js, MAP_DATA).
// Leur liste : maps, dans level.json, la même que pour le générateur et l'assembleur.
const { maps: mapFiles, mapMaker } = readJson("level.json");
context.MAP_DATA_SOURCE = {};
for (const [name, file] of Object.entries(mapFiles)) {
  if (!fs.existsSync(path.resolve(root, file))) throw new Error(`carte absente : ${file} (la fabriquer : ${mapMaker})`);
  context.MAP_DATA_SOURCE[name] = JSON.parse(fs.readFileSync(path.resolve(root, file), "utf8"));
}
// Ses réglages, que la page lit dans son bloc « level-data » (src/core/level.js).
context.LEVEL_DATA_SOURCE = {
  common: { items: readJson("common/items.json", levels), things: [] },      // les 42 objets : dans un zip, et sans effet sur les règles
  level: { ...readJson("level.json"), ...Object.fromEntries(zoneFiles.map((file) => [file.slice(0, -5), readJson(file)])) },
};
vm.runInContext(rulesFiles.map((file) => fs.readFileSync(file.startsWith("level/") ? path.join(zone, file.slice(6)) : path.join(root, "src", file), "utf8")).join("\n") + "\n" + exportLine, context, { filename: "rules.js" });
const api = context.__api;
for (const [key, value] of Object.entries(api)) if (value === undefined) throw new Error(`API introuvable : ${key}`);

// Lit un champ sous son nom français ou anglais.
const field = (object, french, english) => (object == null ? undefined : object[english] !== undefined ? object[english] : object[french]);

function createRandom(seed) {
  let state = seed >>> 0;
  return () => {
    state = (state + 0x6d2b79f5) >>> 0;
    let value = state;
    value = Math.imul(value ^ (value >>> 15), value | 1);
    value ^= value + Math.imul(value ^ (value >>> 7), value | 61);
    return ((value ^ (value >>> 14)) >>> 0) / 4294967296;
  };
}
// La graine d'une session vient du nom de sa carte : ajouter une carte ne change pas les sessions des autres.
const seedOf = (text) => [...text].reduce((hash, character) => (Math.imul(hash, 31) + character.charCodeAt(0)) >>> 0, 7);

// Les cartes dans l'ordre du jeu (src/app/main.js) : celles du biome de départ en tête. Le rejeu joue celles de la
// Côte d'Opale, dans leur ordre.
const COAST = "opal_coast";
const allSources = [...api.gameMaps]
  .sort((a, b) => (field(api.biomes[b.biome], "depart", "isStart") ? 1 : 0) - (field(api.biomes[a.biome], "depart", "isStart") ? 1 : 0));
const sources = allSources.filter((source) => source.biome === COAST);
const log = [];
const record = (...entry) => log.push(JSON.stringify(entry));
const problems = [];

// 1. Le rapport de chaque carte du jeu. Les cartes fabriquées : acceptées, ou le rejeu échoue.
for (const source of sources) record("report", api.formatReport(api.verifyMap(sources, source.id)));
for (const source of allSources.filter((other) => other.biome !== COAST)) {
  const report = api.verifyMap(allSources, source.id);
  console.log(api.formatReport(report).split("\n").slice(0, 6).join("\n"));
  if (report.fautes.length) problems.push(`${source.id} : ${report.fautes.length} faute(s) au vérificateur`);
}

// 2. Les cartes faussées : chacune glisse une seule faute dans une copie du village, et le vérificateur doit la nommer.
const VILLAGE = "opal-coast-village";
const copy = (value) => JSON.parse(JSON.stringify(value));
const mapIn = (maps, id) => maps.find((map) => map.id === id);
const writeCell = (map, x, y, letter) => {
  map.grille[y] = map.grille[y].slice(0, x) + letter + map.grille[y].slice(x + 1);
};
const BROKEN_MAPS = [
  { code: "sans-type", gesture: "Un rocher moussu, que le jeu de tuiles ne connaît pas, est posé dans l'herbe en (28, 10).",
    apply: (village) => { village.legende.X = { sol: "opal_grass", decor: "rocher_moussu" }; writeCell(village, 28, 10, "X"); } },
  { code: "blocage", gesture: "L'arbre en (40, 11) est rendu traversable à la main, sans raison notée.",
    apply: (village) => { village.exceptions = [...village.exceptions ?? [], { x: 40, y: 11, bloque: false }]; } },
  { code: "inatteignable", gesture: "Un personnage est posé en pleine mer, en (46, 45).",
    apply: (village) => { village.objets.push({ genre: "pnj", id: "naufrage", x: 46, y: 45, dir: 0, nom: "Naufragé", tenue: "pecheur", texte: ["…"] }); } },
  { code: "porte", gesture: "La porte de l'épicerie ne mène plus nulle part.",
    apply: (village) => { delete village.objets.find((o) => o.genre === "porte" && o.vers?.carte === "interior-grocery").vers; } },
  { code: "bord", gesture: "Le bord est du village mène à une carte qui n'existe pas.",
    apply: (village) => { village.liens = [...village.liens ?? [], { bord: "E", vers: "carte-inconnue", decalage: 0 }]; } },
  { code: "eau", gesture: "La zone de pêche du large est retirée : la mer du sud n'a plus de poissons.",
    apply: (village) => { village.zonesPeche = village.zonesPeche.filter((zone) => zone.id !== "open-sea"); } },
];
for (const broken of BROKEN_MAPS) {
  const maps = copy(sources);
  broken.apply(mapIn(maps, VILLAGE));
  const report = api.verifyMap(maps, VILLAGE);
  // Il doit nommer la faute ; une autre faute n'est permise que sur la même case (une case de type inconnu est
  // aussi une case où l'on ne peut pas marcher : inatteignable).
  const named = report.fautes.filter((fault) => fault.code === broken.code);
  const elsewhere = report.fautes.filter((fault) => !named.some((same) => same.x === fault.x && same.y === fault.y));
  if (!named.length || elsewhere.length) {
    problems.push(`carte faussée « ${broken.code} » : le vérificateur répond [${report.fautes.map((fault) => `${fault.code} (${fault.x}, ${fault.y})`).join(", ")}]`);
  }
  record("broken", broken.code, api.formatReport(report, `${VILLAGE}-faussée`));
}

// 3. Les sessions : depuis le départ du village et l'entrée de chaque intérieur, dans les deux règles de pêche.
const village = mapIn(sources, VILLAGE);
const start = village.objets.find((o) => o.genre === "depart");
const entrances = [{ carte: VILLAGE, x: start.x, y: start.y, dir: start.dir }];
for (const door of village.objets.filter((o) => o.genre === "porte")) entrances.push(door.vers);
const SESSION_FRAMES = 6000;

function snapshot(game) {
  const hero = field(game, "heros", "hero");
  const motion = field(hero, "mouv", "motion");
  const fishing = field(game, "peche", "fishing");
  const dialogue = game.dialogue;
  const position = api.interpolatedPosition(hero);
  return [
    field(game, "trame", "frame"), field(game, "espace", "area"),
    hero.x, hero.y, hero.dir, field(hero, "etage", "elevation"), field(hero, "etagePrec", "previousElevation"), field(hero, "pas", "steps"),
    motion ? [field(motion, "genre", "kind"), field(motion, "t", "elapsed"), field(motion, "duree", "duration")] : null,
    fishing ? [field(fishing, "etape", "stage"), field(fishing, "t", "elapsed"), field(fishing, "attente", "waitFrames")] : null,
    dialogue ? [field(dialogue, "nom", "speaker"), field(dialogue, "lignes", "lines"), field(dialogue, "i", "lineIndex")] : null,
    Object.values(position),
    field(game, "pnjs", "npcs").map((npc) => [npc.dir, field(npc, "regard", "nextLookFrame")]),
  ];
}

for (const entrance of entrances) {
  for (const strict of [false, true]) {
    const seed = seedOf(entrance.carte);
    const random = createRandom(seed * 2 + (strict ? 1 : 0));
    const game = api.createGame(sources, seed);
    game.pecheStricte = strict;
    game.strictFishing = strict;
    api.teleport(game, entrance);
    record("session", entrance.carte, strict, snapshot(game));
    let held = null, holdFor = 0, run = false;
    for (let frame = 0; frame < SESSION_FRAMES; frame++) {
      if (holdFor-- <= 0) {
        const roll = random();
        held = roll < 0.25 ? null : Math.floor(random() * 4);
        run = random() < 0.3;
        holdFor = 4 + Math.floor(random() * 40);
        if (roll < 0.05) {
          const area = field(game, "espaces", "areas")[field(game, "espace", "area")];
          const width = field(area, "l", "width"), height = field(area, "h", "height");
          const targetX = Math.floor(random() * width), targetY = Math.floor(random() * height);
          const route = api.planRoute(game, targetX, targetY);
          record("route", frame, targetX, targetY, route ? Object.values(route) : null);
          if (route) game["trajet" in game ? "trajet" : "route"] = route;
          held = null;
        }
      }
      // Ligne à l'eau, le joueur simulé attend surtout, ferre à la touche, et parfois ferre trop tôt ou s'en va ;
      // sinon il appuie de temps en temps sur la touche d'action.
      const fishing = field(game, "peche", "fishing");
      const stage = fishing ? field(fishing, "etape", "stage") : null;
      if (stage && stage !== "ferre" && held !== null && random() < 0.9) held = null;
      const action = stage === "touche" ? random() < 0.08 : stage ? random() < 0.002 : random() < 0.04;
      const events = api.updateGame(game, { dir: held, action, courir: run, run });
      if (events.length) record("events", frame, events.map((event) => Object.values(event)));
      if (frame % 10 === 0) record("state", snapshot(game));
      if (frame % 500 === 0) record("canFish", Object.values(api.canFish(game)));
    }
    // Les cases juste au-delà du bord de l'espace, telles que le rendu les demande.
    const area = field(game, "espaces", "areas")[field(game, "espace", "area")];
    const width = field(area, "l", "width"), height = field(area, "h", "height");
    for (let y = -2; y < height + 2; y += 3) for (let x = -2; x < width + 2; x += 3) record("cell", x, y, Object.values(api.extendedCellAt(area, x, y)));
  }
}

const text = log.join("\n");
const digest = crypto.createHash("sha256").update(text).digest("hex").slice(0, 16);
const journalPath = process.argv.slice(2).find((argument) => !argument.startsWith("--"));
if (journalPath) fs.writeFileSync(journalPath, text);
console.log(`${digest}  ${log.length} relevés, ${entrances.length} entrées × 2 règles de pêche × ${SESSION_FRAMES} images, ${BROKEN_MAPS.length} cartes faussées`);
for (const problem of problems) console.log(`ÉCHEC  ${problem}`);
if (problems.length) process.exit(1);
if (process.argv.includes("--record")) {
  fs.mkdirSync(path.dirname(referencePath), { recursive: true });
  fs.writeFileSync(referencePath, digest + "\n");
  console.log(`référence écrite : ${path.relative(root, referencePath)}`);
} else {
  const reference = fs.existsSync(referencePath) ? fs.readFileSync(referencePath, "utf8").trim() : null;
  if (reference !== digest) {
    console.log(reference ? `ÉCHEC  empreinte ${digest}, référence ${reference} : les règles se comportent autrement`
      : "ÉCHEC  aucune empreinte de référence : lancer node outils/replay.mjs --record");
    process.exit(1);
  }
  console.log("identique à la référence");
}
