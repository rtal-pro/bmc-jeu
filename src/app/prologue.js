  // src/app/prologue.js
  // Le prologue (D62) : la quête principale « Le premier remède », jouée. Son déroulé et ses consignes viennent du zip de Rodolphe
  // (STORY, src/core/story.js) ; les répliques, de levels/<zone>/prologue.json ; où l'on en est, de profile.story. Quatre moments :
  // la maison (sac, canne, départ), la bestiole (Adoption ou Capture), le duel du Minot au retour, la remise à la mère.
  // Les lieux et les rôles viennent de levels/<zone>/story.json (D75) : cast, qui joue la mère, le père, la malade et le rival ; start,
  // le réveil ; bag, le sac ; home, la salle où l'on remet le remède ; door, la porte de la maison ; town, les rues, passé les portes de
  // la ville ; places, la case de l'objet qui brille à chaque départ (à la pêche, tout le tour du ponton). Une zone sans histoire
  // (en attente, D74) commence comme après le prologue.
  var { cast: PROLOGUE_CAST, start: PROLOGUE_START, bag: PROLOGUE_BAG, home: PROLOGUE_HOME, door: PROLOGUE_DOOR,
    town: PROLOGUE_TOWN, places: PROLOGUE_PLACES } = LEVEL.story ?? { cast: {}, places: [] };

  // Une partie neuve commence au réveil. Les adresses des contrôles (?carte=, ?x=, ?sac=…) le sautent, sauf ?prologue=1.
  function opensPrologue(query) {
    if (!LEVEL.story) return false;
    if (query.get("prologue") === "1") return true;
    if (["carte", "x", "h", "t", "sac", "fige", "pause", "relief", "outils"].some((name) => query.has(name))) return false;
    try {
      return !localStorage.getItem(SATCHEL_KEY);
    } catch {
      return true;
    }
  }

  // context : { game, profile, companion, wildlife, actions, fight, speech, took, sow, say, save, handle }.
  function createPrologue(context) {
    const { game, profile, companion, wildlife, actions, fight, speech, took, sow, say, save, handle } = context, hero = game.heros, { story } = profile;
    const lines = QUEST_BOOK.prologue, POP = 34, GREET = GREET_FRAMES * GREET_STEP;
    const stage = () => storyStage(profile), route = () => STORY.parcours[story.path], place = () => PROLOGUE_PLACES[story.path];
    const rival = game.pnjs.find((one) => one.id === PROLOGUE_CAST.rival), named = (id) => game.pnjs.find((one) => one.id === id).nom;
    let after = null, scene = null, clock = 0, leaving = false;

    const indoors = (map) => game.espace === game.espaceDe[map];
    const outside = () => game.espace === game.espaceDe[LEVEL.map];
    const wide = (x, y) => Math.max(Math.abs(hero.x - x), Math.abs(hero.y - y));
    const inTown = () => outside() && hero.x > PROLOGUE_TOWN.x0 && hero.x < PROLOGUE_TOWN.x1 && hero.y > PROLOGUE_TOWN.y0 && hero.y < PROLOGUE_TOWN.y1;
    const capital = (text) => text[0].toUpperCase() + text.slice(1);

    // Une parole, puis la suite.
    function talk(name, said, then = null) {
      game.dialogue = { nom: name, lignes: said, i: 0 };
      after = then;
      handle({ t: "dialogue" });
    }
    function burst(x, y, count = 8) {
      for (let i = 0; i < count; i++) sow({ nom: "fx_star", x, y, vx: Math.cos(i * 6.283 / count) * 0.05, vy: Math.sin(i * 6.283 / count) * 0.04, duree: 28, ech0: 1, ech1: 0.25, a: 1.6, tri: 1e5 });
    }

    // La maison : ce que dit chacun. Vrai si le prologue a pris la parole.
    function listen(who) {
      if (!who) return false;
      const speak = (said, then = null) => {
        game.dialogue.lignes = said;
        after = then;
        return true;
      };
      if (stage() === 4 && who === recipeGuide(profile)) return speak(lines.recipe[who], () => {      // la suite (D83)
        story.recipe++;
        save();
      });
      if (stage() === 4) return !!lines.after[who] && explains(profile, who) && speak(lines.after[who], () => {             // ce que la famille en dit (D98)
        story.told.push(who);
        save();
      });
      if (who === PROLOGUE_CAST.sick) return speak(lines.sick);
      const index = lines.routes.findIndex((one) => one.who === who);
      if (stage() === 0) {
        if (index < 0) return false;
        if (!story.bag) return speak(lines.noBag);
        if (who === PROLOGUE_CAST.father && !profile.tools.rod) return speak(lines.lesson, giveRod);
        return speak(lines.routes[index].ask, () => offer(index));
      }
      if (stage() === 1) {
        if (index >= 0) return speak([route().consigne]);
        game.dialogue.lignes = [...game.dialogue.lignes, lines.routes[story.path].hint];
      }
      return false;
    }
    function giveRod() {
      profile.tools.rod = true;
      addItem(profile, "bouillette");
      profile.bait = "bouillette";
      actions.show("rod");
      took("rod", 1);
      took("bouillette", 1);
      save();
    }
    function offer(index) {
      const { titre, lieu, direction, bestiole, consigne } = STORY.parcours[index], who = game.pnjs.find((one) => one.id === lines.routes[index].who).nom;
      speech.choose(who, `${titre} · ${lieu}`, consigne, [
        ["Partir", `${direction}. Tu y rencontreras ${bestiole}.`, () => {
          story.path = index;
          say(`Quête principale : ${titre}`);
          save();
        }],
        ["Pas encore", "Écouter d’abord le reste de la famille.", () => {}]
      ]);
    }

    // La bestiole du départ sort en (x, y) et montre ce qu'elle sait faire.
    function meet(x, y) {
      const dx = hero.x - x, dy = hero.y - y;
      hero.dir = [0, 1, 2, 3].find((dir) => DX[dir] === -Math.sign(dx) && DY[dir] === (dx ? 0 : -Math.sign(dy))) ?? hero.dir;
      scene = { kind: "meet", x, y, age: 0, figure: STARTER_FIGURES[STARTER_CODES[story.path]] };
      burst(x + 0.5, y + 0.3);
    }
    function decide() {
      const { adoption, capture } = STORY.approches, { bestiole } = route();
      speech.choose(STARTER_CODES[story.path], bestiole, "Comment l’emmènes-tu ?", [[adoption.titre, adoption.effet, () => take("adoption")], [capture.titre, capture.effet, () => take("capture")]]);
    }
    function take(way) {
      const adopted = way === "adoption";
      talk(null, [route()[way]], () => {
        story.way = way;
        welcomeStarter(profile, STARTER_CODES[story.path], adopted ? 60 : 40);
        profile.wild.respect = adopted ? 60 : 35;             // un palier de mieux, ou de moins (tierBonus, src/wild/settings.js)
        if (!profile.wild.seen.includes(STARTER_CODES[story.path])) profile.wild.seen.push(STARTER_CODES[story.path]);
        burst(scene.x + 0.5, scene.y + 0.3);
        scene = null;
        companion.place();
        companion.greet();
        say(`${route().bestiole} te suit.`);
        save();
      });
    }

    // Le Minot arrive au-devant de Quinquin : la plus longue ligne droite libre, celle où Quinquin regarde d'abord.
    function approach() {
      const space = espaceCourant(game), taken = (x, y) => !!pnjEn(game, x, y) && pnjEn(game, x, y) !== rival;
      const reach = (dir) => {
        let [x, y, level] = [hero.x, hero.y, hero.etage], far = 0;
        for (; far < 5; far++) {
          const step = pasPossible(space, level, x, y, dir, taken);
          if (step.cases !== 1 || objetsEn(space, "porte", step.x, step.y)[0]) break;
          [x, y, level] = [step.x, step.y, step.etage];
        }
        return { dir, far, x, y, level };
      };
      return [hero.dir, ...[0, 1, 2, 3].filter((dir) => dir !== hero.dir)].map(reach).reduce((best, one) => one.far > best.far + (best.dir === hero.dir ? 1 : 0) ? one : best);
    }
    function challenge(from) {
      Object.assign(rival, { espace: game.espace, x: from.x, y: from.y, etage: from.level, etagePrec: from.level, dir: OPPOSE[from.dir], mouv: null, regard: Infinity });
      Object.assign(rival.routine, { talking: false, wait: 0, route: Array(from.far - 1).fill(OPPOSE[from.dir]) });
      hero.dir = from.dir;
      scene = { kind: "rival", from, age: 0 };
    }
    function duel() {
      const foe = fight.foeOf(starterOf(profile).code), said = lines.rival;
      talk(rival.nom, [...said.stop, said[story.way].replace("{foe}", foe.name)], () => {
        setHealth(profile, profile.starter, 100);
        setAilments(profile, profile.starter, []);
        fight.open({ kind: foe, x: rival.x, y: rival.y, forme: 100, duel: { first: story.way === "adoption" ? 0 : 1 } }, (result) => {
          story.outcome = result === "won" ? "victoire" : "defaite";
          save();
          talk(rival.nom, [said[story.outcome]], () => talk(null, [route()[story.outcome]], () => {
            rival.routine.route = Array(Math.max(1, scene.from.far - 1)).fill(scene.from.dir);
            rival.routine.wait = 0;
            scene = null;
            leaving = true;
          }));
        });
      });
    }
    // Il s'éloigne, puis rentre chez lui.
    function leave() {
      if (rival.mouv || rival.routine.route.length && rival.espace === game.espace) return;
      if (rival.espace === game.espace) burst(rival.x + 0.5, rival.y + 0.4, 5);
      Object.assign(rival, { espace: null, regard: 0 });
      Object.assign(rival.routine, { post: null, entry: null, route: [] });
      leaving = false;
    }

    function deliver() {
      talk(named(PROLOGUE_CAST.mother), lines.mother, () => talk(null, [STORY.conclusion, lines.healed.replace("{name}", route().bestiole)], () => {
        story.given = true;
        setHealth(profile, profile.starter, 100);
        setAilments(profile, profile.starter, []);
        burst(hero.x + 0.5, hero.y);
        say(lines.open);
        save();
      }));
    }

    // Ce qui part tout seul là où se tient Quinquin ; null : rien.
    function next() {
      const step = stage();
      if (step === 0 && !story.bag && indoors(PROLOGUE_START.carte) && Math.abs(hero.x - PROLOGUE_BAG.x) + Math.abs(hero.y - PROLOGUE_BAG.y) <= 1) return () => {
        story.bag = true;
        burst(PROLOGUE_BAG.x + 0.5, PROLOGUE_BAG.y + 0.5);
        say(lines.bag);
        save();
      };
      if (step <= 1 && outside() && !profile.tools.rod && story.bag) return () => talk(named(PROLOGUE_CAST.father), lines.lesson, giveRod);
      if (step === 1 && outside() && place().prop && wide(place().x, place().y) <= 2) return () => meet(place().x, place().y);
      if (step === 2 && inTown() && rival) {
        const from = approach();
        return from.far >= 2 ? () => challenge(from) : null;
      }
      if (step === 3 && indoors(PROLOGUE_HOME)) return deliver;
      return null;
    }
    const quiet = () => !scene && !speech.choosing() && !after && !game.dialogue && !game.transition && !actions.busy();
    // Quelque chose va partir : Quinquin finit son pas et s'arrête.
    const still = () => stage() < 4 && quiet() && !!next();

    function step() {
      clock++;
      if (leaving) leave();
      if (stage() === 4 && !after) return;
      if (after && !game.dialogue) {
        const then = after;
        after = null;
        then();
        return;
      }
      if (scene) play();
      else if (quiet()) {
        const then = next();
        if (!then) return;
        game.trajet = null;
        if (!hero.mouv) then();
      }
    }
    function play() {
      scene.age++;
      if (game.dialogue || speech.choosing()) return;
      if (scene.kind === "meet" && scene.age === Math.round(POP + GREET)) talk(null, [route().rencontre], decide);
      else if (scene.kind === "rival" && !scene.met && !rival.mouv && !rival.routine.route.length) {
        scene.met = true;
        rival.dir = OPPOSE[hero.dir];
        duel();
      }
    }

    function sprites(time) {
      const made = [], bob = Math.sin(time * 3) * 0.04;
      const shine = (x, y) => clock % 26 === 0 && sow({ nom: "fx_star", x: x + (Math.random() - 0.5) * 0.7, y: y - Math.random() * 0.6, duree: 30, ech0: 0.3, ech1: 0.9, a: 1.5, tri: 1e5 });
      const put = (nom, x, y) => {
        made.push({ nom, x, y, haut: 0.06 + bob, ombre: true });
        shine(x, y);
      };
      if (!story.bag && indoors(PROLOGUE_START.carte)) put("quest_sac", PROLOGUE_BAG.x + 0.5, PROLOGUE_BAG.y + 0.8);
      if (stage() !== 1 || !outside()) return made;
      if (place().prop && !(scene?.kind === "meet")) put(place().prop, place().x + 0.5, place().y + 0.7);
      if (scene?.kind !== "meet") return made;
      // Elle bondit ; Cerf-volant descend de son arbre. Puis sa scène à elle, et elle attend.
      const { age, figure } = scene, share = Math.min(1, age / POP), greeting = age >= POP && age < POP + GREET;
      const nom = greeting ? `${figure}_greet${Math.floor((age - POP) / GREET_STEP)}` : figureFrame(figure, { dir: 0, mouv: null, pas: 0 }, time);
      const haut = figure === "cerf_volant" ? (1 - share) * 3.5 : Math.sin(Math.PI * share) * 0.8;
      made.push({ nom, x: scene.x + 0.5, y: scene.y + 0.86, haut, a: Math.min(1, share * 3), ombre: true, reflet: true });
      return made;
    }

    return {
      step, sprites, listen, still, talk,
      halted: () => speech.choosing() || !!scene && !game.dialogue,
      start: () => talk(null, lines.wake),
      // La première prise au ponton : la Marmotte d'eau s'en empare. Faux : ce n'est pas l'heure.
      caught: (actor) => {
        if (stage() !== 1) return false;
        const { x, y } = actor;
        wildlife.dismiss(actor);
        meet(x, y);
        return true;
      },
      mayFish: () => {
        if (stage() === 4 || stage() === 1 && place().around && wide(place().x, place().y) <= place().around) return true;
        say(profile.tools.rod ? lines.noFish : "Il te faut une canne.");
        return false;
      },
      calls: (who) => stage() === 0 && story.bag && lines.routes.some((one) => one.who === who) || stage() === 3 && who === PROLOGUE_CAST.mother || !!who && who === recipeGuide(profile) || explains(profile, who),
      goal: () => {
        if (stage() === 1) return { x: place().x + 0.5, y: place().y + 0.5 };
        if (stage() === 4) return recipeGuide(profile) && { who: recipeGuide(profile) };
        return profile.tools.rod ? PROLOGUE_DOOR : null;
      }
    };
  }
