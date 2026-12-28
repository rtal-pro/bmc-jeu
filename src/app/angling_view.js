  // src/app/angling_view.js
  // La pêche à l'écran (D43, D47) : le fil, le bouchon, la prise, et les jauges au style de Rodolphe
  // (sources/peche : world.js, hud.js). context : { hero, wildlife, floatSpot(act) }.
  function createAnglingView({ hero, wildlife, floatSpot }) {
    const FAILURES = { early: "Trop tôt !", late: "Trop tard !", miss: "À côté !", snap: "Le fil a cassé !", gone: "Décroché !" };
    // Un fil en courbe, comme le sien : sombre dessous, clair dessus ; heat (0 à 1) : il rougit.
    function thread(lines, x0, y0, x1, y1, heat = 0, sag = 5 / 48) {
      const middleX = (x0 + x1) / 2, middleY = (y0 + y1) / 2 + sag, count = 8;
      const at = (share, from, middle, to) => (1 - share) ** 2 * from + 2 * share * (1 - share) * middle + share ** 2 * to;
      for (const [width, colour] of [[2 / 48, [0.1, 0.15, 0.22, 0.66]], [(0.9 + heat) / 48, [1, 1 - 0.75 * heat, 0.95 - 0.8 * heat, 1]]]) for (let i = 0; i < count; i++) {
        lines.push({ x0: at(i / count, x0, middleX, x1), y0: at(i / count, y0, middleY, y1), x1: at((i + 1) / count, x0, middleX, x1), y1: at((i + 1) / count, y0, middleY, y1), ep: width, coul: colour });
      }
    }
    // Un rond sur l'eau, rayon en points de son labo (48 par case).
    function ring(lines, x, y, radius, colour = [0.89, 1, 1, 0.9], width = 0.03) {
      for (let i = 0; i < 14; i++) {
        const one = i * Math.PI / 7, two = (i + 1) * Math.PI / 7, wide = radius / 48;
        lines.push({ x0: x + Math.cos(one) * wide, y0: y + Math.sin(one) * wide * 0.5, x1: x + Math.cos(two) * wide, y1: y + Math.sin(two) * wide * 0.5, ep: width, coul: colour });
      }
    }
    function sparkle(lines, x, y, size, colour = [1, 0.96, 0.67, 1]) {
      const reach = size / 48;
      lines.push({ x0: x, y0: y - reach, x1: x, y1: y + reach, ep: 2 / 48, coul: colour }, { x0: x - reach, y0: y, x1: x + reach, y1: y, ep: 2 / 48, coul: colour });
    }
    function prize(act, x, y, size, sprites) {
      const { pick } = act.round;
      sprites.push({ nom: pick.item ? itemPicture(pick.item) : wildlife.showCatch(pick.kind, act.time), x, y, ech: size, tri: 1e5 });
    }
    function draw(act, clip, index, footX, footY, time, sprites, lines) {
      const { spot, stage } = act, age = act.time / 60, front = Math.max(spot?.y ?? 0, footY) + 0.01;
      if (stage === "miss") {                                 // le bouchon qui lui tourne autour (shakeOff)
        const turn = age / 1.42;
        if (turn >= 0.75) return;
        sprites.push({ nom: "stash_float", x: footX + Math.sin(turn * 5) * 22 / 48, y: footY - (80 + 30 * Math.sin(turn * 5)) / 48, ech: 0.83, tri: 1e5 });
        for (let i = 0; i < 4; i++) sparkle(lines, footX + Math.cos(turn * 10 + i * 1.57) * 25 / 48, footY + (-78 + Math.sin(turn * 10 + i * 1.57) * 8) / 48, 2, [0.84, 0.98, 1, 1]);
        return;
      }
      if (stage === "land" && age >= 0.83) {
        prize(act, footX, footY - 79 / 48, 49 / 48, sprites);
        sparkle(lines, footX + 15 / 48, footY - 89 / 48, 4);
        return;
      }
      if (!spot || stage === "toss") return;
      if (stage === "arm") {                                  // la cible : deux ronds dorés sur l'eau
        const pulse = 15 + Math.sin(time * 8) * 1.5;
        ring(lines, spot.x, spot.y, pulse + 2, [0.05, 0.14, 0.18, 0.8], 0.09);
        ring(lines, spot.x, spot.y, pulse, [1, 0.86, 0.36, 1], 0.05);
        ring(lines, spot.x, spot.y, 5, [1, 0.96, 0.8, 1], 0.04);
        return;
      }
      const [tipX, tipY] = toolTip(hero.dir, clip, index), x0 = footX + tipX, y0 = footY + tipY;
      if (stage === "cast" || stage === "wait") {
        const share = stage === "wait" ? 1 : Math.max(0, Math.min(1, (age - 0.15) / 0.4));
        if (share === 0) return;
        const x = x0 + (spot.x - x0) * share, y = y0 + (spot.y - y0) * share - Math.sin(share * Math.PI) * 30 / 48 + Math.sin(time * 5) * 1.8 / 48;
        thread(lines, x0, y0, x, y);
        if (share === 1) ring(lines, spot.x, spot.y, 6 + time * 16 % 12);
        sprites.push({ nom: "stash_float", x, y: y + 2 / 48, ech: 1.15 / 1.5, reflet: share === 1, tri: front });
        return;
      }
      if (stage === "land") {
        const from = floatSpot(act), share = Math.max(0, 1 - age / 0.83), x = x0 + (from.x - x0) * share, y = y0 + (from.y - y0) * share - Math.sin(share * Math.PI) * 30 / 48;
        thread(lines, x0, y0, x, y);
        prize(act, x, y, 44 / 48, sprites);
        return;
      }
      const at = stage === "bite" ? spot : floatSpot(act), heat = stage === "reel" ? Math.max(0, act.tension - 0.4) / 0.6 : 0;
      const x = at.x + Math.sin(time * (heat > 0.3 ? 30 : 8)) * 3 / 48, y = at.y + Math.sin(time * 12) * 2 / 48;
      const { kind } = act.round.pick;
      if (kind) sprites.push({ ...wildlife.blob(kind, act.time, act.shadow?.phase), x, y: y + 0.2, tri: at.y - 0.8 });
      thread(lines, x0, y0, x, y, heat, stage === "reel" ? 0.2 * (1 - Math.min(1, act.tension * 2)) : 5 / 48);
      ring(lines, x, y, 6 + time * 27 % 14);
    }

    const box = (target, x, y, wide, high, radius, colour) => {
      target.beginPath();
      target.roundRect(x, y, wide, high, radius);
      target.fillStyle = colour;
      target.fill();
    };
    // Son cadre (drawFishingHud) : mêmes tailles, mêmes couleurs ; rend la place de la barre. Face au nord, il passe sous Quinquin (D54).
    function frame(target, width, height, line, colour, compact) {
      const small = height < 540, wide = Math.min(width - 32, small ? 355 : 460), high = compact ? small ? 50 : 62 : small ? 58 : 76;
      const left = (width - wide) / 2, top = hero.dir === NORD ? Math.min(height - high - 60, height * 0.5 + (small ? 45 : 130)) : small ? 12 : Math.max(76, height * 0.5 - 250);
      box(target, left - 2, top - 2, wide + 4, high + 7, 13, "#0c232a");
      box(target, left, top, wide, high, 11, "#ffecbc");
      box(target, left + 2, top + 2, wide - 4, high - 4, 9, "#0e3036");
      target.font = `bold ${small ? 13 : 15}px system-ui, sans-serif`;
      target.textAlign = "center";
      target.textBaseline = "middle";
      target.fillStyle = colour;
      target.fillText(line, width / 2, top + (small ? 16 : 21));
      return { x: left + 20, y: top + (small ? 30 : 39), long: wide - 40, tall: compact ? small ? 8 : 11 : small ? 15 : 21 };
    }
    const bar = (target, { x, y, long, tall }, share, colour) => {
      box(target, x - 3, y - 3, long + 6, tall + 6, 5, "#071c23");
      box(target, x, y, long, tall, 3, "#385055");
      if (share > 0) box(target, x, y, Math.max(6, long * Math.min(1, share)), tall, 3, colour);
    };
    function overlay(act, target, view, width, height, foot) {
      const { stage, round } = act, age = act.time / 60;
      target.save();
      if (stage === "arm") {
        const place = frame(target, width, height, "Vise, puis lâche pour lancer", "#fff5d5", true);
        bar(target, place, act.power, act.power > 0.9 ? "#ffd35a" : "#7fd0f5");
        target.fillStyle = "#ffecbc";
        for (let i = 1; i < act.far; i++) target.fillRect(place.x + place.long * (0.12 + 0.88 * (i - 0.5) / (act.far - 1)), place.y, 2, place.tall);
      } else if (stage === "bite") {
        const scale = view.px / 48, x = (foot.x - view.camX) * view.px, y = (foot.y - view.camY) * view.px;
        target.textAlign = "center";
        target.font = `bold ${21 * scale}px sans-serif`;
        target.lineWidth = 4 * scale;
        target.strokeStyle = "#422028";
        target.strokeText("!", x, y - 81 * scale);
        target.fillStyle = "#ffdc55";
        target.fillText("!", x, y - 81 * scale);
        bar(target, frame(target, width, height, "Ça mord ! Ferre maintenant !", "#ffdc78", true), 1 - age / FISHING.hookWindow, "#ffb541");
      } else if (stage === "reel") {
        const pulling = act.surge > 0, hot = act.tension > 0.7;
        const place = frame(target, width, height, pulling ? "Elle tire ! Lâche du fil !" : "Tiens pour mouliner", pulling ? "#ffaf91" : "#fff5d5", false), tall = place.tall * 0.45;
        bar(target, { ...place, tall }, act.tension, hot ? "#ff5b3d" : act.tension > 0.45 ? "#ffb541" : "#27c677");
        bar(target, { ...place, y: place.y + tall + 6, tall: Math.max(3, tall - 3) }, act.progress, "#7fd0f5");
      } else if (stage === "aim" || stage === "held" || stage === "miss" && act.failure === "miss" && age < 0.8) {
        const moving = stage === "aim", good = stage === "held";
        const { x, y, long, tall } = frame(target, width, height, moving ? "Arrête le curseur dans le vert" : good ? "Bien visé !" : FAILURES.miss, moving ? "#fff5d5" : good ? "#89ffaf" : "#ffaf91", false);
        box(target, x - 3, y - 3, long + 6, tall + 6, 5, "#071c23");
        box(target, x, y, long, tall, 3, "#b54837");
        target.fillStyle = "#e77556";
        for (let i = 0; i < 21; i++) target.fillRect(x + long * i / 20, y + tall - 5, 1.5, 5);
        const low = x + long * round.low, top = x + long * round.high;
        target.fillStyle = "#27c677";
        target.fillRect(low, y, top - low, tall);
        target.fillStyle = "#b1ffb1";
        target.fillRect(low, y, top - low, 3);
        target.fillRect(low, y, 2, tall);
        target.fillRect(top - 2, y, 2, tall);
        const place = x + long * (moving ? fishingCursor(round, age) : act.frozen);
        box(target, place - 4, y - 6, 8, tall + 12, 3, "#15222d");
        box(target, place - 2, y - 5, 4, tall + 10, 1, "#fff9cf");
      } else if (stage === "miss" && age < 1.1) bar(target, frame(target, width, height, FAILURES[act.failure], "#ffaf91", true), 0, "#000");
      target.restore();
    }
    return { draw, overlay };
  }
