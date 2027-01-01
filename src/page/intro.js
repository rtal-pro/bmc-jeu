// src/page/intro.js
// L'animation du début d'une partie (D103) : elle se joue par-dessus l'écran de chargement (D91), pendant que le jeu arrive derrière.
// Ce fichier passe en tout premier dans la page, avant src/page/loading.js ; la vidéo le suit, avant les données du jeu.
// Le jeu s'en sert par INTRO. SATCHEL_KEY est remplie à l'assemblage (outils/intro_screen.py).
var INTRO = (() => {
  const SATCHEL_KEY = "{satchel}", FADE_MS = 700, EDGES_MS = 120, panel = document.getElementById("intro"), video = panel.querySelector("video"), sound = panel.querySelector("#introSound"), edges = panel.querySelector("canvas");
  // Une partie neuve commence au réveil. Les adresses des contrôles (?carte=, ?x=, ?sac=…) le sautent, sauf ?prologue=1 (D62).
  function startsAnew(query) {
    if (query.get("prologue") === "1") return true;
    if (["carte", "x", "h", "t", "sac", "fige", "pause", "relief", "outils"].some((name) => query.has(name))) return false;
    try {
      return !localStorage.getItem(SATCHEL_KEY);
    } catch {
      return true;
    }
  }
  let open = !window.__withoutLoading && !window.__withoutIntro && startsAnew(new URLSearchParams(location.search));      // __without… : les contrôles
  // Le jeu reprend la main tout de suite, pendant que la dernière image s'efface. Pas encore prêt : l'écran de chargement est dessous.
  function close() {
    if (!open) return;
    open = false;
    video.pause();
    panel.classList.add("gone");
    setTimeout(() => {
      URL.revokeObjectURL(video.src);
      panel.remove();
    }, FADE_MS);
  }
  // Un écran plus large que la vidéo (un téléphone couché) : elle déborde, floue, jusqu'aux bords (D104).
  function paintEdges() {
    if (!open) return;
    edges.getContext("2d").drawImage(video, 0, 0, edges.width, edges.height);
    setTimeout(paintEdges, EDGES_MS);
  }
  const showSound = () => { sound.textContent = video.paused ? "▶ Lancer" : video.muted ? "Activer le son" : "Couper le son"; };
  // Un navigateur refuse souvent le son, parfois la vidéo, tant que le joueur n'a rien touché : on joue alors sans son, ou l'on attend.
  async function play(muted) {
    video.muted = muted;
    await video.play().catch(() => muted || !open ? null : play(true));
    showSound();
  }
  // La vidéo est arrivée en entier : elle est écrite dans la page, juste avant ce qui appelle ceci.
  function arrived() {
    const data = document.getElementById("introVideo");
    if (open) {
      const bytes = Uint8Array.from(atob(data.textContent), (letter) => letter.charCodeAt(0));
      video.src = URL.createObjectURL(new Blob([bytes], { type: "video/mp4" }));
      play(false);
      video.addEventListener("playing", paintEdges, { once: true });
    }
    data.textContent = "";
  }
  if (!open) panel.remove();
  video.addEventListener("ended", close);
  video.addEventListener("error", close);
  panel.querySelector("#introSkip").addEventListener("click", close);
  // Toucher l'image ou le bouton : le son ; une vidéo retenue par le navigateur part.
  panel.addEventListener("click", (event) => {
    if (!open || !video.src || event.target.id === "introSkip") return;
    if (video.paused) play(false);
    else if (video.muted || event.target === sound) video.muted = !video.muted;
    showSound();
  });
  // Rien n'atteint le jeu qui attend dessous. Entrée et Échap passent l'animation, sauf Entrée sur le bouton du son.
  addEventListener("keydown", (event) => {
    if (!open) return;
    event.stopImmediatePropagation();
    if (event.code === "Escape" || event.code === "Enter" && document.activeElement !== sound) {
      event.preventDefault();
      close();
    }
  }, true);
  return { isOpen: () => open, startsAnew, arrived, close };
})();
