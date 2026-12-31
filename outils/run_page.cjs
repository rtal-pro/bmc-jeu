// Lance un contrôle de page (outils/check_pieces.js, outils/check_relief.js, outils/walk_village.js) dans Chrome,
// par Playwright. Il sert lui-même la racine du dépôt sur un port libre : rien d'autre à démarrer. La page jouée est
// dist/bmc-jeu.html (python3 -I outils/assembler.py).
// Usage : node outils/run_page.cjs outils/walk_village.js [échelle largeur hauteur]
//         WINDOWED=1 node outils/run_page.cjs …   → la fenêtre de Chrome reste visible.
// Un contrôle est une fonction async (page, site) ; site = { page: adresse de la page, origin, root, fs, path }.
// Il rend un objet ; s'il porte ok: false, le code de sortie est 1.
const fs = require("fs");
const http = require("http");
const path = require("path");
const { chromium } = require("playwright");

const root = path.resolve(__dirname, "..");
const CONTENT_TYPES = { ".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".json": "application/json", ".png": "image/png" };

function serveRoot() {
  const server = http.createServer((request, response) => {
    const file = path.join(root, decodeURIComponent(new URL(request.url, "http://localhost").pathname));
    if (!file.startsWith(root + path.sep) || !fs.existsSync(file) || fs.statSync(file).isDirectory()) {
      response.writeHead(404);
      response.end();
      return;
    }
    response.writeHead(200, { "content-type": CONTENT_TYPES[path.extname(file)] ?? "application/octet-stream", "cache-control": "no-store" });
    fs.createReadStream(file).pipe(response);
  });
  return new Promise((resolve) => server.listen(0, "127.0.0.1", () => resolve(server)));
}

(async () => {
  const [file, scale = "1", width = "1180", height = "820"] = process.argv.slice(2);
  if (!fs.existsSync(path.join(root, "dist/bmc-jeu.html"))) throw new Error("dist/bmc-jeu.html absente : lancer python3 -I outils/assembler.py");
  const source = fs.readFileSync(file, "utf8").trim().replace(/;\s*$/, "");
  const run = eval(`(${source})`);
  const server = await serveRoot();
  const origin = `http://127.0.0.1:${server.address().port}`;
  const browser = await chromium.launch({ channel: "chrome", headless: process.env.WINDOWED !== "1" });
  try {
    const context = await browser.newContext({ viewport: { width: Number(width), height: Number(height) }, deviceScaleFactor: Number(scale) });
    // Le serveur n'a pas d'icône d'onglet : un Chrome neuf la demande et noterait un 404 dans la console.
    await context.route("**/favicon.ico", (route) => route.fulfill({ status: 204 }));
    // Les contrôles regardent le jeu, pas son écran de chargement (D91) ; celui de cet écran le redemande (outils/check_loading.js).
    await context.addInitScript(() => { window.__withoutLoading = true; });
    const page = await context.newPage();
    const result = await run(page, { page: `${origin}/dist/bmc-jeu.html`, origin, root, fs, path });
    console.log(JSON.stringify(result, null, 1));
    if (result && result.ok === false) process.exitCode = 1;
  } finally {
    await browser.close();
    server.close();
  }
})().catch((error) => {
  console.error(error);
  process.exit(1);
});
