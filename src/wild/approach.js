  // src/wild/approach.js
  // Engager une bestiole (D42) : au bouton d'action si elle est assez près, ou en la touchant du doigt ; de loin, Quinquin
  // marche vers elle, et la rencontre s'ouvre à l'arrivée. meeting() : la rencontre, créée après les gestes.
  function createApproach(game, wildlife, meeting) {
    const hero = game.heros;
    let wanted = null;
    const away = (actor) => {
      const at = wildlife.spot(actor);
      return Math.hypot(at.x - hero.x - 0.5, at.y - hero.y - 0.86);
    };
    return {
      near: () => {
        const actor = wildlife.nearest(hero.x + 0.5, hero.y + 0.5, WILD.reach), at = actor && wildlife.spot(actor);
        return at && { actor, x: at.x - 0.5, y: at.y - 0.5 };
      },
      open: (actor) => meeting().open(actor),
      // Un toucher en (x, y) : vrai si la rencontre s'ouvre tout de suite.
      touch: (x, y) => {
        wanted = wildlife.nearest(x, y, WILD.touch);
        if (!wanted || hero.mouv || away(wanted) > WILD.reach) return false;
        meeting().open(wanted);
        wanted = null;
        return true;
      },
      step: (busy) => {
        if (!wanted || game.trajet || hero.mouv) return;
        if (!busy && wanted.seen && away(wanted) <= WILD.reach + 0.6) meeting().open(wanted);
        wanted = null;
      }
    };
  }
