  // src/da/habillages.js
  // Le style du jeu (D12) : Pixel HD, 32 points par case, pixels nets, liseré sombre, lumière moderne. Ses couleurs
  // servent aux petits dessins du moteur (src/da/motifs.js) ; ses réglages, au rendu (src/rendu/monde.js). La planche
  // rassemble en une image tout ce que le jeu affiche : les pièces peintes par art/ et les dessins du moteur.
  // Les rampes de couleur du style. En Pixel HD, chaque point d'un dessin du moteur est arrondi à la plus proche de
  // toutes ces couleurs : les retirer changerait ses dessins, même ceux qui ne les nomment pas.
  var RAMPES = {
    herbe: ["#2f6b3a", "#3f8f45", "#57ad4f", "#7cc75a", "#a9dd6f"],
    feuille: ["#1c4a34", "#27683c", "#398746", "#55a552", "#84c765"],
    sable: ["#b0905a", "#d1b374", "#e6cd8c", "#f3e1a9", "#fbf2cf"],
    roche: ["#3f3f52", "#5a5c73", "#7a7f95", "#9ea6b6", "#c6ced6"],
    terre: ["#4f3b2c", "#6d5139", "#8c6a46", "#ab8859", "#c9a877"],
    bois: ["#4b3223", "#6c4a30", "#8f6740", "#b38654", "#d6aa72"],
    toit: ["#6e2a2b", "#933a33", "#b9543f", "#d97a56", "#f0a67c"],
    mur: ["#857a70", "#aea393", "#d2c8b5", "#ebe3d0", "#f9f4e6"],
    peau: ["#a96447", "#cc855e", "#e6a77e", "#f6c9a3", "#fde3c8"],
    jaune: ["#a06a12", "#cc931c", "#edbd2f", "#f9dc5c", "#fef2a5"],
    bleu: ["#1d3560", "#2a518d", "#3d74ba", "#62a0dc", "#9cc9f1"],
    rouge: ["#7a1d2a", "#a52a33", "#cf4141", "#e96d5c", "#f6a08b"],
    blanc: ["#69717f", "#99a2ad", "#c6ccd3", "#e6eaee", "#ffffff"],
    noir: ["#12121c", "#20202c", "#31313f", "#494958", "#676779"]
  };
  // Une rampe à part n'entre dans les couleurs d'arrondi que pour le dessin qui l'emploie (le halo des réverbères).
  var RAMPES_A_PART = {
    braise: ["#5a1206", "#9a2a08", "#d9540f", "#f5911e", "#ffd35a"]
  };
  Object.assign(RAMPES, RAMPES_A_PART);
  // maquette : la part du flou du haut et du bas de l'écran (l'effet de maquette, adouci le 17/12).
  var HABILLAGE = {
    id: "pixel",
    nom: "Pixel HD",
    style: { tuile: 32, mode: "pixel", sur: 4, contour: true, detail: 1, bits5: false, rampes: RAMPES },
    reglages: { eauPeu: "#52bdc6", eauProfond: "#1b5a99", ecume: "#f4fbff", eauPaliers: 9, variationSol: 0.07, nuages: 0.8, halo: 0.55, maquette: 0.35, vignette: 0.4, pixelNet: true, saturation: 1.05 }
  };
  var MARGE = 2;
  var HAUTEUR_MAX = 8192;            // la taille d'image que toute carte graphique WebGL2 accepte (MAX_TEXTURE_SIZE)
  async function fabriquer(def) {
    const t0 = performance.now(), st = def.style, pal = new Palette(st), T = st.tuile;
    const ordre = [...EMPLACEMENTS].sort((a, b) => b.h - a.h || b.l - a.l || (a.nom < b.nom ? -1 : 1));
    // Seize cases de large, ou la pièce la plus large si elle dépasse ; seize de plus tant que la planche dépasserait
    // HAUTEUR_MAX. Par paliers et non au plus juste : une planche qui ne change pas de largeur garde la place de
    // chaque pièce, et l'image du jeu reste la même au point près (outils/check_relief.js).
    const ranger = (colonnes) => {
      const L = Math.max(T * colonnes, ...ordre.map((e) => Math.round(e.l * T))) + MARGE * 2 * colonnes;
      const places = {};
      // Des étagères, de la plus haute à la plus basse ; un dessin va dans la première où il reste de la largeur : les
      // petits comblent les fins d'étagère (D58 : sans cela, le grand arbre passait la surface qu'un iPad accepte).
      const shelves = [];
      let height = 0;
      for (const e of ordre) {
        const w = Math.round(e.l * T), h = Math.round(e.h * T);
        let shelf = shelves.find((one) => one.x + w + MARGE * 2 <= L);
        if (!shelf) {
          shelf = { x: 0, y: height };
          shelves.push(shelf);
          height += h + MARGE * 2;
        }
        places[e.nom] = { x: shelf.x + MARGE, y: shelf.y + MARGE, w, h, ax: e.ax, ay: e.ay, l: e.l, hc: e.h };
        shelf.x += w + MARGE * 2;
      }
      return { L, places, height };
    };
    let rangement = ranger(16);
    for (let colonnes = 32; rangement.height > HAUTEUR_MAX; colonnes += 16) rangement = ranger(colonnes);
    const { L, places, height } = rangement;
    const newAtlas = () => {
      const atlas = document.createElement("canvas");
      atlas.width = L;
      atlas.height = height;
      const context = atlas.getContext("2d");
      context.imageSmoothingEnabled = false;
      return [atlas, context];
    };
    // Un dessin à sa place ; un carreau jointif recopie ses bords dans la marge (pas de couture au filtrage).
    const drawIntoAtlas = (context, img, p, jointif) => {
      context.drawImage(img, p.x, p.y);
      if (!jointif) return;
      context.drawImage(img, 0, 0, 1, p.h, p.x - MARGE, p.y, MARGE, p.h);
      context.drawImage(img, p.w - 1, 0, 1, p.h, p.x + p.w, p.y, MARGE, p.h);
      context.drawImage(img, 0, 0, p.w, 1, p.x, p.y - MARGE, p.w, MARGE);
      context.drawImage(img, 0, p.h - 1, p.w, 1, p.x, p.y + p.h, p.w, MARGE);
    };
    const [planche, c] = newAtlas();
    for (const e of ordre) {
      drawIntoAtlas(c, e.dessin(st, pal), places[e.nom], e.jointif);
      await LOADING.breathe();                          // l'écran de chargement continue pendant ce temps (D91)
    }
    // La planche de relief (D11) : le relief de chaque pièce peinte, à la même place que son image.
    const [plancheRelief, reliefContext] = newAtlas();
    for (const e of ordre) {
      const reliefImage = e.relief?.(st);
      if (reliefImage) drawIntoAtlas(reliefContext, reliefImage, places[e.nom], e.jointif);
      await LOADING.breathe();
    }
    return { id: def.id, nom: def.nom, style: st, planche, plancheRelief, places, reglages: def.reglages, ms: performance.now() - t0 };
  }

