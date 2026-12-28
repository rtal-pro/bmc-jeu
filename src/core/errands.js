  // src/core/errands.js
  // Les dons d'outils (D39) : le père donne l'épuisette ; Solange, la soigneuse, confie sa serpe pour qu'on lui rapporte
  // des plantes, puis paie la cueillette. Une étape rend ce que dit l'habitant (ses répliques d'habitude sinon) et ce qui
  // change quand il a fini de parler. profile.errands[<habitant>] : l'étape où l'on en est.
  var SOLANGE_WANTS = [["meadowsweet", 3], ["loosestrife", 3]];
  var ERRANDS = {
    "papa": [
      { lines: [
          "« Ah, Quinquin ! T’as t’canne ? Bien. Aujourd’hui, j’te donne autre chose. »",
          "« M’vieille épuisette. Al a pris pus d’bestioles qu’ti t’as d’cheveux. »",
          "« Reste appuyé pour avancer à pas d’loup, et lâche pour abattre l’filet. Et pour l’canne : dès qu’l’bouchon y plonge, tire ! »",
          "« Ch’manche, y casse chés vieux cageots, aussi. Un pêcheur, y jette rien : y récupère. »",
          "« Et passe donc vir Solange, au refuge d’chés oiseaux. Al cherche quéqu’un pour chés plantes. »"
        ],
        give: { tool: "net" } }
    ],
    "solange": [
      { lines: [
          "« Quinquin ! Tu tombes bien. J’ai des oiseaux qui font d’la fièvre. »",
          "« Y m’faut trois reines-des-prés, chés blanches, et trois salicaires, chés pourpres. Al poussent au bord d’l’iau. »",
          "« Prinds m’serpe. Reste appuyé pour couper large, mais touche point à chés roseaux où y a un nid ! »"
        ],
        give: { tool: "sickle" } },
      { needs: SOLANGE_WANTS,
        waiting: ["« Trois reines-des-prés, trois salicaires. Chés blanches et chés pourpres, au bord d’l’iau. »"],
        lines: [
          "« Oh, qu’al sont belles ! Mes oiseaux y vont dormir tranquilles, à ch’soir. »",
          "« Garde l’serpe, al est à ti. Et tiens, pour t’peine. »"
        ],
        give: { items: [["brick", 40], ["gaufre_lilloise", 2]] } }
    ]
  };

  var errandStep = (profile, id) => ERRANDS[id]?.[profile.errands[id] ?? 0] ?? null;
  var errandReady = (profile, step) => (step.needs ?? []).every(([id, count]) => itemCount(profile, id) >= count);
  // Un habitant a-t-il quelque chose à dire de neuf ? (la bulle au-dessus de sa tête)
  function errandCalls(profile, id) {
    const step = errandStep(profile, id);
    return !!step && errandReady(profile, step);
  }

  // Ce que dit l'habitant, et ce qu'il donne à la fin (null : ses répliques d'habitude).
  function errandTalk(profile, id) {
    const step = errandStep(profile, id);
    if (!step) return id === "ginette" ? { finish: () => ({ shop: true }) } : null;      // l'épicière ouvre son étal (D46)
    if (!errandReady(profile, step)) return { lines: step.waiting, finish: null };
    return {
      lines: step.lines,
      finish: () => {
        profile.errands[id] = (profile.errands[id] ?? 0) + 1;
        for (const [needed, count] of step.needs ?? []) removeItem(profile, needed, count);
        if (step.give.tool) profile.tools[step.give.tool] = true;
        return step.give;
      }
    };
  }
