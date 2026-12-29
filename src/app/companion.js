  // src/app/companion.js
  // Chiconou, ou la bestiole du premier départ : le compagnon qui suit le héros (D38). Il refait les pas du héros avec un pas de retard : il passe donc
  // toujours où le héros est passé. Il est hors des règles (src/core/regles.js) : il ne bloque personne, le héros
  // peut le traverser, et le rejeu ne le connaît pas.
  var STARTER_FIGURES = { "BMC-001": "marmotte", "BMC-002": "boule_de_vase", "BMC-003": "chiconou", "BMC-004": "cerf_volant" };      // D62
  var GREET_FRAMES = 8;                 // les images de son salut
  var GREET_STEP = 7.5;                 // images du jeu par image du salut (8 par seconde, sa fiche)
  var LOOK_DELAY = 16;                  // au repos depuis ce temps, il se tourne vers le héros
  var SIDESTEP = 0.45;                  // l'écart, en cases, quand le héros fait demi-tour et le croise

  // Évolué (D48), il garde les images du bestiaire : cases de 192 points, huit images par vue, les pieds à 174.
  var EVOLVED_ROWS = [3, 4, 0, 1], EVOLVED_GREET = 2, EVOLVED_CELL = 192, EVOLVED_FEET = 174 / EVOLVED_CELL;
  var EVOLVED_SIZE = { "BMC-148": 1.65, "BMC-149": 1.85 };     // en cases ; Chiconou en fait 1,44

  function createCompanion(game) {
    const self = { id: "companion", x: 0, y: 0, dir: 0, mouv: null, pas: 0 };
    let steps = [], lastMove = null, rest = 0, greeting = -1;
    const hero = game.heros;

    // À côté du héros, sur une case libre d'où il peut le rejoindre ; sinon sur sa case, caché jusqu'à son premier pas.
    function place() {
      const space = espaceCourant(game), taken = (x, y) => !!pnjEn(game, x, y);
      const sides = hero.dir < 2 ? [2, 3] : [0, 1];
      Object.assign(self, { x: hero.x, y: hero.y, dir: hero.dir, mouv: null });
      steps = [];
      lastMove = hero.mouv;
      rest = 0;
      greeting = -1;
      for (const direction of [...sides, OPPOSE[hero.dir], hero.dir]) {
        const step = pasPossible(space, hero.etage, hero.x, hero.y, direction, taken);
        if (step.cases !== 1 || objetsEn(space, "porte", step.x, step.y)[0]) continue;
        const back = pasPossible(space, step.etage, step.x, step.y, OPPOSE[direction], () => false);
        if (back.cases !== 1) continue;
        Object.assign(self, { x: step.x, y: step.y });
        steps = [{ dir: OPPOSE[direction], cases: 1, jump: false }];
        return;
      }
    }

    const facingHero = () => [0, 1, 2, 3].find((direction) => self.x + DX[direction] === hero.x && self.y + DY[direction] === hero.y);

    // Une image du jeu, après celle des règles : le dernier pas du héros attend dans `steps`, les autres se jouent.
    function step() {
      const move = hero.mouv;
      if (move && move !== lastMove && move.cases) steps.push({ dir: move.dir, cases: move.cases, jump: move.genre === "saut" });
      lastMove = move;
      if (greeting >= 0 && ++greeting >= GREET_FRAMES * GREET_STEP) greeting = -1;
      if (self.mouv && ++self.mouv.t >= self.mouv.duree) {
        self.x = self.mouv.x0 + DX[self.mouv.dir] * self.mouv.cases;
        self.y = self.mouv.y0 + DY[self.mouv.dir] * self.mouv.cases;
        self.mouv = null;
        self.pas++;
      }
      if (self.mouv) return;
      if (steps.length > 1) {
        const next = steps.shift();
        // Du même pas que le héros ; en retard (après un saut), il court.
        const running = steps.length > 1 || move?.genre === "course";
        self.dir = next.dir;
        self.mouv = { genre: next.jump ? "saut" : running ? "course" : "marche", dir: next.dir, t: 0,
          duree: next.jump ? SAUT : running ? COURSE : MARCHE, cases: next.cases, x0: self.x, y0: self.y };
        rest = 0;
        greeting = -1;
        return;
      }
      if (++rest === LOOK_DELAY) self.dir = facingHero() ?? self.dir;
    }

    const hidden = () => !self.mouv && self.x === hero.x && self.y === hero.y;

    // Où il se dessine : son pied. Quand le héros revient sur ses pas, ils se croisent, et Chiconou s'écarte.
    function spot() {
      const here = position(self), move = self.mouv, heroMove = hero.mouv;
      const crossing = move?.cases && heroMove?.cases && heroMove.dir === OPPOSE[move.dir];
      const aside = crossing ? Math.sin(Math.PI * here.f) * SIDESTEP : 0;
      return { x: here.x + 0.5 + (move && move.dir < 2 ? aside : 0), y: here.y + 0.86 - (move && move.dir >= 2 ? aside : 0), haut: here.haut };
    }

    function greet() {
      if (!self.mouv && !hidden()) greeting = 0;
    }

    const pictures = {};
    function evolvedSprite(code, time, renderer) {
      const image = pictures[code] ??= Object.assign(new Image(), { src: bagImage(`img/b/${Number(code.slice(4))}.png`) });
      if (!image.complete || !image.naturalWidth) return null;
      const size = EVOLVED_SIZE[code] ?? 1.65, moving = !!self.mouv, row = greeting >= 0 ? EVOLVED_GREET : EVOLVED_ROWS[self.dir];
      const frame = greeting >= 0 ? Math.min(7, Math.floor(greeting / GREET_STEP)) : Math.floor(time * (moving ? 12 : 6)) % 8, at = spot();
      renderer.showPicture(COMPANION_SLOT, `${code}:${row}:${frame}`, image, [frame * EVOLVED_CELL, row * EVOLVED_CELL, EVOLVED_CELL], [1 - size / 2, 1.9 - size * EVOLVED_FEET, size], 2);
      const hop = moving && self.mouv.genre !== "saut" ? Math.abs(Math.sin(Math.PI * self.mouv.t / self.mouv.duree)) * 0.09 : 0;   // il trottine
      return { nom: COMPANION_SLOT, ...at, haut: (at.haut ?? 0) + hop, ombre: true, reflet: true };
    }

    return {
      place,
      step,
      greet,
      // Le héros est-il arrêté devant lui, tourné vers lui ?
      faced: () => !hero.mouv && !self.mouv && hero.x + DX[hero.dir] === self.x && hero.y + DY[hero.dir] === self.y,
      // Un toucher en (x, y), en cases, tombe-t-il sur son corps ?
      touched: (x, y) => {
        const foot = spot();
        return !hidden() && Math.abs(x - foot.x) < 0.5 && y < foot.y && y > foot.y - 1.2;
      },
      sprite: (time, renderer, code) => {
        if (hidden()) return null;
        const figure = STARTER_FIGURES[code] ?? STARTER_FIGURES[STARTER_CODE], evolved = !STARTER_FIGURES[code] && evolvedSprite(code, time, renderer);
        if (evolved) return evolved;
        const nom = greeting >= 0 ? `${figure}_greet${Math.floor(greeting / GREET_STEP)}` : figureFrame(figure, self, time);
        return { nom, ...spot(), ombre: true, reflet: true };
      },
      state: () => ({ x: self.x, y: self.y, dir: self.dir, moving: !!self.mouv, waiting: steps.length, hidden: hidden(), greeting: greeting >= 0 })
    };
  }

