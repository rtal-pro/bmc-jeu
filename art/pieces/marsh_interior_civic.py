"""Les meubles des lieux publics du marais (lot 6, D31), en cinq fichiers d'une main (la règle des 600 lignes) : ici
les outils communs et la mairie du rez-de-chaussée (l'accueil, les bureaux, les casiers) ; dans
marsh_interior_civic_2.py l'étage de la mairie (le conseil, les archives) ; dans _3 l'école ; dans _4 la chapelle ;
dans _5 l'estaminet. Mêmes règles que pieces/interior_furniture.py : l'emprise est la rangée du bas de l'image, ce qui dépasse
se dessine devant le mur du fond, jamais en miroir (la lumière peinte vient du nord-ouest). Un objet « mural » est
posé sur la rangée du mur (interior_room.wall_hung) ; le mur neuf monte à 2,5 cases (conception du lot 6) : son bas est
entre 0,55 et 0,75 case du haut de la rangée.
"""
import numpy as np
from kit.canvas import darken, fbm, noise_2d, outline, shift, to_ramp, to_ramps
from kit.charter import RAMPS
from kit.finish import finish
from kit.furniture import block, legs, standing, wood
from kit.house_parts import FACADE_NORMAL, LETTERS, UP, box, dot
from pieces import Piece
from pieces.interior_furniture import foot_of, opaque
from pieces.interior_room import wall_hung

DARK_WOODS = ("wood", "oak")                  # le chêne foncé des meubles de la mairie
TRICOLOUR = ("boat_blue", "whitewash", "pack_red")
BRASS = ("oilskin", "buttercup")
WARM_LIGHT = np.array([255.0, 214.0, 120.0])
# Les lettres et les chiffres de 5 points : ceux de la plaque de la façade (house_parts.LETTERS), et ceux qui manquent.
GLYPHS = dict(LETTERS, **{
    "0": ["XXX", "X.X", "X.X", "X.X", "XXX"], "1": [".X", "XX", ".X", ".X", ".X"], "2": ["XX.", "..X", ".X.", "X..", "XXX"],
    "3": ["XX.", "..X", ".X.", "..X", "XX."], "4": ["X.X", "X.X", "XXX", "..X", "..X"], "5": ["XXX", "X..", "XX.", "..X", "XX."],
    "6": [".XX", "X..", "XXX", "X.X", "XXX"], "7": ["XXX", "..X", ".X.", ".X.", ".X."], "8": ["XXX", "X.X", "XXX", "X.X", "XXX"],
    "9": ["XXX", "X.X", "XXX", "..X", "XX."], "+": ["...", ".X.", "XXX", ".X.", "..."], "=": ["...", "XXX", "...", "XXX", "..."],
    "C": [".XX", "X..", "X..", "X..", ".XX"], "F": ["XXX", "X..", "XX.", "X..", "X.."], "N": ["X..X", "XX.X", "X.XX", "X..X", "X..X"],
    "S": [".XX", "X..", ".X.", "..X", "XX."], "V": ["X.X", "X.X", "X.X", "X.X", ".X."], "B": ["XX.", "X.X", "XX.", "X.X", "XX."],
    "L": ["X..", "X..", "X..", "X..", "XXX"], "U": ["X.X", "X.X", "X.X", "X.X", "XXX"], "O": [".X.", "X.X", "X.X", "X.X", ".X."],
    "T": ["XXX", ".X.", ".X.", ".X.", ".X."], "H": ["X.X", "X.X", "XXX", "X.X", "X.X"], "P": ["XX.", "X.X", "XX.", "X..", "X.."],
    "X": ["X.X", "X.X", ".X.", "X.X", "X.X"], "D": ["XX.", "X.X", "X.X", "X.X", "XX."],
})


# ---------------------------------------------------------------- les outils communs


def ellipse(canvas, cx, cy, rx, ry):
    return ((canvas.xs + 0.5 - cx) / rx) ** 2 + ((canvas.ys + 0.5 - cy) / ry) ** 2 < 1


def span(canvas, centre, half):
    """De -1 (bord gauche) à 1 (bord droit) d'un volume rond centré en x sur `centre`."""
    return np.clip((canvas.xs + 0.5 - centre) / max(half, 0.5), -1, 1)


def rounded(position, base=0.55, spread=0.3):
    """Le ton d'un volume rond éclairé du nord-ouest : le reflet à gauche du milieu, l'ombre propre au bord droit."""
    return base - spread * position + 0.22 * np.exp(-((position + 0.42) / 0.22) ** 2) - 0.08 * (position > 0.75)


def round_normal(position):
    """La normale d'un cylindre debout tourné vers le sud, de -1 (ouest) à 1 (est)."""
    return np.stack([position, np.sqrt(np.clip(1 - position ** 2, 0.05, 1)), np.full(np.shape(position), 0.3)], -1)


def shaded(canvas, mask, value, ramps, normal, height, hue=0.4, steps=4):
    """Peint `mask` sur une rampe nommée, ou plusieurs mêlées par `hue` (de 0, la première, à 1, la dernière)."""
    names = (ramps,) if isinstance(ramps, str) else ramps
    value = np.broadcast_to(np.asarray(value, float), canvas.xs.shape)
    if len(names) == 1:
        colours = to_ramp(value, RAMPS[names[0]], substeps=5)
    else:
        colours = to_ramps(value, [RAMPS[name] for name in names], hue, steps=steps, substeps=5)
    canvas.paint(mask, colours, normal=normal, height=height)


def segment(canvas, x0, y0, x1, y1, half_width=0.6):
    """Les points à moins de `half_width` du segment, et leur position le long du segment (0 au départ, 1 au bout)."""
    px, py, dx, dy = canvas.xs + 0.5 - x0, canvas.ys + 0.5 - y0, x1 - x0, y1 - y0
    along = np.clip((px * dx + py * dy) / max(dx * dx + dy * dy, 1e-6), 0, 1)
    return np.hypot(px - along * dx, py - along * dy) < half_width, along


def cast_shadow(canvas, mask, onto, dy=1, dx=1):
    """L'ombre portée d'un objet sur ce qui le porte, vers le sud-est (la lumière vient du nord-ouest)."""
    darken(canvas, shift(mask, dy, dx) & onto & ~mask)


def warm_light(canvas, cx, cy, radius, strength=0.5):
    """La lueur d'une flamme ou d'une lampe sur ce qui l'entoure : les points déjà peints tirent vers le jaune chaud."""
    weight = strength * np.clip(1 - np.hypot(canvas.xs + 0.5 - cx, canvas.ys + 0.5 - cy) / radius, 0, 1) ** 1.5
    lit = opaque(canvas) & (weight > 0)
    rgb = canvas.rgba[..., :3].astype(float)
    rgb = rgb + (WARM_LIGHT - rgb) * weight[..., None] * 0.7
    canvas.rgba[lit, :3] = np.round(np.clip(rgb[lit], 0, 255)).astype(np.uint8)


def flame(canvas, x, base_y, tall=4):
    """Une flamme de bougie, d'un ou deux points de large : la pointe orangée, l'or, le cœur blanc. Sans relief ni
    cerne (la rendre au masque de outline)."""
    lamp = RAMPS["lamp"]
    mask = np.zeros(canvas.xs.shape, bool)
    for rise in range(tall):
        colour = lamp[min(4, 4 - (rise * 4) // tall + (rise == 0))] if rise else lamp[3]
        dot(canvas, x, base_y - rise, colour if rise < tall - 1 else lamp[1])
        mask |= box(canvas, x, base_y - rise, x, base_y - rise)
    if tall >= 4:
        for side in (-1, 1):
            dot(canvas, x + side, base_y - 1, lamp[2])
            mask |= box(canvas, x + side, base_y - 1, x + side, base_y - 1)
    dot(canvas, x, base_y - 1, lamp[4])
    return mask


def write(canvas, text, left, top, colour, step=1):
    """Des lettres de 5 points (GLYPHS) ; rend le masque de ce qui est écrit."""
    mask = np.zeros(canvas.xs.shape, bool)
    for letter in text:
        if letter == " ":
            left += 2
            continue
        rows = GLYPHS[letter]
        for row, line in enumerate(rows):
            for column, mark in enumerate(line):
                if mark == "X":
                    mask |= box(canvas, left + column, top + row, left + column, top + row)
        left += len(rows[0]) + step
    canvas.paint(mask, colour)
    return mask


def paper(canvas, mask, value, seed, height, normal=UP, ramps=("whitewash", "linen"), hue=0.3):
    """Une feuille, à peine grenue."""
    shaded(canvas, mask, value + 0.05 * (noise_2d(canvas, 1, 1, seed) - 0.5), ramps, normal, height, hue)


def scribble(canvas, mask, seed, ink="tar", tone=1, every=2, phase=0, density=0.55):
    """Des lignes d'écriture dans `mask`, une ligne de points sur `every`, coupées en mots."""
    words = noise_2d(canvas, 2.5, 1, seed) > 1 - density
    canvas.paint(mask & ((canvas.ys - phase) % every == 0) & words, RAMPS[ink][tone])


def inkwell(canvas, cx, bottom, foot):
    """Un encrier de verre carré, l'encre noire-bleue dedans, son col de laiton et le reflet de la vitre."""
    body = box(canvas, cx - 2, bottom - 4, cx + 2, bottom)
    shaded(canvas, body, 0.5 - 0.3 * span(canvas, cx + 0.5, 2.5), ("glass", "navy_wool"), FACADE_NORMAL, standing(canvas, foot), 0.5)
    canvas.paint(box(canvas, cx - 2, bottom - 4, cx + 2, bottom - 4), RAMPS["glass"][4], normal=UP)
    collar = box(canvas, cx - 1, bottom - 6, cx + 1, bottom - 5)
    shaded(canvas, collar, 0.8 - 0.4 * span(canvas, cx + 0.5, 1.5), BRASS, FACADE_NORMAL, standing(canvas, foot))
    dot(canvas, cx - 2, bottom - 3, RAMPS["glass"][5])
    dot(canvas, cx - 2, bottom - 2, RAMPS["glass"][4])
    return body | collar


def quill(canvas, x0, y0, x1, y1, foot):
    """Une plume d'oie plantée en (x0, y0), sa pointe en (x1, y1) : le tuyau, les barbes qui s'élargissent."""
    shaft, along = segment(canvas, x0, y0, x1, y1, 0.55)
    vane, along_vane = segment(canvas, x0 + (x1 - x0) * 0.25, y0 + (y1 - y0) * 0.25 - 1, x1, y1, 2.0)
    vane &= (along_vane > 0.05) & ~shaft
    shaded(canvas, vane, 0.75 + 0.2 * (canvas.xs + 0.5 < x0 + (x1 - x0) * along_vane) - 0.15 * (noise_2d(canvas, 1, 1, 77) > 0.7),
           ("whitewash", "chalk_warm"), FACADE_NORMAL, standing(canvas, foot), 0.3)
    shaded(canvas, shaft, 0.55 + 0.35 * along, "chalk_warm", FACADE_NORMAL, standing(canvas, foot))
    return vane | shaft


def chair_from_behind(canvas, x0, x1, top, seat_y, seed, foot, pad="pack_red"):
    """Une chaise vue de dos : le dos du dossier garni, la ceinture de l'assise, les deux pieds arrière."""
    back = chair_back(canvas, x0, x1, top, seat_y, seed, foot, pad, tufted=False)
    apron = box(canvas, x0, seat_y + 1, x1, seat_y + 3)
    wood(canvas, apron, 0.5 - 0.25 * (canvas.xs - x0) / max(x1 - x0, 1) - 0.12 * (canvas.ys > seat_y + 2), seed + 2, FACADE_NORMAL, standing(canvas, foot), True, DARK_WOODS)
    return back | apron | legs(canvas, (x0, x1 - 1), seat_y + 4, foot, seed + 3)


def chair_back(canvas, x0, x1, top, bottom, seed, foot, pad="pack_red", ramps=DARK_WOODS, tufted=True):
    """Le dossier d'une chaise vu de face, ou de dos : deux montants à pommeau, la traverse cintrée, et un cuir
    capitonné clouté de laiton (`pad` ; tendu, sans capitons, vu de dos), ou des barreaux (`pad` vide)."""
    height = standing(canvas, foot)
    across = (canvas.xs - x0) / max(x1 - x0, 1)
    frame = box(canvas, x0, top, x0 + 1, bottom) | box(canvas, x1 - 1, top, x1, bottom) | box(canvas, x0, top + 1, x1, top + 2)
    frame |= box(canvas, x0 + 2, top, x1 - 2, top) & (np.abs(canvas.xs + 0.5 - (x0 + x1 + 1) / 2) < (x1 - x0) / 2 - 1)
    wood(canvas, frame, 0.62 - 0.3 * across - 0.12 * (canvas.ys > top + 1), seed, FACADE_NORMAL, height, False, ramps)
    for knob_x in (x0, x1 - 1):
        canvas.paint(box(canvas, knob_x, top - 1, knob_x + 1, top - 1), to_ramp(0.8 - 0.4 * (knob_x > x0), RAMPS["oak"]))
    inner = box(canvas, x0 + 2, top + 3, x1 - 2, bottom)
    if pad:
        tuft = ((canvas.xs - x0) % 4 == 2) & ((canvas.ys - top) % 4 == 1) & tufted
        down = (canvas.ys - top - 3) / max(bottom - top - 3, 1)
        shaded(canvas, inner, 0.68 - 0.32 * across - 0.25 * down - 0.22 * tuft + 0.08 * (canvas.ys == top + 3), pad, FACADE_NORMAL, height)
        studs = inner & ((canvas.ys == top + 3) | (canvas.xs == x0 + 2) | (canvas.xs == x1 - 2)) & ((canvas.xs + canvas.ys) % 2 == 0)
        canvas.paint(studs, to_ramp(0.85 - 0.3 * across, RAMPS["buttercup"]))
    else:
        bars = inner & ((canvas.xs - x0) % 4 == 3) & (canvas.ys > top + 4)
        wood(canvas, bars | box(canvas, x0 + 2, top + 5, x1 - 2, top + 6), 0.5 - 0.25 * across, seed + 1, FACADE_NORMAL, height, False, ramps)
    return frame | inner


def raised_panels(canvas, x0, x1, top, bottom, count, seed, height, ramps=DARK_WOODS, value=0.42):
    """Des panneaux à plate-bande sur une façade : la gorge sombre, le chanfrein clair en haut et à gauche, sombre
    en bas et à droite, la table du panneau bombée au jour."""
    width = (x1 - x0 + 1) / count
    fields = np.zeros(canvas.xs.shape, bool)
    for index in range(count):
        left, right = round(x0 + index * width) + 2, round(x0 + (index + 1) * width) - 3
        outer, field = box(canvas, left, top, right, bottom), box(canvas, left + 2, top + 2, right - 2, bottom - 2)
        across = (canvas.xs - left) / max(right - left, 1)
        wood(canvas, field, value + 0.1 - 0.12 * across + 0.06 * (canvas.ys < (top + bottom) / 2), seed + index, FACADE_NORMAL, height, True, ramps)
        for part, tone in ((box(canvas, left, top, left + 1, bottom), 0.55), (box(canvas, right - 1, top, right, bottom), 0.22),
                           (box(canvas, left, top, right, top + 1), 0.68), (box(canvas, left, bottom - 1, right, bottom), 0.18)):
            canvas.paint(part & ~field, to_ramp(tone - 0.1 * across + 0.04 * (noise_2d(canvas, 1, 1, seed) - 0.5), RAMPS[ramps[1]]))
        canvas.paint(box(canvas, left - 1, top - 1, right + 1, top - 1) | box(canvas, left - 1, top - 1, left - 1, bottom + 1), RAMPS[ramps[0]][1])
        canvas.paint(box(canvas, left - 1, bottom + 1, right + 1, bottom + 1) | box(canvas, right + 1, top - 1, right + 1, bottom + 1), RAMPS["oak"][3])
        fields |= outer
    return fields


def cockade(canvas, cx, cy, radius):
    """La cocarde tricolore : le bleu au cœur, le blanc, le rouge au bord, plissée en rayons."""
    distance = np.hypot(canvas.xs + 0.5 - cx, canvas.ys + 0.5 - cy) / radius
    pleat = 0.12 * (np.sin(np.arctan2(canvas.ys + 0.5 - cy, canvas.xs + 0.5 - cx) * 8) > 0)
    light = 0.6 - 0.25 * (canvas.xs + canvas.ys + 1 - cx - cy) / radius + pleat
    rings = ((distance < 0.36), (distance >= 0.36) & (distance < 0.68), (distance >= 0.68) & (distance < 1))
    for ring, ramp in zip(rings, TRICOLOUR):
        shaded(canvas, ring, light + 0.15 * (ramp == "whitewash"), ramp, FACADE_NORMAL, None)
    return distance < 1


# ---------------------------------------------------------------- la mairie, le rez-de-chaussée


def reception_desk(canvas):
    """Le bureau d'accueil : façade à trois panneaux et sa cocarde, le grand registre ouvert et son signet rouge, le
    porte-tampons et le tampon encreur, l'encrier et son porte-plume, la pile des formulaires tamponnés."""
    foot = foot_of(canvas)
    height = standing(canvas, foot)
    chair_back(canvas, 40, 55, 15, 34, 2010, foot)
    desk = block(canvas, 1, 30, 94, foot, 10, 2011, ramps=DARK_WOODS, front=0.36, lid=0.7)
    top_face = box(canvas, 1, 30, 94, 39)
    raised_panels(canvas, 3, 92, 44, foot - 5, 3, 2018, height)
    canvas.paint(box(canvas, 1, 41, 94, 41), to_ramp(0.75 - 0.2 * (canvas.xs / 94), RAMPS["oak"]))                 # la moulure
    canvas.paint(box(canvas, 1, 42, 94, 42), RAMPS["wood"][1])
    canvas.paint(box(canvas, 1, foot - 2, 94, foot), to_ramp(0.22 - 0.1 * (canvas.xs / 94), RAMPS["oak"]))          # la plinthe
    cockade(canvas, 47.5, 52, 5.5)
    rack = box(canvas, 2, 31, 19, 36)                                                     # le porte-tampons
    wood(canvas, rack, 0.66 - 0.3 * (canvas.ys > 32), 2012, UP, foot - 31)
    things = rack.copy()
    for index, (stamp_x, knob) in enumerate(((3, "pack_red"), (9, "navy_wool"), (15, "shutter_green"))):
        base = box(canvas, stamp_x, 30, stamp_x + 3, 32)
        shaded(canvas, base, 0.8 - 0.4 * span(canvas, stamp_x + 2, 2), BRASS, FACADE_NORMAL, height)
        neck = box(canvas, stamp_x + 1, 25 - index % 2, stamp_x + 2, 29)
        wood(canvas, neck, 0.7 - 0.3 * (canvas.xs > stamp_x + 1), 2013 + index, FACADE_NORMAL, height, False)
        ball = ellipse(canvas, stamp_x + 2, 23 - index % 2, 2.4, 2.1)
        shaded(canvas, ball, 0.8 - 0.5 * (canvas.xs + canvas.ys - stamp_x - 23 + index % 2) / 5, knob, UP, height)
        dot(canvas, stamp_x + 1, 22 - index % 2, RAMPS["whitewash"][5])
        things |= neck | ball | base
    pad_lid = box(canvas, 21, 27, 31, 30)                                                 # le tampon encreur ouvert
    shaded(canvas, pad_lid, 0.55 - 0.3 * span(canvas, 26, 5) + 0.2 * (canvas.ys == 27), ("slate", "glazed"), FACADE_NORMAL, height, 0.5)
    pad_box = box(canvas, 21, 31, 31, 37)
    shaded(canvas, pad_box, 0.75 - 0.35 * span(canvas, 26, 5) - 0.2 * (canvas.ys > 35), ("slate", "glazed"), UP, height, 0.5)
    shaded(canvas, box(canvas, 22, 32, 30, 34), 0.45 + 0.2 * (noise_2d(canvas, 1, 1, 2014) - 0.5) - 0.15 * span(canvas, 26, 4), ("eye", "ragged_robin"), UP, height, 0.7)
    things |= pad_lid | pad_box
    cover = box(canvas, 33, 29, 63, 38)                                                   # le registre
    shaded(canvas, cover, 0.45 - 0.2 * span(canvas, 48, 15), "pack_red", UP, height)
    pages = box(canvas, 34, 27, 62, 36)
    gutter = np.abs(canvas.xs + 0.5 - 48.5) < 1
    curve = 0.12 * np.clip(1 - np.abs(canvas.xs + 0.5 - 48.5) / 4, 0, 1)
    paper(canvas, pages, 0.9 - 0.12 * (canvas.xs > 48) - curve - 0.08 * (canvas.ys > 34), 2015, foot - 27)
    canvas.paint(pages & (canvas.ys == 36), RAMPS["linen"][2])
    canvas.paint(pages & gutter, RAMPS["linen"][1])
    canvas.paint(pages & ((canvas.xs == 37) | (canvas.xs == 52)) & (canvas.ys < 35), RAMPS["geranium"][2])    # la marge rouge
    canvas.paint(pages & (canvas.ys % 2 == 0) & (canvas.ys < 35) & ~gutter & ~((canvas.xs == 37) | (canvas.xs == 52)), RAMPS["chalk_cool"][3])
    scribble(canvas, pages & (canvas.ys < 34) & (np.abs(canvas.xs + 0.5 - 48.5) > 2) & ((canvas.xs < 46) | (canvas.xs > 52)), 2016, "navy_wool", 1, 2, 1, 0.6)
    ribbon = box(canvas, 57, 36, 58, 43) & ~(box(canvas, 58, 43, 58, 43))
    shaded(canvas, ribbon, 0.65 - 0.3 * (canvas.xs > 57), "geranium", FACADE_NORMAL, height)
    things |= cover | pages | ribbon
    stand = inkwell(canvas, 69, 35, foot)                                                 # l'encrier et le porte-plume
    holder, along = segment(canvas, 70, 30, 77, 19, 0.6)
    canvas.paint(holder, to_ramp(0.3 + 0.4 * along, RAMPS["tar"]), normal=FACADE_NORMAL, height=height)
    things |= stand | holder
    for layer in range(4):                                                                # la pile de formulaires
        sheet = box(canvas, 78 + (layer % 2), 33 - layer, 92 - (layer == 3), 36 - layer)
        paper(canvas, sheet, 0.72 + 0.05 * layer - 0.12 * (canvas.ys == 36 - layer), 2017 + layer, foot - 30 + layer, ramps=("whitewash", "wash_ochre"), hue=0.1 * layer)
        things |= sheet
    form = box(canvas, 78, 27, 91, 33)
    paper(canvas, form, 0.95 - 0.1 * (canvas.xs > 86), 2021, foot - 27)
    canvas.paint(form & (canvas.ys == 28) & (canvas.xs < 88), RAMPS["boat_blue"][2])
    scribble(canvas, form & (canvas.ys > 28) & (canvas.xs < 85), 2022, "tar", 2, 2, 0)
    stamp = form & (np.abs(np.hypot(canvas.xs + 0.5 - 88, canvas.ys + 0.5 - 31) - 2) < 0.7)
    canvas.paint(stamp, RAMPS["ragged_robin"][1])
    things |= form
    cast_shadow(canvas, things, top_face | desk)
    finish(canvas, foot)
    outline(canvas, opaque(canvas))


def office_desk(canvas):
    """Le bureau du secrétaire de mairie : deux caissons à tiroirs, le sous-main vert, les piles de dossiers liés
    d'une sangle, l'encrier et la plume d'oie, et la lampe de banquier à l'abat-jour vert, allumée."""
    foot = foot_of(canvas)
    height = standing(canvas, foot)
    chair_back(canvas, 23, 38, 14, 31, 2030, foot, pad="shutter_green")
    desk = block(canvas, 1, 30, 62, foot, 9, 2031, ramps=DARK_WOODS, front=0.42, lid=0.7)
    knee = box(canvas, 21, 41, 42, foot)
    canvas.paint(knee, to_ramp(0.12 + 0.12 * (canvas.ys - 41) / 21 - 0.05 * (canvas.xs > 32), RAMPS["cave_dark"]))
    for left in (3, 44):                                                                   # les deux caissons
        for drawer_y in (41, 48, 55):
            drawer = box(canvas, left, drawer_y, left + 16, drawer_y + 5)
            wood(canvas, drawer, 0.48 - 0.1 * (left > 30), 2032 + drawer_y + left, FACADE_NORMAL, height)
            canvas.paint(box(canvas, left, drawer_y, left + 16, drawer_y), RAMPS["oak"][3])
            canvas.paint(box(canvas, left, drawer_y + 5, left + 16, drawer_y + 5), RAMPS["wood"][0])
            canvas.paint(box(canvas, left + 6, drawer_y + 2, left + 10, drawer_y + 3), to_ramp(0.85 - 0.5 * (canvas.ys > drawer_y + 2), RAMPS["oilskin"]))
    blotter = box(canvas, 17, 32, 45, 37)
    shaded(canvas, blotter, 0.5 - 0.15 * span(canvas, 31, 14) + 0.06 * (noise_2d(canvas, 1, 1, 2033) - 0.5), ("boat_green", "shutter_green"), UP, height, 0.5)
    for corner_x in (17, 42):
        shaded(canvas, box(canvas, corner_x, 32, corner_x + 3, 37) & (np.abs(canvas.xs - corner_x - 1.5) + 0 <= 2), 0.45, "pack_red", UP, height)
    things = np.zeros(canvas.xs.shape, bool)
    for pile_x, count, seed in ((2, 7, 2034), (10, 4, 2035)):                             # les piles de dossiers
        rng = np.random.default_rng(seed)
        for layer in range(count):
            bottom = 37 - layer * 2 - (pile_x == 10)
            shift_x = int(rng.integers(-1, 2))
            edge = box(canvas, pile_x + shift_x, bottom - 1, pile_x + 10 + shift_x, bottom)
            folder = rng.random() < 0.5
            ramps = ("wash_ochre", "sand") if folder else ("whitewash", "linen")
            paper(canvas, edge, 0.72 - 0.25 * (canvas.ys == bottom) - 0.12 * span(canvas, pile_x + 5, 5), seed + layer, height, FACADE_NORMAL, ramps)
            canvas.paint(edge & (canvas.ys == bottom - 1) & ((canvas.xs + layer) % 3 == 0) & (not folder), RAMPS["linen"][3])
            things |= edge
        top = 37 - count * 2 - (pile_x == 10)
        lid = box(canvas, pile_x, top - 3, pile_x + 10, top)
        paper(canvas, lid, 0.85 - 0.15 * span(canvas, pile_x + 5, 5) - 0.1 * (canvas.ys == top), seed, foot - top, ramps=("wash_ochre", "sand"))
        canvas.paint(lid & (canvas.ys == top - 2) & (canvas.xs > pile_x + 1) & (canvas.xs < pile_x + 7), RAMPS["tar"][2])
        canvas.paint((lid | things) & (canvas.xs == pile_x + 8) & (canvas.ys >= top - 3), RAMPS["pack_red"][3])  # la sangle
        things |= lid
    sheet = box(canvas, 22, 31, 33, 36)
    paper(canvas, sheet, 0.95 - 0.08 * (canvas.xs > 29), 2036, foot - 31)
    scribble(canvas, sheet & (canvas.xs < 32) & (canvas.ys < 36), 2037, "navy_wool", 1, 2, 1)
    things |= sheet | inkwell(canvas, 37, 35, foot)
    things |= quill(canvas, 37, 29, 30, 13, foot)
    base = ellipse(canvas, 52, 35, 5.5, 2)                                                 # la lampe de banquier
    shaded(canvas, base, 0.8 - 0.45 * span(canvas, 52, 5) - 0.2 * (canvas.ys > 35), BRASS, UP, height)
    stem = box(canvas, 51, 22, 52, 34)
    shaded(canvas, stem, 0.85 - 0.45 * (canvas.xs > 51), BRASS, FACADE_NORMAL, height)
    things |= base | stem
    warm_light(canvas, 52, 33, 15, 0.55)
    shade_mask = ellipse(canvas, 52, 22, 8.5, 6) & (canvas.ys < 23)
    position = span(canvas, 52, 8.5)
    shaded(canvas, shade_mask, rounded(position, 0.58, 0.35) - 0.1 * (canvas.ys > 20), ("boat_green", "verdigris"), round_normal(position), height, 0.3)
    canvas.paint(shade_mask & (canvas.ys == 22), RAMPS["lamp"][2])
    canvas.paint(box(canvas, 47, 23, 57, 23), RAMPS["lamp"][3])
    chain = box(canvas, 56, 22, 56, 27)
    canvas.paint(chain & (canvas.ys % 2 == 0), RAMPS["buttercup"][4])
    canvas.paint(chain & (canvas.ys % 2 == 1), RAMPS["oilskin"][2])
    things |= shade_mask | chain
    cast_shadow(canvas, things, desk & (canvas.ys <= 38))
    finish(canvas, foot)
    glow = box(canvas, 47, 23, 57, 24)
    canvas.paint(glow & (canvas.ys == 23), RAMPS["lamp"][4])
    outline(canvas, opaque(canvas) & ~(glow & (canvas.ys == 24)))


def filing_cabinet(canvas):
    """Le meuble à casiers : en haut, les casiers où dépassent les dossiers et les papiers roulés ; la tablette
    tirée ; en bas, six tiroirs à porte-étiquette de laiton ; sur le dessus, une boîte d'archives et une liasse."""
    foot = foot_of(canvas)
    height = standing(canvas, foot)
    body = box(canvas, 1, 10, 30, foot)
    wood(canvas, body, 0.42 - 0.2 * (canvas.xs - 1) / 29, 2040, FACADE_NORMAL, height, False, DARK_WOODS)
    lid = box(canvas, 0, 7, 31, 10)
    wood(canvas, lid, 0.78 - 0.15 * (canvas.xs / 31) - 0.25 * (canvas.ys == 10), 2041, UP, foot - 7, True, DARK_WOODS)
    archive = box(canvas, 3, 0, 16, 8)                                                     # sur le dessus
    shaded(canvas, archive, 0.62 - 0.25 * span(canvas, 9.5, 7) - 0.2 * (canvas.ys < 2), ("shutter_green", "moss_wool"), FACADE_NORMAL, height, 0.5)
    canvas.paint(box(canvas, 6, 3, 13, 5), RAMPS["whitewash"][5])
    canvas.paint(box(canvas, 7, 4, 11, 4), RAMPS["tar"][2])
    bundle = box(canvas, 18, 3, 29, 8)
    paper(canvas, bundle, 0.8 - 0.2 * span(canvas, 23.5, 6) - 0.1 * ((canvas.ys - 3) % 2), 2042, height, FACADE_NORMAL, ("whitewash", "wash_ochre"), 0.4)
    canvas.paint(bundle & (canvas.xs == 23), RAMPS["oak"][2])
    canvas.paint(box(canvas, 22, 2, 24, 2), RAMPS["oak"][3])
    rng = np.random.default_rng(2043)
    for row in range(3):                                                                    # les casiers
        for column in range(3):
            left, top = 3 + column * 9, 13 + row * 11
            hole = box(canvas, left, top, left + 7, top + 9)
            canvas.paint(hole, to_ramp(0.12 + 0.15 * (canvas.ys - top) / 9 + 0.05 * (canvas.xs > left + 4), RAMPS["cave_dark"]))
            if (row + column) % 3 == 1:                                                     # des papiers roulés, liés de rouge
                for roll_y in (top + 8, top + 5):
                    roll = ellipse(canvas, left + 4, roll_y, 3.8, 1.6)
                    paper(canvas, roll, 0.88 - 0.3 * (canvas.ys > roll_y - 0.5) - 0.1 * (canvas.xs > left + 5), 2044 + row, height, FACADE_NORMAL)
                    canvas.paint(roll & (canvas.xs == left + 2), RAMPS["geranium"][2])
                    dot(canvas, left + 7, roll_y - 1, RAMPS["linen"][2])
                continue
            stack_y = top + 9                                                               # des chemises couchées en pile
            while stack_y > top + 2:
                thick = int(rng.integers(1, 3))
                ramp = ("wash_ochre", "whitewash", "shell", "shutter_blue", "sand", "fern")[int(rng.integers(6))]
                inset = int(rng.integers(0, 2))
                folder = box(canvas, left + inset, stack_y - thick + 1, left + 7 - (1 - inset), stack_y)
                shaded(canvas, folder, 0.78 - 0.3 * (canvas.ys == stack_y) * (thick > 1) - 0.15 * (canvas.xs - left) / 7, ramp, FACADE_NORMAL, height)
                if rng.random() < 0.4:                                                      # l'onglet qui dépasse
                    tab_x = left + int(rng.integers(1, 5))
                    canvas.paint(box(canvas, tab_x, stack_y - thick, tab_x + 1, stack_y - thick), RAMPS[ramp][-1])
                stack_y -= thick + 1
    canvas.paint(body & ((canvas.xs - 2) % 9 == 0) & (canvas.ys >= 13) & (canvas.ys <= 45), RAMPS["oak"][3])
    shelf = box(canvas, 0, 46, 31, 49)                                                     # la tablette tirée
    wood(canvas, shelf, 0.82 - 0.4 * (canvas.ys > 47) - 0.1 * (canvas.xs / 31), 2045, UP, foot - 46, True, DARK_WOODS)
    for row in range(3):                                                                    # les tiroirs
        for column in range(2):
            left, top = 3 + column * 14, 51 + row * 8
            drawer = box(canvas, left, top, left + 11, top + 6)
            wood(canvas, drawer, 0.55 - 0.15 * column, 2046 + row * 2 + column, FACADE_NORMAL, height, True, DARK_WOODS)
            canvas.paint(box(canvas, left, top, left + 11, top), RAMPS["oak"][4])
            canvas.paint(box(canvas, left, top + 6, left + 11, top + 6), RAMPS["wood"][0])
            holder = box(canvas, left + 3, top + 1, left + 8, top + 3)
            canvas.paint(holder, RAMPS["oilskin"][3])
            canvas.paint(box(canvas, left + 4, top + 2, left + 7, top + 2), RAMPS["whitewash"][6 - column])
            canvas.paint(box(canvas, left + 5, top + 4, left + 6, top + 5), to_ramp(0.9 - 0.5 * (canvas.xs > left + 5), RAMPS["oilskin"]))
    canvas.paint(box(canvas, 1, foot - 2, 30, foot), to_ramp(0.2, RAMPS["wood"]))
    finish(canvas, foot)
    outline(canvas, opaque(canvas))


def notice_board(canvas):
    """Le tableau d'affichage sous son fronton « AVIS » : le liège, les avis punaisés de toutes les couleurs, l'arrêté
    à bandeau tricolore et cachet rouge, une affiche au coin corné."""
    bottom = canvas.height_px - 1
    frame = box(canvas, 0, 5, 63, bottom)
    wood(canvas, frame, 0.6 - 0.25 * (canvas.xs / 63) - 0.15 * (canvas.ys > bottom - 2), 2110, FACADE_NORMAL, 4, True, DARK_WOODS)
    pediment = box(canvas, 18, 0, 45, 6) & (np.abs(canvas.xs + 0.5 - 32) < 14 - np.clip(2 - canvas.ys, 0, 2) * 2)
    wood(canvas, pediment, 0.7 - 0.25 * (canvas.xs > 32), 2111, FACADE_NORMAL, 5, True, DARK_WOODS)
    plate = box(canvas, 23, 1, 40, 7)
    shaded(canvas, plate, 0.85 - 0.25 * span(canvas, 32, 9), ("whitewash", "chalk_cool"), FACADE_NORMAL, 5, 0.3)
    write(canvas, "AVIS", 25, 2, RAMPS["boat_blue"][1])
    cork = box(canvas, 3, 9, 60, bottom - 3)
    speck = noise_2d(canvas, 1, 1, 2112)
    shaded(canvas, cork, 0.48 + 0.25 * (speck - 0.5) + 0.08 * (fbm(canvas, 6, 6, 2113) - 0.5) - 0.12 * (canvas.ys < 11), ("sand", "earth"), FACADE_NORMAL, 3, 0.4 + 0.4 * speck)
    notices = ((5, 10, 17, 26, ("whitewash", "linen"), "tricolour"), (19, 12, 29, 24, ("wash_ochre", "straw"), "lines"),
               (31, 10, 44, 20, ("whitewash", "chalk_cool"), "table"), (46, 11, 58, 27, ("shell", "thrift"), "poster"),
               (31, 21, 42, 28, ("buttercup", "straw"), "lines"))
    for index, (x0, y0, x1, y1, ramps, kind) in enumerate(notices):
        sheet = box(canvas, x0, y0, x1, y1)
        if kind == "poster":
            sheet &= ~((canvas.xs - x0) + (canvas.ys - y0) < 3)
        paper(canvas, sheet, 0.86 - 0.15 * (canvas.xs - x0) / (x1 - x0) - 0.05 * (canvas.ys - y0) / (y1 - y0), 2114 + index, 4, FACADE_NORMAL, ramps, 0.4)
        darken(canvas, shift(sheet, 1, 1) & cork & ~sheet)
        inner = sheet & (canvas.xs > x0) & (canvas.xs < x1) & (canvas.ys > y0 + 1) & (canvas.ys < y1)
        if kind == "tricolour":
            for stripe, ramp in enumerate(TRICOLOUR):
                canvas.paint(box(canvas, x0 + 1 + stripe * 4, y0 + 1, x0 + 4 + stripe * 4, y0 + 2), RAMPS[ramp][2 + (ramp == "whitewash") * 3])
            scribble(canvas, inner & (canvas.ys > y0 + 3), 2120, "tar", 1, 2, 0)
            canvas.paint(np.abs(np.hypot(canvas.xs + 0.5 - (x1 - 3), canvas.ys + 0.5 - (y1 - 3)) - 2.2) < 0.7, RAMPS["geranium"][1])
        elif kind == "table":
            canvas.paint(inner & ((canvas.ys - y0) % 3 == 0), RAMPS["chalk_cool"][2])
            canvas.paint(inner & ((canvas.xs - x0) % 5 == 0), RAMPS["chalk_cool"][2])
            canvas.paint(box(canvas, x0 + 1, y0 + 1, x1 - 1, y0 + 2), RAMPS["boat_blue"][2])
        elif kind == "poster":
            canvas.paint(box(canvas, x0 + 2, y0 + 4, x1 - 2, y0 + 9), RAMPS["geranium"][2])
            write(canvas, "BAL", x0 + 1, y0 + 4, RAMPS["whitewash"][6])
            scribble(canvas, inner & (canvas.ys > y0 + 11), 2121, "ragged_robin", 0, 2, 1)
            fold = (canvas.xs - x0) + (canvas.ys - y0) == 3
            canvas.paint(fold & box(canvas, x0, y0, x0 + 3, y0 + 3), RAMPS["shell"][1])
        else:
            scribble(canvas, inner, 2122 + index, "tar", 1, 2, 1, 0.6)
        pin_colour = ("geranium", "boat_blue", "buttercup", "fern", "thrift")[index]
        for pin_x in (x0 + 2, x1 - 2) if x1 - x0 > 11 else (x0 + (x1 - x0) // 2,):
            dot(canvas, pin_x, y0 + 1, RAMPS[pin_colour][-1])
            dot(canvas, pin_x + 1, y0 + 2, RAMPS[pin_colour][1])
    finish(canvas, bottom, warmth=0.04, coolness=0.05)
    outline(canvas, opaque(canvas))


def waiting_bench(canvas):
    """Le banc d'attente du couloir : le dossier à trois lattes entre deux montants à pommeau, l'assise de planches,
    les pieds tournés ; un journal plié oublié dessus et un parapluie appuyé au bout."""
    foot = foot_of(canvas)
    height = standing(canvas, foot)
    for slat_y in (7, 12, 17):
        slat = box(canvas, 5, slat_y, 58, slat_y + 2)
        wood(canvas, slat, 0.62 - 0.2 * (canvas.xs / 63) - 0.15 * (canvas.ys == slat_y + 2), 2130 + slat_y, FACADE_NORMAL, height, True, DARK_WOODS)
        canvas.paint(box(canvas, 5, slat_y, 58, slat_y), RAMPS["oak"][4])
    for post_x in (3, 57):
        post = box(canvas, post_x, 4, post_x + 2, 27)
        wood(canvas, post, 0.6 - 0.25 * (canvas.xs - post_x) / 2 - 0.12 * (post_x > 30), 2134 + post_x, FACADE_NORMAL, height, False, DARK_WOODS)
        knob = ellipse(canvas, post_x + 1.5, 3, 2, 1.8)
        shaded(canvas, knob, 0.85 - 0.4 * span(canvas, post_x + 1.5, 2) - 0.2 * (canvas.ys > 3), ("oak", "wood"), UP, height, 0.2)
    seat = box(canvas, 1, 21, 62, 26)
    wood(canvas, seat, 0.78 - 0.15 * (canvas.xs / 63) - 0.06 * ((canvas.ys - 21) % 3 == 2), 2136, UP, foot - 21, True, DARK_WOODS)
    apron = box(canvas, 1, 27, 62, 29)
    wood(canvas, apron, 0.38 - 0.1 * (canvas.xs / 63), 2137, FACADE_NORMAL, height, True, DARK_WOODS)
    for leg_x in (4, 30, 57):
        leg = box(canvas, leg_x, 30, leg_x + 2, foot)
        turned = 0.12 * ((canvas.ys - 30) % 4 == 0)
        wood(canvas, leg, 0.55 - 0.25 * (canvas.xs - leg_x) / 2 + turned, 2138 + leg_x, FACADE_NORMAL, height, False, DARK_WOODS)
    canvas.paint(box(canvas, 6, foot - 3, 56, foot - 2), to_ramp(0.35, RAMPS["oak"]))
    news = box(canvas, 12, 19, 27, 24)                                                    # le journal plié
    paper(canvas, news, 0.85 - 0.12 * (canvas.xs > 19) - 0.08 * (canvas.ys > 22), 2139, foot - 19, ramps=("linen", "whitewash"))
    canvas.paint(news & (canvas.ys == 20) & (canvas.xs < 26), RAMPS["tar"][1])
    canvas.paint(news & (canvas.xs == 19), RAMPS["linen"][2])
    scribble(canvas, news & (canvas.ys > 21) & (canvas.xs != 19) & (canvas.xs > 12), 2140, "tar", 2, 1, 0, 0.5)
    cast_shadow(canvas, news, seat)
    centre_x = 49.5 + 0.17 * (canvas.ys - 10)                                               # le parapluie appuyé
    rise = np.clip((canvas.ys - 12) / 22, 0, 1)
    umbrella = (np.abs(canvas.xs + 0.5 - centre_x) < 0.7 + 2.9 * np.sin(np.pi * np.clip(rise * 1.6, 0, 1) ** 0.6) * (1 - rise) ** 0.5) & (canvas.ys >= 12) & (canvas.ys <= 34)
    folds = np.abs(canvas.xs + 0.5 - centre_x) < 0.5
    shaded(canvas, umbrella, 0.5 - 0.3 * (canvas.xs + 0.5 > centre_x) + 0.15 * folds, ("navy_wool", "boat_blue"), FACADE_NORMAL, height, 0.4)
    canvas.paint(umbrella & (np.abs(canvas.ys - 17) < 1), RAMPS["navy_wool"][1])
    crook, _ = segment(canvas, 49.5, 12, 49.5, 6, 0.6)
    crook |= np.abs(np.hypot(canvas.xs + 0.5 - 47.5, canvas.ys + 0.5 - 6) - 2) < 0.6
    crook &= ~((canvas.ys > 6) & (canvas.xs < 47))
    shaded(canvas, crook, 0.75 - 0.3 * (canvas.xs > 48), ("oak", "wood"), FACADE_NORMAL, height, 0.2)
    canvas.paint(segment(canvas, 55.5, 34, 56.5, foot, 0.55)[0], RAMPS["iron"][2])
    finish(canvas, foot)
    outline(canvas, opaque(canvas))


PIECES = [
    Piece("reception_desk", 3, 2, 0, 1.94, False, reception_desk),
    Piece("office_desk", 2, 2, 0, 1.94, False, office_desk, lamp=(1.62, -1.2)),
    Piece("filing_cabinet", 1, 2.5, 0, 2.44, False, filing_cabinet),
    wall_hung("notice_board", 2, 1, 0.6, notice_board),
    Piece("waiting_bench", 2, 1.25, 0, 1.19, False, waiting_bench),
]
