  // src/app/boats.js
  // Les barques du lot 10 (D37) : sur les plus longs biefs droits d'est en ouest d'un biome qui porte le drapeau
  // « barques » (src/biomes/*.js), une bacôve (marsh_bacove) va et vient, menée à la perche par son batelier debout à
  // l'arrière (art/pieces/marsh_boatmen.py) ; elle fait demi-tour au bout du bief, devant le pont ou la berge, et
  // laisse son sillage. Du décor sans état : sa place est une fonction du temps. La nuit, elle reste amarrée au
  // départ de son bief, sans batelier. Noms selon D7 (en anglais) ; l'interface avec ambiance.js : createBoats, step,
  // image ; les clés des particules (semer) sont celles du moteur.
  function createBoats(rendu, semer) {
    const BOATMEN = ["marsh_boatman_desire", "marsh_boatwoman_zoe", "marsh_eel_fisher_baptiste", "marsh_basket_maker_rosalie"];
    const MIN_RUN = 18, MAX_BOATS = BOATMEN.length, APART = 10, SPEED = 0.6 / 60, TURN = 240, STROKE = 150;
    const POLE = [0.38, 0.27, 0.16, 1];
    let spaceSeen = null, routes = [];
    // Une case d'eau libre, sans rien dessus (ni nénuphar ni roseau) : la barque y passe.
    const open = (space, x, y) => {
      const cell = caseEn(space, x, y);
      return !!cell && !!liquide(cell) && !cell.decor && !!biomeDe(cell).barques;
    };
    // Les biefs : les rangées d'eau libre qui le restent une case au-dessus et au-dessous, d'au moins MIN_RUN cases ;
    // les plus longs d'abord ; deux barques qui se croiseraient en x, à APART rangées au moins l'une de l'autre (dans le
    // marais : l'étang profond, le canal de l'est, celui du centre et le grand canal au nord de la ville).
    function survey(space) {
      if (spaceSeen === space) return;
      spaceSeen = space;
      routes = [];
      if (space.interieur || !rendu.hab.places[`${BOATMEN[0]}_e_idle0`]) return;
      const runs = [];
      for (let y = 1; y < space.h - 1; y++) {
        let start = -1;
        for (let x = 0; x <= space.l; x++) {
          const clear = x < space.l && open(space, x, y - 1) && open(space, x, y) && open(space, x, y + 1);
          if (clear && start < 0) start = x;
          if (!clear && start >= 0) {
            if (x - start >= MIN_RUN) runs.push({ x0: start, x1: x, y });
            start = -1;
          }
        }
      }
      runs.sort((first, second) => second.x1 - second.x0 - (first.x1 - first.x0) || first.y - second.y || first.x0 - second.x0);
      for (const run of runs) {
        if (routes.length >= MAX_BOATS) break;
        if (routes.some((route) => Math.abs(route.y - run.y) < APART && route.x0 < run.x1 && run.x0 < route.x1)) continue;
        routes.push({ ...run, figure: BOATMEN[routes.length % BOATMEN.length], seed: routes.length });
      }
    }
    // Où est la barque d'un bief à l'image `frames` : son milieu, son sens, si elle avance. Aller, demi-tour, retour,
    // demi-tour ; elle ralentit en approchant d'un bout.
    function placeOf(route, frames) {
      const from = route.x0 + 2, to = route.x1 - 2, travel = (to - from) / SPEED, cycle = 2 * (travel + TURN);
      const phase = (frames + Math.floor(hacher(route.x0, route.y, 171) * cycle)) % cycle;
      const glide = (share) => from + (to - from) * (share - 0.35 * Math.sin(2 * Math.PI * share) / (2 * Math.PI));
      if (phase < travel) return { x: glide(phase / travel), east: true, moving: true };
      if (phase < travel + TURN) return { x: to, east: phase < travel + TURN / 2, moving: false };
      if (phase < 2 * travel + TURN) return { x: glide(1 - (phase - travel - TURN) / travel), east: false, moving: true };
      return { x: from, east: phase >= cycle - TURN / 2, moving: false };
    }
    const sailing = (ambience) => ambience.heure === undefined || (ambience.heure > 6.5 && ambience.heure < 20.5);
    const inView = (view, x, y) => x > view.camX - 4 && x < view.camX + view.l + 4 && y > view.camY - 3 && y < view.camY + view.h + 3;
    // Le sillage : une ride derrière la poupe, deux à la proue ; la ride de la perche qui entre dans l'eau.
    function step(space, frames, view, ambience) {
      survey(space);
      if (!routes.length || (ambience && !sailing(ambience))) return;
      for (const route of routes) {
        const place = placeOf(route, frames), laneY = route.y + 0.62, back = place.east ? -1 : 1;
        if (!place.moving || !inView(view, place.x, laneY)) continue;
        if (frames % 12 === 0) semer({ nom: "onde", x: place.x + back * 1.6, y: laneY, duree: 80, ech0: 0.3, ech1: 1.2, a: 0.4, couche: "sol" });
        if (frames % 26 === 0) for (const side of [-1, 1]) {
          semer({ nom: "onde", x: place.x - back * 1.4, y: laneY + side * 0.22, duree: 60, ech0: 0.15, ech1: 0.7, a: 0.35, couche: "sol" });
        }
        if ((frames + route.seed * 40) % STROKE === 2) semer({ nom: "onde", x: place.x + back * 0.45, y: laneY - 0.05, duree: 50, ech0: 0.1, ech1: 0.5, a: 0.5, couche: "sol" });
      }
    }
    // La barque, son batelier et sa perche. La perche pousse sur le fond, derrière lui, pendant les sept dixièmes du
    // coup ; puis il la relève et la reporte devant.
    function image(space, ambience, frames, view, sprites, traits) {
      survey(space);
      if (!routes.length) return;
      const out = sailing(ambience);
      for (const route of routes) {
        const place = out ? placeOf(route, frames) : { x: route.x0 + 2, east: true, moving: false };
        const laneY = route.y + 0.62 + Math.sin(frames / 50 + route.seed) * 0.015;
        if (!inView(view, place.x, laneY)) continue;
        sprites.push({ nom: "marsh_bacove", x: place.x - 1.5, y: laneY, miroir: !place.east, reflet: true, tri: laneY });
        if (!out) continue;
        // Ses pieds sur le plancher, à 0,4 case au-dessus de la ligne d'eau (pieces/marsh_piers.py, bacove).
        const ahead = place.east ? 1 : -1, standX = place.x - ahead * 0.85, deck = 0.4;
        const blink = (frames + route.seed * 97) % 240 < 8;
        const pose = blink ? "blink0" : `idle${Math.floor(frames / 20) % 4}`;
        sprites.push({ nom: `${route.figure}_${place.east ? "e" : "o"}_${pose}`, x: standX, y: laneY + 0.005, haut: deck, reflet: true, tri: laneY + 0.005 });
        const handX = standX + ahead * 0.22, handY = laneY - deck - 0.9, surface = laneY - 0.05;
        let tipX = standX - ahead * 0.3, tipY = surface;
        if (place.moving) {
          const stroke = ((frames + route.seed * 40) % STROKE) / STROKE;
          if (stroke < 0.7) tipX = standX + ahead * (0.4 - 1.5 * stroke / 0.7);
          else {
            const back = (stroke - 0.7) / 0.3;
            tipX = standX + ahead * (-1.1 + 1.5 * back);
            tipY = surface - Math.sin(Math.PI * back) * 0.6;
          }
        }
        traits.push({ x0: handX, y0: handY, x1: tipX, y1: tipY, ep: 0.07, coul: POLE });
      }
    }
    return { step, image };
  }
