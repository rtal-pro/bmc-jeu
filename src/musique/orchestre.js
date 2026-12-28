// L'orchestre : lit une partition (src/musique/theme_*.js) et la joue en Web Audio, sans aucun fichier son.
// Deux moitiés : partitionEnNotes() calcule les notes (pur, sans son) ; Orchestre les fait sonner.
const Partition = (() => {
  const DEGRES = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 };
  const QUALITES = { "": [0, 4, 7], m: [0, 3, 7], 7: [0, 4, 7, 10], m7: [0, 3, 7, 10], m6: [0, 3, 7, 9], sus: [0, 5, 7] };
  const classe = nom => (DEGRES[nom[0]] + (nom[1] === "#" ? 1 : nom[1] === "b" ? 11 : 0)) % 12;

  function lireLigne(ligne, debut) {
    const notes = [];
    let t = debut;
    for (const mot of ligne.split(" ").filter(Boolean)) {
      const [, nom, octave, duree] = mot.match(/^([A-G][#b]?|r)(\d?)\.(\d+)$/);
      if (nom !== "r") notes.push({ t, d: +duree, m: 12 * (+octave + 1) + classe(nom) });
      t += +duree;
    }
    return notes;
  }

  function lireAccord(texte) {
    const [haut, bas] = texte.split("/");
    const [, nom, qualite] = haut.match(/^([A-G][#b]?)(.*)$/);
    const fond = classe(nom);
    return { texte, fond, sons: QUALITES[qualite].map(i => (fond + i) % 12), basse: bas ? classe(bas) : fond };
  }

  const grille = theme => theme.accords.flatMap((mesure, i) => {
    const mots = mesure.split(" ");
    return mots.map((mot, k) => ({ ...lireAccord(mot), t: 16 * i + k * 16 / mots.length, d: 16 / mots.length, mesure: i }));
  });

  // La note de cette classe la plus proche d'une hauteur donnée.
  const proche = (pc, cible) => cible + ((pc - cible) % 12 + 18) % 12 - 6;

  // La basse. A : 3+3+2 croches, sur la tonique et la quinte. B : à la noire. C : le galop 3+1+4.
  function basse(accords, partieDe) {
    const notes = [];
    accords.forEach((a, i) => {
      const grave = proche(a.basse, 43), suivant = proche(accords[(i + 1) % accords.length].basse, 43);
      const quinte = a.basse === a.fond ? grave + 7 : grave + 12;   // basse tenue ou renversée : l'octave
      const passage = suivant === grave ? quinte : suivant + (suivant > grave ? -2 : 2);
      const pose = (dt, d, m) => notes.push({ t: a.t + dt, d, m });
      const partie = partieDe(a.mesure);
      if (partie === "B") { pose(0, 4, grave); pose(4, 4, quinte); if (a.d === 16) { pose(8, 4, grave); pose(12, 4, quinte); } }
      else if (partie === "C") for (let k = 0; k < a.d; k += 8) { pose(k, 3, grave); pose(k + 3, 1, grave); pose(k + 4, 4, k ? quinte : grave); }
      else if (a.d === 16) { pose(0, 6, grave); pose(6, 6, quinte); pose(12, 4, accordContient(a, passage) ? passage : grave); }
      else { pose(0, 6, grave); pose(6, 2, quinte); }
    });
    return notes;
  }
  const accordContient = (a, m) => a.sons.includes(((m % 12) + 12) % 12);

  // L'arpège brisé en croches, dans un registre serré : il ne saute jamais plus que l'accord.
  function arpege(accords, centre) {
    const notes = [];
    for (const a of accords) {
      const sons = a.sons.slice(-3).map(pc => proche(pc, centre)).sort((x, y) => x - y);
      const dessin = [0, 1, 2, 1];
      for (let k = 0; k < a.d / 2; k++) notes.push({ t: a.t + 2 * k, d: 2, m: sons[dessin[k % 4]] });
    }
    return notes;
  }

  // Les accords tenus : chaque voix va au son le plus proche.
  const nappe = (accords, centre) => accords.flatMap(a => a.sons.slice(-3).map(pc => ({ t: a.t, d: a.d, m: proche(pc, centre) })));

  function batterie(theme, partieDe) {
    const notes = [];
    for (let i = 0; i < theme.accords.length; i++) {
      const partie = partieDe(i), dernier = (i + 1) % 8 === 0;
      const pose = (temps, m) => temps.forEach(t => notes.push({ t: 16 * i + t, d: 1, m }));
      if (partie !== "B") pose(partie === "C" ? [0, 3, 8, 11] : [0, 6, 12], 36);
      if (partie === "C") pose([4, 12], 38);
      pose(partie === "B" ? [4, 12] : [2, 4, 6, 10, 12, 14], 42);
      if (dernier) pose([12, 13, 14, 15], 38);
    }
    return notes;
  }

  function enNotes(theme) {
    const partieDe = mesure => theme.parties.find(p => mesure >= p.debut && mesure < p.debut + p.mesures).nom[0];
    const accords = grille(theme);
    const lire = lignes => lignes.flatMap((ligne, i) => lireLigne(ligne, 16 * i));
    const contre = lire(theme.contrechant);
    const libres = accords.filter(a => !theme.contrechant[a.mesure]);
    return {
      longueur: 16 * theme.accords.length, accords,
      force: t => theme.parties.find(p => t < 16 * (p.debut + p.mesures)).force,
      voix: {
        chant: lire(theme.chant), contre: contre.concat(arpege(libres, 67)), basse: basse(accords, partieDe),
        harpe: arpege(accords, 60), nappe: nappe(accords, 62), batterie: batterie(theme, partieDe),
      },
    };
  }
  return { enNotes, lireLigne, lireAccord };
})();

// Les habillages : la même partition, d'autres instruments. [instrument, volume, transposition, position gauche-droite]
const HABILLAGES = {
  console: {
    nom: "Console 1996", tempo: 126, salle: 0,
    voix: { chant: ["carre50", .20, 0, 0], contre: ["carre25", .11, 0, 0], basse: ["onde", .34, 0, 0], batterie: ["percussion", .16, 0, 0] },
  },
  jour: {
    nom: "Marais, le jour", tempo: 122, salle: .22,
    voix: { chant: ["flute", .30, 0, -.1], contre: ["accordeon", .085, 0, .35], basse: ["contrebasse", .42, 0, 0],
      harpe: ["harpe", .17, 0, -.4], nappe: ["cordes", .045, 0, .1], batterie: ["balai", .12, 0, .15] },
  },
  nuit: {
    nom: "Marais, la nuit", tempo: 88, salle: .42,
    voix: { chant: ["boite", .20, 0, .1], basse: ["contrebasse", .30, 0, 0], harpe: ["harpe", .15, 0, -.35], nappe: ["cordes", .065, 0, 0] },
  },
};

class Orchestre {
  constructor(ctx, theme, habillage = "jour") {
    this.ctx = ctx; this.partition = Partition.enNotes(theme); this.muettes = new Set();
    this.bruit = this.tampon(1, () => Math.random() * 2 - 1);
    this.cordesPincees = new Map();
    const limite = ctx.createDynamicsCompressor();
    limite.threshold.value = -7; limite.ratio.value = 6; limite.attack.value = .005; limite.release.value = .2;
    this.sortie = ctx.createGain(); this.sortie.gain.value = .8;
    this.sortie.connect(limite).connect(ctx.destination);
    this.salle = ctx.createConvolver();
    this.salle.buffer = this.echo(1.9);
    this.salle.connect(this.sortie);
    this.ondes = { carre50: this.carre(.5), carre25: this.carre(.25) };
    this.position = 0; this.minuterie = null;
    this.choisir(habillage);
  }
  tampon(secondes, f) {
    const n = Math.floor(secondes * this.ctx.sampleRate), b = this.ctx.createBuffer(1, n, this.ctx.sampleRate), d = b.getChannelData(0);
    for (let i = 0; i < n; i++) d[i] = f(i, n);
    return b;
  }
  echo(secondes) {
    const { sampleRate } = this.ctx, n = Math.floor(secondes * sampleRate), b = this.ctx.createBuffer(2, n, sampleRate);
    for (let c = 0; c < 2; c++) {
      const d = b.getChannelData(c);
      let doux = 0;                                       // de plus en plus sourd en s'éteignant, comme une vraie salle
      for (let i = 0; i < n; i++) { const x = i / n; doux += (Math.random() * 2 - 1 - doux) * (.6 - .5 * x); d[i] = doux * (1 - x) ** 3; }
    }
    return b;
  }
  carre(part) {                                           // la note carrée des consoles : « part » de la période en haut
    const n = 40, re = new Float32Array(n), im = new Float32Array(n);
    for (let k = 1; k < n; k++) { re[k] = Math.sin(2 * Math.PI * k * part) / (Math.PI * k); im[k] = (1 - Math.cos(2 * Math.PI * k * part)) / (Math.PI * k); }
    return this.ctx.createPeriodicWave(re, im);
  }
  cordePincee(m) {                                        // Karplus-Strong : un bruit bref qui tourne et s'adoucit
    if (!this.cordesPincees.has(m)) {
      const sr = this.ctx.sampleRate, periode = Math.round(sr / this.hz(m)), ligne = new Float32Array(periode);
      let avant = 0;
      for (let i = 0; i < periode; i++) ligne[i] = avant += (Math.random() * 2 - 1 - avant) * .45;
      const moyenne = ligne.reduce((s, x) => s + x, 0) / periode;
      for (let i = 0; i < periode; i++) ligne[i] -= moyenne;
      const b = this.tampon(1.8, (i, n) => {
        const p = i % periode, y = ligne[p];
        ligne[p] = .997 * .5 * (y + ligne[(p + 1) % periode]);
        return 1.6 * y * Math.min(1, (n - i) / 2000);
      });
      this.cordesPincees.set(m, { b, juste: this.hz(m) * (periode + .5) / sr });
    }
    return this.cordesPincees.get(m);
  }
  hz(m) { return 440 * 2 ** ((m - 69) / 12); }

  choisir(habillage) {
    const reprise = this.minuterie !== null;
    if (reprise) this.arreter();
    this.habillage = HABILLAGES[habillage];
    if (this.bus) for (const nœud of Object.values(this.bus)) nœud.disconnect();
    this.bus = {};
    for (const [voix, [, , , cote]] of Object.entries(this.habillage.voix)) {
      const gain = this.ctx.createGain(), pan = this.ctx.createStereoPanner(), envoi = this.ctx.createGain();
      pan.pan.value = cote; envoi.gain.value = voix === "basse" ? this.habillage.salle * .3 : this.habillage.salle;
      gain.gain.value = this.muettes.has(voix) ? 0 : 1;
      gain.connect(pan); pan.connect(this.sortie); pan.connect(envoi).connect(this.salle);
      this.bus[voix] = gain;
    }
    if (reprise) this.jouer();
  }
  couper(voix, muette) {
    muette ? this.muettes.add(voix) : this.muettes.delete(voix);
    if (this.bus[voix]) this.bus[voix].gain.setTargetAtTime(muette ? 0 : 1, this.ctx.currentTime, .02);
  }
  get pas() { return 15 / this.habillage.tempo; }        // une double croche, en secondes

  // Fait sonner les notes de [de, a[ (en doubles croches) ; « quand » est l'heure de « de ».
  poser(de, a, quand) {
    for (const [voix, [instrument, volume, transpose]] of Object.entries(this.habillage.voix))
      for (const n of this.partition.voix[voix])
        if (n.t >= de && n.t < a) this[instrument](this.bus[voix], quand + (n.t - de) * this.pas, n.d * this.pas, n.m + transpose, volume * this.partition.force(n.t));
  }
  jouer() {
    if (this.minuterie !== null) return;
    const L = this.partition.longueur;
    this.position = Math.floor(this.position) % L;
    this.origine = this.ctx.currentTime + .08 - this.position * this.pas;
    let suivante = this.position;                         // compte sans revenir à zéro : la boucle est sans couture
    const avancer = () => {
      const jusque = Math.ceil((this.ctx.currentTime + .35 - this.origine) / this.pas);
      if (suivante * this.pas + this.origine < this.ctx.currentTime - .5) suivante = jusque;  // page endormie : on ne rattrape pas
      for (; suivante < jusque; suivante++) this.poser(suivante % L, suivante % L + 1, this.origine + suivante * this.pas);
    };
    avancer();
    this.minuterie = setInterval(avancer, 60);
  }
  ici() {                                                 // où en est la lecture, en doubles croches
    if (this.minuterie === null) return this.position;
    return Math.max(0, (this.ctx.currentTime - this.origine) / this.pas) % this.partition.longueur;
  }
  arreter() {
    if (this.minuterie === null) return;
    this.position = this.ici();
    clearInterval(this.minuterie); this.minuterie = null;
    for (const source of this.enCours || []) { try { source.stop(); } catch { /* déjà finie */ } }
    this.enCours = new Set();
  }
  aller(t) { const joue = this.minuterie !== null; this.arreter(); this.position = t; if (joue) this.jouer(); }

  // --- Les instruments : (sortie, heure, durée, hauteur, volume) ---
  lancer(source, t, fin) {
    this.enCours = this.enCours || new Set();
    this.enCours.add(source); source.onended = () => this.enCours.delete(source);
    source.start(t); source.stop(fin);
  }
  enveloppe(sortie, t, points) {
    const g = this.ctx.createGain();
    g.gain.setValueAtTime(0, t);
    for (const [dt, v] of points) g.gain.linearRampToValueAtTime(v, t + dt);
    g.connect(sortie);
    return g;
  }
  oscillateur(vers, t, fin, hz, type, detune = 0) {
    const o = this.ctx.createOscillator();
    typeof type === "string" ? o.type = type : o.setPeriodicWave(type);
    o.frequency.value = hz; o.detune.value = detune;
    o.connect(vers); this.lancer(o, t, fin);
    return o;
  }
  vibrato(o, t, fin, retard, cents) {
    const lent = this.ctx.createOscillator(), force = this.ctx.createGain();
    lent.frequency.value = 5.3; force.gain.setValueAtTime(0, t); force.gain.setValueAtTime(0, t + retard); force.gain.linearRampToValueAtTime(cents, t + retard + .2);
    lent.connect(force).connect(o.detune); this.lancer(lent, t, fin);
  }
  puce(onde, sortie, t, d, m, v) {
    const g = this.enveloppe(sortie, t, [[.004, v], [d * .85, v * .45], [d * .97, 0]]);
    const o = this.oscillateur(g, t, t + d, this.hz(m), onde);
    if (d > .4) this.vibrato(o, t, t + d, .25, 14);
  }
  carre50(...a) { this.puce(this.ondes.carre50, ...a); }
  carre25(...a) { this.puce(this.ondes.carre25, ...a); }
  onde(sortie, t, d, m, v) { this.oscillateur(this.enveloppe(sortie, t, [[.004, v], [d * .8, v], [d * .92, 0]]), t, t + d, this.hz(m), "triangle"); }
  frappe(sortie, t, m, v, doux) {
    const [duree, filtre, freq] = { 36: [.12, "lowpass", 160], 38: [.13, "bandpass", 1800], 42: [doux ? .09 : .04, "highpass", 6500] }[m];
    const s = this.ctx.createBufferSource(), f = this.ctx.createBiquadFilter();
    s.buffer = this.bruit; f.type = filtre; f.frequency.value = freq;
    const force = v * { 36: 3.2, 38: doux ? .8 : 1.1, 42: .7 }[m];
    s.connect(f).connect(this.enveloppe(sortie, t, [[doux ? .012 : .002, force], [duree, 0]]));
    this.lancer(s, t, t + duree);
  }
  percussion(sortie, t, d, m, v) { this.frappe(sortie, t, m, v, false); }
  balai(sortie, t, d, m, v) { this.frappe(sortie, t, m, v, true); }
  flute(sortie, t, d, m, v) {
    const fin = t + d + .07, g = this.enveloppe(sortie, t, [[.035, v], [.12, v * .85], [Math.max(.13, d - .02), v * .75], [d + .06, 0]]);
    for (const [k, force] of [[1, 1], [2, .22], [3, .07]]) {
      const p = this.ctx.createGain(); p.gain.value = force; p.connect(g);
      const o = this.oscillateur(p, t, fin, this.hz(m) * k, "sine");
      if (d > .35) this.vibrato(o, t, fin, .18, 11);
    }
    const s = this.ctx.createBufferSource(), f = this.ctx.createBiquadFilter();   // le souffle
    s.buffer = this.bruit; f.type = "bandpass"; f.frequency.value = this.hz(m) * 2; f.Q.value = 2;
    s.connect(f).connect(this.enveloppe(sortie, t, [[.02, v * .22], [.09, v * .03], [d, 0]])); this.lancer(s, t, Math.min(fin, t + .95));
  }
  accordeon(sortie, t, d, m, v) {
    const g = this.enveloppe(sortie, t, [[.03, v], [d * .9, v * .8], [d + .03, 0]]), f = this.ctx.createBiquadFilter();
    f.type = "lowpass"; f.frequency.value = 2600; f.connect(g);
    for (const ecart of [-7, 7]) this.oscillateur(f, t, t + d + .04, this.hz(m), this.ondes.carre25, ecart);   // deux lames presque justes
  }
  cordes(sortie, t, d, m, v) {
    const g = this.enveloppe(sortie, t, [[Math.min(.25, d * .4), v], [d, v * .85], [d + .3, 0]]), f = this.ctx.createBiquadFilter();
    f.type = "lowpass"; f.frequency.value = 1500; f.connect(g);
    for (const ecart of [-9, 0, 8]) this.oscillateur(f, t, t + d + .32, this.hz(m), "sawtooth", ecart);
  }
  harpe(sortie, t, d, m, v) {
    const { b, juste } = this.cordePincee(m), s = this.ctx.createBufferSource(), g = this.ctx.createGain();
    s.buffer = b; s.playbackRate.value = juste; g.gain.value = v; s.connect(g).connect(sortie);
    this.lancer(s, t, t + 1.7);
  }
  contrebasse(sortie, t, d, m, v) {
    const g = this.enveloppe(sortie, t, [[.008, v], [d * .5, v * .5], [d * .95, 0]]);
    this.oscillateur(g, t, t + d, this.hz(m), "triangle");
    const p = this.ctx.createGain(); p.gain.value = .35; p.connect(g); this.oscillateur(p, t, t + d, this.hz(m) * 2, "sine");
  }
  boite(sortie, t, d, m, v) {                             // la boîte à musique : une lame et ses partiels qui s'éteignent vite
    for (const [k, force, dure] of [[1, 1, 1.6], [2.76, .3, .5], [5.4, .12, .2]])
      this.oscillateur(this.enveloppe(sortie, t, [[.003, v * force], [dure * .25, v * force * .4], [dure, 0]]), t, t + dure, this.hz(m) * k, "sine");
  }
}
