  // src/app/action_fx.js
  // Les effets des gestes (D39), dans la DA du labo de combat : éclats en étoile, anneau, poussière, couronne d'eau (images :
  // art/pieces/action_fx.py), la traînée de l'outil, et ce qui passe de l'eau ou de l'air à Quinquin. context : { sow, random }.
  function createActionFx({ sow, random }) {
    const TRAIL_LENGTH = 9;
    let trail = [];
    const around = (count, draw) => {
      for (let i = 0; i < count; i++) draw(i * 6.283 / count + random() * 0.5, 0.75 + random() * 0.5);
    };
    return {
      // L'éclat d'une réussite : un anneau qui s'ouvre, des étoiles qui partent en rond.
      burst(x, y, stars = 7) {
        sow({ nom: "fx_ring", x, y, duree: 18, ech0: 0.25, ech1: 1.5, a: 1, tri: 1e5 });
        around(stars, (angle, speed) => sow({ nom: "fx_star", x, y, vx: Math.cos(angle) * 0.055 * speed, vy: Math.sin(angle) * 0.045 * speed,
          grav: 6e-4, duree: 22 + Math.floor(random() * 10), ech0: 1.05, ech1: 0.25, a: 1.6, tri: 1e5 }));
      },
      dust(x, y, count = 5) {
        around(count, (angle, speed) => sow({ nom: "fx_puff", x: x + Math.cos(angle) * 0.12, y: y + Math.sin(angle) * 0.05, vx: Math.cos(angle) * 0.022 * speed,
          vy: Math.sin(angle) * 0.007 - 0.006, duree: 24, ech0: 0.55, ech1: 1.1, a: 0.9, tri: y + 0.3 }));
      },
      // L'eau qui gicle : la couronne, image par image, des gouttes, deux rides.
      splash(x, y, size = 1) {
        for (let i = 0; i < 4; i++) sow({ nom: `fx_crown${i}`, x, y, retard: i * 5, duree: 5, ech0: size, ech1: size, a: 3, tri: y + 0.1 });
        for (let i = 0; i < 2; i++) sow({ nom: "onde", x, y, retard: i * 9, duree: 55, ech0: 0.25 * size, ech1: 1.3 * size, a: 0.85, couche: "sol" });
        around(Math.round(6 * size), (angle, speed) => sow({ nom: "goutte", x, y: y - 0.1, vx: Math.cos(angle) * 0.03 * speed, vy: -0.05 - random() * 0.05,
          grav: 5e-3, duree: 30, a: 1, teinte: [0.85, 0.95, 1], tri: y + 0.2 }));
      },
      // La traînée : les dernières places de la tête de l'outil, la plus vieille la plus fine.
      follow: (x, y) => {
        trail.push([x, y]);
        if (trail.length > TRAIL_LENGTH) trail.shift();
      },
      fade: () => trail.shift(),
      trail(lines) {
        for (const [width, colour] of [[0.2, [0.55, 0.88, 1, 0.3]], [0.09, [1, 1, 1, 0.75]]]) {
          for (let i = 1; i < trail.length; i++) {
            const share = i / trail.length;
            lines.push({ x0: trail[i - 1][0], y0: trail[i - 1][1], x1: trail[i][0], y1: trail[i][1], ep: width * share, coul: [...colour.slice(0, 3), colour[3] * share] });
          }
        }
      },
      // Ce qu'il brandit : l'objet éclôt, rebondit, et des étoiles tournent autour.
      trophy(id, x, y, age, sprites) {
        const pop = Math.min(1, age / 8) * (1 + 0.45 * Math.exp(-age / 7) * Math.cos(age * 0.5)), high = y - 1.5 - Math.sin(age * 0.08) * 0.04;
        for (let i = 0; i < 6; i++) {
          const angle = i * 1.047 + age * 0.045, twinkle = 0.45 + 0.4 * Math.sin(age * 0.22 + i * 2.1);
          sprites.push({ nom: "fx_star", x: x + Math.cos(angle) * 0.78, y: high - 0.35 + Math.sin(angle) * 0.55, ech: Math.max(0.1, twinkle) * Math.min(1, age / 10), tri: 1e5 });
        }
        sprites.push({ nom: itemPicture(id), x, y: high, ech: 1.15 * pop, tri: 1e5 + 1 });
      }
    };
  }

  // L'image d'une animation dont les poses clés durent `durations` : l'art a peint des poses entre deux clés
  // (art/kit/action_poses.py), on avance donc sans à-coup de l'une à l'autre.
  function clipFrame(clip, durations, index, time) {
    const count = FIGURES.heros_act.poses[clip], steps = durations.length > 1 ? (count - 1) / (durations.length - 1) : 0;
    return Math.min(count - 1, Math.floor((index + Math.min(0.999, time / durations[index])) * steps));
  }
  // Le bout de l'outil, en cases depuis le pied (« bouts » de l'index, en centièmes).
  function toolTip(dir, clip, frame) {
    const tips = FIGURES.heros_act.tips["snoe"[dir]][clip];
    return tips ? [tips[frame * 2] / 100, tips[frame * 2 + 1] / 100] : null;
  }
