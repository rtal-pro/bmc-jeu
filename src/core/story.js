  // src/core/story.js
  // La quête principale (D61) : « Le premier remède », lue dans le zip de Rodolphe (principale.json, outils/quest_book.py).
  // profile.story a la forme de son journal : { path } le départ choisi (0 à 3, -1 aucun), { way } adoption ou capture,
  // { outcome } l'issue du duel, { given } l'ingrédient remis à la mère.
  var STORY = QUEST_BOOK.main ?? null;
  // Tant que le prologue ne se joue pas, une partie commence après lui, avec Chiconou.
  var newStory = () => ({ path: 2, way: "adoption", outcome: "victoire", given: true });

  function readStory(saved) {
    const { path, way, outcome, given } = saved ?? {};
    const sound = Number.isInteger(path) && path >= -1 && path < 4 && ["", "adoption", "capture"].includes(way) && ["", "victoire", "defaite"].includes(outcome);
    return sound && (path >= 0 || !way) && (way || !outcome) && (outcome || !given) ? { path, way, outcome, given: !!given } : newStory();
  }
  var storyStage = ({ story }) => story.given ? 4 : story.outcome ? 3 : story.way ? 2 : story.path >= 0 ? 1 : 0;

  // Ce que l'écran en rappelle : le titre, l'étape sur quatre et la consigne, dans ses mots.
  function storyNow(profile) {
    if (!STORY) return null;
    const stage = storyStage(profile), route = STORY.parcours[profile.story.path], lost = profile.story.outcome === "defaite";
    const text = ["Parle à ta famille et choisis ton départ.", route?.consigne, "Le Minot t’attend sur le chemin du retour.",
      `Rapporte ${lost ? route?.secours : route?.ingredient} à ta mère.`, STORY.suite][stage];
    return { title: STORY.titre, step: stage < 4 ? `Étape ${stage + 1} / 4` : "Terminée", text };
  }
