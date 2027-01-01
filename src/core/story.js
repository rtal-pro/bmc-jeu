  // src/core/story.js
  // La quête principale (D61) : « Le premier remède », lue dans le zip de Rodolphe (principale.json, outils/quest_book.py).
  // profile.story a la forme de son journal : { path } le départ choisi (0 à 3, -1 aucun), { way } adoption ou capture,
  // { outcome } l'issue du duel, { given } l'ingrédient remis à la mère ; et { bag }, le sac pris dans la chambre (D62). Ensuite,
  // « Les sept ingrédients » (D83) : { recipe }, combien de ses guides il a écoutés (levels/<zone>/story.json) ;
  // { told }, ceux de la famille qui lui ont expliqué la suite (D98), la première fois des soins (D110), et où il en est du défi d'Émile (D112).
  var STORY = QUEST_BOOK.main ?? null;
  var STARTER_CODES = ["BMC-001", "BMC-002", "BMC-003", "BMC-004"];          // la bestiole de chaque départ, dans l'ordre de parcours
  // Une partie des contrôles commence après le prologue, avec Chiconou ; une vraie partie, au réveil (startStory).
  var newStory = () => ({ path: 2, way: "adoption", outcome: "victoire", given: true, bag: true, recipe: 0, told: [] });
  function startStory(profile) {
    profile.story = { path: -1, way: "", outcome: "", given: false, bag: false, recipe: 0, told: [] };
    Object.assign(profile, { bait: null, slots: [], creatures: [], team: [], starter: null });      // avant sa première rencontre, il est seul
    profile.tools.rod = false;
  }

  function readStory(saved) {
    const { path, way, outcome, given, bag = true, recipe, told } = saved ?? {};
    const sound = Number.isInteger(path) && path >= -1 && path < 4 && ["", "adoption", "capture"].includes(way) && ["", "victoire", "defaite"].includes(outcome);
    return sound && (path >= 0 || !way) && (way || !outcome) && (outcome || !given) ? { path, way, outcome, given: !!given, bag: !!bag, recipe: given && [1, 2].includes(recipe) ? recipe : 0, told: Array.isArray(told) ? told.filter((who) => typeof who === "string") : [] } : newStory();
  }
  var storyStage = ({ story }) => story.given ? 4 : story.outcome ? 3 : story.way ? 2 : story.path >= 0 ? 1 : 0;

  // Ce que l'écran en rappelle : le titre, l'étape sur quatre et la consigne, dans ses mots. steps : les quatre étapes, sans dire
  // d'avance ce qui attend Quinquin ; targets : ce qu'il cherche (D68).
  function firstRemedy(profile) {
    const place = LEVEL.story.places[profile.story.path];                    // là où se joue son départ (D75)
    const stage = storyStage(profile), route = STORY.parcours[profile.story.path], lost = profile.story.outcome === "defaite";
    const { cast, now, steps } = LEVEL.story, start = !profile.story.bag ? now.bag : profile.tools.rod ? now.leave : now.rod;
    const text = [start, route?.consigne, now.rival, now.deliver.replace("{item}", lost ? route?.secours : route?.ingredient), STORY.conclusion][stage];
    const targets = [[profile.story.bag ? { who: cast.mother, name: "" } : { decor: "quest_sac", name: "Ton sac" }],
      [{ decor: place?.prop ?? place?.icon, name: route?.ingredient ?? "" }, { beast: STARTER_CODES[profile.story.path], name: route?.bestiole ?? "" }],
      [{ who: cast.rival, name: "" }], [{ who: cast.mother, name: "" }], []][stage];
    return { id: "story", title: STORY.titre, summary: STORY.objectif, steps, at: stage, text, targets };
  }
  // La suite que son zip annonce (STORY.conclusion, STORY.suite), dans la fiche de la zone (story.json, « next ») : à qui parler, dans
  // l'ordre. Sa dernière étape reste ouverte : il y a toujours une quête principale en cours (D83).
  var recipeGuide = (profile) => storyStage(profile) === 4 ? LEVEL.story?.next?.guides[profile.story.recipe] ?? null : null;
  // Après le premier remède, chacun à la maison a une explication à donner, une fois : des répliques (levels/<zone>/prologue.json,
  // « after »), ou une leçon que sa bulle annonce (levels/<zone>/residents.json, « lesson »). Vrai tant qu'il ne l'a pas donnée (D98, D100).
  var explains = (profile, who) => storyStage(profile) === 4 && !profile.story.told.includes(who)
    && !!(QUEST_BOOK.prologue?.after?.[who] || LEVEL.residents.find((one) => one.id === who)?.lesson?.calls);
  function nextStory(profile) {
    const { title, summary, steps, texts } = LEVEL.story.next, { recipe } = profile.story, who = recipeGuide(profile);
    return { id: "recipe", title, summary, steps, at: recipe, text: texts[recipe], targets: who ? [{ who, name: "" }] : [] };
  }
  // Les quêtes principales déjà ouvertes, dans l'ordre ; la dernière est toujours en cours.
  function storyQuests(profile) {
    if (!STORY) return [];
    return [firstRemedy(profile), ...storyStage(profile) === 4 && LEVEL.story.next ? [nextStory(profile)] : []];
  }
  var storyNow = (profile) => storyQuests(profile).at(-1) ?? null;
