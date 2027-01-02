  // src/app/quest_talk.js
  // Les quêtes dans la partie (D59) : l'habitant dit ce que sa quête lui fait dire et donne quand il a fini ; une plante
  // attendue entre au sac au lieu de son butin ; une bestiole surgit parfois de la récolte. Les règles sont dans src/core/quests.js.
  function createQuestTalk(context) {
    const { game, profile, wildlife, loot, actions, fight, speech, satchelView, prologue, lesson, care, challenge, pastime, say, save } = context, hero = game.heros;
    const STAY = 900;                              // une bestiole surgie de la récolte reste un quart de minute
    const beasts = createQuestBeast(context), hunt = createQuestHunt(context, give);
    let finish = null, teach = null, guests = [], chest = null;

    const lessonOf = (who) => lesson.after(who, () => give(openShop()), care.open, () => satchelView.toggle(true, "bestiaire", "refuge"));
    function listen() {
      const who = pnjEn(game, hero.x + DX[hero.dir], hero.y + DY[hero.dir])?.id;
      teach = null;
      if (prologue.listen(who)) return;
      const defy = challenge.after(who) ?? pastime.after(who);
      if (defy) {                                  // sa scène parle pour lui (D112, D120)
        game.dialogue = null;
        return void defy();
      }
      const talk = questTalk(profile, who, context.hour());
      finish = talk?.finish ?? null;
      teach = finish && finish !== openShop ? null : lessonOf(who);     // une quête passe avant sa leçon (D97)
      if (teach) finish = null;
      if (talk?.lines) game.dialogue.lignes = talk.lines;
      else if (talk?.hint) game.dialogue.lignes = [...game.dialogue.lignes, ...talk.hint];
      const greeting = TRAINER_CARD.marshGreeting(who, profile.wild.respect);      // d'abord ce qu'il pense de Quinquin (D125)
      if (greeting) game.dialogue.lignes = [`« ${greeting} »`, ...game.dialogue.lignes];
    }
    function receive() {
      if (!finish) {
        const then = teach;
        teach = null;
        return then?.();
      }
      const given = finish();
      finish = null;
      give(given);
      if (given.duel) offer(given.duel);
      else if (given.approach) hunt.open(given.approach);
      else if (given.proposed) propose(given.proposed);
    }
    // Une quête se prend ou se refuse (D69) ; refusée, l'habitant la proposera encore. Celle qu'on suit reste à l'écran, sauf demande.
    function propose(id) {
      const { title, objectives, steps } = QUESTS[id], current = trackedQuest(profile);
      profile.offered = [...profile.offered.filter((one) => one !== id), id];                 // refusée, elle reste dans ses quêtes, à prendre
      const accept = (follow) => () => {
        give(advance(profile, id, follow));
        if (questStep(profile, id)?.kind === "accept") offer(id);
      };
      speech.choose(speaker(id), title, `Nouvelle quête. ${objectives[steps[0].kind === "note" ? 1 : 0]}`, [
        ...current ? [["Accepter et suivre", `« ${QUESTS[current].title} » reste dans tes quêtes.`, accept(true)], ["Accepter pour plus tard", "Elle t’attend dans tes quêtes.", accept(false)]]
          : [["Accepter", "Elle s’ajoute à tes quêtes.", accept(true)]],
        ["Refuser", "Tu pourras revenir la prendre.", () => lessonOf(QUESTS[id].giver)?.()]      // sinon, une quête refusée cacherait sa leçon (D101)
      ]);
    }
    // Il le brandit, et l'avis de butin le nomme.
    function receiveOne(id) {
      actions.show(id);
      satchelView.note(id, 1);
    }
    function give(given) {
      if (given.shop) satchelView.toggle(true, "boutique");
      if (given.tool) receiveOne(given.tool);
      const x = hero.x + DX[hero.dir] * 0.4, y = hero.y + DY[hero.dir] * 0.4;
      for (const [id, count, kept] of given.items ?? []) {
        loot.drop([[id, kept]], x, y, true);
        loot.drop([[id, count - kept]], x, y);
      }
      if (given.started) say(`Nouvelle quête : ${given.started}`);
      if (given.finished) say(`Quête terminée : ${given.finished}`);
      save();
    }

    // Un duel (D64) : accepté, les bestioles de l'habitant se suivent ; l'équipe de Quinquin garde ses coups de l'une à l'autre.
    const speaker = (id) => game.pnjs.find((one) => one.id === QUESTS[id].giver).nom;
    function offer(id) {
      const { foe, team, friendly } = questDuel(id, profile), rivals = listed(team.map(({ name, level }) => `${name} niv. ${level}`));
      speech.choose(speaker(id), `${friendly === false ? "Duel" : "Duel amical"} · ${foe}`, `Ses bestioles : ${rivals}. Ton équipe est soignée avant de commencer.`, [
        ["Se battre", "Le duel commence tout de suite.", () => {
          if (questStep(profile, id)?.kind === "accept") advance(profile, id);
          healTeam(profile);
          save();
          duel(id, 0);
        }],
        ["Pas encore", "Il t’attend ici.", () => {}]
      ]);
    }
    function duel(id, round) {
      const { foe, place, team, won, lost } = questDuel(id, profile), { code, name, level } = team[round], more = round + 1 < team.length;
      fight.open({ kind: { code, name }, x: hero.x, y: hero.y, forme: 100, duel: { name: foe, level, place, round, more, total: team.length } }, (result) => {
        const given = result === "won" && !more ? questBeaten(profile, id) : null;      // gagné, même si la page se ferme pendant qu'il parle
        save();
        if (result === "won" && more) return duel(id, round + 1);
        prologue.talk(speaker(id), result === "won" ? won : lost, () => {
          if (!given) return;
          give(given);
          if (questStep(profile, id)) say(questObjective(profile, id));
        });
      });
    }

    // Les étapes qui passent toutes seules (arriver, tout récolter) : le jeu annonce la suivante.
    const NEAR = 4;
    function near(decors) {
      const space = espaceCourant(game);
      for (let y = hero.y - NEAR; y <= hero.y + NEAR; y++) for (let x = hero.x - NEAR; x <= hero.x + NEAR; x++) if (decors.includes(caseEn(space, x, y)?.decor)) return true;
      return false;
    }
    // La chasse au trésor (D67) : la bouteille, les indices un à un, puis le coffre qu'on déterre.
    function hauled(id) {
      profile.quests[id].hauled = true;
      receiveOne(questStep(profile, id).item);
      prologue.talk(null, questStep(profile, id).lines, () => {
        advanceAlone(profile, near);
        save();
      });
    }
    // On creuse depuis la berge, pas les pieds dans l'eau.
    function wading() {
      const { cases, l: width } = game.espaces[game.espace];
      return /eau/.test(cases[hero.y * width + hero.x].type);
    }
    function treasure() {
      if (game.espace !== game.espaceDe[LEVEL.map] || hero.mouv || actions.busy()) return;
      const close = ({ x, y }, far) => Math.max(Math.abs(hero.x - x), Math.abs(hero.y - y)) <= far;
      for (const [id, one] of Object.entries(profile.quests)) {
        const step = questStep(profile, id), clue = questClue(profile, id);
        if (clue && close(clue, clue.around ?? 3)) {
          game.trajet = null;
          one.clue = (one.clue ?? 0) + 1;
          save();
          return prologue.talk(null, clue.found);
        }
        if (step?.kind === "dig" && chest?.step !== step && close(step, 1) && !wading()) {
          game.trajet = null;
          chest = { step, x: step.x, y: step.y - (hero.x === step.x && hero.y === step.y ? 1 : 0) };      // jamais sous ses pieds
          hero.dir = chest.x < hero.x ? 2 : chest.x > hero.x ? 3 : chest.y < hero.y ? 1 : 0;
          return prologue.talk(null, step.lines, () => {
            give(advance(profile, id));
            save();
          });
        }
      }
    }
    // Le coffre déterré reste là jusqu'à ce qu'on s'éloigne.
    function sprites() {
      if (chest && (game.espace !== game.espaceDe[LEVEL.map] || Math.hypot(hero.x - chest.x, hero.y - chest.y) > 12)) chest = null;
      return chest ? [{ nom: chest.step.decor, x: chest.x + 0.5, y: chest.y + 0.8, ombre: true }] : [];
    }
    function follow() {
      if (game.dialogue || profile.clock % 20) return;
      treasure();
      if (game.dialogue) return;
      for (const id of advanceAlone(profile, near)) if (questStep(profile, id).kind !== "gather") say(questObjective(profile, id));
    }

    // Une prise au bout de la ligne : la quête la compte tout de suite, gardée ou non.
    function fished({ kind }) {
      for (const id of questFished(profile, kind.code)) {
        const tally = questTargets(profile, id);
        const had = tally.filter((one) => one.had).length;
        say(`${kind.name} : ${had} prise${had > 1 ? "s" : ""} sur ${tally.length}`);
      }
      save();
    }

    // Un décor vient d'être coupé : une quête peut en faire surgir une bestiole.
    function reap(rule, x, y) {
      const decor = Object.keys(HARVEST).find((name) => HARVEST[name] === rule), surprise = questSurprise(profile, decor);
      if (surprise && !guests.length && Math.random() < surprise.chance) startle(surprise.of, x, y);
    }
    function startle(codes, x, y) {
      const species = wildlife.data.species.findIndex((kind) => kind.code === codes[Math.floor(Math.random() * codes.length)]);
      const path = wildlife.pathTo(x, y, false, 2);
      if (species < 0 || !path.length) return;
      const actor = wildlife.invite(species, [[x, y], path[0]], false);
      actor.home = { x: path[0][0], y: path[0][1] };
      guests.push({ actor, left: STAY });
      say(`${actor.kind.name} surgit des légumes !`);
    }
    function step() {
      follow();
      beasts.step();
      if (!game.dialogue) hunt.step();
      guests = guests.filter((guest) => {
        if (!wildlife.all().includes(guest.actor)) return false;
        if (guest.actor.held || --guest.left > 0) return true;
        wildlife.dismiss(guest.actor);
        return false;
      });
    }
    return { listen, receive, reap, fished, hauled, sprites, step, overlay: hunt.overlay, hunting: hunt.isOpen };
  }
