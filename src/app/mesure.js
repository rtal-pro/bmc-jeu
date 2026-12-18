  // src/app/mesure.js
  // Le compteur d'images de l'Atelier (D19, lot 0 du marais) : les images de la dernière seconde, et une mesure d'une
  // minute qui relève chaque seconde. Seuil du cahier (docs/conception/2026-12-18-marais-audomarois.md) : 55 images
  // par seconde en moyenne, aucune seconde sous 30. Et le temps que la page a mis à être prête (relecture du lot 2) :
  // sur l'iPad, ses quelque 3 200 images se décodent avant la première image du jeu.
  var FrameMeter = class {
    constructor() {
      this.secondStart = null;
      this.framesThisSecond = 0;
      this.lastSecond = null;     // images de la dernière seconde pleine
      this.run = null;            // la mesure en cours : { seconds, counts }
      this.result = null;         // la dernière mesure finie : { mean, worst, under30, seconds }
      this.readySeconds = null;   // de l'ouverture de la page à la première image du jeu
    }
    // La page est prête `now` millisecondes après son ouverture (performance.now()).
    ready(now) {
      this.readySeconds = now / 1000;
    }
    // Une image dessinée à l'instant `now` (millisecondes). Rend true quand une seconde vient de se finir.
    tick(now) {
      if (this.secondStart === null) this.secondStart = now;
      this.framesThisSecond++;
      if (now - this.secondStart < 1000) return false;
      this.lastSecond = Math.round(this.framesThisSecond * 1000 / (now - this.secondStart));
      this.secondStart = now;
      this.framesThisSecond = 0;
      if (this.run) {
        this.run.counts.push(this.lastSecond);
        if (this.run.counts.length >= this.run.seconds) {
          const counts = this.run.counts;
          this.result = {
            seconds: counts.length,
            mean: Math.round(counts.reduce((sum, count) => sum + count, 0) / counts.length),
            worst: Math.min(...counts),
            under30: counts.filter((count) => count < 30).length
          };
          this.run = null;
        }
      }
      return true;
    }
    start(seconds) {
      this.run = { seconds, counts: [] };
      this.result = null;
    }
    // Ce que l'Atelier affiche sous le bouton.
    describe() {
      const ready = this.readySeconds === null ? "" : `Page prête en ${this.readySeconds.toFixed(1).replace(".", ",")} s. `;
      if (this.run) return `${ready}Mesure en cours : ${this.run.counts.length} s sur ${this.run.seconds}. Marche pendant ce temps.`;
      if (!this.result) return `${ready}Une minute de marche : seuil 55 en moyenne, jamais sous 30.`;
      const result = this.result, verdict = result.mean >= 55 && result.under30 === 0 ? "fluide" : "pas assez fluide";
      return `${ready}Sur ${result.seconds} s : ${result.mean} en moyenne, pire seconde ${result.worst}, ${result.under30} seconde(s) sous 30 : ${verdict}.`;
    }
  };
