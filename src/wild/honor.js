  // src/wild/honor.js
  // L'honneur pendant la rencontre (D124) : sa note et son rang, et le guide qui l'explique, à toucher pour l'ouvrir. Les mots et les couleurs
  // sont ceux de la livraison, l'habillage est dans src/page/tete.html ; les rangs viennent de son labo de combat (BAG_SCREEN.ranks).
  // L'honneur, c'est profile.wild.respect : recruit() le change (src/core/satchel.js), ici on ne fait que le montrer.
  function createHonor(panel, wild) {
    const guide = document.createElement("details"), ranks = BAG_SCREEN.ranks;
    guide.className = "honneur";
    guide.innerHTML = `<summary><strong></strong><span>Comprendre</span></summary>
      <div class="guide">
        <p>Ton honneur mesure ta réputation auprès des bestioles.
          Il part de <b>60 sur 100</b> si tu as adopté ta première bestiole, de <b>35</b> si tu l’as capturée.
          La confiance, elle, est propre à chaque bestiole.</p>
        <p><b>+2 à l’adoption.</b> Offre un aliment qui lui plaît. Si elle rejoint ta bande, elle commence avec 60 de confiance.</p>
        <p><b>−2 à la capture.</b> Une bestiole capturée commence avec 40 de confiance.
          Dès que tu essaies le filet, même si tu rates, tu ne peux plus l’adopter pendant cette rencontre.</p>
        <p>Seul un recrutement réussi change ton honneur, et seulement si tu n’as pas déjà cette espèce. Un doublon ne change rien.</p>
        <p><b>Les cinq rangs</b></p>
        <ol>${ranks.map((name, tier) => `<li><span>${tier * 20} à ${tier === 4 ? 100 : tier * 20 + 19}</span> ${name}</li>`).join("")}</ol>
        <p>Plus ton rang est élevé, plus les bestioles sont calmes en général.
          À humeur égale, avec son aliment préféré, une bestiole ordinaire qui avait 50 % de chances de te suivre passe à 55 % si tu gagnes un rang.</p>
        <button type="button">Retour à la rencontre</button>
      </div>`;
    const summary = guide.querySelector("summary"), rows = [...guide.querySelectorAll("li")];
    panel.querySelector(".choix-rencontre").before(guide);
    guide.addEventListener("toggle", () => {
      summary.lastElementChild.textContent = guide.open ? "Fermer" : "Comprendre";
      panel.scrollTop = guide.open ? guide.offsetTop - 8 : 0;
    });
    const fold = () => {
      guide.open = false;
    };
    guide.querySelector("button").addEventListener("click", () => {
      fold();
      summary.focus();
    });
    // Au clavier, Espace et Entrée ouvrent le guide : le jeu les prendrait pour son bouton d'action (src/app/ui.js).
    guide.addEventListener("keydown", (event) => {
      if (event.code === "Space" || event.code === "Enter") event.stopPropagation();
    });
    let shown, before = wild.respect;
    return {
      fold,
      isOpen: () => guide.open,
      // Une rencontre commence : le guide est fermé, et ce qu'elle changera se compte d'ici, au combat aussi.
      start() {
        before = wild.respect;
        fold();
      },
      change() {
        const gained = wild.respect - before;
        return gained ? ` Honneur ${gained > 0 ? "+" : "−"}${Math.abs(gained)}.` : "";
      },
      update() {
        if (shown === wild.respect) return;
        shown = wild.respect;
        const tier = tierOf(shown);
        summary.firstElementChild.textContent = `Honneur ${shown}/100 · ${ranks[tier]}`;
        rows.forEach((row, index) => row.setAttribute("aria-current", String(index === tier)));
      }
    };
  }
