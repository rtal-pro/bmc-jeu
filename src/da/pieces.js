  // src/da/pieces.js
  // Les pièces dessinées une fois par art/build.py (D12). Chaque entrée de PIECE_INDEX devient un emplacement
  // de la planche, comme un dessin du moteur. Les images arrivent par le bloc « piece-images » que
  // outils/assembler.py met dans la page. Une image manquante se dessine en gris : la page démarre quand même.
  // Le relief de chaque pièce (D11) : une deuxième image, posée aux mêmes places sur la planche de relief.
  var PIECE_IMAGES = {}, PIECE_RELIEFS = {};
  // La lanterne des pièces qui éclairent (un réverbère) : [x, y] en cases depuis le bord ouest et le pied.
  var PIECE_LAMPS = {};
  // Les petites lumières d'une pièce, où viennent les lucioles (D58) : [[x, y], …], comptées comme une lanterne.
  var PIECE_GLOWS = {};
  // Le jet d'une fontaine (D21), écrit dans sa pièce : sa lèvre, ses coupes, la bouche de son jet, en cases.
  var PIECE_SPOUTS = {};
  // Les bouches des cheminées d'un bâtiment (D31) : [[x, y], …] en cases depuis le bord ouest et le pied, d'où la fumée monte.
  var PIECE_SMOKES = {};
  // Ce qui tourne sur une pièce (D32) : { images, x, y, cadence } ; ses images sont <nom>_turn0 … ancrées sur l'axe.
  var PIECE_TURNS = {};
  // Ce qui bouge sur une pièce (D33) : [{ name, images, x, y, cadence, frames? }, …] ; les images de chacun sont
  // <frames ?? nom_name>0 …, ancrées sur leur point (x, y en cases depuis l'ancre de la pièce).
  var PIECE_MOVES = {};
  // Un sol peint n'a qu'une entrée dans l'index, { terrain, coins } : ses carreaux s'en déduisent (D15 ; la même
  // règle côté Python, et sa description : art/piece_index.py). Un sol à coins a 16 carreaux pleins 15_0 à 15_15.
  var PLAIN_SUFFIXES = [...Array.from({ length: 15 }, (_, i) => String(i + 1)), "15b", "15c", "15d"];
  var CORNER_SUFFIXES = [...Array.from({ length: 14 }, (_, i) => String(i + 1)), ...Array.from({ length: 16 }, (_, k) => `15_${k}`)];
  // { coins, bords } : les carreaux de bord aussi portent les matières de leurs coins, m_k avec k inclus dans m.
  var EDGE_CORNER_SUFFIXES = Array.from({ length: 15 }, (_, i) => i + 1).flatMap((m) => Array.from({ length: 16 }, (_, k) => k).filter((k) => !(k & ~m)).map((k) => `${m}_${k}`));
  // { coins, parite: n } (D20) : les 14 carreaux de bord d'un sol à coins et ses pleins 15_k_p, p la parité de la case ;
  // le plein sans matière (k = 0) a n tirages par parité, p = parité + 2 × tirage.
  var paritySuffixes = (draws) => [...Array.from({ length: 14 }, (_, i) => String(i + 1)),
    ...Array.from({ length: 16 }, (_, labels) => labels).flatMap((labels) => Array.from({ length: labels ? 2 : 2 * draws }, (_, side) => `15_${labels}_${side}`))];
  var groundSuffixes = (piece) => piece.coins && piece.parite ? paritySuffixes(piece.parite) : piece.coins && piece.bords ? EDGE_CORNER_SUFFIXES : piece.coins ? CORNER_SUFFIXES : PLAIN_SUFFIXES;
  // Un personnage peint (D16) n'a qu'une entrée, { figure, poses: { animation: nombre d'images }, canne } : ses images
  // <nom>_<direction>_<animation><numéro> s'en déduisent (la même règle côté Python : art/piece_index.py).
  var FIGURE_VIEWS = ["s", "n", "o", "e"];
  var FIGURES = {};
  var figureFrames = (piece) => FIGURE_VIEWS.flatMap((view) => Object.entries(piece.poses).flatMap(([animation, count]) =>
    Array.from({ length: count }, (_, index) => ({ nom: `${piece.figure}_${view}_${animation}${index}`, l: piece.l, h: piece.h, ax: piece.ax, ay: piece.ay, jointif: false }))));
  for (const piece of PIECE_INDEX) if (piece.figure) FIGURES[piece.figure] = { poses: piece.poses, canne: piece.canne ?? null, tips: piece.bouts ?? null, idleMs: piece.repos ?? null };
  // Un sol à parité (D20) se lit dans l'index, pas dans son jeu de tuiles : une seule source.
  // Les sols à parité (D20) et les tirages de leur plein sans matière.
  var PARITY_GROUNDS = new Map(PIECE_INDEX.filter((piece) => piece.terrain && piece.parite).map((piece) => [piece.terrain, piece.parite]));
  var PIECE_ENTRIES = PIECE_INDEX.flatMap((piece) => piece.terrain
    ? groundSuffixes(piece).map((suffix) => ({ nom: `${piece.terrain}_${suffix}`, l: 1, h: 1, ax: 0, ay: 0, jointif: true }))
    : piece.figure ? figureFrames(piece)
    // Des images de même taille n'ont qu'une entrée, { groupe, noms } : <groupe>_<nom> (D39).
    : piece.groupe ? piece.noms.map((name) => ({ nom: `${piece.groupe}_${name}`, l: piece.l, h: piece.h, ax: piece.ax, ay: piece.ay, jointif: false })) : [piece]);
  // Un personnage hors planche (D39) : ses images, trop nombreuses, n'ont à elles toutes qu'un emplacement, à son nom, où
  // le rendu pose celle du moment (showFrame, src/rendu/monde.js). La planche reste ainsi sous ATLAS_AREA_MAX : au-delà,
  // un iPad d'avant iOS 18 rend un canvas vide, et tout le jeu avec.
  var LOOSE_FIGURE = "heros_act", ATLAS_AREA_MAX = 16777216;
  var LOOSE_FRAMES = new Map(PIECE_ENTRIES.filter((piece) => piece.nom.startsWith(`${LOOSE_FIGURE}_`) || piece.nom.startsWith("wild_")).map((piece) => [piece.nom, piece]));
  var LOOSE_FIRST = [...LOOSE_FRAMES.values()].find((piece) => piece.nom.startsWith(LOOSE_FIGURE));
  if (LOOSE_FIRST) liste.push({ ...LOOSE_FIRST, nom: LOOSE_FIGURE, dessin: (style) => blankPiece(LOOSE_FIRST, style) });
  // Les bestioles sauvages (D42) aussi : neuf emplacements (le dernier, pour la prise au bout de la ligne), une bande d'images par espèce (showStrip).
  var WILD_SLOT = "wildslot", WILD_FRAME = 32;
  for (let i = 0; i < 9; i++) liste.push({ nom: `${WILD_SLOT}${i}`, l: 1, h: 1, ax: 0.5, ay: 31 / 32, jointif: false, dessin: (style) => blankPiece({ l: 1, h: 1 }, style) });
  // Une grande bestiole (D50) : deux cases de côté.
  var WILD_LARGE = "wildlarge", wildSlot = (code, slot) => PIECE_IMAGES[`wild_${code.slice(4)}`]?.height > WILD_FRAME ? WILD_LARGE : slot;
  liste.push({ nom: WILD_LARGE, l: 2, h: 2, ax: 1, ay: 31 / 16, jointif: false, dessin: (style) => blankPiece({ l: 2, h: 2 }, style) });
  // Le compagnon une fois évolué (D48) : deux cases de côté, ses pieds à 1,9 case du haut.
  var COMPANION_SLOT = "companionslot";
  liste.push({ nom: COMPANION_SLOT, l: 2, h: 2, ax: 1, ay: 1.9, jointif: false, dessin: (style) => blankPiece({ l: 2, h: 2 }, style) });
  function blankPiece(piece, style) {
    const blank = document.createElement("canvas");
    blank.width = Math.round(piece.l * style.tuile);
    blank.height = Math.round(piece.h * style.tuile);
    return blank;
  }
  for (const piece of PIECE_ENTRIES) {
    if (LOOSE_FRAMES.has(piece.nom)) continue;
    if (piece.lampe) PIECE_LAMPS[piece.nom] = piece.lampe;
    if (piece.luit) PIECE_GLOWS[piece.nom] = piece.luit;
    if (piece.jaillit) PIECE_SPOUTS[piece.nom] = piece.jaillit;
    if (piece.fume) PIECE_SMOKES[piece.nom] = piece.fume;
    if (piece.tourne) PIECE_TURNS[piece.nom] = piece.tourne;
    if (piece.bouge) PIECE_MOVES[piece.nom] = piece.bouge;
    liste.push({ nom: piece.nom, l: piece.l, h: piece.h, ax: piece.ax, ay: piece.ay, jointif: piece.jointif, dessin: (style) => drawPiece(piece, style), relief: (style) => drawPieceRelief(piece, style) });
  }
  function drawPieceRelief(piece, style) {
    const image = PIECE_RELIEFS[piece.nom];
    if (!image) return null;
    const reliefCanvas = document.createElement("canvas");
    reliefCanvas.width = Math.round(piece.l * style.tuile);
    reliefCanvas.height = Math.round(piece.h * style.tuile);
    const context = reliefCanvas.getContext("2d");
    context.imageSmoothingEnabled = false;
    context.drawImage(image, 0, 0, reliefCanvas.width, reliefCanvas.height);
    return reliefCanvas;
  }
  function drawPiece(piece, style) {
    const pieceCanvas = document.createElement("canvas");
    pieceCanvas.width = Math.round(piece.l * style.tuile);
    pieceCanvas.height = Math.round(piece.h * style.tuile);
    const context = pieceCanvas.getContext("2d");
    context.imageSmoothingEnabled = false;
    const image = PIECE_IMAGES[piece.nom];
    if (image) context.drawImage(image, 0, 0, pieceCanvas.width, pieceCanvas.height);
    else {
      context.fillStyle = "#8a8a96";
      context.fillRect(0, 0, pieceCanvas.width, pieceCanvas.height);
    }
    return pieceCanvas;
  }
  // Décode les images de la page avant le démarrage. Hors navigateur (outils/replay.mjs), il n'y a rien à faire.
  async function loadPieceImages() {
    if (typeof document === "undefined") return;
    const load = async (blockId, target, failure, from) => {
      const dataBlock = document.getElementById(blockId);
      if (!dataBlock) return;
      const sources = Object.entries(JSON.parse(dataBlock.textContent));
      let decoded = 0;
      const decode = async ([name, source]) => {
        const image = new Image();
        image.src = source;
        try {
          await image.decode();
          target[name] = image;
        } catch {
          console.warn(`pièce ${name} : ${failure}`);
        }
        LOADING.imagesDone(from + ++decoded / sources.length / 2);
      };
      const decoding = [];
      for (const source of sources) {
        decoding.push(decode(source));
        await LOADING.breathe();
      }
      await Promise.all(decoding);
    };
    await load("piece-images", PIECE_IMAGES, "image illisible, dessinée en gris", 0);
    await load("piece-reliefs", PIECE_RELIEFS, "relief illisible, lumière plate", 0.5);
  }

