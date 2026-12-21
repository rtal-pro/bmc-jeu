  // src/rendu/shaders.ts
  var VS_LOT = `#version 300 es
in vec2 aPos; in vec2 aUV; in vec4 aCoul; in float aPied; in vec3 aVent;   // vent : poids, phase, revers
uniform vec2 uCam;      // coin haut gauche de la vue, en cases
uniform vec2 uVue;      // taille de la vue, en cases
uniform float uPx;      // pixels par case dans l'image calcul\xE9e
uniform float uNet;     // 1 : positions accroch\xE9es au pixel
uniform float uTemps;
uniform int uMode;      // 0 couleur, 1 reflet, 2 ombre port\xE9e
uniform vec2 uOmbre;    // d\xE9placement de l'ombre par case de hauteur
uniform vec2 uPlanche;
uniform float uVent;
out vec2 vUV; out vec4 vCoul; out vec2 vMonde; out float vRevers; out float vPied;
void main() {
  vec2 p = aPos;
  float haut = aPied - p.y;
  vRevers = 0.0;
  if (aVent.x > 0.0) {
    float rafale = sin(uTemps * 0.6 + p.x * 0.35 + aPied * 0.21) * 0.5 + 0.5;
    p.x += aVent.x * haut * uVent * (sin(uTemps * 2.1 + aVent.y) * 0.028 + rafale * rafale * 0.06 * sin(uTemps * 1.3 + aVent.y * 0.7 + 1.0));
    // Le revers argent\xE9 (lot 4) : la rafale qui passe retourne le feuillage et d\xE9couvre son envers.
    vRevers = aVent.z * smoothstep(0.45, 0.95, rafale) * min(uVent, 1.0);
  }
  if (uMode == 1) p.y = aPied + haut * 0.92;
  if (uMode == 2) { p.x += haut * uOmbre.x; p.y = aPied + haut * uOmbre.y; }
  vMonde = p;
  vec2 px = (p - uCam) * uPx;
  if (uNet > 0.5) px = floor(px + 0.5);
  vec2 c = px / (uVue * uPx) * 2.0 - 1.0;
  gl_Position = vec4(c.x, -c.y, 0.0, 1.0);
  vUV = aUV / uPlanche; vCoul = aCoul; vPied = aPied;
}`;
  var FS_LOT = `#version 300 es
precision highp float; precision highp int;
in vec2 vUV; in vec4 vCoul; in vec2 vMonde; in float vRevers; in float vPied;
uniform sampler2D uTex; uniform sampler2D uBruit; uniform sampler2D uReliefAtlas;
uniform int uMode; uniform float uVariation;
// La percée (D26) : le centre du corps du héros (x, y, en cases), son pied (z), allumée si w vaut 1. Ce qui se tient
// devant lui s'efface dans une ellipse autour de son corps, jusqu'au quart de son opacité au centre.
uniform vec4 uPercee;
float percee() {
  if (uPercee.w < 0.5 || vPied < uPercee.z + 0.25) return 1.0;
  float ecart = length((vMonde - uPercee.xy) / vec2(0.95, 1.2));
  return mix(0.24, 1.0, smoothstep(0.62, 1.0, ecart));
}
layout(location = 0) out vec4 o;
// Le revers argent\xE9 des feuilles (lot 4 ; motif \xABrevers\xBB) : la couleur c (non pr\xE9multipli\xE9e) quand le vent
// retourne la part \xABpart\xBB du feuillage. Seul le vert du feuillage (vert plus fort que le rouge et le bleu) part vers
// le gris d'argent, plus clair ; le tronc, les fleurs, la craie ne changent pas.
vec3 reversArgente(vec3 couleur, float part) {
  float verdeur = smoothstep(0.02, 0.08, couleur.g - max(couleur.r, couleur.b));
  float clarte = dot(couleur, vec3(0.3, 0.59, 0.11));
  vec3 argent = vec3(clarte * 0.9 + 0.2) * vec3(0.95, 1.0, 1.04);
  return mix(couleur, argent, part * verdeur * 0.85);
}
// Le relief du point (D11) : normale x, y et hauteur, lus sur la planche de relief. Un point couvert à moitié ou
// plus remplace le relief d'en dessous ; R = G = 0 veut dire « sans relief » (lumière plate).
// Le code lumière (lot 10, D37 ; art/pieces/marsh_house_lights.py) : R = G = 0 et la force dans B, sur un point qui
// a un relief. Il s'écrit même là où l'image n'a pas de couleur (le mur et le sol autour d'une fenêtre allumée), sa
// force réduite par l'opacité du dessin (la lampe qui s'allume, la flamme qui vacille).
layout(location = 1) out vec4 oRelief;
void main() {
  vec4 t = texture(uTex, vUV) * percee();
  vec4 relief = texture(uReliefAtlas, vUV);
  bool lightCode = relief.a > 0.5 && relief.r + relief.g < 0.004;
  oRelief = lightCode ? vec4(0.0, 0.0, relief.b * vCoul.a, 1.0) * step(0.004, vCoul.a)
                      : vec4(relief.rgb * step(0.5, relief.a), 1.0) * step(0.5, t.a * vCoul.a);
  if (uMode == 2) { o = vec4(t.a * vCoul.a); return; }
  if (vRevers > 0.0 && t.a > 0.0) {
    // Les feuilles se retournent par paquets : la rafale montante en retourne de plus en plus (bruit fixe du monde),
    // la moiti\xE9 du feuillage au plus fort ; le reste garde son vert.
    float part = smoothstep(0.0, 0.1, vRevers * 0.55 - texture(uBruit, vMonde * 1.7).r);
    t.rgb = reversArgente(t.rgb / t.a, part) * t.a;
  }
  vec4 c = vec4(t.rgb * vCoul.rgb, t.a) * vCoul.a;
  if (uVariation > 0.0) {
    float n = texture(uBruit, vMonde * 0.047).r + texture(uBruit, vMonde * 0.0131).g - 1.0;
    c.rgb *= 1.0 + n * uVariation * 2.2;
  }
  o = c;
}`;
  var VS_ECRAN = `#version 300 es
in vec2 aPos; out vec2 vUV;
void main() { vUV = aPos * 0.5 + 0.5; gl_Position = vec4(aPos, 0.0, 1.0); }`;
  // Vitesse du courant la plus forte que la texture de flux sait porter, en cases par seconde (rendu/pose.js l'encode).
  var VITESSE_MAX = 1.5;
  var FS_EAU = `#version 300 es
precision highp float; precision highp int;
in vec2 vUV;
uniform vec2 uCam, uVue; uniform float uPx, uNet, uTemps, uPaliers, uJour, uRasant;
uniform sampler2D uChamp, uBruit, uReflet, uStyleA, uStyleB, uStyleC, uFlux;
uniform float uNuages, uBrume;           // la part de nuages du ciel ; la brume du matin (0 à 1)
uniform vec4 uChampRect;                 // zone couverte par le champ d'eau, en cases
uniform vec3 uEcume, uCiel, uSoleil;
layout(location = 0) out vec4 o;
// Le code lumière froid (lot 10, D37) : l'éclat de la lune et des étoiles, que la passe d'éclairage ne doit pas
// éteindre avec la nuit (FS_LUMIERE) ; alpha 0,25 le distingue du code des vitres et du relief des dessins.
layout(location = 1) out vec4 oRelief;
// Les trois bruits de l'eau autour du point q ; la d\xE9rive lente est la m\xEAme partout (elle ne cisaille rien).
vec3 bruits(vec2 q, float t) {
  vec2 c = vec2(-0.06, 0.02);
  return vec3(texture(uBruit, q * 0.105 + c * t * 0.105).r,
              texture(uBruit, q * 0.23 + vec2(0.03, -0.02) * t + c * t * 0.2).g,
              texture(uBruit, q * 0.52 + vec2(-0.02, 0.05) * t + c * t * 0.5).b);
}
float hachage(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
// Ce qui flotte (D21, flotte) autour du point q : une feuille de saule, une brindille ou une plume, une chance sur
// cinq par maille de 0,6 case \xE0 pleine densit\xE9 ; aucune \xE0 densit\xE9 nulle (la mer de la c\xF4te). Chaque chose para\xEEt et
// s'efface \xE0 son heure, en fondu, quand le poids de sa couche passe son seuil. Rend la couleur et la couverture.
vec4 flotteEn(vec2 q, float densite, float poids) {
  vec2 g = q * 1.6, id = floor(g);
  if (hachage(id + 13.1) >= 0.3 * densite) return vec4(0.0);
  float heure = 0.1 + 0.8 * hachage(id + 31.3), fondu = smoothstep(heure - 0.08, heure + 0.08, poids);
  vec2 f = fract(g) - 0.5 - (vec2(hachage(id), hachage(id + 7.3)) - 0.5) * 0.5;
  float a = hachage(id + 5.5) * 6.2832, sorte = hachage(id + 21.7);
  vec2 r = mat2(cos(a), sin(a), -sin(a), cos(a)) * f;
  vec3 ombre = vec3(0.8) + 0.2 * step(0.0, r.y);       // le bord bas plus sombre : la chose flotte, elle a un dessous
  if (sorte < 0.55) return vec4(mix(vec3(0.7, 0.52, 0.16), vec3(0.5, 0.6, 0.2), hachage(id + 2.2)) * ombre, step(length(r * vec2(1.0, 2.4)), 0.11) * fondu);
  if (sorte < 0.85) return vec4(vec3(0.36, 0.26, 0.15) * ombre, step(abs(r.y), 0.024) * step(abs(r.x), 0.17) * fondu);
  return vec4(vec3(0.95, 0.94, 0.9) * ombre, step(length(r * vec2(1.0, 2.8)), 0.09) * fondu);
}
// La nappe de lentilles au point m : des points vert acide port\xE9s par le courant (les couches q0 et q1, de poids w0).
// Chaque place passe d'une couche \xE0 l'autre \xE0 son heure, jamais toute la nappe ensemble ; sur l'eau qui dort, les deux
// couches sont les m\xEAmes et rien ne change. Rend leur couverture et leur grain (leur teinte).
vec2 lentilleEn(vec2 m, vec2 q0, vec2 q1, float w0, float nappe) {
  float heure = 0.1 + 0.8 * hachage(floor(m * 11.0) + 3.7);
  float grain = mix(hachage(floor(q1 * 11.0)), hachage(floor(q0 * 11.0)), step(heure, w0));
  return vec2(nappe * step(0.42 - nappe * 0.3, grain), grain);
}
// Ce qui flotte au point m : deux couches qui suivent le courant sur une p\xE9riode de 30 s, d\xE9cal\xE9es d'une
// demi-p\xE9riode (une couche repart de z\xE9ro quand son poids est nul), et la d\xE9rive lente au vent.
vec4 debrisEn(vec2 m, vec2 flux, vec2 vent, float t, float dec, float flotte) {
  float pb0 = fract(t / 30.0 + dec), pb1 = fract(t / 30.0 + dec + 0.5), wb = 1.0 - abs(2.0 * pb0 - 1.0);
  vec2 deriveVent = vent * t * 0.012;
  vec4 d0 = flotteEn(m - deriveVent - flux * pb0 * 30.0, flotte, wb);
  vec4 d1 = flotteEn(m - deriveVent - flux * pb1 * 30.0 + vec2(5.3, 1.7), flotte, 1.0 - wb);
  return d0.a >= d1.a ? d0 : d1;
}
void main() {
  vec2 m = uCam + vec2(vUV.x, 1.0 - vUV.y) * uVue;
  if (uNet > 0.5) m = (floor(m * uPx) + 0.5) / uPx;
  vec2 uvc = (m - uChampRect.xy) / uChampRect.zw;
  vec4 ch = texture(uChamp, uvc), sa = texture(uStyleA, uvc), sb = texture(uStyleB, uvc), fx = texture(uFlux, uvc);
  vec4 sc = texture(uStyleC, uvc);
  float rive = ch.r, fond = ch.g, t = uTemps;
  vec3 peu = sa.rgb, profond = sb.rgb;
  float clarte = sa.a, remous = fx.b, forceEcume = fx.a;
  // D21 : le style propre à chaque eau ; tout vaut 0 pour une eau qui n'en déclare pas (la mer de la côte).
  float miroir = sb.a, herbier = sc.r, lentilles = sc.g, bulles = sc.b, flotte = sc.a;
  bool net = uPaliers > 0.0;
  float d = rive * 3.0;                                                  // distance à la rive, en cases
  // Le courant : carte de flux à deux couches décalées d'une demi-période (Valve, Vlachos 2010). Chaque couche
  // repart de zéro toutes les 2,5 s ; on passe de l'une à l'autre en fondu : l'eau coule sans jamais se déchirer.
  vec2 flux = (fx.rg * 2.0 - 1.0) * ${VITESSE_MAX.toFixed(2)};
  float dec = texture(uBruit, m * 0.031).a, P = 2.5;
  float ph0 = fract(t / P + dec), ph1 = fract(t / P + dec + 0.5), w0 = 1.0 - abs(2.0 * ph0 - 1.0);
  vec2 decale = vec2(0.37, 0.61) * min(1.0, length(flux) * 4.0);
  vec3 n = mix(bruits(m - flux * ph1 * P + decale, t), bruits(m - flux * ph0 * P, t), w0);
  float n1 = n.x, n2 = n.y, n3 = n.z;
  float vague = n1 * 0.55 + n2 * 0.3 + n3 * 0.15;
  float prof = clamp(fond * 0.78 + smoothstep(0.0, 2.4, d) * 0.3 + (vague - 0.5) * (net ? 0.26 : 0.42), 0.0, 1.0);
  if (net) prof = floor(prof * uPaliers + 0.5) / uPaliers;
  vec3 c = mix(peu, profond, prof);
  // Eau claire : le lit de galets se voit là où c'est peu profond.
  float galet = smoothstep(0.6, 0.68, texture(uBruit, m * 1.7 + (n1 - 0.5) * 0.12).a);
  c = mix(c, c * 0.62 + vec3(0.06, 0.05, 0.02), clarte * galet * (1.0 - prof) * 0.85);
  // Les herbiers (herbier) : de longues touffes sombres sous l'eau claire, couchées dans le sens du courant, qui
  // ondulent.
  vec2 sens = length(flux) > 0.01 ? normalize(flux) : vec2(0.92, 0.38);
  vec2 houle = m + vec2(sin(t * 1.1 + m.y * 2.3), sin(t * 0.8 + m.x * 1.9)) * 0.05;
  float herbe = smoothstep(0.68, 0.72, texture(uBruit, vec2(dot(houle, sens) * 1.1, dot(houle, vec2(-sens.y, sens.x)) * 6.0)).r);
  c = mix(c, c * 0.62 + vec3(0.0, 0.06, 0.0), herbier * herbe * (0.4 + clarte * 0.6) * (1.0 - prof * 0.6));
  c = mix(c, uCiel, (0.1 + (net ? 0.05 * floor(vague * 3.0 + 0.5) / 3.0 : 0.1 * vague)) * (1.0 - uRasant * 0.6));
  // Le miroir (miroir) : le ciel et ses nuages dans l'eau qui dort, brisés là où passe une risée — une plaque de
  // rides qui court avec le vent (le même vent d'ouest que les roseaux).
  vec2 vent = vec2(0.92, 0.38);
  float risee = smoothstep(0.55, 0.75, texture(uBruit, m * 0.055 - vent * t * 0.03).g);
  float calme = miroir * (1.0 - risee * 0.75);
  float nu = texture(uBruit, m * 0.021 + vec2(3.7, -5.1) + vec2(t * 0.0045, t * 0.0016)).r * 0.6
           + texture(uBruit, m * 0.047 + vec2(1.3, 2.9) + vec2(t * 0.006, 0.0)).g * 0.4;
  float nuage = clamp(smoothstep(0.48, 0.66, nu + (n1 - 0.5) * 0.06) * uNuages * 5.0, 0.0, 1.0);
  if (net) nuage = floor(nuage * 3.0 + 0.5) / 3.0;
  c = mix(c, uCiel, calme * (0.05 + 0.07 * (1.0 - prof)));
  c = mix(c, vec3(0.93, 0.95, 0.97) * (0.55 + 0.45 * uJour), calme * nuage * 0.2);
  // La nuit (lot 10, D37) : les étoiles et le reflet de la lune dans l'eau qui dort, tremblés par ses rides. Les
  // étoiles sont fixées au monde et scintillent. La lune n'est pas un disque mais un grand reflet brisé : une colonne
  // de courtes lames de lumière sur un halo pâle. Il glisse deux fois moins vite que le décor, comme une chose loin
  // (sa place dans le monde avance de la moitié du chemin de la caméra), et revient toutes les 30 × 22 cases pour
  // qu'il y en ait un à portée. Première version, un disque fixé à l'écran : il suivait le héros, « on dirait un
  // deuxième personnage » (relecture de Rodolphe). Les lentilles et les reflets du bord, peints ensuite, le couvrent.
  float nuit = 1.0 - uJour, eclat = 0.0;
  if (nuit > 0.3) {
    vec2 q = m * 2.3 + (vec2(n1, n2) - 0.5) * 0.3, cellule = floor(q);
    float tirage = hachage(cellule + 71.3);
    vec2 place = fract(q) - 0.5 - (vec2(hachage(cellule + 3.1), hachage(cellule + 9.7)) - 0.5) * 0.6;
    float etoile = step(0.9, tirage) * smoothstep(0.09, 0.0, length(place)) * (0.55 + 0.45 * sin(t * (1.3 + tirage * 3.0) + tirage * 40.0));
    vec2 periode = vec2(30.0, 22.0);
    vec2 lune = m - uCam * 0.5 - vec2(0.62, 0.32) * uVue;
    lune = mod(lune + periode * 0.5, periode) - periode * 0.5;
    lune.x += (n1 - 0.5) * 0.5 + sin(lune.y * 3.1 + t * 1.3) * 0.12;
    float colonne = exp(-lune.x * lune.x / 1.6) * exp(-lune.y * lune.y / 9.0);
    float lame = smoothstep(0.56, 0.72, texture(uBruit, vec2(m.x * 0.55, m.y * 3.2) + vec2(t * 0.012, t * 0.035)).r);
    float reflet = colonne * (0.22 + 0.78 * lame);
    eclat = clamp((etoile * 0.9 + reflet * 0.5) * calme * smoothstep(0.3, 0.85, nuit), 0.0, 1.0);
    c += vec3(0.88, 0.92, 1.0) * eclat;
  }
  float ride = sin(dot(m, vent) * 14.0 - t * 4.0 + n3 * 5.0);
  c += (step(0.7, ride) * 0.05 - step(ride, -0.85) * 0.04) * risee * miroir;
  float filet = clamp(1.0 - abs(n1 - n2) * 6.0, 0.0, 1.0); filet = filet * filet * filet;
  c += uSoleil * (net ? step(0.8 - uRasant * 0.25, filet) * (0.05 + uRasant * 0.1) : filet * (0.065 + uRasant * 0.14)) * (1.0 - prof * 0.75 * (1.0 - uRasant)) * (1.0 - miroir * 0.6);
  // Les reflets des personnages et des décors du bord de l'eau : plus nets dans l'eau calme.
  vec4 r = texture(uReflet, vUV + vec2((n1 - 0.5) * 0.014, (n2 - 0.5) * 0.008) * (1.0 - calme * 0.6));
  float vagues = sin(t * 0.85 + n1 * 6.283 + m.x * 0.25 + m.y * 0.2) * 0.5 + 0.5;
  float e1 = smoothstep(0.3, 0.12, d + (n2 - 0.5) * 0.22 - vagues * 0.1);     // l'écume collée à la rive
  float e2 = smoothstep(0.07, 0.0, abs(d - 0.42 - vagues * 0.3 + (n1 - 0.5) * 0.2)) * 0.5 * smoothstep(0.1, 0.5, vagues); // la vague qui arrive
  // L'eau vive bouillonne (remous) : des traînées d'écume tirées dans le sens du courant.
  vec2 travers = vec2(-sens.y, sens.x), q0 = m - flux * ph0 * P, q1 = m - flux * ph1 * P + decale;
  float bouillon = mix(texture(uBruit, vec2(dot(q1, sens) * 0.9, dot(q1, travers) * 4.5)).b, texture(uBruit, vec2(dot(q0, sens) * 0.9, dot(q0, travers) * 4.5)).b, w0);
  float e3 = remous * smoothstep(0.6, 0.72, bouillon * 0.8 + remous * 0.1) * 0.75;
  float ecume = clamp((e1 + e2) * forceEcume + e3, 0.0, 1.0);
  if (net) ecume = step(0.42, ecume);
  // À la surface, par-dessus les reflets : les lentilles d'eau (lentilles), une nappe vert acide de petits points
  // qui dérive avec le courant ; les bulles de l'eau trouble (bulles), un petit rond qui s'ouvre et crève ; ce qui
  // flotte (flotte), qui suit le courant (deux couches sur une période longue) et dérive lentement au vent.
  float nappe = smoothstep(0.2, 0.45, texture(uBruit, m * 0.16 + vec2(0.4, 0.1)).r * lentilles + lentilles * 0.25);
  vec2 lentilles2 = lentilleEn(m, q0, q1, w0, nappe);
  float lentille = lentilles2.x, grain = lentilles2.y;
  vec2 bid = floor(m * 1.3);
  float bh = hachage(bid), bphase = fract(t * 0.28 + bh * 7.0);
  vec2 bc = (bid + 0.25 + 0.5 * vec2(hachage(bid + 1.7), hachage(bid + 3.1))) / 1.3;
  float bulle = bulles * step(bh, 0.5) * step(abs(length((m - bc) * vec2(1.0, 1.25)) - 0.03 - bphase * 0.09), 0.02) * (1.0 - bphase);
  vec4 debris = debrisEn(m, flux, vent, t, dec, flotte);
  c = mix(c, uEcume, ecume * 0.9);
  float ecl = texture(uBruit, m * 0.83 + vec2(t * 0.045, -t * 0.03)).a * (0.55 + 0.45 * sin(t * 3.1 + n1 * 25.0));
  c += uSoleil * smoothstep(0.9, 0.985, ecl) * (net ? 0.6 : 1.0) * uJour * (1.0 - ecume) * (1.0 - miroir * 0.9) * (1.0 - lentille) * (1.0 - debris.a);
  if (r.a > 0.02) c = mix(c, r.rgb / r.a * 0.7 + c * 0.3, r.a * (0.6 + 0.3 * calme) * (1.0 - ecume));
  c = mix(c, mix(vec3(0.36, 0.55, 0.12), vec3(0.64, 0.8, 0.24), step(0.7, grain)) * (0.7 + 0.3 * uJour), lentille);
  c = mix(c, c * 1.4 + vec3(0.06, 0.05, 0.03), bulle);
  // Les ronds dans l'eau qui dort (miroir) : un poisson gobe, une goutte tombe ; le rond s'ouvre et s'efface.
  vec2 rid = floor(m * 0.35);
  float rh = hachage(rid + 9.1), rphase = fract(t * 0.12 + rh * 5.0);
  vec2 rc = (rid + 0.2 + 0.6 * vec2(hachage(rid + 4.4), hachage(rid + 8.8))) / 0.35;
  float rond = miroir * step(rh, 0.35) * step(rphase, 0.35) * step(abs(length((m - rc) * vec2(1.0, 1.3)) - rphase * 1.6), 0.03) * (1.0 - rphase * 2.5);
  c += vec3(0.07, 0.08, 0.08) * rond * (1.0 - lentille);
  c = mix(c, debris.rgb * (0.65 + 0.35 * uJour), debris.a * (1.0 - ecume));
  // La brume du matin, au ras de l'eau qui dort.
  float voile = texture(uBruit, m * 0.09 + vec2(t * 0.02, t * 0.006)).r;
  c = mix(c, vec3(0.9, 0.91, 0.92) * (0.7 + 0.3 * uJour), uBrume * miroir * (0.08 + 0.22 * smoothstep(0.4, 0.8, voile)));
  o = vec4(c, 1.0);
  oRelief = vec4(0.0, 0.0, eclat, 0.25) * step(0.02, eclat);
}`;
  var FS_OMBRE = `#version 300 es
precision highp float; precision highp int;
in vec2 vUV;
uniform sampler2D uOmbres, uChamp;
uniform vec3 uTeinte; uniform float uForce, uSurEau;
uniform vec2 uCam, uVue; uniform vec4 uChampRect;
out vec4 o;
void main() {
  float a = texture(uOmbres, vUV).r;
  if (uSurEau > 0.5) {
    vec2 m = uCam + vec2(vUV.x, 1.0 - vUV.y) * uVue;
    a *= step(0.04, texture(uChamp, (m - uChampRect.xy) / uChampRect.zw).r);
  }
  o = vec4(mix(vec3(1.0), uTeinte, a * uForce), 1.0);
}`;
  var FS_LUMIERE = `#version 300 es
precision highp float; precision highp int;
in vec2 vUV;
uniform sampler2D uScene, uBruit, uReliefMap;
uniform vec2 uCam, uVue; uniform float uPx, uNet, uTemps, uNuages;
uniform vec3 uAmbiant;
uniform vec4 uLampes[16]; uniform vec3 uLampesCoul[16]; uniform int uNbLampes;
uniform vec2 uLampOffsets[16];    // chaque lampe, en cases : x sa hauteur au-dessus de son pied, y son avancée devant son mur (−x : posée à son pied, un réverbère)
uniform float uReliefOn, uSunGain, uDaylight, uLampWrap;
uniform vec3 uSunDirection;       // vers le soleil de l'heure : le sens inverse des ombres portées, à la hauteur de la lumière peinte
uniform vec3 uPaintedLight;       // la lumière peinte dans les pièces (LIGHT de art/kit/charter.py)
const vec3 WINDOW_LIGHT = vec3(1.25, 0.95, 0.6);   // une lampe à huile derrière la vitre (lot 10, D37)
const vec3 MOON_LIGHT = vec3(1.0, 1.04, 1.12);     // la lune et les étoiles dans l'eau (lot 10, D37)
out vec4 o;
void main() {
  vec2 m = uCam + vec2(vUV.x, 1.0 - vUV.y) * uVue;
  if (uNet > 0.5) m = (floor(m * uPx) + 0.5) / uPx;
  vec3 s = texture(uScene, vUV).rgb;
  float nu = texture(uBruit, m * 0.021 + vec2(uTemps * 0.0045, uTemps * 0.0016)).r * 0.6 + texture(uBruit, m * 0.047 + vec2(uTemps * 0.006, 0.0)).g * 0.4;
  vec3 L = uAmbiant * (1.0 - smoothstep(0.5, 0.68, nu) * uNuages);
  // D11 : un point à relief garde la lumière peinte ; le soleil de l'heure la fait varier selon le côté vers lequel
  // il est tourné. Un point sans relief suit exactement le calcul d'avant.
  vec4 relief = texture(uReliefMap, vUV);
  bool hasRelief = uReliefOn > 0.5 && relief.r + relief.g > 0.004;
  vec3 normal = vec3(0.0, 0.0, 1.0), ground = vec3(m, 0.0);
  if (hasRelief) {
    vec2 tilt = relief.rg * 2.0 - 1.0;
    normal = vec3(tilt, sqrt(max(0.0, 1.0 - dot(tilt, tilt))));
    float height = relief.b * 255.0 / 32.0;            // points de dessin -> cases (CELL de art/kit/charter.py)
    ground = vec3(m.x, m.y + height, height);           // le point remis à sa place : au sol sous lui, à sa hauteur
    L *= 1.0 + uSunGain * uDaylight * (max(dot(normal, uSunDirection), 0.0) - max(dot(normal, uPaintedLight), 0.0));
  }
  for (int i = 0; i < uNbLampes; i++) {
    vec2 d = m - uLampes[i].xy; d.y *= 1.2;
    float k = clamp(1.0 - dot(d, d) / (uLampes[i].z * uLampes[i].z), 0.0, 1.0);
    if (hasRelief) {
      // Un point à relief reçoit aussi la lampe selon sa distance dans l'espace : le relief à hauteur de lanterne
      // s'éclaire même quand la lampe est posée à son pied (un réverbère) ; jamais moins qu'à plat.
      vec2 offset = uLampOffsets[i];
      vec3 lampToPoint = vec3(uLampes[i].x, uLampes[i].y + offset.x + offset.y, offset.x) - ground;
      k = max(k, clamp(1.0 - dot(lampToPoint, lampToPoint) / (uLampes[i].z * uLampes[i].z), 0.0, 1.0));
      vec3 toLamp = normalize(lampToPoint + vec3(0.0, 0.0, 0.001));
      L += uLampesCoul[i] * k * k * uLampes[i].w * (uLampWrap + (1.0 - uLampWrap) * 2.0 * max(dot(normal, toLamp), 0.0));
    } else {
      L += uLampesCoul[i] * k * k * uLampes[i].w;
    }
  }
  // Le code lumière (lot 10, D37) : la vitre d'une fenêtre allumée (force pleine) garde sa couleur peinte, celle de la
  // lampe ; autour d'elle, le cadre, le mur et le sol tirent vers la lumière chaude de la lampe, selon la force.
  if (relief.a > 0.5 && relief.r + relief.g < 0.004 && relief.b > 0.0) L = relief.b > 0.995 ? vec3(1.08) : mix(L, WINDOW_LIGHT, relief.b);
  else if (relief.a > 0.15 && relief.a < 0.4) L = mix(L, MOON_LIGHT, relief.b);   // le code froid, écrit par l'eau (FS_EAU)
  o = vec4(s * L, 1.0);
}`;
  var FS_REDUIRE = `#version 300 es
precision highp float; precision highp int;
in vec2 vUV; uniform sampler2D uTex; uniform vec2 uTexel; out vec4 o;
void main() {
  o = 0.25 * (texture(uTex, vUV + uTexel * vec2(-0.5, -0.5)) + texture(uTex, vUV + uTexel * vec2(0.5, -0.5))
    + texture(uTex, vUV + uTexel * vec2(-0.5, 0.5)) + texture(uTex, vUV + uTexel * vec2(0.5, 0.5)));
}`;
  var FS_FLOU = `#version 300 es
precision highp float; precision highp int;
in vec2 vUV; uniform sampler2D uTex; uniform vec2 uPas; out vec4 o;
void main() {
  o = texture(uTex, vUV) * 0.227 + (texture(uTex, vUV + uPas * 1.385) + texture(uTex, vUV - uPas * 1.385)) * 0.316
    + (texture(uTex, vUV + uPas * 3.231) + texture(uTex, vUV - uPas * 3.231)) * 0.0703;
}`;
  var FS_FINAL = `#version 300 es
precision highp float; precision highp int;
in vec2 vUV;
uniform sampler2D uImage, uFlou;
uniform vec2 uTailleV;      // taille de l'image calcul\xE9e, en pixels
uniform vec2 uEcran;        // taille de l'\xE9cran, en pixels
uniform float uEchelle;     // pixels d'\xE9cran par pixel calcul\xE9
uniform vec2 uReste;        // partie fractionnaire de la cam\xE9ra, en pixels calcul\xE9s
uniform float uHalo, uMaquette, uVignette, uSat, uFondu;
out vec4 o;
void main() {
  vec2 e = vec2(gl_FragCoord.x, uEcran.y - gl_FragCoord.y);
  vec2 v = e / uEchelle + uReste;
  vec2 uv = vec2(v.x / uTailleV.x, 1.0 - v.y / uTailleV.y);
  vec3 c = texture(uImage, uv).rgb;
  vec3 f = texture(uFlou, uv).rgb;
  float bande = smoothstep(0.27, 0.52, abs(vUV.y - 0.47));
  c = mix(c, f, bande * uMaquette);
  c += max(f - 0.6, 0.0) * uHalo * 1.7;
  float g = dot(c, vec3(0.299, 0.587, 0.114));
  c = mix(vec3(g), c, uSat);
  vec2 q = (vUV - 0.5) * vec2(1.0, 0.9);
  c *= 1.0 - uVignette * smoothstep(0.42, 0.95, length(q) * 1.35);
  o = vec4(c * (1.0 - uFondu), 1.0);
}`;

