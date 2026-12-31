"""La gadoue et la berge du marais audomarois (lot 2 ; cahier, « Les nouveaux jeux de tuiles »). Sols à parité (D20).

- La gadoue mouillée : une boue brun violacé, bosselée de pas et de remous, qui luit du ciel sur ses bosses et
  sombre dans ses creux. C'est le fond du biome (levels/marsh/level.json) : elle est sous toute la terre ferme, et sa
  frange paraît entre l'herbe et l'eau. Ses pleins portent des flaques qui reflètent le ciel, des traces de pattes et
  de bottes, des chaumes de roseaux plantés.
- La berge : le passage de l'eau à la terre, une vase verdâtre où sortent des racines et des pierres moussues.
"""
import numpy as np
from kit.canvas import grow, noise_2d, shift, to_ramp, to_ramps
from kit.charter import RAMPS
from kit.terrain import EDGE, FULL, bump_normal, corner_weight, interior_points, stamp, terrain_pieces, varied
from pieces.opal_ground import drifting_fbm, drifting_noise, lighting, soft_shadow

ROUGHNESS = 0.12
MUD_RAMPS = [RAMPS["mud"], RAMPS["fen_earth"], RAMPS["earth"]]


def glossy_ground(canvas, field, seed, base, contrast, bumps):
    """Un sol mouillé : son relief (larges bosses, remous, grain), sa normale, sa lumière. Rend (relief, normale,
    lumière)."""
    height = (0.9 * field(lambda grain_seed: drifting_fbm(canvas, 14, 14, grain_seed, octaves=2), seed)
              + bumps * field(lambda grain_seed: drifting_fbm(canvas, 5, 5, grain_seed, octaves=2), seed + 1)
              + 0.18 * field(lambda grain_seed: drifting_noise(canvas, 2, 2, grain_seed), seed + 2))
    normal = bump_normal(height, 2.4)
    light = lighting(normal)
    return height, normal, base + contrast * light


def sheen(canvas, field, light, where, seed, threshold=0.78):
    """Le ciel qui luit sur les bosses mouillées tournées vers la lumière : quelques points clairs, rarement blancs."""
    sparkle = field(lambda grain_seed: drifting_noise(canvas, 2, 2, grain_seed), seed)
    shiny = where & (light > threshold)
    canvas.paint(shiny & (sparkle > 0.62), RAMPS["mud_sheen"][1])
    canvas.paint(shiny & (sparkle > 0.8), RAMPS["mud_sheen"][3])
    canvas.paint(shiny & (sparkle > 0.93), RAMPS["mud_sheen"][5])


MUD_WEIGHTS = 401                      # la graine des poids de coins de la gadoue, et de son humeur, la gadoue craquelée


def draw_mud(canvas, mask, material):
    inside, _, _ = corner_weight(canvas, mask, ROUGHNESS, seed=MUD_WEIGHTS)
    mud = inside > EDGE
    field = lambda make, seed: varied(canvas, make, seed, material)
    _, normal, light = glossy_ground(canvas, field, 402, 0.0, 1.0, 0.65)
    # L'eau dans la boue : là où elle est gorgée, plus sombre, plus froide et luisante ; ailleurs, plus mate et brune.
    wet = field(lambda grain_seed: drifting_fbm(canvas, 16, 16, grain_seed, octaves=2), 404)
    if mask != FULL:                                       # au bord de l'eau, la vase est gorgée
        wet = np.maximum(wet, np.clip((EDGE + 0.25 - inside) / 0.25, 0, 1))
    value = 0.1 + 0.55 * light - 0.12 * wet
    hue = 0.6 - 0.6 * wet + 0.3 * (field(lambda grain_seed: drifting_fbm(canvas, 6, 6, grain_seed), 405) - 0.5)
    canvas.paint(mud, to_ramps(value, MUD_RAMPS, hue, steps=6, substeps=6), normal=normal)
    # La pellicule d'algues des creux gorgés d'eau, d'un vert éteint, et les grains plus clairs (paille, sable, débris).
    algae = mud & (wet > 0.58) & (field(lambda grain_seed: drifting_fbm(canvas, 8, 8, grain_seed), 407) > 0.55)
    canvas.paint(algae, to_ramp(0.15 + 0.6 * light, RAMPS["fen_cool"][:5], substeps=6))
    grains = mud & ~algae & (field(lambda grain_seed: noise_2d(canvas, 1, 1, grain_seed), 408) > 0.85)
    canvas.paint(grains, to_ramp(0.3 + 0.5 * light, RAMPS["fen_earth"][2:], substeps=6))
    silt = mud & ~algae & ~grains & (field(lambda grain_seed: noise_2d(canvas, 1, 1, grain_seed), 409) > 0.9)
    canvas.paint(silt, to_ramp(0.2 + 0.6 * light, RAMPS["silt"], substeps=6))
    sheen(canvas, field, light + 0.2 * (wet - 0.5), mud, 406, threshold=0.68)
    if mask != FULL:
        soft_shadow(canvas, shift(mud, 1, 0) & ~mud)


def puddle(canvas, x, y, where, width=3.4, height=1.8, seed=0, dull=False):
    """Une flaque qui reflète le ciel : un bord de vase sombre, l'eau du bleu pâle du ciel (en haut) au bleu-gris (en
    bas), une ride, un reflet blanc ; la forme bosselée par un bruit. Terne (dull), c'est l'eau grise d'un creux de
    pavé, qui reflète le ciel sans briller plus que la pierre mouillée autour."""
    sky, mud = RAMPS["mud_sheen"], RAMPS["mud"]
    water_ramp = RAMPS["slate"][1:] if dull else RAMPS["fall"]
    if dull:
        sky = sky[:5]
    dx, dy = canvas.xs + 0.5 - x, canvas.ys + 0.5 - y
    wobble = 0.35 * (drifting_noise(canvas, 3, 3, 480 + seed) - 0.5)
    water = (dx / width) ** 2 + (dy / height) ** 2 + wobble <= 1
    rim = grow(water) & ~water
    canvas.paint(rim & where, mud[0], normal=(0.0, 0.0, 1.0), height=0)
    canvas.paint(rim & where & (dy > 0.5), mud[5])                               # la lèvre basse, au soleil
    depth = np.clip((dy + height) / (2 * height), 0, 1)
    canvas.paint(water & where, to_ramp(0.72 - 0.55 * depth, np.concatenate([water_ramp[1:4], sky[3:]])),
                 normal=(0.0, 0.0, 1.0), height=0)
    ripple = water & (np.abs(dy - height * 0.25) < 0.5) & (np.abs(dx) < width * 0.5)
    canvas.paint(ripple & where, sky[3])
    glint = water & (np.abs(dx + width / 3) < 1) & (np.abs(dy + height / 3) < 0.6)
    canvas.paint(glint & where, sky[-1])


def bird_tracks(canvas, x, y, where, steps=3):
    """Les pattes d'un héron ou d'un canard : trois doigts en flèche, pas après pas, en creux sombre."""
    toes = [(0, 0), (-1, -1), (1, -1), (0, -1), (0, -2), (-2, -2), (2, -2)]
    for step in range(steps):
        for spot in stamp(canvas, x + 4 * step, y - 2 * step + (step % 2) * 2, toes).values():
            canvas.paint(spot & where, RAMPS["mud"][0])


def boot_print(canvas, x, y, where):
    """Une empreinte de botte : la semelle et le talon en creux, le rebord de boue repoussée plus clair."""
    dx, dy = canvas.xs + 0.5 - x, canvas.ys + 0.5 - y
    sole = ((dx / 1.6) ** 2 + ((dy + 1.5) / 2.4) ** 2 <= 1) | ((dx / 1.3) ** 2 + ((dy - 2.6) / 1.2) ** 2 <= 1)
    canvas.paint(grow(sole) & ~sole & where, RAMPS["mud"][5])
    canvas.paint(sole & where, RAMPS["mud"][1], normal=(0.0, 0.0, 1.0), height=0)
    canvas.paint(sole & where & (dy < -2.5), RAMPS["mud_sheen"][1])              # de l'eau au fond de la pointe


def stubble(canvas, x, y, where, rng, count=4):
    """Des chaumes de roseaux plantés dans la vase : des bouts de tige paille, coupés en biais, l'ombre au pied."""
    straw = RAMPS["straw"]
    for _ in range(count):
        stalk_x, stalk_y, tall = x + int(rng.integers(-3, 4)), y + int(rng.integers(-2, 3)), int(rng.integers(2, 5))
        for spot in stamp(canvas, stalk_x + 1, stalk_y + 1, [(0, 0)]).values():
            canvas.paint(spot & where, RAMPS["mud"][0])
        for step in range(tall):
            for spot in stamp(canvas, stalk_x, stalk_y - step, [(0, 0)]).values():
                canvas.paint(spot & where, straw[min(len(straw) - 1, 1 + step)], normal=(-0.4, -0.3, 1.0), height=1 + step)


def mud_details(canvas, labels, side):
    rng = np.random.default_rng(430 + 8 * labels + side)
    where = np.ones((canvas.height_px, canvas.width_px), bool)
    x, y = interior_points(431 + 8 * labels + side, 1, margin=9)[0]
    kind = rng.choice(["puddle", "birds", "boot", "stubble", "pebbles"], p=[0.3, 0.2, 0.15, 0.25, 0.1])
    if kind == "puddle":
        puddle(canvas, x, y, where, width=float(rng.uniform(4, 7)), height=float(rng.uniform(2.2, 3.6)), seed=labels + 16 * side)
    elif kind == "birds":
        bird_tracks(canvas, x - 4, y + 2, where)
    elif kind == "boot":
        boot_print(canvas, x - 3, y, where)
        boot_print(canvas, x + 3, y - 4, where)
    elif kind == "stubble":
        stubble(canvas, x, y, where, rng, count=int(rng.integers(3, 7)))
    else:
        for offset_x, offset_y in ((0, 0), (3, 1), (1, 3)):
            pebble(canvas, x + offset_x, y + offset_y, where, RAMPS["stone"], size=1)


# ---------------------------------------------------------------- la berge
SILT_RAMPS = [RAMPS["silt"], RAMPS["mud"]]


def pebble(canvas, x, y, where, ramp, size=2, moss=False):
    """Une pierre ronde : le dessus éclairé au nord-ouest, le dessous sombre, l'ombre portée au sud-est, la mousse
    sur le dessus si `moss`."""
    dx, dy = canvas.xs + 0.5 - x, canvas.ys + 0.5 - y
    stone = (dx / (size + 0.6)) ** 2 + (dy / (size * 0.8 + 0.5)) ** 2 <= 1
    shadow = shift(stone, 1, 1) & ~stone
    canvas.paint(shadow & where, RAMPS["mud"][0])
    light = np.clip(0.55 - 0.35 * dx / (size + 0.6) - 0.45 * dy / (size + 0.5), 0, 1)
    canvas.paint(stone & where, to_ramp(light, ramp), normal=np.stack([dx, dy, np.full_like(dx, size + 1.0)], -1)
                 / np.sqrt(dx * dx + dy * dy + (size + 1.0) ** 2)[..., None], height=2)
    if moss:
        canvas.paint(stone & where & (dy < -size * 0.2) & (dx > -size * 0.6), RAMPS["fen"][5])


def root(canvas, x, y, where, rng, length=9):
    """Une racine qui sort de la berge : une ligne brune qui serpente, claire dessus, sombre dessous."""
    bark = RAMPS["bark"]
    root_x, root_y = float(x), float(y)
    heading = rng.uniform(-0.6, 0.6)
    for step in range(length):
        root_x += 1
        root_y += np.sin(heading + step * 0.7) * 0.7
        for (dx, dy), spot in stamp(canvas, int(root_x), int(round(root_y)), [(0, 0), (0, 1)]).items():
            canvas.paint(spot & where, bark[3 - 2 * dy], normal=(0.0, -0.5, 1.0), height=1)


def draw_bank(canvas, mask, material):
    inside, _, _ = corner_weight(canvas, mask, ROUGHNESS, seed=451)
    bank = inside > EDGE
    field = lambda make, seed: varied(canvas, make, seed, material)
    _, normal, value = glossy_ground(canvas, field, 452, 0.16, 0.58, 0.7)
    hue = 0.4 + 0.4 * (field(lambda grain_seed: drifting_fbm(canvas, 9, 9, grain_seed), 455) - 0.5)
    canvas.paint(bank, to_ramps(value, SILT_RAMPS, hue, steps=6, substeps=6), normal=normal)
    # Les laisses de l'eau : un liseré de débris clairs (brindilles, coquilles) et des grains de sable.
    grains = bank & (field(lambda grain_seed: noise_2d(canvas, 1, 1, grain_seed), 457) > 0.9)
    canvas.paint(grains, to_ramp(0.2 + 0.5 * value, RAMPS["fen_earth"][2:7], substeps=6))
    # La mousse qui gagne la vase la moins mouillée, par plaques.
    moss = bank & ~grains & (field(lambda grain_seed: drifting_fbm(canvas, 8, 8, grain_seed), 460) > 0.62)
    canvas.paint(moss, to_ramp(0.2 + 0.65 * value, RAMPS["fen_warm"][1:6], substeps=6))
    sheen(canvas, field, value, bank, 456, threshold=0.74)
    # Ni cailloux ni brins dans le fond : posés au même point de chaque carreau, ils dessinaient la grille. Ils sont
    # dans les détails des pleins (bank_details, D20) ; ici, des pousses d'herbe semées par un bruit, sans point fixe.
    shoots = bank & (field(lambda grain_seed: noise_2d(canvas, 1, 1, grain_seed), 459) > 0.95)
    canvas.paint(shoots, RAMPS["fen"][3])
    canvas.paint(shift(shoots, -1, 0) & bank, RAMPS["fen"][5])
    if mask != FULL:
        soft_shadow(canvas, shift(bank, 1, 0) & ~bank)


def bank_details(canvas, labels, side):
    rng = np.random.default_rng(470 + 8 * labels + side)
    where = np.ones((canvas.height_px, canvas.width_px), bool)
    x, y = interior_points(471 + 8 * labels + side, 1, margin=9)[0]
    kind = rng.choice(["root", "stones", "stubble", "puddle"], p=[0.35, 0.35, 0.15, 0.15])
    if kind == "root":
        root(canvas, x - 5, y, where, rng)
        if rng.random() < 0.5:
            root(canvas, x - 3, y + 4, where, rng, length=6)
    elif kind == "stones":
        pebble(canvas, x, y, where, RAMPS["cobble"], size=2, moss=True)
        pebble(canvas, x + 4, y + 2, where, RAMPS["stone"], size=1)
    elif kind == "stubble":
        stubble(canvas, x, y, where, rng)
    else:
        puddle(canvas, x, y, where, width=3.0, height=1.6)


PIECES = (terrain_pieces("marsh_mud", draw_mud, corners=True, details=mud_details)
          + terrain_pieces("marsh_bank", draw_bank, corners=True, details=bank_details))
