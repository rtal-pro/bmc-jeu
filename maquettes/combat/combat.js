// Le déroulé du duel et l'interface : plaques, ordre des tours, menus, messages.
const $ = (s, dans = document) => dans.querySelector(s);
const el = (balise, classe, texte) => { const e = document.createElement(balise); if (classe) e.className = classe; if (texte !== undefined) e.textContent = texte; return e; };
const icone = (src, classe = "") => { const i = el("img", `px ${classe}`); i.src = src; i.alt = ""; return i; };
const attendre = (ms) => new Promise((ok) => setTimeout(ok, ms));
const pastille = (type) => { const p = el("span", "type"); p.style.setProperty("--teint", COULEURS[type]); p.append(icone(D.types[type]), el("span", "", type)); return p; };

let partie = 0;                                                  // change à chaque nouveau duel : l'ancien s'arrête là
const duel = { tour: 1, file: [], moi: null, lui: null, equipes: null, sacoche: null, cote: null };
const autre = (cote) => (cote === "moi" ? "lui" : "moi");
class Arret extends Error {}
const verifier = (n) => { if (n !== partie) throw new Arret(); };

/* ---------- Portraits ---------- */
function portrait(id, cote, facteur) {                           // un carré du visage, tiré de la première image d'attente
  const toile = el("canvas", "px"), [x, y] = ESPECES[id].visage;
  toile.width = toile.height = cote; toile.style.width = toile.style.height = `${cote * facteur}px`;
  toile.getContext("2d").drawImage(IMG.figures[id], x - cote / 2, y - cote / 2, cote, cote, 0, 0, cote, cote);
  return toile;
}
function entier(id) {
  const toile = el("canvas", "px corps");
  toile.width = 64; toile.height = 54;
  toile.getContext("2d").drawImage(IMG.figures[id], 0, 7, 64, 54, 0, 0, 64, 54);
  return toile;
}

/* ---------- Plaques : Forme, Jus, type, équipe ---------- */
function plaque(cote) {
  const b = duel[cote], p = $(`.plaque.${cote}`);
  $(".nom", p).textContent = b.nom; $(".niv", p).textContent = `Nv ${b.niveau}`;
  $(".types", p).replaceChildren(pastille(b.type));
  const etat = $(".etat", p);
  etat.textContent = b.affliction ? AFFLICTIONS[b.affliction.id].nom : b.garde ? "En garde" : "";
  etat.dataset.genre = b.affliction ? "mal" : "garde";
  jauge(p, "forme", b.forme, b.formeMax); jauge(p, "jus", b.jus, b.jusMax);
  $(".equipe", p).replaceChildren(...duel.equipes[cote].map((x) => el("i", x.forme <= 0 ? "ko" : x === b ? "ici" : "")));
}
function jauge(p, nom, valeur, max) {
  const j = $(`.jauge.${nom}`, p), part = valeur / max;
  j.style.setProperty("--part", part);
  if (nom === "forme") j.dataset.niveau = part > 0.5 ? "bon" : part > 0.22 ? "moyen" : "bas";
  $("b", j).textContent = valeur; $("small", j).textContent = `/${max}`;
  j.setAttribute("aria-valuenow", valeur); j.setAttribute("aria-valuemax", max);
}
function flotter(cote, texte, genre, haut = 52) {
  const [x, y] = Scene.ecran(cote, haut), f = el("div", `flotte ${genre}`, texte);
  f.style.left = `${x}px`; f.style.top = `${y}px`;
  $("#flottants").append(f); setTimeout(() => f.remove(), 1300);
}

/* ---------- Ordre des tours ---------- */
const ordre = () => (frite(duel.moi) >= frite(duel.lui) ? ["moi", "lui"] : ["lui", "moi"]);
function frise() {
  const suite = duel.file.map((cote) => [cote, duel.tour]);
  for (let t = duel.tour + 1; suite.length < 6; t++) suite.push(...ordre().map((cote) => [cote, t]));
  $("#frise").replaceChildren(...suite.slice(0, 6).map(([cote, tour], i) => {
    const jeton = el("li", `${cote}${i ? "" : " premier"}${i && tour !== suite[i - 1][1] ? " coupe" : ""}`);
    jeton.append(portrait(duel[cote].id, 24, i ? 2 : 3));
    jeton.title = `Tour ${tour} : ${duel[cote].nom}`;
    return jeton;
  }));
  $("#tour").textContent = `Tour ${duel.tour}`;
}
async function ruban(cote) {
  const r = $("#ruban"); r.className = ""; void r.offsetWidth;
  r.textContent = cote === "moi" ? "À toi, Quinquin !" : "Au tour du Minot"; r.className = `${cote} passe`;
  await attendre(CALME ? 500 : 900);
}
function aQui(cote) {
  duel.cote = cote; Scene.activer(cote);
  for (const c of ["moi", "lui"]) $(`.plaque.${c}`).classList.toggle("active", c === cote);
  $("#dock").dataset.cote = cote ?? "";
  $("#aqui").textContent = cote === "moi" ? "À toi de jouer" : cote === "lui" ? "Le Minot joue" : "Duel";
}

/* ---------- Messages ---------- */
let presser = null;
async function dire(texte, pause = 650) {
  const n = partie, m = $("#texte"); m.textContent = ""; let hate = false;
  presser = () => { hate = true; };
  for (let i = 0; i < texte.length && !hate; i += 2) { m.textContent = texte.slice(0, i + 2); await attendre(16); }
  m.textContent = texte;
  for (let t = 0; t < pause && !hate; t += 40) await attendre(40);
  presser = null; verifier(n);
}

/* ---------- Menus ---------- */
const actions = $("#actions");
const MENU = [["attaques", "Attaques"], ["sacoche", "Sacoche"], ["bestioles", "Bestioles"], ["repos", "Repos", "+Jus"], ["abandon", "Abandon"]];
function montrer(classe, ...enfants) {
  if (classe === "attente") enfants = MENU.map(([id, nom, note]) => Object.assign(bouton(id, nom, D.icones[id], null, note), { disabled: true }));
  actions.className = classe; actions.replaceChildren(...enfants);                  // en attente, le menu reste là, éteint
}
function bouton(classe, nom, src, agir, precision) {
  const b = el("button", `gros ${classe}`); b.type = "button";
  b.append(icone(src, "x3"), el("span", "titre", nom)); if (precision) b.append(el("span", "note", precision));
  b.onclick = agir; return b;
}
function retour(agir) { const b = el("button", "retour"); b.type = "button"; b.append(el("span", "chevron"), el("span", "", "Retour")); b.onclick = agir; return b; }

function choisir() {                                             // rend l'action du joueur : { genre, … }
  return new Promise((fini) => {
    const moi = duel.moi, n = partie, rendre = (action) => { if (n === partie) { montrer("attente"); fini(action); } };
    const question = () => { $("#texte").textContent = `Que doit faire ${moi.nom} ?`; };
    function principal() {
      question();
      const agir = { attaques, sacoche, bestioles: () => equipe(rendre, principal), repos: () => rendre({ genre: "repos" }), abandon };
      montrer("principal", ...MENU.map(([id, nom, note]) => bouton(id, nom, D.icones[id], agir[id], note)));
    }
    function attaques() {
      $("#texte").textContent = `${moi.nom} a ${moi.jus} de Jus. Quelle attaque ?`;
      montrer("liste", retour(principal), ...moi.attaques.map((a) => {
        const b = el("button", "carte attaque"), effet = affinite(a.type, duel.lui); b.type = "button";
        b.style.setProperty("--teint", COULEURS[a.type]); b.disabled = a.cout > moi.jus;
        const cout = el("span", "cout"); a.cout ? cout.append(icone(D.icones.jus, "x2"), el("b", "", a.cout)) : cout.append(el("b", "", "Gratuit"));
        const dit = !a.force ? (a.soin ? "Rend de la Forme" : "Réduit les coups reçus") : effet > 1 ? "Super efficace" : effet < 1 ? "Peu efficace" : a.affliction ? AFFLICTIONS[a.affliction].nom : a.siphon ? "Vole du Jus" : "Efficacité normale";
        const note = el("span", "effet", dit); note.dataset.effet = a.force ? (effet > 1 ? "fort" : effet < 1 ? "mou" : "") : "";
        b.append(icone(D.types[a.type], "embleme"), el("span", "titre", a.nom), cout, note);
        b.onclick = () => rendre({ genre: "attaque", attaque: a }); return b;
      }));
    }
    function sacoche() {
      $("#texte").textContent = "Un objet utilisé, c’est un tour joué.";
      montrer("liste", retour(principal), ...duel.sacoche.map((o) => {
        const b = el("button", "carte objet"); b.type = "button";
        b.disabled = !o.nombre || (o.soigne && !moi.affliction) || (!o.soigne && !(o.forme && moi.forme < moi.formeMax) && !(o.jus && moi.jus < moi.jusMax));
        b.append(icone(D.icones[o.id], "x3"), el("span", "titre", o.nom), el("span", "cout", `×${o.nombre}`), el("span", "effet", o.effet));
        b.onclick = () => rendre({ genre: "objet", objet: o }); return b;
      }));
    }
    function abandon() {
      $("#texte").textContent = "Abandonner ? Le Minot gagne le duel.";
      montrer("confirmer", bouton("bestioles", "Je reste !", D.icones.bestioles, principal), bouton("abandon", "J’abandonne", D.icones.abandon, () => rendre({ genre: "abandon" })));
    }
    choisir.fermer = principal; principal();
  });
}
function equipe(rendre, principal) {
  $("#texte").textContent = principal ? "Changer de bestiole prend un tour." : "Qui prend la relève ?";
  montrer(`equipiers${principal ? "" : " force"}`, ...(principal ? [retour(principal)] : []), ...duel.equipes.moi.map((b) => {
    const carte = el("button", "carte bete"), ici = b === duel.moi; carte.type = "button"; carte.disabled = ici || b.forme <= 0;
    carte.style.setProperty("--teint", COULEURS[b.type]);
    const mini = (nom, v, m) => { const j = el("span", `mini ${nom}`); j.style.setProperty("--part", v / m); if (nom === "forme") j.dataset.niveau = v / m > 0.5 ? "bon" : v / m > 0.22 ? "moyen" : "bas"; return j; };
    carte.append(entier(b.id), pastille(b.type), el("span", "titre", b.nom), mini("forme", b.forme, b.formeMax), mini("jus", b.jus, b.jusMax), el("span", "effet", b.forme <= 0 ? "K.-O." : ici ? "Au combat" : `${b.forme}/${b.formeMax}`));
    carte.onclick = () => rendre({ genre: "change", vers: b }); return carte;
  }));
}

/* ---------- Actions ---------- */
async function attaquer(cote, a) {
  const de = duel[cote], cible = autre(cote), vers = duel[cible], s = Scene.acteurs, sens = cote === "moi" ? 1 : -1, n = partie;
  const dresseur = cote === "moi" ? "quinquin" : "minot";
  Scene.jouer(dresseur, "order", true); setTimeout(() => Scene.jouer(dresseur, "idle", true), 700);
  de.jus -= a.cout; plaque(cote);
  await dire(`${de.nom} lance ${a.nom} !`, 120);
  if (a.soin || a.garde) {
    Scene.jouer(cote, "attack");
    Scene.monter(cote, ECLATS[a.type], a.soin ? "plus" : "etoile", a.soin ? 20 : 9);
    await attendre(650); verifier(n);
    if (a.soin) { const gain = Math.min(de.formeMax - de.forme, Math.round(de.formeMax * a.soin)); de.forme += gain; flotter(cote, `+${gain}`, "soin"); }
    else de.garde = 3;
    plaque(cote); Scene.jouer(cote, "idle", true);
    await dire(a.soin ? `${de.nom} reprend de la Forme.` : `${de.nom} se met en garde.`); return;
  }
  const contact = a.type === "Brut";
  await Scene.mener(s[cote], { dx: -7 * sens }, 0.16);
  Scene.jouer(cote, "attack");
  if (contact) {
    const [ax, ay] = Scene.ecran(cote), [bx, by] = Scene.ecran(cible), S = Scene.mesures().S;
    await Scene.mener(s[cote], { dx: (bx - ax) / S - 34 * sens, dy: (by - ay) / S }, 0.2, (t) => t * t);
  } else { Scene.projeter(a.type, cote, cible); await Scene.mener(s[cote], { dx: 8 * sens }, 0.12); await attendre(430); }
  verifier(n);
  if (Math.random() > a.precision) {
    flotter(cible, "Raté", "neutre"); Scene.mener(s[cible], { dx: 14 * sens }, 0.12).then(() => Scene.mener(s[cible], { dx: 0 }, 0.2));
    await Scene.mener(s[cote], { dx: 0, dy: 0 }, 0.25); Scene.jouer(cote, "idle", true);
    await dire(`${vers.nom} esquive !`); return;
  }
  const { valeur, effet, critique } = degats(a, de, vers, Scene.etat), perdu = Math.min(vers.forme, valeur), fort = effet > 1 || critique;
  Scene.eclater(a.type, cible, fort); Scene.secouer(fort ? 6 : 3); if (fort) Scene.flasher();
  s[cible].blanc = 1; Scene.jouer(cible, "hurt", true);
  vers.forme -= perdu; plaque(cible);
  const pl = $(`.plaque.${cible}`); pl.classList.remove("touche"); void pl.offsetWidth; pl.classList.add("touche");
  flotter(cible, `−${valeur}`, fort ? "fort" : "coup");
  if (effet !== 1) flotter(cible, effet > 1 ? "Super efficace !" : "Peu efficace", effet > 1 ? "mot fort" : "mot neutre", 68);
  else if (critique) flotter(cible, "Coup critique !", "mot fort", 68);
  Scene.mener(s[cible], { dx: 9 * sens, blanc: 0 }, 0.16).then(() => Scene.mener(s[cible], { dx: 0 }, 0.3));
  await attendre(120);
  await Scene.mener(s[cote], { dx: 0, dy: 0 }, 0.28);
  Scene.jouer(cote, "idle", true); await attendre(180); Scene.jouer(cible, "idle", true); verifier(n);
  if (vers.forme <= 0) return;
  if (a.siphon) { const vol = Math.min(a.siphon, vers.jus); vers.jus -= vol; de.jus = Math.min(de.jusMax, de.jus + vol); plaque("moi"); plaque("lui"); flotter(cote, `+${vol} Jus`, "jus"); await dire(`${de.nom} aspire ${vol} de Jus.`); }
  if (a.affliction && !vers.affliction && Math.random() < a.chance) {
    vers.affliction = { id: a.affliction, reste: 3 }; plaque(cible);
    await dire(`${vers.nom} a ${{ chaud: "un Coup de chaud", tremblote: "la Tremblote", trouille: "la Trouille" }[a.affliction]} !`);
  }
}
async function sortir(cote) { const d = cote === "moi" ? -1 : 1; Scene.jouer(cote, "walk", true); await Scene.mener(Scene.acteurs[cote], { dx: 60 * d, alpha: 0 }, 0.4); }
async function entrer(cote, b) {
  const a = Scene.acteurs[cote], d = cote === "moi" ? -1 : 1;
  duel[cote] = b; Object.assign(a, { figure: b.id, dx: 60 * d, dy: 0, alpha: 0, ecrase: 1, blanc: 0 });
  plaque(cote); if (duel.moi && duel.lui) frise();
  Scene.jouer(cote, "walk", true);
  await Scene.mener(a, { dx: 0, alpha: 1 }, 0.55); Scene.jouer(cote, "idle", true);
}
async function changer(cote, b) {
  duel[cote].garde = 0;
  await dire(`${duel[cote].nom}, reviens !`, 100); await sortir(cote);
  await Promise.all([entrer(cote, b), dire(`À toi, ${b.nom} !`)]);
}
async function reposer(cote) {
  const b = duel[cote], gain = Math.min(b.jusMax - b.jus, Math.round(b.jusMax * 0.45));
  Scene.monter(cote, ["#ffe07a", "#ffa52b", "#fff6df"], "z", 7);
  b.jus += gain; plaque(cote); flotter(cote, `+${gain} Jus`, "jus");
  await dire(`${b.nom} souffle un peu et reprend du Jus.`);
}
async function objet(o) {
  const b = duel.moi; o.nombre--;
  Scene.monter("moi", o.jus && !o.forme ? ["#ffa52b", "#ffe07a"] : ["#7be08a", "#eaffd0"], "plus", 18);
  if (o.forme) { const g = Math.min(o.forme, b.formeMax - b.forme); b.forme += g; if (g) flotter("moi", `+${g}`, "soin"); }
  if (o.jus) { const g = Math.min(o.jus, b.jusMax - b.jus); b.jus += g; if (g) flotter("moi", `+${g} Jus`, "jus", 68); }
  if (o.soigne) b.affliction = null;
  plaque("moi"); await dire(`Quinquin donne : ${o.nom}. ${b.nom} se régale !`);
}
async function tomber(cote) {
  const b = duel[cote], a = Scene.acteurs[cote]; Object.assign(b, { affliction: null, garde: 0 });
  Scene.activer(null); Scene.jouer(cote, "hurt", true);
  await Scene.mener(a, { ecrase: 0.35, alpha: 0 }, 0.6, (t) => t * t); plaque(cote);
  await dire(`${b.nom} n’en peut plus !`);
}

/* ---------- Le duel ---------- */
async function jouerTour(cote) {
  const b = duel[cote]; aQui(cote); frise(); await ruban(cote);
  if (b.garde) b.garde--;
  if (b.affliction?.id === "tremblote" && Math.random() < 0.25) { plaque(cote); await dire(`${b.nom} tremble trop pour bouger !`); }
  else {
    let action;
    if (cote === "moi") action = await choisir();
    else { await dire("Le Minot réfléchit…", 450); action = choixDuMinot(duel.lui, duel.moi, Scene.etat); }
    if (action.genre === "abandon") return "lui";
    if (action.genre === "attaque") await attaquer(cote, action.attaque);
    if (action.genre === "repos") await reposer(cote);
    if (action.genre === "objet") await objet(action.objet);
    if (action.genre === "change") await changer(cote, action.vers);
  }
  const x = duel[cote];
  if (x === b && x.affliction && x.forme > 0 && duel[autre(cote)].forme > 0) {   // l'affliction agit à la fin de son tour
    if (x.affliction.id === "chaud") { const perte = Math.min(x.forme, Math.round(x.formeMax * 0.07)); x.forme -= perte; flotter(cote, `−${perte}`, "coup"); Scene.monter(cote, ECLATS.Braise, "flamme", 9); plaque(cote); await dire(`Le Coup de chaud fatigue ${x.nom}.`, 350); }
    if (--x.affliction.reste <= 0 && x.forme > 0) { x.affliction = null; plaque(cote); await dire(`${x.nom} va mieux.`, 350); }
  }
  for (const c of ["lui", "moi"]) if (duel[c].forme <= 0) {
    await tomber(c);
    const restants = duel.equipes[c].filter((y) => y.forme > 0);
    if (!restants.length) return autre(c);
    if (c === "moi") { aQui("moi"); const { vers } = await new Promise((ok) => equipe(ok)); montrer("attente"); await Promise.all([entrer("moi", vers), dire(`À toi, ${vers.nom} !`)]); }
    else { aQui("lui"); await Promise.all([entrer("lui", restants[0]), dire(`Le Minot envoie ${restants[0].nom} !`)]); }
    duel.file = [];                                              // un nouveau venu : on recompte l'ordre
  }
  return null;
}
async function commencer(avecAffiche = true) {
  const n = ++partie;
  Object.assign(duel, { tour: 1, file: [], moi: null, lui: null, cote: null });
  duel.equipes = { moi: [["chiconou", 12], ["nenugrog", 11], ["pinchon", 10], ["chauvelune", 11], ["anguibulle", 12]].map((x) => creer(...x)), lui: [["calissou", 13], ["briquol", 11], ["moustikik", 11]].map((x) => creer(...x)) };
  duel.sacoche = SACOCHE.map((o) => ({ ...o }));
  $("#fin").hidden = true; montrer("attente"); aQui(null); document.body.classList.add("ouverture");
  for (const [cle, dx] of [["quinquin", -70], ["minot", 70]]) { Object.assign(Scene.acteurs[cle], { dx, alpha: 1 }); Scene.jouer(cle, "walk", true); }
  for (const cle of ["moi", "lui"]) Object.assign(Scene.acteurs[cle], { figure: null, alpha: 0 });
  try {
    if (avecAffiche) { const v = $("#affiche"); v.hidden = false; await Promise.race([attendre(2100), new Promise((ok) => { v.onclick = ok; })]); v.hidden = true; verifier(n); }
    await Promise.all(["quinquin", "minot"].map((cle) => Scene.mener(Scene.acteurs[cle], { dx: 0 }, 0.7)));
    Scene.jouer("quinquin", "idle", true); Scene.jouer("minot", "idle", true);
    await dire("Le Minot veut se mesurer à toi !");
    duel.lui = duel.equipes.lui[0]; duel.moi = duel.equipes.moi[0]; plaque("moi"); plaque("lui"); frise();
    document.body.classList.remove("ouverture");
    await Promise.all([entrer("lui", duel.lui), dire(`Le Minot envoie ${duel.lui.nom} !`)]);
    await Promise.all([entrer("moi", duel.moi), dire(`En avant, ${duel.moi.nom} !`)]);
    for (let gagnant = null; ; duel.tour++) {
      duel.file = ordre();
      while (duel.file.length && !gagnant) { const cote = duel.file[0]; gagnant = await jouerTour(cote); verifier(n); duel.file.shift(); }
      if (gagnant) { finir(gagnant); return; }
    }
  } catch (e) { if (!(e instanceof Arret)) throw e; }
}
function finir(gagnant) {
  aQui(null); montrer("attente"); $("#texte").textContent = gagnant === "moi" ? "Quinquin remporte le duel !" : "Le Minot remporte le duel.";
  if (gagnant === "moi" && duel.moi.forme > 0) Scene.jouer("moi", "attack", true);
  $("#fin h2").textContent = gagnant === "moi" ? "Gagné !" : "Perdu…";
  $("#fin p").textContent = gagnant === "moi" ? "« T’as eu de la chance, Quinquin. On se reverra. »" : "« Reviens quand t’auras mangé d’la soupe ! »";
  $("#fin").dataset.gagnant = gagnant; $("#fin").hidden = false; $("#fin button").focus();
}

/* ---------- Le décor (réglage de la maquette) ---------- */
function decor() {
  const e = Scene.etat, avantage = [LIEUX[e.lieu].bonus, e.meteo === "pluie" ? "Flotte" : null].filter(Boolean);
  $("#lieu .ou").textContent = `${LIEUX[e.lieu].nom}, ${MOMENTS[e.moment].toLowerCase()}`;
  $("#lieu .quoi").textContent = avantage.length ? `${[...new Set(avantage)].map((t) => `${t} +${avantage.filter((x) => x === t).length * 10} %`).join(" · ")}` : "Terrain neutre";
  for (const [cle, valeurs] of [["lieu", LIEUX], ["moment", MOMENTS], ["meteo", METEOS]])
    $(`#reglages [data-cle="${cle}"]`).replaceChildren(...Object.entries(valeurs).map(([id, v]) => {
      const b = el("button", "", v.nom ?? v); b.type = "button"; b.setAttribute("aria-pressed", e[cle] === id);
      b.onclick = () => { e[cle] = id; decor(); }; return b;
    }));
}
$("#lieu").onclick = () => { $("#reglages").hidden = !$("#reglages").hidden; };
$("#fermer").onclick = () => { $("#reglages").hidden = true; };
$("#fin button").onclick = () => commencer(false);
$("#message").onclick = () => presser?.();
addEventListener("keydown", (ev) => { if (ev.key === "Escape") { if (!$("#reglages").hidden) $("#reglages").hidden = true; else $(".retour")?.click(); } });
addEventListener("resize", () => Scene.cadrer());

for (const nom of ["forme", "jus"]) for (const i of document.querySelectorAll(`.jauge.${nom} .picto`)) i.src = D.icones[nom];
for (const [cle, id] of [["quinquin", "quinquin"], ["minot", "minot"], ["bete1", "chiconou"], ["bete2", "calissou"]]) {
  const toile = $(`#affiche .${cle}`), f = D.figures[id]; toile.width = f.l; toile.height = f.h;
  IMG.figures[id].decode().then(() => toile.getContext("2d").drawImage(IMG.figures[id], 0, 0, f.l, f.h, 0, 0, f.l, f.h));
}
{ // la surface du Jus : une vague de points
  const v = document.createElement("canvas"), k = v.getContext("2d"); v.width = 16; v.height = 4; k.fillStyle = "#fff0b0";
  for (let x = 0; x < 16; x++) { const y = Math.round(1 + Math.sin(x / 16 * Math.PI * 2)); k.fillRect(x, y, 1, 1); k.globalAlpha = 0.45; k.fillRect(x, y + 1, 1, 1); k.globalAlpha = 1; }
  document.documentElement.style.setProperty("--vague", `url(${v.toDataURL()})`);
}
Promise.all([...toutes().map((i) => i.decode()), document.fonts.load("20px Jersey15"), document.fonts.load("20px Jersey10")]).then(() => { decor(); Scene.demarrer(); commencer(); });
