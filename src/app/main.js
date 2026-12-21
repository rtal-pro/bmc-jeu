  // src/app/main.js
  // La partie : la page, la boucle de jeu, l'atelier (position du joueur, heure, catalogue de la carte, calques,
  // règle de pêche, vérificateur).
  function demarrer(repris) {
    const q = new URLSearchParams(location.search);
    const canvas = el("jeu"), calque = el("calque");
    let rendu;
    try {
      rendu = new Rendu(canvas);
      rendu.definirRelief(q.get("relief") !== "0");      // ?relief=0 : lumière plate (comparaison, D11)
    } catch {
      el("panne").hidden = false;
      window.__pret = true;
      return;
    }
    const c2 = calque.getContext("2d");
    let memo = {};
    try {
      memo = JSON.parse(localStorage.getItem("bmc-jeu") ?? "{}");
    } catch {
    }
    const etat = { ...memo, ...repris };
    const retenir = () => {
      try {
        localStorage.setItem("bmc-jeu", JSON.stringify({ heure: Math.round(heure * 4) / 4, cours }));
      } catch {
      }
    };
    // Les cartes des biomes, celles du biome de départ en tête (D10) : la première est celle où le jeu commence.
    const SOURCES = [...CARTES_BAC].sort((a, b) => (BIOMES[b.biome]?.depart ? 1 : 0) - (BIOMES[a.biome]?.depart ? 1 : 0));
    // ?carte=<id> : la partie commence sur cette carte (les contrôles de la Côte d'Opale, D19).
    const wanted = SOURCES.findIndex((source) => source.id === q.get("carte"));
    if (wanted > 0) SOURCES.unshift(...SOURCES.splice(wanted, 1));
    const partie = creerPartie(SOURCES);
    const h = partie.heros;
    if (etat.x !== void 0 && etat.y !== void 0) {
      h.x = etat.x;
      h.y = etat.y;
      h.dir = etat.dir ?? 0;
      h.etage = h.etagePrec = etat.etage ?? 3;
    }
    if (q.get("x")) {
      h.x = Number(q.get("x"));
      h.y = Number(q.get("y"));
      h.dir = Number(q.get("d") ?? 0);
      h.etage = h.etagePrec = Number(q.get("z") ?? 3);
    }
    const calme = matchMedia("(prefers-reduced-motion: reduce)").matches;
    let heure = Number(q.get("h") ?? etat.heure ?? 15.5), cours = q.get("fige") ? false : etat.cours ?? !calme;
    let trames = Number(q.get("t") ?? 0) * 60, temps = trames / 60, dernieresImages = [];
    const cam = { x: h.x + 0.5, y: h.y + 0.35 };
    // Les habitants du marais (lot 9, D35, src/core/residents.js), chacun déjà au poste de l'heure.
    addResidents(partie, SOURCES, heure);
    const calques = { blocage: false, etages: false, types: false, zones: false, objets: false };
    for (const n of (q.get("calques") ?? "").split(",")) if (n in calques) calques[n] = true;
    let cible2 = null;
    const particules = [];
    let lettres = 0, annonceFin = 0;
    const entrees = new Entrees(el("manette"));
    const atelier = el("atelier"), ouvrir = el("ouvrir");
    const basculer = (ouvert) => {
      atelier.hidden = !ouvert;
      el("app").classList.toggle("atelier-ouvert", ouvert);
      ouvrir.setAttribute("aria-expanded", String(ouvert));
      ouvrir.textContent = ouvert ? "Fermer" : "Atelier";
    };
    ouvrir.addEventListener("click", () => basculer(atelier.hidden));
    // Le catalogue du biome où se tient le joueur (D18) : le jeu s'arrête tant qu'il est ouvert.
    const catalogue = new Catalogue();
    const minimap = new Minimap(el("minimap"));
    // Aller d'un biome à l'autre (D19) : au départ de la première carte de chaque biome qui en a une, dehors. Seuls
    // les boutons des autres biomes se montrent : l'Atelier tient sur un écran d'iPad sans défiler.
    const travels = [];
    const showTravels = () => {
      for (const [biomeId, button] of travels) button.hidden = biomeId === espaceCourant(partie).biome;
    };
    for (const [biomeId, def] of Object.entries(BIOMES)) {
      const first = SOURCES.find((source) => source.biome === biomeId && !source.interieur);
      if (!first) continue;
      const button = document.createElement("button");
      button.className = "puce";
      button.type = "button";
      button.textContent = `Aller : ${def.nom}`;
      button.addEventListener("click", () => {
        const start = first.objets.find((o) => o.genre === "depart") ?? { x: 1, y: 1, dir: SUD };
        partie.trajet = null;
        partie.dialogue = null;
        teleporter(partie, { carte: first.id, x: start.x, y: start.y, dir: start.dir ?? SUD });
        traiter({ t: "espace" });
      });
      el("voyages").append(button);
      travels.push([biomeId, button]);
    }
    showTravels();
    const biomeHere = () => {
      const esp = espaceCourant(partie);
      return caseEn(esp, h.x, h.y)?.biome ?? esp.biome;
    };
    el("openCatalogue").addEventListener("click", () => {
      entrees.tenues = [];
      catalogue.open(biomeHere(), espaceCourant(partie).interieur);
    });
    const curseur = el("heure"), heureLue = el("heureLue"), boutonCours = el("cours");
    const majHeure = () => {
      curseur.value = String(Math.round(heure * 4) / 4);
      heureLue.textContent = heureLisible(heure);
    };
    curseur.addEventListener("input", () => {
      heure = Number(curseur.value);
      cours = false;
      boutonCours.setAttribute("aria-pressed", "false");
      majHeure();
      retenir();
    });
    for (const b of atelier.querySelectorAll("[data-heure]")) b.addEventListener("click", () => {
      heure = Number(b.dataset.heure);
      majHeure();
      retenir();
    });
    boutonCours.addEventListener("click", () => {
      cours = !cours;
      boutonCours.setAttribute("aria-pressed", String(cours));
      retenir();
    });
    boutonCours.setAttribute("aria-pressed", String(cours));
    for (const b of atelier.querySelectorAll("[data-calque]")) {
      const n = b.dataset.calque;
      b.setAttribute("aria-pressed", String(calques[n]));
      b.addEventListener("click", () => {
        calques[n] = !calques[n];
        b.setAttribute("aria-pressed", String(calques[n]));
      });
    }
    const regleLue = el("regleLue");
    const majRegle = () => {
      for (const b of atelier.querySelectorAll("[data-stricte]")) b.setAttribute("aria-pressed", String(b.dataset.stricte === "1" === partie.pecheStricte));
      regleLue.innerHTML = partie.pecheStricte ? "On ne p\xEAche que depuis <strong>l'\xE9tage 3</strong>. Essaie depuis le pont ou le plateau : la ligne est refus\xE9e." : "On p\xEAche de <strong>toute case o\xF9 l'on tient debout</strong>, face \xE0 une eau plus basse : berge, ponton, pont, plateau.";
    };
    for (const b of atelier.querySelectorAll("[data-stricte]")) b.addEventListener("click", () => {
      partie.pecheStricte = b.dataset.stricte === "1";
      majRegle();
    });
    majRegle();
    // Le vérificateur : chaque carte du jeu relue ; le détail ne s'affiche que pour une carte refusée.
    const reports = SOURCES.map((source) => verifier(SOURCES, source.id)), refused = reports.filter((report) => report.fautes.length);
    el("rapport").textContent = refused.length
      ? [`${refused.length} carte(s) refusée(s) sur ${reports.length}`, ...refused.map((report) => formater(report))].join("\n")
      : `${reports.length} cartes relues : toutes acceptées.`;
    el("rapport").className = refused.length ? "refus" : "accord";
    const annonce = el("annonce");
    function annoncer(t) {
      annonce.textContent = t;
      annonce.hidden = false;
      annonceFin = trames + 150;
    }
    const boite = el("dialogue"), boiteQui = boite.querySelector(".qui"), boiteTexte = boite.querySelector(".texte");
    canvas.addEventListener("pointerdown", (e) => {
      entrees.utilisees = true;
      if (partie.dialogue || partie.peche) {
        entrees.agir();
        return;
      }
      const r = canvas.getBoundingClientRect(), v = rendu.vue;
      const cx = Math.floor(v.camX + (e.clientX - r.left) / v.px), cy = Math.floor(v.camY + (e.clientY - r.top) / v.px);
      const t = viser(partie, cx, cy);
      if (t) {
        partie.trajet = t;
        cible2 = { x: cx, y: cy, t: 30 };
      }
    });
    // Le nom de la carte où se tient le héros (un espace en assemble plusieurs).
    const nomIci = () => {
      const e = espaceCourant(partie);
      return e.cartes.find((c) => c.id === caseEn(e, h.x, h.y)?.carte)?.nom ?? e.cartes[0].nom;
    };
    const semer = (p) => particules.push({ vx: 0, vy: 0, grav: 0, vie: 0, duree: 60, ech0: 1, ech1: 1, a: 1, couche: "dessus", retard: 0, ...p });
    const vie = creerAmbiance(rendu, semer);
    const onde = (x, y, retard = 0, taille = 1) => semer({ nom: "onde", x, y, duree: 55, ech0: 0.25 * taille, ech1: 1.1 * taille, a: 0.8, couche: "sol", retard });
    function traiter(v) {
      if (v.t === "pas" && v.type === "sable") semer({ nom: "trace", x: v.x + 0.5, y: v.y + 0.62, duree: 480, a: 0.75, couche: "sol" });
      else if (v.t === "pas") vie.footprint(espaceCourant(partie), v);
      else if (v.t === "atterri") for (let i = 0; i < 4; i++) semer({ nom: "fumee", x: v.x + 0.5 + (i - 1.5) * 0.16, y: v.y + 0.85, vx: (i - 1.5) * 8e-3, vy: -6e-3, duree: 26, ech0: 0.5, ech1: 1.1, a: 0.6 });
      else if (v.t === "herbe") rendu.froisse.set(v.y * 4096 + v.x, 24);
      else if (v.t === "carte") {
        annoncer(v.nom);
        el("nomCarte").textContent = v.nom;
      } else if (v.t === "espace") {
        rendu.definirEspace(espaceCourant(partie));
        minimap.build(espaceCourant(partie), rendu.hab);
        showTravels();
        cam.x = h.x + 0.5;
        cam.y = h.y + 0.35;
        particules.length = 0;
        annoncer(nomIci());
        el("nomCarte").textContent = nomIci();
      } else if (v.t === "dialogue") lettres = 0;
      else if (v.t === "peche") {
        const x = v.x + 0.5, y = v.y + 0.62;
        if (v.etape === "lancer") {
          onde(x, y, 22);
          onde(x, y, 36, 0.7);
        } else if (v.etape === "touche") {
          onde(x, y, 0, 0.8);
          onde(x, y, 10, 1.2);
        } else if (v.etape === "prise") {
          onde(x, y, 0, 1.4);
          for (let i = 0; i < 9; i++) semer({ nom: "goutte", x, y: y - 0.1, vx: (hacher(i, trames, 1) - 0.5) * 0.07, vy: -0.05 - hacher(i, trames, 2) * 0.05, grav: 5e-3, duree: 34, a: 0.95, teinte: [0.85, 0.95, 1] });
        }
      }
    }
    function pas() {
      trames++;
      temps = trames / 60;
      if (cours) {
        heure = (heure + 24 / (1200 * 60)) % 24;                           // une journée en 20 minutes (D35)
        if (trames % 30 === 0) majHeure();
      }
      let e = entrees.lire();
      const d = partie.dialogue, avant = d ? d.i : -1;
      if (d) {
        const ligne = d.lignes[d.i];
        if (lettres < ligne.length) {
          lettres += 1.3;
          if (e.action) {
            lettres = ligne.length;
            e = { ...e, action: false };
          }
        }
      }
      for (const v2 of avancer(partie, e)) traiter(v2);
      // Ce que l'écran montre, pour que les habitants ne changent de poste que hors de vue (D35).
      const champ = rendu.champVisible();
      updateResidents(partie, heure, { espace: partie.espace, x0: cam.x - champ.l / 2, x1: cam.x + champ.l / 2, y0: cam.y - champ.h / 2, y1: cam.y + champ.h / 2 });
      if (partie.dialogue && partie.dialogue.i !== avant && avant >= 0) lettres = 0;
      const esp = espaceCourant(partie), amb = ambianceDe(esp);
      vie.pas(esp, amb, trames, temps, h.x + 0.5, h.y + 0.5);
      if (partie.peche && partie.peche.etape !== "lancer" && trames % 50 === 0) onde(partie.peche.x + 0.5, partie.peche.y + 0.62, 0, 0.6);
      for (let i = particules.length - 1; i >= 0; i--) {
        const p = particules[i];
        if (p.retard > 0) {
          p.retard--;
          continue;
        }
        p.x += p.vx;
        p.y += p.vy;
        p.vy += p.grav;
        if (p.ondule) p.y += Math.sin(temps * p.ondule + p.duree) * (p.amp ?? 4e-3);
        if (++p.vie >= p.duree) particules.splice(i, 1);
      }
      // La caméra suit le héros ; dehors, elle s'arrête à 2,5 cases au-delà du bord de la carte.
      const pos = position(h), v = rendu.champVisible(), marge = esp.interieur ? 8 : 2.5;
      const bx = pos.x + 0.5, by = pos.y + 0.35 - pos.haut * 0.4;
      cam.x += (bx - cam.x) * 0.14;
      cam.y += (by - cam.y) * 0.14;
      const borner = (c, taille, vue) => taille + 2 * marge <= vue ? taille / 2 : Math.max(vue / 2 - marge, Math.min(taille - vue / 2 + marge, c));
      cam.x = borner(cam.x, esp.l, v.l);
      cam.y = borner(cam.y, esp.h, v.h);
      if (esp.interieur) {
        cam.x = esp.l / 2;
        cam.y = esp.h / 2 - 0.3;
      }
      if (cible2 && --cible2.t <= 0) cible2 = null;
      if (annonceFin && trames > annonceFin) {
        annonce.hidden = true;
        annonceFin = 0;
      }
    }
    const lettre = (d) => "snoe"[d];
    // Dedans, la lumière de la maison ; dehors, celle de l'heure (voir rendu/heure.js).
    const ambianceDe = (esp) => esp.interieur ? { ...AMBIANCE_INTERIEUR, heure } : ambiance(heure);   // dedans aussi, l'heure (les rais des fenêtres, lot 10)
    let dernierLecture = "", lastPosition = "";
    // L'Atelier suit le joueur : sa position, et le catalogue du biome où il se tient.
    const showPosition = (esp) => {
      const position = playerPosition(esp, h.x, h.y, h.etagePrec), biomeId = biomeHere();
      const key = position ? `${position.x} ${position.y} ${position.z} ${position.place} ${biomeId}` : "";
      if (key === lastPosition) return;
      lastPosition = key;
      el("playerX").textContent = position?.x ?? "–";
      el("playerY").textContent = position?.y ?? "–";
      el("playerZ").textContent = position?.z ?? "–";
      el("playerPlace").textContent = position?.place ?? "";
      const available = catalogue.has(biomeId);
      el("openCatalogue").disabled = !available;
      el("openCatalogue").textContent = available ? `Ouvrir le catalogue · ${BIOMES[biomeId]?.nom ?? biomeId}` : "Ce biome n'a pas encore de catalogue";
    };
    function image() {
      rendu.redimensionner(canvas.clientWidth, canvas.clientHeight, devicePixelRatio || 1);
      const esp = espaceCourant(partie), amb = ambianceDe(esp);
      const sprites = [], decalques = [], lueurs = [], traits = [], lampes = [];
      const p = position(h), hx = p.x + 0.5, hy = p.y + 0.86;
      // L'image de chaque personnage selon son mouvement et l'heure (D16, src/da/figures.js).
      sprites.push({ nom: figureFrame("heros", h, temps, !!partie.peche), x: hx, y: hy, haut: p.haut, ombre: true, reflet: true });
      const champ = rendu.champVisible();
      for (const n of partie.pnjs) {
        if (n.espace !== partie.espace || !n.tenue) continue;
        const spot = position(n), nx = spot.x + 0.5, ny = spot.y + 0.86;          // un habitant entre deux cases (D35)
        sprites.push({ nom: figureFrame(n.tenue, n, temps), x: nx, y: ny, ombre: true, reflet: true });
        // La nuit, une lumière suit les gardes des portes, comme la lampe du héros (src/app/ambiance.js), s'ils sont près
        // de l'écran : les lampes du jeu sont comptées (src/rendu/monde.js).
        if (n.routine?.light && amb.nuit > 0.3 && Math.abs(nx - cam.x) < champ.l / 2 + 4 && Math.abs(ny - cam.y) < champ.h / 2 + 4)
          lampes.push({ x: nx, y: ny - 0.5, rayon: 3.4, force: amb.nuit * 0.72, coul: [1, 0.84, 0.6] });
      }
      const f = partie.peche;
      if (f) {
        const b = FIGURES.heros.canne[lettre(h.dir)], x0 = hx + b[0], y0 = hy + b[1], cx = f.x + 0.5, cy = f.y + 0.62;
        let bx = cx, by = cy, haut = 0;
        if (f.etape === "lancer") {
          const k = f.t / 24;
          bx = x0 + (cx - x0) * k;
          by = y0 + 0.3 + (cy - y0 - 0.3) * k;
          haut = Math.sin(Math.PI * k) * 0.8 + (1 - k) * 0.3;
        } else if (f.etape === "touche") by += 0.07 + Math.sin(temps * 34) * 0.035;
        else if (f.etape === "ferre") {
          const k = Math.min(1, f.t / 20);
          bx = cx + (x0 - cx) * k;
          by = cy + (y0 + 0.3 - cy) * k;
          haut = Math.sin(Math.PI * k) * 0.9 + k * 0.3;
        } else by += Math.sin(temps * 2.6) * 0.03;
        sprites.push({ nom: "bouchon", x: bx, y: by + 0.1, haut, reflet: true, tri: Math.max(by, hy) + 0.01 });
        traits.push({ x0, y0, x1: bx, y1: by - haut - 0.12, ep: 0.035, coul: [0.95, 0.97, 1, 0.9] });
        if (f.etape === "touche") sprites.push({ nom: "bulle", x: hx, y: hy - 1.72 + Math.sin(temps * 20) * 0.03, tri: 1e6 });
      }
      for (const q2 of particules) {
        if (q2.retard > 0) continue;
        const k = q2.vie / q2.duree, s = { nom: q2.nom, x: q2.x, y: q2.y, ech: q2.ech0 + (q2.ech1 - q2.ech0) * k, a: q2.a * (1 - k) * Math.min(1, q2.vie / 6 + 0.4), teinte: q2.teinte, tri: q2.tri ?? 1e5 };
        (q2.couche === "sol" ? decalques : q2.couche === "lueur" ? lueurs : sprites).push(s);
      }
      vie.image(esp, amb, temps, hx, hy, sprites, lueurs, lampes, traits);
      const tr = partie.transition, fondu = tr ? 1 - Math.abs(1 - 2 * tr.t / tr.duree) : 0;
      // Le héros (son pied, sa hauteur d'étage) : un rempart qui le cache s'ouvre autour de lui (D26, rendu/monde.js).
      const heros = { x: hx, y: hy, haut: p.haut ?? 0 };
      const sc = { camX: cam.x, camY: cam.y, temps, amb, vent: calme ? 0.3 : 1, fondu, maquette: esp.interieur ? 0 : 1, sprites, decalques, lueurs, traits, lampes, heros };
      rendu.dessiner(sc);
      dernieresImages = sprites;
      minimap.draw(p.x, p.y, rendu.vue, temps);
      const dpr = Math.min(devicePixelRatio || 1, 2), lw = canvas.clientWidth, lh = canvas.clientHeight;
      if (calque.width !== Math.round(lw * dpr) || calque.height !== Math.round(lh * dpr)) {
        calque.width = Math.round(lw * dpr);
        calque.height = Math.round(lh * dpr);
      }
      c2.setTransform(dpr, 0, 0, dpr, 0, 0);
      dessinerCalque(c2, lw, lh, rendu.vue, esp, calques, cible2, temps);
      const d = partie.dialogue;
      boite.hidden = !d;
      el("minimap").classList.toggle("cache", !!d);
      if (d) {
        boiteQui.textContent = d.nom ?? "";
        boiteQui.hidden = !d.nom;
        boiteTexte.textContent = d.lignes[d.i].slice(0, Math.floor(lettres));
      }
      const l = lecture(esp, h.x, h.y, h.etagePrec);
      showPosition(esp);
      if (l !== dernierLecture) {
        el("lecture").textContent = l;
        dernierLecture = l;
      }
      el("aide").hidden = entrees.utilisees && trames > 600;
    }
    // Le style du jeu (D12) : sa planche se fabrique une fois, au démarrage.
    const hab = fabriquer(HABILLAGE);
    rendu.definirHabillage(hab);
    rendu.definirEspace(espaceCourant(partie));
    minimap.build(espaceCourant(partie), hab);
    el("nomCarte").textContent = nomIci();
    majHeure();
    if (q.get("atelier")) basculer(true);
    let dernier = performance.now(), reste = 0;
    const fige = !!q.get("pause");
    // Le compteur d'images (src/app/mesure.js) ; ?mesure=5 raccourcit la mesure pour les contrôles.
    const meter = new FrameMeter(), showMeter = () => {
      el("fps").textContent = meter.lastSecond ?? "–";
      el("mesureLue").textContent = meter.describe();
      el("mesurer").disabled = !!meter.run;
    };
    el("mesurer").addEventListener("click", () => {
      meter.start(Number(q.get("mesure") ?? 60));
      showMeter();
    });
    meter.ready(performance.now());
    showMeter();
    function boucle(t) {
      if (catalogue.isOpen) {
        dernier = t;
        requestAnimationFrame(boucle);
        return;
      }
      reste += Math.min(0.1, (t - dernier) / 1e3);
      dernier = t;
      let n = 0;
      while (reste >= 1 / 60 && n < 4 && !fige) {
        pas();
        reste -= 1 / 60;
        n++;
      }
      if (n === 4) reste = 0;
      image();
      if (meter.tick(t)) showMeter();
      requestAnimationFrame(boucle);
    }
    pas();
    image();
    requestAnimationFrame(boucle);
    window.__demo = {
      partie,
      rendu,
      meter,
      minimap,
      // Les noms des pièces de art/ (src/da/pieces.js), chaque sol peint déplié en ses 18 carreaux (D15).
      pieces: () => PIECE_ENTRIES.map((piece) => piece.nom),
      relief: (on) => rendu.definirRelief(on),
      // D20 : les carreaux pleins à parité de l'espace courant, et combien ont un voisin identique (il en faut 0).
      identicalGroundNeighbours: () => identicalGroundNeighbours(partie.espaces[partie.espace]),
      // D21 : l'eau de chaque case d'eau de l'espace courant (son sol, son style, son courant, son remous).
      waters: () => {
        const e = partie.espaces[partie.espace];
        return e.cases.flatMap((c, i) => liquide(c) ? [{ x: i % e.l, y: Math.floor(i / e.l), sol: c.sol, ...eauDeCase(e, c, i % e.l, Math.floor(i / e.l)) }] : []);
      },
      // Les particules en vie (nom et position), pour les contrôles : les gouttes d'une fontaine.
      particules: () => particules.map((p) => ({ nom: p.nom, x: p.x, y: p.y, retard: p.retard })),
      entrees,
      avance: (n, dir = null, action = false) => {
        for (let i = 0; i < n; i++) {
          if (dir !== null) entrees["tenues"] = [dir];
          else entrees["tenues"] = [];
          if (action && i === 0) entrees.agir();
          pas();
        }
        image();
      },
      // Le compteur d'images du jeu et les images posées à la dernière (lot 8 : viser une bête de la faune,
      // src/app/faune.js, dans une capture).
      trames: () => trames,
      images: () => dernieresImages.map(({ nom, x, y, a }) => ({ nom, x, y, a: a ?? 1 })),
      heure: (x) => {
        heure = x;
        cours = false;
        majHeure();
        image();
      },
      // Le trajet d'un toucher sur la case (x, y) de l'espace courant ; avance() le fait marcher.
      goTo: (x, y) => {
        const t = viser(partie, x, y);
        if (t) partie.trajet = t;
        return !!t;
      },
      planche: () => ({ png: hab.planche.toDataURL("image/png"), places: hab.places, tuile: hab.style.tuile, nom: hab.nom })
    };
    window.claude?.hot?.snapshot?.(() => ({ heure, cours, x: h.x, y: h.y, dir: h.dir, etage: h.etagePrec }));
    window.__pret = true;
  }
  var chaud = window.claude?.hot;
  loadPieceImages().catch(() => {}).finally(() => {
    if (chaud?.ready) chaud.ready((d) => demarrer(d ?? {}));
    else demarrer(chaud?.data ?? {});
  });
