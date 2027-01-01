  // src/core/satchel.js
  // Le sac de Quinquin et tout ce que la partie retient de lui (D39) : ses outils, ses briques, ses missions, les décors
  // qu'il a cassés, le temps joué. Gardé dans le navigateur, sous une clé à part de l'heure (src/app/main.js).
  var SATCHEL_KEY = "bmc-jeu-sac-2", SLOT_MOST = 99, TEAM_MOST = 6;      // six dans l'équipe, le starter compte comme les autres (D77)
  var STARTER_LEVEL = 3;      // au départ d'une partie (D96)
  // « -2 » : le prologue se joue, tout le monde recommence au réveil (D62) ; l'ancienne partie reste sous « bmc-jeu-sac », sans être lue.
  var STARTER_CODE = "BMC-003", GROUND_BAITS = ["sauce_samourai", "jeton_porte_bonheur"];   // ces appâts se posent au sol, jamais sur la ligne
  var TOOLS = ["rod", "net", "sickle"];
  var NUMBERS = 2;      // la numérotation des bestioles : jusqu'à 1, Silurne portait le 169, devenu celui de Bacôtin (D56)

  function newProfile() {
    const profile = { numbers: NUMBERS, clock: 0, tools: { rod: true, net: false, sickle: false }, equipped: null, bait: "bouillette", bricks: 0, slots: [{ id: "bouillette", count: 1 }], bag: {}, towns: [1], caught: {}, offered: [], quests: {}, tracked: null, story: newStory(), reputation: REPUTATION_START, harvested: {}, stashes: {}, creatures: [], team: [], starter: null, wild: { gone: {}, seen: [], welcomed: [], respect: 50 }, records: {}, seen: {} };
    welcomeStarter(profile, STARTER_CODE, 60);
    return profile;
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
    profile.wild = { gone: { ...table(wild.gone) }, respect: Number.isFinite(wild.respect) ? Math.max(0, Math.min(100, wild.respect)) : 50 };
    profile.wild.seen = (Array.isArray(wild.seen) ? wild.seen : []).filter((code) => typeof code === "string");
    const { creatures, team, starter } = Array.isArray(saved.creatures) ? saved : oldCreatures(saved, wild, !!profile.story.way);
    profile.creatures = creatures.map(readCreature).filter(Boolean);
    profile.wild.welcomed = Array.isArray(wild.welcomed) ? wild.welcomed : [...new Set(profile.creatures.map((one) => one.code))];      // (D118)
    profile.team = [...new Set(Array.isArray(team) ? team : [])].filter((id) => recordOf(profile, id)).slice(0, TEAM_MOST);
    profile.starter = recordOf(profile, starter)?.id ?? null;
    if (profile.story.way && !profile.starter) welcomeStarter(profile, STARTER_CODE, 60);
    if (!profile.team.length) profile.team = profile.creatures.slice(0, 1).map((one) => one.id);
    return profile;
  }

  // Les bestioles de Quinquin (D77) : une seule liste, chacune sa fiche et son numéro à elle ({ id, code, level, xp, trust, … }), le starter
  // comme les autres. profile.team : les numéros de celles qui l'accompagnent, dans l'ordre ; les autres sont au refuge.
  var recordOf = (profile, id) => profile.creatures.find((one) => one.id === id);
  var starterOf = (profile) => recordOf(profile, profile.starter);
  var teamOf = (profile) => [...profile.team];
  var leaderOf = (profile) => recordOf(profile, profile.team.find((id) => healthOf(profile, id)) ?? profile.team[0]);      // la première debout
  function welcome(profile, code, news) {
    const one = { id: 1 + Math.max(0, ...profile.creatures.map((other) => other.id)), code, xp: 0, ...news };
    profile.creatures.push(one);
    if (profile.team.length < TEAM_MOST) profile.team.push(one.id);
    return one;
  }
  function welcomeStarter(profile, code, trust) {
    const { id } = welcome(profile, code, { level: STARTER_LEVEL, trust });
    profile.starter = id;
    profile.team = [id, ...profile.team.filter((one) => one !== id)].slice(0, TEAM_MOST);
  }
  // Équipe pleine : la nouvelle prend la place d'une autre, qui part au refuge.
  function swapIn(profile, id, leaving) {
    profile.team = profile.team.map((one) => one === leaving ? id : one);
  }
  function readCreature(one) {
    if (!Number.isInteger(one?.id) || !/^BMC-\d{3}$/.test(one.code)) return null;
    const whole = (value, least) => Number.isFinite(value) ? Math.max(least, Math.floor(value)) : least;
    const made = { id: one.id, code: one.code, level: Math.min(50, whole(one.level, 1)), xp: whole(one.xp, 0), trust: Number.isFinite(one.trust) ? one.trust : 50, caught: !!one.caught };
    for (const key of ["hurt", "plus"]) if (one[key] && typeof one[key] === "object") made[key] = one[key];
    for (const key of ["spells", "ailments", "fresh"]) if (Array.isArray(one[key])) made[key] = one[key];
    return made;
  }
  // Une partie d'avant D77 : le starter à part, les recrues dans wild.adopted, l'équipe par espèce. Les doubles, gardés mais invisibles, reviennent.
  function oldCreatures(saved, wild, met) {
    const first = { level: STARTER_LEVEL, ...saved.companion }, code = first.code ?? STARTER_CODE;
    const trust = saved.bag?.mon?.[Number(code.slice(4))]?.cf ?? first.trust;
    const creatures = [{ ...first, code, trust }, ...Array.isArray(wild.adopted) ? wild.adopted : []].map((one, index) => ({ ...one, id: index + 1 }));
    const order = Array.isArray(wild.order) ? wild.order : [], rank = (one) => order.includes(one.code) ? order.indexOf(one.code) : Infinity;
    const codes = Array.isArray(wild.team) ? wild.team : [];
    const team = [creatures[0], ...codes.map((name) => creatures.find((one) => one.id > 1 && one.code === name)).filter(Boolean)];
    team.sort((one, other) => rank(one) === rank(other) ? 0 : rank(one) - rank(other));
    return { creatures: met ? creatures : creatures.slice(1), team: team.map((one) => one.id), starter: 1 };
  }

  // La Forme hors du combat (D47), en pour cent : elle garde ses coups et se repose toute seule, en une demi-journée du jeu.
  // K.-O., elle ne se bat plus avant d'en avoir retrouvé un quart.
  var REST = GAME_DAY / 2, BACK_UP = 25;
  function healthOf(profile, id) {
    const hurt = recordOf(profile, id)?.hurt;
    if (!Number.isFinite(hurt?.left) || !Number.isFinite(hurt.at)) return 100;
    const health = Math.min(100, hurt.left + 100 * Math.max(0, profile.clock - hurt.at) / REST);
    return hurt.down && health < BACK_UP ? 0 : health;
  }
  function setHealth(profile, id, health) {
    const one = recordOf(profile, id);
    if (!one) return;
    if (health >= 100) delete one.hurt;
    else one.hurt = { left: Math.max(0, health), at: profile.clock, down: health <= 0 };
  }
  // Ses quatre sorts, par leur rang dans le grimoire, et les maux qui durent (D51) : ils passent quand sa Forme est revenue.
  var spellsOf = (profile, id) => (recordOf(profile, id)?.spells ?? []).filter(Number.isInteger);
  var ailmentsOf = (profile, id) => healthOf(profile, id) < 100 ? recordOf(profile, id)?.ailments ?? [] : [];
  function setAilments(profile, id, names) {
    const one = recordOf(profile, id);
    if (!one) return;
    if (names.length) one.ailments = names;
    else delete one.ailments;
  }
  // Toute l'équipe en pleine forme : avant un duel (D64, D112).
  function healTeam(profile) {
    for (const id of profile.team) {
      setHealth(profile, id, 100);
      setAilments(profile, id, []);
    }
  }
  // Ce que les objets reçus lui ont apporté pour toujours (D49, src/core/training.json) : { patate: 2, … }, en points.
  var grownOf = (profile, id) => Object.fromEntries(Object.entries(recordOf(profile, id)?.plus ?? {}).filter(([, points]) => Number.isFinite(points) && points > 0));
  function grow(fighter, plus) {
    for (const [stat, points] of Object.entries(plus)) {
      fighter[stat] += points;
      if (`${stat}Max` in fighter) fighter[`${stat}Max`] += points;
    }
    return fighter;
  }
  // Une bestiole évolue (D48, règles de la V18) : c'est la même, avec son niveau, son XP, sa confiance, ses coups et sa place.
  function evolve(profile, id, to) {
    recordOf(profile, id).code = to;
    if (!profile.wild.seen.includes(to)) profile.wild.seen.push(to);
  }

  // Une bestiole de plus (D45, règles de la V18), au niveau qu'elle avait dans la nature (D92) ; elle entre dans l'équipe s'il reste une place.
  function recruit(profile, code, level, caught = false) {
    const { wild } = profile, known = profile.creatures.some((one) => one.code === code);
    if (!known) wild.respect = Math.max(0, Math.min(100, wild.respect + (caught ? -2 : 2)));
    return welcome(profile, code, { trust: caught ? 40 : 60, caught, level });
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
