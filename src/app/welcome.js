  // src/app/welcome.js
  // L'arrivée d'une bestiole sauvage (D118) : la scène livrée (outils/welcome_scene.py) la montre qui rejoint Quinquin, puis, la première fois
  // pour son espèce, sa fiche. Elle passe par-dessus la carte comme par-dessus le combat ; le jeu ne bouge pas pendant ce temps.
  // profile.wild.welcomed : les espèces dont la fiche a été montrée.
  function createWelcome(profile, hour) {
    let scene = null;

    // Ses textes et ses portraits, avec les chiffres, les attaques et les décors que le jeu a déjà.
    function source() {
      const { cells, beasts } = takeData("welcome-scene"), { quinquin, scenes } = fightData();
      const data = Object.fromEntries(Object.entries(beasts).map(([code, own]) => {
        const { base, type } = BAG_SCREEN.stats[Number(code.slice(4))], { spells } = BAG_SCREEN.book.forms[code];
        return [code, { code, n: BAG_SCREEN.names[code], types: type, s: base, moves: spells.map(({ name, level, cost }) => [name, level, cost]), ...own }];
      }));
      return { data, cells, q: quinquin[1], day: scenes["sauvage/marais-jour"], night: scenes["sauvage/marais-nuit"], font: "" };
    }
    // one vient d'être recrutée. tool : 0 l'épuisette, 1 le filet, 2 la cage. Rend faux si cette espèce n'a pas de scène, sinon attend la fin.
    async function open(one, tool = 0) {
      const { welcomed } = profile.wild, repeat = welcomed.includes(one.code), time = hour();
      scene ??= createWelcomeScene(source());
      if (!repeat) welcomed.push(one.code);
      // demo : c'est nous qui disons si l'espèce est nouvelle ; la scène tiendrait sinon sa propre liste
      return scene.open(one, { demo: true, repeat, tool, full: !profile.team.includes(one.id), night: time >= WILD.dusk || time < WILD.dawn });
    }
    return { open, isOpen: () => !!scene?.isOpen() };
  }
