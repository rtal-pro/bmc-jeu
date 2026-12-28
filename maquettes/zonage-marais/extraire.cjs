// Lit le bestiaire et les dessins du labo V18 ; écrit les bestioles sauvages du marais (zone 1) et leur pose de repos.
// node extraire.cjs <dossier sources du labo> > poses.json
const fs = require("fs"), path = require("path"), vm = require("vm");
const read = (file, name) => vm.runInNewContext(fs.readFileSync(path.join(process.argv[2], file), "utf8") + ";" + name, {});
const creatures = read("bestiaire.js", "Registre"), sheets = read("sprites.js", "Planches");
const wild = creatures.map((c, i) => ({ c, i })).filter(({ c }) => c.zone.startsWith("Z1") && c.rang !== "Starter");
process.stdout.write(JSON.stringify(wild.map(({ c, i }) => {
  const [sheet, x, y, w, h] = sheets.acteurs[i][1].idle[0];
  return { code: c.code, nom: c.n, type: c.t, rarete: c.rarete, rencontre: c.rencontre, box: [x, y, w, h], source: sheets.sources[sheet] };
})));
