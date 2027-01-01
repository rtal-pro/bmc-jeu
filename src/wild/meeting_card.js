  // src/wild/meeting_card.js
  // La carte de la bestiole rencontrée (D47) : elle bouge dans son cadre, avec son type, sa rareté, son niveau et sa Forme,
  // dans l'habillage de l'inventaire.
  function createMeetingCard(panel, profile) {
    const canvas = panel.querySelector("canvas"), name = panel.querySelector(".qui"), plates = panel.querySelector(".plaques"), bar = panel.querySelector(".forme"), pen = canvas.getContext("2d");
    let kind = null, timer = 0;
    panel.style.setProperty("--dore", `url(${bagImage("img/b-or.png")})`);
    panel.style.setProperty("--sombre", `url(${bagImage("img/b-cr.png")})`);
    const plate = (text, look = "", image = "") => {
      const node = document.createElement("span");
      node.className = `plaque ${look}`;
      if (image) node.append(Object.assign(new Image(), { src: image, alt: "" }));
      node.append(text);
      return node;
    };
    function draw() {
      if (!kind || panel.hidden) {
        clearInterval(timer);
        timer = 0;
        return;
      }
      const image = PIECE_IMAGES[`wild_${kind.code.slice(4)}`], { idle, times } = kind;
      let left = performance.now() % times.reduce((total, time) => total + time, 0), index = 0;
      while (index < times.length - 1 && left >= times[index]) left -= times[index++];
      const frame = idle[index % idle.length];
      const size = image.height;
      if (canvas.width !== size) canvas.width = canvas.height = size;
      pen.imageSmoothingEnabled = false;
      pen.clearRect(0, 0, size, size);
      pen.drawImage(image, frame * size, 0, size, size, 0, 0, size, size);
    }
    return function show(actor) {
      const { gone } = actor, mine = gone && profile.creatures.findLast((one) => one.code === actor.kind.code);
      kind = actor.kind;
      const tier = FISHING.tiers.indexOf(fishingRank(kind));
      name.textContent = kind.name;
      plates.replaceChildren(...(kind.types ?? kind.type).split("/").map((type) => plate(type, `type-${type.toLowerCase()}`, bagImage(`img/t_${type}.png`))), plate(kind.rarity, `rare-${tier}`),
        plate(`Niv. ${(mine ?? actor).level}`, "or"), ...mine ? [plate(`XP ${mine.xp}/${100 + 20 * (mine.level - 1)}`, "xp")] : []);
      bar.classList.toggle("moyen", actor.forme <= 50 && actor.forme > 20);
      bar.classList.toggle("bas", actor.forme <= 20);
      bar.querySelector("u").style.width = `${actor.forme}%`;
      bar.querySelector("b").textContent = `${actor.forme} %`;
      panel.classList.toggle("prise", !!mine);
      panel.dataset.rang = tier;
      timer ||= setInterval(draw, 60);
    };
  }
