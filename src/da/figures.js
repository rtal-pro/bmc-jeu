  // src/da/figures.js
  // L'image d'un personnage peint (D16) à chaque instant. Les images sont dessinées par art/pieces/characters.py ;
  // leurs animations et leurs nombres d'images viennent de l'index (FIGURES, src/da/pieces.js).
  // - marche et course : un cycle de deux pas, donc de deux cases ; l'image se tire de la distance parcourue (la
  //   parité du compteur de pas et l'avancée du pas en cours), et les pieds ne glissent pas sur le sol ;
  // - saut et choc : de l'avancée du mouvement ;
  // - repos : la respiration au fil du temps, et un clignement des yeux de temps en temps ; chaque habitant a son
  //   propre décalage, pour que le village ne respire pas d'un seul souffle.
  var BREATH_SECONDS = 0.62;            // la durée d'une image de respiration (4 images : 2,5 s par souffle)
  var BLINK_SECONDS = 0.12;             // la durée d'un clignement

  // Un nombre stable tiré d'un nom (le décalage d'un habitant).
  function figureSeed(name) {
    let seed = 7;
    for (const character of String(name)) seed = (seed * 31 + character.charCodeAt(0)) % 9973;
    return seed;
  }

  function idleFrame(figure, view, time, seed) {
    const poses = FIGURES[figure].poses, offset = (seed % 100) / 100, idleMs = FIGURES[figure].idleMs;
    if (idleMs) {                                         // ses durées à lui, clignement compris (D38)
      let left = time * 1000 % idleMs.reduce((total, duration) => total + duration, 0), index = 0;
      while (index < idleMs.length - 1 && left >= idleMs[index]) left -= idleMs[index++];
      return `${figure}_${view}_idle${index}`;
    }
    const blinkPeriod = 3.2 + (seed % 9) * 0.3;
    if (poses.blink && (time + offset * blinkPeriod) % blinkPeriod < BLINK_SECONDS) return `${figure}_${view}_blink0`;
    return `${figure}_${view}_idle${Math.floor(time / BREATH_SECONDS + offset * poses.idle) % poses.idle}`;
  }

  // L'image d'un personnage : `entity` porte dir, mouv et pas (comme le héros, src/core/regles.js). Un nom de
  // personnage sans images peintes garde son image unique d'avant (<nom>_<direction>0, la bestiole marine).
  function figureFrame(figure, entity, time, fishing = false) {
    const view = "snoe"[entity.dir];
    if (!FIGURES[figure]) return `${figure}_${view}0`;
    const poses = FIGURES[figure].poses, move = entity.mouv, seed = figureSeed(entity.id ?? figure);
    if (fishing && poses.fish) return `${figure}_${view}_fish0`;
    if (move && (move.genre === "marche" || move.genre === "course")) {
      const animation = move.genre === "course" && poses.run ? "run" : "walk";
      if (poses[animation]) {
        const phase = (((entity.pas ?? 0) & 1) + move.t / move.duree) / 2;
        return `${figure}_${view}_${animation}${Math.floor(phase * poses[animation]) % poses[animation]}`;
      }
    }
    if (move && move.genre === "saut" && poses.jump) {
      const progress = move.t / move.duree;
      return `${figure}_${view}_jump${progress < 0.12 || progress > 0.92 ? 0 : progress < 0.4 ? 1 : progress < 0.62 ? 2 : 3}`;
    }
    if (move && move.genre === "bute" && poses.bump) {
      const progress = move.t / move.duree;
      if (progress < 0.8) return `${figure}_${view}_bump${progress < 0.4 ? 0 : 1}`;
    }
    return idleFrame(figure, view, time, seed);
  }
