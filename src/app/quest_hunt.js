  // src/app/quest_hunt.js
  // Chercher puis approcher une bestiole de quête (D126) : des lueurs à trouver sur la carte, dans n'importe quel ordre, puis sa scène d'approche.
  // La scène et le dessin des lueurs sont livrés tout faits (outils/lesson.py) ; l'étape les nomme (scene). Deux genres d'étapes :
  //   lights     { scene, lights: [{ x, y, text }] } ; profile.quests[<quête>].lights : les rangs des lueurs trouvées ;
  //   approach   { scene, hours: [de, à], lines, early } ; réussie, la quête donne sa bestiole (reward.beast).
  function createQuestHunt({ game, profile, say, save }, give) {
    const hero = game.heros, REACH = 1.05;             // la lueur se prend en marchant dessus, ou juste à côté
    let scene = null;
    const outside = () => game.espace === game.espaceDe[LEVEL.map];
    const hunts = () => Object.keys(profile.quests).filter((id) => questStep(profile, id)?.kind === "lights");

    function step() {
      if (!outside() || hero.mouv || game.transition) return;
      for (const id of hunts()) {
        const { lights } = questStep(profile, id), one = profile.quests[id], found = one.lights ?? [];
        const here = lights.findIndex(({ x, y }, rank) => !found.includes(rank) && Math.hypot(hero.x - x, hero.y - y) <= REACH);
        if (here < 0) continue;
        one.lights = [...found, here];
        save();
        if (lightsLeft(profile, id).length) say(questObjective(profile, id));      // la dernière : le jeu annonce l'étape suivante
      }
    }
    // Par-dessus l'image : les lueurs qui restent à trouver.
    function overlay(pen, view, time) {
      if (!outside() || game.dialogue || game.transition) return;
      for (const id of hunts()) window[questStep(profile, id).scene].draw(pen, view, lightsLeft(profile, id), time);
    }
    function open(id) {
      const { beast } = QUESTS[id].reward;
      scene = questStep(profile, id).scene;
      window[scene].open(PIECE_IMAGES.heros_e_idle0.src, bagImage(`img/b/${Number(beast.slice(4))}.svg`), () => {
        if (questStep(profile, id)?.kind !== "approach") return "";
        const said = giveBeast(profile, beast);
        give(advance(profile, id));                    // la bestiole et la fin de la quête partent dans le même enregistrement
        return said;
      });
    }
    return { step, overlay, open, isOpen: () => !!scene && window[scene].isOpen() };
  }
