  // src/app/great_tree.js
  // Ce qui vit autour d'un bâtiment « feuillu » (D58, le grand arbre de Bourrasque ; levels/marsh/tileset.js) et dans son
  // tronc, du décor sans état (l'heure, le temps, hacher). Dehors : des feuilles et des pétales qui tombent de la couronne ;
  // la bourrasque, un tourbillon de feuilles qui monte autour du tronc toutes les GUST_EVERY secondes ; le jour, un vol
  // d'oiseaux blancs autour de la cime ; la nuit, des lucioles autour de ses petites lumières et dans les rameaux (ses lanternes : l'image _lit, lights.js). La caméra se lève
  // quand on vient à son pied (reveal), pour qu'on voie sa couronne. Dedans : ce qui luit, et des poussières d'or. Les
  // images : art/pieces/marsh_great_tree.py. Noms selon D7 (en anglais) ; appelé par ambiance.js, et main.js (reveal).
  function createGreatTree(rendu, semer) {
    const GUST_EVERY = 11, GUST_LASTS = 6, GUST_LEAVES = 34, BIRDS = 6, FIREFLIES = 26, SWARM = 6;
    const LIFT = 3.9, LIFT_SIDE = 11, LIFT_SOUTH = 11;       // la caméra : de combien elle monte, et d'où (cases autour du pied)
    const HONEY = [1, 0.72, 0.3], FIREFLY = [0.72, 1, 0.35], GOLD_DUST = [1, 0.86, 0.5];
    // Dedans : la couleur, la hauteur et la taille de ce qui luit, par meuble (art/pieces/marsh_tree_room.py).
    const INDOORS = { tree_glow_mushrooms: [[0.35, 0.95, 1], 0.55, 1.5], tree_sap_spring: [[1, 0.78, 0.3], 0.9, 3.4], tree_garland: [HONEY, 1.6, 2.6], tree_stump_table: [HONEY, 1.3, 1.6] };
    let spaceSeen = null, trees = [], lamps = [];
    function survey(space) {
      if (spaceSeen === space) return;
      spaceSeen = space;
      trees = space.objets.filter((thing) => thing.genre === "batiment" && BATIMENTS[thing.motif]?.feuillu)
        .map((thing) => ({ x: thing.x + thing.l / 2, foot: thing.y + thing.h - 0.04, lights: (PIECE_GLOWS[BATIMENTS[thing.motif].dessin] ?? []).map(([x, y]) => [thing.x + x, thing.y + thing.h - 0.04 + y]) }));
      lamps = space.interieur ? space.objets.filter((thing) => INDOORS[thing.motif]) : [];
    }
    const inView = (view, tree) => tree.x > view.camX - 12 && tree.x < view.camX + view.l + 12 && tree.foot > view.camY - 2 && tree.foot < view.camY + view.h + 18;
    const smooth = (value) => value <= 0 ? 0 : value >= 1 ? 1 : value * value * (3 - 2 * value);
    // De combien de cases la caméra se lève pour un héros en (x, y) : tout au pied de l'arbre, moins en s'éloignant.
    function reveal(space, x, y) {
      survey(space);
      let lift = 0;
      for (const tree of trees) {
        const south = y + 1 - tree.foot;
        if (south > -1) lift = Math.max(lift, LIFT * smooth((LIFT_SIDE - Math.abs(x - tree.x)) / 5) * smooth((LIFT_SOUTH - south) / 4) * smooth((south + 1) / 1.5));
      }
      return lift;
    }
    // Une feuille ou un pétale se détache de la couronne toutes les neuf images, et tombe en se balançant.
    function step(space, frames, view) {
      survey(space);
      if (frames % 9) return;
      for (const tree of trees) {
        if (!inView(view, tree)) continue;
        const side = hacher(frames, 1, 171) * 2 - 1, height = 6 + hacher(frames, 2, 171) * 6, depth = hacher(frames, 3, 171) * 2 - 0.6;
        const fall = 0.011 + hacher(frames, 4, 171) * 0.008;
        semer({ nom: hacher(frames, 5, 171) < 0.4 ? "great_tree_petal" : "great_tree_leaf", x: tree.x + side * 8.5, y: tree.foot - height, vx: 0.006 + hacher(frames, 6, 171) * 0.01, vy: fall,
          duree: Math.round((height + depth) / fall), a: 0.95, ech0: 0.9, ech1: 0.75, ondule: 2.4, amp: 0.012, tri: tree.foot + depth });
      }
    }
    // La bourrasque : une vis de feuilles, large en bas, qui tourne en montant ; devant le tronc, puis derrière.
    function gust(tree, time, sprites) {
      const since = time % GUST_EVERY;
      if (since > GUST_LASTS) return;
      for (let i = 0; i < GUST_LEAVES; i++) {
        const along = (since - hacher(i, 1, 172) * 2.2) / (GUST_LASTS - 2.2);
        if (along <= 0 || along >= 1) continue;
        const angle = along * 9 + hacher(i, 2, 172) * 6.283, wide = (3.4 + 3.6 * Math.sin(along * Math.PI)) * (0.75 + 0.4 * hacher(i, 3, 172));
        const near = Math.sin(angle), height = 0.4 + along * (9 + 5 * hacher(i, 4, 172));
        sprites.push({ nom: i % 3 ? "great_tree_leaf" : "great_tree_petal", x: tree.x + Math.cos(angle) * wide, y: tree.foot - height + near * wide * 0.28, tri: tree.foot + near * 0.6,
          miroir: Math.cos(angle * 2 + i) > 0, ech: 0.85 + 0.25 * near, a: Math.min(1, along * 6, (1 - along) * 5) });
      }
    }
    function birds(tree, time, day, sprites) {
      for (let i = 0; i < BIRDS; i++) {
        const angle = time * 0.42 + i * 0.36 + Math.sin(time * 0.21 + i) * 0.2, near = Math.sin(angle);
        const beat = Math.sin(time * 0.9 + i * 1.7) > 0.55 ? 1 : [0, 1, 2, 1][Math.floor(time * 9 + i * 1.3) % 4];      // il bat des ailes, puis plane
        sprites.push({ nom: `great_tree_bird${beat}`, x: tree.x + Math.cos(angle) * (9.5 + i * 0.35), y: tree.foot - 13.2 + near * 2.4 + Math.sin(time * 1.1 + i * 2) * 0.3 - (i % 3) * 0.5,
          tri: tree.foot + (near > 0 ? 0.5 : -0.5), ech: 0.9 + 0.2 * near, a: day });
      }
    }
    function dots(glows, count, seed, seconds, strength, tint, place, size) {
      for (let i = 0; i < count; i++) {
        const phase = hacher(i, seed, 173) * 6.283, blink = strength * Math.max(0, Math.sin(seconds * (0.7 + hacher(i, seed, 174)) + phase * 3)) ** 2;
        if (blink < 0.03) continue;
        const [x, y] = place(i, phase);
        const at = { nom: "light_soft_dot", x: x + Math.sin(seconds * 0.37 + phase) * 0.7, y: y + Math.sin(seconds * 0.29 + phase * 1.7) * 0.5, teinte: tint };
        glows.push({ ...at, ech: size * 3.6, a: 0.35 * blink }, { ...at, ech: size, a: blink });
      }
    }
    // Les lucioles d'une petite lumière : elles tournent autour d'elle, chacune à son pas, et s'allument l'une après
    // l'autre ; pâles le jour, vives la nuit.
    function swarm(glows, [x, y], seed, seconds, strength) {
      for (let i = 0; i < SWARM; i++) {
        const phase = hacher(i, seed, 176) * 6.283, pace = (0.5 + hacher(i, seed, 177) * 0.7) * (i % 2 ? 1 : -1), wide = 0.45 + 0.75 * hacher(i, seed, 178);
        const blink = strength * (0.35 + 0.65 * Math.max(0, Math.sin(seconds * 1.6 + phase * 2)));
        const at = { nom: "light_soft_dot", x: x + Math.cos(seconds * pace + phase) * wide, y: y + Math.sin(seconds * pace * 1.3 + phase) * wide * 0.8, teinte: FIREFLY };
        glows.push({ ...at, ech: 0.5, a: 0.4 * blink }, { ...at, ech: 0.13, a: blink });
      }
    }
    function image(space, ambience, time, view, sprites, glows) {
      if (!rendu.hab.places.light_soft_dot) return;               // un habillage sans les pièces du marais
      survey(space);
      for (const lamp of lamps) {
        const [tint, height, size] = INDOORS[lamp.motif], breath = 0.8 + 0.2 * Math.sin(time * 1.3 + lamp.x * 2.1);
        glows.push({ nom: "light_soft_dot", x: lamp.x + lamp.l / 2, y: lamp.y + lamp.h - height, ech: size, a: 0.34 * breath, teinte: tint });
      }
      if (lamps.length) dots(glows, 22, 7, time, 0.75, GOLD_DUST, (i) => [1.5 + hacher(i, 8, 175) * (space.l - 3), 0.5 + hacher(i, 9, 175) * (space.h - 2.5)], 0.09);
      for (const tree of trees) {
        if (!inView(view, tree)) continue;
        gust(tree, time, sprites);
        if (ambience.nuit < 0.6) birds(tree, time, Math.min(1, (0.6 - ambience.nuit) * 4), sprites);
        const night = Math.min(1, ambience.nuit * 1.6);
        tree.lights.forEach((light, i) => swarm(glows, light, i, time, 0.45 + 0.55 * night));
        if (night <= 0.05) continue;
        dots(glows, FIREFLIES, 3, time, night, FIREFLY, (i) => [tree.x + (hacher(i, 4, 175) - 0.5) * 18, tree.foot + 0.6 - hacher(i, 5, 175) * 13], 0.1);
      }
    }
    return { step, image, reveal };
  }
