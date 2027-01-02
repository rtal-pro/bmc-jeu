  // src/app/quest_icons.js
  // À quoi ressemble ce que l'on cherche (D68) : la plante telle qu'elle pousse sur la carte, l'objet, le visage de l'habitant, ou la
  // bestiole — en ombre tant que Quinquin ne l'a jamais vue. target : { decor }, { item }, { who } ou { beast }, l'un des quatre.
  function createQuestIcons(profile, skin, game) {
    // Un décor en touffes n'a pas d'image à son nom : la première de ses touffes.
    const placeOf = (name) => skin.places[name] ?? skin.places[Object.keys(skin.places).find((one) => one.startsWith(`${name}_`))];
    function piece(name, size) {
      const place = placeOf(name), image = document.createElement("canvas");
      image.width = image.height = size;
      if (!place) return image;
      const pen = image.getContext("2d"), scale = Math.min(size / place.w, size / place.h), width = place.w * scale, height = place.h * scale;
      pen.imageSmoothingEnabled = false;
      pen.drawImage(skin.planche, place.x, place.y, place.w, place.h, (size - width) / 2, size - height, width, height);
      return image;
    }
    const cut = (sheet, position, size) => {
      const node = document.createElement("i");
      Object.assign(node.style, { backgroundImage: `url(${sheet})`, backgroundPosition: position, backgroundSize: size });
      return node;
    };
    const known = (code) => profile.wild.seen.includes(code);
    function icon({ decor, item, who, beast }) {
      const cell = QUEST_BOOK.faces?.cells[who];
      // Une sauvage a son portrait seul (img/b) et ses poses à part (img/a) ; une bestiole de départ, une planche de poses.
      const number = beast && Number(beast.slice(4)), single = beast && bagImage(`img/b/${number}.svg`);      // un seul dessin (D121, D126)
      const alone = beast && (single || bagImage(`img/a/${number}.png`));
      const node = beast ? cut(single || bagImage(`img/b/${number}.png`), alone ? "center" : `0 ${EVOLVED_ROWS[0] * 100 / 3}%`, alone ? "contain" : "800% 400%")
        : cell !== void 0 ? cut(QUEST_BOOK.faces.sheet, `${cell % 6 * 20}% ${Math.floor(cell / 6) * 100 / 6}%`, "600% 700%")
        : decor || item ? piece(decor ?? itemPicture(item), 64) : null;
      node?.classList.add("cible");
      node?.classList.toggle("inconnue", !!beast && !known(beast));
      return node;
    }
    const make = (tag, className, ...content) => {
      const node = document.createElement(tag);
      node.className = className;
      node.append(...content);
      return node;
    };
    const person = (who) => game.pnjs.find((one) => one.id === who)?.nom.split(",")[0] ?? "";
    // Une case de l'inventaire : l'image, le compte dans le coin, le nom dessous.
    function slot({ name, had, count, ...what }) {
      const image = icon(what), done = count && had >= count, box = make("span", "fente", ...image ? [image] : []);
      if (had === void 0 ? count > 1 : count) box.append(make("b", "", had === void 0 ? `×${count}` : done ? "✓" : count > 1 ? `${had}/${count}` : ""));
      return make("span", `cherche${done && had !== void 0 ? " fait" : ""}`, box, make("span", "libelle", what.beast && !known(what.beast) ? `${name} ?` : name || (what.who ? person(what.who) : "")));
    }
    // Les étapes, cochées une à une ; sous celle en cours, ce qu'elle fait chercher. at : son rang, -1 si rien n'a commencé.
    const steps = ({ steps: all, at, text, targets }) => make("ul", "etapes", ...all.map((step, index) => {
      const line = make("li", index < at ? "fait" : index === at ? "encours" : "apres", make("span", "", index === at ? text : step));
      if (index === at && targets.length) line.append(make("span", "fentes", ...targets.map(slot)));
      return line;
    }));
    return { icon, known, make, person, slot, steps };
  }
