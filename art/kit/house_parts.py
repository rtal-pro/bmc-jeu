"""Les petites pièces d'une façade flamande, reprises de la maison test du lot 0 et rendues paramétrables :
fenêtre à volets, jardinière, porte, devanture, enseigne, ancres, descente de zinc. Chaque fonction peint à
l'endroit qu'on lui donne, en points ; aucune ne connaît la maison entière (flemish_house.py l'assemble).
Ce qui est posé à plat sur le mur garde le relief du mur ; ce qui avance (appui, touffes, auvent) porte le sien.
Chaque objet est cerné de presque noir (outline, D14) : encadrement, volets, porte, jardinière, devanture, cageots.
"""
import numpy as np
from kit.canvas import darken, noise_2d, outline, shift, to_ramp
from kit.charter import RAMPS

FACADE_NORMAL = np.array([0.0, 1.0, 0.0])          # tournée vers le sud (axes de charter.py)
UP = np.array([0.0, 0.0, 1.0])
AWNING_NORMAL = np.array([0.0, 0.71, 0.71])        # un auvent qui descend vers la rue
CARRIAGE_HALF = 24                                 # demi-largeur, en points, du jour d'une porte charretière


def box(canvas, x0, y0, x1, y1):
    """Le rectangle de x0 à x1 et de y0 à y1, bornes comprises."""
    return (canvas.xs >= x0) & (canvas.xs <= x1) & (canvas.ys >= y0) & (canvas.ys <= y1)


def dot(canvas, x, y, colour):
    canvas.paint(box(canvas, x, y, x, y), colour)


def window(canvas, x0, y0, x1, y1, shutters, flowers, rng):
    """Une fenêtre : encadrement de pierre, vitre à croisillons et rideau, volets ouverts (sauf `shutters`
    vide), jardinière (si `flowers` nomme une rampe de fleurs)."""
    white, glass_ramp = RAMPS["whitewash"], RAMPS["glass"]
    canvas.paint(box(canvas, x0 - 1, y0, x1 + 1, y0 + 2), white[5])                         # linteau
    canvas.paint(box(canvas, x0 - 1, y0, x1 + 1, y0), white[6])
    canvas.paint(box(canvas, x0, y0 + 3, x1, y1 - 3), white[4])                              # tableau
    glass = box(canvas, x0 + 2, y0 + 3, x1 - 2, y1 - 3)
    gx, gy = canvas.xs - x0, canvas.ys - y0
    value = 0.42 + 0.3 * (((gx + gy) % 11) < 2) + 0.15 * (((gx + gy) % 11) == 2) - 0.25 * (gy < 5) - 0.15 * (gx < 4)
    canvas.paint(glass, to_ramp(value, glass_ramp))
    mid_x, mid_y = (x0 + x1) // 2, (y0 + y1) // 2
    canvas.paint(glass & ((canvas.xs == mid_x) | (canvas.xs == mid_x + 1) | (canvas.ys == mid_y)), white[5])
    canvas.paint(glass & (canvas.ys == mid_y + 1), white[2])
    curtain = glass & (gy >= 3) & (gy < 6 + ((gx // 3) % 2))                                 # rideau de dentelle
    canvas.paint(curtain, white[6])
    canvas.paint(curtain & (gy == 5 + ((gx // 3) % 2)), white[3])
    sill = box(canvas, x0 - 2, y1 - 2, x1 + 2, y1)                                           # appui, qui avance
    canvas.paint(sill & (canvas.ys == y1 - 2), white[6], normal=UP)
    canvas.paint(sill & (canvas.ys == y1 - 1), white[4])
    canvas.paint(sill & (canvas.ys == y1), white[2])
    darken(canvas, box(canvas, x0 - 2, y1 + 1, x1 + 3, y1 + 1))
    outline(canvas, box(canvas, x0 - 1, y0, x1 + 1, y0 + 2) | box(canvas, x0, y0 + 3, x1, y1 - 3) | sill)
    for side, sx0 in (("left", x0 - 9), ("right", x1 + 1)) if shutters else ():
        shutter_panel(canvas, sx0, y0 + 2, y1 - 3, RAMPS[shutters], side, glass)
    if flowers:
        flower_box(canvas, x0 - 2, x1 + 2, y1 + 1, flowers, rng)


def shutter_panel(canvas, x0, y0, y1, shutter, side, glass):
    """Un volet ouvert, à planches verticales : la peinture en traînées le long du fil du bois, deux traverses
    claires en haut et en bas, deux pentures de fer côté gonds, son ombre sur le mur et son cerne (D14)."""
    panel = box(canvas, x0, y0, x0 + 8, y1)
    streaks = 0.34 * (noise_2d(canvas, 1, 5, 23) - 0.5)                                       # traînées verticales
    fall = 0.16 * (0.5 - (canvas.ys - y0) / max(y1 - y0, 1))                                  # la lumière vient d'en haut
    value = 0.52 + streaks + fall - (0.12 if side == "right" else 0) - 0.18 * ((canvas.xs - x0) % 3 == 0)
    canvas.paint(panel, to_ramp(value, shutter), normal=FACADE_NORMAL)
    edge = panel & ((canvas.xs == x0) | (canvas.xs == x0 + 8) | (canvas.ys == y0) | (canvas.ys == y1))
    canvas.paint(edge, shutter[1])
    canvas.paint(panel & (canvas.xs == x0 + 1) & ~edge, shutter[3])
    for rail_y in (y0 + 3, y1 - 4):                                                          # les traverses
        rail = panel & ~edge & (canvas.ys >= rail_y) & (canvas.ys <= rail_y + 1)
        canvas.paint(rail & (canvas.ys == rail_y), shutter[-1])
        canvas.paint(rail & (canvas.ys == rail_y + 1), shutter[2])
    hinge_x, inward = (x0 + 8, -1) if side == "left" else (x0, 1)
    iron = RAMPS["iron"]
    for strap_y in (y0 + 3, y1 - 4):
        canvas.paint(box(canvas, min(hinge_x, hinge_x + 3 * inward), strap_y + 1, max(hinge_x, hinge_x + 3 * inward), strap_y + 1), iron[0])
        dot(canvas, hinge_x + 3 * inward, strap_y + 1, iron[2])
    darken(canvas, shift(panel, 1, 1) & ~panel & ~glass)
    outline(canvas, panel)


def flower_box(canvas, x0, x1, top, bloom, rng, sway=0):
    """Une jardinière peinte sous l'appui, des fleurs qui débordent et des tiges qui pendent. `sway` : les fleurs
    penchées d'autant de points par le vent (D33) ; None : sans fleurs, le tirage restant le même (la pièce fixe d'une
    maison dont les fleurs bougent)."""
    leaf, petals_ramp, body_ramp = RAMPS["leaf"], RAMPS[bloom], RAMPS["shutter_green"]
    body = box(canvas, x0 + 1, top + 1, x1 - 1, top + 5)
    canvas.paint(body, body_ramp[2], normal=FACADE_NORMAL)
    canvas.paint(body & (canvas.ys == top + 1), body_ramp[4])
    canvas.paint(body & (canvas.ys == top + 5), body_ramp[0])
    canvas.paint(body & ((canvas.xs - x0) % 9 == 4) & (canvas.ys > top + 1), body_ramp[1])
    outline(canvas, body)
    for tuft in range(int((x1 - x0) / 3.2)):                                                 # touffes de feuilles
        cx, cy, radius = x0 + 2 + tuft * 3.2 + rng.uniform(-1, 1), top - 1 + rng.uniform(-1.5, 1), rng.uniform(2, 3)
        dx, dy = canvas.xs - cx, canvas.ys - cy
        value = 0.55 - 0.25 * (dx + dy) / radius + 0.1 * rng.uniform(-1, 1)
        canvas.paint(np.hypot(dx, dy * 1.2) < radius, to_ramp(value, leaf), normal=UP)
    for flower in range(int((x1 - x0) / 4)):                                                 # les fleurs
        fx, fy = int(x0 + 3 + flower * 4 + rng.integers(-1, 2)), int(top - 3 + rng.integers(-1, 2))
        if sway is None:
            continue
        fx += sway
        canvas.paint(box(canvas, fx - 1, fy, fx + 1, fy) | box(canvas, fx, fy - 1, fx, fy + 1), petals_ramp[2])
        dot(canvas, fx - 1, fy - 1, petals_ramp[3])
        dot(canvas, fx, fy - 1, petals_ramp[3])
        dot(canvas, fx + 1, fy + 1, petals_ramp[0])
    for stem in range(3):                                                                    # tiges qui pendent
        hx = int(x0 + 4 + stem * (x1 - x0 - 8) / 2 + rng.integers(-1, 2))
        length = int(rng.integers(3, 6))
        canvas.paint(box(canvas, hx, top + 3, hx, top + 3 + length), leaf[2])
        canvas.paint(box(canvas, hx - 1, top + 3 + length, hx, top + 3 + length), leaf[4])


def lantern_centre(centre, foot):
    """Le cœur de la lanterne d'une porte (le milieu de sa vitre), en points : la porte la peint là, et la pièce
    y déclare sa lampe au moteur (kit/flemish_house.lantern_cells)."""
    return centre + 17, foot - 41


def door(canvas, centre, foot, leaf_ramp, lantern):
    """Une porte à deux vantaux, imposte vitrée, encadrement de pierre et seuil ; une lanterne à sa droite."""
    white, glass_ramp, stone, leaf_colours = RAMPS["whitewash"], RAMPS["glass"], RAMPS["stone"], RAMPS[leaf_ramp]
    x0, x1, y0 = centre - 10, centre + 9, foot - 38
    canvas.paint(box(canvas, x0 - 3, y0 - 8, x1 + 3, foot - 1), white[5], normal=FACADE_NORMAL)
    canvas.paint(box(canvas, x0 - 3, y0 - 8, x1 + 3, y0 - 8), white[6])
    canvas.paint(box(canvas, x0 - 3, y0 - 9, x1 + 3, y0 - 9) & (np.abs(canvas.xs - centre) < 3), white[6])   # clé de linteau
    canvas.paint(box(canvas, x1 + 3, y0 - 7, x1 + 3, foot - 1), white[3])
    transom = box(canvas, x0 + 1, y0 - 4, x1 - 1, y0 - 1)                                    # imposte vitrée
    canvas.paint(transom, to_ramp(0.5 + 0.35 * ((canvas.xs + canvas.ys) % 7 < 2), glass_ramp))
    canvas.paint(transom & ((canvas.xs - x0) % 5 == 0), white[4])
    leaf = box(canvas, x0, y0, x1, foot - 1)
    gx, gy = canvas.xs - x0, canvas.ys - y0
    panel = ((gx % 10 >= 2) & (gx % 10 <= 7)) & (((gy >= 3) & (gy <= 16)) | ((gy >= 21) & (gy <= 34)))
    value = 0.5 + 0.12 * panel - 0.2 * (gx < 2) - 0.25 * (gy < 2)                           # l'ombre du tableau
    rim = panel & ~(shift(panel, 1, 1) & shift(panel, -1, -1))
    value = value - 0.18 * (rim & ((gx % 10 == 2) | (gy == 3) | (gy == 21))) + 0.14 * (rim & ((gx % 10 == 7) | (gy == 16) | (gy == 34)))
    canvas.paint(leaf, to_ramp(value, leaf_colours), normal=FACADE_NORMAL)
    canvas.paint(leaf & (canvas.xs == x0 + 10), leaf_colours[0])                                 # deux vantaux
    canvas.paint(box(canvas, x1 - 3, y0 + 19, x1 - 2, y0 + 20), RAMPS["trefoil"][1])             # poignée de laiton
    dot(canvas, x1 - 3, y0 + 19, RAMPS["trefoil"][2])
    step = box(canvas, x0 - 4, foot, x1 + 4, foot + 4)                                       # le seuil de pierre
    canvas.paint(step, stone[5], normal=UP, height=2)
    canvas.paint(step & (canvas.ys == foot), stone[7])
    canvas.paint(step & (canvas.ys >= foot + 3), stone[3])
    canvas.paint(step & (canvas.ys == foot + 4), stone[2])
    outline(canvas, box(canvas, x0 - 3, y0 - 8, x1 + 3, foot - 1) | step)
    if lantern:
        lantern_x, lantern_y = lantern_centre(centre, foot)
        glow = box(canvas, lantern_x - 2, lantern_y - 4, lantern_x + 1, lantern_y + 3)
        canvas.paint(glow, RAMPS["trefoil"][1])
        canvas.paint(glow & ((canvas.ys == lantern_y - 4) | (canvas.ys == lantern_y + 3) | (canvas.xs == lantern_x + 1)), RAMPS["iron"][0])
        canvas.paint(box(canvas, lantern_x - 1, lantern_y - 3, lantern_x - 1, lantern_y), RAMPS["trefoil"][2])
        canvas.paint(box(canvas, lantern_x - 4, lantern_y - 2, lantern_x - 3, lantern_y - 2), RAMPS["iron"][1])     # la potence
        outline(canvas, glow)
    plate = box(canvas, x1 + 6, y0 + 4, x1 + 10, y0 + 7)                                     # plaque de numéro émaillée
    canvas.paint(plate, RAMPS["shutter_blue"][2])
    canvas.paint(box(canvas, x1 + 8, y0 + 5, x1 + 8, y0 + 6), white[6])


def shopfront(canvas, x0, x1, foot, frame_ramp, rng):
    """La devanture d'une boutique : boiserie peinte, grande vitrine avec ses bocaux, bandeau, auvent rayé qui
    avance sur la rue, et les cageots de légumes posés devant."""
    white, glass_ramp, frame = RAMPS["whitewash"], RAMPS["glass"], RAMPS[frame_ramp]
    top = foot - 50
    canvas.paint(box(canvas, x0, top, x1, foot - 1), to_ramp(0.55 - 0.1 * (canvas.xs > (x0 + x1) / 2), frame), normal=FACADE_NORMAL)
    fascia = box(canvas, x0, top, x1, top + 7)                                               # le bandeau
    canvas.paint(fascia, frame[3])
    canvas.paint(fascia & (canvas.ys == top), frame[4])
    canvas.paint(fascia & (canvas.ys == top + 7), frame[1])
    for sx in range(x0 + 8, x1 - 6, 9):                                                      # des lettres dorées, sans texte lisible
        canvas.paint(box(canvas, sx, top + 3, sx + 5, top + 4), RAMPS["trefoil"][1])
    glass = box(canvas, x0 + 4, top + 11, x1 - 4, foot - 12)
    gx, gy = canvas.xs - x0, canvas.ys - top
    canvas.paint(glass, to_ramp(0.3 + 0.35 * (((gx + gy) % 17) < 3) - 0.2 * (gy < 16), glass_ramp))
    canvas.paint(glass & ((canvas.xs - x0 - 4) % 26 == 0), frame[2])                         # les petits bois
    for shelf_y in (top + 22, top + 31):                                                     # étagères et bocaux
        canvas.paint(glass & (canvas.ys == shelf_y), white[3])
        for jar_x in range(x0 + 7, x1 - 7, 5):
            colour = RAMPS[["berry", "trefoil", "geranium", "fern", "thrift"][int(rng.integers(0, 5))]]
            canvas.paint(box(canvas, jar_x, shelf_y - 4, jar_x + 2, shelf_y - 1) & glass, colour[1])
            dot(canvas, jar_x, shelf_y - 4, colour[-1])
    canvas.paint(box(canvas, x0 + 2, foot - 11, x1 - 2, foot - 9), white[5])                 # l'appui de la vitrine
    canvas.paint(box(canvas, x0 + 2, foot - 11, x1 - 2, foot - 11), white[6], normal=UP)
    awning = box(canvas, x0 - 2, top - 10, x1 + 2, top - 1)                                  # l'auvent rayé
    stripe = ((canvas.xs - x0) // 6) % 2 == 0
    fold = (canvas.ys - (top - 10)) / 9
    canvas.paint(awning & stripe, to_ramp(0.75 - 0.3 * fold, frame), normal=AWNING_NORMAL, height=foot - top + 10)
    canvas.paint(awning & ~stripe, to_ramp(0.85 - 0.3 * fold, white), normal=AWNING_NORMAL, height=foot - top + 10)
    scallop = box(canvas, x0 - 2, top, x1 + 2, top + 2) & ((((canvas.xs - x0) % 6) - 2.5) ** 2 + (canvas.ys - top) * 6 < 9)
    canvas.paint(scallop & stripe, frame[1])
    canvas.paint(scallop & ~stripe, white[3])
    darken(canvas, box(canvas, x0, top + 3, x1, top + 6) & ~scallop)                         # l'ombre de l'auvent
    first_kind = int(rng.integers(0, 3))
    for index, crate_x in enumerate(range(x0 + 2, x1 - 14, 17)):                             # cageots de légumes, tous différents
        produce_crate(canvas, crate_x, foot, ("cabbage", "carrot", "apple")[(first_kind + index) % 3], rng)


def produce_crate(canvas, x0, foot, produce, rng):
    """Un cageot de légumes, quinze points de large, posé au pied de la devanture : des choux, des carottes ou des
    pommes, un par un et chacun cerné (D14), puis la face du cageot par-dessus, trois planches séparées par des
    jours sombres, deux montants d'angle cloués, le fil du bois, et parfois une étiquette de papier."""
    for item_x, item_y in produce_spots(x0, foot, produce, rng):
        if produce == "cabbage":
            vegetable(canvas, item_x, item_y, 4.2, 3.6, RAMPS["leaf"], vein=True)
        elif produce == "apple":
            vegetable(canvas, item_x, item_y, 2.3, 2.1, RAMPS["geranium"], vein=False)
        else:
            carrot(canvas, item_x, item_y, int(rng.choice([-1, 1])))
    wood, iron = RAMPS["wood"], RAMPS["iron"]
    front = box(canvas, x0, foot - 7, x0 + 14, foot + 3)
    slat_row = (canvas.ys - (foot - 7)) % 4                                                 # 0, 1, 2 : la planche ; 3 : le jour
    post = front & ((canvas.xs <= x0 + 1) | (canvas.xs >= x0 + 13))
    grain = 0.22 * (noise_2d(canvas, 6, 1, 31) - 0.5)
    value = 0.7 + 0.14 * (slat_row == 0) - 0.12 * (slat_row == 2) + grain
    canvas.paint(front, to_ramp(value, wood), normal=FACADE_NORMAL, height=6)
    canvas.paint(front & (slat_row == 3) & ~post, wood[0])
    canvas.paint(post, to_ramp(0.42 + 0.12 * (canvas.xs == x0) - 0.1 * (canvas.xs == x0 + 14) + 0.6 * grain, wood))
    canvas.paint(box(canvas, x0, foot - 8, x0 + 14, foot - 8), wood[4], normal=UP, height=7)   # le chant de la planche du haut
    for nail_y in (foot - 6, foot - 2, foot + 2):
        for nail_x in (x0 + 1, x0 + 13):
            dot(canvas, nail_x, nail_y, RAMPS["slate"][5])
            dot(canvas, nail_x, nail_y + 1, iron[0])
    if rng.random() < 0.5:                                                                  # l'étiquette du maraîcher
        canvas.paint(box(canvas, x0 + 5, foot - 3, x0 + 9, foot - 1), RAMPS["whitewash"][5])
        canvas.paint(box(canvas, x0 + 6, foot - 2, x0 + 8, foot - 2), RAMPS["shutter_blue"][1])
    outline(canvas, front | box(canvas, x0, foot - 8, x0 + 14, foot - 8))


def produce_spots(x0, foot, produce, rng):
    """Les places des légumes dans le cageot, du fond vers l'avant : le rang du fond d'abord, que le rang de devant
    recouvre en partie. Le tas monte aussi haut que le cageot (D14)."""
    if produce == "cabbage":
        spots = [(x0 + 7.5, foot - 13), (x0 + 3.8, foot - 10), (x0 + 11.2, foot - 10)]
    elif produce == "apple":
        spots = [(x0 + 5, foot - 13), (x0 + 10, foot - 13), (x0 + 2.8, foot - 10), (x0 + 7.5, foot - 10.3), (x0 + 12.2, foot - 10)]
    else:
        spots = [(x0 + 3, foot - 9.5), (x0 + 6, foot - 10), (x0 + 9, foot - 9.6), (x0 + 12, foot - 10)]
    return [(x + rng.uniform(-0.3, 0.3), y + rng.uniform(-0.3, 0.3)) for x, y in spots]


def vegetable(canvas, cx, cy, radius_x, radius_y, ramp, vein):
    """Un légume rond éclairé du nord-ouest. Le chou (`vein`) : feuilles du bord sombres, cœur clair, nervures
    qui rayonnent du cœur. La pomme : reflet jaune pâle en haut à gauche, queue et parfois une feuille. Cerné."""
    dx, dy = (canvas.xs + 0.5 - cx) / radius_x, (canvas.ys + 0.5 - cy) / radius_y
    distance = dx ** 2 + dy ** 2
    body = distance < 1
    value = 0.6 - 0.3 * (dx + dy) / 2 - 0.15 * distance
    if vein:
        angle = np.arctan2(dy, dx)
        value = 0.35 + 0.5 * (1 - distance) - 0.2 * (dx + dy) / 2 - 0.25 * ((np.abs(np.sin(angle * 2.5)) < 0.3) & (distance > 0.2))
    canvas.paint(body, to_ramp(value, ramp), normal=UP, height=10)
    if vein:
        dot(canvas, int(np.floor(cx - 0.5)), int(np.floor(cy - 0.8)), ramp[-1])
    else:
        dot(canvas, int(np.floor(cx - radius_x * 0.45)), int(np.floor(cy - radius_y * 0.45)), RAMPS["trefoil"][2])
        dot(canvas, int(np.floor(cx)), int(np.floor(cy - radius_y)), RAMPS["bark"][1])
        if (int(cx * 7) + int(cy * 3)) % 3 == 0:
            dot(canvas, int(np.floor(cx)) + 1, int(np.floor(cy - radius_y)), RAMPS["leaf"][4])
    outline(canvas, body)


def carrot(canvas, cx, cy, lean):
    """Une carotte plantée de biais (`lean` : 1, les fanes partent à droite ; -1, à gauche) : le collet orange strié
    dépasse du cageot, trois fanes vertes montent au-dessus ; cernée."""
    dx, dy = canvas.xs + 0.5 - cx, canvas.ys + 0.5 - cy
    body = (dx / 1.7) ** 2 + (dy / 2.6) ** 2 < 1
    value = 0.62 - 0.3 * dx / 1.7 - 0.12 * (np.floor(dy + 3) % 2 == 0)
    canvas.paint(body, to_ramp(value, RAMPS["berry"]), normal=UP, height=10)
    fronds = np.zeros(body.shape, bool)
    for spread in (-0.55, 0.05, 0.65):                                                       # trois fanes, penchées comme la carotte
        slope = spread + 0.35 * lean
        rise = -(dy + 2.4)
        fronds |= (rise >= 0) & (rise <= 5.5) & (np.abs(dx - slope * rise) < 0.6)
    canvas.paint(fronds, to_ramp(0.35 + 0.1 * (-(dy + 2.4)), RAMPS["fern"]), normal=UP, height=12)
    outline(canvas, body | fronds)


# Les motifs des enseignes, point par point (X : le motif ; o : son reflet). Pas de texte : on lit le motif.
SIGN_ICONS = {
    "bottle": (["..o..", "..X..", ".XXX.", ".XXX.", ".XXX.", ".XXX."], "glass"),
    "wrench": (["......XX", ".....X.o", "....XXX.", "...XXX..", "..XXX...", ".XXX....", "X.X.....", "XX......"], "iron"),
    "seal": (["........", "XXo.....", "XXXX....", ".XXXXX..", "..XXXXXX", "...X..XX"], "slate"),
}


def hanging_sign(canvas, x, y, icon):
    """Une enseigne en potence : console de fer, cadre de bois et panneau peint clair d'un motif de SIGN_ICONS,
    sans texte."""
    iron, wood = RAMPS["iron"], RAMPS["wood"]
    rows, ramp_name = SIGN_ICONS[icon]
    width = max(9, len(rows[0]) + 4)
    canvas.paint(box(canvas, x, y, x + width + 3, y + 1), iron[1])                       # la console
    canvas.paint(box(canvas, x, y - 3, x + 1, y + 4), iron[0])
    canvas.paint(box(canvas, x + 4, y + 2, x + 4, y + 3) | box(canvas, x + width + 1, y + 2, x + width + 1, y + 3), iron[0])   # les anneaux
    board = box(canvas, x + 3, y + 4, x + width + 2, y + len(rows) + 8)
    canvas.paint(board, to_ramp(0.62 - 0.25 * (canvas.ys > y + len(rows) + 6) - 0.12 * (canvas.xs > x + width), wood), normal=FACADE_NORMAL)
    frame = board & ((canvas.xs == x + 3) | (canvas.xs == x + width + 2) | (canvas.ys == y + 4) | (canvas.ys == y + len(rows) + 8))
    canvas.paint(board & ~frame, to_ramp(0.8 - 0.2 * (canvas.ys > y + len(rows) + 5) - 0.08 * (canvas.xs > x + width), RAMPS["whitewash"]))
    canvas.paint(frame, wood[1])
    ramp = RAMPS[ramp_name]
    left, top = x + 3 + (width - len(rows[0])) // 2, y + 6
    for row, line in enumerate(rows):
        for column, mark in enumerate(line):
            if mark != ".":
                dot(canvas, left + column, top + row, ramp[-1] if mark == "o" else ramp[1 + (row < len(rows) // 2)])
    outline(canvas, board)


# Les lettres de la plaque, en 5 points de haut.
LETTERS = {"M": ["X...X", "XX.XX", "X.X.X", "X...X", "X...X"], "A": [".X.", "X.X", "XXX", "X.X", "X.X"],
           "I": ["X", "X", "X", "X", "X"], "R": ["XX.", "X.X", "XX.", "X.X", "X.X"], "E": ["XXX", "X..", "XX.", "X..", "XXX"]}


def plaque(canvas, text, centre, top):
    """Une plaque de pierre gravée (« MAIRIE »), centrée en x sur `centre`, de 9 points de haut."""
    white, tar = RAMPS["whitewash"], RAMPS["tar"]
    width = sum(len(LETTERS[letter][0]) + 1 for letter in text) - 1
    x0, x1 = centre - width // 2 - 3, centre - width // 2 + width + 2
    stone = box(canvas, x0, top, x1, top + 8)
    canvas.paint(stone, white[5], normal=FACADE_NORMAL)
    canvas.paint(stone & (canvas.ys == top), white[6])
    canvas.paint(stone & ((canvas.ys == top + 8) | (canvas.xs == x1)), white[3])
    left = x0 + 3
    for letter in text:
        for row, line in enumerate(LETTERS[letter]):
            for column, mark in enumerate(line):
                if mark == "X":
                    dot(canvas, left + column, top + 2 + row, tar[1])
        left += len(LETTERS[letter][0]) + 1
    outline(canvas, stone)


def flag(canvas, base_x, base_y, phase=0.0):
    """Le drapeau tricolore d'une mairie, sur sa hampe penchée vers l'ouest, au-dessus de la porte. `phase` : le vent
    fait courir l'ondulation de la hampe vers le battant (D33)."""
    iron, white = RAMPS["iron"], RAMPS["whitewash"]
    pole = np.zeros(canvas.rgba.shape[:2], bool)
    for step in range(16):
        pole |= box(canvas, base_x - step, base_y - step, base_x - step, base_y - step)
    canvas.paint(pole, iron[2])
    canvas.paint(box(canvas, base_x - 1, base_y - 1, base_x + 1, base_y + 1), iron[0])   # le support scellé
    cloth = np.zeros_like(pole)
    stripes = (RAMPS["shutter_blue"], white, RAMPS["shutter_red"])
    for column in range(15):                                   # du guindant (bleu, contre la hampe) au battant (rouge)
        x = base_x - 15 - column
        top = base_y - 15 + round(1.2 * np.sin(column * 0.7 - phase))
        stripe = stripes[column // 5]
        shade = 0.62 + 0.3 * np.sin(column * 0.7 + 1.2 - phase)
        for row in range(9):
            index = int(np.clip(round((len(stripe) - 1) * (shade - 0.2 * (row > 6))), 0, len(stripe) - 1))
            dot(canvas, x, top + row, stripe[index])
            cloth[top + row, x] = True
    dot(canvas, base_x - 16, base_y - 16, RAMPS["trefoil"][2])                          # la pique dorée
    outline(canvas, cloth | pole)


def carriage_door(canvas, centre, foot, leaf_ramp):
    """Une porte charretière : arc surbaissé de pierre, deux grands vantaux de planches à écharpes, pentures de
    fer ; pas de seuil, la rue entre à niveau."""
    white, iron, leaf_colours = RAMPS["whitewash"], RAMPS["iron"], RAMPS[leaf_ramp]
    half, rise = CARRIAGE_HALF, 6
    dx = canvas.xs + 0.5 - centre
    arch = foot - 40 - rise * np.sqrt(np.clip(1 - (dx / (half + 4)) ** 2, 0, 1))
    frame = (np.abs(dx) <= half + 4) & (canvas.ys >= arch - 4) & (canvas.ys < foot)
    opening = (np.abs(dx) <= half) & (canvas.ys >= arch) & (canvas.ys < foot)
    voussoir = (np.floor((np.arctan2(foot - 40 - canvas.ys, dx) * 9)) % 2 == 0)
    canvas.paint(frame & ~opening, to_ramp(0.75 + 0.12 * voussoir - 0.1 * (dx > 0), white), normal=FACADE_NORMAL)
    canvas.paint(frame & ~opening & (canvas.ys < arch) & (np.abs(dx) < 2.5), white[6])     # la clé de l'arc
    plank = ((canvas.xs - (centre - half)) % 6).astype(int)
    up = foot - canvas.ys
    value = 0.52 + np.array([-0.2, 0.02, 0.08, 0.06, 0.0, -0.06])[plank] + 0.06 * (noise_2d(canvas, 1, 5, 41) - 0.5)
    brace = np.abs((np.abs(dx) - 2) - (up - 6) * (half - 4) / 26) < 1.6                     # les écharpes en Z
    rails = (np.abs(up - 10) < 2) | (np.abs(up - 32) < 2)
    value = np.where(brace & (up > 8) & (up < 34) | rails, value + 0.12, value) - 0.22 * (canvas.ys < arch + 3)
    canvas.paint(opening, to_ramp(value, leaf_colours), normal=FACADE_NORMAL)
    canvas.paint(opening & (np.abs(dx) < 1), leaf_colours[0])                                # les deux vantaux
    for strap_up in (12, 30):                                                                 # les pentures
        strap = opening & (np.abs(up - strap_up) < 1) & (np.abs(dx) > 4) & (np.abs(dx) < half - 2)
        canvas.paint(strap, iron[1])
        canvas.paint(opening & (np.abs(up - strap_up) < 2) & (np.abs(np.abs(dx) - (half - 3)) < 2), iron[0])
    dot(canvas, int(centre) - 3, foot - 22, iron[2])                                         # la serrure
    dot(canvas, int(centre) + 2, foot - 22, iron[2])
    darken(canvas, opening & (canvas.ys < arch + 2))
    outline(canvas, frame)


def wall_anchor(canvas, x, y):
    """Une ancre de façade en S, en fer forgé."""
    for dx, dy in ((1, 0), (0, 1), (0, 2), (1, 3), (2, 4), (2, 5), (1, 6)):
        dot(canvas, x + dx, y + dy, RAMPS["iron"][0])
    dot(canvas, x + 1, y + 3, RAMPS["iron"][2])


def downpipe(canvas, x, top, bottom, wall):
    slate = RAMPS["slate"]
    pipe = wall & (canvas.xs >= x) & (canvas.xs <= x + 1) & (canvas.ys >= top) & (canvas.ys < bottom)
    canvas.paint(pipe & (canvas.xs == x), slate[5])
    canvas.paint(pipe & (canvas.xs == x + 1), slate[3])
    canvas.paint(pipe & ((canvas.ys - top) % 14 == 6), slate[1])
    darken(canvas, shift(pipe, 0, -1) & wall & ~pipe)
