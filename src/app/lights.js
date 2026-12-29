  // src/app/lights.js
  // Les lumières du lot 10 (D37), du décor sans état (l'heure, le temps, hacher), que ambiance.js appelle à chaque
  // image. La nuit, les bâtiments allument leurs lampes, chacun à son heure : sur la pièce fixe se pose son image
  // allumée (<pièce>_lit, art/pieces/marsh_house_lights.py), triée juste devant elle ; son code lumière éclaire le mur et
  // le sol autour (src/rendu/shaders.js). Le matin, des rais de soleil descendent à travers les arbres, et des grains
  // de poussière dorée y flottent ; dans une maison, le jour, chaque fenêtre pose son rai sur le plancher. Les rais et
  // la poussière s'ajoutent à la scène éclairée (la couche des lueurs) ; leurs images : art/pieces/marsh_light_effects.py.
  // Noms selon D7 (en anglais) ; l'interface avec ambiance.js : createLights, image.
  function createLights(rendu) {
    const TREES = new Set(["marsh_pollard_willow", "marsh_alder", "marsh_grey_willow"]);
    const WINDOWS = new Set(["wall_window", "pinwheel_window", "stained_window", "tree_knot_window"]);
    // Les heures des lampes : la plupart s'allument entre 19 h 12 et 20 h 24 et s'éteignent entre 22 h et minuit ;
    // l'estaminet ferme tard, le boulanger rallume son fournil avant l'aube.
    const LATE = { marsh_house_estaminet: [18.8, 25.4], marsh_great_tree: [18.6, 30.4] };   // le grand arbre veille jusqu'à l'aube
    const DAWN = { marsh_house_boulangerie: [3.6, 7.2] };
    const SWITCH = 0.03;                                 // une lampe s'allume ou s'éteint en deux minutes du jeu
    const WARM = [1, 0.86, 0.58], EVENING = [1, 0.7, 0.4], DUST = [1, 0.84, 0.5];
    let spaceSeen = null, houses = [], beams = [], windows = [];
    function survey(space) {
      if (spaceSeen === space) return;
      spaceSeen = space;
      houses = [];
      beams = [];
      windows = [];
      const places = rendu.hab.places;
      for (const thing of space.objets) {
        const drawing = thing.genre === "batiment" && BATIMENTS[thing.motif]?.dessin;
        if (drawing && places[`${drawing}_lit`]) {
          const [on, off] = LATE[drawing] ?? [19.2 + hacher(thing.x, thing.y, 111) * 1.2, 22 + hacher(thing.x, thing.y, 112) * 2];
          houses.push({ name: `${drawing}_lit`, x: thing.x, foot: thing.y + thing.h - 0.04, on, off, dawn: DAWN[drawing], seed: houses.length });
        }
        // Une fenêtre d'intérieur : son carreau, au milieu de son image et un peu au-dessus de sa mi-hauteur.
        if (space.interieur && thing.genre === "meuble" && WINDOWS.has(thing.motif) && places[thing.motif]) {
          const place = places[thing.motif], foot = thing.y + thing.h - 0.06;
          windows.push({ x: thing.x - place.ax + place.l / 2, y: foot - place.ay + place.hc * 0.42, stained: thing.motif === "stained_window", seed: windows.length });
        }
      }
      if (space.interieur) return;
      // Un rai pour un arbre sur seize environ, tiré une fois pour toutes ; il descend de sa couronne.
      for (let y = 0; y < space.h; y++) for (let x = 0; x < space.l; x++) {
        if (TREES.has(caseEn(space, x, y)?.decor) && hacher(x, y, 121) < 0.06) beams.push({ x: x + 0.6, y: y - 2.4, seed: beams.length });
      }
    }
    const inView = (view, x, y, side, above, below) => x > view.camX - side && x < view.camX + view.l + side && y > view.camY - above && y < view.camY + view.h + below;
    // La part allumée d'un bâtiment à l'heure h : 0 éteint, 1 allumé, entre les deux pendant qu'on l'allume.
    function lit(house, hour) {
      const span = (from, to) => {
        const time = hour < from - 12 ? hour + 24 : hour;          // la soirée qui passe minuit
        return Math.min(1, Math.max(0, (time - from) / SWITCH), Math.max(0, (to - time) / SWITCH));
      };
      return Math.max(span(house.on, house.off), house.dawn ? span(...house.dawn) : 0);
    }
    // Des grains de poussière qui flottent dans un rai, le long de son axe (dx, dy depuis son départ, en cases).
    function dust(glows, fromX, fromY, alongX, alongY, count, seed, seconds, strength) {
      for (let i = 0; i < count; i++) {
        const along = 0.15 + 0.75 * ((hacher(seed, i, 131) + seconds * 0.004 * (0.5 + hacher(seed, i, 132))) % 1);
        const side = (hacher(seed, i, 133) - 0.5) * 0.7 + Math.sin(seconds * 0.4 + i * 2.1) * 0.12;
        const twinkle = 0.45 + 0.55 * Math.max(0, Math.sin(seconds * (0.8 + hacher(seed, i, 134)) + i * 1.7));
        glows.push({ nom: "light_soft_dot", x: fromX + alongX * along + side, y: fromY + alongY * along + Math.sin(seconds * 0.3 + i) * 0.08,
          ech: 0.09, a: strength * twinkle, teinte: DUST });
      }
    }
    function image(space, ambience, time, view, sprites, glows) {
      if (!rendu.hab.places.light_soft_dot) return;               // un habillage sans les pièces du lot 10
      survey(space);
      const hour = ambience.heure ?? 12, seconds = time;
      if (space.interieur) {
        // Le jour, le rai de chaque fenêtre : vers l'ouest le matin, vers l'est l'après-midi ; il pâlit vers midi
        // (le soleil passe de l'autre côté) et au soir.
        const day = Math.min(1, Math.max(0, (hour - 7) / 1.2), Math.max(0, (19 - hour) / 1.2)) * Math.min(1, Math.abs(hour - 12.5) / 0.6);
        if (day <= 0) return;
        const afternoon = hour > 12.5, warmth = Math.min(1, Math.abs(hour - 12.5) / 5);
        for (const window of windows) {
          if (!inView(view, window.x, window.y, 3, 1, 5)) continue;
          const tint = window.stained ? (window.seed % 2 ? [0.75, 0.8, 1] : [1, 0.72, 0.78]) : [1, 1 - 0.1 * warmth, 0.86 - 0.24 * warmth];
          glows.push({ nom: "light_window_beam", x: window.x, y: window.y, miroir: afternoon, a: 0.75 * day, teinte: tint });
          dust(glows, window.x, window.y + 0.3, afternoon ? 0.9 : -0.9, 2.4, 6, window.seed + 50, seconds, 0.55 * day);
        }
        return;
      }
      // La nuit, les lampes des bâtiments ; la flamme vacille un peu.
      for (const house of houses) {
        if (!inView(view, house.x + 3, house.foot, 7, 1, 9)) continue;
        const share = lit(house, hour) * Math.min(1, ambience.nuit * 2.5);
        if (share <= 0) continue;
        const flicker = 0.93 + 0.07 * Math.sin(seconds * 7.1 + house.seed * 2.3) * Math.sin(seconds * 3.3 + house.seed);
        sprites.push({ nom: house.name, x: house.x, y: house.foot, tri: house.foot + 0.001, a: share * flicker });
      }
      // Les rais à travers les arbres : le matin de 6 h à 9 h 30, les plus forts vers 7 h, plus forts dans la brume ;
      // le soir de 16 h 30 à 20 h, plus orangés, venus de l'ouest — ils penchent de l'autre côté (miroir).
      const morning = Math.min(1, Math.max(0, (hour - 5.8) / 0.9), Math.max(0, (9.5 - hour) / 2.2));
      const evening = Math.min(1, Math.max(0, (hour - 16.6) / 1.2), Math.max(0, (19.9 - hour) / 0.9));
      if (morning <= 0 && evening <= 0) return;
      const west = evening > morning, lean = west ? -1 : 1;
      const strength = west ? evening * 0.8 : morning * (0.55 + 0.45 * (ambience.brume ?? 0));
      for (const beam of beams) {
        if (!inView(view, beam.x, beam.y, 5, 1, 8)) continue;
        const breath = 0.7 + 0.3 * Math.sin(seconds * 0.35 + beam.seed * 1.9);
        // Le miroir retourne l'image dans sa place (src/rendu/monde.js, poser) : son départ, à 3,2 cases du bord gauche
        // (pieces/marsh_light_effects.py), passe à 0,8 ; on la décale d'autant pour qu'il reste sous la couronne.
        glows.push({ nom: "light_sunbeam", x: beam.x + (west ? 2.4 : 0), y: beam.y, miroir: west, a: strength * breath * 1.4, teinte: west ? EVENING : WARM });
        dust(glows, beam.x - 0.4 * lean, beam.y + 0.6, -2.2 * lean, 6.2, 7, beam.seed, seconds, 0.75 * strength);
      }
    }
    return { image };
  }
