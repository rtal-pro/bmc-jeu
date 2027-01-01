  // src/app/challenge.js
  // Le défi d'un habitant (D112) : Émile pose ses énigmes dans sa scène livrée (outils/lesson.py), se bat avec sa seule bestiole, puis la donne.
  // La scène tient les questions et les répliques ; ici, le vrai combat, la vraie bestiole et la sauvegarde. Sa fiche
  // (« challenge », levels/<zone>/residents.json) :
  //   module            la scène livrée ; foe : { code, level }, sa bestiole, celle qu'on reçoit ; place : le décor du combat ;
  //   told              ce que profile.story.told retient, dans l'ordre : énigmes réussies, duel gagné, bestiole reçue.
  function createChallenge(game, profile, fight, say, save) {
    let scene = false;                             // la scène est à l'écran : pas pendant le duel, qui a le sien

    // Ce qui s'ouvre quand on parle à cet habitant ; null s'il ne défie personne, ou avant la fin du prologue (D62).
    function after(who) {
      const resident = LEVEL.residents.find((one) => one.id === who);
      return resident?.challenge && profile.story.given ? () => open(resident) : null;
    }
    async function open({ id, nom, challenge: { module, foe, place, told: [qualified, victorious, claimed] } }) {
      const { told } = profile.story, name = BAG_SCREEN.names[foe.code];
      let gift = null;
      const keep = (mark) => {
        if (!told.includes(mark)) told.push(mark);
        save();
        return { ok: true };
      };
      scene = true;
      try {
        await window[module].open({
          qualified: told.includes(qualified), victorious: told.includes(victorious), claimed: told.includes(claimed),
          onQualified: () => keep(qualified),
          onDuel: () => new Promise((done) => {
            healTeam(profile);
            save();
            scene = false;
            const { x, y } = game.heros, duel = { name: nom, trainer: id, level: foe.level, place, round: 0, more: false, total: 1 };
            fight.open({ kind: { code: foe.code, name }, x, y, forme: 100, duel }, (result) => {
              scene = true;
              if (result === "won") keep(victorious);
              else save();
              done({ won: result === "left" ? null : result === "won" });      // interrompu : ni gagné ni perdu, il le repropose
            });
          }),
          // La bestiole et sa marque partent dans le même enregistrement : elle ne se donne qu'une fois.
          onReward: () => {
            if (!told.includes(claimed)) gift = recruit(profile, foe.code, foe.level);
            return { ...keep(claimed), name };
          }
        });
      } finally {
        scene = false;
      }
      if (gift) say(profile.team.includes(gift.id) ? `${name} rejoint ton équipe !` : `Ton équipe est au complet : ${name} t’attend au refuge.`);
    }
    // Rien n'atteint le jeu. Entrée, Espace et E pressent le bouton choisi, sinon le premier ; les flèches passent de l'un à l'autre ; Échap et Tab
    // sont à la scène.
    addEventListener("keydown", (event) => {
      if (!scene || ["Escape", "Tab"].includes(event.code)) return;
      event.stopImmediatePropagation();
      const buttons = [...document.querySelectorAll(".bmc-emile .actions button")], at = buttons.indexOf(document.activeElement);
      const step = { ArrowDown: 1, ArrowRight: 1, ArrowUp: -1, ArrowLeft: -1 }[event.code];
      if (!step && !["Enter", "Space", "KeyE"].includes(event.code)) return;
      event.preventDefault();
      if (!buttons.length) return;
      if (step) buttons[at < 0 ? 0 : (at + step + buttons.length) % buttons.length].focus();
      else if (!event.repeat) (document.activeElement.matches(".bmc-emile button") ? document.activeElement : buttons[0]).click();
    }, true);
    return { after, isOpen: () => scene };
  }
