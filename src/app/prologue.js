  // src/app/prologue.js
  // Le prologue (D62) : la quête principale « Le premier remède », jouée. Son déroulé et ses consignes viennent du zip de Rodolphe
  // (STORY, src/core/story.js) ; les répliques, de src/core/prologue_lines.json ; où l'on en est, de profile.story. Quatre moments :
  // la maison (sac, canne, départ), la bestiole (Adoption ou Capture), le duel du Minot au retour, la remise à la mère.
  var PROLOGUE_START = { carte: "quinquin-haut", x: 2, y: 5, dir: 3 }, PROLOGUE_BAG = { x: 5, y: 6 }, PROLOGUE_HOUR = 8;
  var PROLOGUE_HOME = { x: 74.5, y: 107.5 }, PROLOGUE_TOWN = { x0: 71, x1: 127, y0: 82, y1: 113 };      // la porte de la maison ; les rues, passé les portes de la ville
  // Où se joue chaque départ : la case de l'objet qui brille. À la pêche, tout le tour du ponton.
  var PROLOGUE_PLACES = [{ x: 50, y: 154, around: 14 }, { x: 152, y: 148, prop: "quest_argile" }, { x: 133, y: 173, prop: "quest_fleur" }, { x: 102, y: 29, prop: "quest_larme" }];

  // Une partie neuve commence au réveil. Les adresses des contrôles (?carte=, ?x=, ?sac=…) le sautent, sauf ?prologue=1.
  function opensPrologue(query) {
    if (query.get("prologue") === "1") return true;
    if (["carte", "x", "h", "t", "sac", "fige", "pause", "relief", "outils"].some((name) => query.has(name))) return false;
    try {
      return !localStorage.getItem(SATCHEL_KEY);
    } catch {
      return true;
    }
  }

  // context : { game, profile, companion, wildlife, actions, fight, sow, say, save, handle }.
  function createPrologue(context) {
    const { game, profile, companion, wildlife, actions, fight, sow, say, save, handle } = context, hero = game.heros, { story } = profile;
    const lines = QUEST_BOOK.prologue, POP = 34, GREET = GREET_FRAMES * GREET_STEP;
    const panel = el("choice"), stage = () => storyStage(profile), route = () => STORY.parcours[story.path], place = () => PROLOGUE_PLACES[story.path];
    const minot = game.pnjs.find((one) => one.id === "minot");
    for (const [name, file] of [["--dore", "b-or"], ["--sombre", "b-cr"]]) panel.style.setProperty(name, `url(${bagImage(`img/${file}.png`)})`);
    let after = null, scene = null, choosing = false, clock = 0, leaving = false;

    const indoors = (map) => game.espace === game.espaceDe[map];
    const outside = () => game.espace === game.espaceDe.marsh;
    const wide = (x, y) => Math.max(Math.abs(hero.x - x), Math.abs(hero.y - y));
    const inTown = () => outside() && hero.x > PROLOGUE_TOWN.x0 && hero.x < PROLOGUE_TOWN.x1 && hero.y > PROLOGUE_TOWN.y0 && hero.y < PROLOGUE_TOWN.y1;
    const capital = (text) => text[0].toUpperCase() + text.slice(1);

    // Une parole, puis la suite.
    function talk(name, said, then = null) {
      game.dialogue = { nom: name, lignes: said, i: 0 };
      after = then;
      handle({ t: "dialogue" });
    }
    // Un choix, dans l'habillage de la rencontre : options, [[titre, ce que ça fait, la suite], …].
    function choose(title, text, options) {
      choosing = true;
      panel.querySelector(".qui").textContent = title;
      panel.querySelector(".texte").textContent = text;
      panel.querySelector(".choix-rencontre").replaceChildren(...options.map(([name, effect, then]) => {
        const button = document.createElement("button"), detail = document.createElement("small");
        button.type = "button";
        detail.textContent = effect;
        button.append(name, detail);
        button.addEventListener("click", () => {
          choosing = false;
          panel.hidden = true;
          document.activeElement?.blur();
          then();
        });
        return button;
      }));
      panel.hidden = false;
      setTimeout(() => choosing && panel.querySelector("button").focus({ preventScroll: true }), 350);      // l'appui qui ferme la parole ne choisit pas
    }
    addEventListener("keydown", (event) => {
      if (!choosing) return;
      const buttons = [...panel.querySelectorAll("button")], at = buttons.indexOf(document.activeElement);
      if (/^Arrow/.test(event.code)) buttons[(at + 1) % buttons.length].focus({ preventScroll: true });
      else if (["Enter", "Space"].includes(event.code) && at >= 0 && !event.repeat) buttons[at].click();
      else return;
      event.preventDefault();
      event.stopImmediatePropagation();
    }, true);
    function burst(x, y, count = 8) {
      for (let i = 0; i < count; i++) sow({ nom: "fx_star", x, y, vx: Math.cos(i * 6.283 / count) * 0.05, vy: Math.sin(i * 6.283 / count) * 0.04, duree: 28, ech0: 1, ech1: 0.25, a: 1.6, tri: 1e5 });
    }

    // La maison : ce que dit chacun. Vrai si le prologue a pris la parole.
    function listen(who) {
      if (stage() === 4 || !who) return false;
      const speak = (said, then = null) => {
        game.dialogue.lignes = said;
        after = then;
        return true;
      };
      if (who === "petite-soeur") return speak(lines.sick);
      const index = lines.routes.findIndex((one) => one.who === who);
      if (stage() === 0) {
        if (index < 0) return false;
        if (!story.bag) return speak(lines.noBag);
        if (who === "papa" && !profile.tools.rod) return speak(lines.lesson, giveRod);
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
      actions.show("rod", "Tu reçois : la canne et la Bouillette");
      save();
    }
    function offer(index) {
      const { titre, lieu, direction, bestiole, consigne } = STORY.parcours[index];
      choose(`${titre} · ${lieu}`, consigne, [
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
      choose(bestiole, "Comment l’emmènes-tu ?", [[adoption.titre, adoption.effet, () => take("adoption")], [capture.titre, capture.effet, () => take("capture")]]);
    }
    function take(way) {
      const adopted = way === "adoption";
      talk(null, [route()[way]], () => {
        story.way = way;
        profile.companion = { level: profile.companion.level, xp: 0, code: STARTER_CODES[story.path], trust: adopted ? 60 : 40 };
        profile.wild.respect = adopted ? 60 : 35;             // un palier de mieux, ou de moins (tierBonus, src/wild/settings.js)
        if (!profile.wild.seen.includes(profile.companion.code)) profile.wild.seen.push(profile.companion.code);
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
      const space = espaceCourant(game), taken = (x, y) => !!pnjEn(game, x, y) && pnjEn(game, x, y) !== minot;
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
      Object.assign(minot, { espace: game.espace, x: from.x, y: from.y, etage: from.level, etagePrec: from.level, dir: OPPOSE[from.dir], mouv: null, regard: Infinity });
      Object.assign(minot.routine, { talking: false, wait: 0, route: Array(from.far - 1).fill(OPPOSE[from.dir]) });
      hero.dir = from.dir;
      scene = { kind: "minot", from, age: 0 };
    }
    function duel() {
      const foe = fight.foeOf(starterOf(profile)), said = lines.minot;
      talk(minot.nom, [...said.stop, said[story.way].replace("{foe}", foe.name)], () => {
        setHealth(profile, starterOf(profile), 100);
        setAilments(profile, starterOf(profile), []);
        fight.open({ kind: foe, x: minot.x, y: minot.y, forme: 100, duel: { first: story.way === "adoption" ? 0 : 1 } }, (result) => {
          story.outcome = result === "won" ? "victoire" : "defaite";
          save();
          talk(minot.nom, [said[story.outcome]], () => talk(null, [route()[story.outcome]], () => {
            minot.routine.route = Array(Math.max(1, scene.from.far - 1)).fill(scene.from.dir);
            minot.routine.wait = 0;
            scene = null;
            leaving = true;
          }));
        });
      });
    }
    // Il s'éloigne, puis rentre chez lui.
    function leave() {
      if (minot.mouv || minot.routine.route.length && minot.espace === game.espace) return;
      if (minot.espace === game.espace) burst(minot.x + 0.5, minot.y + 0.4, 5);
      Object.assign(minot, { espace: null, regard: 0 });
      Object.assign(minot.routine, { post: null, entry: null, route: [] });
      leaving = false;
    }

    function deliver() {
      talk("Maman", lines.mother, () => talk(null, [STORY.conclusion, lines.healed.replace("{name}", route().bestiole)], () => {
        story.given = true;
        setHealth(profile, starterOf(profile), 100);
        setAilments(profile, starterOf(profile), []);
        burst(hero.x + 0.5, hero.y);
        say(lines.open);
        save();
      }));
    }

    // Ce qui part tout seul là où se tient Quinquin ; null : rien.
    function next() {
      const step = stage();
      if (step === 0 && !story.bag && indoors("quinquin-haut") && Math.abs(hero.x - PROLOGUE_BAG.x) + Math.abs(hero.y - PROLOGUE_BAG.y) <= 1) return () => {
        story.bag = true;
        burst(PROLOGUE_BAG.x + 0.5, PROLOGUE_BAG.y + 0.5);
        say(lines.bag);
        save();
      };
      if (step <= 1 && outside() && !profile.tools.rod && story.bag) return () => talk("Papa", lines.lesson, giveRod);
      if (step === 1 && outside() && place().prop && wide(place().x, place().y) <= 2) return () => meet(place().x, place().y);
      if (step === 2 && inTown() && minot) {
        const from = approach();
        return from.far >= 2 ? () => challenge(from) : null;
      }
      if (step === 3 && indoors("quinquin-bas")) return deliver;
      return null;
    }
    const quiet = () => !scene && !choosing && !after && !game.dialogue && !game.transition && !actions.busy();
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
      if (game.dialogue || choosing) return;
      if (scene.kind === "meet" && scene.age === Math.round(POP + GREET)) talk(null, [route().rencontre], decide);
      else if (scene.kind === "minot" && !scene.met && !minot.mouv && !minot.routine.route.length) {
        scene.met = true;
        minot.dir = OPPOSE[hero.dir];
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
      if (!story.bag && indoors("quinquin-haut")) put("quest_sac", PROLOGUE_BAG.x + 0.5, PROLOGUE_BAG.y + 0.8);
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
      step, sprites, listen, still, talk, choose,
      halted: () => choosing || !!scene && !game.dialogue,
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
      calls: (who) => stage() === 0 && story.bag && lines.routes.some((one) => one.who === who) || stage() === 3 && who === "maman",
      goal: () => {
        if (stage() === 1) return { x: place().x + 0.5, y: place().y + 0.5 };
        return stage() < 4 && profile.tools.rod ? PROLOGUE_HOME : null;
      }
    };
  }
