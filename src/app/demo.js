  // src/app/demo.js
  // Ce que les contrôles et les captures (outils/) savent faire de la partie, sous window.__demo (sorti de main.js, D78). Le jeu ne s'en
  // sert pas. `parts` : les modules à montrer tels quels ; le reste sert aux gestes ci-dessous. Noms selon D7.
  function createDemo({ parts, state, dressing, particles, step, picture, workshop }) {
    const { partie: game, rendu: renderer, entrees: keys } = parts;
    return {
      ...parts,
      // Les noms des pièces de art/ (src/da/pieces.js), chaque sol peint déplié en ses 18 carreaux (D15).
      // Celles du personnage hors planche (D39) à part : elles n'ont pas de place à elles.
      pieces: () => PIECE_ENTRIES.map((piece) => piece.nom).filter((name) => !LOOSE_FRAMES.has(name)),
      looseFrames: () => [...LOOSE_FRAMES.keys()].map((name) => ({ name, width: PIECE_IMAGES[name]?.width ?? 0, relief: !!PIECE_RELIEFS[name] })),
      atlasAreaMax: ATLAS_AREA_MAX,
      relief: (on) => renderer.definirRelief(on),
      // D20 : les carreaux pleins à parité de l'espace courant, et combien ont un voisin identique (il en faut 0).
      identicalGroundNeighbours: () => identicalGroundNeighbours(espaceCourant(game)),
      // D21 : l'eau de chaque case d'eau de l'espace courant (son sol, son style, son courant, son remous).
      waters: () => {
        const space = espaceCourant(game);
        return space.cases.flatMap((cell, i) => {
          const x = i % space.l, y = Math.floor(i / space.l);
          return liquide(cell) ? [{ x, y, sol: cell.sol, ...eauDeCase(space, cell, x, y) }] : [];
        });
      },
      // Les particules en vie (nom et position), pour les contrôles : les gouttes d'une fontaine.
      particules: () => particles.map(({ nom, x, y, retard }) => ({ nom, x, y, retard })),
      avance: (count, dir = null, action = false, held = false) => {
        for (let i = 0; i < count; i++) {
          if (held) keys.appuis.add("demo");
          else keys.appuis.delete("demo");
          keys.tenues = dir !== null ? [dir] : [];
          if (action && i === 0) keys.agir();
          step();
        }
        picture.draw();
      },
      // Le compteur d'images du jeu et les images posées à la dernière (lot 8 : viser une bête de la faune,
      // src/app/faune.js, dans une capture).
      trames: () => state.frames,
      images: () => picture.sprites().map(({ nom, x, y, a: alpha }) => ({ nom, x, y, a: alpha ?? 1 })),
      heure: (hour) => {
        state.hour = hour;
        state.running = false;
        workshop.showHour();
        picture.draw();
      },
      // Le trajet d'un toucher sur la case (x, y) de l'espace courant ; avance() le fait marcher.
      goTo: (x, y) => {
        const path = viser(game, x, y);
        if (path) game.trajet = path;
        return !!path;
      },
      planche: () => ({ png: dressing.planche.toDataURL("image/png"), places: dressing.places, tuile: dressing.style.tuile, nom: dressing.nom })
    };
  }
