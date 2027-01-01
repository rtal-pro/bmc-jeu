  // src/app/safety.js
  // Les filets de la partie (D76) : une panne se voit et propose de relancer, une sauvegarde illisible est mise de côté avant de
  // recommencer, une sauvegarde refusée par le navigateur se dit.
  var RESCUE_KEY = SATCHEL_KEY + "-secours", BREAKDOWN_AFTER = 30, DARK_AFTER = 300;      // en images : une demi-seconde d'erreurs, cinq secondes sans affichage

  // Le jeu ne peut plus continuer : le dire à la place de l'image, avec de quoi relancer.
  function breakdown(text, error = null) {
    if (error) console.error(error);
    LOADING.close();
    INTRO.close();
    el("panneTexte").textContent = text;
    el("panne").hidden = false;
  }
  // Une chose à savoir, qui reste jusqu'à ce qu'on la ferme.
  function warn(text) {
    el("alerteTexte").textContent = text;
    el("alerte").hidden = false;
  }

  // Appelle `frame` à chaque image. Une erreur isolée se note dans la console et la partie continue ; si elles s'enchaînent, ou si
  // l'affichage 3D perdu (`dark`, src/rendu/monde.js) ne revient pas, la partie s'arrête en le disant.
  function runLoop(frame, dark) {
    let failures = 0, darkFrames = 0;
    const loop = (time) => {
      try {
        frame(time);
        failures = 0;
      } catch (error) {
        console.error(error);
        if (++failures >= BREAKDOWN_AFTER) return breakdown("Le jeu a rencontré un problème et s'est arrêté. Relance-le pour continuer ta partie.");
      }
      darkFrames = dark() ? darkFrames + 1 : 0;
      if (darkFrames >= DARK_AFTER) return breakdown("L'affichage s'est coupé et ne revient pas. Relance le jeu pour continuer ta partie.");
      requestAnimationFrame(loop);
    };
    requestAnimationFrame(loop);
  }

  // À appeler avant de lire la sauvegarde : illisible, elle passe sous une autre clé, et la partie recommence au réveil.
  function setAsideBrokenSave() {
    let text = null;
    try {
      text = localStorage.getItem(SATCHEL_KEY);
    } catch {
      return;                                          // pas de mémoire du tout : la première écriture le dira
    }
    if (text === null) return;
    try {
      if (JSON.parse(text)?.slots) return;
    } catch (error) {
      console.error(error);
    }
    localStorage.removeItem(SATCHEL_KEY);              // d'abord : la mémoire peut être pleine
    localStorage.setItem(RESCUE_KEY, text);
    warn("Ta partie enregistrée est abîmée : elle est mise de côté, et une nouvelle partie commence.");
  }
  // Rend de quoi enregistrer la partie, si elle a changé. L'iPad ferme une page cachée sans prévenir : cachée, elle s'enregistre.
  function createSaver(profile) {
    let kept = null, told = false, erased = false;      // erased : effacée par « Rejouer » (D82), ne pas la réécrire en partant
    const save = () => {
      if (erased) return;
      const text = JSON.stringify(profile);
      if (text === kept) return;
      try {
        localStorage.setItem(SATCHEL_KEY, text);
        kept = text;
        told = false;
      } catch (error) {
        if (told) return;
        told = true;
        console.error(error);
        warn("Ta partie ne s'enregistre plus : la mémoire du navigateur est pleine ou bloquée. Si tu fermes la page, tu perdras la suite.");
      }
    };
    addEventListener("pagehide", save);
    document.addEventListener("visibilitychange", () => document.hidden && save());
    // Oublie la partie ; faux : le navigateur l'a refusé.
    save.erase = () => {
      try {
        localStorage.removeItem(SATCHEL_KEY);
        erased = true;
      } catch (error) {
        console.error(error);
      }
      return erased;
    };
    return save;
  }
