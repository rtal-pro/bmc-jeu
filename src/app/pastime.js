  // src/app/pastime.js
  // Le passe-temps d'un habitant (D120) : lui parler ouvre son jeu, livré tout fait (outils/lesson.py), et sa bulle l'annonce jusqu'à la première fois.
  // Sa fiche (« pastime », levels/<zone>/residents.json) :
  //   start, panel      la fonction qui ouvre le jeu, et l'id de sa fenêtre ;
  //   prize             { code, wins, said } : la bestiole qu'il donne, une seule fois, après tant de victoires de suite (D121).
  // profile.records retient sa série en cours ; arrivée à « wins », elle n'en bouge plus. profile.story.told : on a déjà joué.
  function createPastime(profile, save) {
    const players = LEVEL.residents.filter((one) => one.pastime), playerOf = (who) => players.find((one) => one.id === who);

    // Ce qui s'ouvre quand on parle à cet habitant ; null s'il ne joue à rien. greeting : sa réplique d'accueil (D124).
    function after(who, greeting) {
      const player = playerOf(who);
      return player ? () => open(player, greeting) : null;
    }
    function open({ id, pastime: { start, prize } }, greeting) {
      if (calls(id)) {
        profile.story.told.push(id);
        save();
      }
      const streak = profile.records[id], known = Number.isInteger(streak) && streak > 0 && streak <= prize.wins;
      // Le jeu rend la série après chaque partie ; la bestiole et la série qui la donne partent dans le même enregistrement.
      const keep = (wins) => {
        if (profile.records[id] === prize.wins) return "";
        profile.records[id] = wins;
        const said = wins === prize.wins ? give(prize) : "";
        save();
        return said;
      };
      keep.image = bagImage(`img/b/${Number(prize.code.slice(4))}.svg`);
      window[start](known ? streak : 0, keep, greeting ?? void 0);      // sans accueil, celui du jeu
    }
    // Au niveau de sa première bestiole. Équipe pleine, elle attend au refuge (D77).
    function give({ code, said }) {
      const gift = recruit(profile, code, (starterOf(profile) ?? leaderOf(profile)).level);
      if (!profile.wild.seen.includes(code)) profile.wild.seen.push(code);
      return `${said} ${BAG_SCREEN.names[code]} ${profile.team.includes(gift.id) ? "rejoint ton équipe !" : "t’attend au refuge : ton équipe est au complet."}`;
    }
    const calls = (who) => !!playerOf(who) && !profile.story.told.includes(who);
    return { after, calls, isOpen: () => players.some(({ pastime }) => el(pastime.panel).open) };
  }
