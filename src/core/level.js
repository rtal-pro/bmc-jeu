  // src/core/level.js
  // Le niveau joué (D75) : tout ce qui est propre à une zone vient de son dossier, levels/<zone>/, jamais du code. L'assemblage
  // le met dans la page (bloc « level-data », outils/levels.py) ; le rejeu (outils/replay.mjs), sans page, le donne par
  // LEVEL_DATA_SOURCE. LEVEL porte les champs de level.json, puis un champ par fichier du dossier : LEVEL.harvest, LEVEL.items…
  var LEVEL_DATA = (() => {
    const block = typeof document === "undefined" ? null : document.getElementById("level-data");
    const data = block ? JSON.parse(block.textContent) : globalThis.LEVEL_DATA_SOURCE;
    if (!data) throw new Error("niveau absent : le bloc « level-data » manque (outils/levels.py)");
    return data;
  })();
  var LEVEL = LEVEL_DATA.level;
