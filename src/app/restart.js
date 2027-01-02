  // src/app/restart.js
  // Rejouer (D82) : le bouton des réglages (D119) recommence la partie au réveil, après une confirmation dans l'encart de parole.
  // context : { speech, busy, say, erase }. erase oublie la partie enregistrée ; faux : le navigateur l'a refusé.
  function createRestart({ speech, busy, say, erase }) {
    const ask = () => {
      if (busy()) {
        say("Finis d’abord ce que tu fais.");
        return;
      }
      speech.choose(null, "Rejouer depuis le début ?", "Ta partie sera effacée : bestioles, quêtes, sac et briques. On ne pourra pas la retrouver.", [
        ["Continuer", "Garder ma partie", () => {}],
        ["Tout recommencer", "Effacer et repartir du réveil", () => {
          if (!erase()) say("Impossible d’effacer la partie sur ce navigateur.");
          else location.replace(location.href.split(/[?#]/)[0]);      // sans les réglages de l'adresse, qui sautent le prologue
        }]
      ]);
    };
    el("restart").addEventListener("click", (event) => {
      event.currentTarget.blur();                                      // sinon Espace, dans le jeu, le presserait de nouveau
      ask();
    });
  }

