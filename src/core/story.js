  // src/core/story.js
  // La quête principale (D61) : « Le premier remède », lue dans le zip de Rodolphe (principale.json, outils/quest_book.py).
  // profile.story a la forme de son journal : { path } le départ choisi (0 à 3, -1 aucun), { way } adoption ou capture,
  // { outcome } l'issue du duel, { given } l'ingrédient remis à la mère ; et { bag }, le sac pris dans la chambre (D62).
  var STORY = QUEST_BOOK.main ?? null;
  var STARTER_CODES = ["BMC-001", "BMC-002", "BMC-003", "BMC-004"];          // la bestiole de chaque départ, dans l'ordre de parcours
  // Une partie des contrôles commence après le prologue, avec Chiconou ; une vraie partie, au réveil (startStory).
  var newStory = () => ({ path: 2, way: "adoption", outcome: "victoire", given: true, bag: true });
  function startStory(profile) {
    profile.story = { path: -1, way: "", outcome: "", given: false, bag: false };
    Object.assign(profile, { bait: null, slots: [] });
    profile.tools.rod = false;
  }

  function readStory(saved) {
    const { path, way, outcome, given, bag = true } = saved ?? {};
    const sound = Number.isInteger(path) && path >= -1 && path < 4 && ["", "adoption", "capture"].includes(way) && ["", "victoire", "defaite"].includes(outcome);
    return sound && (path >= 0 || !way) && (way || !outcome) && (outcome || !given) ? { path, way, outcome, given: !!given, bag: !!bag } : newStory();
  }
  var storyStage = ({ story }) => story.given ? 4 : story.outcome ? 3 : story.way ? 2 : story.path >= 0 ? 1 : 0;
  var hasCompanion = ({ story }) => !!story.way;                              // avant sa première rencontre, il est seul

  // Ce que l'écran en rappelle : le titre, l'étape sur quatre et la consigne, dans ses mots. steps : les quatre étapes, sans dire
  // d'avance ce qui attend Quinquin ; targets : ce qu'il cherche (D68).
  var STORY_STEPS = ["Se préparer à partir", "Trouver un ingrédient", "Rentrer au village", "Soigner ta petite sœur"];
  var STORY_PROPS = ["quest_poisson", "quest_argile", "quest_fleur", "quest_larme"];
  function storyNow(profile) {
    if (!STORY) return null;
    const stage = storyStage(profile), route = STORY.parcours[profile.story.path], lost = profile.story.outcome === "defaite";
    const start = !profile.story.bag ? "Prends ton sac dans ta chambre, puis descends." : profile.tools.rod ? "Parle à ta famille et choisis ton départ." : "Parle à ta famille. Dehors, ton père a une canne pour toi.";
    const text = [start, route?.consigne, "Le Minot t’attend sur le chemin du retour.",
      `Rapporte ${lost ? route?.secours : route?.ingredient} à ta mère.`, STORY.suite][stage];
    const targets = [[profile.story.bag ? { who: "maman", name: "" } : { decor: "quest_sac", name: "Ton sac" }],
      [{ decor: STORY_PROPS[profile.story.path], name: route?.ingredient ?? "" }, { beast: STARTER_CODES[profile.story.path], name: route?.bestiole ?? "" }],
      [{ who: "minot", name: "" }], [{ who: "maman", name: "" }], []][stage];
    return { title: STORY.titre, steps: STORY_STEPS, at: stage, text, targets };
  }
