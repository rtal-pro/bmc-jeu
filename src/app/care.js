  // src/app/care.js
  // Les soins de Solange (D110) et de Maman (D111) : leur scène livrée (outils/lesson.py) reçoit l'équipe de Quinquin et joue le soin ; ici, on
  // lui donne les vraies bestioles et on leur rend leur Forme. Gratuit, pour toute l'équipe d'un coup. Le jeu ne bouge pas pendant ce temps.
  // Ce qui change d'une personne à l'autre est dans sa fiche (« lesson.care », levels/<zone>/residents.json) :
  //   map, accept       où elle soigne, et la réponse de Quinquin ; module : la scène livrée ;
  //   told              ce que profile.story.told retient de la première fois, qui est plus longue ;
  //   rescue            elle recueille aussi Quinquin quand toute son équipe est tombée (D116) : { module, x, y }, où il arrive ;
  //   present           qui la scène montre s'il est vraiment dans la pièce : { option de la scène : habitant }.
  function createCare(game, profile, save, handle) {
    let opened = false;
    const savior = LEVEL.residents.map(({ lesson }) => lesson?.care).find((care) => care?.rescue);

    async function patient(id) {
      const { code } = recordOf(profile, id);
      return { id, code, name: BAG_SCREEN.names[code], forme: Math.floor(healthOf(profile, id)), ailments: ailmentsOf(profile, id), sprite: (await facePose(Number(code.slice(4)))).toDataURL() };
    }
    const isHere = (who) => game.pnjs.some((one) => one.id === who && one.espace === game.espace);
    function heal(team) {
      for (const id of team) {
        setHealth(profile, id, 100);
        setAilments(profile, id, []);
      }
      save();
    }
    async function open({ module, told, present = {} }) {
      opened = true;
      try {
        const { story } = profile, team = await Promise.all(teamOf(profile).map(patient));
        await window[module].open({
          starterCode: STARTER_CODES[story.path], starterId: profile.starter, firstVisit: !story.told.includes(told), team,
          ...Object.fromEntries(Object.entries(present).map(([option, who]) => [option, isHere(who)])),
          onHeal: (healed) => heal(healed.team),
          onClose: ({ lessonCompleted }) => {
            if (!lessonCompleted) return;
            story.told.push(told);
            save();
          }
        });
      } finally {
        opened = false;
      }
    }
    // Battu par une bestiole sauvage, plus personne debout : la scène livrée le montre près de last, la dernière tombée, puis au refuge, où
    // l'équipe est soignée. decor : l'image de son combat ; leaveFight retire le combat, une fois la scène par-dessus.
    async function rescue(last, decor, leaveFight) {
      opened = true;
      try {
        const { map, rescue: { module, x, y } } = savior, team = await Promise.all(teamOf(profile).map(patient));
        const played = window[module].play({
          team, lastId: last, starterId: profile.starter, starterCode: STARTER_CODES[profile.story.path], decor,
          arrive: () => {
            game.trajet = null;
            teleporter(game, { carte: map, x, y, dir: NORD });
            handle({ t: "espace", id: game.espace });
          },
          heal: () => heal(team.map((one) => one.id))
        });
        leaveFight();
        await played;
      } finally {
        opened = false;
      }
    }
    const rescues = () => !!savior && !teamOf(profile).some((id) => healthOf(profile, id));
    // Rien n'atteint le jeu. Entrée, Espace et E pressent le bouton choisi, sinon le bouton doré ; Échap et Tab sont à la scène.
    addEventListener("keydown", (event) => {
      if (!opened || ["Escape", "Tab"].includes(event.code)) return;
      if (document.getElementById("bmc-defaite")) return;      // le début de la défaite prend lui-même toutes les touches
      event.stopImmediatePropagation();
      if (!["Enter", "Space", "KeyE"].includes(event.code)) return;
      event.preventDefault();
      if (event.repeat) return;
      const scene = document.querySelector(".bmc-refuge, .bmc-maman"), chosen = document.activeElement.closest("button");
      (scene?.contains(chosen) ? chosen : scene?.querySelector(".refuge-actions button:not(.secondary)"))?.click();
    }, true);
    return { open, rescue, rescues, isOpen: () => opened };
  }
