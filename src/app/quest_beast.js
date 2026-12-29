  // src/app/quest_beast.js
  // La bestiole d'une quête (D72) : elle sort là où se tient Quinquin quand son étape commence, reste tant que rien n'est réglé, et
  // propose les choix de la fiche. Combattre, adopter et capturer passent par la rencontre (src/wild/meeting.js), sans règle à part.
  // Une étape « settle » : { beast: { code, name }, x, y, lines: found, ways: [{ way, text, detail }], after, done } ; after et done, selon
  // l'issue : « won », « recruited » ou « talk ». profile.quests[<quête>] : { at, met, settled }.
  function createQuestBeast(context) {
    const { game, profile, wildlife, fight, meeting, speech, prologue, save } = context, hero = game.heros;
    const SIGHT = 8, AWAY = 1200;                  // elle attend qu'il soit à huit cases ; enfuie, elle revient au bout de vingt secondes
    const actors = new Map(), back = new Map();
    const outside = () => game.espace === game.espaceDe[LEVEL.map];
    const idle = () => !game.dialogue && !game.transition && !fight.isOpen() && !meeting.isOpen() && !speech.choosing() && !hero.mouv;

    function settle(id, outcome) {
      const { after } = questStep(profile, id);
      profile.quests[id].settled = outcome;
      actors.delete(id);
      save();
      prologue.talk(null, after[outcome]);
    }
    function choose(id) {
      const actor = actors.get(id), { beast, ways } = questStep(profile, id);
      game.trajet = null;
      const deeds = {
        talk: () => {
          wildlife.dismiss(actor);
          settle(id, "talk");
        }
      };
      speech.choose(beast.code, beast.name, "Comment règles-tu ça ?", [
        ...ways.map(({ way, text, detail }) => [text.replace(/\.$/, ""), detail, deeds[way] ?? (() => meeting.open(actor, false, way))]),
        ["Pas tout de suite", `${beast.name} reste là. Reviens quand tu veux.`, () => {}]
      ]);
    }
    function appear(id) {
      const one = profile.quests[id], step = questStep(profile, id), [x, y] = one.at;
      const path = wildlife.pathTo(x, y, false, 3), species = wildlife.data.species.findIndex((kind) => kind.code === step.beast.code);
      if (species < 0) return;
      if (!path.length) {                          // un ponton, la pleine eau : elle attend à l'endroit prévu, la flèche y mène
        one.at = [step.x, step.y];
        return;
      }
      const actor = wildlife.invite(species, path, false);
      actor.quest = () => choose(id);
      actors.set(id, actor);
      if (one.met) return;
      one.met = true;
      game.trajet = null;
      save();
      prologue.talk(null, step.found, () => choose(id));
    }
    // Partie d'elle-même : réglée si on l'a battue ou recrutée ; sinon elle reviendra.
    function lost(id) {
      const { outcome, leaving } = actors.get(id);
      actors.delete(id);
      if (["won", "recruited"].includes(outcome)) settle(id, outcome);
      else if (leaving) back.set(id, profile.clock + AWAY);
    }
    function step() {
      if (profile.clock % 20 || !idle()) return;
      for (const id of Object.keys(profile.quests)) {
        const now = questBeast(profile, id), one = profile.quests[id];
        if (!now) continue;
        if (actors.has(id)) {
          if (!wildlife.all().includes(actors.get(id))) return lost(id);
          continue;
        }
        one.at ??= outside() ? [hero.x, hero.y] : [now.x, now.y];
        if (outside() && profile.clock >= (back.get(id) ?? 0) && Math.hypot(hero.x - one.at[0], hero.y - one.at[1]) <= SIGHT) return appear(id);
      }
    }
    return { step };
  }
