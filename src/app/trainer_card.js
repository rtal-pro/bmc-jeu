  // src/app/trainer_card.js
  // La fiche de dresseur et le guide de l'honneur (D124), l'accueil des habitants et les remises de l'épicerie (D125) : livrés tout faits
  // (outils/trainer_card.py), ils reçoivent ici les chiffres de la partie. L'honneur est profile.wild.respect. Les défis de la fiche : « trainer », dans
  // levels/<zone>/level.json, nomme l'habitant du jeu de dés (dice) et la quête de cueillette (harvest).
  var TRAINER_CARD = window.BMCFiche({
    PIECE_IMAGES, TEAM_MOST, teamOf, bagImage, trainerStats, prizeImage: () => bagImage(`img/b/${Number(dicePrize().code.slice(4))}.svg`)
  });
  function dicePrize() {
    return LEVEL.residents.find((one) => one.id === LEVEL.trainer.dice).pastime.prize;
  }
  function trainerStats(profile) {
    const { wild, records, creatures, quests, starter } = profile, { dice, harvest } = LEVEL.trainer, { code, wins: goal } = dicePrize();
    // un cadeau d'habitant n'est ni une adoption ni une capture, et la première bestiole non plus
    const given = new Set(LEVEL.residents.flatMap((one) => [one.challenge?.foe.code, one.pastime?.prize.code]).filter(Boolean));
    const met = creatures.filter((one) => one.id !== starter && !given.has(one.code)), caught = met.filter((one) => one.caught).length;
    const score = Math.round(wild.respect), streak = records[dice] >= 1 && records[dice] <= goal ? records[dice] : 0;
    return {
      streak, caught, adopted: met.length - caught, gifts: Number(creatures.some((one) => one.code === code)), wins: records.battleWins ?? 0,
      score, rank: TRAINER_CARD.honorRank(score), plants: quests[harvest]?.done ? 2 : quests[harvest] ? 1 : 0
    };
  }
  // Un combat gagné : tous comptent, contre une bestiole sauvage, un habitant ou le Minot.
  function countWin(profile) {
    profile.records.battleWins = (profile.records.battleWins ?? 0) + 1;
  }
