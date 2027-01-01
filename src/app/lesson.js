  // src/app/lesson.js
  // La leçon d'un habitant (D97, D100, D101, D107) : une scène livrée (outils/lesson.py) ou des répliques, proposée quand il a fini de parler.
  // Tout ce qui la nomme est dans sa fiche (« lesson », levels/<zone>/residents.json) :
  //   title, ask, accept, refuse   l'invitation et les réponses de Quinquin ; shop, chez l'épicière, celle qui ouvre l'étal ;
  //   map                          où il la donne (sans elle, partout) ; calls : une bulle l'annonce jusqu'à la première écoute ;
  //   module, scene                la page qui la joue et ce qu'on y demande ; starter : elle montre la première bestiole ;
  //   also                         une deuxième scène, au choix avec la première : { module, scene, accept } ;
  //   lines, question              ou bien ses répliques, puis sa question : { title, ask, answers }, right marque la bonne réponse.
  //   care                         ses soins, avant sa leçon ou sans leçon : { map, accept… } (D110, D111, src/app/care.js).
  //   team                         ranger son équipe chez lui : { map, accept } (D115, src/page/bag_refuge.js).
  // Le jeu ne bouge pas pendant ce temps.

  // La première pose de face d'une bestiole : seule dans son image, ou dans une planche de huit poses par rangée (src/app/quest_icons.js).
  async function facePose(number) {
    const sheet = new Image(), canvas = document.createElement("canvas"), still = bagImage(`img/b/${number}.svg`);      // still : Silurne n'a qu'un repos dessiné (D50)
    const alone = still || bagImage(`img/a/${number}.png`);
    sheet.src = still || bagImage(`img/b/${number}.png`);
    await sheet.decode();
    const cell = sheet.naturalWidth / 8;                 // carrée ; la planche d'une bestiole du carnet a une rangée de plus (D56)
    const [width, height, top] = alone ? [sheet.naturalWidth, sheet.naturalHeight, 0] : [cell, cell, EVOLVED_ROWS[0] * cell];
    Object.assign(canvas, { width, height });
    canvas.getContext("2d").drawImage(sheet, 0, top, width, height, 0, 0, width, height);
    return canvas;
  }
  function createLesson(game, profile, speech, talk, save) {
    const modules = [...new Set(LEVEL.residents.flatMap(({ lesson }) => [lesson?.module, lesson?.also?.module]).filter(Boolean))];
    let opening = false;

    // Ce qui suit les répliques de cet habitant : proposer sa leçon, son étal s'il en tient un (openStall l'ouvre), ses soins (openCare), ranger l'équipe (openTeam).
    // null s'il n'en donne pas ici, ou avant la fin du prologue (D62).
    function after(who, openStall, openCare, openTeam) {
      const resident = LEVEL.residents.find((one) => one.id === who), lesson = resident?.lesson;
      if (!lesson || !profile.story.given || lesson.map && game.espace !== game.espaceDe[lesson.map]) return null;
      return () => speech.choose(resident.nom, lesson.title, lesson.ask, [
        ...lesson.care && game.espace === game.espaceDe[lesson.care.map] ? [[...lesson.care.accept, () => openCare(lesson.care)]] : [],
        ...lesson.team && game.espace === game.espaceDe[lesson.team.map] ? [[...lesson.team.accept, openTeam]] : [],
        ...lesson.accept ? [[...lesson.accept, () => play(who, resident)]] : [],
        ...lesson.also ? [[...lesson.also.accept, () => play(who, { nom: resident.nom, lesson: lesson.also })]] : [],
        ...lesson.shop ? [[...lesson.shop, openStall]] : [], [...lesson.refuse, () => {}]]);
    }
    async function play(who, { nom, lesson }) {
      if (explains(profile, who)) {
        profile.story.told.push(who);
        save();
      }
      if (lesson.lines) return talk(nom, lesson.lines, () => quiz(nom, lesson.question));
      opening = true;
      const shown = lesson.starter ? await starterCard() : void 0;
      opening = false;
      if (!window[lesson.module].interagir(lesson.scene, shown)) throw new Error(`leçon refusée par la scène : ${lesson.scene}`);
    }
    // La question de la fin : une mauvaise réponse a sa réplique, puis elle est reposée.
    function quiz(nom, question) {
      speech.choose(nom, question.title, question.ask, question.answers.map(({ text, detail, reply, right }) =>
        [text, detail, () => talk(nom, [reply], right ? null : () => quiz(nom, question))]));
    }

    // La première bestiole de Quinquin, avec ses valeurs du moment et son image, dans la forme que la scène attend.
    async function starterCard() {
      const one = starterOf(profile) ?? leaderOf(profile), number = Number(one.code.slice(4));
      const { forme, jus, ...others } = statsOf(number, one.level, grownOf(profile, one.id));
      const bestiole = { nom: BAG_SCREEN.names[one.code], type: BAG_SCREEN.stats[number].type, niveau: one.level, ...others,
        forme: Math.ceil(forme * healthOf(profile, one.id) / 100), formeMax: forme, jus, jusMax: jus };
      return { bestiole, sprite: await facePose(number) };
    }
    return { after, isOpen: () => opening || modules.some((name) => window[name].estOuvert()) };
  }
