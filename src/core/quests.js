  // src/core/quests.js
  // Le moteur des quêtes (D59) : une fiche par quête, aucun code par quête. Une fiche dit qui la donne (giver), ce qu'il faut
  // avant (tool, after), ses étapes et sa récompense. Les fiches arrivent de l'assemblage (outils/quest_book.py) : les textes,
  // quantités et icônes viennent du zip de Rodolphe ; l'habitant, les étapes et les répliques, de src/core/quest_steps.json.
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
  // Peut-on la proposer : ni commencée ni finie, et l'une au moins de celles qu'il faut avant est finie.
  function questOpen(profile, id) {
    const { after } = QUESTS[id];
    return !profile.quests[id] && (!after || after.some((other) => questDone(profile, other)));
  }
  var questEquipped = (profile, id) => !QUESTS[id].tool || !!profile.tools[QUESTS[id].tool];

  // Une étape est-elle remplie ? Un genre d'étape de plus est une ligne de plus.
  var STEP_KINDS = {
    talk: () => true,
    bring: (profile, step) => step.needs.every(({ item, count }) => itemCount(profile, item) >= count)
  };
  var stepReady = (profile, step) => STEP_KINDS[step.kind](profile, step);

  // Ce que les quêtes en cours demandent encore : [{ quest, item, count, had, decor }].
  function questWants(profile) {
    return Object.keys(profile.quests).flatMap((id) => (questStep(profile, id)?.needs ?? []).map((need) => ({ ...need, quest: id, had: itemCount(profile, need.item) })));
  }
  // Ce que donne un décor coupé qu'une quête attend, à la place de son butin ; null s'il n'est pas attendu (D59).
  function questHarvest(profile, decor) {
    const want = questWants(profile).find((one) => one.decor === decor && one.had < one.count);
    return want ? [[want.item, 1]] : null;
  }
  // Ce qui peut surgir pendant la récolte : { of: [bestioles], chance }.
  var questSurprise = (profile, decor) => Object.keys(profile.quests).map((id) => questStep(profile, id)).find((step) => step?.surprise && step.needs.some((need) => need.decor === decor))?.surprise ?? null;

  var listed = (parts) => parts.length > 1 ? `${parts.slice(0, -1).join(", ")} et ${parts.at(-1)}` : parts.join("");
  // Les répliques nomment les quantités du zip : {liste}, tout ce qu'il faut ; {manque}, ce qui manque encore.
  function questLines(profile, lines, step) {
    const needs = step?.needs ?? [], name = (count, item) => `${count} ${count > 1 ? ITEMS[item].many ?? ITEMS[item].name : ITEMS[item].name}`.toLowerCase();
    const all = listed(needs.map(({ item, count }) => name(count, item)));
    const missing = listed(needs.map(({ item, count }) => [item, count - itemCount(profile, item)]).filter(([, count]) => count > 0).map(([item, count]) => name(count, item)));
    return lines.map((line) => line.replace("{liste}", all).replace("{manque}", missing));
  }

  // Finir une étape : elle prend ce qu'elle demandait ; la dernière donne la récompense, une seule fois.
  function advance(profile, id) {
    const quest = QUESTS[id], step = questStep(profile, id), next = (profile.quests[id]?.step ?? -1) + 1;
    for (const { item, count } of step?.needs ?? []) removeItem(profile, item, count);
    if (next < (quest.steps?.length ?? 0)) {
      profile.quests[id] = { step: next };
      return step ? {} : { ...grant(profile, quest.gift), started: quest.title };
    }
    profile.quests[id] = { done: profile.clock || 1 };
    return { ...grant(profile, quest.reward), finished: quest.title };
  }
  function grant(profile, gift = {}) {
    if (gift.tool) profile.tools[gift.tool] = true;
    if (gift.reputation) profile.reputation = Math.max(0, Math.min(100, profile.reputation + gift.reputation));
    return gift;
  }

  // Ce que cet habitant a de plus pressé à dire : une quête à rendre, puis une nouvelle, puis une en cours.
  function questOf(profile, who) {
    const running = Object.keys(profile.quests).filter((id) => questStep(profile, id) && (questStep(profile, id).who ?? QUESTS[id].giver) === who);
    const fresh = Object.keys(QUESTS).filter((id) => QUESTS[id].giver === who && questOpen(profile, id));
    const ready = running.find((id) => stepReady(profile, questStep(profile, id))), offered = fresh.find((id) => questEquipped(profile, id));
    if (ready) return { id: ready, state: "ready" };
    if (offered) return { id: offered, state: "offer" };
    if (running.length) return { id: running[0], state: "waiting" };
    return fresh.length ? { id: fresh[0], state: "unequipped" } : null;
  }
  // La bulle au-dessus de sa tête : il propose une quête, ou attend qu'on lui en rende une.
  var questCalls = (profile, who) => ["ready", "offer"].includes(questOf(profile, who)?.state);

  // Ce que dit l'habitant, et ce qui change quand il a fini de parler ; hint : une phrase de plus après ses répliques d'habitude.
  function questTalk(profile, who) {
    const found = questOf(profile, who), shop = who === "ginette" ? () => ({ shop: true }) : null;      // l'épicière ouvre son étal (D46)
    if (!found) return shop && { finish: shop };
    const quest = QUESTS[found.id], step = questStep(profile, found.id), finish = () => advance(profile, found.id);
    if (found.state === "ready") return { lines: questLines(profile, step.lines, step), finish };
    if (found.state === "offer") return { lines: questLines(profile, quest.ask, quest.steps?.[0]), finish };
    if (found.state === "waiting") return { lines: questLines(profile, step.waiting, step), finish: shop };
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
