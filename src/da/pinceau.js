  // src/da/pinceau.js
  // Le pinceau des petits dessins du moteur (src/da/motifs.js) : formes, couleurs du style, arrondi en Pixel HD.
  var rvb = (h) => [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)];
  var Palette = class {
    constructor(st) {
      this.st = st;
      __publicField(this, "couleurs", []);
      __publicField(this, "cache", /* @__PURE__ */ new Map());
      // Une rampe à part (src/da/habillages.js) ne sert d'arrondi qu'aux dessins qui l'emploient.
      this.parMatiere = {};
      this.jeux = /* @__PURE__ */ new Map();
      for (const [k, r] of Object.entries(st.rampes)) {
        const cs = r.map((h) => this.arrondir(rvb(h)));
        this.parMatiere[k] = cs;
        if (!(k in RAMPES_A_PART)) this.couleurs.push(...cs);
      }
    }
    jeu(plus) {
      if (!plus || !plus.length) return this;
      const cle = plus.join(",");
      let j = this.jeux.get(cle);
      if (!j) {
        j = { couleurs: [...this.couleurs, ...plus.flatMap((m) => this.parMatiere[m] ?? [])], cache: /* @__PURE__ */ new Map() };
        this.jeux.set(cle, j);
      }
      return j;
    }
    arrondir(c) {
      return this.st.bits5 ? [(c[0] >> 3) * 8 + 4, (c[1] >> 3) * 8 + 4, (c[2] >> 3) * 8 + 4] : c;
    }
    ton(mat, t) {
      const r = this.st.rampes[mat], n = r.length - 1, f = Math.max(0, Math.min(1, t)) * n;
      if (this.st.mode === "pixel") return this.arrondir(rvb(r[Math.round(f)]));
      const i = Math.min(n - 1, Math.floor(f)), k = f - i, a = rvb(r[i]), b = rvb(r[i + 1]);
      return [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k];
    }
    proche(r, g, b, plus) {
      const j = this.jeu(plus), cle = r << 16 | g << 8 | b, vu = j.cache.get(cle);
      if (vu !== void 0) return j.couleurs[vu];
      let mi = 0, md = 1e9;
      for (let i = 0; i < j.couleurs.length; i++) {
        const c = j.couleurs[i], d = (c[0] - r) ** 2 * 0.9 + (c[1] - g) ** 2 * 1.2 + (c[2] - b) ** 2 * 0.8;
        if (d < md) {
          md = d;
          mi = i;
        }
      }
      j.cache.set(cle, mi);
      return j.couleurs[mi];
    }
  };
  var Toile = class {
    constructor(st, pal, l, h) {
      this.st = st;
      this.pal = pal;
      this.l = l;
      this.h = h;
      __publicField(this, "cv");
      __publicField(this, "c");
      __publicField(this, "k");
      this.matieres = /* @__PURE__ */ new Set();
      this.k = st.tuile * st.sur;
      this.cv = document.createElement("canvas");
      this.cv.width = Math.round(l * this.k);
      this.cv.height = Math.round(h * this.k);
      this.c = this.cv.getContext("2d", { willReadFrequently: true });
      this.c.setTransform(this.k, 0, 0, this.k, 0, 0);
      this.c.lineCap = "round";
      this.c.lineJoin = "round";
    }
    get pixel() {
      return this.st.mode === "pixel";
    }
    get detail() {
      return this.st.detail;
    }
    css(mat, t) {
      if (mat in RAMPES_A_PART) this.matieres.add(mat);
      const c = this.pal.ton(mat, t);
      return `rgb(${c[0] | 0},${c[1] | 0},${c[2] | 0})`;
    }
    alpha(a) {
      this.c.globalAlpha = a;
      return this;
    }
    r(x, y, w, h, m, t) {
      this.c.fillStyle = this.css(m, t);
      this.c.fillRect(x, y, w, h);
      return this;
    }
    rr(x, y, w, h, ray, m, t) {
      const c = this.c, q = Math.min(ray, w / 2, h / 2);
      c.fillStyle = this.css(m, t);
      c.beginPath();
      c.moveTo(x + q, y);
      c.arcTo(x + w, y, x + w, y + h, q);
      c.arcTo(x + w, y + h, x, y + h, q);
      c.arcTo(x, y + h, x, y, q);
      c.arcTo(x, y, x + w, y, q);
      c.closePath();
      c.fill();
      return this;
    }
    e(cx, cy, rx, ry, m, t) {
      this.c.fillStyle = this.css(m, t);
      this.c.beginPath();
      this.c.ellipse(cx, cy, rx, ry, 0, 0, Math.PI * 2);
      this.c.fill();
      return this;
    }
    p(pts, m, t) {
      const c = this.c;
      c.fillStyle = this.css(m, t);
      c.beginPath();
      c.moveTo(pts[0][0], pts[0][1]);
      for (let i = 1; i < pts.length; i++) c.lineTo(pts[i][0], pts[i][1]);
      c.closePath();
      c.fill();
      return this;
    }
    // Un trait ne descend jamais sous un pixel d'épaisseur : sinon il disparaît à la réduction.
    tr(x1, y1, x2, y2, ep, m, t) {
      const c = this.c;
      c.strokeStyle = this.css(m, t);
      c.lineWidth = Math.max(ep, (this.pixel ? 1.25 : 0.9) / this.st.tuile);
      c.beginPath();
      c.moveTo(x1, y1);
      c.lineTo(x2, y2);
      c.stroke();
      return this;
    }
    anneau(cx, cy, rx, ry, ep, m, t) {
      const c = this.c;
      c.strokeStyle = this.css(m, t);
      c.lineWidth = Math.max(ep, 1.25 / this.st.tuile);
      c.beginPath();
      c.ellipse(cx, cy, rx, ry, 0, 0, Math.PI * 2);
      c.stroke();
      return this;
    }
    miroir(f) {
      this.c.save();
      this.c.translate(this.l, 0);
      this.c.scale(-1, 1);
      f();
      this.c.restore();
    }
    finir(o = {}) {
      const W = Math.round(this.l * this.st.tuile), H = Math.round(this.h * this.st.tuile);
      const out = document.createElement("canvas");
      out.width = W;
      out.height = H;
      const oc = out.getContext("2d", { willReadFrequently: true });
      if (this.pixel) {
        const s = this.st.sur, src = this.c.getImageData(0, 0, W * s, H * s).data, img2 = oc.createImageData(W, H), d = img2.data, plus = [...this.matieres].sort();
        const m = s >> 1;
        for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
          const i = ((y * s + m) * W * s + x * s + m) * 4, j = (y * W + x) * 4, a = src[i + 3];
          if (a < 40) continue;
          if (a > 215) {
            const c = this.pal.proche(src[i], src[i + 1], src[i + 2], plus);
            d[j] = c[0];
            d[j + 1] = c[1];
            d[j + 2] = c[2];
            d[j + 3] = 255;
          } else {
            d[j] = src[i];
            d[j + 1] = src[i + 1];
            d[j + 2] = src[i + 2];
            d[j + 3] = a < 100 ? 54 : 108;
          }
        }
        if (o.contour && this.st.contour) contourer(d, W, H);
        oc.putImageData(img2, 0, 0);
        return out;
      }
      oc.imageSmoothingEnabled = true;
      oc.imageSmoothingQuality = "high";
      oc.drawImage(this.cv, 0, 0, W, H);
      const img = oc.getImageData(0, 0, W, H);
      adoucir(img.data, W, H, o.doux ?? 0.55);
      if (o.volume) volume(img.data, W, H, Math.max(2, Math.round(this.st.tuile / 9)));
      grain(img.data, W, H, o.grain ?? 5);
      oc.putImageData(img, 0, 0);
      return out;
    }
  };
  function contourer(d, W, H) {
    const src = d.slice();
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      const j = (y * W + x) * 4;
      if (src[j + 3] === 255) continue;
      let r = 0, g = 0, b = 0, n = 0;
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
        const xx = x + dx, yy = y + dy;
        if (xx < 0 || yy < 0 || xx >= W || yy >= H) continue;
        const k = (yy * W + xx) * 4;
        if (src[k + 3] === 255) {
          r += src[k];
          g += src[k + 1];
          b += src[k + 2];
          n++;
        }
      }
      if (!n) continue;
      d[j] = r / n * 0.28 + 8;
      d[j + 1] = g / n * 0.28 + 8;
      d[j + 2] = b / n * 0.34 + 16;
      d[j + 3] = 255;
    }
  }
  function adoucir(d, W, H, force) {
    if (force <= 0) return;
    const src = d.slice();
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      const j = (y * W + x) * 4;
      if (!src[j + 3]) continue;
      let r = 0, g = 0, b = 0, n = 0;
      for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) {
        const xx = x + dx, yy = y + dy;
        if (xx < 0 || yy < 0 || xx >= W || yy >= H) continue;
        const k = (yy * W + xx) * 4, a = src[k + 3];
        if (!a) continue;
        r += src[k] * a;
        g += src[k + 1] * a;
        b += src[k + 2] * a;
        n += a;
      }
      d[j] += (r / n - src[j]) * force;
      d[j + 1] += (g / n - src[j + 1]) * force;
      d[j + 2] += (b / n - src[j + 2]) * force;
    }
  }
  function volume(d, W, H, r) {
    const a = new Float32Array(W * H), t = new Float32Array(W * H);
    for (let i = 0; i < W * H; i++) a[i] = d[i * 4 + 3] / 255;
    for (let passe = 0; passe < 2; passe++) {
      for (let y = 0; y < H; y++) {
        let s = 0;
        for (let x = -r; x < W; x++) {
          if (x + r < W) s += a[y * W + x + r];
          if (x - r - 1 >= 0) s -= a[y * W + x - r - 1];
          if (x >= 0) t[y * W + x] = s / (2 * r + 1);
        }
      }
      for (let x = 0; x < W; x++) {
        let s = 0;
        for (let y = -r; y < H; y++) {
          if (y + r < H) s += t[(y + r) * W + x];
          if (y - r - 1 >= 0) s -= t[(y - r - 1) * W + x];
          if (y >= 0) a[y * W + x] = s / (2 * r + 1);
        }
      }
    }
    const lire = (x, y) => x < 0 || y < 0 || x >= W || y >= H ? 0 : a[y * W + x];
    const o = Math.max(1, Math.round(r * 0.8));
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      const j = (y * W + x) * 4;
      if (!d[j + 3]) continue;
      const v = lire(x + o, y + o) - lire(x - o, y - o);
      const k = v > 0 ? v * 62 : v * 78;
      d[j] += k * 1.05;
      d[j + 1] += k;
      d[j + 2] += k * (v > 0 ? 0.8 : 1.15);
    }
  }
  function grain(d, W, H, amp) {
    let s = 12345;
    for (let i = 0; i < W * H; i++) {
      s = Math.imul(s, 1664525) + 1013904223 >>> 0;
      if (!d[i * 4 + 3]) continue;
      const n = ((s >>> 8) / 16777216 - 0.5) * amp;
      d[i * 4] += n;
      d[i * 4 + 1] += n;
      d[i * 4 + 2] += n;
    }
  }
  function bruitPeriodique(u, v, n, sel) {
    const x = u * n, y = v * n, xi = Math.floor(x), yi = Math.floor(y), fx = x - xi, fy = y - yi;
    const h = (i, j) => {
      let q = Math.imul((i % n + n) % n, 374761393) + Math.imul((j % n + n) % n, 668265263) + Math.imul(sel, 362437) >>> 0;
      q = Math.imul(q ^ q >>> 13, 1274126177) >>> 0;
      return ((q ^ q >>> 16) >>> 0) / 4294967296;
    };
    const sx = fx * fx * (3 - 2 * fx), sy = fy * fy * (3 - 2 * fy);
    const a = h(xi, yi), b = h(xi + 1, yi), c = h(xi, yi + 1), e = h(xi + 1, yi + 1);
    return a + (b - a) * sx + (c - a) * sy + (a - b - c + e) * sx * sy;
  }

