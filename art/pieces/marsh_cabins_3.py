"""Les objets qui disent le métier des cabanes du marais (lot 7, D32), peints où on les pose, en points : le séchoir à
filets, la nasse d'osier, la rame, le seau, l'épuisette, la cloche du passeur sur sa potence, la ruie, le panneau peint,
la bouée, le tableau d'affichage, les jumelles, les bottes, la brouette de vase, la grèpe, le lierre, les orties et les
fleurs des friches. Les cabanes les assemblent (pieces/marsh_cabins_2.py). Lumière du nord-ouest ; chaque objet cerné.
"""
import numpy as np
from kit.canvas import darken, fbm, noise_2d, outline, shift, to_ramp
from kit.charter import RAMPS
from kit.marsh_house_parts import letters, text_width
from kit.strokes import bezier, ellipse, segment, stroke
from pieces.marsh_cabins import FACADE, MUD, UP, box, dot, rod

PIECES = []                                        # des objets, pas de pièces : les cabanes les posent


def net_rack(canvas, west_x, east_x, ground_y, top_y, seed):
    """Le séchoir à filets : deux perches plantées, une traverse, le filet brun qui pend en plis, ses lièges le long de la
    ralingue du haut, ses plombs le long du bas. Les plis sont serrés (opaques) ; entre eux, la maille s'ouvre. Rend les
    jours de la maille, à vider après le cerne : on y voit le sol au travers."""
    work = RAMPS["work_brown"]
    posts = rod(canvas, (west_x, ground_y), (west_x + 1, top_y), 4, "bark", 0.72) | rod(canvas, (east_x, ground_y), (east_x - 1, top_y + 2), 4, "bark", 0.5)
    for post_x in (west_x, east_x):                                                  # le bout taillé en pointe émoussée
        dot(canvas, post_x, top_y - 1, RAMPS["bark"][3])
    bar_y = top_y + 6
    bar = rod(canvas, (west_x - 5, bar_y), (east_x + 5, bar_y + 1), 3, "oak", 0.72, height=ground_y - bar_y)
    span = east_x - west_x
    across = (canvas.xs + 0.5 - west_x) / span
    hem = bar_y + 46 + 7 * np.sin(np.pi * across * 2.2 + 0.6) + 2 * np.sin(canvas.xs * 1.1)
    net = (canvas.xs >= west_x - 3) & (canvas.xs <= east_x + 3) & (canvas.ys > bar_y + 1) & (canvas.ys < hem)
    sway = np.sin(canvas.xs * 2 * np.pi / 8 + 0.9 * np.sin(canvas.ys * 0.11))
    folded = (sway > 0.25) | (canvas.ys < bar_y + 7) | (canvas.ys > hem - 4)
    threads = ((canvas.xs + canvas.ys) % 5 == 0) | ((canvas.xs - canvas.ys) % 5 == 0)
    knots = ((canvas.xs + canvas.ys) % 5 == 0) & ((canvas.xs - canvas.ys) % 5 == 0)
    value = 0.36 + 0.28 * (sway - 0.25) * folded + 0.2 * threads - 0.12 * (canvas.ys - bar_y) / 46 + 0.25 * (~folded & knots)
    canvas.paint(net, to_ramp(value, work), normal=FACADE, height=np.clip(ground_y - canvas.ys, 0, 250))
    for float_x in range(west_x - 1, east_x + 2, 5):                                  # les lièges de la ralingue
        cork, major, minor = ellipse(canvas, float_x + 0.5, bar_y + 5, 2.3, 1.7)
        canvas.paint(cork, to_ramp(0.8 - 0.3 * (major + minor), RAMPS["sand"]))
    leads = net & (canvas.ys >= hem - 2) & (canvas.xs % 4 < 2)
    canvas.paint(leads, to_ramp(0.6 - 0.3 * (canvas.ys >= hem - 1), RAMPS["slate"]))
    outline(canvas, posts | bar)
    return net & ~folded & ~threads


def fish_trap(canvas, mouth_x, mouth_y, length, radius, facing, ramp, seed):
    """Une nasse d'osier couchée : un long panier ajouré de baguettes en long, serrées par des cercles tous les six
    points, qui s'effile vers son cul arrondi et lié ; le noir de l'intérieur entre les baguettes ; la gueule ronde et
    son entonnoir ; `facing` : -1, la gueule à l'ouest."""
    along = (canvas.xs + 0.5 - mouth_x) * -facing
    across = canvas.ys + 0.5 - mouth_y
    reach = radius * (1 - 0.45 * np.clip(along / length, 0, 1) ** 1.4)
    tail = length - along
    reach = np.where(tail < reach, np.sqrt(np.clip(reach ** 2 - (reach - tail) ** 2, 0, None)), reach)
    body = (along >= 0) & (along <= length) & (np.abs(across) <= reach)
    side = across / np.maximum(reach, 0.5)
    rods = np.floor((np.arcsin(np.clip(side, -1, 1)) / np.pi + 0.5) * 7) % 2 == 0          # les baguettes, serrées vers les bords
    hoop = (along % 6 < 1.6) & (along > 2) & (tail > 2)
    value = 0.68 - 0.42 * side + 0.06 * (noise_2d(canvas, 3, 1, seed) - 0.5)
    canvas.paint(body, to_ramp(value - 0.4 * ~rods, RAMPS[ramp]), normal=FACADE, height=np.clip(mouth_y + radius - canvas.ys, 1, 30))
    canvas.paint(body & ~rods & ~hoop & (side > -0.5), to_ramp(0.25 + 0.2 * (side < 0), RAMPS["cave_dark"]))
    canvas.paint(body & hoop, to_ramp(0.8 - 0.45 * side - 0.25 * (along % 6 >= 1), RAMPS["straw"]))
    canvas.paint(body & (tail <= 2), RAMPS["bark"][2])
    mouth, major, minor = ellipse(canvas, mouth_x, mouth_y, radius * 0.45, radius)
    canvas.paint(mouth, to_ramp(0.85 - 0.4 * minor, RAMPS["straw"]))
    inner, major, minor = ellipse(canvas, mouth_x, mouth_y + 0.4, radius * 0.3, radius * 0.72)
    spokes = (np.floor(np.arctan2(minor, major) / (np.pi / 4)) % 2 == 0) & (np.hypot(major, minor) > 0.35)
    canvas.paint(inner, to_ramp(0.15 + 0.45 * spokes, RAMPS["ochre"]))
    canvas.paint(inner & (np.hypot(major, minor) <= 0.35), RAMPS["cave_dark"][0])
    outline(canvas, body | mouth)


def oar(canvas, foot, top, blade_ramp="geranium"):
    """Une rame appuyée : le manche, la poignée en bas, la pelle en haut au bout peint."""
    shaft = rod(canvas, foot, top, 2, "wood", 0.75)
    direction = np.array(top, float) - np.array(foot, float)
    direction /= np.hypot(*direction)
    centre = np.array(top, float) - direction * 7
    blade, major, minor = ellipse(canvas, centre[0], centre[1], 3, 9, np.arctan2(direction[1], direction[0]) - np.pi / 2)
    canvas.paint(blade, to_ramp(0.7 - 0.3 * major - 0.15 * minor, RAMPS["wood"]), normal=FACADE)
    canvas.paint(blade & (minor < -0.45), to_ramp(0.7 - 0.3 * major, RAMPS[blade_ramp]))
    outline(canvas, shaft | blade)


def bucket(canvas, centre, foot, ramp="slate", contents=None, height=10, half_top=5.5):
    """Un seau de zinc (ou de bois) : flancs évasés, reflet vertical, deux cercles, l'anse ; `contents` : la vase grise
    qui déborde, ou l'eau et la queue d'une anguille."""
    up = foot - canvas.ys
    half = half_top - 1.5 + 1.5 * np.clip(up / height, 0, 1)
    side = (canvas.xs + 0.5 - centre) / half
    body = (up >= 0) & (up <= height) & (np.abs(side) <= 1)
    value = 0.6 - 0.35 * side + 0.25 * (np.abs(side + 0.45) < 0.16) - 0.12 * (up < 1)
    canvas.paint(body, to_ramp(value, RAMPS[ramp]), normal=np.stack([side, np.full_like(side, 0.8), np.zeros_like(side)], -1), height=up + 1)
    canvas.paint(body & ((up == 2) | (up == height - 1)), to_ramp(0.75 - 0.4 * side, RAMPS[ramp]))
    mouth = ellipse(canvas, centre, foot - height, half_top, 1.8)[0]
    canvas.paint(mouth, to_ramp(0.8 - 0.3 * (canvas.ys > foot - height), RAMPS[ramp]), normal=UP, height=height)
    inside = ellipse(canvas, centre, foot - height + 0.3, half_top - 1.2, 1.1)[0]
    shapes = body | mouth
    if contents == "mud":
        heap, major, minor = ellipse(canvas, centre, foot - height - 1, half_top - 0.5, 3)
        heap &= canvas.ys < foot - height + 1
        canvas.paint(heap, to_ramp(0.55 - 0.3 * (major + minor) / 2, RAMPS[MUD]), normal=UP, height=height + 2)
        dot(canvas, int(centre) - 2, foot - height - 2, RAMPS["mud_sheen"][3])
        shapes |= heap
    else:
        canvas.paint(inside, RAMPS["glass"][1] if contents == "eel" else RAMPS["cave_dark"][2])
        if contents == "eel":
            tail = bezier((centre - 1, foot - height + 1), (centre + 6, foot - height - 5), (centre + 1, foot - height - 11), 30)
            eel, along = stroke(canvas, tail, 3.2, 1.2)
            canvas.paint(eel, to_ramp(0.62 - 0.35 * along + 0.2 * (canvas.xs < centre + 2), RAMPS["wrack_brown"]), normal=UP, height=height + 4)
            canvas.paint(eel & shift(eel, 0, 1) & ~shift(eel, 0, -1), RAMPS["sand"][3])
            shapes |= eel
    handle = (np.abs(np.hypot(canvas.xs + 0.5 - centre, (canvas.ys + 0.5 - (foot - height)) * 1.1) - half_top - 0.5) < 0.6) & (canvas.ys < foot - height - 1)
    canvas.paint(handle, RAMPS["iron"][1])
    outline(canvas, shapes)


def landing_net(canvas, foot, top):
    """L'épuisette appuyée : le manche, le cercle de fer, la poche de filet qui pend."""
    shaft = rod(canvas, foot, (top[0], top[1] + 8), 2, "oak", 0.7)
    hoop = np.abs(np.hypot(canvas.xs + 0.5 - top[0], (canvas.ys + 0.5 - top[1]) * 1.25) - 6) < 0.8
    pocket = (np.hypot(canvas.xs + 0.5 - top[0], (canvas.ys + 0.5 - top[1]) * 1.25) < 6) | ellipse(canvas, top[0] + 1, top[1] + 7, 4, 6)[0]
    mesh = ((canvas.xs + canvas.ys) % 3 == 0) | ((canvas.xs - canvas.ys) % 3 == 0)
    canvas.paint(pocket & ~hoop, to_ramp(0.3 + 0.35 * mesh - 0.1 * (canvas.ys > top[1] + 4), RAMPS["linen"]))
    canvas.paint(hoop, RAMPS["iron"][2])
    outline(canvas, shaft | pocket | hoop)


def bell_gallows(canvas, post_x, ground_y, top_y, reach, seed):
    """La cloche du passeur sur sa potence : poteau de chêne sur ses jambes de force, bras et contrefiche, le petit toit
    qui l'abrite, la cloche de bronze, son battant et la corde qu'on tire de la rive d'en face."""
    oak = RAMPS["oak"]
    post = rod(canvas, (post_x, ground_y), (post_x, top_y), 4, "oak", 0.62)
    struts = rod(canvas, (post_x - 6, ground_y), (post_x - 1, ground_y - 10), 2, "oak", 0.6) | rod(canvas, (post_x + 6, ground_y), (post_x + 1, ground_y - 10), 2, "oak", 0.45)
    arm = box(canvas, post_x - 3, top_y + 2, post_x + reach + 2, top_y + 4)
    canvas.paint(arm, to_ramp(0.75 - 0.3 * (canvas.ys - top_y - 2) / 2, oak), normal=FACADE, height=ground_y - top_y)
    brace = rod(canvas, (post_x + 1, top_y + 18), (post_x + 12, top_y + 5), 2, "oak", 0.55, height=ground_y - top_y)
    bell_x = post_x + reach - 2
    cap = (canvas.ys >= top_y - 6) & (canvas.ys <= top_y + 1) & (np.abs(canvas.xs + 0.5 - bell_x) <= 9 - (top_y + 1 - canvas.ys) * 0.9)
    canvas.paint(cap, to_ramp(np.where(canvas.xs < bell_x, 0.7, 0.4) + 0.12 * ((canvas.ys - top_y) % 3 == 0), RAMPS["slate"]), normal=UP,
                 height=ground_y - top_y + 6)
    profile = 1.6 + 3.6 * np.clip((canvas.ys + 0.5 - (top_y + 6)) / 9, 0, 1) ** 1.5
    bell = (canvas.ys >= top_y + 6) & (canvas.ys <= top_y + 15) & (np.abs(canvas.xs + 0.5 - bell_x) <= profile)
    side = (canvas.xs + 0.5 - bell_x) / np.maximum(profile, 1)
    canvas.paint(bell, to_ramp(0.72 - 0.45 * side + 0.25 * (np.abs(side + 0.4) < 0.18) - 0.2 * (canvas.ys >= top_y + 14), RAMPS["buttercup"]),
                 normal=np.stack([side, np.full_like(side, 0.7), np.zeros_like(side)], -1), height=ground_y - top_y - 8)
    canvas.paint(box(canvas, bell_x - 1, top_y + 5, bell_x, top_y + 5), RAMPS["iron"][0])
    rope, _ = stroke(canvas, bezier((bell_x, top_y + 16), (bell_x + 3, top_y + 32), (bell_x + 1, top_y + 46), 40), 1.4)
    canvas.paint(rope, to_ramp(0.75 - 0.2 * (canvas.ys % 3 == 0), RAMPS["straw"]))
    canvas.paint(box(canvas, bell_x - 1, top_y + 16, bell_x, top_y + 17), RAMPS["iron"][0])                    # le battant
    knot = ellipse(canvas, bell_x + 1, top_y + 47, 1.6, 1.8)[0]
    canvas.paint(knot, RAMPS["straw"][2])
    outline(canvas, post | struts | arm | brace | cap | bell | rope | knot)


def sign_board(canvas, text, centre, top, board="whitewash", ink="navy_wool"):
    """Un panneau de planche peint, cloué : ses lettres capitales ombrées, le bois qui paraît aux arêtes."""
    width = text_width(text) + 8
    x0 = centre - width // 2
    plate = box(canvas, x0, top, x0 + width - 1, top + 10)
    canvas.paint(plate, to_ramp(0.82 - 0.2 * (canvas.ys > top + 7) - 0.15 * (canvas.xs > centre + width / 3) + 0.04 * (noise_2d(canvas, 3, 1, 5) - 0.5),
                                RAMPS[board]), normal=FACADE)
    canvas.paint(plate & ((canvas.ys == top) | (canvas.xs == x0)), RAMPS[board][-1])
    canvas.paint(plate & ((canvas.ys == top + 10) | (canvas.xs == x0 + width - 1)), RAMPS["wood"][2])
    letters(canvas, text, x0 + 4, top + 3, RAMPS[ink][1], RAMPS[board][3])
    for nail_x in (x0 + 1, x0 + width - 2):
        dot(canvas, nail_x, top + 5, RAMPS["iron"][1])
    darken(canvas, shift(plate, 1, 1) & ~plate)
    outline(canvas, plate)


def lifebuoy(canvas, centre_x, centre_y, radius=6.5):
    """La bouée de sauvetage pendue au mur : anneau à quartiers rouges et blancs, sa ligne de corde, son clou."""
    distance = np.hypot(canvas.xs + 0.5 - centre_x, canvas.ys + 0.5 - centre_y)
    ring = (distance <= radius) & (distance >= radius * 0.45)
    angle = np.arctan2(canvas.ys + 0.5 - centre_y, canvas.xs + 0.5 - centre_x)
    quarter = (np.floor((angle + np.pi / 4) / (np.pi / 2)) % 2 == 0)
    light = 0.75 - 0.3 * (canvas.xs + 0.5 - centre_x + canvas.ys + 0.5 - centre_y) / (2 * radius) - 0.25 * np.abs(distance - radius * 0.72) / radius
    canvas.paint(ring & quarter, to_ramp(light, RAMPS["shutter_red"]), normal=FACADE)
    canvas.paint(ring & ~quarter, to_ramp(light + 0.1, RAMPS["whitewash"]), normal=FACADE)
    cord = (np.abs(distance - radius * 0.72) < 0.5) & ~quarter & ring
    canvas.paint(cord, RAMPS["straw"][1])
    dot(canvas, int(centre_x), int(centre_y - radius) - 1, RAMPS["iron"][2])
    darken(canvas, shift(ring, 1, 1) & ~ring & ~(distance < radius * 0.45))
    outline(canvas, ring)


def notice_board(canvas, x0, y0, x1, y1, rng):
    """Le tableau d'affichage du garde : cadre de chêne sous son petit toit, « GARDE » peint au fronton, les avis
    punaisés (règlement de pêche, carte, affichette jaune), chacun sa punaise rouge."""
    centre = (x0 + x1) // 2
    roof = (canvas.ys >= y0 - 5) & (canvas.ys <= y0) & (np.abs(canvas.xs + 0.5 - centre - 0.5) <= (x1 - x0) / 2 + 3 - (y0 - canvas.ys) * 1.6)
    canvas.paint(roof, to_ramp(np.where(canvas.xs < centre, 0.7, 0.42) + 0.12 * ((canvas.ys - y0) % 2 == 0), RAMPS["roof_tile"]), normal=UP)
    frame = box(canvas, x0, y0 + 1, x1, y1)
    canvas.paint(frame, to_ramp(0.6 - 0.25 * (canvas.xs > centre) + 0.08 * (noise_2d(canvas, 1, 4, 9) - 0.5), RAMPS["oak"]), normal=FACADE)
    header = box(canvas, x0 + 2, y0 + 3, x1 - 2, y0 + 9)
    canvas.paint(header, RAMPS["shutter_green"][1])
    letters(canvas, "GARDE", centre - text_width("GARDE") // 2 + 1, y0 + 4, RAMPS["whitewash"][6])
    field = box(canvas, x0 + 2, y0 + 11, x1 - 2, y1 - 2)
    canvas.paint(field, to_ramp(0.55 + 0.15 * (canvas.dither - 0.5), RAMPS["earth"]))
    for left, top, width, height, paper in ((x0 + 3, y0 + 12, 9, 11, "whitewash"), (x0 + 13, y0 + 13, 8, 7, "buttercup"),
                                             (x0 + 12, y0 + 21, 10, 6, "boat_blue"), (x0 + 4, y0 + 24, 6, 5, "linen")):
        sheet = box(canvas, left, top, min(left + width - 1, x1 - 2), min(top + height - 1, y1 - 2))
        canvas.paint(sheet, to_ramp(0.78 - 0.18 * (canvas.ys - top) / height, RAMPS[paper]))
        lines = sheet & ((canvas.ys - top) % 2 == 1) & (canvas.ys > top + 2) & (canvas.xs > left) & (canvas.xs < left + width - 2) & (noise_2d(canvas, 1, 1, top) > 0.3)
        canvas.paint(lines, RAMPS[paper][1] if paper != "boat_blue" else RAMPS["whitewash"][5])
        dot(canvas, left + width // 2, top, RAMPS["geranium"][2])
    canvas.paint(box(canvas, x0 + 5, y0 + 15, x0 + 9, y0 + 15), RAMPS["shutter_red"][2])                     # le titre du règlement
    darken(canvas, box(canvas, x1 + 1, y0 + 3, x1 + 2, y1 + 2) & ~frame)
    outline(canvas, roof | frame)


def binoculars(canvas, x, y):
    """Les jumelles du garde pendues à un clou par leur courroie : deux fûts noirs, les verres qui brillent."""
    strap = np.abs(np.hypot(canvas.xs + 0.5 - x - 3, (canvas.ys + 0.5 - y - 3) * 0.8) - 3.2) < 0.55
    canvas.paint(strap & (canvas.ys < y + 4), RAMPS["work_brown"][2])
    barrels = box(canvas, x, y + 4, x + 2, y + 10) | box(canvas, x + 4, y + 4, x + 6, y + 10)
    canvas.paint(barrels, to_ramp(0.6 - 0.35 * ((canvas.xs - x) % 4 >= 1) + 0.2 * (canvas.ys == y + 6), RAMPS["rubber"]), normal=FACADE)
    canvas.paint(box(canvas, x + 2, y + 6, x + 4, y + 7), RAMPS["iron"][1])
    canvas.paint(barrels & (canvas.ys == y + 10), RAMPS["glass"][4])
    dot(canvas, x + 3, y - 1, RAMPS["iron"][2])
    outline(canvas, barrels | strap & (canvas.ys < y + 4))


def boots(canvas, x, foot, ramp, mud=False):
    """Une paire de bottes de caoutchouc debout près du seuil, pointes à l'ouest, l'une un peu derrière l'autre ;
    `mud` : crottées de vase grise jusqu'à la cheville."""
    shapes = np.zeros(canvas.xs.shape, bool)
    for shift_x, shift_y, shade in ((5, -1, -0.12), (0, 0, 0.0)):
        left, sole = x + shift_x, foot + shift_y
        leg = box(canvas, left + 3, sole - 14, left + 7, sole - 3)
        toe = box(canvas, left, sole - 4, left + 7, sole - 1) & ~((canvas.xs < left + 2) & (canvas.ys < sole - 3))
        boot = leg | toe
        canvas.paint(boot, to_ramp(0.62 + shade - 0.3 * (canvas.xs > left + 5) + 0.15 * (canvas.xs == left + 3), RAMPS[ramp]), normal=FACADE, height=foot - canvas.ys)
        canvas.paint(box(canvas, left + 3, sole - 14, left + 7, sole - 14), RAMPS[ramp][-1])
        canvas.paint(box(canvas, left, sole, left + 7, sole), RAMPS["rubber"][0])
        if mud:
            canvas.paint(boot & (canvas.ys > sole - 7) & (noise_2d(canvas, 2, 1, left) > 0.25), to_ramp(0.5 + 0.2 * (canvas.ys == sole - 6), RAMPS[MUD]))
        outline(canvas, boot | box(canvas, left, sole, left + 7, sole))
        shapes |= boot
    return shapes


def wheelbarrow(canvas, x0, foot, seed):
    """La brouette de bois du ramasseur, roue à l'ouest : caisse de planches cerclée de fer, roue cerclée à rayons, ses
    deux bras, son pied ; pleine de vase grise luisante qui déborde."""
    wood, iron = RAMPS["oak"], RAMPS["iron"]
    wheel_x, wheel_y = x0 + 6, foot - 6
    distance = np.hypot(canvas.xs + 0.5 - wheel_x, canvas.ys + 0.5 - wheel_y)
    tyre = (distance <= 6) & (distance >= 4.6)
    spokes = (distance < 4.6) & ((np.abs(canvas.xs + 0.5 - wheel_x) < 0.7) | (np.abs(canvas.ys + 0.5 - wheel_y) < 0.7) | (distance < 1.4))
    canvas.paint(tyre, to_ramp(0.7 - 0.4 * (canvas.xs + canvas.ys - wheel_x - wheel_y) / 12, RAMPS["slate"]), normal=FACADE, height=12)
    canvas.paint(spokes, wood[2])
    handles = rod(canvas, (x0 + 30, foot - 13), (x0 + 46, foot - 18), 2, "oak", 0.6, height=10)
    leg = box(canvas, x0 + 26, foot - 10, x0 + 27, foot - 1)
    canvas.paint(leg, wood[1])
    depth = canvas.ys - (foot - 20)
    tray = (depth >= 0) & (depth <= 9) & (canvas.xs >= x0 + 9 - depth * 0.45) & (canvas.xs <= x0 + 33 - depth * 0.25)
    planks = (depth % 3 == 2)
    canvas.paint(tray, to_ramp(0.66 - 0.2 * depth / 9 - 0.2 * planks + 0.08 * (noise_2d(canvas, 7, 1, seed) - 0.5), wood), normal=FACADE, height=20 - depth)
    canvas.paint(tray & ((canvas.xs + depth * 0.45 < x0 + 11) | (canvas.xs > x0 + 31 - depth * 0.25)), iron[1])
    heap, major, minor = ellipse(canvas, x0 + 21, foot - 21, 13, 5)
    heap &= canvas.ys < foot - 19
    lumps = fbm(canvas, 4, 3, seed + 1)
    canvas.paint(heap, to_ramp(0.46 - 0.3 * (major + minor) / 2 + 0.3 * (lumps - 0.5), RAMPS[MUD]), normal=UP, height=24)
    canvas.paint(heap & (lumps > 0.62) & (minor < 0), RAMPS["mud_sheen"][3])
    drip = box(canvas, x0 + 10, foot - 19, x0 + 11, foot - 15) | box(canvas, x0 + 30, foot - 19, x0 + 30, foot - 16)
    canvas.paint(drip, RAMPS[MUD][3])
    outline(canvas, tyre | spokes | handles | leg | tray | heap | drip)


def grepe(canvas, foot, top, seed):
    """La grèpe du curage : un très long manche, et au bout le croc de fer à quatre dents recourbées qui racle le fond
    de l'escute ; un peu de vase sèche sur les dents."""
    handle = rod(canvas, foot, top, 2, "oak", 0.7)
    head_x, head_y = top
    tines = np.zeros(canvas.xs.shape, bool)
    for index in range(4):
        tines |= stroke(canvas, bezier((head_x - 4.5 + index * 3, head_y + 1), (head_x - 5 + index * 3.3, head_y - 6), (head_x - 1 + index * 3.6, head_y - 8), 16), 1.3)[0]
    bar = box(canvas, head_x - 5, head_y, head_x + 5, head_y + 2)
    canvas.paint(tines | bar, to_ramp(0.78 - 0.35 * (canvas.xs > head_x) + 0.15 * (canvas.ys > head_y) - 0.1 * (seed % 2), RAMPS["slate"]))
    canvas.paint((tines | bar) & (canvas.ys > head_y - 2) & (noise_2d(canvas, 1, 1, seed) > 0.5), RAMPS[MUD][5])
    outline(canvas, handle | tines | bar)


def ivy(canvas, room, root_x, foot, height, spread, rng, density=0.5):
    """Le lierre qui grimpe du pied d'un mur et passe sur le toit (`room` : là où il peut s'accrocher) : tiges brunes,
    feuilles en cœur vert sombre et vert tendre, plus dense en bas."""
    leaves = np.zeros(canvas.xs.shape, bool)
    stems = np.zeros_like(leaves)
    for _ in range(7):
        x, y = float(root_x + rng.uniform(-4, 4)), float(foot - 1)
        drift = rng.uniform(-0.7, 0.7)
        top = foot - height * rng.uniform(0.45, 1.0)
        while y > top:
            stems[int(y), int(np.clip(x, 0, canvas.width_px - 1))] = True
            y -= 1
            x += drift + rng.uniform(-0.8, 0.8)
            if abs(x - root_x) > spread:
                drift = -drift
            if rng.uniform() < density:
                leaf_x, leaf_y = x + rng.uniform(-3.5, 3.5), y + rng.uniform(-2, 2)
                leaves |= np.hypot(canvas.xs + 0.5 - leaf_x, (canvas.ys + 0.5 - leaf_y) * 1.15) < rng.uniform(1.3, 2.6)
    leaves &= room
    stems &= room
    canvas.paint(stems, RAMPS["bark"][1])
    shade = 0.5 + 0.35 * (noise_2d(canvas, 1, 1, root_x) - 0.5) - 0.18 * (canvas.xs > root_x) + 0.12 * ((canvas.ys + canvas.xs) % 5 == 0)
    canvas.paint(leaves, to_ramp(shade, RAMPS["leaf"]), normal=FACADE)
    canvas.paint(leaves & (noise_2d(canvas, 1, 1, root_x + 3) > 0.78), RAMPS["fern"][3])
    darken(canvas, shift(leaves, 1, 1) & ~leaves & room, (0.78, 0.78, 0.88))
    outline(canvas, leaves)
    return leaves


def weeds(canvas, x0, x1, foot, rng, kind="nettle", count=9):
    """Une friche au pied d'un mur : les orties (tiges droites, feuilles dentées par paires, grappes vertes qui pendent),
    ou les herbes folles semées de fleurs (lychnis rose, myosotis, boutons-d'or)."""
    shapes = np.zeros(canvas.xs.shape, bool)
    for _ in range(count):
        x = float(rng.uniform(x0, x1))
        tall = rng.uniform(10, 20) if kind == "nettle" else rng.uniform(6, 12)
        lean = rng.uniform(-2, 2)
        stem, _ = stroke(canvas, segment((x, foot + rng.uniform(0, 3)), (x + lean, foot - tall), int(tall) + 2), 1.0)
        canvas.paint(stem, RAMPS["rush"][3] if kind == "nettle" else RAMPS["fen"][4], normal=FACADE, height=np.clip(foot - canvas.ys, 0, 30))
        shapes |= stem
        steps = np.arange(4, tall - 1, 3.6) if kind == "nettle" else np.arange(2, tall - 2, 4.0)
        ramp = RAMPS["leaf"] if kind == "nettle" else RAMPS["fen"]
        for index, rise in enumerate(steps):
            side = 1 if (index + int(x)) % 2 else -1                                 # les feuilles alternent, pendantes
            size = (3.2 if kind == "nettle" else 2.2) * (1.15 - 0.45 * rise / tall)
            leaf, major, minor = ellipse(canvas, x + lean * rise / tall + side * size * 0.8, foot - rise + 1, size, size * 0.55, side * 0.75)
            serrate = ((canvas.xs + canvas.ys) % 2 == 0) & (np.abs(minor) > 0.7) if kind == "nettle" else np.zeros_like(leaf)
            canvas.paint(leaf & ~serrate, to_ramp(0.52 - 0.3 * minor + 0.18 * (rise > tall * 0.55) - 0.1 * (side > 0), ramp), normal=UP,
                         height=np.clip(foot - canvas.ys, 0, 30))
            canvas.paint(leaf & ~serrate & (np.abs(minor) < 0.2) & (major > -0.6), ramp[1])
            shapes |= leaf & ~serrate
        if kind == "nettle":
            tassel = box(canvas, int(x + lean * 0.6) + 1, int(foot - tall * 0.6), int(x + lean * 0.6) + 1, int(foot - tall * 0.6) + 3)
            canvas.paint(tassel, RAMPS["fen_warm"][4])
            shapes |= tassel
        else:
            bloom = ("ragged_robin", "forget_me_not", "buttercup")[int(rng.integers(0, 3))]
            flower = ellipse(canvas, x + lean, foot - tall - 1, 1.6, 1.4)[0]
            canvas.paint(flower, to_ramp(0.7 - 0.3 * (canvas.ys > foot - tall - 1), RAMPS[bloom]))
            dot(canvas, int(x + lean), int(foot - tall - 1), RAMPS["buttercup"][-1] if bloom != "buttercup" else RAMPS["oilskin"][2])
            shapes |= flower
    outline(canvas, shapes)
    return shapes


def tile_shards(canvas, spots, rng):
    """Des pannes tombées du toit, cassées dans l'herbe : demi-tuiles courbes, leur creux à l'ombre."""
    for x, y in spots:
        shard, major, minor = ellipse(canvas, x, y, rng.uniform(2.5, 4), 1.6, rng.uniform(-0.4, 0.4))
        canvas.paint(shard, to_ramp(0.72 - 0.35 * minor - 0.2 * (major > 0.3), RAMPS["sandstone_rust"]), normal=UP, height=2)
        outline(canvas, shard)


def blackbird(canvas, x, y):
    """Le merle posé sur le faîtage : plumage noir à reflets bleus, bec et cercle de l'œil jaune d'or, queue relevée."""
    body, major, minor = ellipse(canvas, x, y, 4.2, 2.6, 0.15)
    canvas.paint(body, to_ramp(0.62 - 0.4 * minor - 0.15 * major, RAMPS["hair_black"]), normal=UP)
    head = ellipse(canvas, x - 3.6, y - 2.2, 2.1, 1.9)[0]
    canvas.paint(head, to_ramp(0.7 - 0.3 * (canvas.ys > y - 2), RAMPS["hair_black"]))
    tail = (canvas.xs >= x + 3) & (canvas.xs <= x + 7) & (np.abs(canvas.ys + 0.5 - (y - 0.5 - (canvas.xs - x - 3) * 0.6)) < 1.1)
    canvas.paint(tail, RAMPS["hair_black"][1])
    canvas.paint(box(canvas, int(x) - 7, int(y) - 2, int(x) - 6, int(y) - 2), RAMPS["buttercup"][3])
    dot(canvas, int(x) - 4, int(y) - 3, RAMPS["buttercup"][4])
    canvas.paint(box(canvas, int(x) - 1, int(y) + 2, int(x) - 1, int(y) + 3) | box(canvas, int(x) + 1, int(y) + 2, int(x) + 1, int(y) + 3), RAMPS["oilskin"][1])
    outline(canvas, body | head | tail)


def log_pile(canvas, x0, x1, foot, rows, seed):
    """Le bois de chauffage empilé sous l'avant-toit : des bûches vues par le bout, cernes clairs, écorce sombre, chacune
    sa taille, rang sur rang."""
    rng = np.random.default_rng(seed)
    shapes = np.zeros(canvas.xs.shape, bool)
    for row in range(rows):
        x = x0 + 3 + (row % 2) * 2.5
        while x < x1 - 2:
            radius = rng.uniform(2.6, 3.4)
            centre_y = foot - 3 - row * 5.4
            log, major, minor = ellipse(canvas, x, centre_y, radius, radius * 0.95)
            distance = np.hypot(major, minor)
            canvas.paint(log, to_ramp(0.78 - 0.25 * (major + minor) / 2 - 0.2 * ((distance * 3.2) % 1 < 0.3), RAMPS["oak"]), normal=FACADE, height=foot - centre_y + 3)
            canvas.paint(log & (distance > 0.78), RAMPS["bark"][1 + int(rng.integers(0, 2))])
            dot(canvas, int(x), int(centre_y), RAMPS["oak"][2])
            shapes |= log
            x += radius * 2 - 0.4
    outline(canvas, shapes)


def rope_coil(canvas, centre_x, centre_y):
    """Une amarre lovée à plat au pied du mur : trois tours de corde torsadée, le bout qui s'échappe vers l'est."""
    dx, dy = canvas.xs + 0.5 - centre_x, (canvas.ys + 0.5 - centre_y) * 2.4
    distance, angle = np.hypot(dx, dy), np.arctan2(dy, dx)
    coil = (distance > 1.6) & (distance < 7.4)
    turn = np.floor((distance - 1.6) / 1.95)
    twist = ((angle * 5 / np.pi + distance * 0.9) % 1) < 0.45
    value = 0.78 - 0.3 * (dy > 0) - 0.35 * ((distance - 1.6) % 1.95 < 0.5) + 0.12 * twist - 0.06 * turn
    canvas.paint(coil, to_ramp(value, RAMPS["straw"]), normal=UP, height=3)
    end, along = stroke(canvas, bezier((centre_x + 6, centre_y + 1), (centre_x + 10, centre_y + 3), (centre_x + 13, centre_y + 1), 20), 1.6)
    canvas.paint(end, to_ramp(0.7 - 0.2 * along, RAMPS["straw"]), normal=UP, height=2)
    outline(canvas, coil | end)
