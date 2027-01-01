// src/page/fullscreen.js
// Le plein écran du téléphone et de la tablette (D104). Changer de page en fait sortir : le jeu le demande donc lui-même, au premier
// toucher, dès l'animation du début. Quitté par le joueur, il ne revient que par son bouton (#fullscreen). Un ordinateur n'est pas
// concerné, ni un navigateur qui ne le permet pas (Safari sur iPhone).
var FULLSCREEN = (() => {
  const root = document.documentElement, enabled = document.fullscreenEnabled || document.webkitFullscreenEnabled, usable = !!enabled && matchMedia("(pointer: coarse)").matches;
  const active = () => !!(document.fullscreenElement || document.webkitFullscreenElement);
  async function enter() {
    try {
      await (root.requestFullscreen ?? root.webkitRequestFullscreen).call(root, { navigationUI: "hide" });
      await screen.orientation.lock("landscape");
    } catch {
      // refusé, ou l'écran ne se verrouille pas couché : on joue quand même
    }
  }
  const leave = () => (document.exitFullscreen ?? document.webkitExitFullscreen).call(document);
  const first = (event) => {
    removeEventListener("pointerup", first, true);
    if (!active() && !event.target.closest?.("#fullscreen")) enter();      // le bouton s'en charge lui-même
  };
  if (usable && !window.__withoutLoading) addEventListener("pointerup", first, true);      // les contrôles jouent sans
  // Le bouton du haut, une fois la page arrivée.
  function bind(button) {
    button.hidden = !usable;
    const show = () => {
      button.title = active() ? "Quitter le plein écran" : "Plein écran";
      button.setAttribute("aria-label", button.title);
    };
    button.addEventListener("click", () => {
      button.blur();
      if (active()) leave();
      else enter();
    });
    for (const change of ["fullscreenchange", "webkitfullscreenchange"]) document.addEventListener(change, show);
  }
  return { bind };
})();
