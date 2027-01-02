  // src/core/quests.js
  // Le moteur des quêtes (D59) : une fiche par quête, aucun code par quête. Une fiche dit qui la donne (giver), ce qu'il faut
  // avant (tool, after), ses étapes et sa récompense. Les fiches arrivent de l'assemblage (outils/quest_book.py) : les textes,
  // quantités et icônes viennent du zip de Rodolphe ; l'habitant, les étapes et les répliques, de levels/<zone>/quests.json.
  // Une étape par objectif du journal (D60) ; celles de STEPS_ALONE passent toutes seules, les autres en parlant à l'habitant.
  // profile.quests[<quête>] : { step } en cours, { done } finie (l'heure de la partie) ; absente, jamais proposée.
  var QUEST_BOOK = (() => {
    try {
      const block = document.getElementById("quest-data");
      if (block) return JSON.parse(block.textContent);
    } catch {
      // pas de page : le rejeu
    }
    return { quests: {} };
  })();
  var QUESTS = QUEST_BOOK.quests;
  var REPUTATION_START = 50;                    // celle du village, de 0 à 100 ; le respect des bestioles est à part (profile.wild)

  var questStep = (profile, id) => QUESTS[id]?.steps?.[profile.quests[id]?.step] ?? null;
  var questDone = (profile, id) => !!profile.quests[id]?.done;
  // Peut-on la proposer : ni commencée ni finie, assez d'honneur (honor, D126), et l'une au moins de celles qu'il faut avant est finie.
  function questOpen(profile, id) {
    const { after, honor = 0 } = QUESTS[id];
    return !profile.quests[id] && profile.wild.respect >= honor && (!after || after.some((other) => questDone(profile, other)));
  }
  var questEquipped = (profile, id) => !QUESTS[id].tool || !!profile.tools[QUESTS[id].tool];

  var stepGathered = (profile, step) => (step?.needs ?? []).every(({ item, count }) => itemCount(profile, item) >= count);
  // L'indice à suivre, une fois coupé ce que l'étape demande aussi (D72).
  var questClue = (profile, id) => { const step = questStep(profile, id); return stepGathered(profile, step) ? step?.clues?.[profile.quests[id].clue ?? 0] ?? null : null; };
  // La bestiole d'une quête, tant que rien n'est réglé avec elle (D72) ; settled : comment ça s'est réglé.
  var questBeast = (profile, id) => questStep(profile, id)?.kind === "settle" && !profile.quests[id].settled ? questStep(profile, id) : null;

  // Les lueurs d'une étape qui restent à trouver (D126, src/app/quest_hunt.js).
  var lightsLeft = (profile, id) => questStep(profile, id).lights.filter((light, rank) => !profile.quests[id].lights?.includes(rank));

  // Une étape est-elle remplie ? Un genre d'étape de plus est une ligne de plus.
  var STEP_KINDS = {
    talk: () => true,
    note: () => true,                                                                      // une précision du journal : rien à faire (D63)
    accept: () => true,                                                                    // accepter un duel (D64)
    duel: () => true,
    haul: (profile, step, near, one) => !!one?.hauled,                                     // remonter un objet au bout de la ligne (D67)
    trail: (profile, step, near, one) => (one?.clue ?? 0) >= step.clues.length && stepGathered(profile, step),      // suivre des indices, l'un après l'autre
    settle: (profile, step, near, one) => !!one?.settled && stepGathered(profile, step),   // régler son affaire à une bestiole, puis rapporter (src/app/quest_beast.js)
    dig: () => false,                                                                      // elle se finit sur place (src/app/quest_talk.js)
    fish: (profile, step, near, one) => step.fish.every(({ code }) => one?.fished?.includes(code)),      // pêcher ces bestioles, gardées ou non
    reach: (profile, step, near) => !!near?.(step.near),                                  // arriver près d'un de ces décors
    lights: (profile, step, near, one) => step.lights.every((light, rank) => one?.lights?.includes(rank)),      // trouver des lueurs (D126)
    approach: () => true,                                                                  // l'heure se vérifie en lui parlant, puis la scène décide (D126)
    gather: stepGathered,
    bring: (profile, step) => stepGathered(profile, step)
  };
  var STEPS_ALONE = ["reach", "gather", "fish", "haul", "trail", "lights"];
  var stepReady = (profile, step, near, one) => STEP_KINDS[step.kind](profile, step, near, one);
  // Les étapes qui passent toutes seules : rend les quêtes qui viennent d'avancer.
  function advanceAlone(profile, near) {
    return Object.keys(profile.quests).filter((id) => {
      const step = questStep(profile, id);
      if (!STEPS_ALONE.includes(step?.kind) || !stepReady(profile, step, near, profile.quests[id])) return false;
      advance(profile, id);
      return true;
    });
  }

  // La quête suivie (D60) : celle que l'écran rappelle. La dernière acceptée, sauf si le joueur en choisit une autre au journal.
  function trackedQuest(profile) {
    if (!questStep(profile, profile.tracked)) profile.tracked = Object.keys(profile.quests).findLast((id) => questStep(profile, id)) ?? null;
    return profile.tracked;
  }
  // L'objectif en cours ; sur une piste, l'indice à suivre ; devant des lueurs, la prochaine.
  var questObjective = (profile, id) => questClue(profile, id)?.text ?? (questStep(profile, id)?.lights ? lightsLeft(profile, id)[0]?.text : null) ?? QUESTS[id].objectives[profile.quests[id].step];
  // L'objet qu'une quête fait remonter là où l'on pêche : { id, item } (D67).
  function questHaul(profile, x, y) {
    const id = Object.keys(profile.quests).find((one) => {
      const step = questStep(profile, one);
      return step?.kind === "haul" && !profile.quests[one].hauled && Math.hypot(x - step.x, y - step.y) <= step.around;
    });
    return id ? { id, item: questStep(profile, id).item } : null;
  }
  var questNeeds = (profile, id) => (questStep(profile, id)?.needs ?? QUESTS[id].steps?.find((step) => step.needs)?.needs ?? []);

  // Une bestiole vient d'être pêchée : rend les quêtes qui l'attendaient (D63). profile.quests[<quête>].fished : celles déjà prises.
  function questFished(profile, code) {
    return Object.keys(profile.quests).filter((id) => {
      const one = profile.quests[id];
      if (!questStep(profile, id)?.fish?.some((fish) => fish.code === code) || one.fished?.includes(code)) return false;
      one.fished = [...one.fished ?? [], code];
      return true;
    });
  }
  // Ce que l'étape en cours fait chercher (D68) : [{ decor | item | who | beast, name, had, count }] ; sans count, rien à compter.
  // L'image vient de src/app/quest_icons.js.
  function questTargets(profile, id) {
    const step = questStep(profile, id), one = profile.quests[id];
    if (!step) return [];
    if (step.fish) return step.fish.map(({ code, name }) => ({ beast: code, name, had: one.fished?.includes(code) ? 1 : 0, count: 1 }));
    if (step.kind === "gather" || step.kind === "trail" && !stepGathered(profile, step)) return step.needs.map(({ item, decor, count }) => ({ decor, name: count > 1 ? ITEMS[item].many ?? ITEMS[item].name : ITEMS[item].name, had: Math.min(count, itemCount(profile, item)), count }));
    if (step.kind === "reach") return step.near.map((decor) => ({ decor, name: Object.values(ITEMS).find((item) => item.picture === decor)?.many ?? "" }));
    if (step.kind === "haul") return [{ item: step.item, name: ITEMS[step.item].name }];
    if (step.kind === "trail") return [{ ...step.sign ?? { item: "bottle" }, name: "Indices", had: one.clue ?? 0, count: step.clues.length }];
    if (step.kind === "lights") return [{ ...step.sign, name: "Traces", had: one.lights?.length ?? 0, count: step.lights.length }];
    if (questBeast(profile, id)) return [{ beast: step.beast.code, name: step.beast.name }];
    if (step.kind === "dig") return [{ decor: step.decor, name: "Le coffre" }];
    return [{ who: step.who ?? QUESTS[id].giver, name: "" }];                              // quelqu'un à voir ; l'écran connaît son nom
  }

  // Ce que les quêtes en cours demandent encore : [{ quest, item, count, had, decor }].
  function questWants(profile) {
    return Object.keys(profile.quests).flatMap((id) => (questStep(profile, id)?.needs ?? []).map((need) => ({ ...need, quest: id, had: itemCount(profile, need.item) })));
  }
  // Ce qui peut surgir pendant la récolte : { of: [bestioles], chance }.
  var questSurprise = (profile, decor) => Object.keys(profile.quests).map((id) => questStep(profile, id)).find((step) => step?.surprise && step.needs.some((need) => need.decor === decor))?.surprise ?? null;

  var listed = (parts) => parts.length > 1 ? `${parts.slice(0, -1).join(", ")} et ${parts.at(-1)}` : parts.join("");
  // Les répliques nomment les quantités du zip : {liste}, tout ce qu'il faut ; {manque}, ce qui manque encore.
  function questLines(profile, lines, needs = []) {
    const name = (count, item) => `${count} ${count > 1 ? ITEMS[item].many ?? ITEMS[item].name : ITEMS[item].name}`.toLowerCase();
    const all = listed(needs.map(({ item, count }) => name(count, item)));
    const missing = listed(needs.map(({ item, count }) => [item, count - itemCount(profile, item)]).filter(([, count]) => count > 0).map(([item, count]) => name(count, item)));
    return lines.map((line) => line.replace("{liste}", all).replace("{manque}", missing));
  }

  // Le duel d'une quête (D64) : { foe, place, team: [{ code, name, level }], won, lost }.
  // stronger : ce que son équipe gagne en niveaux pour la revanche.
  function questDuel(id, profile = null) {
    const duel = QUESTS[id].steps?.find((step) => step.kind === "duel"), more = profile && questDone(profile, id) ? QUESTS[id].stronger ?? 0 : 0;
    return duel ? { ...duel, team: duel.team.map((one) => ({ ...one, level: one.level + more })) } : null;
  }
  // Il l'a gagné : rend ce que la quête donne ; une revanche ne donne que l'expérience du combat.
  var questBeaten = (profile, id) => questStep(profile, id)?.kind === "duel" ? advance(profile, id) : {};

  // Finir une étape : elle prend ce qu'elle demandait ; la dernière donne la récompense, une seule fois.
  function advance(profile, id, follow = false) {
    const quest = QUESTS[id], step = questStep(profile, id);
    let next = (profile.quests[id]?.step ?? -1) + 1;
    while (quest.steps?.[next]?.kind === "note") next++;
    if (["bring", "settle"].includes(step?.kind)) for (const { item, count } of step.needs) removeItem(profile, item, count);
    if (next < (quest.steps?.length ?? 0)) {
      profile.quests[id] = { step: next };
      if (step) return {};
      if (!trackedQuest(profile) || follow) profile.tracked = id;             // elle ne prend pas la place de celle qu'on suit (D69)
      return { ...grant(profile, quest.gift), started: quest.title };
    }
    const reputation = step?.reputation?.[profile.quests[id].settled] ?? quest.reward.reputation;      // selon ce qu'il a choisi (D72)
    profile.quests[id] = { done: profile.clock || 1 };
    return { ...grant(profile, { ...quest.reward, reputation }), finished: quest.title };
  }
  function grant(profile, gift = {}) {
    if (gift.tool) profile.tools[gift.tool] = true;
    if (gift.reputation) profile.reputation = Math.max(0, Math.min(100, profile.reputation + gift.reputation));
    // Au sac tout de suite, et enregistré avec la quête (D76) ; [id, combien, combien y sont entrés], pour ce que l'écran en montre.
    return gift.items ? { ...gift, items: gift.items.map(([id, count]) => [id, count, addItem(profile, id, count)]) } : gift;
  }

  // Ce que cet habitant a de plus pressé à dire : une quête à rendre, puis une nouvelle, puis une en cours.
  function questOf(profile, who) {
    if (!profile.story.given) return null;            // le village attend la fin du prologue (D62)
    const running = Object.keys(profile.quests).filter((id) => questStep(profile, id) && (questStep(profile, id).who ?? QUESTS[id].giver) === who);
    // La moins récemment proposée d'abord : en refuser une n'empêche pas les autres (D72).
    const fresh = Object.keys(QUESTS).filter((id) => QUESTS[id].giver === who && questOpen(profile, id)).sort((one, other) => profile.offered.indexOf(one) - profile.offered.indexOf(other));
    const ready = running.find((id) => !STEPS_ALONE.includes(questStep(profile, id).kind) && stepReady(profile, questStep(profile, id), null, profile.quests[id])), offered = fresh.find((id) => questEquipped(profile, id));
    if (ready) return { id: ready, state: "ready" };
    if (offered) return { id: offered, state: "offer" };
    if (running.length) return { id: running[0], state: "waiting" };
    return fresh.length ? { id: fresh[0], state: "unequipped" } : null;
  }
  // La bulle au-dessus de sa tête : il propose une quête, ou attend qu'on lui en rende une.
  var questCalls = (profile, who) => ["ready", "offer"].includes(questOf(profile, who)?.state);

  var openShop = () => ({ shop: true });      // ce qui suit les répliques de l'épicière quand aucune quête ne l'attend (D46)
  // Ce que dit l'habitant, et ce qui change quand il a fini de parler ; hint : une phrase de plus après ses répliques d'habitude.
  function questTalk(profile, who, hour) {
    const found = questOf(profile, who), shop = LEVEL.residents.some((one) => one.id === who && one.role === "grocer") && profile.story.given ? openShop : null;      // l'épicière ouvre son étal (D46)
    if (!found) {
      const beaten = Object.keys(QUESTS).find((id) => QUESTS[id].giver === who && questDone(profile, id) && questDuel(id));
      if (beaten && QUESTS[beaten].again) return { lines: QUESTS[beaten].again, finish: () => ({ duel: beaten }) };
      const news = Object.keys(QUESTS).filter((id) => questDone(profile, id)).flatMap((id) => QUESTS[id].later?.[who] ?? []);      // ce qu'on dit au village d'une quête finie
      return news.length ? { hint: news, finish: shop } : shop && { finish: shop };
    }
    const quest = QUESTS[found.id], step = questStep(profile, found.id), finish = () => advance(profile, found.id);
    if (found.state === "ready" && ["accept", "duel"].includes(step.kind)) return { lines: step.lines, finish: () => ({ duel: found.id }) };
    if (found.state === "ready" && step.kind === "approach")
      return hour >= step.hours[0] && hour < step.hours[1] ? { lines: step.lines, finish: () => ({ approach: found.id }) } : { lines: step.early };
    if (found.state === "ready") return { lines: questLines(profile, step.lines ?? step.done[profile.quests[found.id].settled], step.needs), finish };
    if (found.state === "offer") return { lines: questLines(profile, quest.ask, quest.steps?.find((one) => one.needs)?.needs), finish: quest.steps ? () => ({ proposed: found.id }) : finish };
    if (found.state === "waiting" && step.lights) return { lines: [questObjective(profile, found.id)] };
    if (found.state === "waiting") return { lines: step.waiting && stepGathered(profile, step) ? step.waiting : questLines(profile, quest.waiting, questNeeds(profile, found.id)), finish: shop };
    return { hint: quest.unequipped, finish: shop };
  }

  // Les parties d'avant le moteur (D39) : les missions de Papa et de Solange, là où elles en étaient.
  function oldErrands(errands) {
    const quests = {};
    if (errands.papa >= 1) quests["don-papa"] = { done: 1 };
    if (errands.solange >= 2) quests["don-solange"] = { done: 1 };
    else if (errands.solange === 1) quests["don-solange"] = { step: 0 };
    return quests;
  }
  function readQuests(saved, errands) {
    const kept = Object.entries(saved).filter(([id, one]) => QUESTS[id] && (one?.done > 0 || QUESTS[id].steps?.[one?.step]));
    return { ...oldErrands(errands), ...Object.fromEntries(kept) };
  }
