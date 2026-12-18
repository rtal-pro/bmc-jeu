"""Les prairies du marais audomarois (lot 2 ; cahier, « La variété des surfaces planes »). Des sols à parité (D20) :
14 carreaux de bord, et 32 pleins dont aucun n'a pour voisin son pareil.

Ce qui les distingue de l'herbe de la côte : plus sombres, plus grasses, plus vertes ; l'ombre tire vers le bleu-vert
de l'eau, la lumière vers le jaune. Ses deux matières sont deux tirages de la même herbe (D15) : la
variété à grande échelle vient des humeurs (des sols voisins posés par taches) et des détails. Les détails des pleins (fleurs,
joncs, une flaque) ne touchent jamais le cadre du carreau : ils changent d'un plein à l'autre, jamais sa jointure.

Les humeurs de la prairie humide (D20, posées par taches par art/maps/soils.py) : la prairie fleurie, la prairie
fauchée, le pré pâturé ; et le talus des remparts, une herbe rase sur la terre qui perce.
"""
import numpy as np
from kit.canvas import grow, noise_2d, shift, to_ramp, to_ramps
from kit.charter import CELL, RAMPS
from kit.terrain import (EDGE, FULL, border_fade, bump_normal, corner_weight, interior_points, mood_cover, stamp,
                         terrain_pieces, varied, varied_points)
from pieces.marsh_mud import pebble
from pieces.opal_ground import drifting_fbm, drifting_noise, soft_shadow

ROUGHNESS = 0.1
FEN_RAMPS = [RAMPS["fen_cool"], RAMPS["fen"], RAMPS["fen_warm"]]
# Une touffe d'herbe grasse : deux pointes claires, le cœur moyen, le pied sombre (écart de valeur par point).
TUFT = {(-1, 0): 0.3, (1, 0): 0.26, (-1, 1): 0.16, (0, 1): 0.2, (1, 1): 0.12, (0, 2): -0.06, (-1, 2): -0.16, (1, 2): -0.18,
        (0, 3): -0.26}
BLADE = {(0, 0): 0.32, (0, 1): 0.14, (0, 2): -0.12, (1, 2): -0.2}
HOLLOW = {(0, 0): -0.3, (-1, 0): -0.2, (1, 0): -0.2, (0, -1): -0.14}
FLOWER_RAMPS = ("buttercup", "forget_me_not", "ragged_robin", "clover_flower")


def spread_points(seed, count, material):
    """Des points semés sur le carreau sans s'aligner : un par case d'une grille fine, au hasard dans sa case. Tirés
    au hasard seuls, trois brins tombent parfois dans la même colonne, et cette colonne revient à chaque case."""
    rng = np.random.default_rng(seed + 1000 * material)
    side = int(np.ceil(np.sqrt(count)))
    step = CELL / side
    slots = rng.permutation(side * side)[:count]
    return [(int((slot % side + rng.random()) * step) % CELL, int((slot // side + rng.random()) * step) % CELL) for slot in slots]


def tufted_value(canvas, field, material, base, tuft_count, blade_count, hollow_count, seed):
    """La valeur d'une herbe : de larges bosses, du grain, puis des touffes, des brins et des creux semés (repliés sur
    le carreau, ils se raccordent d'un carreau à l'autre). Rend la valeur et la teinte de chaque point."""
    swell = field(lambda grain_seed: drifting_fbm(canvas, 16, 16, grain_seed), seed)
    value = base + 0.1 * swell + 0.12 * (field(lambda grain_seed: drifting_fbm(canvas, 4, 4, grain_seed), seed + 1) - 0.5)
    # Une tache de teinte du fond reviendrait à chaque case (le fond est le même partout) : elle reste faible ; ce
    # sont les touffes qui portent chacune leur teinte.
    hue = 0.5 + 0.12 * (field(lambda grain_seed: drifting_fbm(canvas, 10, 10, grain_seed), seed + 2) - 0.5) + 0.06 * (swell - 0.5)
    rng = np.random.default_rng(seed + 3 + material)
    for shape, count, offset in ((TUFT, tuft_count, 4), (BLADE, blade_count, 5), (HOLLOW, hollow_count, 6)):
        for x, y in spread_points(seed + offset, count, material):
            tuft_hue = rng.uniform(-0.35, 0.35)
            for (dx, dy), spot in stamp(canvas, x, y, shape).items():
                value = value + shape[(dx, dy)] * spot
                if shape is not HOLLOW:
                    hue = hue + tuft_hue * spot
    return value, hue


def rush_clump(canvas, x, y, where, height=8):
    """Une touffe de joncs : cinq tiges raides en éventail, bleu-vert, claires du côté du soleil, la pointe pâle ;
    l'ombre au pied ; une grappe brune sur une tige."""
    cool, rush, warm = RAMPS["fen_cool"], RAMPS["rush"], RAMPS["fen_warm"]
    for spot in stamp(canvas, x, y + 1, [(-2, 0), (-1, 0), (0, 0), (1, 0), (2, 0), (3, 0)]).values():
        canvas.paint(spot & where, rush[1])                                       # l'ombre au pied
    for stem, (dx, lean, stem_height) in enumerate(((0, 0, height), (-1, -1, height - 2), (1, 1, height - 1),
                                                    (2, 2, height - 3), (-2, -2, height - 4))):
        for step in range(stem_height):
            column = x + dx + (lean if step >= stem_height * 2 // 3 else 0)
            tone = cool[min(len(cool) - 1, 2 + step * 5 // stem_height)] if stem != 1 else rush[2 + step * 3 // stem_height]
            if step == stem_height - 1:
                tone = warm[6] if stem % 2 else cool[-1]                          # la pointe au soleil
            for spot in stamp(canvas, column, y - step, [(0, 0)]).values():
                canvas.paint(spot & where, tone, normal=(-0.4, -0.2, 1.0), height=1 + step / 2)
    for (dx, dy), spot in stamp(canvas, x + 2, y - height + 3, [(0, 0), (1, 0), (1, 1)]).items():
        canvas.paint(spot & where, RAMPS["earth"][2 + 2 * (dy == 0)])


def grass_clump(canvas, x, y, where, rng, size=4):
    """Une touffe d'herbe grasse en relief : des brins en V autour d'un point, le dessus au soleil (chaud et clair),
    le pied dans l'ombre (bleu-vert)."""
    fen, warm, cool = RAMPS["fen"], RAMPS["fen_warm"], RAMPS["fen_cool"]
    for spot in stamp(canvas, x, y + 2, [(dx, 0) for dx in range(-size // 2, size // 2 + 1)]).values():
        canvas.paint(spot & where, cool[1])
    for blade in range(size + 2):
        bx, top = x + int(rng.integers(-size // 2, size // 2 + 1)), int(rng.integers(2, 5))
        lean = int(rng.choice([-1, 0, 1]))
        for step in range(top):
            tone = [cool[2], fen[3], fen[4], warm[5]][min(3, step * 4 // top + (step == top - 1))]
            for spot in stamp(canvas, bx + (lean if step == top - 1 else 0), y + 1 - step, [(0, 0)]).values():
                canvas.paint(spot & where, tone, normal=(-0.3, -0.5, 1.0), height=1 + step / 2)


def meadow_drawer(seed, ramps, base, counts, contrast=0.7, mood=False, overlay=None, shades=4, weights=None):
    """La recette d'une herbe du marais. `counts` : touffes, brins, creux semés au fond. `mood` : une humeur de la
    prairie humide (D20) : sans liseré ni ombre, le bord brouillé point par point, elle se fond dans la prairie posée
    dessous ; `weights` est alors la graine des poids de coins de cette prairie. `overlay(canvas, grass, field, value,
    material)` peint ce qui distingue l'herbe (fleurs, foin, terre nue)."""
    tufts, blades, hollows = counts

    def draw(canvas, mask, material):
        inside, _, _ = corner_weight(canvas, mask, ROUGHNESS, seed=weights or seed)
        if mood:
            grass = mood_cover(canvas, inside, seed + 1)
            rim = np.zeros_like(grass)
        else:
            blade_tips = drifting_noise(canvas, 2.5, 8, seed + 1) > 0.5
            grass = inside > EDGE - 0.08 * blade_tips * border_fade(canvas)
            rim = grass & grow(~grass) if mask != FULL else np.zeros_like(grass)
        field = lambda make, field_seed: varied(canvas, make, field_seed, material)
        # Le fond calme : une herbe où seuls de petits brins à bas contraste se devinent (le contraste fort est aux
        # détails, qui changent d'un plein à l'autre : la case ne se répète pas).
        value, hue = tufted_value(canvas, field, material, base, tufts, blades, hollows, seed + 9)
        value = base + contrast * (value - base) - 0.28 * rim
        normal = bump_normal(value, 1.6)
        canvas.paint(grass, to_ramps(value, ramps, hue, steps=shades, substeps=shades), normal=normal)
        if overlay:
            overlay(canvas, grass & ~rim, field, value, material)
        for x, y in varied_points(seed + 20, 3, material):              # la rosée : des points de pleine lumière
            for spot in stamp(canvas, x, y, [(0, 0)]).values():
                canvas.paint(spot & grass & ~rim, RAMPS["fen"][-2])
        if mask != FULL and not mood:
            soft_shadow(canvas, (shift(grass, 1, 0) | shift(grass, 2, 1)) & ~grass)
    return draw


def speckles(canvas, field, seed, share):
    """Des points semés un à un (un bruit point par point) : `share` est leur part du carreau."""
    return field(lambda grain_seed: noise_2d(canvas, 1, 1, grain_seed), seed) > 1 - share


def flower_specks(canvas, grass, field, value, material):
    """La prairie fleurie de loin : des points de boutons d'or, de myosotis, de lychnis et de trèfle, chacun avec son
    ombre d'un point dessous."""
    specks = grass & speckles(canvas, field, 350, 0.06)
    pick = field(lambda grain_seed: noise_2d(canvas, 1, 1, grain_seed), 351)
    for index, ramp_name in enumerate(FLOWER_RAMPS):
        chosen = specks & (pick >= index / len(FLOWER_RAMPS)) & (pick < (index + 1) / len(FLOWER_RAMPS))
        ramp = RAMPS[ramp_name]
        canvas.paint(shift(chosen, 1, 0) & grass & ~specks, RAMPS["fen"][2])
        canvas.paint(chosen, to_ramp(0.5 + 0.5 * value, ramp[1:]), height=2)


def hay_specks(canvas, grass, field, value, material):
    """La prairie fauchée : des brins de foin couchés, paille claire, et le chaume ras plus jaune."""
    hay = grass & speckles(canvas, field, 370, 0.1)
    canvas.paint(hay, to_ramp(0.25 + 0.7 * value, RAMPS["straw"], substeps=5), height=1)
    tails = shift(hay, 0, 1) & grass & ~hay & speckles(canvas, field, 371, 0.5)
    canvas.paint(tails, to_ramp(0.15 + 0.6 * value, RAMPS["straw"], substeps=5))


def grazed_ground(canvas, grass, field, value, material):
    """Le pré pâturé : la terre qui perce l'herbe piétinée, par petits points (les plaques de terre nue sont dans
    les détails, qui changent d'une case à l'autre), et le trèfle blanc ras."""
    bare = grass & (field(lambda grain_seed: drifting_noise(canvas, 2, 1, grain_seed), 390) > 1 - TRAMPLED)
    canvas.paint(bare, to_ramp(0.2 + 0.6 * value, RAMPS["fen_earth"][1:6], substeps=5))
    clover = grass & ~bare & speckles(canvas, field, 391, 0.015)
    canvas.paint(clover, to_ramp(value, RAMPS["clover_flower"]), height=2)


def bank_slope(canvas, grass, field, value, material):
    """Le talus des remparts : la terre qui perce l'herbe rase, par petits points comme le pré pâturé, et les éclats
    de pierre tombés du mur."""
    bare = grass & (field(lambda grain_seed: drifting_noise(canvas, 2, 1, grain_seed), 395) > 1 - TRAMPLED)
    canvas.paint(bare, to_ramp(0.2 + 0.5 * value, RAMPS["earth"][:5], substeps=5))
    chips = grass & speckles(canvas, field, 396, 0.022)
    canvas.paint(chips, to_ramp(0.4 + 0.5 * value, RAMPS["sandstone"][3:], substeps=4), height=1)
    canvas.paint(shift(chips, 1, 0) & grass & ~chips & ~bare, RAMPS["fen_warm"][1])


TRAMPLED = 0.12                        # la part de l'herbe du pré pâturé et du talus où perce la terre
MEADOW_SEED = 301                      # la graine de la prairie humide, et des poids de coins de ses humeurs
draw_meadow = meadow_drawer(MEADOW_SEED, FEN_RAMPS, 0.44, (30, 9, 12))


def flower(canvas, x, y, ramp_name, where):
    """Une fleur de cinq points : le cœur clair, les pétales, l'ombre au pied."""
    ramp = RAMPS[ramp_name]
    petals = {(0, 0): -1, (-1, 0): -2, (1, 0): -2, (0, -1): -1, (0, 1): -3}
    for (dx, dy), spot in stamp(canvas, x, y, petals).items():
        canvas.paint(spot & where, ramp[len(ramp) + petals[(dx, dy)]], normal=(0.0, 0.0, 1.0), height=2)
    for spot in stamp(canvas, x + 1, y + 1, [(0, 0)]).values():
        canvas.paint(spot & where, RAMPS["fen"][1])


def meadow_details(canvas, labels, side):
    """Les détails d'un plein de prairie humide, tirés pour (k, p) : des touffes en relief, parfois des joncs, parfois
    une ou deux fleurs (les fleurs nombreuses sont celles de la prairie fleurie)."""
    rng = np.random.default_rng(330 + 8 * labels + side)
    where = np.ones((canvas.height_px, canvas.width_px), bool)
    points = interior_points(331 + 8 * labels + side, 4)
    for x, y in points[:2 + rng.integers(0, 3)]:
        grass_clump(canvas, x, y, where, rng, size=int(rng.integers(3, 6)))
    extra = rng.choice(["rush", "buttercup", "forget_me_not", "ragged_robin", "none"], p=[0.3, 0.2, 0.15, 0.1, 0.25])
    x, y = interior_points(332 + 8 * labels + side, 1, margin=8)[0]
    if extra == "rush":
        rush_clump(canvas, x, y + 3, where)
    elif extra != "none":
        for offset_x, offset_y in [(0, 0), (3, 1)][:1 + rng.integers(0, 2)]:
            flower(canvas, x + offset_x, y + offset_y, extra, where)


def scattered_flowers(canvas, x, y, where, rng, count):
    """Un bouquet de fleurs des prés de une ou deux sortes, serrées autour d'un point."""
    kinds = rng.choice(FLOWER_RAMPS, size=2, replace=False)
    for index in range(count):
        flower(canvas, x + int(rng.integers(-4, 5)), y + int(rng.integers(-3, 4)), kinds[index % 2], where)


def flowers_details(canvas, labels, side):
    rng = np.random.default_rng(340 + 8 * labels + side)
    where = np.ones((canvas.height_px, canvas.width_px), bool)
    points = interior_points(341 + 8 * labels + side, 3)
    for x, y in points[:1 + rng.integers(0, 2)]:
        grass_clump(canvas, x, y, where, rng, size=int(rng.integers(3, 5)))
    x, y = interior_points(342 + 8 * labels + side, 1, margin=9)[0]
    scattered_flowers(canvas, x, y, where, rng, int(rng.integers(3, 7)))


def windrow(canvas, x, y, where, rng):
    """Un andain de foin : un boudin de paille posé sur l'herbe, le dessus au soleil, l'ombre dessous."""
    length = int(rng.integers(8, 13))
    dx, dy = canvas.xs + 0.5 - x, canvas.ys + 0.5 - y
    body = (dx / (length / 2)) ** 2 + (dy / 2.2) ** 2 + 0.25 * (noise_2d(canvas, 1, 1, 361) - 0.5) <= 1
    canvas.paint(shift(body, 1, 0) & ~body & where, RAMPS["fen_cool"][1])
    light = np.clip(0.75 - 0.18 * dy - 0.05 * dx + 0.3 * (noise_2d(canvas, 1, 1, 362) - 0.5), 0, 1)
    canvas.paint(body & where, to_ramp(light, RAMPS["straw"], substeps=4), normal=(0.0, -0.4, 1.0), height=3)


def mown_details(canvas, labels, side):
    rng = np.random.default_rng(360 + 8 * labels + side)
    where = np.ones((canvas.height_px, canvas.width_px), bool)
    x, y = interior_points(361 + 8 * labels + side, 1, margin=10)[0]
    kind = rng.choice(["windrow", "clump", "flowers"], p=[0.5, 0.3, 0.2])
    if kind == "windrow":
        windrow(canvas, x, y, where, rng)
    elif kind == "clump":
        grass_clump(canvas, x, y, where, rng, size=5)
    else:
        scattered_flowers(canvas, x, y, where, rng, 4)


def cow_pat(canvas, x, y, where):
    """Une bouse séchée : une galette ronde, sa croûte claire au soleil, le creux sombre au milieu."""
    dx, dy = canvas.xs + 0.5 - x, canvas.ys + 0.5 - y
    radius = np.hypot(dx / 3.6, dy / 2.6)
    pat = radius <= 1
    canvas.paint(shift(pat, 1, 1) & ~pat & where, RAMPS["fen_cool"][1])
    light = np.clip(0.55 - 0.25 * (dx + dy) / 3 - 0.35 * (radius < 0.45), 0, 1)
    canvas.paint(pat & where, to_ramp(light, RAMPS["mud"][1:7], substeps=3), normal=(0.0, 0.0, 1.0), height=1)


def thistle(canvas, x, y, where):
    """Un chardon : une rosette de feuilles piquantes bleu-vert, la tige, la tête violette."""
    for (dx, dy), spot in stamp(canvas, x, y + 2, [(-3, 0), (-2, -1), (-1, 0), (0, -1), (1, 0), (2, -1), (3, 0),
                                                   (-2, 1), (2, 1), (0, 1)]).items():
        canvas.paint(spot & where, RAMPS["fen_cool"][3 + (dy < 0) + (dx < 0)])
    for step in range(4):
        for spot in stamp(canvas, x, y + 1 - step, [(0, 0)]).values():
            canvas.paint(spot & where, RAMPS["fen_cool"][4], height=2 + step)
    for (dx, dy), spot in stamp(canvas, x, y - 4, [(-1, 0), (0, 0), (1, 0), (0, -1), (-1, -1), (1, -1)]).items():
        canvas.paint(spot & where, RAMPS["thrift"][1 + (dy < 0) + (dx < 0)], height=6)


def molehill(canvas, x, y, where):
    """Une taupinière : un dôme de terre fraîche et noire, éclairé au nord-ouest, émietté au bord."""
    dx, dy = canvas.xs + 0.5 - x, canvas.ys + 0.5 - y
    radius = np.hypot(dx / 4, dy / 3) + 0.2 * (noise_2d(canvas, 1, 1, 383) - 0.5)
    hill = radius <= 1
    light = np.clip(0.6 - 0.18 * (dx + 1.4 * dy) / 3 - 0.2 * radius, 0, 1)
    canvas.paint(hill & where, to_ramp(light, RAMPS["fen_earth"][:6], substeps=4), normal=(0.0, -0.3, 1.0), height=3)


def pasture_details(canvas, labels, side):
    rng = np.random.default_rng(380 + 8 * labels + side)
    where = np.ones((canvas.height_px, canvas.width_px), bool)
    x, y = interior_points(381 + 8 * labels + side, 1, margin=9)[0]
    kind = rng.choice(["cow_pat", "hooves", "thistle", "molehill", "clump"], p=[0.25, 0.2, 0.2, 0.15, 0.2])
    if kind == "cow_pat":
        cow_pat(canvas, x, y, where)
    elif kind == "hooves":
        for step_x, step_y in ((0, 0), (4, 3), (-2, 5)):
            for (dx, dy), spot in stamp(canvas, x + step_x, y + step_y, [(0, 0), (1, 0), (0, 1), (2, 1)]).items():
                canvas.paint(spot & where, RAMPS["mud"][2 + (dy == 0)])
    elif kind == "thistle":
        thistle(canvas, x, y, where)
    elif kind == "molehill":
        molehill(canvas, x, y, where)
    else:
        grass_clump(canvas, x, y, where, rng, size=3)


def rampart_bank_details(canvas, labels, side):
    rng = np.random.default_rng(395 + 8 * labels + side)
    where = np.ones((canvas.height_px, canvas.width_px), bool)
    x, y = interior_points(396 + 8 * labels + side, 1, margin=9)[0]
    kind = rng.choice(["stones", "clump", "brick"], p=[0.4, 0.35, 0.25])
    if kind == "stones":
        pebble(canvas, x, y, where, RAMPS["sandstone"], size=2, moss=True)
        pebble(canvas, x + 4, y + 2, where, RAMPS["cobble"], size=1)
    elif kind == "clump":
        grass_clump(canvas, x, y, where, rng, size=4)
    else:                                                # une brique tombée du parapet
        for (dx, dy), spot in stamp(canvas, x, y, [(ox, oy) for ox in range(5) for oy in range(2)]).items():
            canvas.paint(spot & where, RAMPS["brick"][4 - dy - (dx == 4)], normal=(0.0, -0.3, 1.0), height=2)


PIECES = (terrain_pieces("marsh_meadow", draw_meadow, corners=True, details=meadow_details)
          + terrain_pieces("marsh_meadow_flowers", meadow_drawer(341, [RAMPS["fen"], RAMPS["fen_warm"], RAMPS["fen_warm"]],
                                                                 0.48, (26, 9, 10), mood=True, overlay=flower_specks, weights=MEADOW_SEED),
                           corners=True, details=flowers_details, mood_of="marsh_meadow")
          + terrain_pieces("marsh_meadow_mown", meadow_drawer(363, [RAMPS["fen"], RAMPS["fen_warm"], RAMPS["fen_warm"]],
                                                              0.56, (8, 24, 6), contrast=0.65, mood=True, overlay=hay_specks,
                                                              shades=6, weights=MEADOW_SEED),
                           corners=True, details=mown_details, mood_of="marsh_meadow")
          + terrain_pieces("marsh_pasture", meadow_drawer(385, FEN_RAMPS, 0.42, (18, 14, 16), contrast=0.75, mood=True,
                                                          overlay=grazed_ground, weights=MEADOW_SEED),
                           corners=True, details=pasture_details, mood_of="marsh_meadow")
          + terrain_pieces("marsh_rampart_bank", meadow_drawer(397, [RAMPS["fen_warm"], RAMPS["fen_warm"], RAMPS["fen"]],
                                                               0.5, (14, 18, 10), contrast=0.8, overlay=bank_slope),
                           corners=True, details=rampart_bank_details))
