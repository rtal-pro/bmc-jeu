  // src/app/fight_screen.js
  // L'écran de combat de Rodolphe (D45) : son labo V18, tel quel, dans un cadre (outils/fight_screen.py). Il reçoit de la
  // partie la bestiole engagée, le lieu, l'heure, l'équipe et le sac ; il y rend l'issue. Rien de son dessin n'est ici.
  var FIGHT_FOODS = ["moules_marinieres", "tarte_sucre", "pain_epices", "betises_cambrai", "merveilleux"];
  // Où l'on se bat, selon le sol : levels/<zone>/fight.json (D75).
  var FIGHT_PLACES = LEVEL.fight;
  // Le chapeau de Quinquin dans le décor de son combat, en parts de sa largeur et de sa hauteur : le retour à la carte en part (D84).
  var FIGHT_HAT = [0.165, 0.3];
  // Ses données, lues à la première ouverture. Rien n'est embarqué deux fois : ses icônes, son grimoire et ses niveaux d'évolution
  // sont ceux du sac, et le bestiaire prend ici les planches du carnet (D56).
  var fightData = (() => {
    let data = null;
    return () => data ??= { ...takeData("fight-screen"), icons: BAG_SCREEN.icons, book: BAG_SCREEN.book, evolve: BAG_SCREEN.evolve };
  })();
  function createFightScreen(profile, wildlife, hour, mapReturn, care, welcoming) {
    const panel = el("fight");
    let data = null, frame = null;
    const codeOf = (id) => Object.keys(data.numbers).find((code) => data.numbers[code] === id);

    // Son refuge range par espèce : il commence vide à chaque combat, et ce qu'il enregistre est la bestiole prise à l'instant (D77).
    function keep({ respect, prises }) {
      profile.wild.respect = respect;
      for (const [id, one] of Object.entries(prises)) welcome(profile, codeOf(Number(id)), { trust: one.confiance, caught: one.mode === "capture", level: one.niveau, xp: one.xp });
    }

    // actor.duel : un duel (D62), { first } qui joue en premier (0 Quinquin, 1 l’autre), et pour un habitant (D64) { name, level, place, round, more },
    // et trainer s’il a sa planche, dessinée derrière sa bestiole (D112) ; sans name, c’est le Minot. onEnd reçoit « won », « lost », « recruited » ou « left ».
    function open(actor, onEnd) {
      if (frame) return;
      data ??= fightData();
      const at = wildlife.spot(actor), ground = caseEn(wildlife.space, Math.floor(at.x), Math.floor(at.y))?.sol, time = hour(), leader = leaderOf(profile);
      let first = true;
      const view = frame = document.createElement("iframe");
      view.title = `Combat contre ${actor.kind.name}`;
      view.allow = "autoplay";
      view.style.visibility = "hidden";
      view.game = {
        sheets: data.sheets, scenes: data.scenes, quinquin: data.quinquin, minot: data.trainers[actor.duel?.trainer] ?? data.minot, mode: actor.duel ? "duel" : "sauvage", first: actor.duel?.first ?? -1, foe: actor.duel ?? { level: actor.level }, music: data.music,
        icons: data.icons,
        // ses écrans désignent une espèce par son rang (lead, rival) ; une bestiole de Quinquin garde en plus son numéro à elle, « un » (D77)
        lead: data.numbers[leader.code], leader: leader.id, kind: (un) => data.numbers[recordOf(profile, un).code],
        progress: (un) => ({ niveau: recordOf(profile, un).level, xp: recordOf(profile, un).xp }),
        gain: (un, { niveau, xp }) => Object.assign(recordOf(profile, un), { level: niveau, xp }),
        owned: (id) => profile.creatures.some((one) => one.code === codeOf(id)), room: () => profile.team.length < TEAM_MOST,
        book: data.book, out: (un) => !healthOf(profile, un),
        grown: (friend) => grow(friend, grownOf(profile, friend.un)),
        rested: (friend) => { view.game.grown(friend); friend.forme = Math.max(1, Math.round(friend.formeMax * healthOf(profile, friend.un) / 100)); },
        // ses sorts choisis dans le bestiaire, et les maux gardés du dernier combat (D51)
        armed: (friend, equip) => { friend.alliee = teamOf(profile).some((un) => !healthOf(profile, un)); equip(friend, spellsOf(profile, friend.un)).statuts = ailmentsOf(profile, friend.un).map((nom) => ({ nom, tours: null })); },
        // l'équipe, et celle qui sort du combat avec ses coups et ses maux (D54)
        team: () => teamOf(profile),
        bench: (friend, fought = true) => {
          const { un } = friend;
          if (fought || friend.forme < friend.formeMax * healthOf(profile, un) / 100 - 0.5) setHealth(profile, un, 100 * friend.forme / friend.formeMax);
          setAilments(profile, un, friend.statuts.map((one) => one.nom).filter((name) => data.book.rules.status[name].persistent));
        },
        // ce qu'un niveau gagné lui apprend (D52)
        evolveAt: (id) => data.evolve[codeOf(id)] ?? Infinity,
        fresh: (un, news) => { const one = recordOf(profile, un); one.fresh = [...new Set([...one.fresh ?? [], ...news])]; },
        learn: (un, spells) => { const one = recordOf(profile, un); one.spells = spells; one.fresh = (one.fresh ?? []).filter((spell) => !spells.includes(spell)); },
        rival: data.numbers[actor.kind.code],
        place: actor.duel?.place ? actor.duel.place : actor.fished ? FIGHT_PLACES.fished : FIGHT_PLACES.grounds[ground] ?? FIGHT_PLACES.usual, hour: time >= WILD.dusk || time < WILD.dawn ? "nuit" : "jour",
        tools: [profile.tools.net, itemCount(profile, "filet_peche") > 0, itemCount(profile, "cage_metallique") > 0],
        net: (level, fighterLevel) => netChance(actor.kind, level, fighterLevel),      // l'épuisette, comme sur la carte (D95)
        eat: (index) => removeItem(profile, FIGHT_FOODS[index], 1),
        tired: (rival) => { rival.forme = Math.max(1, Math.floor(rival.formeMax * actor.forme / 100)); },
        mood: (contact) => Object.assign(contact, { agressivite: actor.temper, ouverture: actor.temper > 80, verrou: !!actor.wary, stock: FIGHT_FOODS.map((id) => itemCount(profile, id)) }),
        ready: (friends) => {
          view.style.visibility = "";
          const start = first && !friends;
          first = false;
          return start;
        },
        welcome: (tool) => welcoming.open(profile.creatures.at(-1), tool),      // celle que keep vient d'inscrire (D118)
        leave: (state) => {
          if (mapReturn.isOpen() || care.isOpen()) return;
          const [friend, rival] = state.acteurs;
          view.game.bench(friend, state.tour > 1);
          if (state.contact) Object.assign(actor, { temper: state.contact.agressivite, wary: state.contact.verrou });
          actor.forme = Math.ceil(100 * rival.forme / rival.formeMax);
          const result = !state.termine ? "left" : state.issue ? "recruited" : state.gagnant === 0 ? "won" : "lost";
          if (result === "won" && !actor.duel?.more) countWin(profile);
          const show = () => {
            close();
            onEnd(result);
          };
          if (result === "won" && actor.duel?.more) return show();                // la bestiole suivante du même duel : on ne revient pas à la carte
          if (result === "lost" && !actor.duel && !actor.quest && care.rescues()) {           // Solange le recueille (D116)
            care.rescue(friend.un, data.scenes[`sauvage/${view.game.place}-${view.game.hour}`], show);
            return;
          }
          const ground = view.contentDocument.getElementById("terrain").getBoundingClientRect();
          mapReturn.play([ground.x + ground.width * FIGHT_HAT[0], ground.y + ground.height * FIGHT_HAT[1]], show);
        },
        getItem: (key) => JSON.stringify(key.includes("REFUGE") ? { respect: profile.wild.respect, prises: {}, equipe: [] } : { [data.numbers[leader.code]]: view.game.progress(leader.id) }),
        setItem: (key, text) => keep(JSON.parse(text))
      };
      // Hors du labo : ni décor, ni mode, ni niveau à régler ; la bestiole est celle que le joueur a engagée.
      const start = "<script>const JEU=frameElement.game,localStorage=JEU;</" + "script><style>#modes,#choisirDecor,#reglageNiveau,#rejouer,#m>[data-pic]:last-child{display:none!important}#m{pointer-events:none}#edges{position:fixed;inset:-6%;width:112%;height:112%;object-fit:cover;z-index:-1;filter:blur(18px) brightness(.5);pointer-events:none}</style></head>";
      view.srcdoc = data.page.replace("</head>", () => start);
      view.addEventListener("load", () => {
        view.contentWindow?.focus();
        dressEdges(view.contentDocument);
      });
      panel.replaceChildren(view);
      panel.hidden = false;
    }
    // Un écran plus large que le décor (un téléphone couché) : le décor déborde, flou, jusqu'aux bords (D104).
    function dressEdges(page) {
      const scene = page?.getElementById("scene");
      if (!scene) return;
      const edges = page.createElement("img"), copy = () => { edges.src = scene.src; };
      edges.id = "edges";
      edges.alt = "";
      scene.addEventListener("load", copy);
      if (scene.src) copy();
      page.body.prepend(edges);
    }
    function close() {
      frame = null;
      panel.replaceChildren();
      panel.hidden = true;
      window.focus();
    }
    // La bestiole que le Minot oppose à celle-ci : { code, name }.
    const foeOf = (code) => (data ??= fightData()).foes[code];
    return { open, foeOf, able: () => teamOf(profile).some((un) => healthOf(profile, un)), isOpen: () => !!frame };
  }
