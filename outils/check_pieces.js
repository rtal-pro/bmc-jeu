// Contrôle des pièces dessinées (D12) : la page démarre sans erreur ; chaque pièce de src/da/pieces_index.js est
// dans la planche à sa taille ET avec son image (pas le gris de secours #8a8a96, qui ne sert qu'à une image
// illisible) ; la planche tient sous la taille d'image maximale de la carte graphique.
// Usage : node outils/run_page.cjs outils/check_pieces.js
async (page, site) => {
  const errors = [];
  page.on("console", (message) => { if (message.type() === "error" && !/favicon\.ico/.test(message.location()?.url ?? "")) errors.push(message.text()); });
  page.on("pageerror", (error) => errors.push(String(error)));
  // n= : une adresse neuve à chaque passage, pour ne jamais rejouer une page gardée en cache par le navigateur.
  await page.goto(`${site.page}?carte=opal-coast-village&n=${Date.now()}`);
  await page.waitForFunction(() => window.__pret === true, null, { timeout: 5000 });
  const result = await page.evaluate(async () => {
    const pieceNames = window.__demo.pieces();          // l'index de src/da/pieces_index.js, sols peints dépliés (D15)
    const atlas = window.__demo.planche();
    const atlasImage = new Image();
    atlasImage.src = atlas.png;
    await atlasImage.decode();
    const canvas = document.createElement("canvas");
    canvas.width = atlasImage.width;
    canvas.height = atlasImage.height;
    const context = canvas.getContext("2d", { willReadFrequently: true });
    context.drawImage(atlasImage, 0, 0);
    const problems = [];
    // Les images livrées dans la page (bloc « piece-images » de outils/assembler.py) : une pièce vide n'est un défaut
    // que si son image manque.
    const shipped = new Set(Object.keys(JSON.parse(document.getElementById("piece-images")?.textContent ?? "{}")));
    for (const name of pieceNames) {
      const place = atlas.places[name];
      if (!place) { problems.push(`${name} : absente de la planche`); continue; }
      if (place.w !== Math.round(place.l * atlas.tuile) || place.h !== Math.round(place.hc * atlas.tuile)) problems.push(`${name} : ${place.w} × ${place.h} px`);
      const pixels = context.getImageData(place.x, place.y, place.w, place.h).data;
      let opaque = 0, grey = 0;
      for (let index = 0; index < pixels.length; index += 4) {
        if (pixels[index + 3] < 128) continue;
        opaque++;
        if (pixels[index] === 138 && pixels[index + 1] === 138 && pixels[index + 2] === 150) grey++;
      }
      // Vide : seulement si son image a été lue (un carreau de bord d'humeur où aucune dalle entière ne tient : le sol
      // de base posé dessous se voit, D20). Une image absente ou illisible est dessinée en gris.
      const empty = opaque === 0 && !shipped.has(name);
      if (empty || opaque > 0 && grey >= 0.9 * opaque) problems.push(`${name} : grise (image absente ou illisible)`);
    }
    // La planche tient sous la taille d'image maximale de la carte graphique.
    const maxTextureSize = window.__demo.rendu.gl.getParameter(window.__demo.rendu.gl.MAX_TEXTURE_SIZE);
    const atlasSize = `${atlasImage.width} × ${atlasImage.height}`;
    if (Math.max(atlasImage.width, atlasImage.height) > maxTextureSize) problems.push(`planche trop grande : ${atlasSize}`);
    // … et sous la surface qu'un canvas d'iPad accepte avant iOS 18 (D39) : au-delà il reste vide.
    if (atlasImage.width * atlasImage.height > window.__demo.atlasAreaMax) problems.push(`planche trop grande pour un iPad : ${atlasSize}`);
    // Le personnage hors planche (D39) : chacune de ses images est livrée et lisible.
    const loose = window.__demo.looseFrames();
    for (const { name, width } of loose) if (!width) problems.push(`${name} : image absente ou illisible`);
    return { pieces: pieceNames.length, looseFrames: loose.length, problems, maxTextureSize, atlasSize };
  });
  // Plancher contre un index tronqué, mesuré : 544 pièces le 17/12/2026. Retirer une pièce est un choix, qui baisse ce plancher.
  return { ok: errors.length === 0 && result.pieces >= 544 && result.problems.length === 0, errors, ...result };
}
