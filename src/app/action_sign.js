  // src/app/action_sign.js
  // L'encart du geste possible (D47) : le bouton doré de son inventaire, sa police, un dessin de l'action et la touche.
  // Doré quand on peut agir, sombre quand il manque quelque chose. Il se pose au-dessus de ce qu'il désigne, ou dessous
  // quand Quinquin regarde vers le bas : jamais sur lui. Pour la pêche, toujours au-dessus : l'eau où l'on vise reste libre (D54).
  var SIGN_ICONS = { "Parler": "parler", "Pêcher": "pecher", "Couper": "couper", "Casser": "casser", "Ramasser": "ramasser", "Fouiller": "fouiller", "Attraper": "filet" };
  function createActionSign(canvas) {
    const sign = document.createElement("div"), icon = document.createElement("span"), text = document.createElement("b"), key = document.createElement("kbd");
    const { drawings } = BAG_SCREEN.icons, touch = matchMedia("(pointer: coarse)").matches;
    let drawn = "";
    sign.id = "sign";
    sign.hidden = true;
    sign.setAttribute("aria-hidden", "true");
    key.textContent = "Espace";
    key.hidden = touch;
    sign.append(icon, text, key);
    canvas.after(sign);
    sign.style.setProperty("--dore", `url(${bagImage("img/b-or.png")})`);
    sign.style.setProperty("--sombre", `url(${bagImage("img/b-cr.png")})`);
    new FontFace("Marais", `url(${bagImage("img/marais.woff")})`).load().then((face) => document.fonts.add(face), () => {});

    // label : { text, x, y, icon, locked, above } en cases ; under : l'encart passe sous la case, sauf above.
    return function show(view, label, facingDown) {
      const under = facingDown && !label?.above;
      sign.hidden = !label;
      if (!label) {
        drawn = "";
        return;
      }
      const token = `${label.text}|${!!label.locked}`;
      if (token !== drawn) {
        drawn = token;
        text.textContent = label.text;
        icon.innerHTML = `<svg viewBox="0 0 16 16" shape-rendering="crispEdges" stroke="#171324" stroke-width="1" stroke-linejoin="round">${drawings[label.locked ? "verrou" : SIGN_ICONS[label.text] ?? "patte"]}</svg>`;
        sign.classList.toggle("ferme", !!label.locked);
        key.hidden = touch || !!label.locked;
        for (const motion of sign.getAnimations()) motion.currentTime = 0;
      }
      const half = sign.offsetWidth / 2 + 6, tall = sign.offsetHeight + 14;
      const x = Math.max(half, Math.min(canvas.clientWidth - half, (label.x + 0.5 - view.camX) * view.px));
      const y = (label.y - view.camY) * view.px;
      sign.classList.toggle("dessous", under);
      sign.style.translate = `${Math.round(x)}px ${Math.round(under ? Math.min(canvas.clientHeight - tall, y - view.px * 0.7) : Math.max(tall, y))}px`;
    };
  }
