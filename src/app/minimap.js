  // src/app/minimap.js
  // La mini-carte (D19, lot 0 du marais), en bas à droite de l'écran : toute la carte en petit, le héros en point qui
  // clignote, les lieux (objets « lieu ») en repères, et le cadre de ce que montre l'écran. Ses couleurs viennent des
  // pièces posées sur chaque case (la moyenne de leurs points, lue une fois dans la planche) : elle marche pour toute
  // carte sans nommer aucun biome. Un toucher l'agrandit en plein écran avec les noms des lieux ; un second la referme.
  var MINIMAP_SIZE = 160;      // côté de la mini-carte, en points d'écran
  var Minimap = class {
    constructor(element) {
      this.element = element;
      this.canvas = element.querySelector("canvas");
      this.context = this.canvas.getContext("2d");
      this.base = document.createElement("canvas");
      this.space = null;
      this.places = [];
      this.large = false;
      this.labels = [];            // la boîte de chaque nom de lieu écrit, en points de la mini-carte (contrôles)
      this.pieceColours = new Map();
      this.pixels = null;
      element.addEventListener("pointerdown", (event) => event.stopPropagation());
      element.addEventListener("click", () => this.toggle());
    }
    toggle() {
      this.large = !this.large;
      this.element.classList.toggle("grand", this.large);
      this.element.setAttribute("aria-expanded", String(this.large));
    }
    // La couleur moyenne des points visibles d'une pièce de la planche, ou null si la pièce n'existe pas.
    pieceColour(habillage, name) {
      if (this.pieceColours.has(name)) return this.pieceColours.get(name);
      const place = habillage.places[name];
      let colour = null;
      if (place) {
        if (!this.pixels) {
          const sheet = habillage.planche;
          this.pixels = { width: sheet.width, data: sheet.getContext("2d").getImageData(0, 0, sheet.width, sheet.height).data };
        }
        let red = 0, green = 0, blue = 0, weight = 0;
        for (let y = place.y; y < place.y + place.h; y++) for (let x = place.x; x < place.x + place.w; x++) {
          const i = (y * this.pixels.width + x) * 4, alpha = this.pixels.data[i + 3] / 255;
          red += this.pixels.data[i] * alpha;
          green += this.pixels.data[i + 1] * alpha;
          blue += this.pixels.data[i + 2] * alpha;
          weight += alpha;
        }
        if (weight > 0) colour = [red / weight, green / weight, blue / weight];
      }
      this.pieceColours.set(name, colour);
      return colour;
    }
    // Le carreau plein d'un sol peint (art/piece_index.py) : avec coins, à parité (D20), sans coins, ou l'une de ses variantes.
    terrainColour(habillage, terrain) {
      for (const name of [`${terrain}_15_0`, `${terrain}_15_0_0`, `${terrain}_15`, `${terrain}_15b`]) {
        const colour = this.pieceColour(habillage, name);
        if (colour) return colour;
      }
      return null;
    }
    // L'image de la carte, un point par case.
    build(space, habillage) {
      this.space = space;
      this.places = space.objets.filter((thing) => thing.genre === "lieu");
      this.element.hidden = space.interieur;
      if (space.interieur) return;
      const width = space.l, height = space.h, image = new ImageData(width, height);
      const mix = (under, over, share) => under.map((channel, index) => channel * (1 - share) + over[index] * share);
      const hex = (code) => hexVersRvb(code).map((channel) => channel * 255);
      const buildingCells = new Map();
      for (const thing of space.objets) {
        if (thing.genre !== "batiment" && thing.genre !== "meuble") continue;
        const colour = this.pieceColour(habillage, BATIMENTS[thing.motif]?.dessin ?? thing.motif);
        if (colour) for (let j = 0; j < thing.h; j++) for (let i = 0; i < thing.l; i++) buildingCells.set((thing.y + j) * width + thing.x + i, colour);
      }
      for (let y = 0; y < height; y++) for (let x = 0; x < width; x++) {
        const cell = space.cases[y * width + x], decor = cell.decor ? MOTIFS[cell.decor] : null;
        let colour = [40, 50, 55];
        if (liquide(cell)) {
          const water = biomeDe(cell).eau ?? {};
          colour = hex(MOTIFS[cell.sol]?.profond ? water.profond ?? "#1d5d8c" : water.peu ?? "#5ccfc4");
        } else {
          colour = this.terrainColour(habillage, MOTIFS[cell.sol]?.terrain) ?? colour;
        }
        if (decor?.pont) colour = this.pieceColour(habillage, decor.pont.tuile) ?? colour;
        else if (decor?.dessins) colour = mix(colour, this.pieceColour(habillage, decor.dessins[0]) ?? colour, 0.7);
        else if (decor?.touffes) colour = mix(colour, this.pieceColour(habillage, decor.touffes[0]) ?? colour, 0.45);
        colour = buildingCells.get(y * width + x) ?? colour;
        image.data.set([colour[0], colour[1], colour[2], 255], (y * width + x) * 4);
      }
      this.base.width = width;
      this.base.height = height;
      this.base.getContext("2d").putImageData(image, 0, 0);
      this.pixels = null;                                // toute la planche : 78 Mo, à ne pas garder (D76)
    }
    // Une image de la mini-carte : la carte, le cadre de l'écran, les lieux, le héros qui clignote.
    draw(heroX, heroY, view, time, goal = null) {
      if (!this.space || this.space.interieur || this.element.hidden) return;
      const dpr = Math.min(devicePixelRatio || 1, 2), box = this.element.getBoundingClientRect();
      const width = Math.max(1, Math.round(box.width * dpr)), height = Math.max(1, Math.round(box.height * dpr));
      if (this.canvas.width !== width || this.canvas.height !== height) {
        this.canvas.width = width;
        this.canvas.height = height;
      }
      const context = this.context, map = this.space, margin = this.large ? 24 * dpr : 0;
      const scale = Math.min((width - 2 * margin) / map.l, (height - 2 * margin) / map.h);
      const left = (width - map.l * scale) / 2, top = (height - map.h * scale) / 2;
      const at = (x, y) => [left + x * scale, top + y * scale];
      context.setTransform(1, 0, 0, 1, 0, 0);
      context.fillStyle = "#0b1720";
      context.fillRect(0, 0, width, height);
      context.imageSmoothingEnabled = scale < 1;
      context.drawImage(this.base, left, top, map.l * scale, map.h * scale);
      const [frameX, frameY] = at(view.camX, view.camY);
      context.strokeStyle = "rgba(255, 255, 255, 0.85)";
      context.lineWidth = Math.max(1, dpr);
      context.strokeRect(frameX, frameY, view.l * scale, view.h * scale);
      const font = this.large ? 15 : 0;
      this.labels = [];
      for (const place of this.places) {
        const [markX, markY] = at(place.x + 0.5, place.y + 0.5), radius = (this.large ? 6 : 3) * dpr;
        context.fillStyle = "#f0d79b";
        context.strokeStyle = "#1c2a2f";
        context.beginPath();
        context.moveTo(markX, markY - radius);
        context.lineTo(markX + radius, markY);
        context.lineTo(markX, markY + radius);
        context.lineTo(markX - radius, markY);
        context.closePath();
        context.fill();
        context.stroke();
        if (font) {
          context.font = `700 ${font * dpr}px system-ui, sans-serif`;
          context.textAlign = "center";
          // Le nom, centré sur son repère, glisse vers l'intérieur près d'un bord : il tient toujours en entier.
          const labelWidth = context.measureText(place.nom).width, edge = 4 * dpr;
          const labelX = Math.max(edge + labelWidth / 2, Math.min(width - edge - labelWidth / 2, markX));
          context.lineWidth = 3 * dpr;
          context.strokeStyle = "rgba(11, 23, 32, 0.9)";
          context.strokeText(place.nom, labelX, markY - radius - 5 * dpr);
          context.fillStyle = "#eaf2f1";
          context.fillText(place.nom, labelX, markY - radius - 5 * dpr);
          context.lineWidth = Math.max(1, dpr);
          this.labels.push({ name: place.nom, left: labelX - labelWidth / 2, right: labelX + labelWidth / 2, canvasWidth: width });
        }
      }
      if (goal) {                                                    // le but de la quête suivie (D60)
        const [goalX, goalY] = at(goal.x, goal.y), radius = (this.large ? 9 : 5) * dpr * (1 + 0.15 * Math.sin(time * 4));
        context.fillStyle = "#ffd35a";
        context.strokeStyle = "#171324";
        context.lineWidth = 1.5 * dpr;
        context.beginPath();
        for (let i = 0; i < 10; i++) context.lineTo(goalX + Math.sin(i * Math.PI / 5) * radius * (i % 2 ? 0.45 : 1), goalY - Math.cos(i * Math.PI / 5) * radius * (i % 2 ? 0.45 : 1));
        context.closePath();
        context.fill();
        context.stroke();
      }
      if (Math.floor(time * 2.5) % 2 === 0) {
        const [dotX, dotY] = at(heroX + 0.5, heroY + 0.5), radius = (this.large ? 6 : 3.2) * dpr;
        context.fillStyle = "#ff5a3c";
        context.strokeStyle = "#ffffff";
        context.lineWidth = 1.5 * dpr;
        context.beginPath();
        context.arc(dotX, dotY, radius, 0, Math.PI * 2);
        context.fill();
        context.stroke();
      }
    }
  };
