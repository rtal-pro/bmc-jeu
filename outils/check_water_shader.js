// Contrôle des fonctions de l'eau du shader (D21), prises telles quelles dans src/rendu/shaders.js (FS_EAU) et rendues
// seules, point par point, sur une étendue d'eau. Usage : node outils/run_page.cjs outils/check_water_shader.js
// 1. Une eau qui ne déclare rien qui flotte (flotte = 0 : la mer de la Côte d'Opale) n'a rien qui flotte, pas un point.
// 2. Sur une eau qui dort, ce qui flotte ne saute pas : d'une image à la suivante (un dixième de seconde), à tout moment
//    de la période de 30 s, la couverture change de moins d'un dixième.
// 3. Les lentilles ne sautent pas : sur une eau qui dort, elles ne changent jamais ; sur une eau qui coule d'un point
//    par image, l'image suivante est la précédente décalée d'un point, à moins d'un dixième près, et aucune image ne
//    change trois fois plus que l'image ordinaire (pas de saut de toute la nappe ensemble).
async (page, site) => {
  const source = site.fs.readFileSync(site.path.join(site.root, "src/rendu/shaders.js"), "utf8");
  const shaderBlock = source.match(/var FS_EAU = `([\s\S]*?)`;/)[1].replace(/\\x([0-9A-F]{2})/g, (_, hex) => String.fromCharCode(parseInt(hex, 16)));
  // Une fonction GLSL du bloc, de sa signature à son accolade fermante.
  const glslFunction = (signature) => {
    const start = shaderBlock.indexOf(signature);
    if (start < 0) return null;
    let depth = 0;
    for (let index = shaderBlock.indexOf("{", start); index < shaderBlock.length; index++) {
      if (shaderBlock[index] === "{") depth++;
      if (shaderBlock[index] === "}" && --depth === 0) return shaderBlock.slice(start, index + 1);
    }
    return null;
  };
  const functions = ["float hachage(", "vec4 flotteEn(", "vec4 debrisEn(", "vec2 lentilleEn("].map(glslFunction);
  if (functions.includes(null)) return { ok: false, steps: [`ÉCHEC fonctions absentes de FS_EAU : ${functions.map((text) => text ? "ok" : "absente")}`] };
  await page.goto("about:blank");
  const result = await page.evaluate((glsl) => {
    const width = 20 * 32, height = 12 * 32;
    const canvas = Object.assign(document.createElement("canvas"), { width, height });
    const gl = canvas.getContext("webgl2");
    const compile = (type, text) => {
      const shader = gl.createShader(type);
      gl.shaderSource(shader, text);
      gl.compileShader(shader);
      if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(shader));
      return shader;
    };
    const program = (body) => {
      const linked = gl.createProgram();
      gl.attachShader(linked, compile(gl.VERTEX_SHADER, "#version 300 es\nin vec2 aPos; out vec2 vUV; void main() { vUV = aPos * 0.5 + 0.5; gl_Position = vec4(aPos, 0.0, 1.0); }"));
      gl.attachShader(linked, compile(gl.FRAGMENT_SHADER, `#version 300 es
precision highp float; precision highp int;
in vec2 vUV; uniform float uT, uFlotte, uFlux; out vec4 o;
${glsl.join("\n")}
void main() { vec2 m = vec2(10.0, 40.0) + vUV * vec2(20.0, 12.0); ${body} }`));
      gl.linkProgram(linked);
      return linked;
    };
    const quad = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, quad);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
    gl.viewport(0, 0, width, height);
    // La couverture de chaque point (0 à 255), rendue au temps t.
    const render = (linked, time, density, flow = 0) => {
      gl.useProgram(linked);
      const position = gl.getAttribLocation(linked, "aPos");
      gl.enableVertexAttribArray(position);
      gl.vertexAttribPointer(position, 2, gl.FLOAT, false, 0, 0);
      gl.uniform1f(gl.getUniformLocation(linked, "uT"), time);
      gl.uniform1f(gl.getUniformLocation(linked, "uFlotte"), density);
      gl.uniform1f(gl.getUniformLocation(linked, "uFlux"), flow);
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
      const pixels = new Uint8Array(width * height * 4);
      gl.readPixels(0, 0, width, height, gl.RGBA, gl.UNSIGNED_BYTE, pixels);
      return Uint8Array.from({ length: width * height }, (_, index) => pixels[index * 4]);
    };
    const sum = (values) => values.reduce((total, value) => total + value, 0);
    // 1. Rien ne flotte sur une eau à flotte = 0, à quatre instants.
    const debris = program("vec4 d = debrisEn(m, vec2(0.0), vec2(0.92, 0.38), uT, 0.0, uFlotte); o = vec4(d.a, 0.0, 0.0, 1.0);");
    const pointsAtZero = [0, 60, 300, 900].map((time) => render(debris, time, 0).filter((value) => value > 0).length);
    // 2. Sur l'eau qui dort (courant nul), à pleine densité : le plus grand changement d'une image à la suivante.
    let worstChange = 0, worstTime = 0, meanCover = 0;
    let previous = render(debris, 0, 1);
    for (let frame = 1; frame <= 300; frame++) {
      const current = render(debris, frame * 0.1, 1);
      const cover = sum(current);
      let change = 0;
      for (let index = 0; index < current.length; index++) change += Math.abs(current[index] - previous[index]);
      const ratio = change / Math.max(cover, 1);
      if (ratio > worstChange) { worstChange = ratio; worstTime = frame * 0.1; }
      meanCover += cover / 255 / 300;
      previous = current;
    }
    // 3. Les lentilles, nappe pleine, sur la période de 2,5 s du courant : l'eau qui dort, puis l'eau qui coule vers
    // l'est d'un point (1/32 de case) par dixième de seconde.
    const duckweed = program(`float P = 2.5; vec2 flux = vec2(uFlux, 0.0);
      float ph0 = fract(uT / P), ph1 = fract(uT / P + 0.5), w0 = 1.0 - abs(2.0 * ph0 - 1.0);
      vec2 decale = vec2(0.37, 0.61) * min(1.0, length(flux) * 4.0), q0 = m - flux * ph0 * P, q1 = m - flux * ph1 * P + decale;
      o = vec4(lentilleEn(m, q0, q1, w0, 1.0).x, 0.0, 0.0, 1.0);`);
    const lentilChanges = (flow, shift) => {
      const ratios = [];
      let before = render(duckweed, 0, 1, flow);
      for (let frame = 1; frame <= 50; frame++) {
        const after = render(duckweed, frame * 0.1, 1, flow);
        let change = 0, cover = 0;
        for (let row = 0; row < height; row++) for (let column = shift; column < width; column++) {
          change += Math.abs(after[row * width + column] - before[row * width + column - shift]);
          cover += after[row * width + column];
        }
        ratios.push(change / Math.max(cover, 1));
        before = after;
      }
      const sorted = [...ratios].sort((first, second) => first - second);
      return { worst: sorted.at(-1), median: sorted[Math.floor(sorted.length / 2)] };
    };
    const stillLentils = lentilChanges(0, 0), flowingLentils = lentilChanges(1 / 3.2, 1);
    return { pointsAtZero, worstChange, worstTime, meanCover: Math.round(meanCover), stillLentils, flowingLentils, renderer: gl.getParameter(gl.RENDERER) };
  }, functions);
  const steps = [
    `${result.pointsAtZero.every((count) => count === 0) ? "ok " : "ÉCHEC"} flotte = 0 : rien ne flotte (points couverts à 0, 60, 300, 900 s : ${result.pointsAtZero})`,
    `${result.worstChange < 0.1 && result.meanCover > 50 ? "ok " : "ÉCHEC"} eau qui dort : ce qui flotte ne saute pas (pire changement d'une image à l'autre ${result.worstChange.toFixed(3)} de la couverture, à ${result.worstTime.toFixed(1)} s ; couverture moyenne ${result.meanCover} points)`,
    `${result.stillLentils.worst === 0 ? "ok " : "ÉCHEC"} lentilles sur l'eau qui dort : elles ne changent pas (pire ${result.stillLentils.worst.toFixed(3)})`,
    `${result.flowingLentils.worst < 0.1 && result.flowingLentils.worst <= 3 * Math.max(result.flowingLentils.median, 0.01) ? "ok " : "ÉCHEC"} lentilles sur l'eau qui coule : elles suivent le courant sans sauter (pire ${result.flowingLentils.worst.toFixed(3)}, médiane ${result.flowingLentils.median.toFixed(3)})`,
  ];
  return { ok: steps.every((line) => line.startsWith("ok")), steps, renderer: result.renderer };
}
