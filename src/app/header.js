  // src/app/header.js
  // Le haut de l'écran (D119) : toucher l'encart du lieu le réduit à son nom, le toucher encore le rend entier ; la roue dentée ouvre le menu
  // des réglages (plein écran, rejouer, Atelier), qui se ferme dès qu'on y choisit ou qu'on touche ailleurs. Atelier ouvert, elle le referme.
  // state.placeFolded : réduit ou non ; save le retient pour la fois suivante.
  function createHeader({ state, save, workshop }) {
    const place = el("place"), gear = el("settings"), menu = el("settingsMenu");
    const fold = () => place.setAttribute("aria-expanded", String(!state.placeFolded));
    const open = (shown) => {
      menu.hidden = !shown;
      gear.setAttribute("aria-expanded", String(shown));
    };
    place.addEventListener("click", () => {
      place.blur();                                    // sinon Espace, dans le jeu, le presserait de nouveau
      state.placeFolded = !state.placeFolded;
      fold();
      save();
    });
    gear.addEventListener("click", () => {
      gear.blur();
      if (workshop.isOpen()) workshop.toggle(false);
      else open(menu.hidden);
    });
    menu.addEventListener("click", () => open(false));
    addEventListener("pointerdown", (event) => {
      if (!menu.hidden && !event.target.closest?.("#settings, #settingsMenu")) open(false);
    }, true);
    fold();
  }
