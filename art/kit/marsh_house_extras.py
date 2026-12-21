"""Ce qui dit le métier d'un bâtiment du marais (lot 6, D31) : le beffroi et son horloge, le clocheton de l'école, le
clocher de la chapelle, le hangar ouvert du chantier, la boîte aux lettres, le moulinet, le séchoir à anguilles, les
enseignes peintes, et les étalages des vitrines. Chaque fonction peint à l'endroit qu'on lui donne, en points.
"""
import numpy as np
from kit import house_parts as parts
from kit import marsh_house_parts as bits
from kit.canvas import darken, fbm, noise_2d, outline, shift, to_ramp
from kit.charter import RAMPS
from kit.marsh_house import brick_wall, stone_wall

box, dot = parts.box, parts.dot


def ball(canvas, x, y, radius, ramp, height=20, squash=1.0):
    """Une boule éclairée du nord-ouest (un fruit, un pain rond, un fromage)."""
    dx, dy = canvas.xs + 0.5 - x, (canvas.ys + 0.5 - y) * squash
    disc = np.hypot(dx, dy) <= radius
    value = 0.78 - 0.42 * (dx + dy) / (2 * radius) - 0.18 * (np.hypot(dx, dy) / radius) ** 2
    canvas.paint(disc, to_ramp(value, ramp), normal=np.stack([dx / radius, dy / radius, np.full_like(dx, 0.8)], -1), height=height)
    spot = np.hypot(dx + radius * 0.4, dy + radius * 0.4) < max(0.8, radius * 0.25)
    canvas.paint(disc & spot, ramp[-1])
    return disc


# Les étalages des vitrines : goods(canvas, x0, x1, top, bottom, rng) peint dans la vitre, du fond vers l'avant.

def fruit_goods(canvas, x0, x1, top, bottom, rng):
    """L'épicerie : des gradins de cageots, pommes rouges et vertes, poires, oranges, choux-fleurs ; des bocaux."""
    shelf_ramp = RAMPS["wood"]
    for row, shelf_y in enumerate((top + 8, top + 17, bottom - 2)):
        canvas.paint(box(canvas, x0, shelf_y, x1, shelf_y + 1), shelf_ramp[4 - row % 2])
        kinds = (["geranium", "fen_warm", "buttercup", "shell_orange"], ["linen", "meadow", "geranium"], ["sand", "shell_orange", "clover_flower"])[row]
        x = x0 + 2
        while x < x1 - 2:
            ramp = RAMPS[kinds[int(rng.integers(0, len(kinds)))]]
            radius = rng.uniform(1.6, 2.4) if row < 2 else rng.uniform(2.2, 3)
            ball(canvas, x, shelf_y - radius + 0.5, radius, ramp)
            x += radius * 2 - 0.3
    for jar_x in range(x0 + 4, x1 - 2, 9):                                      # les bocaux de bonbons en haut
        jar = box(canvas, jar_x, top, jar_x + 4, top + 6)
        canvas.paint(jar, to_ramp(0.6 - 0.3 * (canvas.xs - jar_x) / 4, RAMPS[("berry", "fen", "shell_orange", "blush")[jar_x % 4]]))
        canvas.paint(box(canvas, jar_x, top - 1, jar_x + 4, top - 1), RAMPS["iron"][2])


def bread_goods(canvas, x0, x1, top, bottom, rng):
    """La boulangerie : baguettes en gerbe, miches, couronnes, tartes au sucre sur un plateau."""
    crust = RAMPS["oilskin"]
    for index, stick_x in enumerate(range(x0 + 2, x1 - 2, 5)):
        lean = (index % 3) - 1
        for step in range(18):
            y = bottom - 3 - step
            x = stick_x + lean * step // 9
            canvas.paint(box(canvas, x, y, x + 1, y), to_ramp(0.75 - 0.3 * (step % 4 == 0), crust))
    for bread_x in range(x0 + 4, x1 - 4, 11):
        ball(canvas, bread_x, top + 4, 4.2, crust, squash=1.4)
        canvas.paint(box(canvas, bread_x - 2, top + 3, bread_x + 2, top + 3) & ((canvas.xs % 2) == 0), crust[1])
    tray = box(canvas, x0, bottom - 2, x1, bottom - 1)
    canvas.paint(tray, RAMPS["iron"][2])
    for pie_x in range(x0 + 5, x1 - 4, 10):
        ball(canvas, pie_x, bottom - 4, 3.5, RAMPS["buttercup"], squash=2.2)


def jar_goods(canvas, x0, x1, top, bottom, rng):
    """L'herboristerie : bocaux de porcelaine étiquetés, flacons de couleur, bouquets secs."""
    for shelf_y in (top + 9, bottom - 1):
        canvas.paint(box(canvas, x0, shelf_y, x1, shelf_y + 1), RAMPS["oak"][4])
        for jar_x in range(x0 + 2, x1 - 3, 6):
            kind = int(rng.integers(0, 3))
            if kind == 0:                                                       # le pot de porcelaine
                pot = box(canvas, jar_x, shelf_y - 7, jar_x + 4, shelf_y - 1)
                canvas.paint(pot, to_ramp(0.85 - 0.35 * (canvas.xs - jar_x) / 4, RAMPS["whitewash"]))
                canvas.paint(pot & (canvas.ys == shelf_y - 4), RAMPS["boat_blue"][3])
            elif kind == 1:                                                     # le flacon de couleur
                ramp = RAMPS[("fen", "berry", "boat_blue", "buttercup")[int(rng.integers(0, 4))]]
                canvas.paint(box(canvas, jar_x, shelf_y - 5, jar_x + 3, shelf_y - 1), to_ramp(0.6 - 0.25 * (canvas.xs - jar_x) / 3, ramp))
                canvas.paint(box(canvas, jar_x + 1, shelf_y - 8, jar_x + 2, shelf_y - 6), ramp[2])
                dot(canvas, jar_x, shelf_y - 4, ramp[-1])
            else:                                                               # le bouquet sec
                for stem in range(4):
                    canvas.paint(box(canvas, jar_x + stem, shelf_y - 8 + stem % 2, jar_x + stem, shelf_y - 1), RAMPS["fen_warm"][2 + stem % 3])
                dot(canvas, jar_x + 1, shelf_y - 9, RAMPS["clover_flower"][2])


def letter_goods(canvas, x0, x1, top, bottom, rng):
    """La poste : l'affiche bleue et jaune, les colis ficelés, la balance."""
    poster = box(canvas, x0 + 2, top, x0 + 13, top + 14)
    canvas.paint(poster, to_ramp(0.55 - 0.2 * (canvas.ys - top) / 14, RAMPS["boat_blue"]))
    canvas.paint(box(canvas, x0 + 4, top + 3, x0 + 11, top + 6), RAMPS["buttercup"][3])
    canvas.paint(box(canvas, x0 + 5, top + 9, x0 + 10, top + 11), RAMPS["whitewash"][5])
    for parcel_x in range(x0 + 16, x1 - 6, 9):
        height = int(rng.integers(5, 9))
        parcel = box(canvas, parcel_x, bottom - height, parcel_x + 7, bottom - 1)
        canvas.paint(parcel, to_ramp(0.62 - 0.25 * (canvas.xs - parcel_x) / 7 + 0.15 * (canvas.ys == bottom - height), RAMPS["sand"]))
        canvas.paint(parcel & ((canvas.xs == parcel_x + 3) | (canvas.ys == bottom - height + 3)), RAMPS["shutter_red"][3])
        outline(canvas, parcel)


def fish_goods(canvas, x0, x1, top, bottom, rng):
    """Le fumoir : anguilles fumées dorées pendues à une tringle, harengs saurs en brochettes."""
    canvas.paint(box(canvas, x0, top, x1, top), RAMPS["iron"][2])
    for eel_x in range(x0 + 2, x1 - 1, 4):
        length = int(rng.integers(12, 18))
        for step in range(length):
            x = eel_x + int(round(np.sin(step * 0.5 + eel_x) * 0.8))
            canvas.paint(box(canvas, x, top + 1 + step, x + 1, top + 1 + step), to_ramp(0.75 - 0.4 * step / length, RAMPS["oilskin"]))
    for herring_x in range(x0 + 3, x1 - 4, 7):
        ball(canvas, herring_x, bottom - 3, 2.6, RAMPS["shell_orange"], squash=1.8)


GOODS = {"fruit": fruit_goods, "bread": bread_goods, "jars": jar_goods, "letters": letter_goods, "fish": fish_goods}


# Les enseignes en potence : un panneau découpé, peint d'un motif (pas de texte : le bandeau porte le nom).
SIGN_DRAWINGS = {
    "mug": (["..ooo..", ".XXXXX.", ".XXXXXX", ".XXXX.X", ".XXXXXX", ".XXXXX.", "..XXX.."], "buttercup"),
    "bread": (["...XXXX.", "..XoXoXX", ".XXXXXXX", "XXoXoXX.", "XXXXXX..", ".XXX...."], "oilskin"),
    "mortar": (["......X", ".....X.", "XXXXXXX", ".XXXXX.", ".XXXXX.", "..XXX..", ".XXXXX."], "whitewash"),
    "letter": (["XXXXXXXX", "XX....XX", "X.X..X.X", "X..XX..X", "X......X", "XXXXXXXX"], "whitewash"),
    "fish": (["...XXX...", ".XXXXXX.X", "XoXXXXXXX", ".XXXXXX.X", "...XXX..."], "shell_orange"),
    "seal": (["........", "XXo.....", "XXXX....", ".XXXXX..", "..XXXXXX", "...X..XX"], "slate"),
    "wrench": (["......XX", ".....X.o", "....XXX.", "...XXX..", "..XXX...", ".XXX....", "X.X.....", "XX......"], "iron"),
    "boat": (["...X....", "...XX...", "...XXX..", "...X....", "XXXXXXXX", ".XXXXXX."], "oak"),
    "carrot": (["..X.X..", "...X...", "..XXX..", "..XXX..", "...X...", "...X..."], "shell_orange"),
    "pinwheel": (["X..X", ".XX.", ".XX.", "X..X"], "geranium"),
}


def icon_sign(canvas, x, y, icon, board="oak", field="wash_ochre", swing=0):
    """Une enseigne en potence : console de fer forgé à volute, panneau de bois mouluré, motif peint en couleurs.
    `swing` : le panneau balancé d'autant de points vers l'est (D33), ses anneaux penchés."""
    iron, wood = RAMPS["iron"], RAMPS[board]
    rows, ramp_name = SIGN_DRAWINGS[icon]
    width = max(11, len(rows[0]) + 6)
    height = len(rows) + 8
    canvas.paint(box(canvas, x, y, x + width + 3, y + 1), iron[1])
    canvas.paint(box(canvas, x, y - 3, x + 1, y + 5), iron[0])
    curl = np.abs(np.hypot(canvas.xs + 0.5 - (x + 5), canvas.ys + 0.5 - (y - 2)) - 2.5) < 0.7
    canvas.paint(curl & (canvas.ys < y), iron[1])
    bend = int(swing / 2)                                                         # l'anneau, penché vers le panneau
    for hook in (x + 5, x + width):
        canvas.paint(box(canvas, min(hook, hook + bend), y + 2, max(hook, hook + bend), y + 2) | box(canvas, hook + swing, y + 3, hook + swing, y + 3),
                     iron[0])
    x += swing                                                                    # le panneau, sous ses anneaux
    panel = box(canvas, x + 3, y + 4, x + width + 2, y + 4 + height)
    canvas.paint(panel, to_ramp(0.6 - 0.25 * (canvas.ys > y + height) - 0.12 * (canvas.xs > x + width), wood), normal=parts.FACADE_NORMAL)
    inner = box(canvas, x + 5, y + 6, x + width, y + 2 + height)
    canvas.paint(inner, to_ramp(0.75 - 0.2 * (canvas.ys - y - 6) / height - 0.1 * (canvas.xs > x + width - 2), RAMPS[field]))
    ramp = RAMPS[ramp_name]
    left, top = x + 3 + (width - len(rows[0])) // 2 + 1, y + 8
    for row, line in enumerate(rows):
        for column, mark in enumerate(line):
            if mark != ".":
                shade = ramp[-1] if mark == "o" else ramp[max(1, len(ramp) - 3 - (row * 3) // len(rows))]
                dot(canvas, left + column, top + row, shade)
    outline(canvas, panel)


def letterbox(canvas, x, y):
    """La boîte aux lettres jaune de la poste, scellée au mur : fente, cor de postillon, levée."""
    yellow = RAMPS["buttercup"]
    body = box(canvas, x, y, x + 9, y + 13)
    canvas.paint(body, to_ramp(0.75 - 0.3 * (canvas.xs - x) / 9 - 0.12 * (canvas.ys - y) / 13, yellow), normal=parts.FACADE_NORMAL)
    canvas.paint(box(canvas, x - 1, y - 2, x + 10, y), to_ramp(0.8 - 0.3 * (canvas.xs - x) / 10, yellow), normal=parts.UP)
    canvas.paint(box(canvas, x + 2, y + 3, x + 7, y + 3), RAMPS["tar"][0])
    horn = np.abs(np.hypot(canvas.xs + 0.5 - (x + 5), canvas.ys + 0.5 - (y + 8)) - 2.2) < 0.7
    canvas.paint(horn & body, RAMPS["boat_blue"][2])
    outline(canvas, body | box(canvas, x - 1, y - 2, x + 10, y))


def pinwheel(canvas, x, y, rng, turn=0.0):
    """Le moulinet du Minot, planté dans la jardinière : quatre ailes de papier de couleur sur son bâton, chacune un
    triangle du moyeu à sa pointe, replié vers l'aile suivante (le pli plus sombre). `turn` : l'angle dont il a
    tourné, en degrés, vers la droite de l'écran (D33)."""
    canvas.paint(box(canvas, x, y, x, y + 12), RAMPS["oak"][3])
    across, down = canvas.xs - x, canvas.ys - y                                    # depuis le moyeu
    blades = np.zeros(canvas.xs.shape, bool)
    for index, name in enumerate(("geranium", "buttercup", "boat_blue", "fen")):
        angle = np.radians(225 + 90 * index + turn)
        tip_x, tip_y = 5.4 * np.cos(angle), 5.4 * np.sin(angle)
        fold_x, fold_y = 2.6 * np.cos(angle + np.pi / 2), 2.6 * np.sin(angle + np.pi / 2)
        sides = (tip_x * down - tip_y * across, (fold_x - tip_x) * (down - tip_y) - (fold_y - tip_y) * (across - tip_x),
                 -fold_x * (down - fold_y) + fold_y * (across - fold_x))
        blade = (sides[0] >= -1.2) & (sides[1] >= -1.2) & (sides[2] >= -1.2) & ~blades
        sweep = np.mod(np.arctan2(down, across) - angle, 2 * np.pi)                # de la pointe vers le pli
        canvas.paint(blade, to_ramp(0.8 - 0.4 * np.clip(sweep / (np.pi / 2), 0, 1), RAMPS[name]))
        blades |= blade
    dot(canvas, x, y, RAMPS["whitewash"][6])
    outline(canvas, blades | box(canvas, x, y, x, y))


def eel_rack(canvas, x0, x1, foot):
    """Le séchoir du fumoir : deux poteaux, une perche, des anguilles et des harengs pendus."""
    oak = RAMPS["oak"]
    for post in (x0, x1 - 1):
        canvas.paint(box(canvas, post, foot - 30, post + 1, foot), to_ramp(0.6 - 0.2 * (post > x0), oak), normal=parts.FACADE_NORMAL)
    canvas.paint(box(canvas, x0, foot - 30, x1, foot - 29), oak[4])
    for index, eel_x in enumerate(range(x0 + 3, x1 - 2, 3)):
        length = 14 + (index * 7) % 6
        for step in range(length):
            x = eel_x + int(round(np.sin(step * 0.45 + index) * 0.7))
            colour = to_ramp(np.array(0.72 - 0.45 * step / length), RAMPS["oilskin" if index % 3 else "wrack_brown"])
            canvas.paint(box(canvas, x, foot - 28 + step, x, foot - 28 + step), colour)
    darken(canvas, box(canvas, x0 + 2, foot - 2, x1 + 2, foot + 2), (0.75, 0.75, 0.85))


def belfry(canvas, geo, x, top, half, rng):
    """Le beffroi de la mairie, en avant-corps au milieu de la façade, du pavé jusqu'au ciel : fût de brique à chaînes
    d'angle de pierre, haute fenêtre, cadran doré, chambre des cloches à arcades, bulbe d'ardoise, lanternon et
    girouette. `x` : son axe ; `top` : la pointe de la girouette. Rend le masque du fût (la porte se peint dessus)."""
    brick = RAMPS["brick"]
    shaft_top, shaft_bottom = top + 92, geo.foot - 1
    shaft = box(canvas, x - half, shaft_top, x + half - 1, shaft_bottom)
    brick_wall(canvas, shaft, geo.foot, x - half, x + half - 1, "brick", 77)
    darken(canvas, (geo.roof | geo.wall) & box(canvas, x + half, shaft_top + 8, x + half + 6, shaft_bottom) & ~shaft, (0.7, 0.7, 0.82))
    for corner in (x - half, x + half - 4):                                       # les chaînes d'angle de pierre
        quoin = box(canvas, corner, shaft_top, corner + 3, shaft_bottom) & (((shaft_bottom - canvas.ys) // 7) % 2 == 0)
        canvas.paint(quoin, to_ramp(0.85 - 0.3 * (corner > x) - 0.1 * ((shaft_bottom - canvas.ys) % 7 == 6), RAMPS["whitewash"]), normal=parts.FACADE_NORMAL)
    for band in (geo.floor, geo.eave):                                            # les cordons du fût
        canvas.paint(box(canvas, x - half - 1, band - 1, x + half, band), RAMPS["whitewash"][6], normal=parts.UP)
        canvas.paint(box(canvas, x - half - 1, band + 1, x + half, band + 1), RAMPS["whitewash"][3])
    bits.sash_window(canvas, x - 7, geo.eave - 46, x + 6, geo.eave - 6, curtain="shutter_red", arched=True, rng=rng)
    bits.clock_face(canvas, x, shaft_top + 20, min(11, half - 4), hour=10, minute=8)
    chamber_top = shaft_top - 26                                                    # la chambre des cloches
    chamber = box(canvas, x - half + 2, chamber_top, x + half - 3, shaft_top - 1)
    across = (canvas.xs - (x - half)) / (2 * half)
    canvas.paint(chamber, to_ramp(0.8 - 0.3 * across, RAMPS["whitewash"]), normal=parts.FACADE_NORMAL)
    for arch_x in (x - half // 2, x + half // 2 - 1):
        opening = (box(canvas, arch_x - 3, chamber_top + 9, arch_x + 3, shaft_top - 3)
                   | box(canvas, arch_x - 3, chamber_top + 5, arch_x + 3, chamber_top + 9) & (np.hypot(canvas.xs + 0.5 - arch_x - 0.5, canvas.ys + 0.5 - (chamber_top + 9)) <= 3.6))
        canvas.paint(opening, RAMPS["cave_dark"][1])
        bell = box(canvas, arch_x - 2, chamber_top + 9, arch_x + 3, chamber_top + 15) & (np.abs(canvas.xs + 0.5 - arch_x - 0.5) <= 1 + (canvas.ys - chamber_top - 9) * 0.35)
        canvas.paint(bell, to_ramp(0.8 - 0.35 * (canvas.xs > arch_x), RAMPS["trefoil"]))
    canvas.paint(box(canvas, x - half - 1, shaft_top - 2, x + half, shaft_top), RAMPS["whitewash"][6], normal=parts.UP)
    canvas.paint(box(canvas, x - half + 1, chamber_top - 2, x + half - 2, chamber_top), RAMPS["whitewash"][5], normal=parts.UP)
    for pinnacle in (x - half - 1, x + half - 2):                                  # les échauguettes des angles
        turret = box(canvas, pinnacle, shaft_top - 10, pinnacle + 2, shaft_top - 2)
        canvas.paint(turret, to_ramp(0.75 - 0.3 * (pinnacle > x), RAMPS["whitewash"]))
        cone = (canvas.ys >= shaft_top - 16) & (canvas.ys < shaft_top - 10) & (np.abs(canvas.xs + 0.5 - pinnacle - 1.5) <= (canvas.ys - shaft_top + 16) * 0.35)
        canvas.paint(cone, RAMPS["slate"][3 if pinnacle < x else 1])
    bulb_base, bulb_top = chamber_top - 2, top + 18                                  # le bulbe d'ardoise
    ratio = (canvas.ys - bulb_top) / max(bulb_base - bulb_top, 1)
    profile = (half - 2) * np.where(ratio > 0.45, 0.85 + 0.15 * np.sin(np.clip((1 - ratio) / 0.55, 0, 1) * np.pi / 2),
                                     np.sin(np.clip(ratio / 0.45, 0, 1) * np.pi / 2) ** 1.6)
    bulb = (canvas.ys >= bulb_top) & (canvas.ys <= bulb_base) & (np.abs(canvas.xs + 0.5 - x) <= profile)
    side = (canvas.xs + 0.5 - x) / np.maximum(profile, 1)
    canvas.paint(bulb, to_ramp(0.62 - 0.45 * side + 0.1 * ((canvas.ys - bulb_top) % 5 == 0) - 0.08 * (np.abs(side * 6) % 2 < 0.4), RAMPS["slate"]),
                 normal=np.stack([side, np.full_like(side, 0.5), np.full_like(side, 0.7)], -1), height=geo.foot - canvas.ys)
    canvas.paint(bulb & (np.abs(side) < 0.12), RAMPS["verdigris"][4])
    lantern_box = box(canvas, x - 3, top + 9, x + 2, bulb_top)
    canvas.paint(lantern_box, to_ramp(0.8 - 0.4 * (canvas.xs > x - 0.5), RAMPS["whitewash"]))
    canvas.paint(box(canvas, x - 1, top + 11, x, bulb_top - 2), RAMPS["cave_dark"][2])
    canvas.paint(box(canvas, x - 3, top + 7, x + 2, top + 8), RAMPS["slate"][3])
    gold = RAMPS["trefoil"]
    canvas.paint(box(canvas, x - 1, top, x - 1, top + 6), gold[1])
    ball(canvas, x - 0.5, top + 5, 1.5, gold)
    canvas.paint(box(canvas, x, top + 1, x + 5, top + 3) & ((canvas.xs + canvas.ys) % 3 != 0), gold[2])     # le lion de la girouette
    outline(canvas, shaft | chamber | bulb | lantern_box)
    return shaft


def bell_cote(canvas, x, base, rng, swing=0.0):
    """Le clocheton de l'école, sur le faîtage : deux montants, la petite cloche, son toit pointu d'ardoise, la croix.
    `swing` : la cloche balancée d'autant de degrés autour de son joug (D33), le battant à la traîne."""
    oak, slate = RAMPS["oak"], RAMPS["slate"]
    posts = box(canvas, x - 7, base - 20, x - 6, base) | box(canvas, x + 5, base - 20, x + 6, base)
    canvas.paint(posts, to_ramp(0.6 - 0.25 * (canvas.xs > x), oak), normal=parts.FACADE_NORMAL)
    canvas.paint(box(canvas, x - 7, base - 2, x + 6, base), oak[4], normal=parts.UP)
    across, down = canvas.xs + 0.5 - x, canvas.ys + 0.5 - (base - 16)              # depuis l'axe et le haut de la cloche
    clapper_x, clapper_y = -0.5, 8.5
    if swing:                                                                      # autour du joug, un point au-dessus
        turn, lag = np.radians(swing), np.radians(swing * 0.4)
        across, down = across * np.cos(turn) + (down + 1) * np.sin(turn), -across * np.sin(turn) + (down + 1) * np.cos(turn) - 1
        clapper_x, clapper_y = -0.5 * np.cos(lag) - 9.5 * np.sin(lag), -0.5 * np.sin(lag) + 9.5 * np.cos(lag) - 1
    bell = (np.abs(across) <= 2.5) & (down >= 0.5) & (down <= 7.5) & (np.abs(across) <= 1.5 + (down - 0.5) * 0.3)
    canvas.paint(bell, to_ramp(0.78 - 0.35 * (across > 0), RAMPS["trefoil"]))
    dot(canvas, int(np.floor(x + clapper_x)), int(np.floor(base - 16 + clapper_y)), RAMPS["iron"][1])
    spire = (canvas.ys >= base - 36) & (canvas.ys <= base - 19) & (np.abs(canvas.xs + 0.5 - x) <= (canvas.ys - base + 36) * 0.55)
    canvas.paint(spire, to_ramp(np.where(canvas.xs < x, 0.66, 0.38) + 0.1 * ((canvas.ys % 3) == 0), slate), normal=parts.UP)
    canvas.paint(box(canvas, x - 1, base - 44, x - 1, base - 36) | box(canvas, x - 3, base - 41, x + 1, base - 41), RAMPS["iron"][2])
    outline(canvas, posts | bell | spire)


def chapel_tower(canvas, geo, x, half, top, rng):
    """Le clocher-porche de la chapelle, en avant du pignon : tour de pierre à contreforts, abat-sons, horloge, flèche
    d'ardoise octogonale, coq doré."""
    shaft_top = top + 64
    shaft = box(canvas, x - half, shaft_top, x + half - 1, geo.foot - 1)
    stone_wall(canvas, shaft, geo.foot, x - half, x + half - 1, 41)                 # la même pierre que la nef
    darken(canvas, shaft & (canvas.xs >= x + half // 3), (0.84, 0.84, 0.92))          # la tour avance : son flanc à l'ombre
    canvas.paint(shaft & (canvas.xs <= x - half + 1), RAMPS["chalk"][6])
    darken(canvas, (geo.wall | geo.roof) & box(canvas, x + half, shaft_top, x + half + 5, geo.foot) & ~shaft, (0.72, 0.72, 0.84))
    for band in range(shaft_top + 34, geo.foot - 20, 30):                         # les larmiers
        canvas.paint(box(canvas, x - half - 1, band, x + half, band + 1), RAMPS["chalk"][6], normal=parts.UP)
        canvas.paint(box(canvas, x - half - 1, band + 2, x + half, band + 2), RAMPS["chalk_warm"][2])
    for louvre_y in (shaft_top + 8, shaft_top + 22):                             # les abat-sons
        opening = box(canvas, x - 4, louvre_y, x + 3, louvre_y + 10) & (
            (np.hypot(canvas.xs + 0.5 - x, canvas.ys + 0.5 - (louvre_y + 4)) <= 4) | (canvas.ys >= louvre_y + 4))
        canvas.paint(opening, RAMPS["cave_dark"][1])
        canvas.paint(opening & ((canvas.ys - louvre_y) % 3 == 0) & (canvas.ys > louvre_y + 3), RAMPS["oak"][2])
    bits.clock_face(canvas, x, shaft_top + 44, 7, hour=3, minute=40)
    canvas.paint(box(canvas, x - half - 1, shaft_top - 2, x + half, shaft_top), RAMPS["chalk"][6], normal=parts.UP)
    for pinnacle in (x - half, x + half - 3):
        canvas.paint(box(canvas, pinnacle, shaft_top - 8, pinnacle + 2, shaft_top - 2), to_ramp(0.8 - 0.3 * (pinnacle > x), RAMPS["chalk_warm"]))
        dot(canvas, pinnacle + 1, shaft_top - 9, RAMPS["chalk"][6])
    spire = (canvas.ys >= top + 6) & (canvas.ys < shaft_top - 2) & (np.abs(canvas.xs + 0.5 - x) <= (canvas.ys - top - 6) / max(shaft_top - top - 8, 1) * (half - 2))
    side = (canvas.xs + 0.5 - x) / max(half - 2, 1)
    facets = np.where(side < -0.35, 0.72, np.where(side < 0.35, 0.52, 0.32))
    canvas.paint(spire, to_ramp(facets + 0.06 * ((canvas.ys % 4) == 0), RAMPS["slate"]), normal=parts.UP, height=geo.foot - canvas.ys)
    gold = RAMPS["trefoil"]
    canvas.paint(box(canvas, x - 1, top - 2, x - 1, top + 6) | box(canvas, x - 3, top + 1, x + 1, top + 1), gold[1])
    canvas.paint(box(canvas, x - 2, top - 5, x + 2, top - 3) | box(canvas, x + 1, top - 6, x + 2, top - 6), gold[2])
    outline(canvas, shaft | spire)


def boat_shed(canvas, geo, x0, x1, rng):
    """Le grand portail ouvert du chantier : l'ombre du hangar, une bacôve en construction sur ses tréteaux, ses
    membrures, des planches debout et le jour qui passe entre les planches du fond."""
    foot = geo.foot
    top = foot - 50
    bay = box(canvas, x0, top, x1, foot - 1)
    canvas.paint(bay, to_ramp(0.16 + 0.12 * ((canvas.xs - x0) % 9 == 0) + 0.08 * (canvas.ys > foot - 12), RAMPS["cave_dark"]))
    light = bay & ((canvas.xs - x0) % 9 == 4) & (canvas.ys < foot - 24) & (noise_2d(canvas, 1, 3, 5) > 0.55)
    canvas.paint(light, RAMPS["sand"][4])
    hull_top, hull_bottom = foot - 26, foot - 12                                  # la bacôve : fond plat, bouts relevés
    across = (canvas.xs - x0) / max(x1 - x0, 1)
    sheer = hull_top + 6 * np.sin(np.pi * np.clip(across, 0, 1)) - 2
    hull = bay & (canvas.ys >= sheer) & (canvas.ys <= hull_bottom) & (canvas.xs > x0 + 4) & (canvas.xs < x1 - 4)
    planks = ((canvas.ys - sheer) // 3).astype(int)
    canvas.paint(hull & (planks < 3), to_ramp(0.66 - 0.08 * planks - 0.2 * across + 0.05 * (noise_2d(canvas, 9, 1, 3) - 0.5), RAMPS["oak"]))
    frames = hull & (planks >= 3) & ((canvas.xs - x0) % 7 < 2)
    canvas.paint(frames, to_ramp(0.55 - 0.2 * across, RAMPS["wood"]))
    for trestle in (x0 + 14, x1 - 16):
        legs = box(canvas, trestle, hull_bottom + 1, trestle + 1, foot - 2) | box(canvas, trestle + 8, hull_bottom + 1, trestle + 9, foot - 2)
        canvas.paint(legs | box(canvas, trestle - 1, hull_bottom + 1, trestle + 10, hull_bottom + 2), RAMPS["wood"][3])
    for plank_x in range(x1 - 10, x1 - 2, 3):
        canvas.paint(box(canvas, plank_x, top + 4, plank_x + 1, foot - 2), to_ramp(0.7 - 0.1 * (plank_x % 2), RAMPS["sand"]))
    frame = box(canvas, x0 - 3, top - 4, x1 + 3, top - 1) | box(canvas, x0 - 3, top, x0 - 1, foot - 1) | box(canvas, x1 + 1, top, x1 + 3, foot - 1)
    canvas.paint(frame, to_ramp(0.62 - 0.2 * (canvas.xs > (x0 + x1) / 2), RAMPS["oak"]), normal=parts.FACADE_NORMAL)
    darken(canvas, bay & (canvas.ys < top + 4))
    outline(canvas, frame | hull)


def lantern(canvas, x, y):
    """Une lanterne d'applique sur sa potence (la fiche du moteur porte sa lampe)."""
    glow = box(canvas, x - 2, y - 4, x + 1, y + 3)
    canvas.paint(glow, RAMPS["trefoil"][1])
    canvas.paint(glow & ((canvas.ys == y - 4) | (canvas.ys == y + 3) | (canvas.xs == x + 1)), RAMPS["iron"][0])
    canvas.paint(box(canvas, x - 1, y - 3, x - 1, y), RAMPS["trefoil"][2])
    canvas.paint(box(canvas, x - 4, y - 2, x - 3, y - 2), RAMPS["iron"][1])
    canvas.paint(box(canvas, x - 1, y - 6, x, y - 5), RAMPS["iron"][0])
    outline(canvas, glow)


def ladder(canvas, x, top, foot):
    """Une échelle de bois appuyée au mur."""
    rails = box(canvas, x, top, x, foot) | box(canvas, x + 6, top, x + 6, foot)
    rungs = box(canvas, x, top, x + 6, foot) & ((canvas.ys - top) % 5 == 2)
    canvas.paint(rails | rungs, to_ramp(0.65 - 0.2 * (canvas.xs > x + 3), RAMPS["wood"]), normal=parts.FACADE_NORMAL)
    darken(canvas, shift(rails | rungs, 0, 2) & ~(rails | rungs) & (canvas.rgba[..., 3] > 0))


def bale(canvas, x0, foot, width=16):
    """Une botte de paille, ficelée."""
    body = box(canvas, x0, foot - 9, x0 + width, foot)
    canvas.paint(body, to_ramp(0.7 - 0.3 * (canvas.xs - x0) / width + 0.2 * (noise_2d(canvas, 1, 3, x0) - 0.5) - 0.2 * (canvas.ys > foot - 3), RAMPS["straw"]),
                 normal=parts.FACADE_NORMAL, height=foot - canvas.ys)
    canvas.paint(body & (canvas.ys == foot - 9), RAMPS["straw"][-1])
    canvas.paint(body & ((canvas.xs == x0 + width // 3) | (canvas.xs == x0 + 2 * width // 3)), RAMPS["wrack_brown"][2])
    outline(canvas, body)


def stained_rose(canvas, x, y, radius):
    """La rose de la chapelle : remplage de pierre, verres bleus, rouges, or."""
    distance = np.hypot(canvas.xs + 0.5 - x, canvas.ys + 0.5 - y)
    angle = np.arctan2(canvas.ys + 0.5 - y, canvas.xs + 0.5 - x)
    ring = distance <= radius
    canvas.paint(ring, to_ramp(0.8 - 0.3 * (canvas.xs > x), RAMPS["chalk_warm"]), normal=parts.FACADE_NORMAL)
    glass = distance <= radius - 2
    petal = (np.floor((angle + np.pi) / (np.pi / 4)) % 3).astype(int)
    for index, ramp in enumerate(("boat_blue", "geranium", "buttercup")):
        canvas.paint(glass & (petal == index), to_ramp(0.6 - 0.25 * distance / radius, RAMPS[ramp]))
    tracery = glass & ((np.abs(((angle + np.pi) / (np.pi / 4)) % 1 - 0.5) > 0.42) | (np.abs(distance - radius * 0.45) < 0.6))
    canvas.paint(tracery, RAMPS["chalk"][5])
    dot(canvas, int(x), int(y), RAMPS["buttercup"][-1])
    outline(canvas, ring)


def lancet(canvas, x, y_top, y_bottom, half=4):
    """Une fenêtre en tiers-point (la nef) : vitrail en losanges, plomb."""
    shape = box(canvas, x - half, y_top, x + half - 1, y_bottom) & (
        (canvas.ys >= y_top + half) | (np.hypot(np.abs(canvas.xs + 0.5 - x) + half * 0.6, canvas.ys + 0.5 - (y_top + half)) <= half * 1.6))
    diamond = ((canvas.xs + canvas.ys) % 6 < 1) | ((canvas.xs - canvas.ys) % 6 < 1)
    colours = to_ramp(0.55 - 0.3 * (canvas.ys - y_top) / max(y_bottom - y_top, 1) + 0.2 * ((canvas.xs + canvas.ys) // 6 % 2), RAMPS["boat_blue"])
    canvas.paint(shape, colours)
    canvas.paint(shape & ((canvas.xs + canvas.ys) // 6 % 3 == 0), RAMPS["geranium"][3])
    canvas.paint(shape & diamond, RAMPS["slate"][1])
    outline(canvas, shape)
