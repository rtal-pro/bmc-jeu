"""Les pièces des façades du marais (lot 6, D31) : fenêtre flamande à petits carreaux, porte à imposte, devanture
et son bandeau peint, auvent rayé, lettres, horloge, plantes grimpantes, et ce qu'on pose au pied d'une façade
(banc, tonneaux, cageots, paniers). Chaque fonction peint à l'endroit qu'on lui donne, en points ; aucune ne connaît
la maison entière (kit/marsh_house.py l'assemble, pieces/marsh_houses.py y ajoute le métier de chacune).

Vue de trois quarts, lumière du nord-ouest peinte dans la couleur (charte) : ce qui avance sur la façade porte sa
normale et sa hauteur ; ce qui est à plat sur le mur garde celles du mur.
"""
import numpy as np
from kit.canvas import darken, noise_2d, outline, shift, to_ramp, to_ramps
from kit.charter import RAMPS
from kit.house_parts import FACADE_NORMAL, UP, box, dot, flower_box, shutter_panel

AWNING_NORMAL = np.array([0.0, 0.71, 0.71])

# Les lettres peintes, 5 points de haut (X : la lettre). Les bandeaux et les plaques n'écrivent qu'en capitales.
FONT = {
    "A": [".X.", "X.X", "XXX", "X.X", "X.X"], "B": ["XX.", "X.X", "XX.", "X.X", "XX."], "C": [".XX", "X..", "X..", "X..", ".XX"],
    "D": ["XX.", "X.X", "X.X", "X.X", "XX."], "E": ["XXX", "X..", "XX.", "X..", "XXX"], "F": ["XXX", "X..", "XX.", "X..", "X.."],
    "G": [".XX", "X..", "X.X", "X.X", ".XX"], "H": ["X.X", "X.X", "XXX", "X.X", "X.X"], "I": ["X", "X", "X", "X", "X"],
    "L": ["X..", "X..", "X..", "X..", "XXX"], "M": ["X...X", "XX.XX", "X.X.X", "X...X", "X...X"],
    "N": ["X..X", "XX.X", "X.XX", "X..X", "X..X"], "O": [".X.", "X.X", "X.X", "X.X", ".X."], "P": ["XX.", "X.X", "XX.", "X..", "X.."],
    "R": ["XX.", "X.X", "XX.", "X.X", "X.X"], "S": [".XX", "X..", ".X.", "..X", "XX."], "T": ["XXX", ".X.", ".X.", ".X.", ".X."],
    "U": ["X.X", "X.X", "X.X", "X.X", ".X."], "V": ["X.X", "X.X", "X.X", "X.X", ".X."], "Y": ["X.X", "X.X", ".X.", ".X.", ".X."],
    "Z": ["XXX", "..X", ".X.", "X..", "XXX"], "W": ["X...X", "X...X", "X.X.X", "XX.XX", "X...X"], "K": ["X.X", "X.X", "XX.", "X.X", "X.X"],
    "É": ["XXX", "X..", "XX.", "X..", "XXX"], "'": ["X", "X", ".", ".", "."], " ": ["..", "..", "..", "..", ".."],
    "1": [".X", "XX", ".X", ".X", ".X"], "7": ["XXX", "..X", ".X.", ".X.", ".X."], "8": [".X.", "X.X", ".X.", "X.X", ".X."],
}


def text_width(text):
    return sum(len(FONT[letter][0]) + 1 for letter in text) - 1


def letters(canvas, text, left, top, colour, shade=None):
    """Écrit `text` en capitales de 5 points, à partir de (left, top) ; `shade`, l'ombre portée d'un point."""
    for letter in text:
        for row, line in enumerate(FONT[letter]):
            for column, mark in enumerate(line):
                if mark == "X":
                    if shade is not None:
                        dot(canvas, left + column + 1, top + row + 1, shade)
                    dot(canvas, left + column, top + row, colour)
        left += len(FONT[letter][0]) + 1


def fascia(canvas, text, x0, x1, top, ramp, ink="trefoil"):
    """Un bandeau de bois peint, ses moulures, et son nom en lettres dorées ombrées, centré."""
    board = box(canvas, x0, top, x1, top + 10)
    colours = RAMPS[ramp]
    canvas.paint(board, to_ramp(0.42 - 0.1 * (canvas.xs - x0) / max(x1 - x0, 1) + 0.05 * (noise_2d(canvas, 6, 1, 77) - 0.5), colours),
                 normal=FACADE_NORMAL)
    canvas.paint(board & (canvas.ys == top), colours[-2])
    canvas.paint(board & (canvas.ys == top + 1), colours[len(colours) * 2 // 3])
    canvas.paint(board & (canvas.ys == top + 10), colours[0])
    canvas.paint(board & (canvas.ys == top + 9), colours[1])
    left = (x0 + x1) // 2 - text_width(text) // 2
    letters(canvas, text, left, top + 3, RAMPS[ink][-1], RAMPS[ink][0])
    outline(canvas, board)


def sash_window(canvas, x0, y0, x1, y1, shutters=None, flowers=None, curtain="whitewash", arched=False, rng=None, stone="whitewash",
                sway=0, loose=None):
    """Une fenêtre flamande : linteau de pierre à clé (ou arc de briques), châssis blanc à petits bois, vitres qui
    renvoient le ciel, rideau (brise-bise de dentelle ou tentures de couleur), appui saillant ; volets ouverts et
    jardinière si on les nomme. Ce qui bouge (D33) : `sway`, les fleurs de la jardinière penchées par le vent
    (house_parts.flower_box) ; `loose`, le côté du volet qui bat, que les images de la maison portent (il n'est pas
    peint ici)."""
    rng = rng if rng is not None else np.random.default_rng(x0 * 7 + y0)
    white, glass_ramp, trim = RAMPS["whitewash"], RAMPS["glass"], RAMPS[stone]
    width = x1 - x0
    centre = (x0 + x1) / 2
    if arched:
        radius = width / 2 + 2
        arch = box(canvas, x0 - 2, y0 - 2, x1 + 2, y0 + int(radius)) & (np.hypot(canvas.xs + 0.5 - centre, canvas.ys + 0.5 - (y0 + radius)) <= radius + 2)
        voussoirs = (np.floor(np.arctan2(y0 + radius - canvas.ys, canvas.xs + 0.5 - centre) * 6) % 2 == 0)
        canvas.paint(arch, to_ramp(0.72 + 0.12 * voussoirs - 0.1 * (canvas.xs > centre), trim), normal=FACADE_NORMAL)
        opening = (box(canvas, x0, y0, x1, y1 - 3) & ((canvas.ys >= y0 + radius) | (np.hypot(canvas.xs + 0.5 - centre, canvas.ys + 0.5 - (y0 + radius)) <= radius - 0.5)))
    else:
        lintel = box(canvas, x0 - 2, y0 - 4, x1 + 2, y0 - 1)
        canvas.paint(lintel, to_ramp(0.78 - 0.18 * (canvas.ys - y0 + 4) / 4 - 0.12 * (canvas.xs > centre) + 0.06 * (noise_2d(canvas, 2, 2, x0) - 0.5), trim),
                     normal=FACADE_NORMAL)
        key = box(canvas, int(centre) - 2, y0 - 5, int(centre) + 1, y0 - 1)                              # la clé
        canvas.paint(key, to_ramp(0.92 - 0.3 * (canvas.xs > centre - 0.5), trim))
        darken(canvas, box(canvas, x0 - 2, y0, x1 + 2, y0))
        opening = box(canvas, x0, y0, x1, y1 - 3)
    canvas.paint(opening, white[5], normal=FACADE_NORMAL)                                                 # le dormant
    inner = opening & shift(opening, 1, 0) & shift(opening, -1, 0) & shift(opening, 0, 1) & shift(opening, 0, -1)
    glass = inner & ~box(canvas, x0, y1 - 4, x1, y1)                                     # le dormant fait le tour
    across, down = (canvas.xs - x0) / max(width, 1), (canvas.ys - y0) / max(y1 - y0, 1)
    sky = 0.62 - 0.45 * down + 0.08 * (noise_2d(canvas, 3, 2, int(x0) + 5) - 0.5)
    glint = ((canvas.xs - canvas.ys + 3 * int(x0)) % 9 < 2) & (down < 0.75)
    canvas.paint(glass, to_ramps(sky + 0.25 * glint - 0.18 * across, [RAMPS["glass"], RAMPS["sea"]], 0.25 + 0.3 * down, steps=5, substeps=4))
    mid_y = int(y0 + (y1 - y0) * 0.45)
    muntins = glass & ((np.abs(canvas.xs + 0.5 - centre) < 1) | (canvas.ys == mid_y) | (canvas.ys == mid_y + 1)
                       | (((canvas.ys - y0) % 7 == 6) & (canvas.ys < y1 - 5)) | (np.abs(canvas.xs + 0.5 - (x0 + width * 0.25)) < 0.5) & (width > 15)
                       | (np.abs(canvas.xs + 0.5 - (x0 + width * 0.75)) < 0.5) & (width > 15))
    canvas.paint(muntins, white[5])
    canvas.paint(shift(muntins, 0, 1) & glass & ~muntins, glass_ramp[0])                                  # l'ombre du petit bois
    if curtain == "whitewash":                                                                            # le brise-bise
        lace = glass & (canvas.ys > mid_y + 2) & (canvas.ys < y1 - 5) & ((canvas.ys > mid_y + 4) | ((canvas.xs + canvas.ys) % 3 == 0))
        canvas.paint(lace, to_ramp(0.92 - 0.25 * across - 0.1 * ((canvas.xs * 3 + canvas.ys) % 5 == 0), white))
    elif curtain:
        drape = glass & ((across < 0.22) | (across > 0.78)) & (canvas.ys > y0 + 2)
        canvas.paint(drape, to_ramp(0.62 - 0.3 * np.abs(across - 0.5) - 0.12 * ((canvas.xs % 3) == 0), RAMPS[curtain]))
    sill = box(canvas, x0 - 3, y1 - 3, x1 + 3, y1)                                                        # l'appui
    canvas.paint(sill & (canvas.ys == y1 - 3), trim[-1], normal=UP)
    canvas.paint(sill & (canvas.ys == y1 - 2), trim[-3])
    canvas.paint(sill & (canvas.ys >= y1 - 1), to_ramp(0.45 - 0.2 * across, trim))
    darken(canvas, box(canvas, x0 - 2, y1 + 1, x1 + 4, y1 + 2), (0.8, 0.8, 0.9))
    outline(canvas, opening | sill)
    if shutters:
        for side, left in (("left", x0 - 10), ("right", x1 + 2)):
            if side != loose:
                shutter_panel(canvas, left, y0, y1 - 4, RAMPS[shutters], side, glass)
    if flowers:
        flower_box(canvas, x0 - 3, x1 + 3, y1 + 1, flowers, rng, sway=sway)
    return glass


def panel_door(canvas, centre, foot, ramp, fanlight=True, double=False, steps=1, stone="whitewash"):
    """Une porte d'entrée : encadrement de pierre, imposte en éventail, vantail à panneaux moulurés, heurtoir, fente
    à lettres, plaque émaillée, et ses marches de pierre."""
    trim, colours, glass = RAMPS[stone], RAMPS[ramp], RAMPS["glass"]
    half = 11 if double else 9
    x0, x1, top = centre - half, centre + half - 1, foot - 40
    frame = box(canvas, x0 - 3, top - 10, x1 + 3, foot - 1)
    canvas.paint(frame, to_ramp(0.74 - 0.12 * (canvas.xs > centre) + 0.05 * (noise_2d(canvas, 2, 3, centre) - 0.5), trim), normal=FACADE_NORMAL)
    canvas.paint(frame & (canvas.ys == top - 10), trim[-1])
    if fanlight:
        fan = box(canvas, x0, top - 8, x1, top - 1) & (np.hypot(canvas.xs + 0.5 - centre, (canvas.ys + 0.5 - top) * 1.6) <= half + 0.5)
        rays = (np.floor(np.arctan2(top - canvas.ys, canvas.xs + 0.5 - centre) * 3.2) % 2 == 0)
        canvas.paint(fan, to_ramp(0.45 + 0.35 * rays - 0.2 * (canvas.xs > centre), glass))
        canvas.paint(fan & (np.abs(np.hypot(canvas.xs + 0.5 - centre, (canvas.ys + 0.5 - top) * 1.6) - half * 0.45) < 0.6), RAMPS["whitewash"][5])
    leaf = box(canvas, x0, top, x1, foot - 1)
    local_x = (canvas.xs - x0) % (half if double else 2 * half)
    span = half if double else 2 * half
    up = canvas.ys - top
    panel = (local_x >= 3) & (local_x <= span - 4) & (((up >= 4) & (up <= 15)) | ((up >= 20) & (up <= 36)))
    value = 0.5 + 0.08 * panel - 0.22 * (canvas.xs < x0 + 2) - 0.2 * (up < 2) - 0.1 * (canvas.xs > centre) + 0.05 * (noise_2d(canvas, 1, 6, centre + 3) - 0.5)
    rim_dark = panel & ~shift(panel, 1, 0) | panel & ~shift(panel, 0, 1)
    rim_light = panel & ~shift(panel, -1, 0) | panel & ~shift(panel, 0, -1)
    canvas.paint(leaf, to_ramp(value - 0.16 * rim_dark + 0.14 * rim_light, colours), normal=FACADE_NORMAL)
    if double:
        canvas.paint(leaf & (canvas.xs == centre), colours[0])
    brass = RAMPS["trefoil"]
    knob_x = centre + (half - 4 if not double else 2)
    canvas.paint(box(canvas, knob_x, top + 18, knob_x + 1, top + 19), brass[1])
    dot(canvas, knob_x, top + 18, brass[2])
    canvas.paint(box(canvas, centre - 3, top + 17, centre + 2, top + 17), brass[1])                       # la fente à lettres
    ring = np.abs(np.hypot(canvas.xs + 0.5 - centre, canvas.ys + 0.5 - (top + 11)) - 1.6) < 0.6           # le heurtoir
    canvas.paint(ring & leaf, brass[2])
    plate = box(canvas, x1 + 6, top + 4, x1 + 10, top + 8)
    canvas.paint(plate, RAMPS["shutter_blue"][2])
    canvas.paint(box(canvas, x1 + 8, top + 5, x1 + 8, top + 7), RAMPS["whitewash"][6])
    outline(canvas, frame | plate)
    for step in range(steps):                                                                              # les marches
        width = half + 4 + 2 * (steps - 1 - step)
        tread = box(canvas, centre - width, foot + 4 * step, centre + width - 1, foot + 4 * step + 3)
        canvas.paint(tread, to_ramp(0.7 - 0.12 * (canvas.ys - foot - 4 * step) - 0.1 * (canvas.xs > centre), RAMPS["stone"]), normal=UP, height=2 + 4 * (steps - step))
        outline(canvas, tread)
    return leaf


def shopfront(canvas, x0, x1, foot, ramp, goods, rng, text=None):
    """Une devanture : boiserie peinte à pilastres, grande vitrine à petits bois du haut, l'étalage du métier
    (`goods` : une fonction qui peint dans la vitrine), soubassement à panneaux, et le bandeau peint. Rend la vitrine,
    comme sash_window rend ses vitres : l'image allumée de la maison y cherche le verre (pieces/marsh_house_lights.py)."""
    colours = RAMPS[ramp]
    top = foot - 52
    frame = box(canvas, x0, top, x1, foot - 1)
    canvas.paint(frame, to_ramp(0.52 - 0.12 * (canvas.xs - x0) / max(x1 - x0, 1) + 0.05 * (noise_2d(canvas, 1, 5, x0) - 0.5), colours), normal=FACADE_NORMAL)
    for pilaster in (x0, x1 - 3):
        column = box(canvas, pilaster, top + 11, pilaster + 3, foot - 1)
        canvas.paint(column, to_ramp(0.68 - 0.2 * (canvas.xs - pilaster) / 3, colours))
        canvas.paint(column & ((canvas.ys - top) % 9 == 0), colours[1])
    glass_x0, glass_x1, glass_top, glass_bottom = x0 + 5, x1 - 5, top + 13, foot - 13
    glass = box(canvas, glass_x0, glass_top, glass_x1, glass_bottom)
    down = (canvas.ys - glass_top) / max(glass_bottom - glass_top, 1)
    canvas.paint(glass, to_ramps(0.3 - 0.18 * down + 0.06 * (noise_2d(canvas, 3, 3, x0) - 0.5), [RAMPS["glass"], RAMPS["cave_dark"]], 0.4 + 0.3 * down, steps=5, substeps=4))
    goods(canvas, glass_x0 + 1, glass_x1 - 1, glass_top + 9, glass_bottom, rng)                           # l'étalage
    transom = glass & (canvas.ys < glass_top + 7)
    canvas.paint(transom, to_ramp(0.62 - 0.3 * down + 0.2 * ((canvas.xs - canvas.ys) % 8 < 2), RAMPS["glass"]))
    canvas.paint(glass & ((canvas.ys == glass_top + 7) | ((canvas.ys < glass_top + 7) & ((canvas.xs - glass_x0) % 6 == 5))), colours[-2])
    glints = glass & ((canvas.xs - canvas.ys + x0) % 17 < 2) & (canvas.ys > glass_top + 8)                # le reflet de la rue
    canvas.paint(glints, RAMPS["glass"][-1])
    sill = box(canvas, glass_x0 - 1, glass_bottom + 1, glass_x1 + 1, glass_bottom + 2)
    canvas.paint(sill, colours[-2], normal=UP)
    base = box(canvas, glass_x0, glass_bottom + 3, glass_x1, foot - 2)
    local = (canvas.xs - glass_x0) % 12
    canvas.paint(base & ((local == 1) | (canvas.ys == glass_bottom + 4)), colours[1])
    canvas.paint(base & ((local == 10) | (canvas.ys == foot - 3)), colours[-2])
    outline(canvas, frame | glass)
    if text:
        fascia(canvas, text, x0, x1, top, ramp)
    return glass


def awning(canvas, x0, x1, top, depth, stripes, rng, height=60, wave=0.0, phase=0.0):
    """Un store de toile rayée qui avance sur la rue, son lambrequin festonné et l'ombre qu'il jette. Le vent (D33) :
    chaque feston monte ou descend d'un point ou deux (`wave`, l'amplitude), l'ondulation court vers l'est (`phase`)."""
    canvas_ramps = [RAMPS[name] for name in stripes]
    edge = top + depth + np.round(wave * np.sin((canvas.xs - x0) // 5 * 1.1 - phase))      # le bas de la toile
    blind = box(canvas, x0, top, x1, top + depth + 2) & (canvas.ys <= edge)
    stripe = ((canvas.xs - x0) // 5).astype(int) % len(stripes)
    fold = 0.08 * np.sin((canvas.xs - x0) * 1.3) + 0.05 * (noise_2d(canvas, 4, 1, x0 + 1) - 0.5)
    for index, ramp in enumerate(canvas_ramps):
        value = 0.78 - 0.35 * (canvas.ys - top) / max(depth, 1) + fold - 0.08 * (canvas.xs - x0) / max(x1 - x0, 1)
        canvas.paint(blind & (stripe == index), to_ramp(value, ramp), normal=AWNING_NORMAL, height=height - (canvas.ys - top))
    scallop = box(canvas, x0, top, x1, top + depth + 6) & (canvas.ys >= edge + 1) & (canvas.ys <= edge + 4) & (
        (((canvas.xs - x0) % 5) - 2) ** 2 + (canvas.ys - edge - 1) * 2 < 6)
    for index, ramp in enumerate(canvas_ramps):
        canvas.paint(scallop & (stripe == index), ramp[2])
    canvas.paint(box(canvas, x0, top, x1, top), RAMPS["iron"][1])
    darken(canvas, box(canvas, x0 + 2, top + depth + 4, x1 + 3, top + depth + 9), (0.72, 0.72, 0.84))
    outline(canvas, blind | scallop)


def clock_face(canvas, centre_x, centre_y, radius, hour=10, minute=10):
    """Un cadran d'horloge : couronne dorée, émail blanc, chiffres en traits, deux aiguilles noires-bleues."""
    distance = np.hypot(canvas.xs + 0.5 - centre_x, canvas.ys + 0.5 - centre_y)
    rim = distance <= radius
    canvas.paint(rim, to_ramp(0.85 - 0.4 * (canvas.xs + 0.5 - centre_x + radius) / (2 * radius), RAMPS["trefoil"]), normal=FACADE_NORMAL)
    enamel = distance <= radius - 2
    canvas.paint(enamel, to_ramp(0.95 - 0.2 * (canvas.ys + 0.5 - centre_y + radius) / (2 * radius), RAMPS["whitewash"]))
    angle = np.arctan2(canvas.ys + 0.5 - centre_y, canvas.xs + 0.5 - centre_x)
    ticks = enamel & (distance > radius - 4) & (np.abs(((angle / (np.pi / 6)) + 0.5) % 1 - 0.5) < 0.12)
    canvas.paint(ticks, RAMPS["tar"][1])
    for value, length in ((hour / 12, radius * 0.5), (minute / 60, radius * 0.8)):
        theta = value * 2 * np.pi - np.pi / 2
        for step in np.linspace(0, length, 12):
            dot(canvas, int(round(centre_x - 0.5 + step * np.cos(theta))), int(round(centre_y - 0.5 + step * np.sin(theta))), RAMPS["navy_wool"][1])
    dot(canvas, int(centre_x), int(centre_y), RAMPS["trefoil"][2])
    outline(canvas, rim)


def climber(canvas, kind, wall_mask, root_x, foot, height, spread, rng):
    """Une plante grimpante qui monte du pied du mur : lierre, rosier ou glycine (ses grappes mauves)."""
    leaves = np.zeros(canvas.rgba.shape[:2], bool)
    stems = np.zeros_like(leaves)
    for branch in range(5):
        x = float(root_x + rng.uniform(-3, 3))
        drift = rng.uniform(-0.6, 0.6)
        top = foot - height * rng.uniform(0.55, 1.0)
        y = float(foot - 2)
        while y > top:
            stems[int(y), int(np.clip(x, 0, canvas.width_px - 1))] = True
            y -= 1
            x += drift + rng.uniform(-0.7, 0.7)
            if abs(x - root_x) > spread:
                drift = -drift
            if rng.uniform() < 0.45:
                cx, cy = x + rng.uniform(-3, 3), y + rng.uniform(-2, 2)
                leaves |= np.hypot(canvas.xs + 0.5 - cx, (canvas.ys + 0.5 - cy) * 1.2) < rng.uniform(1.4, 2.6)
    leaves &= wall_mask
    stems &= wall_mask
    canvas.paint(stems, RAMPS["bark"][1])
    green = RAMPS["leaf"] if kind != "ivy" else RAMPS["fern"]
    shade = 0.55 + 0.3 * (noise_2d(canvas, 1, 1, root_x) - 0.5) - 0.2 * (canvas.xs > root_x)
    canvas.paint(leaves, to_ramp(shade, green), normal=FACADE_NORMAL)
    if kind in ("rose", "wisteria"):
        blooms = leaves & (noise_2d(canvas, 1, 1, root_x + 9) > (0.62 if kind == "rose" else 0.5))
        ramp = RAMPS["thrift"] if kind == "rose" else RAMPS["clover_flower"]
        canvas.paint(blooms, to_ramp(0.75 - 0.3 * (canvas.ys % 2), ramp))
        if kind == "wisteria":
            hang = shift(blooms, 0, 1) & ~leaves & wall_mask & (noise_2d(canvas, 1, 1, root_x + 4) > 0.4)
            canvas.paint(hang, ramp[1])
    darken(canvas, shift(leaves, 1, 1) & ~leaves & wall_mask, (0.82, 0.82, 0.9))
    outline(canvas, leaves)


def barrel(canvas, centre, foot, half_width, height, ramp="oak"):
    """Un tonneau debout : douelles bombées, cercles de fer, son dessus de planches."""
    up = foot - canvas.ys
    bulge = half_width * (0.86 + 0.14 * np.sin(np.pi * np.clip(up / height, 0, 1)))
    across = (canvas.xs + 0.5 - centre) / bulge
    body = (np.abs(across) <= 1) & (up >= 0) & (up <= height)
    stave = (np.floor((across + 1) * 4) % 2 == 0)
    canvas.paint(body, to_ramp(0.62 - 0.32 * (across + 1) / 2 + 0.06 * stave, RAMPS[ramp]), normal=np.stack([across, np.full_like(across, 0.8), np.zeros_like(across)], -1),
                 height=up)
    for hoop in (2, height // 2, height - 3):
        canvas.paint(body & (np.abs(up - hoop) < 1), to_ramp(0.7 - 0.4 * (across + 1) / 2, RAMPS["iron"]))
    lid = (np.hypot((canvas.xs + 0.5 - centre) / half_width, (canvas.ys + 0.5 - (foot - height)) / 2.2) <= 1)
    canvas.paint(lid, to_ramp(0.78 - 0.2 * (canvas.xs > centre), RAMPS[ramp]), normal=UP, height=height)
    outline(canvas, body | lid)
    return body | lid


def bench(canvas, x0, x1, foot, ramp="oak"):
    """Un banc de bois contre la façade : assise, dossier, pieds."""
    seat = box(canvas, x0, foot - 10, x1, foot - 8)
    back = box(canvas, x0, foot - 20, x1, foot - 18) | box(canvas, x0, foot - 15, x1, foot - 14)
    legs = box(canvas, x0 + 1, foot - 8, x0 + 2, foot) | box(canvas, x1 - 2, foot - 8, x1 - 1, foot)
    posts = box(canvas, x0, foot - 20, x0 + 1, foot - 8) | box(canvas, x1 - 1, foot - 20, x1, foot - 8)
    canvas.paint(seat, to_ramp(0.75 - 0.25 * (canvas.ys - foot + 10) / 2, RAMPS[ramp]), normal=UP, height=8)
    canvas.paint(back | posts, to_ramp(0.55 - 0.15 * (canvas.xs - x0) / max(x1 - x0, 1), RAMPS[ramp]), normal=FACADE_NORMAL)
    canvas.paint(legs, RAMPS[ramp][1])
    darken(canvas, box(canvas, x0 + 2, foot - 7, x1 + 2, foot + 1) & ~legs, (0.8, 0.8, 0.9))
    outline(canvas, seat | back | posts | legs)


def crate(canvas, x0, foot, produce, rng, width=14):
    """Un cageot de bois clair rempli à ras bord (pommes, poires, carottes, choux-fleurs, poireaux, pains…)."""
    body = box(canvas, x0, foot - 7, x0 + width, foot)
    canvas.paint(body, to_ramp(0.72 - 0.2 * (canvas.xs - x0) / width - 0.25 * ((canvas.ys - foot + 7) % 3 == 2), RAMPS["wood"]), normal=FACADE_NORMAL, height=foot - canvas.ys)
    heap_top = foot - 12
    for item in range(width // 3 + 3):
        cx, cy = x0 + 2 + rng.uniform(0, width - 3), heap_top + rng.uniform(0, 5)
        if produce == "leek":
            stalk = box(canvas, int(cx), int(cy) - 6, int(cx) + 1, int(cy) + 3)
            canvas.paint(stalk & (canvas.ys < cy - 2), RAMPS["fern"][3])
            canvas.paint(stalk & (canvas.ys >= cy - 2), RAMPS["whitewash"][5])
            continue
        if produce == "carrot":
            root = box(canvas, int(cx) - 1, int(cy), int(cx) + 1, int(cy) + 3)
            canvas.paint(root, RAMPS["shell_orange"][3])
            dot(canvas, int(cx), int(cy) - 1, RAMPS["fern"][3])
            continue
        ramp, radius = {"apple": (RAMPS["geranium"], 2.2), "green_apple": (RAMPS["fen_warm"], 2.2), "pear": (RAMPS["buttercup"], 2.0),
                        "plum": (RAMPS["clover_flower"], 1.8), "cauliflower": (RAMPS["linen"], 3.2), "cabbage": (RAMPS["meadow"], 3.2),
                        "bread": (RAMPS["oilskin"], 3.0), "potato": (RAMPS["sand"], 2.2), "onion": (RAMPS["shell_orange"], 2.0),
                        "fish": (RAMPS["mussel"], 2.4)}[produce]
        disc = np.hypot(canvas.xs + 0.5 - cx, (canvas.ys + 0.5 - cy) * 1.1) < radius
        canvas.paint(disc, to_ramp(0.8 - 0.45 * ((canvas.xs + 0.5 - cx) + (canvas.ys + 0.5 - cy)) / (2 * radius) - 0.15, ramp), normal=UP, height=foot - cy + 4)
        if produce == "cauliflower":
            canvas.paint(disc & (np.hypot(canvas.xs + 0.5 - cx, canvas.ys + 0.5 - cy) > radius - 1), RAMPS["meadow"][4])
        dot(canvas, int(cx - radius * 0.4), int(cy - radius * 0.4), ramp[-1])
    outline(canvas, body)


def pot_plant(canvas, centre, foot, bloom, rng, size=6):
    """Un pot de terre cuite et sa plante en fleurs, au pied d'une façade."""
    pot = box(canvas, centre - size // 2, foot - size, centre + size // 2, foot) & (np.abs(canvas.xs + 0.5 - centre) <= size / 2 - (foot - canvas.ys) * 0.0 + (canvas.ys - foot + size) * 0.15)
    canvas.paint(pot, to_ramp(0.62 - 0.3 * (canvas.xs + 0.5 - centre + size / 2) / size, RAMPS["roof_tile"]), normal=FACADE_NORMAL, height=foot - canvas.ys)
    foliage = np.hypot(canvas.xs + 0.5 - centre, (canvas.ys + 0.5 - (foot - size - 3)) * 1.2) < size * 0.75
    canvas.paint(foliage, to_ramp(0.55 - 0.3 * (canvas.xs > centre) + 0.15 * (noise_2d(canvas, 1, 1, centre) - 0.5), RAMPS["leaf"]), normal=UP, height=size + 3)
    flowers = foliage & (noise_2d(canvas, 1, 1, centre + 2) > 0.6)
    canvas.paint(flowers, to_ramp(0.7, RAMPS[bloom]))
    outline(canvas, pot | foliage)


__all__ = ["FONT", "text_width", "letters", "fascia", "sash_window", "panel_door", "shopfront", "awning", "clock_face", "climber",
           "barrel", "bench", "crate", "pot_plant", "AWNING_NORMAL"]
