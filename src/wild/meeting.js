  // src/wild/meeting.js
  // La rencontre (D42) : le joueur a engagé une bestiole, elle s'arrête, et il choisit. Les choix, leurs mots et leur habillage
  // sont ceux de son pack de pêche (sources/peche/hud.js) ; adopter et capturer suivent les règles de la V18 : l'épuisette
  // ne tient qu'à 50 % de Forme ou moins, et l'essayer ferme l'adoption. Combattre ouvre son écran (D45). Équipe pleine, la nouvelle
  // attend une réponse (D77) : au refuge, ou à la place d'une autre. context : { game, profile, wildlife, actions, fight, mapReturn, welcoming, sow }.
  function createMeeting(context) {
    const { game, profile, wildlife, actions, fight, mapReturn, welcoming, sow } = context, hero = game.heros;
    const panel = el("meeting"), card = createMeetingCard(panel, profile), text = panel.querySelector(".texte"), buttons = panel.querySelector(".choix-rencontre");
    const FOODS = LEVEL_DATA.common.things.filter((thing) => thing.categorie === "nourriture" && thing.types);
    let met = null, feeding = false, drawn = "", arrival = null, picking = false;      // arrival : celle qui vient d'arriver, équipe pleine
    const wild = profile.wild, honor = TRAINER_CARD.createHonorGuide(panel, wild);

    // La bestiole d'une quête mène à ses choix (actor.quest, src/app/quest_beast.js) ; ils reviennent ici avec un geste tout choisi, deed (D72).
    function open(actor, surprised = false, deed = null) {
      if (actor.quest && !deed) return actor.quest();
      const at = wildlife.spot(actor), dx = at.x - hero.x - 0.5, dy = at.y - hero.y - 0.86;
      hero.dir = Math.abs(dx) > Math.abs(dy) ? dx > 0 ? 3 : 2 : dy > 0 ? 0 : 1;
      actor.held = true;
      if (actor.temper === void 0) {
        const id = Number(actor.kind.code.slice(4)), centre = TEMPER[actor.kind.role] ?? 48;
        actor.temper = Math.max(0, Math.min(100, centre + id % 7 - 3 + Math.floor(Math.random() * 51) - 25 - tierBonus(wild.respect)));
      }
      actor.forme ??= 100;
      if (surprised) actor.temper = Math.max(0, actor.temper - WILD.surprise);
      met = actor;
      feeding = honor.guide.open = false;
      panel.scrollTop = 0;
      game.trajet = null;
      const known = profile.creatures.filter((one) => one.code === actor.kind.code).length;
      say(actor.fished ? `${actor.kind.name} est au bout de ta ligne ! Que fais-tu ?`
        : surprised ? "Surprise ! Elle ne t’a pas entendu venir." : known ? `Tu en as déjà ${known}.` : "Elle t’a vu. Que fais-tu ?");
      if (deed) DEEDS[deed]();
    }
    function close() {
      if (met?.quest) met.held = false;
      else if (met) wildlife.dismiss(met);
      met = arrival = null;
      picking = false;
      panel.hidden = true;
      drawn = "";
    }
    // Le joueur la quitte : le retour à la carte (D84). Après un combat, il vient d'être joué : close() seul.
    const leave = () => mapReturn.play(null, close);
    function say(line) {
      text.textContent = line;
      refresh();
    }
    const hearts = (count) => {
      const at = wildlife.spot(met);
      for (let i = 0; i < count; i++) sow({ nom: "stash_heart", x: at.x + (Math.random() - 0.5) * 0.8, y: at.y - 0.6, vy: -0.012 - Math.random() * 0.01, retard: i * 7, duree: 60, a: 1.4, ech0: 0.7, ech1: 1, tri: 1e5 });
    };
    const mood = (temper) => temper > 80 ? "Elle est furieuse." : temper > 60 ? "Elle est nerveuse." : temper > 40 ? "Elle reste sur ses gardes." : temper > 20 ? "Elle est plutôt calme." : "Elle est toute douce.";
    const likes = (thing, kind) => thing.types.includes("Tous") || thing.types.includes(kind.type);

    const DEEDS = {
      look: () => actions.perform("look", [20, 20, 20, 20], {}, () => say(`${met.kind.name} observe Quinquin. ${mood(met.temper)}`)),
      pet: () => actions.perform("pet", [14, 14, 14, 14, 14], { 2: () => hearts(1) }, () => say("La bestiole se détend.")),
      net: () => {
        if (!profile.tools.net) say("Il te faut une épuisette. Va voir ton père.");
        else if (met.forme > WILD.net.most) say("Elle est en pleine forme : l’épuisette ne tient qu’à 50 % de Forme ou moins. Fatigue-la d’abord.");
        else throwNet();
      },
      fight: () => {
        if (fight.able()) fight.open(met, settle);
        else say("Toute ton équipe est K.-O. Laisse-la se reposer un moment.");
      },
      feed: () => {
        if (met.wary) {
          say("Après un coup de filet, elle ne veut plus rien de toi.");
          return;
        }
        feeding = true;
        say(FOODS.some((thing) => itemCount(profile, thing.id)) ? "Que veux-tu lui offrir ?" : "Tu n’as rien à lui donner. Casse des tonneaux pour trouver à manger !");
      },
      back: () => {
        feeding = false;
        say("Que fais-tu ?");
      },
      quit: leave,
      refuge: () => settleIn(`${met.kind.name} part au refuge.`),
      take: () => {
        picking = true;
        say("Qui part au refuge à sa place ?");
      },
      keep: () => {
        picking = false;
        say("Ton équipe est au complet. Que fais-tu d’elle ?");
      }
    };
    // Elle est à lui : dans l'équipe s'il reste une place ; sinon elle est déjà au refuge, et il choisit (D77).
    // change : ce que son recrutement vient de faire à l'honneur (D124) ; un doublon n'y change rien.
    function join(one, how, change = 0) {
      met.outcome = "recruited";
      met.gone = true;
      if (!profile.team.includes(one.id)) arrival = one;
      say(`${met.kind.name} est ${how} ! ${arrival ? "Ton équipe est au complet. Que fais-tu d’elle ?" : "Elle rejoint ton équipe."}${change ? ` Honneur ${change > 0 ? "+" : ""}${change}.` : ""}`);
    }
    // Recrutée sur la carte : sa scène passe par-dessus (D118) ; au combat, elle est déjà passée.
    function greet(caught) {
      const before = wild.respect, one = recruit(profile, met.kind.code, met.level, caught);
      join(one, caught ? "capturée" : "adoptée", wild.respect - before);
      welcoming.open(one);
    }
    function settleIn(line) {
      arrival = null;
      picking = false;
      say(line);
    }
    const nameOf = (one) => `${BAG_SCREEN.names[one.code]} niv. ${one.level}`;
    function replace(id) {
      const leaving = recordOf(profile, id);
      swapIn(profile, arrival.id, id);
      settleIn(`${met.kind.name} rejoint ton équipe. ${nameOf(leaving)} part au refuge.`);
    }
    // Après le combat : quitté en route, on se retrouve face à elle ; sinon elle s'en va, avec Quinquin ou sans lui.
    function settle(result) {
      if (result === "left") {
        say(met.forme > WILD.net.most ? "Vous reprenez votre souffle. Que fais-tu ?" : "Elle est fatiguée : l’épuisette peut la prendre.");
        return;
      }
      met.outcome = result;
      if (result === "lost") wildlife.flee(met);
      else wildlife.adopted(met);
      const one = profile.creatures.at(-1);
      if (result === "recruited" && !profile.team.includes(one.id)) return join(one, "à toi");
      close();
    }
    // Un coup d'épuisette : le geste et les durées de son pack (0,32 s par image). Le panier tient, ou elle se dégage.
    function throwNet() {
      const actor = met, { name } = actor.kind, held = Math.random() * 100 < netChance(actor.kind, actor.level, leaderOf(profile).level);
      actor.wary = true;
      actions.perform("net", [19, 19, 19, 24], { 2: () => {
        const at = wildlife.spot(actor);
        for (let i = 0; i < 6; i++) sow({ nom: "fx_star", x: at.x, y: at.y - 0.4, vx: Math.cos(i * 1.05) * 0.05, vy: Math.sin(i * 1.05) * 0.04, duree: 24, ech0: 1, ech1: 0.25, a: 1.6, tri: 1e5 });
        actor.netted = held;
      } }, () => {
        if (held) {
          wildlife.adopted(actor);
          greet(true);
          return;
        }
        actor.temper = Math.min(100, actor.temper + WILD.net.anger);
        if (Math.random() < WILD.net.flee) {
          wildlife.flee(actor);
          actor.gone = true;
          say(`Raté ! ${name} se dégage et s’enfuit.`);
        } else say(`Raté ! ${name} se dégage. ${mood(actor.temper)}`);
      });
    }
    // Offrir : l'aliment est perdu, qu'il lui plaise ou non, comme en combat (D108) ; s'il lui plaît, elle est adoptée selon le respect du joueur et son humeur.
    function offer(thing) {
      const liked = likes(thing, met.kind);
      feeding = false;
      actions.perform("feed", [19, 19, 19, 19], {}, () => {
        removeItem(profile, thing.id, 1);
        if (!liked) {
          say(`${met.kind.name} renifle, et tourne la tête. Elle n’aime pas ça : ton plat est perdu.`);
          return;
        }
        met.temper = Math.max(0, met.temper - 15);
        const chance = thing.types.includes("Tous") ? 100 : 50 + tierBonus(wild.respect) - tierBonus(met.temper);
        hearts(3);
        if (Math.random() * 100 >= chance) {
          say(`${met.kind.name} se régale, mais n’est pas encore prête à te suivre.`);
          return;
        }
        hearts(8);
        wildlife.adopted(met);
        greet(false);
      });
    }

    function refresh() {
      if (!met) return;
      panel.hidden = false;
      const busy = actions.busy();
      card(met);
      honor.update();
      const made = picking ? [...teamOf(profile).map((id) => [`out:${id}`, nameOf(recordOf(profile, id))]), ["keep", "Retour"]]
        : arrival ? [["take", "La prendre dans l’équipe"], ["refuge", "L’envoyer au refuge"]]
        : met.gone ? [["quit", "Continuer"]]
        : feeding ? [...FOODS.filter((thing) => itemCount(profile, thing.id)).map((thing) => [thing.id, `${thing.nom} × ${itemCount(profile, thing.id)}`]), ["back", "Retour"]]
        : [["look", "Observer"], ["pet", "Caresser"], ["feed", "Nourrir", met.wary], ["net", "Épuisette", met.forme > WILD.net.most || !profile.tools.net], ["fight", "Combattre"], ["quit", "Quitter"]];
      const token = JSON.stringify([made, busy]);
      if (token === drawn) return;
      drawn = token;
      buttons.replaceChildren(...made.map(([id, name, locked]) => {
        const button = document.createElement("button");
        button.type = "button";
        button.dataset.id = id;
        button.disabled = busy;
        button.classList.toggle("ferme", !!locked);          // fermé : il dit pourquoi quand on le touche
        button.textContent = locked ? `${name} 🔒` : name;
        return button;
      }));
    }
    buttons.addEventListener("click", (event) => {
      const id = event.target.closest("button")?.dataset.id;
      if (!id || !met || actions.busy()) return;
      if (DEEDS[id]) DEEDS[id]();
      else if (id.startsWith("out:")) replace(Number(id.slice(4)));
      else offer(FOODS.find((thing) => thing.id === id));
      refresh();
    });
    addEventListener("keydown", (event) => {
      if (event.code === "Escape" && met && !fight.isOpen() && !actions.busy()) {
        if (honor.guide.open) honor.guide.open = false;
        else leave();
      }
    });
    return { open, close, refresh, isOpen: () => !!met, state: () => met && { name: met.kind.name, temper: met.temper, text: text.textContent, feeding } };
  }
