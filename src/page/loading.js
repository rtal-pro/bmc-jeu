// src/page/loading.js
// Où en est le chargement (D91), pour l'écran de Rodolphe (outils/loading_screen.py). Ce fichier passe en tête de page, avant les
// données : il compte ce qui est arrivé, puis les images décodées, puis le démarrage. Le jeu s'en sert par LOADING.
var LOADING = (() => {
  const PAGE_SHARE = 0.8, IMAGE_SHARE = 0.15, BREATH_MS = 12, size = Number(document.getElementById("charge").dataset.size), scripts = document.getElementsByTagName("script");
  let open = !window.__withoutLoading, images = 0, ready = false, whole = 0, received = 0, farthest = 0, busySince = 0;      // __withoutLoading : les contrôles (outils/run_page.cjs)
  const isOpen = () => open || INTRO.isOpen();           // l'animation du début se joue par-dessus (D103, src/page/intro.js)
  const lengthOf = (script) => [...script.childNodes].reduce((sum, text) => sum + text.length, 0);
  // Les blocs de données arrivent l'un après l'autre : seul le dernier grandit encore. Tous arrivés, le jeu les retire en les lisant,
  // parfois avant que la page se dise finie : il en reste alors moins qu'on n'en a compté.
  function pageShare() {
    if (document.readyState !== "loading" || whole >= scripts.length) return farthest = 1;
    for (; whole < scripts.length - 1; whole++) received += lengthOf(scripts[whole]);
    return farthest = Math.max(farthest, Math.min(1, (received + lengthOf(scripts[whole])) / size));
  }
  const close = () => {
    open = false;
    document.getElementById("charge")?.remove();
  };
  // À attendre entre deux morceaux d'un long travail : l'image avance au moins toutes les BREATH_MS. Page cachée, inutile.
  async function breathe() {
    if (!isOpen() || document.hidden || performance.now() - busySince < BREATH_MS) return;
    await new Promise((resolve) => setTimeout(resolve));
    busySince = performance.now();
  }
  // L'écran est le premier à écouter le clavier : rien n'atteint le jeu qui attend dessous. Entrée et Espace pressent les maçons.
  addEventListener("keydown", (event) => {
    if (!open) return;
    event.stopImmediatePropagation();
    if (event.code !== "Enter" && event.code !== "Space") return;
    event.preventDefault();
    document.getElementById("charge").click();
  }, true);
  addEventListener("error", (event) => event.error && !ready && (close(), INTRO.close()));           // le jeu ne démarrera pas : ne pas le cacher
  return {
    isOpen,
    progress: () => ready ? 1 : PAGE_SHARE * pageShare() + IMAGE_SHARE * images,
    imagesDone: (share) => { images = share; },
    breathe,
    start: () => { ready = true; },
    close
  };
})();
