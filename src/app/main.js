  // src/app/main.js
  // La partie : la page, les modules branchés entre eux, le pas de jeu et la boucle. L'image du moment est dans picture.js, l'Atelier
  // dans workshop.js, l'accès des contrôles dans demo.js (D78). `state` est ce qu'ils partagent : l'heure du jeu, si elle avance, les
  // images et le temps écoulés, les lettres déjà dites d'une réplique, la case touchée.
  // hab : la planche du jeu (D12), fabriquée une fois.
  function demarrer(repris, hab) {
    const q = new URLSearchParams(location.search);
    const canvas = el("jeu"), calque = el("calque");
    let rendu;
    try {
      rendu = new Rendu(canvas);
      rendu.definirRelief(q.get("relief") !== "0");      // ?relief=0 : lumière plate (comparaison, D11)
    } catch (error) {
      breakdown(canvas.getContext("webgl2") ? "L'affichage du jeu n'a pas pu démarrer." : "Ce jeu a besoin de WebGL2, que ce navigateur ne fournit pas. Il fonctionne dans les versions récentes de Chrome, Firefox, Edge et Safari.", error);
      window.__pret = true;
      return;
    }
    let memo = {};
    try {
      memo = JSON.parse(localStorage.getItem("bmc-jeu") ?? "{}");
    } catch {
    }
    const etat = { ...memo, ...repris };
    const retenir = () => {
      try {
        localStorage.setItem("bmc-jeu", JSON.stringify({ heure: Math.round(state.hour * 4) / 4, cours: state.running, placeFolded: state.placeFolded }));
      } catch {
      }
    };
    // Les cartes des biomes, celles du biome de départ en tête (D10) : la première est celle où le jeu commence.
    const SOURCES = [...CARTES_BAC].sort((a, b) => (BIOMES[b.biome]?.depart ? 1 : 0) - (BIOMES[a.biome]?.depart ? 1 : 0));
    // ?carte=<id> : la partie commence sur cette carte (les contrôles de la Côte d'Opale, D19).
    const wanted = SOURCES.findIndex((source) => source.id === q.get("carte"));
    if (wanted > 0) SOURCES.unshift(...SOURCES.splice(wanted, 1));
    const partie = creerPartie(SOURCES);
    const h = partie.heros;
    if (etat.x !== void 0 && etat.y !== void 0) {
      h.x = etat.x;
      h.y = etat.y;
      h.dir = etat.dir ?? 0;
      h.etage = h.etagePrec = etat.etage ?? 3;
    }
    if (q.get("x")) {
      h.x = Number(q.get("x"));
      h.y = Number(q.get("y"));
      h.dir = Number(q.get("d") ?? 0);
      h.etage = h.etagePrec = Number(q.get("z") ?? 3);
    }
    const calme = matchMedia("(prefers-reduced-motion: reduce)").matches;
    setAsideBrokenSave();
    const fresh = opensPrologue(q);                       // une partie neuve : le réveil, au matin (D62, src/app/prologue.js)
    const frozen = Number(q.get("t") ?? 0) * 60;
    const state = { hour: Number(q.get("h") ?? (fresh ? LEVEL.story.hour : etat.heure ?? 15.5)), running: q.get("fige") ? false : etat.cours ?? !calme,
      frames: frozen, time: frozen / 60, letters: 0, tapped: null, placeFolded: !!etat.placeFolded };
    const cam = { x: h.x + 0.5, y: h.y + 0.35 };
    // Les habitants du marais (lot 9, D35, src/core/residents.js), chacun déjà au poste de l'heure.
    addResidents(partie, SOURCES, state.hour);
    // Chiconou, qui suit le héros (D38) ; il salue au début de la partie.
    const companion = createCompanion(partie);
    const alone = () => q.get("compagnon") === "0" || !profile.team.includes(profile.starter);      // au refuge (D77), ou ?compagnon=0 : sans lui (images de référence)
    companion.place();
    companion.greet();
    // Le sac, les outils et les décors cassés de la partie (D39). ?sac=neuf : repartir de rien ; ?outils=tous : tout avoir.
    let savedSatchel = null;
    try {
      if (q.get("sac") !== "neuf" && !fresh) savedSatchel = localStorage.getItem(SATCHEL_KEY);
    } catch {
    }
    const profile = readProfile(savedSatchel);
    if (fresh) startStory(profile);
    if (!profile.story.bag) teleporter(partie, LEVEL.story.start);
    if (q.get("outils") === "tous") {
      for (const tool of TOOLS) profile.tools[tool] = true;
      // De quoi nourrir pendant les essais, comme dans le labo.
      for (const [id, count] of [["moules_marinieres", 3], ["tarte_sucre", 3], ["pain_epices", 3], ["betises_cambrai", 3], ["merveilleux", 1]]) if (!itemCount(profile, id)) addItem(profile, id, count);
    }
    const saveSatchel = createSaver(profile);
    const particules = [];
    let annonceFin = 0;
    const entrees = new Entrees(el("manette"));
    const workshop = createWorkshop({ query: q, game: partie, sources: SOURCES, state, keys: entrees, handle: (event) => traiter(event), save: retenir });
    createHeader({ state, save: retenir, workshop });
    const minimap = new Minimap(el("minimap"));
    const annonce = el("annonce");
    function annoncer(t) {
      annonce.textContent = t;
      annonce.hidden = false;
      annonceFin = state.frames + 150;
    }
    const speech = createSpeech(partie);
    canvas.addEventListener("pointerdown", (e) => {
      entrees.utilisees = true;
      satchelView.closeChoices();
      entrees.appuis.add("scene");
      if (meeting.isOpen() || prologue.halted() || angling.isOpen() && !angling.ready()) return;
      if (partie.dialogue || actions.busy()) {
        entrees.agir();
        return;
      }
      const r = canvas.getBoundingClientRect(), v = rendu.vue;
      const px = v.camX + (e.clientX - r.left) / v.px, py = v.camY + (e.clientY - r.top) / v.px;
      if (!alone() && companion.touched(px, py)) {
        companion.greet();
        return;
      }
      if (meet.touch(px, py)) return;
      const cx = Math.floor(px), cy = Math.floor(py);
      const t = viser(partie, cx, cy);
      if (t && (stashes.at(espaceCourant(partie), cx, cy)?.state < 2 || decors.ruleAt(espaceCourant(partie), cx, cy) || bed.at(cx, cy))) {
        // Ce qui se casse ou se fouille (D39) : s'arrêter devant, et agir.
        if (t.dirFinale === null && t.dirs.length) t.dirFinale = t.dirs.pop();
        t.agir = true;
      }
      if (t) {
        partie.trajet = t;
        state.tapped = { x: cx, y: cy, t: 30 };
      }
    });
    // Le nom de la carte où se tient le héros (un espace en assemble plusieurs).
    const nomIci = () => {
      const e = espaceCourant(partie);
      return e.cartes.find((c) => c.id === caseEn(e, h.x, h.y)?.carte)?.nom ?? e.cartes[0].nom;
    };
    const semer = (p) => particules.push({ vx: 0, vy: 0, grav: 0, vie: 0, duree: 60, ech0: 1, ech1: 1, a: 1, couche: "dessus", retard: 0, ...p });
    const vie = creerAmbiance(rendu, semer);
    const decors = createDecorState(partie, profile, rendu), stashes = createStashes(partie, profile, rendu, { drop: (found, x, y) => loot.drop(found, x, y), full: (id) => took(id, 0) });
    // Les bestioles sauvages, l'appât, la rencontre (D42, src/wild/).
    const wildlife = createWildlife({ game: partie, profile, renderer: rendu, decors, sow: semer, hour: () => state.hour, lives: (wet) => profile.story.given || wet && profile.story.path === 0 });
    const baitButton = document.createElement("button");
    const questIcons = createQuestIcons(profile, hab, partie), satchelView = createSatchelView(profile, hab, [baitButton], () => state.hour, () => partie.espace.startsWith(LEVEL.shelter), questIcons);
    // Un objet entre au sac (0 : il n'y tient pas). Une trouvaille, il la brandit la première fois.
    const took = (id, count) => {
      satchelView.note(id, count);
      if (!count) return;
      if (ITEMS[id].rare && !profile.seen[id]) actions.show(id);
      profile.seen[id] = true;
    };
    const loot = createLoot(partie, profile, semer, took);
    const viewBox = () => {
      const seen = rendu.champVisible();
      return { x0: cam.x - seen.l / 2, x1: cam.x + seen.l / 2, y0: cam.y - seen.h / 2, y1: cam.y + seen.h / 2 };
    };
    // Les petites bêtes du marais, pour le filet : prises, puis relâchées (D44). Une bestiole se branchera de la même façon,
    // par sa propre source ; son caught ouvrira la rencontre au lieu de remplir le sac (D39).
    const critters = { nearest: (x, y, reach, heroX, heroY) => {
      const prey = vie.fauna.nearest(espaceCourant(partie), ambianceDe(espaceCourant(partie)), state.frames, rendu.vue, x, y, reach, heroX, heroY);
      return prey && { ...prey, picture: `item_${prey.id}`, label: "Attraper", caught: () => annoncer(release(profile, prey.id)) };
    } };
    // Une bestiole au filet : la rencontre s'ouvre, avec l'avantage de la surprise si on l'a approchée à pas de loup (D40).
    const wildPrey = { nearest: (x, y, reach, heroX, heroY) => {
      const actor = wildlife.nearest(x, y, reach) ?? wildlife.nearest(heroX, heroY, reach), at = actor && wildlife.spot(actor);
      return at && { id: actor.kind.code, wild: true, x: at.x, y: at.y - 0.35, away: Math.hypot(at.x - x, at.y - 0.35 - y), label: actor.kind.name, caught: ({ surprised }) => meeting.open(actor, surprised) };
    } };
    const preySources = [critters, wildPrey];
    const meet = createApproach(partie, wildlife, () => meeting);
    const bed = createBed({ game: partie, profile, state, speech, say: annoncer, save: () => { saveSatchel(); retenir(); } });
    const actions = createActions({ game: partie, bed, meet, wildlife, meetCaught: (actor) => prologue.caught(actor) || (talks.fished(actor), meeting.open(actor)), mayFish: () => prologue.mayFish(), prize: (x, y) => questHaul(profile, x, y), hauled: (id) => talks.hauled(id), baitNear: (x, y) => bait.near(x, y), profile, decors, loot, stashes, sow: semer, preySources, took, showFrame: (name) => rendu.showFrame(name), say: annoncer, hour: () => state.hour,
      reap: (rule, x, y) => talks.reap(rule, x, y), fauna: { alarm: vie.fauna.alarm, shoalNear: (x, y) => vie.fauna.shoalNear(espaceCourant(partie), state.frames, rendu.vue, x, y) }, handle: (event) => traiter(event) });
    const care = createCare(partie, profile, () => saveSatchel(), (event) => traiter(event));
    const welcoming = createWelcome(profile, () => state.hour);
    const { angling } = actions, mapReturn = createMapReturn(hatOnScreen), fight = createFightScreen(profile, wildlife, () => state.hour, mapReturn, care, welcoming);
    const meeting = createMeeting({ game: partie, profile, wildlife, actions, fight, mapReturn, welcoming, sow: semer });
    const prologue = createPrologue({ took, speech, game: partie, profile, companion, wildlife, actions, fight, sow: semer, say: annoncer, save: () => saveSatchel(), handle: (event) => traiter(event) });
    const lesson = createLesson(partie, profile, speech, prologue.talk, () => saveSatchel());
    const challenge = createChallenge(partie, profile, fight, annoncer, () => saveSatchel());
    const pastime = createPastime(profile, () => saveSatchel());
    const talks = createQuestTalk({ lesson, care, challenge, pastime, prologue, fight, meeting, speech, game: partie, profile, wildlife, loot, actions, satchelView, hour: () => state.hour, say: annoncer, save: () => saveSatchel() });
    const bait = createBait({ game: partie, wildlife, actions, sow: semer, say: annoncer });
    dressBaitButton(baitButton, bait, hab);
    const tracker = createQuestTracker(partie, profile, questIcons, (page) => satchelView.toggle(true, "quetes", page), prologue.goal);
    FULLSCREEN.bind(el("fullscreen"));
    createRestart({
      speech, say: annoncer,
      busy: () => mapReturn.isOpen() || meeting.isOpen() || prologue.halted() || angling.isOpen() || fight.isOpen() || satchelView.isOpen() || actions.busy() || !!partie.dialogue || !!partie.transition,
      erase: saveSatchel.erase
    });
    entrees.raccourci = (name) => {
      if (meeting.isOpen() || prologue.halted() || angling.isOpen()) return;
      if (name === "appat") {
        bait.hold();
        return;
      }
      if (partie.dialogue || actions.busy()) return;
      if (name === "sac") satchelView.toggle();
      else if (name === "outil") satchelView.cycle();
      else satchelView.equipAt(name);
    };
    function traiter(v) {
      if (v.t === "pas" && v.type === "sable") semer({ nom: "trace", x: v.x + 0.5, y: v.y + 0.62, duree: 480, a: 0.75, couche: "sol" });
      else if (v.t === "pas") vie.footprint(espaceCourant(partie), v);
      else if (v.t === "atterri") for (let i = 0; i < 4; i++) semer({ nom: "fumee", x: v.x + 0.5 + (i - 1.5) * 0.16, y: v.y + 0.85, vx: (i - 1.5) * 8e-3, vy: -6e-3, duree: 26, ech0: 0.5, ech1: 1.1, a: 0.6 });
      else if (v.t === "herbe") rendu.froisse.set(v.y * 4096 + v.x, 24);
      else if (v.t === "carte") {
        annoncer(v.nom);
        el("nomCarte").textContent = v.nom;
      } else if (v.t === "espace") {
        companion.place();
        loot.gather();
        rendu.definirEspace(espaceCourant(partie));
        decors.attach(espaceCourant(partie));
        minimap.build(espaceCourant(partie), rendu.hab);
        workshop.showTravels();
        cam.x = h.x + 0.5;
        cam.y = h.y + 0.35;
        particules.length = 0;
        annoncer(nomIci());
        el("nomCarte").textContent = nomIci();
      } else if (v.t === "dialogue") state.letters = 0;
    }
    function pas() {
      state.frames++;
      state.time = state.frames / 60;
      if (state.running) {
        state.hour = (state.hour + 24 / (1200 * 60)) % 24;                           // une journée en 20 minutes (D35)
        if (state.frames % 30 === 0) workshop.showHour();
      }
      let e = entrees.lire();
      if (prologue.still()) e = { ...e, dir: null, action: false };
      const d = partie.dialogue, avant = d ? d.i : -1;
      if (d) {
        const ligne = d.lignes[d.i];
        if (state.letters < ligne.length) {
          state.letters += 1.3;
          if (e.action) {
            state.letters = ligne.length;
            e = { ...e, action: false };
          }
        }
      }
      profile.clock++;
      meet.step(actions.busy());
      wildlife.step(viewBox());
      bait.step();
      talks.step();
      bed.step();
      if (meeting.isOpen()) meeting.refresh();
      if (actions.busy()) actions.step(e);
      else if (meeting.isOpen() || prologue.halted()) partie.trame++;
      else {
        const busy = !!(partie.dialogue || partie.transition), arriving = !!partie.trajet?.agir && !partie.trajet.dirs.length;
        const input = actions.before(e), said = partie.dialogue;                       // déjà ouverte : un indice, pas un habitant
        for (const event of avancer(partie, input)) traiter(event);
        if (!said && partie.dialogue) talks.listen();
        else if (d && !partie.dialogue) talks.receive();
        actions.after(arriving && !partie.trajet);
        if (e.action && !busy && !partie.dialogue && !actions.busy() && companion.faced()) companion.greet();
      }
      companion.step();
      prologue.step();
      loot.step();
      decors.step(viewBox());
      stashes.step();
      satchelView.step(state.frames, partie.espace);
      if (state.frames % 180 === 0) saveSatchel();
      // Ce que l'écran montre, pour que les habitants ne changent de poste que hors de vue (D35).
      const champ = rendu.champVisible();
      updateResidents(partie, state.hour, { espace: partie.espace, x0: cam.x - champ.l / 2, x1: cam.x + champ.l / 2, y0: cam.y - champ.h / 2, y1: cam.y + champ.h / 2 });
      if (partie.dialogue && partie.dialogue.i !== avant && avant >= 0) state.letters = 0;
      const esp = espaceCourant(partie), amb = ambianceDe(esp);
      const seen = position(h);                           // sa place à l'image près : la faune juge son allure
      vie.pas(esp, amb, state.frames, state.time, seen.x + 0.5, seen.y + 0.5);
      for (let i = particules.length - 1; i >= 0; i--) {
        const p = particules[i];
        if (p.retard > 0) {
          p.retard--;
          continue;
        }
        p.x += p.vx;
        p.y += p.vy;
        p.vy += p.grav;
        if (p.ondule) p.y += Math.sin(state.time * p.ondule + p.duree) * (p.amp ?? 4e-3);
        if (++p.vie >= p.duree) particules.splice(i, 1);
      }
      // La caméra suit le héros ; dehors, elle s'arrête à 2,5 cases au-delà du bord de la carte.
      const pos = position(h), v = rendu.champVisible(), marge = esp.interieur ? 8 : 2.5;
      const bx = pos.x + 0.5, by = pos.y + 0.35 - pos.haut * 0.4 - vie.reveal(esp, bx, pos.y);
      cam.x += (bx - cam.x) * 0.14;
      cam.y += (by - cam.y) * 0.14;
      const borner = (c, taille, vue) => taille + 2 * marge <= vue ? taille / 2 : Math.max(vue / 2 - marge, Math.min(taille - vue / 2 + marge, c));
      cam.x = borner(cam.x, esp.l, v.l);
      cam.y = borner(cam.y, esp.h, v.h);
      if (esp.interieur) {
        cam.x = esp.l / 2;
        cam.y = esp.h / 2 - 0.3;
      }
      if (state.tapped && --state.tapped.t <= 0) state.tapped = null;
      if (annonceFin && state.frames > annonceFin) {
        annonce.hidden = true;
        annonceFin = 0;
      }
    }
    // Dedans, la lumière de la maison ; dehors, celle de l'heure (voir rendu/heure.js).
    const ambianceDe = (esp) => esp.interieur ? { ...AMBIANCE_INTERIEUR, heure: state.hour } : ambiance(state.hour);   // dedans aussi, l'heure (les rais des fenêtres, lot 10)
    const picture = createPicture({ renderer: rendu, canvas, overlay: calque, game: partie, profile, state, camera: cam, particles: particules, calm: calme, ambience: vie,
      lightOf: ambianceDe, viewBox, workshop, keys: entrees, companion, alone, loot, stashes, decors, wildlife, bait, actions, meeting, prologue, pastime, talks, speech,
      satchelView, minimap, tracker });
    // Son chapeau à l'écran, la carte redessinée d'abord : elle ne l'était plus pendant le combat (D84).
    function hatOnScreen() {
      picture.draw();
      const { x, y, haut } = position(h), { camX, camY, px } = rendu.vue;
      return [(x + 0.5 - camX) * px, (y - 0.4 - haut - camY) * px];
    }
    rendu.definirHabillage(hab);
    rendu.definirEspace(espaceCourant(partie));
    decors.attach(espaceCourant(partie));
    minimap.build(espaceCourant(partie), hab);
    el("nomCarte").textContent = nomIci();
    workshop.showHour();
    if (q.get("atelier")) workshop.toggle(true);
    let dernier = performance.now(), reste = 0;
    const fige = !!q.get("pause");
    workshop.meter.ready(performance.now());
    workshop.showMeter();
    function boucle(t) {
      if (LOADING.isOpen() || welcoming.isOpen() || workshop.catalogueOpen() || satchelView.isOpen() || fight.isOpen() || lesson.isOpen() || care.isOpen() || challenge.isOpen() || pastime.isOpen() || talks.hunting()) {
        dernier = t;
        return;
      }
      reste += Math.min(0.1, (t - dernier) / 1e3);
      dernier = t;
      let n = 0;
      while (reste >= 1 / 60 && n < 4 && !fige && !mapReturn.isOpen()) {
        pas();
        reste -= 1 / 60;
        n++;
      }
      if (n === 4) reste = 0;
      picture.draw();
      if (workshop.meter.tick(t)) workshop.showMeter();
    }
    if (!profile.story.bag) prologue.start();
    pas();
    picture.draw();
    runLoop(boucle, () => rendu.lost);
    window.__demo = createDemo({ state, dressing: hab, particles: particules, step: pas, picture, workshop, parts: {
      partie, companion, profile, actions, preySources, fauna: vie.fauna, loot, decors, stashes, wildlife, bait, meeting, fight, mapReturn, prologue,
      satchel: satchelView, rendu, meter: workshop.meter, minimap, entrees } });
    window.claude?.hot?.snapshot?.(() => ({ heure: state.hour, cours: state.running, x: h.x, y: h.y, dir: h.dir, etage: h.etagePrec }));
    window.__pret = true;
    LOADING.start();                                   // le mur se finit, puis la partie commence (D91)
  }
  var chaud = window.claude?.hot;
  loadPieceImages().then(() => fabriquer(HABILLAGE)).then((hab) => {
    if (chaud?.ready) chaud.ready((d) => demarrer(d ?? {}, hab));
    else demarrer(chaud?.data ?? {}, hab);
  }).catch((error) => breakdown("Le jeu n'a pas pu démarrer.", error));
