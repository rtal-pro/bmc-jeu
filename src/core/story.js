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
  function storyNow(profile) {
    if (!STORY) return null;
    const place = LEVEL.story.places[profile.story.path];                    // là où se joue son départ (D75)
    const stage = storyStage(profile), route = STORY.parcours[profile.story.path], lost = profile.story.outcome === "defaite";
    const { cast, now, steps } = LEVEL.story, start = !profile.story.bag ? now.bag : profile.tools.rod ? now.leave : now.rod;
    const text = [start, route?.consigne, now.rival, now.deliver.replace("{item}", lost ? route?.secours : route?.ingredient), STORY.suite][stage];
    const targets = [[profile.story.bag ? { who: cast.mother, name: "" } : { decor: "quest_sac", name: "Ton sac" }],
      [{ decor: place?.prop ?? place?.icon, name: route?.ingredient ?? "" }, { beast: STARTER_CODES[profile.story.path], name: route?.bestiole ?? "" }],
      [{ who: cast.rival, name: "" }], [{ who: cast.mother, name: "" }], []][stage];
    return { title: STORY.titre, steps, at: stage, text, targets };
  }
