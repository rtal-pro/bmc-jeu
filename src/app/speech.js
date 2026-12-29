  // src/app/speech.js
  // L'encart de parole (D66) : le portrait de celui qui parle, ce qu'il dit, et les réponses de Quinquin au même endroit. Les
  // portraits sont ceux de Rodolphe (outils/quest_book.py : QUEST_BOOK.faces, la planche et la case de chaque habitant).
  function createSpeech(game) {
    const box = el("dialogue"), face = box.querySelector(".visage"), name = box.querySelector(".qui"), text = box.querySelector(".texte"), answers = box.querySelector(".choix-rencontre");
    let choosing = false, shown = "";
    for (const [style, file] of [["--dore", "b-or"], ["--sombre", "b-cr"]]) box.style.setProperty(style, `url(${bagImage(`img/${file}.png`)})`);
    face.style.setProperty("--planche", `url(${QUEST_BOOK.faces?.sheet})`);

    // who : le nom d'un habitant, ou le code d'une bestiole (sa première pose de face, sur une planche de 8 × 4) ; personne : l'encart n'a pas de portrait.
    function look(who) {
      if (who === shown) return;
      shown = who;
      const cell = QUEST_BOOK.faces?.cells[game.pnjs.find((one) => one.nom === who)?.id], beast = /^BMC-\d+$/.test(who ?? "");
      face.hidden = cell === void 0 && !beast;
      const alone = beast && !!bagImage(`img/a/${Number(who.slice(4))}.png`);      // une sauvage a son portrait seul (src/app/quest_icons.js)
      face.classList.toggle("bestiole", beast);
      face.style.backgroundSize = alone ? "contain" : "";
      face.style.backgroundImage = beast ? `url(${bagImage(`img/b/${Number(who.slice(4))}.png`)})` : "";
      face.style.backgroundPosition = cell === void 0 ? beast ? alone ? "center" : `0 ${EVOLVED_ROWS[0] * 100 / 3}%` : "" : `${cell % 6 * 20}% ${Math.floor(cell / 6) * 100 / 6}%`;
    }
    // La réplique en cours, lettre à lettre ; rien : l'encart se ferme, sauf si une réponse est attendue.
    function draw(said, letters) {
      if (choosing) return;
      box.hidden = !said;
      if (!said) return;
      look(said.nom ?? null);
      name.textContent = said.nom ?? "";
      name.hidden = !said.nom;
      text.textContent = said.lignes[said.i].slice(0, Math.floor(letters));
    }
    // Une réponse à donner : options, [[ce que Quinquin répond, ce que ça entraîne, la suite], …].
    function choose(who, title, question, options) {
      choosing = true;
      look(who);
      name.textContent = title;
      name.hidden = false;
      text.textContent = question;
      answers.replaceChildren(...options.map(([answer, effect, then]) => {
        const button = document.createElement("button"), detail = document.createElement("small");
        button.type = "button";
        detail.textContent = effect;
        button.append(answer, detail);
        button.addEventListener("click", () => {
          choosing = false;
          box.hidden = true;
          box.classList.remove("decision");
          answers.replaceChildren();
          document.activeElement?.blur();
          then();
        });
        return button;
      }));
      box.classList.add("decision");
      box.hidden = false;
      setTimeout(() => choosing && answers.querySelector("button").focus({ preventScroll: true }), 350);      // l'appui qui ferme la parole ne choisit pas
    }
    addEventListener("keydown", (event) => {
      if (!choosing) return;
      const buttons = [...answers.querySelectorAll("button")], at = buttons.indexOf(document.activeElement);
      if (/^Arrow/.test(event.code)) buttons[(at + 1) % buttons.length].focus({ preventScroll: true });
      else if (["Enter", "Space"].includes(event.code) && at >= 0 && !event.repeat) buttons[at].click();
      else return;
      event.preventDefault();
      event.stopImmediatePropagation();
    }, true);
    return { draw, choose, choosing: () => choosing };
  }
