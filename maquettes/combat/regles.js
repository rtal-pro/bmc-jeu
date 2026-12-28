// Les règles de la maquette, tirées de la bible (M07 à M10) : Forme, Jus, Frite, affinités, afflictions.
// Les chiffres (puissances, coûts, caractéristiques) sont provisoires : la bible les laisse à équilibrer.
const COULEURS = { Verdure: "#3f9443", Braise: "#d94a26", Flotte: "#2f78c8", Gadoue: "#8a5a34", Bourrasque: "#5b83b0", Brut: "#7d7466" };
const ECLATS = {
  Verdure: ["#24603a", "#4fa34a", "#a8dc5e"], Braise: ["#d8341c", "#ff8a1c", "#ffe07a"], Flotte: ["#2f78c8", "#6cc4ee", "#eafcff"],
  Gadoue: ["#4a2c22", "#8a5630", "#c69c5c"], Bourrasque: ["#8fb4d8", "#cfe6f6", "#ffffff"], Brut: ["#ffd23a", "#fff6df", "#ffffff"]
};
// Tableau officiel 100 : ce que l'affinité de l'attaque fait à celle du défenseur.
const EFFICACE = { Flotte: ["Braise", "Gadoue"], Braise: ["Verdure"], Gadoue: [], Bourrasque: ["Braise"], Verdure: ["Flotte", "Gadoue"], Brut: [] };
const FAIBLE = { Flotte: ["Verdure"], Braise: ["Flotte", "Gadoue", "Braise"], Gadoue: ["Flotte", "Verdure"], Bourrasque: [], Verdure: ["Braise"], Brut: [] };
const affinite = (type, cible) => EFFICACE[type].includes(cible.type) ? 1.5 : FAIBLE[type].includes(cible.type) ? 0.65 : 1;

const AFFLICTIONS = {
  chaud: { nom: "Coup de chaud", effet: "perd de la Forme à chaque tour, Patate réduite" },
  tremblote: { nom: "Tremblote", effet: "Frite réduite, peut manquer son tour" },
  trouille: { nom: "Trouille", effet: "Patate et Pif réduits" }
};
const LIEUX = {
  marais: { nom: "Coin de pêche", bonus: "Flotte" },
  ville: { nom: "Place de la ville", bonus: null },
  cote: { nom: "Côte d’Opale", bonus: "Bourrasque" }
};
const MOMENTS = { jour: "Jour", soir: "Soir", nuit: "Nuit" };
const METEOS = { clair: "Temps clair", pluie: "Pluie" };

// cout : le Jus, bonus d'affinité naturelle (−20 %) déjà compté.
const A = (nom, type, force, cout, plus = {}) => ({ nom, type, force, cout, precision: 0.95, ...plus });
const ESPECES = {
  chiconou: { nom: "Chiconou", type: "Verdure", forme: 104, jus: 40, patate: 50, couenne: 50, frite: 56, visage: [38, 31], attaques: [
    A("Coup d’boule", "Brut", 26, 0), A("Rafale d’feuilles", "Verdure", 40, 8),
    A("Vrille collante", "Verdure", 24, 8, { affliction: "tremblote", chance: 0.8 }), A("Bouillon d’chicon", "Verdure", 0, 11, { soin: 0.38 })] },
  nenugrog: { nom: "Nénugrog", type: "Flotte", forme: 122, jus: 34, patate: 48, couenne: 60, frite: 38, visage: [50, 45], attaques: [
    A("Coup d’langue", "Brut", 26, 0), A("Jet d’mare", "Flotte", 40, 8),
    A("Bain d’boue", "Gadoue", 34, 10), A("Carapace d’nénuphar", "Verdure", 0, 8, { garde: true })] },
  pinchon: { nom: "Pinchon", type: "Gadoue", forme: 98, jus: 34, patate: 60, couenne: 54, frite: 48, visage: [32, 40], attaques: [
    A("Pince sèche", "Brut", 28, 0), A("Paquet d’gadoue", "Gadoue", 40, 8),
    A("Pince-mi", "Gadoue", 24, 6, { affliction: "trouille", chance: 0.8 }), A("Garde haute", "Brut", 0, 8, { garde: true })] },
  chauvelune: { nom: "Chauvelune", type: "Bourrasque", forme: 86, jus: 46, patate: 54, couenne: 42, frite: 70, visage: [32, 20], attaques: [
    A("Coup d’aile", "Brut", 26, 0), A("Rafale d’minuit", "Bourrasque", 40, 8),
    A("Cri strident", "Bourrasque", 22, 6, { affliction: "trouille", chance: 0.9 }), A("Siphon", "Bourrasque", 18, 5, { siphon: 10 })] },
  anguibulle: { nom: "Anguibulle", type: "Flotte", forme: 94, jus: 42, patate: 56, couenne: 44, frite: 60, visage: [38, 20], attaques: [
    A("Coup d’fouet", "Brut", 26, 0), A("Bulles à gogo", "Flotte", 38, 8),
    A("Grand plongeon", "Flotte", 54, 14, { precision: 0.8 }), A("Eau claire", "Flotte", 0, 10, { soin: 0.32 })] },
  calissou: { nom: "Calissou", type: "Braise", forme: 108, jus: 40, patate: 55, couenne: 46, frite: 52, visage: [20, 24], attaques: [
    A("Griffe", "Brut", 26, 0), A("Crachat d’braise", "Braise", 38, 8),
    A("Coup d’cagnard", "Braise", 22, 8, { affliction: "chaud", chance: 0.85 }), A("Souffle du Sud", "Bourrasque", 32, 10)] },
  briquol: { nom: "Briquol", type: "Gadoue", forme: 112, jus: 32, patate: 46, couenne: 58, frite: 28, visage: [12, 32], attaques: [
    A("Coup d’coquille", "Brut", 26, 0), A("Coulée d’gadoue", "Gadoue", 38, 8), A("Dans s’coquille", "Brut", 0, 8, { garde: true })] },
  moustikik: { nom: "Moustikik", type: "Bourrasque", forme: 78, jus: 40, patate: 52, couenne: 38, frite: 74, visage: [22, 22], attaques: [
    A("Dard", "Brut", 26, 0), A("Rafale d’ailes", "Bourrasque", 36, 8), A("Pompe à jus", "Brut", 16, 6, { siphon: 10 })] }
};
const SACOCHE = [
  { id: "tarte", nom: "Tarte au maroilles", effet: "+50 de Forme", nombre: 2, forme: 50 },
  { id: "chicoree", nom: "Chicorée chaude", effet: "+20 de Jus", nombre: 2, jus: 20 },
  { id: "gaufre", nom: "Gaufre fourrée", effet: "+25 Forme, +10 Jus", nombre: 3, forme: 25, jus: 10 },
  { id: "betise", nom: "Bêtise de Cambrai", effet: "Soigne l’affliction", nombre: 1, soigne: true }
];

const creer = (id, niveau) => { const espece = ESPECES[id]; return { id, ...espece, niveau, formeMax: espece.forme, jusMax: espece.jus, affliction: null, garde: 0 }; };
const frite = (b) => b.frite * (b.affliction?.id === "tremblote" ? 0.5 : 1);
const patate = (b) => b.patate * (b.affliction?.id === "chaud" ? 0.85 : b.affliction?.id === "trouille" ? 0.78 : 1);
const bonusLieu = (type, etat) => (LIEUX[etat.lieu].bonus === type ? 1.1 : 1) * (etat.meteo === "pluie" && type === "Flotte" ? 1.1 : 1);

function degats(attaque, de, vers, etat, hasard = Math.random) {
  const critique = hasard() < 0.05, effet = affinite(attaque.type, vers);
  const brut = attaque.force * 0.92 * (patate(de) / vers.couenne) * effet * (attaque.type === de.type ? 1.1 : 1) * bonusLieu(attaque.type, etat);
  return { valeur: Math.max(1, Math.round(brut * (vers.garde ? 0.55 : 1) * (critique ? 1.5 : 1) * (0.93 + hasard() * 0.14))), effet, critique };
}
// Le Minot : l'attaque qui rapporte le plus, avec un peu de fantaisie ; à sec, il se repose.
function choixDuMinot(lui, moi, etat) {
  const possibles = lui.attaques.filter((a) => a.cout <= lui.jus);
  if (lui.jus < 8 && Math.random() < 0.6) return { genre: "repos" };
  const note = (a) => (a.garde ? (lui.garde ? 0 : 16) : a.force * affinite(a.type, moi) * (a.type === lui.type ? 1.1 : 1) + (a.affliction && !moi.affliction ? 16 : 0) + (a.siphon && moi.jus > 8 ? 12 : 0)) * (0.7 + Math.random() * 0.6);
  return { genre: "attaque", attaque: possibles.map((a) => [note(a), a]).sort((x, y) => y[0] - x[0])[0][1] };
}
