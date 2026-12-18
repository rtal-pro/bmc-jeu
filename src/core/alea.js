  // src/core/alea.ts
  var creerAlea = (graine2) => ({ s: graine2 >>> 0 });
  function suivant(a) {
    a.s = a.s + 1831565813 >>> 0;
    let t = a.s;
    t = Math.imul(t ^ t >>> 15, t | 1);
    t ^= t + Math.imul(t ^ t >>> 7, t | 61);
    return ((t ^ t >>> 14) >>> 0) / 4294967296;
  }
  var entier = (a, min, max) => min + Math.floor(suivant(a) * (max - min + 1));
  function hacher(x, y, sel = 0) {
    let h = Math.imul(x, 374761393) + Math.imul(y, 668265263) + Math.imul(sel, 2147483647) >>> 0;
    h = Math.imul(h ^ h >>> 13, 1274126177) >>> 0;
    return ((h ^ h >>> 16) >>> 0) / 4294967296;
  }

