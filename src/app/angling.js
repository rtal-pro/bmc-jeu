  // src/app/angling.js
  // La pêche (D47) : on tient le bouton, la jauge monte et le repère s'éloigne sur l'eau (les flèches le décalent) ; on
  // lâche, la ligne part. Une tache assez près vient au bouchon ; sinon l'appât de la ligne peut en faire venir une ; sans
  // appât, la ligne ramène un objet. On ferre, on mouline sans casser le fil, puis on arrête le curseur dans le vert (la
  // jauge de Rodolphe, D43). Rien ne dit jamais s'il y a quelqu'un dans l'eau. Règles : src/core/fishing.js ; dessin :
  // src/app/angling_view.js.
  // L'appât se lance avec la même jauge (D54, src/wild/bait.js) : act.bait, étapes arm puis toss.
  // act.stage : arm, toss, cast, wait, bite, reel, aim, held, land, miss.
  function createAngling(context) {
    const { game, profile, random, play, finish, fx, wildlife } = context, hero = game.heros;
    const REACH = 5, SIDE = 2, TOSS = [6, 14, 12], ARM = 64, FLIGHT = 33, STRAY = 1500;
    const across = () => hero.dir < 2 ? [1, 0] : [0, 1];
    let act = null;

    const waterAt = (x, y) => {
      const cell = caseEn(espaceCourant(game), x, y);
      return !!cell && !cell.bloque && TYPES[cell.type].eau;
    };
    const cellAt = (ahead, side) => {
      const [sideX, sideY] = across();
      return [hero.x + DX[hero.dir] * ahead + sideX * side, hero.y + DY[hero.dir] * ahead + sideY * side];
    };
    // Jusqu'où l'eau s'étend droit devant, `side` cases sur le côté.
    function reachable(side) {
      let far = 0;
      while (far < REACH && waterAt(...cellAt(far + 1, side))) far++;
      return far;
    }
    // Les distances où l'on peut lancer : l'eau d'un seul tenant pour la ligne, toute case libre pour l'appât.
    const distances = (side) => act.bait ? [1, 2, 3, 4, 5].filter((ahead) => ahead <= REACH && act.bait.fits(...cellAt(ahead, side))) : Array.from({ length: reachable(side) }, (_, i) => i + 1);
    const spotAt = (ahead, side = 0) => {
      const [x, y] = cellAt(ahead, side);
      return { x: x + 0.5, y: y + 0.62 };
    };
    const stage = (name) => Object.assign(act, { stage: name, time: 0 });

    function begin() {
      play("cast", [1], {}, null, { fishing: true, stage: "arm", side: 0, distance: 1, power: 0, tension: 0, progress: 0, surge: 0, shadow: null, round: null });
    }
    // bait : { fits(x, y), held(), drop(x, y) } ; faux s'il n'y a pas de place devant lui.
    function throwBait(bait) {
      act = { bait };
      if (!distances(0).length) {
        act = null;
        return false;
      }
      play("toss", [1], {}, null, { fishing: true, bait, stage: "arm", side: 0, distance: 1, power: 0, shadow: null, round: null });
      return true;
    }
    // La tache qui venait reprend sa vie, ou file si elle a senti l'hameçon.
    function letGo(scared) {
      const { shadow } = act;
      if (!shadow) return;
      Object.assign(shadow, { hooked: false, netted: false });
      if (scared) wildlife.flee(shadow);
      act.shadow = null;
    }
    function close() {
      if (!act?.fishing) return;
      letGo(false);
      context.release();
      act = null;
    }
    function fail(reason, scared = true) {
      letGo(scared);
      act.failure = reason;
      stage("miss");
    }

    function arm(input) {
      const swing = act.time / ARM % 2;
      act.power = swing < 1 ? swing : 2 - swing;                    // elle monte, puis redescend : on lâche quand on veut
      if (input.dir !== null && input.dir >> 1 !== hero.dir >> 1) {
        const side = Math.max(-SIDE, Math.min(SIDE, act.side + (input.dir % 2 ? 0.07 : -0.07) * (hero.dir < 2 ? 1 : -1)));
        if (distances(Math.round(side)).length) act.side = side;
      }
      const side = Math.round(act.side), list = distances(side);
      act.far = list.length;
      act.distance = list[Math.round(Math.max(0, act.power - 0.12) / 0.88 * (list.length - 1))];
      act.spot = spotAt(act.distance, side);
      if ((act.bait ? act.bait.held() : input.held) || act.time < 5) return;
      stage(act.bait ? "toss" : "cast");
    }

    // Le bouchon flotte : qui vient ?
    function wait() {
      const { spot } = act, x = Math.floor(spot.x), y = Math.floor(spot.y);
      if (act.shadow && !wildlife.all().includes(act.shadow)) act.shadow = null;
      if (!act.shadow && act.time % 15 === 1) {
        act.shadow = wildlife.shadowNear(spot.x, spot.y);
        if (act.shadow) {
          act.shadow.hooked = true;
          wildlife.lure(act.shadow, x, y);
          act.bites = null;
        }
      }
      if (act.shadow) {
        if (act.shadow.path || act.shadow.move) return;
        act.bites ??= act.time + 45 + Math.floor(random() * 130);    // elle tourne autour, puis mord
        if (act.time >= act.bites) bite([act.shadow.kind]);
        return;
      }
      if (act.time < act.patience || context.baitNear(spot.x, spot.y)) return;
      if (context.prize(spot.x, spot.y)) return bite(null);         // une quête attend ce qui flotte ici (D67)
      const kinds = profile.bait && !GROUND_BAITS.includes(profile.bait) ? wildlife.fishable(x, y, profile.bait).filter((kind) => ITEMS[profile.bait].types?.includes(kind.type)) : [];
      // Dans une eau où rien d'autre ne vit, une bestiole rare reste rare.
      const alone = kinds.length && kinds.every((kind) => kind.bait);
      if (!kinds.length || alone && random() * 100 >= FISHING.weights[FISHING.tiers.indexOf(fishingRank(kinds[0]))]) {
        bite(null);
        return;
      }
      const { kind } = drawCatch(kinds, random), path = wildlife.pathTo(x, y, true, 6);
      if (path.length < 2) bite([kind]);
      else act.shadow = Object.assign(wildlife.invite(wildlife.data.species.indexOf(kind), path, true), { hooked: true });
    }
    function bite(kinds) {
      act.round = newCast(kinds, random);
      const prize = !kinds && context.prize(act.spot.x, act.spot.y);
      if (prize) Object.assign(act.round.pick, { item: prize.item, prize: prize.id });
      stage("bite");
      if (act.shadow) act.shadow.netted = true;                      // elle est au bout du fil : c'est lui qui la dessine
      fx.splash(act.spot.x, act.spot.y, 0.45);
    }

    // Mouliner : tenir ramène et tend le fil ; quand elle tire, il rougit : on lâche, ou il casse.
    function reel(input) {
      const { strength } = act.round.pick, far = 0.7 + act.distance * 0.3;
      if (act.surge > 0) act.surge--;
      else if (--act.calm <= 0) {
        act.surge = 26 + Math.round(random() * 26 * strength);
        act.calm = 45 + Math.round(random() * 60);
      }
      const pulling = act.surge > 0;
      if (input.held) {
        act.tension += (pulling ? 0.021 : 0.0035) * strength;
        act.progress += (pulling ? 0.002 : 0.0092) / far;
      } else {
        act.tension -= 0.022;
        if (pulling) act.progress -= 0.0022 * strength;
      }
      act.reeling = input.held;
      act.tension = Math.max(0, act.tension);
      act.progress = Math.max(0, act.progress);
      const { x, y } = floatSpot(act);
      if (act.time % (pulling ? 8 : 24) === 0) context.sow({ nom: "onde", x, y, duree: 50, ech0: 0.25, ech1: pulling ? 1 : 0.6, a: 0.8, couche: "sol" });
      if (act.tension >= 1) fail("snap");
      else if (act.time > STRAY && !input.held) fail("gone");
      else if (act.progress >= 1) {
        stage("aim");
        fx.splash(x, y, 0.7);
      }
    }
    // Où est la prise : elle se rapproche de la berge à mesure qu'on ramène, et zigzague quand elle tire.
    function floatSpot(current) {
      const near = spotAt(0.8), { spot, progress } = current, sway = current.surge > 0 ? Math.sin(current.time * 0.4) * 0.16 : 0;
      return { x: spot.x + (near.x - spot.x) * progress + (hero.dir < 2 ? sway : 0), y: spot.y + (near.y - spot.y) * progress + (hero.dir < 2 ? 0 : sway * 0.6) };
    }

    function step(current, input) {
      act = current;
      act.time++;
      const age = act.time / 60;
      if (act.stage === "arm") arm(input);
      else if (act.stage === "toss") {
        if (act.time === TOSS[0]) act.bait.drop(...cellAt(act.distance, Math.round(act.side)));
        if (act.time >= TOSS[0] + TOSS[1] + TOSS[2]) {
          context.release();
          act = null;
          return;
        }
      } else if (act.stage === "cast") {
        if (act.time < FLIGHT) return pose();
        stage("wait");
        fx.splash(act.spot.x, act.spot.y, 0.5);
        act.patience = Math.round(60 * (FISHING.waitMin + random() * (FISHING.waitMax - FISHING.waitMin)));
      } else if (act.stage === "wait") {
        if (input.dir !== null) return close();
        if (input.action) fail("early", false);
        else wait();
      } else if (act.stage === "bite") {
        if (input.action) {
          stage("reel");
          Object.assign(act, { tension: 0.2, progress: 0, surge: 0, calm: 40 });
          fx.splash(act.spot.x, act.spot.y, 1);
        } else if (age > FISHING.hookWindow) fail("late");
      } else if (act.stage === "reel") reel(input);
      else if (act.stage === "aim") {
        if (!input.action || act.time < 12) return pose();
        act.frozen = fishingCursor(act.round, age);
        if (act.frozen >= act.round.low && act.frozen <= act.round.high) stage("held");
        else fail("miss");
      } else if (act.stage === "held" && age >= 0.33) {
        stage("land");
        const { x, y } = floatSpot(act);
        fx.splash(x, y, 1.1);
      } else if (act.stage === "land" && age >= 1.55) return landed();
      else if (act.stage === "miss" && age >= 1.42) {
        context.release();
        act = null;
        return;
      }
      pose();
    }
    // Ses images (sources/peche/world.js, which) ; l'élan et le moulinet prennent ses poses les plus proches.
    const sequence = (count, time, each) => Math.min(count - 1, Math.floor(time / each));
    function pose() {
      const age = act.time / 60, show = (clip, index) => Object.assign(act, { clip, index });
      const swing = Math.floor(age * 3) % 2;
      if (act.stage === "arm") show(act.bait ? "toss" : "cast", act.power < 0.5 ? 0 : 1);
      else if (act.stage === "toss") show("toss", act.time < TOSS[0] ? 1 : act.time < TOSS[0] + TOSS[1] ? 2 : 3);
      else if (act.stage === "cast") show("cast", Math.min(4, 1 + sequence(4, age, 0.12)));
      else if (act.stage === "wait") show("wait", swing ? 0 : 1);
      else if (act.stage === "bite") show("bite", 0);
      else if (act.stage === "reel") show("aim", act.reeling ? 1 + Math.floor(age * 7) % 2 : 0);
      else if (act.stage === "aim" || act.stage === "held") show("aim", age < 0.19 ? 0 : swing ? 2 : 1);
      else if (act.stage === "land") show("land", age < 0.83 ? sequence(5, age, 0.165) : age > 1.14 ? 6 : 5);
      else show("miss", age < 0.3 ? 0 : age < 0.52 ? 1 : 2);
    }
    function landed() {
      const { pick } = act.round, near = act.shadow;
      act = null;
      finish();
      if (pick.prize) context.hauled(pick.prize);
      else if (pick.item) {
        const count = addItem(profile, pick.item, 1);
        context.took(pick.item, count, true);
        context.say(count ? `${ITEMS[pick.item].name} × 1 dans le sac.` : "Tu en as déjà 99 : tu la remets à l’eau.");
      } else context.meetCaught(wildlife.land(pick.kind, near));
    }

    addEventListener("keydown", (event) => {
      if (event.code === "Escape") close();
    });
    const view = createAnglingView({ hero, wildlife, floatSpot });
    return {
      begin,
      throwBait,
      step,
      draw: view.draw,
      overlay: (target, box, width, height, foot) => act?.fishing && view.overlay(act, target, box, width, height, foot),
      close,
      isOpen: () => !!act?.fishing,
      // Un toucher sur la scène compte quand il y a quelque chose à saisir, jamais pendant l'attente.
      ready: () => act?.stage === "aim" || act?.stage === "bite",
      state: () => act && { stage: act.stage, time: act.time, power: act.power, distance: act.distance, spot: act.spot, tension: act.tension, progress: act.progress, pulling: act.surge > 0,
        shadow: act.shadow?.kind.name ?? null, round: act.round, cursor: act.round && fishingCursor(act.round, act.time / 60), failure: act.failure }
    };
  }
