  // src/app/map_return.js
  // Le retour à la carte (D78) : l'animation de Rodolphe (RetourMarais, outils/map_return.py) à la fin d'un combat ou d'une rencontre.
  // Elle se dessine par-dessus les vrais écrans ; l'ancien s'en va quand l'iris est fermé. Le jeu ne bouge pas pendant ce temps.
  // hat() rend le chapeau de Quinquin sur la carte, en points de l'écran.
  function createMapReturn(hat) {
    const canvas = el("mapReturn");
    let skip = null;
    // from : le chapeau dans l'écran qu'on quitte (absent : on est déjà sur la carte) ; show retire cet écran et montre la carte.
    async function play(from, show) {
      if (skip) return;
      skip = new AbortController();
      let shown = false;
      canvas.hidden = false;
      const { clientWidth: width, clientHeight: height } = canvas, scale = Math.min(devicePixelRatio || 1, 2), end = hat();
      const share = ([x, y]) => [x / width, y / height];
      canvas.width = Math.round(width * scale);
      canvas.height = Math.round(height * scale);
      document.activeElement?.blur();                      // le clavier quitte le cadre du combat
      window.focus();
      try {
        await RetourMarais.jouer({ canvas, combat: {}, debut: share(from ?? end), fin: share(end), signal: skip.signal, carte: () => {
          if (shown) return;
          shown = true;
          show();
        } });
      } finally {
        canvas.hidden = true;
        skip = null;
      }
    }
    // Toucher l'écran ou valider va plus vite, comme à la fin d'un combat (D71) ; aucune autre touche n'atteint le jeu.
    canvas.addEventListener("pointerdown", () => skip?.abort());
    addEventListener("keydown", (event) => {
      if (!skip) return;
      event.preventDefault();
      event.stopImmediatePropagation();
      if (!event.repeat && ["Enter", "Space", "Escape"].includes(event.code)) skip.abort();
    }, true);
    return { play, isOpen: () => !!skip };
  }
