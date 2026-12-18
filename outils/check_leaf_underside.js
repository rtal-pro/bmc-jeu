// Contrôle du revers argenté des feuilles (lot 4, tâche 18), sur la fonction du shader des dessins prise telle quelle
// dans src/rendu/shaders.js (FS_LOT, reversArgente) et rendue seule. Usage :
// node outils/run_page.cjs outils/check_leaf_underside.js
// 1. Sans revers découvert (part 0 : tout ce qui ne déclare pas `revers`, la côte entière), la couleur ne change pas.
// 2. Un vert de feuillage découvert en plein (part 1) part vers l'argent : moins saturé de moitié au moins, plus clair.
// 3. Ce qui n'est pas du feuillage ne change pas : le brun d'un tronc, le rouge d'une fleur, la craie.
// 4. Les saules du marais déclarent leur revers ; aucun motif de la Côte d'Opale ne le déclare.
async (page, site) => {
  const steps = [];
  const check = (label, ok, detail = "") => steps.push(`${ok ? "ok    " : "ÉCHEC "} ${label}${detail ? ` : ${detail}` : ""}`);
  const source = site.fs.readFileSync(site.path.join(site.root, "src/rendu/shaders.js"), "utf8");
  const block = source.match(/var FS_LOT = `([\s\S]*?)`;/)[1].replace(/\\x([0-9A-F]{2})/g, (_, hex) => String.fromCharCode(parseInt(hex, 16)));
  const start = block.indexOf("vec3 reversArgente(");
  let glsl = null;
  if (start >= 0) {
    let depth = 0;
    for (let index = block.indexOf("{", start); index < block.length && glsl === null; index++) {
      if (block[index] === "{") depth++;
      if (block[index] === "}" && --depth === 0) glsl = block.slice(start, index + 1);
    }
  }
  check("FS_LOT porte la fonction reversArgente", glsl !== null);
  if (glsl === null) return { ok: false, steps };

  const samples = {
    "vert du saule": [0.32, 0.52, 0.22], "vert sombre de l'aulne": [0.16, 0.3, 0.14], "brun du tronc": [0.42, 0.3, 0.2],
    "rouge d'une fleur": [0.8, 0.2, 0.3], "craie": [0.86, 0.84, 0.78],
  };
  await page.goto("about:blank");
  const shaded = await page.evaluate(({ glsl, samples }) => {
    const canvas = Object.assign(document.createElement("canvas"), { width: 1, height: 1 });
    const gl = canvas.getContext("webgl2");
    const compile = (type, text) => {
      const shader = gl.createShader(type);
      gl.shaderSource(shader, text);
      gl.compileShader(shader);
      if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(shader));
      return shader;
    };
    const linked = gl.createProgram();
    gl.attachShader(linked, compile(gl.VERTEX_SHADER, "#version 300 es\nin vec2 aPos; void main() { gl_Position = vec4(aPos, 0.0, 1.0); }"));
    gl.attachShader(linked, compile(gl.FRAGMENT_SHADER, `#version 300 es
precision highp float;
uniform vec3 uCouleur; uniform float uPart; out vec4 o;
${glsl}
void main() { o = vec4(reversArgente(uCouleur, uPart), 1.0); }`));
    gl.linkProgram(linked);
    gl.useProgram(linked);
    const quad = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, quad);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0);
    gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    const pixel = new Uint8Array(4), out = {};
    for (const [name, colour] of Object.entries(samples)) {
      out[name] = {};
      for (const part of [0, 1]) {
        gl.uniform3fv(gl.getUniformLocation(linked, "uCouleur"), colour);
        gl.uniform1f(gl.getUniformLocation(linked, "uPart"), part);
        gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
        gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, pixel);
        out[name][part] = [pixel[0] / 255, pixel[1] / 255, pixel[2] / 255];
      }
    }
    return out;
  }, { glsl, samples });

  const gap = (measured, expected) => Math.max(...measured.map((value, index) => Math.abs(value - expected[index])));
  const spread = (colour) => Math.max(...colour) - Math.min(...colour);
  const light = (colour) => colour[0] * 0.3 + colour[1] * 0.59 + colour[2] * 0.11;
  const still = Object.entries(samples).map(([name, colour]) => [name, gap(shaded[name][0], colour)]);
  check("sans revers découvert, aucune couleur ne change", still.every(([, value]) => value <= 2 / 255), JSON.stringify(still));
  for (const name of ["vert du saule", "vert sombre de l'aulne"]) {
    const before = samples[name], after = shaded[name][1];
    check(`${name} découvert : vers l'argent (saturation divisée par 2, plus clair)`,
      spread(after) <= spread(before) * 0.5 && light(after) >= light(before) + 0.06,
      `${before.map((value) => value.toFixed(2))} → ${after.map((value) => value.toFixed(2))}`);
  }
  for (const name of ["brun du tronc", "rouge d'une fleur", "craie"]) {
    check(`${name} : pas du feuillage, inchangé`, gap(shaded[name][1], samples[name]) <= 0.03,
      `${samples[name]} → ${shaded[name][1].map((value) => value.toFixed(2))}`);
  }

  const tilesets = ["marsh", "opal_coast"].map((name) => site.fs.readFileSync(site.path.join(site.root, `src/tilesets/${name}.js`), "utf8"));
  const declaring = (text) => [...text.matchAll(/motif\("([a-z_]+)", \{[^\n]*revers: [0-9.]+/g)].map((found) => found[1]);
  const marsh = declaring(tilesets[0]), coast = declaring(tilesets[1]);
  check("les saules du marais déclarent leur revers ; la côte, aucun motif",
    ["marsh_pollard_willow", "marsh_grey_willow"].every((name) => marsh.includes(name)) && coast.length === 0,
    JSON.stringify({ marsh, coast }));
  return { ok: steps.every((line) => line.startsWith("ok")), steps };
}
