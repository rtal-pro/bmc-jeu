  // src/app/workshop.js
  // L'Atelier (sorti de main.js, D78) : le panneau des réglages d'essai. L'heure, les voyages d'un biome à l'autre, les calques, la règle
  // de pêche, le vérificateur des cartes, la position du joueur, le catalogue et le compteur d'images. `state` est l'état de la partie
  // (main.js) : l'Atelier en règle l'heure. Noms selon D7.
  function createWorkshop({ query, game, sources, state, keys, handle, save }) {
    const panel = el("atelier"), opener = el("ouvrir"), hero = game.heros;
    const pressed = (button, on) => button.setAttribute("aria-pressed", String(on));
    const toggle = (open) => {
      if (open) showReport();
      panel.hidden = !open;
      el("app").classList.toggle("atelier-ouvert", open);
      opener.setAttribute("aria-expanded", String(open));
      opener.textContent = open ? "Fermer" : "Atelier";
    };
    opener.addEventListener("click", () => toggle(panel.hidden));

    // Aller d'un biome à l'autre (D19) : au départ de la première carte de chaque biome qui en a une, dehors. Seuls
    // les boutons des autres biomes se montrent : l'Atelier tient sur un écran d'iPad sans défiler.
    const travels = [];
    const showTravels = () => {
      for (const [biomeId, button] of travels) button.hidden = biomeId === espaceCourant(game).biome;
    };
    for (const [biomeId, biome] of Object.entries(BIOMES)) {
      const first = sources.find((source) => source.biome === biomeId && !source.interieur);
      if (!first) continue;
      const button = document.createElement("button");
      button.className = "puce";
      button.type = "button";
      button.textContent = `Aller : ${biome.nom}`;
      button.addEventListener("click", () => {
        const start = first.objets.find((object) => object.genre === "depart") ?? { x: 1, y: 1, dir: SUD };
        game.trajet = null;
        game.dialogue = null;
        teleporter(game, { carte: first.id, x: start.x, y: start.y, dir: start.dir ?? SUD });
        handle({ t: "espace" });
      });
      el("voyages").append(button);
      travels.push([biomeId, button]);
    }
    showTravels();

    // Le catalogue du biome où se tient le joueur (D18) : le jeu s'arrête tant qu'il est ouvert.
    const catalogue = new Catalogue();
    const biomeHere = () => {
      const space = espaceCourant(game);
      return caseEn(space, hero.x, hero.y)?.biome ?? space.biome;
    };
    el("openCatalogue").addEventListener("click", () => {
      keys.tenues = [];
      catalogue.open(biomeHere(), espaceCourant(game).interieur);
    });

    const slider = el("heure"), running = el("cours");
    const showHour = () => {
      slider.value = String(Math.round(state.hour * 4) / 4);
      el("heureLue").textContent = heureLisible(state.hour);
    };
    slider.addEventListener("input", () => {
      state.hour = Number(slider.value);
      state.running = false;
      pressed(running, false);
      showHour();
      save();
    });
    for (const button of panel.querySelectorAll("[data-heure]")) button.addEventListener("click", () => {
      state.hour = Number(button.dataset.heure);
      showHour();
      save();
    });
    running.addEventListener("click", () => {
      state.running = !state.running;
      pressed(running, state.running);
      save();
    });
    pressed(running, state.running);

    const layers = { blocage: false, etages: false, types: false, zones: false, objets: false };
    for (const name of (query.get("calques") ?? "").split(",")) if (name in layers) layers[name] = true;
    for (const button of panel.querySelectorAll("[data-calque]")) {
      const name = button.dataset.calque;
      pressed(button, layers[name]);
      button.addEventListener("click", () => {
        layers[name] = !layers[name];
        pressed(button, layers[name]);
      });
    }

    const showRule = () => {
      for (const button of panel.querySelectorAll("[data-stricte]")) pressed(button, button.dataset.stricte === "1" === game.pecheStricte);
      el("regleLue").innerHTML = game.pecheStricte
        ? "On ne pêche que depuis <strong>l'étage 3</strong>. Essaie depuis le pont ou le plateau : la ligne est refusée."
        : "On pêche de <strong>toute case où l'on tient debout</strong>, face à une eau plus basse : berge, ponton, pont, plateau.";
    };
    for (const button of panel.querySelectorAll("[data-stricte]")) button.addEventListener("click", () => {
      game.pecheStricte = button.dataset.stricte === "1";
      showRule();
    });
    showRule();

    // Le vérificateur : chaque carte du jeu relue, à la première ouverture de l'Atelier (une seconde de calcul) ; le détail ne s'affiche
    // que pour une carte refusée.
    function showReport() {
      if (el("rapport").textContent) return;
      const reports = sources.map((source) => verifier(sources, source.id)), refused = reports.filter((report) => report.fautes.length);
      el("rapport").textContent = refused.length
        ? [`${refused.length} carte(s) refusée(s) sur ${reports.length}`, ...refused.map((report) => formater(report))].join("\n")
        : `${reports.length} cartes relues : toutes acceptées.`;
      el("rapport").className = refused.length ? "refus" : "accord";
    }

    // L'Atelier suit le joueur : sa position, et le catalogue du biome où il se tient.
    let lastPosition = "";
    const showPosition = (space) => {
      const position = playerPosition(space, hero.x, hero.y, hero.etagePrec), biomeId = biomeHere();
      const key = position ? `${position.x} ${position.y} ${position.z} ${position.place} ${biomeId}` : "";
      if (key === lastPosition) return;
      lastPosition = key;
      el("playerX").textContent = position?.x ?? "–";
      el("playerY").textContent = position?.y ?? "–";
      el("playerZ").textContent = position?.z ?? "–";
      el("playerPlace").textContent = position?.place ?? "";
      const available = catalogue.has(biomeId);
      el("openCatalogue").disabled = !available;
      el("openCatalogue").textContent = available ? `Ouvrir le catalogue · ${BIOMES[biomeId]?.nom ?? biomeId}` : "Ce biome n'a pas encore de catalogue";
    };

    // Le compteur d'images (src/app/mesure.js) ; ?mesure=5 raccourcit la mesure pour les contrôles.
    const meter = new FrameMeter();
    const showMeter = () => {
      el("fps").textContent = meter.lastSecond ?? "–";
      el("mesureLue").textContent = meter.describe();
      el("mesurer").disabled = !!meter.run;
    };
    el("mesurer").addEventListener("click", () => {
      meter.start(Number(query.get("mesure") ?? 60));
      showMeter();
    });

    return { toggle, showTravels, showHour, showPosition, layers, meter, showMeter, catalogueOpen: () => catalogue.isOpen };
  }
