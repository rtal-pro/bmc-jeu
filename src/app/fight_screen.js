  // src/app/fight_screen.js
  // L'écran de combat de Rodolphe (D45) : son labo V18, tel quel, dans un cadre (outils/fight_screen.py). Il reçoit de la
  // partie la bestiole engagée, le lieu, l'heure, l'équipe et le sac ; il y rend l'issue. Rien de son dessin n'est ici.
  var FIGHT_FOODS = ["moules_marinieres", "tarte_sucre", "pain_epices", "betises_cambrai", "merveilleux"];
  // Où l'on se bat, selon le sol : levels/<zone>/fight.json (D75).
  var FIGHT_PLACES = LEVEL.fight;
  // Le chapeau de Quinquin dans le décor de son combat, en parts de sa largeur et de sa hauteur : le retour à la carte en part (D78).
  var FIGHT_HAT = [0.165, 0.3];
  // Ses données, lues à la première ouverture. Rien n'est embarqué deux fois : ses icônes, son grimoire et ses niveaux d'évolution
  // sont ceux du sac, et le bestiaire prend ici les planches du carnet (D56).
  var fightData = (() => {
    let data = null;
    return () => data ??= { ...JSON.parse(el("fight-screen").textContent), icons: BAG_SCREEN.icons, book: BAG_SCREEN.book, evolve: BAG_SCREEN.evolve };
  })();
  function createFightScreen(profile, wildlife, hour, mapReturn) {
    const panel = el("fight");
    let data = null, frame = null;
    const codeOf = (id) => Object.keys(data.numbers).find((code) => data.numbers[code] === id);

    // Son refuge, tel qu'il l'enregistre, à partir des recrues de la partie ; et retour.
    function refuge() {
      const { wild } = profile, prises = {}, known = (code) => data.numbers[code] !== void 0;
      for (const one of wild.adopted) if (known(one.code)) prises[data.numbers[one.code]] ??= { mode: one.caught ? "capture" : "adoption", niveau: one.level ?? 1, xp: one.xp ?? 0 };
      return { respect: wild.respect, prises, equipe: wild.team.filter(known).map((code) => data.numbers[code]) };
    }
    function keep(state) {
      const { wild } = profile, codes = Object.fromEntries(Object.entries(data.numbers).map(([code, id]) => [id, code]));
      wild.respect = state.respect;
      wild.team = state.equipe.map((id) => codes[id]);
      for (const [id, one] of Object.entries(state.prises)) {
        const news = { code: codes[id], trust: one.confiance, caught: one.mode === "capture", level: one.niveau, xp: one.xp }, old = wild.adopted.find((other) => other.code === news.code);
        if (old) Object.assign(old, news, { trust: old.trust });
        else wild.adopted.push(news);
      }
    }

    // actor.duel : un duel (D62), { first } qui joue en premier (0 Quinquin, 1 l’autre), et pour un habitant (D64) { name, level, place, round, more } ;
    // sans name, c’est le Minot. onEnd reçoit « won », « lost », « recruited » ou « left ».
    function open(actor, onEnd) {
      if (frame) return;
      data ??= fightData();
      const at = wildlife.spot(actor), ground = caseEn(wildlife.space, Math.floor(at.x), Math.floor(at.y))?.sol, time = hour();
      let first = true;
      const view = frame = document.createElement("iframe");
      view.title = `Combat contre ${actor.kind.name}`;
      view.allow = "autoplay";
      view.style.visibility = "hidden";
      view.game = {
        sheets: data.sheets, scenes: data.scenes, quinquin: data.quinquin, minot: data.minot, mode: actor.duel ? "duel" : "sauvage", first: actor.duel?.first ?? -1, foe: actor.duel ?? {}, music: data.music,
        icons: data.icons, starter: data.numbers[starterOf(profile)], lead: data.numbers[teamOf(profile).find((code) => healthOf(profile, code)) ?? starterOf(profile)],
        book: data.book, out: (id) => !healthOf(profile, codeOf(id)),
        grown: (friend) => grow(friend, grownOf(profile, codeOf(friend.id))),
        rested: (friend) => { view.game.grown(friend); friend.forme = Math.max(1, Math.round(friend.formeMax * healthOf(profile, codeOf(friend.id)) / 100)); },
        // ses sorts choisis dans le bestiaire, et les maux gardés du dernier combat (D51)
        armed: (friend, equip) => { friend.alliee = teamOf(profile).some((code) => !healthOf(profile, code)); equip(friend, spellsOf(profile, codeOf(friend.id))).statuts = ailmentsOf(profile, codeOf(friend.id)).map((nom) => ({ nom, tours: null })); },
        // l'équipe, et celle qui sort du combat avec ses coups et ses maux (D54)
        team: () => teamOf(profile).filter((code) => data.numbers[code] !== void 0).map((code) => data.numbers[code]),
        bench: (friend, fought = true) => {
          const code = codeOf(friend.id);
          if (fought || friend.forme < friend.formeMax * healthOf(profile, code) / 100 - 0.5) setHealth(profile, code, 100 * friend.forme / friend.formeMax);
          setAilments(profile, code, friend.statuts.map((one) => one.nom).filter((name) => data.book.rules.status[name].persistent));
        },
        // ce qu'un niveau gagné lui apprend (D52)
        evolveAt: (id) => data.evolve[codeOf(id)] ?? Infinity,
        fresh: (id, news) => { const one = recordOf(profile, codeOf(id)); one.fresh = [...new Set([...one.fresh ?? [], ...news])]; },
        learn: (id, spells) => { const one = recordOf(profile, codeOf(id)); one.spells = spells; one.fresh = (one.fresh ?? []).filter((spell) => !spells.includes(spell)); },
        rival: data.numbers[actor.kind.code],
        place: actor.duel?.place ? actor.duel.place : actor.fished ? FIGHT_PLACES.fished : FIGHT_PLACES.grounds[ground] ?? FIGHT_PLACES.usual, hour: time >= WILD.dusk || time < WILD.dawn ? "nuit" : "jour",
        tools: [profile.tools.net, itemCount(profile, "filet_peche") > 0, itemCount(profile, "cage_metallique") > 0],
        eat: (index) => removeItem(profile, FIGHT_FOODS[index], 1),
        tired: (rival) => { rival.forme = Math.max(1, Math.floor(rival.formeMax * actor.forme / 100)); },
        mood: (contact) => Object.assign(contact, { agressivite: actor.temper, ouverture: actor.temper > 80, verrou: !!actor.wary, stock: FIGHT_FOODS.map((id) => itemCount(profile, id)) }),
        ready: (friends) => {
          view.style.visibility = "";
          const start = first && !friends;
          first = false;
          return start;
        },
        leave: (state) => {
          if (mapReturn.isOpen()) return;
          const [friend, rival] = state.acteurs;
          view.game.bench(friend, state.tour > 1);
          if (state.contact) Object.assign(actor, { temper: state.contact.agressivite, wary: state.contact.verrou });
          actor.forme = Math.ceil(100 * rival.forme / rival.formeMax);
          const result = !state.termine ? "left" : state.issue ? "recruited" : state.gagnant === 0 ? "won" : "lost";
          const show = () => {
            close();
            onEnd(result);
          };
          if (result === "won" && actor.duel?.more) return show();                // la bestiole suivante du même duel : on ne revient pas à la carte
          const ground = view.contentDocument.getElementById("terrain").getBoundingClientRect();
          mapReturn.play([ground.x + ground.width * FIGHT_HAT[0], ground.y + ground.height * FIGHT_HAT[1]], show);
        },
        getItem: (key) => key.includes("REFUGE") ? JSON.stringify(refuge())
          : JSON.stringify({ [data.numbers[starterOf(profile)]]: { niveau: profile.companion.level, xp: profile.companion.xp } }),
        setItem: (key, text) => {
          const state = JSON.parse(text), own = state[data.numbers[starterOf(profile)]];
          if (key.includes("REFUGE")) keep(state);
          else if (own) profile.companion = { ...profile.companion, level: own.niveau, xp: own.xp };
        }
      };
      // Hors du labo : ni décor, ni mode, ni niveau à régler ; la bestiole est celle que le joueur a engagée.
      const start = "<script>const JEU=frameElement.game,localStorage=JEU;</" + "script><style>#modes,#choisirDecor,#reglageNiveau,#rejouer,#m>[data-pic]:last-child{display:none!important}#m{pointer-events:none}</style></head>";
      view.srcdoc = data.page.replace("</head>", () => start);
      view.addEventListener("load", () => view.contentWindow?.focus());
      panel.replaceChildren(view);
      panel.hidden = false;
    }
    function close() {
      frame = null;
      panel.replaceChildren();
      panel.hidden = true;
      window.focus();
    }
    // La bestiole que le Minot oppose à celle-ci : { code, name }.
    const foeOf = (code) => (data ??= fightData()).foes[code];
    return { open, foeOf, able: () => teamOf(profile).some((code) => healthOf(profile, code)), isOpen: () => !!frame };
  }
