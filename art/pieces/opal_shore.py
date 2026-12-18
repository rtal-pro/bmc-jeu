"""Le rivage du jeu de tuiles Côte d'Opale (D15) : ce que la mer laisse sur le sable (coquillages, cailloux,
étoile de mer, varech, semés au hasard par le moteur), les flobarts tirés sur la plage, l'escalier taillé dans
la craie et l'entrée des grottes.

Rodolphe, le 17/12 : « ajouter un petit peu de coquillage », « l'entrée des grottes, en fait tous les points
d'intérêt devraient être beaucoup mieux travaillés ». Lumière du nord-ouest, cerne sombre autour des objets
(D14), ombre douce au pied. Le flobart est la barque à fond plat des pêcheurs de la Côte d'Opale, qu'on tire
sur le sable : bordé à clins peint, liston blanc ou rouge, fond goudronné, bancs, filet roulé, avirons.
"""
import numpy as np
from kit.canvas import grow, noise_2d, outline, shade, to_ramp, to_ramps
from kit.charter import RAMPS
from kit.house_parts import FACADE_NORMAL, UP
from kit.strokes import bezier, contact_shadow, dome_normal, ellipse, stroke
from pieces import Piece

SEED_FOOT = 14                         # le pied des petits objets semés (16 × 16 points, ancre 0,44 d'une case)


def lit(normal):
    return shade(normal[..., 0], normal[..., 1], normal[..., 2])


def pebble(canvas, x, y, radius_x, radius_y, ramp, angle=0.0, base=0.3):
    """Un caillou bombé : éclairé au nord-ouest, un point de brillance, son ombre."""
    contact_shadow(canvas, ellipse(canvas, x + 0.8, y + radius_y * 0.7, radius_x * 1.05, radius_y * 0.7)[0])
    body, major, minor = ellipse(canvas, x, y, radius_x, radius_y, angle)
    normal = dome_normal(major, minor)
    canvas.paint(body, to_ramp(base + 0.6 * lit(normal), RAMPS[ramp], 6), normal=normal)
    glint = body & ((major + 0.45) ** 2 + (minor + 0.45) ** 2 < 0.05)
    canvas.paint(glint, RAMPS[ramp][-1])
    return body


# ---------------------------------------------------------------- ce que la mer laisse sur le sable
def cockles(canvas):
    """Deux coques : des côtes rayonnantes depuis la charnière, une crème, une orangée."""
    for x, y, radius, ramp, angle in ((6, 9, 3.8, "shell", -0.3), (11.5, 11, 3.0, "shell_orange", 0.5)):
        contact_shadow(canvas, ellipse(canvas, x + 1, y + 1.6, radius, radius * 0.6)[0])
        body, major, minor = ellipse(canvas, x, y, radius, radius * 0.86, angle)
        rays = np.cos(9 * np.arctan2(major, minor + 1.1))
        normal = dome_normal(major, minor)
        canvas.paint(body, to_ramp(0.2 + 0.55 * lit(normal) + 0.1 * rays - 0.18 * (minor > 0.75), RAMPS[ramp], 6), normal=normal)
        canvas.paint(body & (np.abs(major) < 0.25) & (minor > 0.6), RAMPS[ramp][1])                     # la charnière
    outline(canvas, canvas.rgba[..., 3] == 255)


def mussels(canvas):
    """Deux moules bleu-noir, nacrées sur la crête, avec leurs stries de croissance."""
    for x, y, angle in ((7, 8, -0.5), (10, 11.5, 0.35)):
        contact_shadow(canvas, ellipse(canvas, x + 1, y + 1.4, 4.4, 1.6, angle)[0])
        body, major, minor = ellipse(canvas, x, y, 4.6, 2.0, angle)
        body &= ~((major > 0.55) & (np.abs(minor) > 1.6 * (1 - major)))                                     # la pointe
        normal = dome_normal(major * 0.8, minor)
        growth = np.cos(14 * np.hypot(major + 1, minor)) * 0.06
        canvas.paint(body, to_ramp(0.15 + 0.4 * lit(normal) + growth + 0.35 * ((minor > -0.55) & (minor < -0.2) & (major < 0.5)),
                                   RAMPS["mussel"], 6), normal=normal)
    outline(canvas, canvas.rgba[..., 3] == 255)


def whelk(canvas):
    """Un buccin : une coquille en spirale, rayée de bandes, l'ouverture sombre vers le bas."""
    contact_shadow(canvas, ellipse(canvas, 9, 11.5, 5.4, 1.8, -0.4)[0])
    body, major, minor = ellipse(canvas, 8, 8.5, 5.6, 2.8, -0.55)
    body &= np.abs(minor) < 1.15 * (1.08 - np.clip(major, -1, 1)) ** 0.8                               # la pointe de la spire
    normal = dome_normal(major * 0.7, minor)
    bands = np.sin(9 * major + 4 * minor)
    colours = to_ramps(0.25 + 0.55 * lit(normal) + 0.1 * bands, [RAMPS["shell"], RAMPS["shell_orange"]], (bands > 0.3).astype(float), 3, 6)
    canvas.paint(body, colours, normal=normal)
    mouth, _, _ = ellipse(canvas, 4.5, 11.2, 2.0, 1.2, -0.55)
    canvas.paint(mouth & body, to_ramp(np.full(mouth.shape, 0.3), RAMPS["shell"], 6))
    outline(canvas, canvas.rgba[..., 3] == 255)


def pebbles(canvas):
    """Trois galets : un silex noir, un bout de craie, un grès chaud."""
    pebble(canvas, 4.5, 10, 2.8, 2.1, "flint", 0.3, base=0.25)
    pebble(canvas, 10.5, 7.5, 3.2, 2.4, "chalk_warm", -0.2, base=0.35)
    pebble(canvas, 11.5, 12, 2.2, 1.6, "stone", 0.1, base=0.35)
    outline(canvas, canvas.rgba[..., 3] == 255)


def starfish(canvas):
    """Une étoile de mer : cinq bras, des granules clairs, le cœur plus sombre."""
    centre_x, centre_y = 8, 8
    dx, dy = canvas.xs + 0.5 - centre_x, (canvas.ys + 0.5 - centre_y) / 0.85
    angle, radius = np.arctan2(dy, dx) + 0.3, np.hypot(dx, dy)
    reach = 6.2 * (0.36 + 0.64 * np.abs(np.cos(2.5 * angle)) ** 1.6)
    contact_shadow(canvas, (np.hypot(dx - 1, dy - 1.2) < reach * 0.95))
    body = radius < reach
    arm = np.clip(radius / reach, 0, 1)
    normal = np.stack([dx / (radius + 1e-3) * arm * 0.7, dy / (radius + 1e-3) * arm * 0.7, np.ones_like(arm)], -1)
    grains = noise_2d(canvas, 1, 1, 461) > 0.72
    canvas.paint(body, to_ramp(0.3 + 0.45 * lit(normal) + 0.15 * grains - 0.15 * (radius < 1.6), RAMPS["starfish"], 6), normal=normal)
    outline(canvas, canvas.rgba[..., 3] == 255)


def wrack(canvas):
    """Du varech vésiculeux : des lanières brunes et olive, leurs vésicules brillantes."""
    rng = np.random.default_rng(471)
    contact_shadow(canvas, ellipse(canvas, 8.5, 11, 7, 2.6)[0], alpha=70)
    for index, (start, control, end) in enumerate((((2, 12), (6, 5), (13, 6)), ((3, 8), (9, 13), (14, 11)),
                                                   ((5, 13), (8, 9), (12, 3)), ((1, 10), (5, 9), (9, 12)))):
        strand, along = stroke(canvas, bezier(start, control, end), 1.8, 1.0)
        ramp = RAMPS["wrack_brown"] if index % 2 == 0 else RAMPS["algae"]
        canvas.paint(strand, to_ramp(0.35 + 0.3 * along + 0.1 * (canvas.ys < 8), ramp, 6), normal=UP)
        for fraction in rng.uniform(0.2, 0.9, 3):
            x, y = bezier(start, control, end, 20)[int(fraction * 19)]
            bladder, major, minor = ellipse(canvas, x, y, 1.3, 1.0)
            canvas.paint(bladder, to_ramp(0.45 + 0.4 * ((major < -0.2) & (minor < -0.2)), ramp, 6), normal=dome_normal(major, minor))
    outline(canvas, canvas.rgba[..., 3] == 255, factor=(0.35, 0.3, 0.35))


# ---------------------------------------------------------------- le flobart
def flobart(paint_ramp, stripe_ramp):
    def draw(canvas):
        centre_x, centre_y, half_length, half_height = 31.5, 17, 28.5, 10
        major = (canvas.xs + 0.5 - centre_x) / half_length
        y = canvas.ys + 0.5
        reach = np.where(major < 0, np.clip(1 - (-major) ** 3, 0, 1) ** 0.5, np.clip(1 - np.clip(major, 0, 1) ** 1.5, 0, 1) ** 0.8)
        deck_half = half_height * reach * (np.abs(major) <= 1)
        deck = np.abs(y - centre_y) < deck_half
        side_height = 9 * np.clip(1 - np.abs(major) ** 2.2, 0, 1) ** 0.6
        below = y - (centre_y + deck_half)
        side = (below >= 0) & (below < side_height) & (np.abs(major) < 1)
        # L'ombre sur le sable, au sud-est.
        contact_shadow(canvas, ellipse(canvas, centre_x + 3, centre_y + 12, half_length + 1, 7)[0], alpha=100)
        # Le flanc : bordé à clins (un trait sombre tous les 3 points), le liston de couleur, le fond goudronné.
        clinker = (below % 3) < 0.8
        flank_value = 0.62 - 0.035 * below - 0.18 * clinker - 0.15 * (major > 0.6) + 0.1 * (major < -0.6)
        canvas.paint(side, to_ramp(flank_value, RAMPS[paint_ramp], 6), normal=FACADE_NORMAL)
        canvas.paint(side & (below < 1.6), to_ramp(0.75 - 0.2 * (major > 0.5), RAMPS[stripe_ramp], 6), normal=FACADE_NORMAL)
        canvas.paint(side & (below > side_height - 2.2), to_ramp(0.5 - 0.1 * (major > 0.4), RAMPS["tar"], 6), normal=FACADE_NORMAL)
        # Le plat-bord (le liseré de chêne) et l'intérieur : le plancher, l'ombre sous le bord nord, les bancs.
        canvas.paint(deck, to_ramp(0.62 + 0.18 * (y < centre_y) - 0.1 * (major > 0.7), RAMPS["oak"], 6), normal=UP, height=6)
        inner_half = deck_half * 0.74 - 1.0
        inner = (np.abs(y - centre_y - 0.6) < inner_half) & (np.abs(major) < 0.9)
        from_top = y - (centre_y + 0.6 - inner_half)
        floor_value = 0.42 - 0.18 * (from_top < 3) - 0.08 * ((y % 3) < 0.8) + 0.05 * (major < 0)
        canvas.paint(inner, to_ramp(floor_value, RAMPS["wood"], 6), normal=UP, height=2)
        for bench_u in (-0.45, 0.22):
            bench = inner & (np.abs(major - bench_u) * half_length < 1.6)
            canvas.paint(bench, to_ramp(0.72 - 0.25 * (major > bench_u), RAMPS["oak"], 6), normal=UP, height=4)
            canvas.paint(inner & ~bench & ((major - bench_u) * half_length >= 1.6) & ((major - bench_u) * half_length < 2.6), RAMPS["wood"][1])
        # Le filet roulé à la poupe, les deux avirons couchés.
        net, net_u, net_v = ellipse(canvas, centre_x - 17, centre_y + 1.5, 4.6, 3.2)
        mesh = ((canvas.xs + canvas.ys) % 3 < 1) | ((canvas.xs - canvas.ys) % 3 < 1)
        canvas.paint(net & inner, to_ramp(0.35 + 0.45 * lit(dome_normal(net_u, net_v)) - 0.2 * mesh, RAMPS["chalk_cool"], 6), normal=UP, height=5)
        for offset in (-1.6, 1.6):
            oar, along = stroke(canvas, [(x, centre_y - 2 + offset + 0.12 * (x - 20)) for x in np.linspace(14, 50, 72)], 1.9)
            canvas.paint(oar & deck, to_ramp(0.75 - 0.25 * (offset > 0), RAMPS["oak"], 6), normal=UP, height=7)
            blade, _, _ = ellipse(canvas, 49, centre_y - 2 + offset + 3.6, 3.2, 1.3, 0.12)
            canvas.paint(blade & deck, to_ramp(0.82 - 0.25 * (offset > 0), RAMPS["oak"], 6), normal=UP, height=7)
        # L'étrave : la pièce de bois sombre à la proue, et l'immatriculation blanche sur le flanc.
        stem_post = (side | deck) & (major > 0.93)
        canvas.paint(stem_post, to_ramp(0.35 + 0.2 * (y < centre_y), RAMPS["wood"], 6))
        letters = side & (np.abs(canvas.xs - 16) < 3.5) & (below > 3) & (below < 5) & (canvas.xs % 2 == 0)
        canvas.paint(letters, RAMPS["chalk_cool"][-2])
        outline(canvas, canvas.rgba[..., 3] == 255)
    return draw


# ---------------------------------------------------------------- l'escalier taillé dans la craie
def stairs(canvas):
    """Des marches taillées dans la craie (posées à plat sur la falaise, src/tilesets/opal_coast.js) : le giron
    éclairé et usé au milieu, la contremarche dans l'ombre, les parois rugueuses où l'herbe s'accroche."""
    step = canvas.ys % 8
    tread, riser = step < 5, step >= 5
    rough = noise_2d(canvas, 2, 2, 481) - 0.5
    worn = np.clip(1 - np.abs(canvas.xs + 0.5 - 16) / 8, 0, 1)
    value = np.where(tread, 0.84 - 0.03 * step + 0.08 * (step == 0) - 0.08 * worn, 0.5 - 0.06 * (step - 5)) + 0.08 * rough
    hue = 0.5 + 0.35 * worn * tread - 0.3 * riser
    walls = (canvas.xs < 4) | (canvas.xs > 27)
    value = np.where(walls, 0.6 + 0.25 * (canvas.xs < 4) - 0.2 * (canvas.xs > 27) + 0.2 * rough, value)
    colours = to_ramps(value, [RAMPS["chalk_cool"], RAMPS["chalk"], RAMPS["chalk_warm"]], hue, 6, 6)
    normal = np.where(riser[..., None] & ~walls[..., None], FACADE_NORMAL, UP)
    canvas.paint(np.ones(step.shape, bool), colours, normal=normal)
    edge = ((canvas.xs == 4) | (canvas.xs == 27)) & ~walls
    canvas.paint(edge, to_ramp(np.full(edge.shape, 0.3), RAMPS["chalk_cool"], 6))
    grass = walls & (noise_2d(canvas, 1, 3, 482) > 0.72) & (step > 2)
    canvas.paint(grass, to_ramp(0.35 + 0.3 * (step < 5), RAMPS["meadow"], 6))


# ---------------------------------------------------------------- l'entrée de grotte
def cave_mouth(canvas):
    """L'entrée d'une grotte au pied de la falaise : une arche de craie, la nuit du dedans, l'eau qui monte
    jusqu'au fond, l'algue luminescente de l'histoire (des points turquoise), les rochers mouillés du seuil et
    le varech qui pend de la voûte."""
    centre_x, base, top = 32, 60, 13
    y = canvas.ys + 0.5
    half_width = 21 * np.sqrt(np.clip(1 - ((base - y) / (base - top)) ** 2, 0, 1)) + 1.6 * (noise_2d(canvas, 4, 6, 491) - 0.5) * 2
    opening = (np.abs(canvas.xs + 0.5 - centre_x) < half_width) & (y > top) & (y < 62)
    # L'arche : un anneau de craie irrégulier, la jambe gauche au soleil, la droite et la voûte dans l'ombre.
    rim = grow(opening, 3) | (grow(opening, 6) & (noise_2d(canvas, 3, 3, 492) > 0.45))
    frame = rim & ~opening
    left = canvas.xs < centre_x
    vault = frame & (y < top + 10)
    frame_value = 0.72 + 0.12 * left - 0.18 * ~left + 0.08 * (noise_2d(canvas, 2, 2, 493) - 0.5) - 0.12 * vault
    frame_value -= 0.25 * (grow(opening, 1) & frame)                                   # le bord de l'arche, dans l'ombre
    colours = to_ramps(frame_value, [RAMPS["chalk_cool"], RAMPS["chalk"], RAMPS["chalk_warm"]], 0.3 + 0.4 * left, 6, 6)
    canvas.paint(frame, colours, normal=np.where(left[..., None], np.array([-0.5, 0.4, 0.77]), np.array([0.5, 0.4, 0.77])))
    wet = frame & (y > 52)
    canvas.paint(wet, to_ramp(frame_value * 0.8, RAMPS["wet_chalk"], 6))
    canvas.paint(wet & (noise_2d(canvas, 2, 1.5, 494) > 0.55), to_ramp(frame_value * 0.75, RAMPS["algae"], 6))
    # Le dedans : de plus en plus sombre vers le fond (le centre haut de l'arche).
    depth = np.zeros(opening.shape)
    layer = opening.copy()
    for _ in range(9):
        layer = layer & ~grow(~layer)
        depth += layer
    rock = 0.62 - 0.065 * depth + 0.06 * (noise_2d(canvas, 2, 3, 495) - 0.5)
    canvas.paint(opening, to_ramp(rock, RAMPS["cave_dark"], 6))
    # L'eau du fond : sombre, des rides claires, le reflet de l'algue.
    water = opening & (y > 45)
    ripple = (np.sin(canvas.xs * 0.9 + canvas.ys * 2.6) > 0.82) & (noise_2d(canvas, 3, 2, 497) > 0.5)
    canvas.paint(water, to_ramp(0.12 + 0.012 * (y - 45) + 0.12 * ripple, RAMPS["sea"], 6))
    # L'algue luminescente : des grappes de points turquoise, chacune avec son halo.
    for x, gy in ((19, 40), (23, 30), (41, 27), (45, 38), (28, 22), (38, 44), (16, 47)):
        halo = (np.abs(canvas.xs + 0.5 - x) + np.abs(y - gy) < 3) & opening
        canvas.paint(halo, to_ramp(np.full(halo.shape, 0.25), RAMPS["glow"]))
        core = (np.abs(canvas.xs + 0.5 - x) + np.abs(y - gy) < 1.6) & opening
        canvas.paint(core, to_ramp(0.6 + 0.4 * ((canvas.xs < x) & (canvas.ys < gy)), RAMPS["glow"]))
        reflection = water & (np.abs(canvas.xs + 0.5 - x) < 1) & ((canvas.ys % 2) == 0) & (y > 48) & (y < 54)
        canvas.paint(reflection, RAMPS["glow"][1])
    # Le varech qui pend de la voûte.
    for x, length in ((22, 8), (27, 5), (36, 9), (42, 6)):
        start_y = top + 4 + 0.02 * (x - centre_x) ** 2
        strand, along = stroke(canvas, bezier((x, start_y), (x + 1.5, start_y + length / 2), (x - 0.5, start_y + length)), 1.4, 0.9)
        canvas.paint(strand, to_ramp(0.3 + 0.3 * along, RAMPS["wrack_brown"], 6))
    # Les rochers mouillés du seuil.
    rocks = np.zeros(opening.shape, bool)
    for x, gy, rx, ry in ((17, 58, 5, 3.5), (27, 60, 4, 2.6), (40, 59, 5.5, 3.2), (49, 57, 3.5, 2.8)):
        boulder, major, minor = ellipse(canvas, x, gy, rx, ry)
        normal = dome_normal(major, minor)
        canvas.paint(boulder, to_ramp(0.15 + 0.6 * lit(normal), RAMPS["wet_chalk"], 6), normal=normal)
        canvas.paint(boulder & (minor > 0.3) & (noise_2d(canvas, 1.5, 1, 496) > 0.45), to_ramp(0.4 + 0.2 * (major < 0), RAMPS["algae"], 6))
        canvas.paint(boulder & ((major + 0.4) ** 2 + (minor + 0.5) ** 2 < 0.06), RAMPS["chalk_cool"][-1])
        rocks |= boulder
    outline(canvas, rocks)


PIECES = [
    Piece("opal_shell_cockle", 0.5, 0.5, 0.25, 0.44, False, cockles),
    Piece("opal_shell_mussel", 0.5, 0.5, 0.25, 0.44, False, mussels),
    Piece("opal_shell_whelk", 0.5, 0.5, 0.25, 0.44, False, whelk),
    Piece("opal_pebbles", 0.5, 0.5, 0.25, 0.44, False, pebbles),
    Piece("opal_starfish", 0.5, 0.5, 0.25, 0.44, False, starfish),
    Piece("opal_wrack", 0.5, 0.5, 0.25, 0.44, False, wrack),
    Piece("boat", 2, 1.25, 0, 1.2, False, flobart("boat_blue", "chalk_cool")),
    Piece("boat_green", 2, 1.25, 0, 1.2, False, flobart("boat_green", "shutter_red")),
    Piece("opal_stairs", 1, 1, 0, 0, True, stairs),
    Piece("cave_mouth", 2, 2, 0, 1.94, False, cave_mouth),
]
