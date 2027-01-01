  // src/app/lesson.js
  // La leçon d'un habitant (D97) : la scène de Rodolphe (BMCEcole, outils/lesson.py), proposée quand il a fini de parler, dans sa classe.
  // Qui la donne, où et ce qu'il en dit : « lesson » dans sa fiche (levels/<zone>/residents.json). Le jeu ne bouge pas pendant ce temps.
  function createLesson(game, profile, speech) {
    // Ce qui suit les répliques de cet habitant : proposer sa leçon ; null s'il n'en donne pas ici, ou avant la fin du prologue (D62).
    function after(who) {
      const resident = LEVEL.residents.find((one) => one.id === who), lesson = resident?.lesson;
      if (!lesson || !profile.story.given || game.espace !== game.espaceDe[lesson.map]) return null;
      return () => speech.choose(resident.nom, lesson.title, lesson.ask, [
        ["Aller au tableau", "La leçon commence.", () => play(lesson.scene)],
        ["Une autre fois", "Tu pourras revenir en classe.", () => {}]
      ]);
    }
    function play(scene) {
      if (!BMCEcole.interagir(scene)) throw new Error(`leçon refusée par la scène : ${scene}`);
    }
    return { after, isOpen: () => BMCEcole.estOuvert() };
  }
