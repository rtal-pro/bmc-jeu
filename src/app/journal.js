  // src/app/journal.js
  // Le journal des quêtes de Rodolphe (D59) : sa page, telle quelle, dans un cadre comme le sac (outils/quest_book.py). Il ne
  // montre que les quêtes déjà proposées ; c'est la partie qui les coche.
  function createJournal(profile, picture, onClose) {
    const panel = el("satchel");
    let frame = null;
    const stateOf = (id) => questDone(profile, id) ? 2 : profile.quests[id] ? 1 : 0;

    // page : « story » la quête principale, « side » les secondaires ; par défaut, celle de la quête suivie
    function open(page = trackedQuest(profile) ? "side" : "story") {
      if (frame) return;
      const ids = [...QUEST_BOOK.order, ...QUEST_BOOK.missions.map((one) => one.id)];
      frame = document.createElement("iframe");
      frame.title = "Le journal des quêtes";
      frame.game = {
        close: onClose,
        page,
        story: () => ({ ...profile.story }),
        reputation: profile.reputation,
        missions: QUEST_BOOK.missions,
        picture: (id) => picture(id, 96).toDataURL(),
        // l'étape en cours, la quête que l'écran rappelle, et celle que le joueur choisit de suivre
        step: (id) => questDone(profile, id) ? Infinity : profile.quests[id]?.step ?? 0,
        tracked: () => trackedQuest(profile),
        follow: (id) => { profile.tracked = id; },
        state: () => JSON.stringify(Object.fromEntries(ids.map((id, index) => [index, { s: stateOf(id), c: -1 }]))),
        // « 3 / 5 » pour ce qu'il reste à récolter, tant que la quête court
        had: (id, index) => {
          const need = questStep(profile, id) && questNeeds(profile, id)[index];
          return need ? `${Math.min(need.count, itemCount(profile, need.item))} / ${need.count}` : null;
        }
      };
      frame.srcdoc = QUEST_BOOK.journal.replace("@faces@", () => QUEST_BOOK.faces.sheet);      // les portraits servent aussi aux paroles (D66)
      frame.addEventListener("load", () => {
        frame?.contentDocument?.addEventListener("keydown", (event) => {
          if (frame.contentDocument.querySelector("dialog[open]")) return;            // Échap ferme d'abord sa fenêtre
          if (event.code === "Escape" || event.code === "KeyI") onClose();
        });
        frame?.contentWindow.focus();
      });
      panel.replaceChildren(frame);
      panel.hidden = false;
    }
    function close() {
      if (!frame) return;
      frame = null;
      panel.replaceChildren();
      panel.hidden = true;
    }
    return { open, close, isOpen: () => !!frame };
  }
