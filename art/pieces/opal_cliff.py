"""La falaise de craie du jeu de tuiles Côte d'Opale (D15) : un sol peint (opal_rock) qui dessine lui-même sa
face, son pied et leur ombre (le moteur ne pose ni faces ni pieds dessus, src/tilesets/opal_coast.js).

Rodolphe, le 17/12 : « les rochers entre l'herbe et le sable […] je comprends pas pourquoi c'est carré comme ça
[…] vraiment quelque chose de réaliste ». Les falaises du Blanc-Nez : une craie blanche cannelée par la pluie,
rayée de lits horizontaux, dont un lit de rognons de silex noirs qui laissent couler l'ocre de leur fer ; le
rebord d'herbe qui déborde et laisse pendre des brins ; au pied, la craie mouillée verdie d'algues et des éboulis.

Sur la carte, la falaise est partout une bande de 2 cases de haut : presque tous ses carreaux sont des bords.
C'est un sol à coins jusqu'aux bords (art/piece_index.py) : deux tirages du même dessin mêlés coin par coin,
sur les bords comme au plein, pour que la bande ne se répète pas tous les 32 points.

Où est-on sur la face : le poids des coins dit à quelle distance du bord est le point, et leur pente de quel côté
(kit/terrain.py, edge_direction) : le haut (sous l'herbe), le pied (sur le sable) ou un flanc.
"""
import numpy as np
from kit.canvas import fbm, grow, noise_2d, shade, shift, to_ramp, to_ramps
from kit.charter import CELL, OUTLINE_FACTOR, RAMPS
from kit.terrain import FULL, bump_normal, corner_weight, edge_direction, terrain_pieces, varied

ROCK_REACH = 0.2                      # la craie s'étend jusque-là : l'herbe du dessus la recouvre, le pied mord le sable
ROUGHNESS = 0.1
STRATA_ROWS = (7, 22)                 # les lits de la craie, en points depuis le haut du carreau
FLINT_ROW = 14                        # le lit de silex
CHALK_RAMPS = [RAMPS["chalk_cool"], RAMPS["chalk"], RAMPS["chalk_warm"]]
SHADOW_ALPHA = 96


def drifting_noise(canvas, scale_x, scale_y, seed):
    return noise_2d(canvas, scale_x, scale_y, seed, drift=min(scale_x, scale_y) > 1)


def drifting_fbm(canvas, scale_x, scale_y, seed, octaves=4):
    return fbm(canvas, scale_x, scale_y, seed, octaves, drift=True)


def standardised(field):
    return (field - field.mean()) / (field.std() + 1e-6)


def draw_rock(canvas, mask, material):
    inside, _, _ = corner_weight(canvas, mask, ROUGHNESS, seed=311)
    rock = inside > ROCK_REACH
    gx, gy = edge_direction(canvas, mask)
    near = np.clip((0.62 - inside) / 0.42, 0, 1) if mask != FULL else np.zeros_like(inside)    # 1 au bord, 0 au cœur
    top = (gy > 0.25) & (near > 0)          # le haut de la face, sous le rebord d'herbe
    foot = (gy < -0.25) & (near > 0)        # le pied, sur le sable
    flank = (np.abs(gx) > 0.25) & (np.abs(gy) <= 0.25) & (near > 0)
    field = lambda make, seed: varied(canvas, make, seed, material)

    # Les cannelures : un bruit étiré en hauteur, éclairé du nord-ouest (le côté gauche de chaque cannelure clair).
    flutes = field(lambda seed: drifting_fbm(canvas, 5, 32, seed, octaves=3), 302)
    blocks = field(lambda seed: drifting_fbm(canvas, 12, 12, seed), 304)
    height = 2.4 * flutes + 0.5 * blocks
    # Les lits : un trait plus sombre, la lèvre claire juste au-dessus, coupés par endroits.
    wobble = 1.2 * (noise_2d(canvas, 10, 32, 303) - 0.5) * 2
    gaps = field(lambda seed: drifting_noise(canvas, 7, 4, seed), 305) < 0.42
    offsets = np.stack([(canvas.ys - row + wobble + CELL / 2) % CELL - CELL / 2 for row in STRATA_ROWS])
    nearest = offsets[np.argmin(np.abs(offsets), axis=0), np.arange(CELL)[:, None], np.arange(CELL)[None, :]]
    stratum = (np.abs(nearest) < 0.5) & ~gaps
    lip = (nearest >= -1.5) & (nearest < -0.5) & ~gaps
    height = height - 0.5 * stratum + 0.2 * lip
    normal = bump_normal(height, 1.3)
    light = standardised(shade(normal[..., 0], normal[..., 1], normal[..., 2]))
    value = 0.7 + 0.11 * light - 0.1 * stratum + 0.06 * lip + 0.04 * (field(lambda seed: drifting_noise(canvas, 1, 1, seed), 306) - 0.5)
    hue = 0.5 + 0.25 * (blocks - 0.5) * 2 - 0.1 * np.clip(-light, 0, 2)          # les creux d'ombre tirent vers le froid

    # Les bords : l'ombre sous le rebord d'herbe, le pied plus sombre, les flancs arrondis.
    under_lip = top * np.clip((0.68 - inside) / 0.18, 0, 1)
    value = value - 0.2 * under_lip - 0.12 * flank * near
    hue = hue - 0.15 * under_lip
    colours = to_ramps(value, CHALK_RAMPS, hue, steps=6).astype(float)

    # Le lit de silex : des rognons noirs, un point de lumière sur chacun, et l'ocre qui coule dessous.
    flint_offset = (canvas.ys - FLINT_ROW + wobble + CELL / 2) % CELL - CELL / 2
    nodules = field(lambda seed: drifting_noise(canvas, 3, 2, seed), 307)
    flint = (np.abs(flint_offset - 2) < 1.0 + 0.8 * (nodules > 0.82)) & (nodules > 0.72) & ~top & ~foot
    colours[flint] = to_ramp(0.35 + 0.3 * light * 0.2 + 0.3 * (flint_offset < 2), RAMPS["flint"])[flint]
    sparkle = flint & ~shift(flint, 1, 0) & (field(lambda seed: drifting_noise(canvas, 1, 1, seed), 308) > 0.55)
    colours[sparkle] = RAMPS["chalk_cool"][-2]
    rust = (flint_offset > 3) & (flint_offset < 3 + 6 * field(lambda seed: drifting_noise(canvas, 1.5, 8, seed), 309)) \
        & (field(lambda seed: drifting_noise(canvas, 1.5, 32, seed), 310) > 0.68) & ~top & ~foot
    colours[rust] = colours[rust] * 0.55 + to_ramp(value * 0.95, RAMPS["ochre"])[rust] * 0.45
    # Le ruissellement : quelques traînées vertes, plus nombreuses vers le bas de la face.
    runs = (field(lambda seed: drifting_noise(canvas, 1.5, 32, seed), 311) > 0.8) & (canvas.ys > 18) & ~flint
    colours[runs] = colours[runs] * 0.65 + to_ramp(value * 0.9, RAMPS["algae"])[runs] * 0.35

    # Le pied : la craie mouillée, verdie d'algues, puis les éboulis et le trait sombre du contact.
    wet = np.clip((near - 0.25) / 0.4, 0, 1) * foot
    colours = colours * (1 - wet[..., None]) + to_ramp(value * 0.9, RAMPS["wet_chalk"]).astype(float) * wet[..., None]
    algae = foot & (near > 0.5) & (field(lambda seed: drifting_fbm(canvas, 4, 3, seed), 312) > 0.5)
    colours[algae] = to_ramp(value * 0.85 + 0.1 * light * 0.1, RAMPS["algae"])[algae]
    scree = foot & (near > 0.82) & (field(lambda seed: drifting_noise(canvas, 2.5, 2, seed), 313) > 0.55)
    scree_light = field(lambda seed: drifting_noise(canvas, 1, 1, seed), 314)
    colours[scree] = to_ramp(0.45 + 0.35 * (scree_light > 0.5) - 0.2 * shift(scree, -1, 0) * 0, RAMPS["chalk_warm"])[scree]

    # Le haut : des brins d'herbe qui pendent du rebord.
    length = 0.04 + 0.14 * noise_2d(canvas, 1, 32, 315) ** 2
    hanging = top & (inside > 0.5) & (inside < 0.5 + length) & (noise_2d(canvas, 1, 32, 316) > 0.5)
    colours[hanging] = to_ramp(0.3 + 0.35 * (inside < 0.5 + length / 2), RAMPS["meadow"])[hanging]

    canvas.paint(rock, np.round(colours).astype(np.uint8), normal=normal)
    # Le cerne : un liseré sombre là où la craie s'arrête (en haut, l'herbe le recouvre).
    edge = rock & grow(~rock) & ~top
    canvas.rgba[edge, :3] = np.clip(canvas.rgba[edge, :3] * np.array(OUTLINE_FACTOR) * 1.4, 0, 255).astype(np.uint8)
    # L'ombre portée de la falaise sur le sable, au sud de son pied.
    cast = ~rock & (inside > ROCK_REACH - 0.14) & (gy < -0.25)
    free = cast & (canvas.rgba[..., 3] == 0)
    canvas.rgba[free, :3] = (22, 26, 50)
    canvas.rgba[free, 3] = SHADOW_ALPHA


PIECES = terrain_pieces("opal_rock", draw_rock, corners=True, edges=True)
