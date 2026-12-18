  // src/app/ambiance.js
  // Ce que le biome fait vivre autour du héros : les feuilles portées par le vent le jour, la lampe du héros la nuit ;
  // et l'eau des fontaines (un décor dont la pièce déclare son jet, D21, PIECE_SPOUTS). Lit les drapeaux du biome (src/biomes/*.js)
  // et des décors ; ne nomme aucun biome. Sorti de main.js pour qu'il reste sous 600 lignes. Noms selon D7 (en anglais) ;
  // l'interface avec main.js (creerAmbiance, pas, image) et les clés des particules (semer) restent celles du moteur.
  function creerAmbiance(rendu, semer) {
    const biomeAt = (space, x, y) => BIOMES[caseEn(space, Math.floor(x), Math.floor(y))?.biome] ?? BIOMES[space.biome] ?? {};
    // Les fontaines d'un espace : relevées une fois, à la première image passée dans cet espace (un décor ne bouge pas).
    let fountains = [], spaceSeen = null;
    function fountainsIn(space) {
      if (spaceSeen === space) return fountains;
      spaceSeen = space;
      fountains = [];
      if (!space.interieur) for (let y = 0; y < space.h; y++) for (let x = 0; x < space.l; x++) {
        const decor = MOTIFS[caseEn(space, x, y)?.decor], spout = PIECE_SPOUTS[decor?.dessins?.[0]];
        if (spout) fountains.push({ ...spout, x: x + (decor.pos?.[0] ?? 0.5), y: y + (decor.pos?.[1] ?? 0.93) });
      }
      return fountains;
    }
    // Une goutte tombe sous la pesanteur DROP_GRAVITY (cases par image²) ; elle est triée sur le point du sol au-dessus
    // duquel elle tombe (tri), devant ou derrière la vasque. Sa ride naît sur l'eau quand elle l'atteint (retard).
    const DROP_GRAVITY = 6e-3, WATER_TINT = [0.84, 0.96, 1];
    const fallFrames = (height) => Math.round(Math.sqrt(2 * height / DROP_GRAVITY));
    function gush(fountain, frames) {
      // L'eau qui déborde de la grande coupe : deux gouttes par image, sur la moitié avant de la lèvre et ses côtés.
      for (let i = 0; i < 2; i++) {
        const angle = -0.35 + hacher(frames, i, 31) * (Math.PI + 0.7);
        const offsetX = Math.cos(angle) * fountain.levre, offsetY = Math.sin(angle) * fountain.levre * fountain.ecrase;
        const fall = fallFrames(fountain.haut);
        semer({ nom: "goutte", x: fountain.x + offsetX, y: fountain.y + offsetY - fountain.haut, grav: DROP_GRAVITY, duree: fall, a: 0.95, teinte: WATER_TINT, tri: fountain.y + offsetY, ech0: 0.9, ech1: 1.3 });
        if (i === 0 && frames % 3 === 0) semer({ nom: "onde", x: fountain.x + offsetX, y: fountain.y + offsetY, retard: fall, duree: 42, ech0: 0.12, ech1: 0.5, a: 0.5, couche: "sol" });
        if (i === 1 && frames % 4 === 0) {
          const side = hacher(frames, 7, 33) - 0.5;
          semer({ nom: "goutte", x: fountain.x + offsetX, y: fountain.y + offsetY, vx: side * 0.02, vy: -0.035, grav: DROP_GRAVITY, duree: 11, retard: fall, a: 0.8, teinte: WATER_TINT, tri: fountain.y + offsetY + 0.01, ech0: 0.7, ech1: 0.7 });
        }
      }
      // Le jet : il monte de `montee` au-dessus de sa bouche, s'ouvre un peu et retombe dans la petite coupe.
      const launchSpeed = Math.sqrt(2 * DROP_GRAVITY * fountain.montee), riseFrames = launchSpeed / DROP_GRAVITY;
      const dropFrames = fallFrames(fountain.jet + fountain.montee - fountain.coupe);
      for (let i = 0; i < 2; i++) {
        semer({ nom: "goutte", x: fountain.x, y: fountain.y - fountain.jet, vx: (hacher(frames, i, 35) - 0.5) * 8e-3, vy: -launchSpeed, grav: DROP_GRAVITY, duree: Math.round(riseFrames) + dropFrames, a: 0.95, teinte: WATER_TINT, tri: fountain.y + 0.02, ech0: 1.1, ech1: 0.8 });
      }
      // Les deux filets de la petite coupe, qui tombent dans la grande.
      if (frames % 2 === 0) for (const side of [-1, 1]) {
        semer({ nom: "goutte", x: fountain.x + side * fountain.filets, y: fountain.y - fountain.coupe + 0.1, grav: DROP_GRAVITY, duree: fallFrames(fountain.coupe - fountain.haut), a: 0.85, teinte: WATER_TINT, tri: fountain.y + 0.02, ech0: 0.8, ech1: 0.8 });
      }
      // Les rides du bassin, autour du rideau.
      if (frames % 9 === 0) {
        const angle = hacher(frames, 3, 37) * 6.283, radius = fountain.levre + 0.3 + hacher(frames, 5, 37) * 1.8;
        semer({ nom: "onde", x: fountain.x + Math.cos(angle) * radius, y: fountain.y + Math.sin(angle) * radius, duree: 60, ech0: 0.2, ech1: 0.75, a: 0.4, couche: "sol" });
      }
    }
    function pas(space, ambience, frames, time, heroX, heroY) {
      if (space.interieur) return;
      const here = biomeAt(space, heroX, heroY), view = rendu.vue;
      // feuilles : une feuille toutes les n images, le jour.
      if (here.feuilles && ambience.jour > 0.4 && frames % here.feuilles === 0) {
        semer({ nom: "feuille", x: view.camX - 1 + hacher(frames, 2, 5) * view.l, y: view.camY - 0.5 + hacher(frames, 3, 5) * view.h * 0.6, vx: 0.022, vy: 0.011, duree: 320, a: 0.95, ech0: 1, ech1: 1, ondule: 3 });
      }
      // une fontaine ne jaillit que si on peut la voir (à trois cases près du champ).
      for (const fountain of fountainsIn(space)) {
        if (fountain.x > view.camX - 3 && fountain.x < view.camX + view.l + 3 && fountain.y > view.camY - 3 && fountain.y < view.camY + view.h + 4) gush(fountain, frames);
      }
    }
    // La nuit, le héros porte sa lampe.
    function image(space, ambience, time, heroX, heroY, sprites, glows, lamps) {
      if (space.interieur || ambience.nuit <= 0.3) return;
      lamps.push({ x: heroX, y: heroY - 0.5, rayon: 3.4, force: ambience.nuit * 0.72, coul: [1, 0.84, 0.6] });
    }
    return { pas, image };
  }
