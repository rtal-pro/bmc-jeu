  // src/rendu/carres.js
  // Le sol rangé par carrés (D19) : une image ne dessine que les carrés de 16 × 16 cases qui touchent l'écran, et son
  // coût ne dépend plus de la taille de la carte. Les sols se recouvrent dans l'ordre de leur pose (rendu/pose.js) :
  // chaque groupe de pose est une couche, et l'on dessine couche par couche. Dans une couche, les carreaux ne se
  // recouvrent pas (un par coin de la grille décalée, ou plusieurs sur la même case, donc dans le même carré) : changer
  // leur ordre d'un carré à l'autre ne change donc aucun point de l'image.
  var CHUNK_SIZE = 16;     // côté d'un carré, en cases
  var CHUNK_MARGIN = 2;    // de combien un carreau déborde de son carré, en cases ; une couche qui en porte de plus grands garde sa propre marge
  var ChunkedLot = class extends Lot {
    constructor(gl, capacite) {
      super(gl, capacite, true);
      this.keys = [];
      this.currentLayer = 0;
      this.margins = [CHUNK_MARGIN];
      this.table = null;
    }
    vider() {
      super.vider();
      this.keys = [];
      this.currentLayer = 0;
      this.margins = [CHUNK_MARGIN];
      this.table = null;
    }
    // Ouvre une couche : ce qui sera posé ensuite se dessine après tout ce qui a été posé avant.
    layer() {
      this.currentLayer++;
      this.margins.push(CHUNK_MARGIN);
    }
    // Un carreau, rangé dans le carré qui contient son centre.
    quad(x, y, width, height, region, colour, pied2 = NaN, ventPoids = 0, ventPhase = 0, miroir = false, revers = 0) {
      super.quad(x, y, width, height, region, colour, pied2, ventPoids, ventPhase, miroir, revers);
      // Un grand tapis (une maison sous l'eau, D132) déborde plus loin : sans sa marge, il pourrait manquer au bord de l'écran.
      this.margins[this.currentLayer] = Math.max(this.margins[this.currentLayer], width / 2, height / 2);
      this.keys.push(this.currentLayer, Math.floor((y + height / 2) / CHUNK_SIZE), Math.floor((x + width / 2) / CHUNK_SIZE));
    }
    libre() {
      throw new Error("ChunkedLot : un quadrilatère libre n'a pas de carré");
    }
    // Trie les carreaux par (couche, rangée de carrés, colonne), en gardant leur ordre de pose dans un même carré,
    // et dresse la table des plages : table.start[slot] est le premier carreau du carré numéro slot.
    seal() {
      const quads = this.keys.length / 3;
      if (!quads) return;
      let minRow = Infinity, maxRow = -Infinity, minCol = Infinity, maxCol = -Infinity;
      for (let quad = 0; quad < quads; quad++) {
        const row = this.keys[quad * 3 + 1], col = this.keys[quad * 3 + 2];
        if (row < minRow) minRow = row;
        if (row > maxRow) maxRow = row;
        if (col < minCol) minCol = col;
        if (col > maxCol) maxCol = col;
      }
      const layers = this.currentLayer + 1, rows = maxRow - minRow + 1, cols = maxCol - minCol + 1;
      const cell = (quad) => (this.keys[quad * 3] * rows + this.keys[quad * 3 + 1] - minRow) * cols + this.keys[quad * 3 + 2] - minCol;
      const start = new Uint32Array(layers * rows * cols + 1);
      for (let quad = 0; quad < quads; quad++) start[cell(quad) + 1]++;
      for (let slot = 1; slot < start.length; slot++) start[slot] += start[slot - 1];
      const filled = start.slice(0, -1), floatsPerQuad = 6 * PAR_SOMMET, sorted = new Float32Array(quads * floatsPerQuad);
      for (let quad = 0; quad < quads; quad++) {
        const to = filled[cell(quad)]++;
        sorted.set(this.d.subarray(quad * floatsPerQuad, (quad + 1) * floatsPerQuad), to * floatsPerQuad);
      }
      this.d = sorted;
      this.envoye = -1;
      this.table = { start, layers, rows, cols, minRow, minCol };
    }
    // Dessine les carrés qui touchent le rectangle (x0, y0)–(x1, y1), en cases : une plage par couche et par rangée.
    // Rend le nombre de sommets dessinés.
    drawVisible(x0, y0, x1, y1) {
      const gl = this.gl, table = this.table;
      if (!this.n || !table) return 0;
      gl.bindVertexArray(this.vao);
      if (this.envoye !== this.n) {
        gl.bindBuffer(gl.ARRAY_BUFFER, this.tampon);
        gl.bufferData(gl.ARRAY_BUFFER, this.d.subarray(0, this.n * PAR_SOMMET), gl.STATIC_DRAW);
        this.envoye = this.n;
      }
      const clamp = (value, lo, hi) => Math.max(lo, Math.min(hi, value));
      // Les carrés d'un rang ou d'une colonne qui touchent [from, to], élargi de la marge de la couche.
      const span = (from, to, margin, first, count) => [from - margin, to + margin].map((at) => clamp(Math.floor(at / CHUNK_SIZE) - first, 0, count - 1));
      let drawn = 0, runFirst = 0, runEnd = 0;
      const flush = () => {
        if (runEnd > runFirst) gl.drawArrays(gl.TRIANGLES, runFirst * 6, (runEnd - runFirst) * 6);
        drawn += (runEnd - runFirst) * 6;
      };
      for (let layer = 0; layer < table.layers; layer++) {
        const margin = this.margins[layer];
        const [col0, col1] = span(x0, x1, margin, table.minCol, table.cols), [row0, row1] = span(y0, y1, margin, table.minRow, table.rows);
        for (let row = row0; row <= row1; row++) {
          const base = (layer * table.rows + row) * table.cols, first = table.start[base + col0], end = table.start[base + col1 + 1];
          if (end === first) continue;
          // Deux plages qui se suivent dans le tampon partent ensemble.
          if (first === runEnd) runEnd = end;
          else {
            flush();
            runFirst = first;
            runEnd = end;
          }
        }
      }
      flush();
      gl.bindVertexArray(null);
      return drawn;
    }
  };
  // Les bornes [début, fin[ des éléments d'un tableau trié sur `key` dont la clé est entre lo et hi.
  function windowByKey(sorted, key, lo, hi) {
    const firstAtLeast = (value) => {
      let low = 0, high = sorted.length;
      while (low < high) {
        const middle = (low + high) >> 1;
        if (sorted[middle][key] < value) low = middle + 1;
        else high = middle;
      }
      return low;
    };
    let end = firstAtLeast(hi);
    while (end < sorted.length && sorted[end][key] <= hi) end++;
    return [firstAtLeast(lo), end];
  }
