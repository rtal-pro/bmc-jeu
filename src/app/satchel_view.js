  // src/app/satchel_view.js
  // Autour du sac (D39) : le bouton rapide (l'outil en main), le bouton du sac, ce qu'on vient de ramasser. Le sac ouvert est
  // l'écran de Rodolphe (src/app/bag_screen.js, D44) ; le jeu s'arrête tant qu'il est ouvert, comme pour le catalogue.
  function createSatchelView(profile, skin, extra = [], hour = () => 12, atRefuge = () => false) {
    const quick = el("quick"), choices = el("quickChoices"), feed = el("lootFeed");
    let drawn = "", choicesOpen = false;
    const TOOL_NAMES = { rod: "Canne", net: "Épuisette", sickle: "Serpe" };

    function picture(id, size = 32) {
      const image = document.createElement("canvas"), place = skin.places[itemPicture(id)];
      image.width = image.height = size;
      const context = image.getContext("2d");
      context.imageSmoothingEnabled = false;
      if (place) context.drawImage(skin.planche, place.x, place.y, place.w, place.h, 0, 0, size, size);
      return image;
    }
    function button(className, label, onPress, ...content) {
      const made = document.createElement("button");
      made.type = "button";
      made.className = className;
      made.setAttribute("aria-label", label);
      made.append(...content);
      made.addEventListener("click", (event) => {
        event.stopPropagation();
        onPress();
      });
      return made;
    }
    const screen = createBagScreen(profile, picture, () => toggle(false), hour, atRefuge, () => toggle(true, "journal"));
    const journal = createJournal(profile, picture, () => toggle(false));
    const isOpen = () => screen.isOpen() || journal.isOpen();
    // Son dessin du sac, sur le bouton.
    const bagIcon = new Image();
    bagIcon.src = screen.icon();
    bagIcon.alt = "";

    function equip(tool) {
      profile.equipped = tool;
      choicesOpen = false;
      refresh();
    }
    // L'outil suivant, dans l'ordre : l'automatique, puis ceux qu'il a.
    function cycle() {
      const owned = [null, ...TOOLS.filter((tool) => profile.tools[tool])];
      equip(owned[(owned.indexOf(profile.equipped) + 1) % owned.length]);
    }
    function equipAt(index) {
      const tool = [null, ...TOOLS][index];
      if (tool === null || profile.tools[tool]) equip(tool);
    }

    function drawQuick() {
      quick.classList.toggle("sans-sac", !profile.story.bag);
      const tool = profile.equipped;
      const held = button("rapide", `Outil en main : ${tool ? TOOL_NAMES[tool] : "automatique"}. Changer`, () => {
        choicesOpen = !choicesOpen;
        refresh();
      }, tool ? picture(tool, 40) : badgeAuto());
      const bag = button("rapide sac", "Ouvrir le sac", () => toggle(true), bagIcon);
      quick.replaceChildren(...extra, held, bag);
      choices.hidden = !choicesOpen;
      if (!choicesOpen) return;
      const tools = document.createElement("div");
      tools.className = "choix";
      tools.append(choice("Auto", tool === null, () => equip(null), badgeAuto()));
      for (const owned of TOOLS) if (profile.tools[owned]) tools.append(choice(TOOL_NAMES[owned], tool === owned, () => equip(owned), picture(owned, 40)));
      choices.replaceChildren(tools);
    }
    const badgeAuto = () => {
      const mark = document.createElement("span");
      mark.className = "auto";
      mark.textContent = "Auto";
      return mark;
    };
    function choice(name, active, onPress, ...content) {
      const made = button("case", name, onPress, ...content), label = document.createElement("small");
      label.textContent = name;
      made.append(label);
      made.setAttribute("aria-pressed", String(active));
      return made;
    }
    function refresh() {
      drawn = JSON.stringify([profile.slots, profile.bricks, profile.tools, profile.equipped, profile.bait, profile.story.bag]);
      drawQuick();
    }
    function toggle(open = !isOpen(), first, page) {
      if (open && first !== "journal" && !profile.story.bag) return;            // il est resté dans la chambre (D62)
      choicesOpen = false;
      if (first === "journal" || !open) screen.close();
      if (!open) journal.close();
      else if (first === "journal") journal.open(page);
      else screen.open(first);
      refresh();
    }

    // « +2 Planche » : les mêmes objets s'ajoutent sur la même ligne tant qu'elle est à l'écran.
    const lines = new Map();
    function note(id, count, frame) {
      let line = lines.get(id);
      if (!line) {
        line = { node: document.createElement("div"), count: 0 };
        line.text = document.createElement("span");
        line.node.append(picture(id, 28), line.text);
        feed.append(line.node);
        lines.set(id, line);
      }
      line.count += count;
      line.until = frame + 150;
      line.text.textContent = `+${line.count} ${ITEMS[id].name}`;
    }
    function step(frame, place) {
      if (/opal/.test(place) && !profile.towns.includes(2)) profile.towns.push(2);      // la ville s'ouvre dans ses Bricoles
      for (const [id, line] of lines) {
        if (frame < line.until) continue;
        line.node.remove();
        lines.delete(id);
      }
      if (frame % 10 === 0 && drawn !== JSON.stringify([profile.slots, profile.bricks, profile.tools, profile.equipped, profile.bait, profile.story.bag])) refresh();
    }
    refresh();
    return { toggle, cycle, equipAt, note, step, refresh, isOpen, closeChoices: () => {
      if (!choicesOpen) return;
      choicesOpen = false;
      refresh();
    } };
  }

  // La jauge d'élan, au-dessus de Quinquin.
  function drawActionOverlay(context, view, hero, gauges) {
    const toScreenX = (x) => (x - view.camX) * view.px, toScreenY = (y) => (y - view.camY) * view.px;
    const pill = (x, y, width, height, colour) => {
      context.fillStyle = colour;
      context.beginPath();
      context.roundRect(x, y, width, height, height / 2);
      context.fill();
    };
    if (!gauges) return;
    const width = 74, x = toScreenX(hero.x) - width / 2, y = toScreenY(hero.y - 1.95);
    if (gauges.power !== void 0) {
      pill(x - 2, y - 2, width + 4, 11, "rgba(14, 20, 34, 0.82)");
      pill(x, y, Math.max(7, width * gauges.power), 7, gauges.power >= 1 ? "#ffd35a" : "#9cc9f1");
    }
  }
