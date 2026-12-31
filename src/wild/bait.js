  // src/wild/bait.js
  // L'appât (D42, D54). Un appui court le pose à terre devant Quinquin. Un appui long, ou face à l'eau, le lance avec la jauge de
  // la pêche (src/app/angling.js). Dans l'eau il coule ; il ne reste que des ronds, et c'est à la ligne de viser juste à côté.
  // Seules viennent les bestioles de la zone dont le type l'aime. L'appât est permanent : il revient au sac.
  // context : { game, wildlife, actions, sow, say, profile }.
  function createBait(context) {
    const { game, wildlife, actions, sow, say } = context, hero = game.heros, ID = "bouillette";
    const thing = LEVEL_DATA.common.things.find((one) => one.id === ID);
    let laid = null, press = null;
    const space = () => espaceCourant(game);
    const ready = () => !laid && !actions.busy() && !hero.mouv && !game.dialogue && !game.transition;
    const wet = (x, y) => !!TYPES[caseEn(space(), x, y)?.type]?.eau;
    const fits = (x, y) => {
      const cell = caseEn(space(), x, y);
      return !!cell && !cell.bloque && cell.type !== "porte" && !(wet(x, y) && cell.decor);
    };
    const front = () => [hero.x + DX[hero.dir], hero.y + DY[hero.dir]];
    const put = (x, y, flight) => {
      laid = { x, y, wet: wet(x, y), age: 0, flight, fromX: hero.x + 0.5, fromY: hero.y + 0.4, state: "flying" };
    };
    const noRoom = () => say("Pas la place de poser l’appât ici.");
    function aim() {
      press.aiming = true;
      if (actions.angling.throwBait({ fits, held: () => !!press, drop: (x, y) => put(x, y, WILD.bait.flight) })) return;
      press = null;
      noRoom();
    }
    function hold() {
      if (laid) {
        say("La Bouillette est déjà posée.");
        return;
      }
      if (wildlife.space !== space()) {
        say("Il n’y a pas de bestiole à attirer ici.");
        return;
      }
      if (!ready()) return;
      press = { age: 0 };
      if (wet(...front())) aim();
    }
    function release() {
      if (!press) return;
      const { aiming } = press, [x, y] = front();
      press = null;
      if (aiming || !ready()) return;                      // la jauge le lance d'elle-même
      if (!fits(x, y)) noRoom();
      else actions.perform("bait", [12, 12, 12, 12, 12, 21], { 4: () => put(x, y, 1) });     // ses durées (0,20 s par image)
    }

    function pickGuest() {
      const kinds = wildlife.drawn(laid.x, laid.y, thing.types, laid.wet), path = wildlife.pathTo(laid.x, laid.y, laid.wet);
      if (!kinds.length || path.length < 2) return null;
      const weights = kinds.map((species) => WILD.weight[wildlife.data.species[species].rarity]);
      let left = Math.random() * weights.reduce((total, weight) => total + weight, 0), index = 0;
      while (index < kinds.length - 1 && left >= weights[index]) left -= weights[index++];
      return wildlife.invite(kinds[index], path, laid.wet);
    }
    function call() {
      laid.guest = pickGuest();
      if (laid.guest) laid.state = "coming";
      else {
        say("Personne ne vient : aucune bestiole d’ici n’aime la Bouillette.");
        laid.state = "ending";
        laid.until = laid.age + 60;
      }
    }
    const ring = (retard, size) => sow({ nom: "onde", x: laid.x + 0.5, y: laid.y + 0.6, retard, duree: 60, ech0: 0.2, ech1: size, a: 0.8, couche: "sol" });
    // Dans l'eau, l'appât attire des taches, une à une, et ne dit rien : qui sait s'il y a quelqu'un ?
    function soak() {
      const { shadows, every } = WILD.bait.water;
      laid.guests = laid.guests.filter((guest) => wildlife.all().includes(guest));
      if (laid.age >= laid.until && laid.called < shadows) {
        const guest = pickGuest();
        laid.called++;
        laid.until = laid.age + every[0] + Math.floor(Math.random() * (every[1] - every[0]));
        if (guest) laid.guests.push(Object.assign(guest, { feeding: true, home: { x: laid.x, y: laid.y } }));
      }
      if (laid.age % 80 === 0) ring(0, 0.6);
      if (laid.guests.some((guest) => guest.hooked)) laid.end = Math.max(laid.end, laid.age + 300);
      if (laid.age < laid.end) return;
      laid.guests.forEach(wildlife.dismiss);
      laid = null;
    }

    function step() {
      if (press && !press.aiming && ++press.age >= WILD.bait.longPress && ready()) aim();
      if (!laid) return;
      laid.age++;
      if (wildlife.space !== space()) {
        laid = null;
        return;
      }
      if (laid.state === "coming" && !wildlife.all().includes(laid.guest)) {       // adoptée ou battue en chemin : personne ne viendra
        laid = null;
        return;
      }
      if (laid.state === "flying" && laid.age >= laid.flight) {
        const [least, most] = WILD.bait.wait;
        laid.state = "waiting";
        laid.until = laid.age + least + Math.floor(Math.random() * (most - least));
        if (!laid.wet) return;
        Object.assign(laid, { state: "soaking", guests: [], called: 0, end: laid.age + WILD.bait.water.last });
        for (let i = 0; i < 2; i++) ring(i * 10, 1.1);
      } else if (laid.state === "soaking") soak();
      else if (laid.state === "waiting" && laid.age >= laid.until) call();
      else if (laid.state === "coming" && !laid.guest.path && !laid.guest.move) {
        laid.state = "eating";
        laid.until = laid.age + WILD.bait.eat;
        if (laid.guest.x !== laid.x) laid.guest.left = laid.x < laid.guest.x;
        say(`${laid.guest.kind.name} vient goûter !`);
      } else if (laid.state === "eating" && laid.guest.held) laid.until = laid.age + 60;       // engagée : elle ne file pas
      else if ((laid.state === "eating" || laid.state === "ending") && laid.age >= laid.until) {
        if (laid.guest) wildlife.dismiss(laid.guest);
        laid = null;
      }
    }

    function draw(sprites) {
      if (!laid || laid.state === "soaking") return;       // au fond de l'eau, on ne le voit plus
      const share = laid.state === "flying" ? Math.min(1, laid.age / laid.flight) : 1;
      sprites.push({ nom: `bmc_${ID}`, x: laid.fromX + (laid.x + 0.5 - laid.fromX) * share, y: laid.fromY + (laid.y + 0.75 - laid.fromY) * share,
        haut: Math.sin(Math.PI * share) * 1.1, ech: WILD.bait.size, ombre: true, tri: laid.y + 0.75 });
    }
    // Un appât trempe près de (x, y) et peut encore faire venir quelqu'un : la ligne patiente (D47).
    const near = (x, y) => !!laid?.wet && laid.called < WILD.bait.water.shadows && Math.hypot(laid.x + 0.5 - x, laid.y + 0.5 - y) <= WILD.bait.water.near;
    return { near, hold, release, step, draw, cancel: () => {
      if (press?.aiming) actions.angling.close();
      press = null;
    }, state: () => laid && { state: laid.state, x: laid.x, y: laid.y, wet: laid.wet, guest: laid.guest?.kind.name ?? null, guests: laid.guests?.length ?? 0 } };
  }
  // Le bouton de l'appât, à côté du sac : appui court, il le pose ; appui long, il vise, puis lance. Au clavier : F.
  function dressBaitButton(button, bait, skin) {
    const image = document.createElement("canvas"), place = skin.places.bmc_bouillette;
    image.width = image.height = 40;
    const context = image.getContext("2d");
    context.imageSmoothingEnabled = false;
    if (place) context.drawImage(skin.planche, place.x, place.y, place.w, place.h, 0, 0, 40, 40);
    button.type = "button";
    button.className = "rapide appat-pose";
    button.setAttribute("aria-label", "Bouillette : toucher pour la poser, tenir pour la lancer");
    button.append(image);
    const up = () => {
      button.classList.remove("actif");
      bait.release();
    };
    button.addEventListener("pointerdown", (event) => {
      event.preventDefault();
      event.stopPropagation();
      button.classList.add("actif");
      bait.hold();
    });
    for (const name of ["pointerup", "pointercancel"]) addEventListener(name, up);
    addEventListener("keyup", (event) => {
      if (event.code === "KeyF") up();
    });
    addEventListener("blur", bait.cancel);
    button.addEventListener("contextmenu", (event) => event.preventDefault());
  }
