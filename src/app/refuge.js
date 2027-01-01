  // src/app/refuge.js
  // Les soins de Solange (D110) : sa scène livrée (outils/lesson.py) reçoit l'équipe de Quinquin et joue le soin ; ici, on lui donne les
  // vraies bestioles et on leur rend leur Forme. Gratuit, pour toute l'équipe d'un coup. Le jeu ne bouge pas pendant ce temps.
  function createRefuge(profile, save) {
    const VISITED = "refuge";                          // dans profile.story.told : Solange a déjà présenté son refuge
    let opened = false;

    async function patient(id) {
      const { code } = recordOf(profile, id);
      return { id, code, name: BAG_SCREEN.names[code], forme: Math.floor(healthOf(profile, id)), ailments: ailmentsOf(profile, id), sprite: (await facePose(Number(code.slice(4)))).toDataURL() };
    }
    async function open() {
      opened = true;
      try {
        const { story } = profile, team = await Promise.all(teamOf(profile).map(patient));
        await window.BMCRefuge.open({
          starterCode: STARTER_CODES[story.path], starterId: profile.starter, firstVisit: !story.told.includes(VISITED), team,
          onHeal: (healed) => {
            for (const id of healed.team) {
              setHealth(profile, id, 100);
              setAilments(profile, id, []);
            }
            save();
          },
          onClose: ({ lessonCompleted }) => {
            if (!lessonCompleted) return;
            story.told.push(VISITED);
            save();
          }
        });
      } finally {
        opened = false;
      }
    }
    // Rien n'atteint le jeu. Entrée, Espace et E pressent le bouton choisi, sinon le bouton doré ; Échap et Tab sont à la scène.
    addEventListener("keydown", (event) => {
      if (!opened || ["Escape", "Tab"].includes(event.code)) return;
      event.stopImmediatePropagation();
      if (!["Enter", "Space", "KeyE"].includes(event.code)) return;
      event.preventDefault();
      if (event.repeat) return;
      (document.activeElement.closest(".bmc-refuge button") ?? document.querySelector(".bmc-refuge .refuge-actions button:not(.secondary)"))?.click();
    }, true);
    return { open, isOpen: () => opened };
  }
