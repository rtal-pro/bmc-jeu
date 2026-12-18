  // src/app/catalogue.js
  // Le catalogue d'un biome (D18), ouvert depuis l'Atelier par-dessus le jeu : un onglet par famille de pièces, la
  // planche de l'onglet à la taille de l'écran, et le nom de la pièce qu'on touche. La place de chaque pièce vient du
  // bloc « catalogue-layout », calculé à l'assemblage par outils/catalogue.py ; les images sont celles du jeu.
  var CATALOGUE_PIECE_BACKGROUND = "rgb(74, 79, 98)";   // derrière chaque pièce, pour voir où s'arrête son dessin
  var CATALOGUE_MARGIN = 8;                              // la marge de la planche, en points CSS (outils/catalogue.py)
  class Catalogue {
    constructor() {
      const block = document.getElementById("catalogue-layout");
      this.layouts = block ? JSON.parse(block.textContent) : {};
      this.root = el("catalogue");
      this.tabBar = el("catalogueTabs");
      this.closeButton = el("catalogueClose");
      this.sheetArea = el("catalogueSheet");
      this.view = el("catalogueView");
      this.mark = el("catalogueMark");
      this.caption = el("catalogueCaption");
      this.portrait = matchMedia("(orientation: portrait)");
      this.current = null;                               // le catalogue du biome ouvert
      this.tab = null;
      this.frame = { scale: 1, left: 0, top: 0 };       // où la planche tombe dans sa zone, en points CSS
      this.closeButton.addEventListener("click", () => this.close());
      addEventListener("keydown", (event) => {
        if (this.isOpen && event.code === "Escape") this.close();
      });
      this.sheetArea.addEventListener("pointerdown", (event) => this.point(event));
      this.sheetArea.addEventListener("pointermove", (event) => this.point(event));
      this.portrait.addEventListener("change", () => this.isOpen && this.draw());
      addEventListener("resize", () => this.isOpen && this.draw());
    }
    get isOpen() {
      return !this.root.hidden;
    }
    has(biomeId) {
      return biomeId in this.layouts;
    }
    // Dehors, il s'ouvre sur le premier onglet ; dans une maison, sur celui des intérieurs.
    open(biomeId, indoors) {
      const catalogue = this.layouts[biomeId];
      if (!catalogue) return;
      if (catalogue !== this.current) {
        this.current = catalogue;
        for (const button of this.tabBar.querySelectorAll("[data-tab]")) button.remove();
        for (const tab of catalogue.tabs) {
          const button = document.createElement("button");
          button.type = "button";
          button.dataset.tab = tab.id;
          button.textContent = tab.label;
          button.addEventListener("click", () => this.show(tab));
          this.tabBar.insertBefore(button, this.closeButton);
        }
      }
      this.root.hidden = false;
      this.show((indoors && catalogue.tabs.find((tab) => tab.id === catalogue.indoorTab)) || catalogue.tabs[0]);
    }
    close() {
      this.root.hidden = true;
    }
    show(tab) {
      this.tab = tab;
      for (const button of this.tabBar.querySelectorAll("[data-tab]")) button.setAttribute("aria-pressed", String(button.dataset.tab === tab.id));
      this.draw();
    }
    sheet() {
      return this.tab.views[this.portrait.matches ? "portrait" : "landscape"];
    }
    draw() {
      const sheet = this.sheet(), context = this.view.getContext("2d");
      this.view.width = sheet.width;
      this.view.height = sheet.height;
      context.imageSmoothingEnabled = false;
      for (const [name, x, y, width, height] of sheet.places) {
        context.fillStyle = CATALOGUE_PIECE_BACKGROUND;
        context.fillRect(x, y, width, height);
        const image = PIECE_IMAGES[name];
        if (image) context.drawImage(image, x, y, width, height);
      }
      const area = this.sheetArea.getBoundingClientRect();
      const scale = Math.min((area.width - 2 * CATALOGUE_MARGIN) / sheet.width, (area.height - 2 * CATALOGUE_MARGIN) / sheet.height);
      this.frame = { scale, left: (area.width - sheet.width * scale) / 2, top: (area.height - sheet.height * scale) / 2 };
      Object.assign(this.view.style, {
        left: `${this.frame.left}px`, top: `${this.frame.top}px`, width: `${sheet.width * scale}px`, height: `${sheet.height * scale}px`,
        imageRendering: scale >= 1 ? "pixelated" : "auto"
      });
      this.mark.hidden = true;
      this.caption.textContent = `${this.tab.caption} Touchez une pièce pour lire son nom.`;
    }
    // La pièce sous le doigt : un cadre autour, et son nom avec sa taille en cases.
    point(event) {
      const { scale, left, top } = this.frame, area = this.sheetArea.getBoundingClientRect();
      const x = (event.clientX - area.left - left) / scale, y = (event.clientY - area.top - top) / scale;
      const hit = this.sheet().places.find(([, pieceX, pieceY, width, height]) => x >= pieceX && x < pieceX + width && y >= pieceY && y < pieceY + height);
      if (!hit) return;
      const [name, pieceX, pieceY, width, height] = hit;
      Object.assign(this.mark.style, {
        left: `${left + pieceX * scale - 2}px`, top: `${top + pieceY * scale - 2}px`, width: `${width * scale + 4}px`, height: `${height * scale + 4}px`
      });
      this.mark.hidden = false;
      const cells = (size) => (size / this.current.cellSize).toLocaleString("fr-FR", { maximumFractionDigits: 2 });
      const label = document.createElement("b");
      label.textContent = name;
      this.caption.replaceChildren(label, ` — ${cells(width)} × ${cells(height)}, en cases`);
    }
  }

