  // src/app/ui.js
  var el = (id) => document.getElementById(id);
  // Un gros bloc de données de la page, lu une fois, puis retiré : son texte resterait en mémoire à côté de ce qu'il a donné (D76).
  function takeData(id) {
    const block = el(id), data = JSON.parse(block.textContent);
    block.remove();
    return data;
  }
  var TOUCHES = {
    ArrowDown: 0,
    KeyS: 0,
    ArrowUp: 1,
    KeyW: 1,
    ArrowLeft: 2,
    KeyA: 2,
    ArrowRight: 3,
    KeyD: 3
  };
  var ACTION = /* @__PURE__ */ new Set(["Space", "Enter", "KeyE", "KeyJ", "NumpadEnter"]);
  var COURSE2 = /* @__PURE__ */ new Set(["ShiftLeft", "ShiftRight", "KeyK"]);
  var Entrees = class {
    constructor(cible2) {
      __publicField(this, "tenues", []);
      // directions tenues, la dernière en tête
      __publicField(this, "action", false);
      __publicField(this, "course", false);
      __publicField(this, "boutonCourse", false);
      __publicField(this, "manetteA", false);
      __publicField(this, "utilisees", false);
      // D39 : le bouton d'action tenu (l'appui long), par ce qui le tient ; les raccourcis du sac et des outils.
      __publicField(this, "appuis", /* @__PURE__ */ new Set());
      __publicField(this, "raccourci", null);
      __publicField(this, "manetteSac", false);
      const raccourcir = (nom) => this.raccourci?.(nom);
      addEventListener("keydown", (e) => {
        if (el("catalogue")?.hidden === false) return;    // catalogue ouvert : le jeu est arrêté (D18)
        if (!e.repeat && (e.code === "KeyI" || e.code === "Escape" && el("satchel")?.hidden === false)) raccourcir("sac");
        if (el("satchel")?.hidden === false) return;      // le sac ouvert aussi (D39)
        if (!e.repeat && e.code === "KeyR") raccourcir("outil");
        if (!e.repeat && e.code === "KeyF") raccourcir("appat");
        if (!e.repeat && /^Digit[1-4]$/.test(e.code)) raccourcir(Number(e.code[5]) - 1);
        const cibleClavier = e.target;
        if (cibleClavier.tagName === "INPUT" || cibleClavier.closest?.("#atelier, #planche") && (e.code === "Space" || e.code === "Enter")) return;
        const d = TOUCHES[e.code];
        if (d !== void 0) {
          this.tenir(d);
          e.preventDefault();
        } else if (ACTION.has(e.code)) {
          if (!e.repeat) this.action = true;
          this.appuis.add(e.code);
          e.preventDefault();
        } else if (COURSE2.has(e.code)) this.course = true;
        this.utilisees = true;
      });
      addEventListener("keyup", (e) => {
        const d = TOUCHES[e.code];
        if (d !== void 0) this.lacher(d);
        else if (COURSE2.has(e.code)) this.course = false;
        this.appuis.delete(e.code);
      });
      addEventListener("blur", () => {
        this.tenues = [];
        this.course = false;
        this.appuis.clear();
      });
      for (const b of cible2.querySelectorAll(".croix button")) {
        const d = Number(b.dataset.dir);
        const bas = (e) => {
          e.preventDefault();
          b.classList.add("actif");
          this.tenir(d);
          this.utilisees = true;
        };
        const haut = () => {
          b.classList.remove("actif");
          this.lacher(d);
        };
        b.addEventListener("pointerdown", bas);
        b.addEventListener("pointerup", haut);
        b.addEventListener("pointercancel", haut);
        b.addEventListener("pointerleave", haut);
      }
      const a = el("btnA"), bb = el("btnB");
      a.addEventListener("pointerdown", (e) => {
        e.preventDefault();
        this.action = true;
        this.appuis.add("btnA");
        a.classList.add("actif");
      });
      for (const n of ["pointerup", "pointercancel", "pointerleave"]) a.addEventListener(n, () => {
        this.appuis.delete("btnA");
        a.classList.remove("actif");
      });
      // Le doigt posé sur la scène tient aussi le bouton ; levé n'importe où, il le lâche.
      for (const n of ["pointerup", "pointercancel"]) addEventListener(n, () => this.appuis.delete("scene"));
      bb.addEventListener("pointerdown", (e) => {
        e.preventDefault();
        this.boutonCourse = true;
        bb.classList.add("actif");
      });
      for (const n of ["pointerup", "pointercancel", "pointerleave"]) bb.addEventListener(n, () => {
        this.boutonCourse = false;
        bb.classList.remove("actif");
      });
    }
    tenir(d) {
      this.tenues = [d, ...this.tenues.filter((x) => x !== d)];
    }
    lacher(d) {
      this.tenues = this.tenues.filter((x) => x !== d);
    }
    agir() {
      this.action = true;
    }
    lire() {
      let dir = this.tenues.length ? this.tenues[0] : null, courir = this.course || this.boutonCourse, action = this.action;
      this.action = false;
      try {
        for (const m of navigator.getGamepads?.() ?? []) {
          if (!m) continue;
          const b = (i) => !!m.buttons[i]?.pressed, ax = m.axes[0] ?? 0, ay = m.axes[1] ?? 0;
          if (dir === null) dir = b(13) || ay > 0.5 ? 0 : b(12) || ay < -0.5 ? 1 : b(14) || ax < -0.5 ? 2 : b(15) || ax > 0.5 ? 3 : null;
          if (b(0) && !this.manetteA) action = true;
          this.manetteA = b(0);
          if (b(3) && !this.manetteSac) this.raccourci?.("sac");
          else if (b(5) && !this.manetteSac) this.raccourci?.("outil");
          this.manetteSac = b(3) || b(5);
          courir = courir || b(1) || b(2);
          break;
        }
      } catch {
      }
      return { dir, courir, action, held: this.manetteA || this.appuis.size > 0 };
    }
  };
  var COULEUR_TYPE = {
    sol: "#9fd18b",
    sable: "#f0d79b",
    herbe_haute: "#3f9a57",
    ponton: "#c79a5e",
    escalier: "#c9cfd6",
    pont: "#b98554",
    eau_calme: "#6cc3e0",
    eau_profonde: "#2f6fb8",
    mur: "#7d8590",
    rebord: "#c0863f",
    porte: "#ef6f6f",
    vide: "#111118"
  };
  var COULEUR_ETAGE = { 0: "#86d6a0", 1: "#5fb4e8", 3: "#f4f0e0", 4: "#f0b45c", 15: "#c69cf0" };
  function dessinerCalque(c, larg, haut, vue, esp, calques, cible2, temps) {
    c.clearRect(0, 0, larg, haut);
    const px = vue.px, X = (x) => (x - vue.camX) * px, Y = (y) => (y - vue.camY) * px;
    const x0 = Math.max(0, Math.floor(vue.camX)), x1 = Math.min(esp.l - 1, Math.ceil(vue.camX + vue.l)), y0 = Math.max(0, Math.floor(vue.camY)), y1 = Math.min(esp.h - 1, Math.ceil(vue.camY + vue.h));
    const actif = Object.values(calques).some(Boolean);
    c.textAlign = "center";
    c.textBaseline = "middle";
    if (actif) {
      for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) {
        const k = caseEn(esp, x, y);
        if (!k) continue;
        const gx = X(x), gy = Y(y);
        if (calques.types) {
          c.fillStyle = COULEUR_TYPE[k.type];
          c.globalAlpha = 0.62;
          c.fillRect(gx, gy, px, px);
          c.globalAlpha = 1;
        }
        if (calques.etages) {
          c.fillStyle = COULEUR_ETAGE[k.etage] ?? "#f08c5c";
          c.globalAlpha = calques.types ? 0 : 0.5;
          c.fillRect(gx, gy, px, px);
          c.globalAlpha = 1;
        }
        if (calques.blocage && k.bloque) {
          c.fillStyle = "rgba(255, 90, 70, 0.42)";
          c.fillRect(gx, gy, px, px);
          c.strokeStyle = "rgba(255, 225, 215, 0.85)";
          c.lineWidth = Math.max(1, px / 26);
          c.beginPath();
          c.moveTo(gx + px * 0.2, gy + px * 0.2);
          c.lineTo(gx + px * 0.8, gy + px * 0.8);
          c.moveTo(gx + px * 0.8, gy + px * 0.2);
          c.lineTo(gx + px * 0.2, gy + px * 0.8);
          c.stroke();
        }
        c.strokeStyle = "rgba(8, 20, 28, 0.35)";
        c.lineWidth = 1;
        c.strokeRect(gx + 0.5, gy + 0.5, px, px);
        if (calques.etages) texte(c, String(k.etage), gx + px / 2, gy + px / 2, px * 0.4, "#0b1720", "rgba(255,255,255,0.75)");
        else if (calques.types && px >= 40) texte(c, TYPES[k.type].nom, gx + px / 2, gy + px / 2, Math.min(12, px * 0.17), "#0b1720", "rgba(255,255,255,0.7)");
      }
    }
    if (calques.zones) for (const z of esp.zones) for (const r of z.rects) {
      c.setLineDash([px * 0.2, px * 0.12]);
      c.lineWidth = Math.max(2, px / 16);
      c.strokeStyle = "#ffffff";
      c.strokeRect(X(r.x) + 3, Y(r.y) + 3, r.l * px - 6, r.h * px - 6);
      c.setLineDash([]);
      const cy = Math.max(Y(r.y) + px * 0.5, Math.min(Y(r.y + r.h) - px * 0.5, haut * 0.3));
      texte(c, z.nom, X(r.x + r.l / 2), cy, Math.max(11, px * 0.26), "#ffffff", "rgba(8,20,28,0.85)");
    }
    if (calques.objets) for (const o of esp.objets) {
      const nom = o.genre === "pnj" ? "personnage" : o.genre === "declencheur" ? "d\xE9clencheur" : o.genre === "depart" ? "d\xE9part" : o.genre === "batiment" || o.genre === "meuble" ? o.motif : o.genre;
      const l = "l" in o ? o.l : 1, h = "h" in o ? o.h : 1;
      c.strokeStyle = "#ffe27a";
      c.lineWidth = Math.max(2, px / 16);
      c.strokeRect(X(o.x) + 2, Y(o.y) + 2, l * px - 4, h * px - 4);
      texte(c, nom, X(o.x + l / 2), Y(o.y) + px * 0.2, Math.max(10, px * 0.19), "#1c2a2f", "#ffe27a");
    }
    if (cible2 && cible2.t > 0) {
      const k = cible2.t / 30;
      c.strokeStyle = `rgba(255,255,255,${0.85 * k})`;
      c.lineWidth = 2;
      c.strokeRect(X(cible2.x) + px * 0.5 * (1 - k) * 0.3, Y(cible2.y) + px * 0.5 * (1 - k) * 0.3, px * (1 - (1 - k) * 0.3), px * (1 - (1 - k) * 0.3));
    }
  }
  function texte(c, t, x, y, taille, encre, fond) {
    c.font = `600 ${taille}px "IBM Plex Mono", ui-monospace, Menlo, Consolas, monospace`;
    const w = c.measureText(t).width + taille * 0.7, h = taille * 1.5;
    c.fillStyle = fond;
    c.beginPath();
    if (c.roundRect) c.roundRect(x - w / 2, y - h / 2, w, h, h * 0.3);
    else c.rect(x - w / 2, y - h / 2, w, h);
    c.fill();
    c.fillStyle = encre;
    c.fillText(t, x, y + taille * 0.04);
  }
  // La carte de l'espace qui contient la case (x, y) de l'espace : un espace en assemble plusieurs.
  var mapAt = (esp, x, y) => esp.cartes.find((map) => x >= map.ox && y >= map.oy && x < map.ox + map.l && y < map.oy + map.h);
  // La position du joueur que montre l'Atelier (D18) : sa case sur la grille de sa carte, son étage, le lieu.
  function playerPosition(esp, x, y, etage) {
    const map = mapAt(esp, x, y);
    if (!map) return null;
    return { x: x - map.ox, y: y - map.oy, z: etage, place: `${esp.interieur ? "Dans une maison" : "Dehors"} \xB7 ${map.nom}` };
  }
  function lecture(esp, x, y, etage) {
    const k = caseEn(esp, x, y), pl = mapAt(esp, x, y);
    if (!k || !pl) return "";
    const z = zoneEn(esp, x, y);
    return `case (${x - pl.ox}, ${y - pl.oy}) \xB7 \xE9tage ${k.etage === 0 || k.etage === 15 ? `${k.etage} (h\xE9ros : ${etage})` : k.etage} \xB7 ${TYPES[k.type].nom}${z ? " \xB7 " + z.nom : ""}`;
  }
  var heureLisible = (h) => {
    const m = Math.round((h % 24 + 24) % 24 * 60) % 1440;
    return `${Math.floor(m / 60)} h ${String(m % 60).padStart(2, "0")}`;
  };

