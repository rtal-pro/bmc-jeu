  // src/core/story.js
  // La quête principale (D61) : « Le premier remède », lue dans le zip de Rodolphe (principale.json, outils/quest_book.py).
  // profile.story a la forme de son journal : { path } le départ choisi (0 à 3, -1 aucun), { way } adoption ou capture,
  // { outcome } l'issue du duel, { given } l'ingrédient remis à la mère ; et { bag }, le sac pris dans la chambre (D62). Ensuite,
  // « Les sept ingrédients » (D77) : { recipe }, combien de ceux de RECIPE_GUIDES il a écoutés.
  var STORY = QUEST_BOOK.main ?? null;
  var STARTER_CODES = ["BMC-001", "BMC-002", "BMC-003", "BMC-004"];          // la bestiole de chaque départ, dans l'ordre de parcours
  // Une partie des contrôles commence après le prologue, avec Chiconou ; une vraie partie, au réveil (startStory).
  var newStory = () => ({ path: 2, way: "adoption", outcome: "victoire", given: true, bag: true, recipe: 0 });
  function startStory(profile) {
    profile.story = { path: -1, way: "", outcome: "", given: false, bag: false, recipe: 0 };
    Object.assign(profile, { bait: null, slots: [] });
    profile.tools.rod = false;
  }

  function readStory(saved) {
    const { path, way, outcome, given, bag = true, recipe } = saved ?? {};
    const sound = Number.isInteger(path) && path >= -1 && path < 4 && ["", "adoption", "capture"].includes(way) && ["", "victoire", "defaite"].includes(outcome);
    return sound && (path >= 0 || !way) && (way || !outcome) && (outcome || !given) ? { path, way, outcome, given: !!given, bag: !!bag, recipe: given && [1, 2].includes(recipe) ? recipe : 0 } : newStory();
  }
  var storyStage = ({ story }) => story.given ? 4 : story.outcome ? 3 : story.way ? 2 : story.path >= 0 ? 1 : 0;
  var hasCompanion = ({ story }) => !!story.way;                              // avant sa première rencontre, il est seul

  // Ce que l'écran en rappelle : le titre, l'étape sur quatre et la consigne, dans ses mots. steps : les quatre étapes, sans dire
  // d'avance ce qui attend Quinquin ; targets : ce qu'il cherche (D68).
  var STORY_STEPS = ["Se préparer à partir", "Trouver un ingrédient", "Rentrer au village", "Soigner ta petite sœur"];
  var STORY_PROPS = ["quest_poisson", "quest_argile", "quest_fleur", "quest_larme"];
  function firstRemedy(profile) {
    const stage = storyStage(profile), route = STORY.parcours[profile.story.path], lost = profile.story.outcome === "defaite";
    const start = !profile.story.bag ? "Prends ton sac dans ta chambre, puis descends." : profile.tools.rod ? "Parle à ta famille et choisis ton départ." : "Parle à ta famille. Dehors, ton père a une canne pour toi.";
    const text = [start, route?.consigne, "Le Minot t’attend sur le chemin du retour.",
      `Rapporte ${lost ? route?.secours : route?.ingredient} à ta mère.`, STORY.conclusion][stage];
    const targets = [[profile.story.bag ? { who: "maman", name: "" } : { decor: "quest_sac", name: "Ton sac" }],
      [{ decor: STORY_PROPS[profile.story.path], name: route?.ingredient ?? "" }, { beast: STARTER_CODES[profile.story.path], name: route?.bestiole ?? "" }],
      [{ who: "minot", name: "" }], [{ who: "maman", name: "" }], []][stage];
    return { id: "story", title: STORY.titre, summary: STORY.objectif, steps: STORY_STEPS, at: stage, text, targets };
  }
  // La suite que son zip annonce (STORY.conclusion, STORY.suite) : à qui parler, dans l'ordre. La dernière étape reste ouverte tant que
  // la Côte d'Opale n'est pas dans l'histoire : il y a toujours une quête principale en cours.
  var RECIPE_GUIDES = ["maman", "ginette"];
  var RECIPE_STEPS = ["Demander à ta mère où chercher", "Te renseigner au village sur la Côte d’Opale", "Trouver le prochain ingrédient"];
  var RECIPE_TEXTS = ["Demande à ta mère où trouver le prochain ingrédient.", "Renseigne-toi sur la Côte d’Opale auprès de Ginette, à l’épicerie.", "Il t’attend sur la Côte d’Opale. La route n’est pas encore ouverte : prépare ton équipe et aide le village."];
  var recipeGuide = (profile) => storyStage(profile) === 4 ? RECIPE_GUIDES[profile.story.recipe] ?? null : null;
  function sevenIngredients(profile) {
    const { recipe } = profile.story, who = recipeGuide(profile);
    return { id: "recipe", title: "Les sept ingrédients", summary: "Ta petite sœur va mieux, mais elle n’est pas guérie. Ta mère t’a confié la recette complète : il reste sept ingrédients à trouver.", steps: RECIPE_STEPS, at: recipe, text: RECIPE_TEXTS[recipe], targets: who ? [{ who, name: "" }] : [] };
  }
  // Les quêtes principales déjà ouvertes, dans l'ordre ; la dernière est toujours en cours.
  function storyQuests(profile) {
    if (!STORY) return [];
    return [firstRemedy(profile), ...storyStage(profile) === 4 ? [sevenIngredients(profile)] : []];
  }
  var storyNow = (profile) => storyQuests(profile).at(-1) ?? null;
