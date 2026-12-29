  // src/rendu/gl.ts
  function programme(gl, vs, fs, attributs) {
    const faire = (type, src) => {
      const s = gl.createShader(type);
      gl.shaderSource(s, src);
      gl.compileShader(s);
      if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error("shader : " + gl.getShaderInfoLog(s) + "\n" + src.split("\n").map((l, i) => `${i + 1}: ${l}`).join("\n"));
      return s;
    };
    const p = gl.createProgram();
    gl.attachShader(p, faire(gl.VERTEX_SHADER, vs));
    gl.attachShader(p, faire(gl.FRAGMENT_SHADER, fs));
    attributs.forEach((a, i) => gl.bindAttribLocation(p, i, a));
    gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error("programme : " + gl.getProgramInfoLog(p));
    const u = {};
    const n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS);
    for (let i = 0; i < n; i++) {
      const info = gl.getActiveUniform(p, i), nom = info.name.replace(/\[0\]$/, "");
      u[nom] = gl.getUniformLocation(p, nom);
    }
    return { p, u };
  }
  function texture(gl, source, w, h, lisse, repete = false, donnees = null) {
    const t = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, t);
    gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, source ? 1 : 0);
    if (source) gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, source);
    else gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, w, h, 0, gl.RGBA, gl.UNSIGNED_BYTE, donnees);
    const f = lisse ? gl.LINEAR : gl.NEAREST, r = repete ? gl.REPEAT : gl.CLAMP_TO_EDGE;
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, f);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, f);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, r);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, r);
    return t;
  }
  // Une image de calcul. withRelief : une deuxième image attachée (le relief de chaque point, D11), que les
  // dessins écrivent en même temps que la couleur ; elle reste toujours au point près (jamais lissée).
  function cible(gl, w, h, lisse, ancienne, withRelief = false) {
    if (ancienne && ancienne.w === w && ancienne.h === h && ancienne.lisse === lisse && !!ancienne.reliefTex === withRelief) return ancienne;
    if (ancienne) {
      gl.deleteFramebuffer(ancienne.fbo);
      gl.deleteTexture(ancienne.tex);
      if (ancienne.reliefTex) gl.deleteTexture(ancienne.reliefTex);
    }
    const tex = texture(gl, null, w, h, lisse), fbo = gl.createFramebuffer();
    gl.bindFramebuffer(gl.FRAMEBUFFER, fbo);
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, tex, 0);
    let reliefTex = null;
    if (withRelief) {
      reliefTex = texture(gl, null, w, h, false);
      gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT1, gl.TEXTURE_2D, reliefTex, 0);
      gl.drawBuffers([gl.COLOR_ATTACHMENT0, gl.COLOR_ATTACHMENT1]);
    }
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    return { fbo, tex, reliefTex, w, h, lisse };
  }
  var PAR_SOMMET = 12;
  var ATTRIBUTS = ["aPos", "aUV", "aCoul", "aPied", "aVent"];
  var Lot = class {
    constructor(gl, capacite = 256, statique = false) {
      this.gl = gl;
      this.statique = statique;
      __publicField(this, "d");
      __publicField(this, "n", 0);
      // nombre de sommets
      __publicField(this, "tampon");
      __publicField(this, "vao");
      __publicField(this, "envoye", -1);
      this.d = new Float32Array(capacite * 6 * PAR_SOMMET);
      this.tampon = gl.createBuffer();
      this.vao = gl.createVertexArray();
      gl.bindVertexArray(this.vao);
      gl.bindBuffer(gl.ARRAY_BUFFER, this.tampon);
      const o = [0, 2, 4, 8, 9], t = [2, 2, 4, 1, 3];   // aVent : poids, phase, revers (lot 4)
      for (let i = 0; i < 5; i++) {
        gl.enableVertexAttribArray(i);
        gl.vertexAttribPointer(i, t[i], gl.FLOAT, false, PAR_SOMMET * 4, o[i] * 4);
      }
      gl.bindVertexArray(null);
    }
    vider() {
      this.n = 0;
      this.envoye = -1;
    }
    sommet(x, y, u, v, c, pied2, vp, vf, revers = 0) {
      if ((this.n + 1) * PAR_SOMMET > this.d.length) {
        const g = new Float32Array(this.d.length * 2);
        g.set(this.d);
        this.d = g;
      }
      const d = this.d, i = this.n++ * PAR_SOMMET;
      d[i] = x;
      d[i + 1] = y;
      d[i + 2] = u;
      d[i + 3] = v;
      d[i + 4] = c[0];
      d[i + 5] = c[1];
      d[i + 6] = c[2];
      d[i + 7] = c[3];
      d[i + 8] = pied2;
      d[i + 9] = vp;
      d[i + 10] = vf;
      d[i + 11] = revers;
    }
    // Rectangle droit. pied = NaN : chaque sommet est son propre pied (objet à plat, ni ombre portée ni reflet).
    // bas : le vent et sa phase au bas de l'image, si elle pend au lieu de se dresser (D58).
    quad(x, y, w, h, r, c, pied2 = NaN, ventPoids = 0, ventPhase = 0, miroir = false, revers = 0, bas = null) {
      const u0 = miroir ? r.x + r.w : r.x, u1 = miroir ? r.x : r.x + r.w, v0 = r.y, v1 = r.y + r.h;
      const pH = Number.isNaN(pied2) ? y : pied2, pB = Number.isNaN(pied2) ? y + h : pied2;
      const [basPoids, basPhase] = bas ?? [ventPoids, ventPhase];
      this.sommet(x, y, u0, v0, c, pH, ventPoids, ventPhase, revers);
      this.sommet(x + w, y, u1, v0, c, pH, ventPoids, ventPhase, revers);
      this.sommet(x, y + h, u0, v1, c, pB, basPoids, basPhase, revers);
      this.sommet(x + w, y, u1, v0, c, pH, ventPoids, ventPhase, revers);
      this.sommet(x + w, y + h, u1, v1, c, pB, basPoids, basPhase, revers);
      this.sommet(x, y + h, u0, v1, c, pB, basPoids, basPhase, revers);
    }
    // Quadrilatère quelconque, à plat, d'une seule couleur (r désigne un pixel plein de la planche).
    libre(p, r, c) {
      const u = r.x + r.w / 2, v = r.y + r.h / 2;
      for (const i of [0, 1, 3, 1, 2, 3]) this.sommet(p[i * 2], p[i * 2 + 1], u, v, c, p[i * 2 + 1], 0, 0);
    }
    dessiner() {
      const gl = this.gl;
      if (!this.n) return;
      gl.bindVertexArray(this.vao);
      if (this.envoye !== this.n) {
        gl.bindBuffer(gl.ARRAY_BUFFER, this.tampon);
        gl.bufferData(gl.ARRAY_BUFFER, this.d.subarray(0, this.n * PAR_SOMMET), this.statique ? gl.STATIC_DRAW : gl.DYNAMIC_DRAW);
        this.envoye = this.n;
      }
      gl.drawArrays(gl.TRIANGLES, 0, this.n);
      gl.bindVertexArray(null);
    }
  };
  function pleinEcran(gl) {
    const vao = gl.createVertexArray(), b = gl.createBuffer();
    gl.bindVertexArray(vao);
    gl.bindBuffer(gl.ARRAY_BUFFER, b);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0);
    gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    gl.bindVertexArray(null);
    return () => {
      gl.bindVertexArray(vao);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
      gl.bindVertexArray(null);
    };
  }
  var hexVersRvb = (h) => [parseInt(h.slice(1, 3), 16) / 255, parseInt(h.slice(3, 5), 16) / 255, parseInt(h.slice(5, 7), 16) / 255];

