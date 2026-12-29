  // src/app/quest_list.js
  // Les quêtes telles que la page « Quêtes » du sac les range (D69, src/page/bag_quests.js) : la principale, celles en cours, celles
  // qu'il a refusées et peut encore prendre, celles qu'il a finies.
  // Une ligne : { id, main, state: "cours" | "prendre" | "fini", followed, title, who, person, summary, steps, at, text, targets, reward }.
  function questList(profile, icons) {
    const story = storyNow(profile), followed = trackedQuest(profile);
    const row = (id) => {
      const { title, giver, objectives, summary, rewardText, reward, gift } = QUESTS[id], done = questDone(profile, id), running = !!questStep(profile, id);
      const goods = [...reward?.items ?? [], ...[reward?.tool, gift?.tool].filter(Boolean).map((tool) => [tool, 1])];
      return {
        id, main: false, state: done ? "fini" : running ? "cours" : "prendre", followed: id === followed, title, who: giver, person: icons.person(giver), summary,
        steps: objectives, at: done ? objectives.length : running ? profile.quests[id].step : -1, text: running ? questObjective(profile, id) : "",
        targets: questTargets(profile, id), rewardText, reward: goods.map(([item, count]) => ({ item, count, name: ITEMS[item]?.name ?? "" }))
      };
    };
    const ids = Object.keys(QUESTS).filter((id) => profile.quests[id] || profile.offered.includes(id));
    const rank = (one) => (one.main ? -20 : 0) + (one.followed ? 0 : 2) + ["cours", "prendre", "fini"].indexOf(one.state) * 4;
    const first = story && { ...story, id: "story", main: true, state: story.at < story.steps.length ? "cours" : "fini", followed: false, who: LEVEL.story.cast.mother, person: icons.person(LEVEL.story.cast.mother), summary: STORY.objectif, reward: [], rewardText: "" };
    return [...first ? [first] : [], ...ids.map(row)].sort((one, other) => rank(one) - rank(other));
  }
