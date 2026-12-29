  // src/app/quest_talk.js
  // Les quêtes dans la partie (D59) : l'habitant dit ce que sa quête lui fait dire et donne quand il a fini ; une plante
  // attendue entre au sac au lieu de son butin ; une bestiole surgit parfois de la récolte. Les règles sont dans src/core/quests.js.
  function createQuestTalk(context) {
    const { game, profile, wildlife, loot, actions, satchelView, prologue, say, save } = context, hero = game.heros;
    const STAY = 900;                              // une bestiole surgie de la récolte reste un quart de minute
    let finish = null, guests = [];

    function listen() {
      const who = pnjEn(game, hero.x + DX[hero.dir], hero.y + DY[hero.dir])?.id;
      if (prologue.listen(who)) return;
      const talk = questTalk(profile, who);
      finish = talk?.finish ?? null;
      if (talk?.lines) game.dialogue.lignes = talk.lines;
      else if (talk?.hint) game.dialogue.lignes = [...game.dialogue.lignes, ...talk.hint];
    }
    function receive() {
      if (!finish) return;
      const given = finish();
      finish = null;
      if (given.shop) satchelView.toggle(true, "boutique");
      if (given.tool) actions.show(given.tool, `Tu reçois : ${ITEMS[given.tool].name}`);
      if (given.items) loot.drop(given.items, hero.x + DX[hero.dir] * 0.4, hero.y + DY[hero.dir] * 0.4);
      if (given.started && !given.tool) say(`Nouvelle quête : ${given.started}`);
      if (given.finished && !given.tool) say(`Quête terminée : ${given.finished}`);
      save();
    }

    // Les étapes qui passent toutes seules (arriver, tout récolter) : le jeu annonce la suivante.
    const NEAR = 4;
    function near(decors) {
      const space = espaceCourant(game);
      for (let y = hero.y - NEAR; y <= hero.y + NEAR; y++) for (let x = hero.x - NEAR; x <= hero.x + NEAR; x++) if (decors.includes(caseEn(space, x, y)?.decor)) return true;
      return false;
    }
    function follow() {
      if (game.dialogue || profile.clock % 20) return;
      for (const id of advanceAlone(profile, near)) if (questStep(profile, id).kind !== "gather") say(questObjective(profile, id));
    }

    // Une prise au bout de la ligne : la quête la compte tout de suite, gardée ou non.
    function fished({ kind }) {
      for (const id of questFished(profile, kind.code)) {
        const tally = questTally(profile, id);
        const had = tally.filter((one) => one.had).length;
        say(`${kind.name} : ${had} prise${had > 1 ? "s" : ""} sur ${tally.length}`);
      }
      save();
    }

    // Ce que donne un décor coupé pour une quête ; null : son butin d'habitude.
    function reap(rule, x, y) {
      const decor = Object.keys(HARVEST).find((name) => HARVEST[name] === rule), surprise = questSurprise(profile, decor);
      if (surprise && !guests.length && Math.random() < surprise.chance) startle(surprise.of, x, y);
      return questHarvest(profile, decor);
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
      guests = guests.filter((guest) => {
        if (!wildlife.all().includes(guest.actor)) return false;
        if (guest.actor.held || --guest.left > 0) return true;
        wildlife.dismiss(guest.actor);
        return false;
      });
    }
    return { listen, receive, reap, fished, step };
  }
