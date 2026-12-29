  // src/app/ambiance.js
  // Ce que le biome fait vivre autour du héros : les feuilles portées par le vent le jour, la lampe du héros la nuit ;
  // et l'eau des fontaines (un décor dont la pièce déclare son jet, D21, PIECE_SPOUTS). Lit les drapeaux du biome (src/biomes/*.js)
  // et des décors ; ne nomme aucun biome. Et la fumée des cheminées d'un bâtiment (D31, PIECE_SMOKES), les ailes et
  // les roues qui tournent sur une construction (D32, PIECE_TURNS) ; ce qui bouge sur un bâtiment ou un décor, drapeau,
  // store, enseigne, étendard (D33, PIECE_MOVES) ; la faune (D33, src/app/faune.js) ; les lumières et les barques du
  // lot 10 (D37, src/app/lights.js, src/app/boats.js) ; le grand arbre (D58, src/app/great_tree.js). Sorti de main.js pour qu'il reste sous 600 lignes. Noms selon D7 (en anglais) ;
  // l'interface avec main.js (creerAmbiance, pas, image) et les clés des particules (semer) restent celles du moteur.
  function creerAmbiance(rendu, semer) {
    const fauna = createFauna(semer), lights = createLights(rendu), boats = createBoats(rendu, semer), tree = createGreatTree(rendu, semer);
    const biomeAt = (space, x, y) => BIOMES[caseEn(space, Math.floor(x), Math.floor(y))?.biome] ?? BIOMES[space.biome] ?? {};
    // Les fontaines et les cheminées d'un espace : relevées une fois, à la première image passée dans cet espace (un
    // décor ne bouge pas). Une bouche de cheminée se place comme la lanterne d'un bâtiment (src/rendu/pose.js).
    let fountains = [], chimneys = [], turning = [], moving = [], spaceSeen = null;
    function survey(space) {
      if (spaceSeen === space) return;
      spaceSeen = space;
      fountains = [];
      chimneys = [];
      turning = [];
      moving = [];
      if (space.interieur) return;
      for (let y = 0; y < space.h; y++) for (let x = 0; x < space.l; x++) {
        const decor = MOTIFS[caseEn(space, x, y)?.decor], spout = PIECE_SPOUTS[decor?.dessins?.[0]];
        if (spout) fountains.push({ ...spout, x: x + (decor.pos?.[0] ?? 0.5), y: y + (decor.pos?.[1] ?? 0.93) });
        // Ce qui bouge sur un décor jamais vu en miroir (une tour de porte) : posé comme lui (src/rendu/pose.js, poserDecor).
        const shown = decor?.dessins && decor.miroir === false && !decor.retourne && decor.dessins[Math.floor(hacher(x, y, 1) * decor.dessins.length)];
        if (shown && PIECE_MOVES[shown]) addMoves(PIECE_MOVES[shown], shown, x + (decor.pos?.[0] ?? 0.5), y + (decor.pos?.[1] ?? 0.93), decor.haut ?? 0);
      }
      for (const thing of space.objets) {
        const vents = thing.genre === "batiment" && PIECE_SMOKES[BATIMENTS[thing.motif]?.dessin];
        if (vents) for (const [ventX, ventY] of vents) chimneys.push({ x: thing.x + ventX, y: thing.y + thing.h - 0.04 + ventY, seed: chimneys.length });
        const drawing = thing.genre === "batiment" && BATIMENTS[thing.motif]?.dessin, turn = drawing && PIECE_TURNS[drawing];
        // L'image qui tourne se trie juste devant sa construction : le héros derrière le moulin passe sous les ailes.
        if (turn) turning.push({ ...turn, name: drawing, x: thing.x + turn.x, y: thing.y + thing.h - 0.04 + turn.y, foot: thing.y + thing.h - 0.04 + 0.002 });
        if (drawing && PIECE_MOVES[drawing]) addMoves(PIECE_MOVES[drawing], drawing, thing.x, thing.y + thing.h - 0.04, 0);
      }
    }
    // Les parties qui bougent d'une pièce posée en (anchorX, anchorY) : leurs images s'y posent, triées juste devant elle.
    function addMoves(moves, drawing, anchorX, anchorY, lift) {
      for (const move of moves) {
        moving.push({ frames: move.frames ?? `${drawing}_${move.name}`, images: move.images, cadence: move.cadence,
          x: anchorX + move.x, y: anchorY + move.y, foot: anchorY + 0.002, lift });
      }
    }
    // La fumée d'une cheminée : une bouffée toutes les SMOKE_EVERY images, qui monte, penche sous le vent d'ouest,
    // gonfle et s'efface. Grise le jour, plus sombre la nuit (elle ne s'éclaire pas).
    const SMOKE_EVERY = 8, SMOKE_FRAMES = 150;
    function puff(chimney, frames, ambience) {
      if ((frames + chimney.seed * 3) % SMOKE_EVERY) return;
      const grey = 0.86 - 0.36 * ambience.nuit, swing = hacher(frames, chimney.seed, 41) - 0.5;
      semer({ nom: "fumee", x: chimney.x + swing * 0.12, y: chimney.y, vx: 0.0045 + swing * 0.003, vy: -0.0105 - hacher(frames, chimney.seed, 43) * 0.003,
        duree: SMOKE_FRAMES, ech0: 0.7, ech1: 2.6, a: 0.5, teinte: [grey, grey, grey * 1.03], ondule: 1.3, amp: 1.5e-3 });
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
      // une fontaine ne jaillit, une cheminée ne fume, que si on peut la voir (à quelques cases près du champ).
      survey(space);
      for (const fountain of fountains) {
        if (fountain.x > view.camX - 3 && fountain.x < view.camX + view.l + 3 && fountain.y > view.camY - 3 && fountain.y < view.camY + view.h + 4) gush(fountain, frames);
      }
      for (const chimney of chimneys) {
        if (chimney.x > view.camX - 4 && chimney.x < view.camX + view.l + 2 && chimney.y > view.camY - 1 && chimney.y < view.camY + view.h + 4) puff(chimney, frames, ambience);
      }
      fauna.step(space, frames, view, heroX, heroY);
      boats.step(space, frames, view, ambience);
      tree.step(space, frames, view);
    }
    // Les ailes et les roues qui tournent, près du champ ; la nuit, le héros porte sa lampe. Les lumières (lot 10)
    // valent aussi dans une maison : le rai de ses fenêtres.
    function image(space, ambience, time, heroX, heroY, sprites, glows, lamps, traits) {
      const view = rendu.vue, frames = Math.floor(time * 60);
      lights.image(space, ambience, time, view, sprites, glows);
      tree.image(space, ambience, time, view, sprites, glows);
      if (space.interieur) return;
      survey(space);
      for (const turn of turning) {
        if (turn.x < view.camX - 5 || turn.x > view.camX + view.l + 5 || turn.y < view.camY - 5 || turn.y > view.camY + view.h + 5) continue;
        sprites.push({ nom: `${turn.name}_turn${Math.floor(frames / turn.cadence) % turn.images}`, x: turn.x, y: turn.y, tri: turn.foot });
      }
      for (const move of moving) {
        if (move.x < view.camX - 5 || move.x > view.camX + view.l + 5 || move.y < view.camY - 5 || move.y > view.camY + view.h + 8) continue;
        const sprite = { nom: `${move.frames}${Math.floor(frames / move.cadence) % move.images}`, x: move.x, y: move.y, tri: move.foot };
        if (move.lift) sprite.haut = move.lift;
        sprites.push(sprite);
      }
      fauna.image(space, ambience, frames, view, sprites, glows, heroX, heroY);
      boats.image(space, ambience, frames, view, sprites, traits);
      if (ambience.nuit <= 0.3) return;
      lamps.push({ x: heroX, y: heroY - 0.5, rayon: 3.4, force: ambience.nuit * 0.72, coul: [1, 0.84, 0.6] });
    }
    // Les pas du héros dans un sol qui les garde (lot 10, D37 ; le réglage « traces » d'un sol, src/tilesets/*.js) :
    // sombres, lents à s'effacer ; en courant, la boue gicle.
    function footprint(space, step) {
      const tint = TERRAINS[caseEn(space, step.x, step.y)?.sol]?.traces;
      if (!tint) return;
      // Plus grande et plus appuyée que la trace du sable (main.js) : la boue garde l'empreinte, et la vase craquelée
      // mangerait une trace fine (a au-delà de 1 : l'opacité de l'image, 0,5, portée à 0,8).
      semer({ nom: "trace", x: step.x + 0.5, y: step.y + 0.62, duree: 900, ech0: 1.5, ech1: 1.5, a: 1.6, couche: "sol", teinte: tint });
      if (!step.course) return;
      for (let i = 0; i < 4; i++) {
        semer({ nom: "goutte", x: step.x + 0.5 + (i - 1.5) * 0.12, y: step.y + 0.6, vx: (i - 1.5) * 0.012, vy: -0.03 - hacher(i, step.x, step.y) * 0.02,
          grav: 5e-3, duree: 16, a: 0.95, teinte: tint.map((value) => value * 0.8), tri: step.y + 0.66, ech0: 1.1, ech1: 0.9 });
      }
    }
    return { pas, image, footprint, fauna, reveal: tree.reveal };
  }
