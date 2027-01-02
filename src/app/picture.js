  // src/app/picture.js
  // L'image du moment (sortie de main.js, D78) : rassemble ce que chaque module veut montrer (héros, habitants, bestioles, particules,
  // lampes), le donne au rendu (src/rendu/monde.js), puis pose par-dessus les repères, les jauges et les panneaux. Elle ne change
  // aucune règle : le pas de jeu est dans main.js. Noms selon D7 ; les clés de la scène sont celles du moteur.
  function createPicture(context) {
    const { renderer, canvas, overlay, game, profile, state, camera, particles, calm, ambience, lightOf, viewBox, workshop, keys } = context;
    const { companion, alone, loot, stashes, decors, wildlife, bait, actions, meeting, prologue, pastime, talks, speech, satchelView, minimap, tracker } = context;
    const { angling } = actions, hero = game.heros, pen = overlay.getContext("2d"), showSign = createActionSign(overlay);
    let lastReading = "", lastSprites = [];

    // Ce que ferait le bouton ici : « Casser », « Attraper », « Parler »…
    function actionLabel() {
      if (meeting.isOpen() || prologue.halted() || angling.isOpen() || actions.busy() || game.dialogue || hero.mouv
        || game.trajet || game.transition || satchelView.isOpen()) return null;
      const x = hero.x + DX[hero.dir], y = hero.y + DY[hero.dir], south = hero.dir === SUD, npc = pnjEn(game, x, y);
      if (npc) return { text: "Parler", x: npc.x, y: south ? npc.y + 1.9 : npc.y - 1.2 };
      const planned = actions.plan();
      if (planned?.prey) return { text: planned.prey.label, x: planned.x, y: planned.y - 0.9 };
      if (planned?.wild) return { text: planned.wild.actor.kind.name, x: planned.x, y: planned.y - 0.75 };
      if (planned?.gesture === "sleep") return { text: "Dormir", x, y: south ? y + 1.9 : y - 0.9 };
      if (planned?.stash) return { text: "Casser", x, y: south ? y + 1.9 : y - 0.9 };
      const rule = decors.ruleAt(espaceCourant(game), x, y);
      if (planned?.gesture !== "cut" && peutPecher(game).ok && profile.equipped !== "net" && profile.equipped !== "sickle")
        return { text: "Pêcher", x, y: south ? hero.y - 1.25 : y - 0.7, above: true };
      if (!rule || !planned) return null;
      const refused = planned.gesture === "refuse";
      return { text: refused ? planned.text : GESTURE_LABELS[rule.gesture], locked: refused, x, y: south ? y + 1.9 : y - 0.7 };   // jamais sur son visage
    }

    // Les habitants, l'appel de ceux qui ont une quête, et la lumière des gardes la nuit.
    function addResidentSprites(light, sprites, lamps) {
      const { time } = state, field = renderer.champVisible();
      for (const npc of game.pnjs) {
        if (npc.espace !== game.espace || !npc.tenue) continue;
        const spot = position(npc), x = spot.x + 0.5, y = spot.y + 0.86;          // un habitant entre deux cases (D35)
        sprites.push({ nom: figureFrame(npc.tenue, npc, time), x, y, ombre: true, reflet: true });
        if (!game.dialogue && (questCalls(profile, npc.id) || prologue.calls(npc.id) || pastime.calls(npc.id)))
          sprites.push({ nom: "bulle", x, y: y - 1.9 + Math.sin(time * 3) * 0.05, tri: 1e6 });
        // La nuit, une lumière suit les gardes des portes, comme la lampe du héros (src/app/ambiance.js), s'ils sont près
        // de l'écran : les lampes du jeu sont comptées (src/rendu/frame.js).
        if (npc.routine?.light && light.nuit > 0.3 && Math.abs(x - camera.x) < field.l / 2 + 4 && Math.abs(y - camera.y) < field.h / 2 + 4)
          lamps.push({ x, y: y - 0.5, rayon: 3.4, force: light.nuit * 0.72, coul: [1, 0.84, 0.6] });
      }
    }
    function addParticles(sprites, decals, glows) {
      for (const one of particles) {
        if (one.retard > 0) continue;
        const share = one.vie / one.duree;
        const sprite = { nom: one.nom, x: one.x, y: one.y, ech: one.ech0 + (one.ech1 - one.ech0) * share,
          a: one.a * (1 - share) * Math.min(1, one.vie / 6 + 0.4), teinte: one.teinte, tri: one.tri ?? 1e5 };
        (one.couche === "sol" ? decals : one.couche === "lueur" ? glows : sprites).push(sprite);
      }
    }

    // La scène que le rendu dessine ; `feet` : le pied du héros à l'écran et sa hauteur d'étage.
    function scene(space, light, feet) {
      const { time } = state, sprites = [], decals = [], glows = [], lines = [], lamps = [];
      // L'image de chaque personnage selon son mouvement et l'heure (D16, src/da/figures.js).
      if (actions.busy()) {
        const shown = actions.sprites(feet.x, feet.y, feet.haut, time);
        sprites.push(...shown.sprites);
        lines.push(...shown.lines);
      } else sprites.push({ nom: figureFrame("heros", hero, time), x: feet.x, y: feet.y, haut: feet.haut, ombre: true, reflet: true });
      sprites.push(...loot.sprites());
      stashes.draw(space, viewBox(), sprites, lines);
      wildlife.draw(viewBox(), sprites);
      bait.draw(sprites);
      sprites.push(...prologue.sprites(time), ...talks.sprites());
      const follower = alone() ? null : companion.sprite(time, renderer, starterOf(profile).code);
      if (follower) sprites.push(follower);
      addResidentSprites(light, sprites, lamps);
      addParticles(sprites, decals, glows);
      ambience.image(space, light, time, feet.x, feet.y, sprites, glows, lamps, lines);
      const change = game.transition, fade = change ? 1 - Math.abs(1 - 2 * change.t / change.duree) : 0;
      // Le héros (son pied, sa hauteur d'étage) : un rempart qui le cache s'ouvre autour de lui (D26, rendu/frame.js).
      return { camX: camera.x, camY: camera.y + actions.jolt(), temps: time, amb: light, vent: calm ? 0.3 : 1, fondu: fade, maquette: space.interieur ? 0 : 1,
        sprites, decalques: decals, lueurs: glows, traits: lines, lampes: lamps, heros: { x: feet.x, y: feet.y, haut: feet.haut ?? 0 } };
    }

    // Par-dessus l'image : les calques de l'Atelier, les jauges, l'étiquette du geste, le repère de la quête, la pêche.
    function drawOverlay(space, feet) {
      const ratio = Math.min(devicePixelRatio || 1, 2), width = canvas.clientWidth, height = canvas.clientHeight, at = { x: feet.x, y: feet.y };
      if (overlay.width !== Math.round(width * ratio) || overlay.height !== Math.round(height * ratio)) {
        overlay.width = Math.round(width * ratio);
        overlay.height = Math.round(height * ratio);
      }
      pen.setTransform(ratio, 0, 0, ratio, 0, 0);
      dessinerCalque(pen, width, height, renderer.vue, space, workshop.layers, state.tapped, state.time);
      talks.overlay(pen, renderer.vue, calm ? 0 : state.time);
      drawActionOverlay(pen, renderer.vue, at, actions.gauges());
      showSign(renderer.vue, actionLabel(), hero.dir === SUD);
      tracker.draw(pen, renderer.vue, at, state.time, !!game.dialogue || meeting.isOpen() || prologue.halted() || angling.isOpen());
      angling.overlay(pen, renderer.vue, width, height, at);
    }

    function showPanels(space) {
      const said = game.dialogue;
      speech.draw(said, state.letters);
      el("quick").style.display = said || meeting.isOpen() ? "none" : "";
      el("quick").classList.toggle("efface", angling.isOpen());                   // jamais retiré : un doigt peut encore tenir l’appât
      el("entete").classList.toggle("fishing", angling.isOpen());                // écran bas : la jauge prend le haut, l'encart du lieu se réduit (D119)
      el("minimap").classList.toggle("cache", !!said);
      const reading = lecture(space, hero.x, hero.y, hero.etagePrec);
      workshop.showPosition(space);
      if (reading !== lastReading) {
        el("lecture").textContent = reading;
        lastReading = reading;
      }
      el("aide").hidden = keys.utilisees && state.frames > 600 || !!said || speech.choosing();
    }

    function draw() {
      renderer.redimensionner(canvas.clientWidth, canvas.clientHeight, devicePixelRatio || 1);
      const space = espaceCourant(game), spot = position(hero), feet = { x: spot.x + 0.5, y: spot.y + 0.86, haut: spot.haut };
      const shown = scene(space, lightOf(space), feet);
      renderer.dessiner(shown);
      lastSprites = shown.sprites;
      minimap.draw(spot.x, spot.y, renderer.vue, state.time, tracker.target());
      drawOverlay(space, feet);
      showPanels(space);
    }
    return { draw, sprites: () => lastSprites };
  }
