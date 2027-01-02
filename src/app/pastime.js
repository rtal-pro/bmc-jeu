  // src/app/pastime.js
  // Le passe-temps d'un habitant (D120) : lui parler ouvre son jeu, livré tout fait (outils/lesson.py). Rien ne s'y gagne ni ne s'y perd.
  // Sa fiche (« pastime », levels/<zone>/residents.json) : { start, panel }, la fonction qui ouvre le jeu et l'id de sa fenêtre.
  // Une bulle l'annonce jusqu'à la première partie, que profile.story.told retient par son id.
  function createPastime(profile, save) {
    const players = LEVEL.residents.filter((one) => one.pastime), playerOf = (who) => players.find((one) => one.id === who);

    // Ce qui s'ouvre quand on parle à cet habitant ; null s'il ne joue à rien.
    function after(who) {
      const player = playerOf(who);
      return player ? () => open(player) : null;
    }
    function open({ id, pastime }) {
      if (calls(id)) {
        profile.story.told.push(id);
        save();
      }
      window[pastime.start]();
    }
    const calls = (who) => !!playerOf(who) && !profile.story.told.includes(who);
    return { after, calls, isOpen: () => players.some(({ pastime }) => el(pastime.panel).open) };
  }
