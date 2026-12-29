  // src/app/bag_screen.js
  // Le sac, le bestiaire et l'épicerie de Rodolphe (D44, D46) : sa page, telle quelle, dans un cadre (outils/bag_screen.py). Il lit et enregistre son
  // état comme dans sa maquette ; ici, cet état vient du sac de la partie et y retourne. Rien de son dessin n'est ici.
  var BAG_SCREEN = JSON.parse(el("bag-screen").textContent);
  // Le moment de la journée (D47) ; la nuit est celle des bestioles (WILD.dusk, WILD.dawn).
  function dayMoment(hour) {
    const clock = `${Math.floor(hour)} h ${String(Math.floor(hour % 1 * 6) * 10).padStart(2, "0")}`;
    const [nom, ciel, astre] = hour >= WILD.dusk || hour < WILD.dawn ? ["Nuit", "#14204a", "lune"] : hour < 11 ? ["Matin", "#8fd3f5", "lever"]
      : hour < 14 ? ["Midi", "#3fa9e8", "soleil"] : hour < 18 ? ["Après-midi", "#5fb4e0", "soleil"] : ["Soir", "#d9603b", "coucher"];
    return { nom, heure: clock, ciel, astre };
  }
  // Une image de son dossier, prête à afficher.
  var bagImage = (() => {
    const urls = {}, kinds = { png: "image/png", webp: "image/webp", woff: "font/woff", svg: "image/svg+xml" };
    return (name) => {
      const sheet = BAG_SCREEN.sheets[name];                          // une planche du carnet, posée dans la grille de son bestiaire (D56)
      if (!urls[name] && sheet) urls[name] = URL.createObjectURL(new Blob([BAG_SCREEN.frame.replace("{sheet}", fightData().sheets[sheet])], { type: kinds.svg }));
      if (!urls[name] && BAG_SCREEN.files[name]) {
        const bytes = Uint8Array.from(atob(BAG_SCREEN.files[name]), (letter) => letter.charCodeAt(0));
        urls[name] = URL.createObjectURL(new Blob([bytes], { type: kinds[name.split(".").at(-1)] }));
        delete BAG_SCREEN.files[name];
      }
      return urls[name] ?? "";
    };
  })();
  function createBagScreen(profile, picture, onClose, hour, atRefuge, questIcons) {
    const panel = el("satchel"), url = bagImage, plants = Object.keys(ITEMS).filter((id) => ITEMS[id].plant);
    const codes = { ...BAG_SCREEN.codes, ...Object.fromEntries(plants.map((id) => [id, `item_${id}`])) };      // ses 42 objets, et les plantes (D70)
    const idOf = Object.fromEntries(Object.entries(codes).map(([id, code]) => [code, id]));
    const quest = (id) => ITEMS[id].kind === "quete";
    const numberOf = (code) => Number(code.slice(4)), codeOf = (number) => `BMC-${String(number).padStart(3, "0")}`, starter = () => numberOf(starterOf(profile));      // ses numéros sont ceux du bestiaire
    let frame = null, shown = {};
    const points = (number, level) => Math.ceil(forme(number, level) * healthOf(profile, codeOf(number)) / 100);

    // Ses images portent son code ; une plante cueillie pour Solange porte le nom de sa pièce.
    const forme = (number, level) => Math.round(BAG_SCREEN.formes[number] + (level - 1) * Math.max(1, BAG_SCREEN.formes[number] * 0.04)) + (grownOf(profile, codeOf(number)).forme ?? 0);   // la formule du combat (D45)
    const file = (name) => name === "p_plante" ? picture("iris", 64).toDataURL() : name.startsWith("item_") ? picture(name.slice(5), 64).toDataURL() : url(`img/${name}.png`) || url(`img/${name}.svg`);

    // Ce que Quinquin possède, dans la forme que son écran enregistre.
    function read() {
      const kept = Array.isArray(profile.bag.bag) ? profile.bag : { seq: 0, uid: 0, bag: [], favs: [] };
      const old = new Map(kept.bag.map((one) => [one.id, one]));
      let { seq, uid } = kept;
      const owned = Object.keys(codes).filter((id) => !quest(id)).map((id) => [codes[id], id === "epuisette" ? Number(profile.tools.net) : itemCount(profile, id)]).filter(([, count]) => count);
      const bag = owned.map(([code, count]) => {
        const one = old.get(code) ?? { u: ++uid, id: code, n: 0 };
        return count > one.n ? { ...one, n: count, t: ++seq, neu: true } : { ...one, n: count };
      });
      // Ses bestioles : Chiconou et les recrues, avec la Forme gardée du dernier combat (D47).
      const mon = {}, own = (number, { level = 1, xp = 0 }, cf) => { mon[number] ??= { plus: grownOf(profile, codeOf(number)), sorts: spellsOf(profile, codeOf(number)), neufs: recordOf(profile, codeOf(number))?.fresh ?? [], maux: ailmentsOf(profile, codeOf(number)), lv: level, xp, pv: points(number, level), etat: null, cf }; };
      shown = mon;
      if (hasCompanion(profile)) own(starter(), profile.companion, kept.mon?.[starter()]?.cf ?? profile.companion.trust);
      for (const one of profile.wild.adopted) if (BAG_SCREEN.formes[numberOf(one.code)]) own(numberOf(one.code), one, one.trust);
      return JSON.stringify({ ...kept, tout: false, vus: profile.wild.seen.map(numberOf), mon, seq, uid, bag, equipe: teamOf(profile).map(numberOf),
        or: profile.bricks, ligne: codes[profile.bait] ?? null, villes: profile.towns,
        quetes: Object.keys(codes).filter((id) => quest(id) && itemCount(profile, id)).map((id) => codes[id]),
        cueillette: Object.keys(ITEMS).filter((id) => ITEMS[id].keepsake && itemCount(profile, id)).map((id) => [`item_${id}`, ITEMS[id].name, ITEMS[id].about, ITEMS[id].keepsake]) });   // un souvenir se garde après sa quête (D67)
    }
    // Les plantes dans la forme de ses objets : nom, poche, rareté, valeur, texte ; le texte dit la quête qui en attend.
    const plantRows = () => Object.fromEntries(plants.map((id) => {
      const want = questWants(profile).find((one) => one.item === id), { name, price, about } = ITEMS[id];
      return [codes[id], [name, "plante", 0, price, want ? `${about} Pour « ${QUESTS[want.quest].title} » : ${Math.min(want.had, want.count)} sur ${want.count}.` : about]];
    }));
    // Ce que son écran a changé : donné, jeté, mis sur la ligne, rangé.
    function write(key, text) {
      const state = JSON.parse(text);
      profile.bag = state;
      profile.bait = idOf[state.ligne] ?? null;
      profile.bricks = state.or;
      profile.wild.team = state.equipe.filter((number) => number !== starter()).map(codeOf);
      profile.wild.order = state.equipe.map(codeOf);
      for (const number in state.mon) {                          // nourrie dans le sac : elle reprend de la Forme
        const was = shown[number]?.pv, { pv, lv, plus, sorts, neufs } = state.mon[number], one = recordOf(profile, codeOf(number));
        if (one && plus) one.plus = plus;
        if (one && sorts?.length) one.spells = sorts;
        if (one?.fresh && neufs) one.fresh = neufs;
        if (was !== void 0 && pv !== was) setHealth(profile, codeOf(number), 100 * pv / forme(number, lv));
        if (was !== void 0) shown[number].pv = pv;
      }
      for (const one of profile.wild.adopted) one.trust = state.mon[numberOf(one.code)]?.cf ?? one.trust;
      for (const id of Object.keys(codes)) {
        if (quest(id) || id === "epuisette") continue;
        const count = state.bag.find((one) => one.id === codes[id])?.n ?? 0, had = itemCount(profile, id);
        if (count > had) addItem(profile, id, count - had);
        else if (count < had) removeItem(profile, id, had - count);
      }
    }

    // L'évolution demandée dans la fiche (D48) : rend son nouvel état à l'écran, ou rien si elle est refusée.
    const evolveAt = (number) => BAG_SCREEN.evolve[codeOf(number)] ?? 1;            // chaque bestiole a son niveau (D52)
    function change(from, to) {
      if (!BAG_SCREEN.formes[to] || (recordOf(profile, codeOf(from))?.level ?? 1) < evolveAt(from) || !evolve(profile, codeOf(from), codeOf(to))) return null;
      const known = profile.bag.mon;
      if (known?.[from]) known[to] = known[from];
      return JSON.parse(read());
    }

    function open(first = "sac", quest = null) {
      if (frame) return;
      const page = BAG_SCREEN.page.replace(/img\/[\w-]+\.(?:png|webp|woff)/g, (name) => url(name));
      frame = document.createElement("iframe");
      frame.title = "Le sac de Quinquin";
      frame.game = { plants: plantRows(), keeper: LEVEL.residents.find((one) => one.role === "keeper")?.nom.split(",")[0] ?? "la soigneuse", quests: () => questList(profile, questIcons), questNodes: questIcons, follow: (id) => { profile.tracked = id; }, quest, noBag: !profile.story.bag, reputation: profile.reputation, file, forme, added: BAG_SCREEN.added, icons: BAG_SCREEN.icons, book: BAG_SCREEN.book, get starter() { return starter(); }, screen: first, evolve: change, evolveAt, training: BAG_SCREEN.training, most: BAG_SCREEN.most, get refuge() { return atRefuge(); }, grow, close: onClose, moment: () => dayMoment(hour()), getItem: read, setItem: write };
      const start = "<script>const JEU=frameElement.game,localStorage=JEU;</" + "script><style>.lab,#essais,.nav a[hidden]{display:none!important}@media(orientation:landscape) and (max-height:560px){.nav:not(:has([hidden])) a[href=\"#bestiaire\"]{display:none}}</style></head>";
      frame.srcdoc = page.replace("</head>", () => start);
      frame.addEventListener("load", () => {
        const view = frame?.contentDocument;
        if (!view) return;
        view.addEventListener("keydown", (event) => {
          const typing = /INPUT|SELECT/.test(event.target.tagName);
          if (event.code === "Escape" || event.code === "KeyI" && !typing) onClose();
        });
        frame.contentWindow.focus();
      });
      panel.replaceChildren(frame);
      panel.hidden = false;
    }
    function close() {
      frame = null;
      panel.replaceChildren();
      panel.hidden = true;
    }
    return { open, close, isOpen: () => !!frame, icon: () => url("img/n_sac.png") };
  }
