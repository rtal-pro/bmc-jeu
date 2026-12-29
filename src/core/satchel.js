  // src/core/satchel.js
  // Le sac de Quinquin et tout ce que la partie retient de lui (D39) : ses outils, ses briques, ses missions, les décors
  // qu'il a cassés, le temps joué. Gardé dans le navigateur, sous une clé à part de l'heure (src/app/main.js).
  var SATCHEL_KEY = "bmc-jeu-sac-2", SLOT_MOST = 99, TEAM_MOST = 4;          // l'équipe : cinq, Chiconou compris
  // « -2 » : le prologue se joue, tout le monde recommence au réveil (D62) ; l'ancienne partie reste sous « bmc-jeu-sac », sans être lue.
  var STARTER_CODE = "BMC-003", GROUND_BAITS = ["sauce_samourai", "jeton_porte_bonheur"];   // ces appâts se posent au sol, jamais sur la ligne
  var TOOLS = ["rod", "net", "sickle"];
  var NUMBERS = 2;      // la numérotation des bestioles : jusqu'à 1, Silurne portait le 169, devenu celui de Bacôtin (D56)

  function newProfile() {
    return { numbers: NUMBERS, clock: 0, tools: { rod: true, net: false, sickle: false }, equipped: null, bait: "bouillette", bricks: 0, slots: [{ id: "bouillette", count: 1 }], bag: {}, towns: [1], caught: {}, offered: [], quests: {}, tracked: null, story: newStory(), reputation: REPUTATION_START, harvested: {}, stashes: {}, companion: { level: 5, xp: 0 }, wild: { gone: {}, adopted: [], team: [], seen: [], respect: 50 }, records: {}, seen: {} };
  }

  // Une sauvegarde relue : ce qui ne ressemble pas à un sac est laissé de côté, le reste est gardé.
  function readProfile(text) {
    const profile = newProfile();
    let saved = null;
    try {
      saved = JSON.parse(text ?? "null");
    } catch {
    }
    if (!saved || typeof saved !== "object") return profile;
    const count = (value) => Number.isFinite(value) && value > 0 ? Math.floor(value) : 0;
    const table = (value) => value && typeof value === "object" && !Array.isArray(value) ? value : {};
    profile.clock = count(saved.clock);
    profile.bricks = count(saved.bricks);
    for (const tool of TOOLS) profile.tools[tool] = !!table(saved.tools)[tool];
    if (Array.isArray(saved.slots)) profile.slots = [];
    if (profile.tools[saved.equipped]) profile.equipped = saved.equipped;
    if (saved.bag) profile.bait = ITEMS[saved.bait]?.kind === "appat" ? saved.bait : null;      // ce qu'il a mis sur sa ligne
    if (Array.isArray(table(saved.bag).bag)) profile.bag = saved.bag;
    if (Array.isArray(saved.towns)) profile.towns = saved.towns.filter(Number.isInteger);
    for (const slot of Array.isArray(saved.slots) ? saved.slots : []) {
      if (!ITEMS[slot?.id] || ITEMS[slot.id].tool || !count(slot.count)) continue;
      for (const [id, number] of worth([[slot.id, count(slot.count)]])) addItem(profile, id, number);
    }
    for (const [cell, until] of Object.entries(table(saved.harvested))) if (Number.isFinite(until)) profile.harvested[cell] = until;
    for (const name of ["records", "seen", "stashes", "caught"]) profile[name] = { ...table(saved[name]) };
    profile.quests = readQuests(table(saved.quests), table(saved.errands));
    profile.story = readStory(saved.story);
    if (Array.isArray(saved.offered)) profile.offered = saved.offered.filter((id) => QUESTS[id]);
    if (profile.quests[saved.tracked]) profile.tracked = saved.tracked;
    if (Number.isFinite(saved.reputation)) profile.reputation = Math.max(0, Math.min(100, saved.reputation));
    const wild = saved.numbers === NUMBERS ? table(saved.wild) : JSON.parse(JSON.stringify(table(saved.wild)).replaceAll('"BMC-169"', '"BMC-190"'));
    profile.wild = { gone: { ...table(wild.gone) }, adopted: (Array.isArray(wild.adopted) ? wild.adopted : []).filter((one) => typeof one?.code === "string"),
      respect: Number.isFinite(wild.respect) ? Math.max(0, Math.min(100, wild.respect)) : 50 };
    profile.wild.seen = (Array.isArray(wild.seen) ? wild.seen : []).filter((code) => typeof code === "string");
    const recruits = [...new Set(profile.wild.adopted.map((one) => one.code))];
    profile.wild.team = (Array.isArray(wild.team) ? wild.team.filter((code) => recruits.includes(code)) : recruits).slice(0, TEAM_MOST);
    const companion = table(saved.companion);
    if (count(companion.level)) profile.companion = { level: Math.min(50, count(companion.level)), xp: count(companion.xp), hurt: companion.hurt };
    if (companion.plus && typeof companion.plus === "object") profile.companion.plus = companion.plus;
    if (Number.isFinite(companion.trust)) profile.companion.trust = companion.trust;
    for (const key of ["spells", "ailments", "fresh"]) if (Array.isArray(companion[key])) profile.companion[key] = companion[key];
    if (/^BMC-\d{3}$/.test(companion.code)) profile.companion.code = companion.code;
    profile.wild.order = (Array.isArray(wild.order) ? wild.order : [wild.lead]).filter((code) => typeof code === "string");
    return profile;
  }

  // La Forme hors du combat (D47), en pour cent : elle garde ses coups et se repose toute seule, en une demi-journée du jeu.
  // K.-O., elle ne se bat plus avant d'en avoir retrouvé un quart.
  var REST = GAME_DAY / 2, BACK_UP = 25;
  var starterOf = (profile) => profile.companion.code ?? STARTER_CODE;       // Chiconou, ou ce qu'il est devenu (D48)
  var recordOf = (profile, code) => code === starterOf(profile) ? profile.companion : profile.wild.adopted.find((one) => one.code === code);
  function healthOf(profile, code) {
    const hurt = recordOf(profile, code)?.hurt;
    if (!Number.isFinite(hurt?.left) || !Number.isFinite(hurt.at)) return 100;
    const health = Math.min(100, hurt.left + 100 * Math.max(0, profile.clock - hurt.at) / REST);
    return hurt.down && health < BACK_UP ? 0 : health;
  }
  function setHealth(profile, code, health) {
    const one = recordOf(profile, code);
    if (!one) return;
    if (health >= 100) delete one.hurt;
    else one.hurt = { left: Math.max(0, health), at: profile.clock, down: health <= 0 };
  }
  // Ses quatre sorts, par leur rang dans le grimoire, et les maux qui durent (D51) : ils passent quand sa Forme est revenue.
  var spellsOf = (profile, code) => (recordOf(profile, code)?.spells ?? []).filter(Number.isInteger);
  var ailmentsOf = (profile, code) => healthOf(profile, code) < 100 ? recordOf(profile, code)?.ailments ?? [] : [];
  function setAilments(profile, code, names) {
    const one = recordOf(profile, code);
    if (!one) return;
    if (names.length) one.ailments = names;
    else delete one.ailments;
  }
  // Ce que les objets reçus lui ont apporté pour toujours (D49, src/core/training.json) : { patate: 2, … }, en points.
  var grownOf = (profile, code) => Object.fromEntries(Object.entries(recordOf(profile, code)?.plus ?? {}).filter(([, points]) => Number.isFinite(points) && points > 0));
  function grow(fighter, plus) {
    for (const [stat, points] of Object.entries(plus)) {
      fighter[stat] += points;
      if (`${stat}Max` in fighter) fighter[`${stat}Max`] += points;
    }
    return fighter;
  }
  // L'équipe dans l'ordre choisi (D48) : la première ouvre le combat, les nouvelles se rangent à la fin.
  function teamOf(profile) {
    const { team, order = [] } = profile.wild, rank = (code) => order.includes(code) ? order.indexOf(code) : Infinity;
    const all = [...hasCompanion(profile) ? [starterOf(profile)] : [], ...team];
    return all.sort((one, other) => rank(one) === rank(other) ? 0 : rank(one) - rank(other));
  }
  // Une bestiole évolue (D48, règles de la V18) : c'est la même, avec son niveau, son XP, sa confiance, ses coups et sa place.
  function evolve(profile, from, to) {
    const { wild } = profile, one = recordOf(profile, from), swap = (code) => code === from ? to : code;
    if (!one || recordOf(profile, to)) return false;
    one.code = to;
    wild.team = wild.team.map(swap);
    wild.order = (wild.order ?? []).map(swap);
    if (!wild.seen.includes(to)) wild.seen.push(to);
    return true;
  }

  // Une bestiole de plus (D45, règles de la V18) : au niveau de Chiconou, dans l'équipe tant qu'il y a de la place.
  function recruit(profile, code, caught = false) {
    const { wild } = profile, known = wild.adopted.some((one) => one.code === code);
    wild.adopted.push({ code, trust: caught ? 40 : 60, caught, level: profile.companion.level, xp: 0 });
    if (!known) wild.respect = Math.max(0, Math.min(100, wild.respect + (caught ? -2 : 2)));
    if (known || wild.team.length >= TEAM_MOST) return "file au Refuge";
    wild.team.push(code);
    return "rejoint ton équipe";
  }

  var itemCount = (profile, id) => profile.slots.reduce((total, slot) => total + (slot.id === id ? slot.count : 0), 0);

  // Combien d'exemplaires d'un objet tiennent encore : 99, un seul de ce qui se garde toujours (ses règles, D44).
  function roomFor(profile, id) {
    if (id === "brick") return Infinity;
    return (["appat", "capture", "bricole"].includes(ITEMS[id].kind) ? 1 : SLOT_MOST) - itemCount(profile, id);
  }
  // Son sac ne connaît que ses 42 objets : le reste d'un butin (planches, clous…) vaut des briques. Une plante (plant, D70) et un
  // objet de quête (quest, src/core/items.js) restent des objets.
  function worth(found) {
    const kept = found.filter(([id]) => id === "brick" || ITEMS[id].kind || ITEMS[id].plant || ITEMS[id].quest);
    const value = found.filter((one) => !kept.includes(one)).reduce((total, [id, count]) => total + count * (ITEMS[id].price ?? 0), 0);
    return value ? [...kept, ["brick", Math.ceil(value / 3)]] : kept;
  }

  // Range un objet ; rend ce qui a tenu.
  function addItem(profile, id, count = 1) {
    if (id === "brick") {
      profile.bricks += count;
      return count;
    }
    const taken = Math.min(count, roomFor(profile, id));
    const slot = profile.slots.find((one) => one.id === id);
    if (slot) slot.count += taken;
    else if (taken) profile.slots.push({ id, count: taken });
    return taken;
  }

  // Une petite bête prise au filet repart ; la partie s'en souvient.
  function release(profile, id) {
    profile.caught[id] = (profile.caught[id] ?? 0) + 1;
    return `${ITEMS[id].name} : pris au filet, puis relâché.`;
  }

  function removeItem(profile, id, count = 1) {
    if (itemCount(profile, id) < count) return false;
    let left = count;
    for (let i = profile.slots.length - 1; i >= 0 && left; i--) {
      const slot = profile.slots[i];
      if (slot.id !== id) continue;
      const removed = Math.min(left, slot.count);
      slot.count -= removed;
      left -= removed;
      if (!slot.count) profile.slots.splice(i, 1);
    }
    return true;
  }
