  // src/app/bed.js
  // Dormir (D129) : devant son lit, Quinquin choisit à quelle heure se lever ; l'écran se ferme, l'heure change, l'écran se rouvre. Dormir ne soigne
  // personne : c'est l'affaire de Maman et de Solange (D110, D111). Son lit, dans levels/<zone>/level.json :
  //   bed        { map, x, y, l, h, wakes: [{ hour, label, said }] } : ses cases, et les réveils proposés.
  function createBed({ game, profile, state, speech, say, save }) {
    const { bed } = LEVEL, hero = game.heros, NIGHT = 150;      // le temps du noir : deux secondes et demie
    let waking = null;

    // Est-ce son lit, à cette case ? Pas avant la fin du prologue, qui tient sa propre heure.
    function at(x, y) {
      if (!bed || !profile.story.given || game.espace !== game.espaceDe[bed.map]) return false;
      const { ox, oy } = game.espaces[game.espace].cartes.find((map) => map.id === bed.map);
      return x >= bed.x + ox && x < bed.x + ox + bed.l && y >= bed.y + oy && y < bed.y + oy + bed.h;
    }
    function open() {
      speech.choose(null, "Dormir", `Il est ${Math.floor(state.hour)} h. Jusqu’à quand veux-tu dormir ?`, [
        ...bed.wakes.map((wake) => [wake.label, `Réveil à ${wake.hour} h.`, () => sleep(wake)]),
        ["Rester debout", "Le lit attendra.", () => {}]
      ]);
    }
    // Le fondu est celui des portes : il « arrive » là où il est déjà.
    function sleep(wake) {
      const { ox, oy } = game.espaces[game.espace].cartes.find((map) => map.id === bed.map);
      waking = wake;
      game.transition = { t: 0, duree: NIGHT, vers: { carte: bed.map, x: hero.x - ox, y: hero.y - oy, dir: hero.dir }, fait: false };
    }
    function step() {
      if (!waking || game.transition && !game.transition.fait) return;
      state.hour = waking.hour;
      say(waking.said);
      waking = null;
      save();
    }
    return { at, open, step };
  }
