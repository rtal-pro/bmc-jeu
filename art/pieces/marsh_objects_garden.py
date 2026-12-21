"""Les objets du potager et de la prairie de fauche du marais audomarois (lot 8) : ce que le maraîcher laisse devant
l'abri de sa parcelle (une terre noire cultivée en planches, entre deux fossés) et ce que la fenaison laisse sur le pré.

- au potager : trois cageots de choux-fleurs empilés, un cageot vide renversé, le panier de poireaux, la brouette de
  terre et sa bêche (la brouette de pieces/marsh_cabins_3.py, chargée de terre au lieu de vase), la bêche et la
  fourche-bêche plantées, le châssis de semis vitré ;
- à la prairie de fauche : le meulon de foin et sa fourche, l'andain de foin coupé.

Un objet tient sur la case de son pied (la brouette déborde d'un tiers de case de chaque côté). Tous bloquent le passage,
sauf l'andain, couché à plat, qui se traverse. Vue de trois quarts depuis le sud, lumière du nord-ouest (charte), le pied
à ROW_FOOT comme l'arrosoir de pieces/marsh_gardens.py ; chaque objet cerné, posé sur son ombre de contact.
"""
import numpy as np
from kit.canvas import darken, noise_2d, outline, shift, to_ramp, to_ramps
from kit.charter import CELL, RAMPS
from kit.furniture import standing, wood
from kit.strokes import contact_shadow, dome_normal, ellipse, segment, stroke
from pieces import Piece
from pieces.marsh_cabins import FACADE, MUD, UP, box, dot, rod, tool
from pieces.marsh_cabins_3 import wheelbarrow
from pieces.marsh_gardens import GLAUCOUS, ROW_FOOT
from pieces.marsh_interior_shops import PALE_WOOD
from pieces.marsh_interior_trades_3 import wicker
from pieces.marsh_plants import leaf_blade

TALL_FOOT = ROW_FOOT + CELL                     # le pied d'un objet de deux cases de haut, en points
EARTH = RAMPS["fen_earth"]                      # la terre noire du potager
HAY = [RAMPS["straw"], RAMPS["fen_warm"]]       # le foin : la paille dorée, un reste de vert
PALE = [RAMPS[name] for name in PALE_WOOD]      # les rampes du bois blanc des cagettes (pieces/marsh_interior_shops.py)


def ramps_choice(mask, choice):
    """Le choix entre rampes voisines (kit.canvas.to_ramps), étendu à toute la toile."""
    return np.full(mask.shape, float(choice)) if np.ndim(choice) == 0 else choice


def lifted(canvas, mask, ground):
    """Remet à `mask` sa hauteur au-dessus du sol : un outil de pieces/marsh_cabins.py mesure la sienne depuis son manche,
    une feuille de pieces/marsh_plants.py depuis son pied."""
    canvas.height[mask] = np.clip(ground - canvas.ys[mask], 1, 255)


# ---------------------------------------------------------------- les cageots et leurs choux-fleurs

def cauliflowers(canvas, spots, radius, ground, seed, room):
    """Des choux-fleurs serrés dans un cageot (`room` : là où leurs feuilles peuvent aller) : d'abord toutes les
    collerettes de feuilles bleu-vert nervurées, puis les pommes blanc crème grenues, chacune cernée. Rend leur masque."""
    rng = np.random.default_rng(seed)
    leaves = np.zeros(canvas.xs.shape, bool)
    for x, y in spots:
        for angle in (-1.25, -0.5, 0.5, 1.25):
            leaf, major, minor = ellipse(canvas, x + np.sin(angle) * radius, y + 0.6 - 0.45 * radius * np.cos(angle), radius * 0.5,
                                         radius * 0.95, angle)
            leaf &= room
            value = 0.58 - 0.22 * minor - 0.14 * (angle > 0) + 0.14 * (np.abs(major) < 0.2)
            canvas.paint(leaf, to_ramps(value, GLAUCOUS, ramps_choice(leaf, rng.uniform(0.0, 0.5))), normal=dome_normal(major * 0.6, minor * 0.6),
                         height=standing(canvas, ground))
            leaves |= leaf
    outline(canvas, leaves)
    heads = leaves
    for index, (x, y) in enumerate(spots):
        curd, major, minor = ellipse(canvas, x, y, radius, radius * 0.8)
        florets = noise_2d(canvas, 1.5, 1.5, seed + index)
        canvas.paint(curd, to_ramp(0.84 - 0.3 * (major + minor) / 2 + 0.2 * (florets - 0.5), RAMPS["chalk_warm"]),
                     normal=dome_normal(major, minor), height=standing(canvas, ground) + 2)
        outline(canvas, curd)
        heads = heads | curd
    return heads


def glimpse(canvas, gaps, seed):
    """Ce qu'on voit par les jours d'un cageot plein : le noir du dedans, le bleu-vert d'une feuille, le blanc d'une pomme."""
    look = noise_2d(canvas, 3, 2, seed)
    canvas.paint(gaps, RAMPS["cave_dark"][3])
    canvas.paint(gaps & (look > 0.4), to_ramps(0.35 + 0.4 * look, GLAUCOUS, ramps_choice(gaps, 0.3)))
    canvas.paint(gaps & (look > 0.64), RAMPS["chalk_warm"][5])


def crate_face(canvas, x0, x1, top, base, ground, seed):
    """La face sud d'un cageot de bois blanc à claire-voie, plein de choux-fleurs : des lattes de deux points séparées par
    des jours d'un point où l'on voit les choux, ses deux montants d'angle plus sombres et cloués, le chant de la latte du
    haut au jour. Rend son masque."""
    face = box(canvas, x0, top, x1, base - 1)
    row = (canvas.ys - top) % 3
    across = (canvas.xs - x0) / max(x1 - x0, 1)
    posts = face & ((canvas.xs <= x0 + 1) | (canvas.xs >= x1 - 1))
    wood(canvas, face, 0.62 - 0.16 * across + 0.14 * (row == 0) - 0.1 * (row == 1), seed, FACADE, standing(canvas, ground), True, PALE_WOOD, 0.5)
    glimpse(canvas, face & (row == 2) & ~posts, seed + 1)
    wood(canvas, posts, 0.48 - 0.16 * (canvas.xs >= x1 - 1), seed + 3, FACADE, standing(canvas, ground), False, PALE_WOOD, 0.4)
    canvas.paint(box(canvas, x0, top, x1, top), to_ramps(0.95 - 0.25 * across, PALE, ramps_choice(face, 0.5)))
    for nail_y in range(top + 1, base - 1, 3):
        dot(canvas, x0 + 1, nail_y, RAMPS["slate"][4])
        dot(canvas, x1 - 1, nail_y, RAMPS["slate"][2])
    return face


def crates_cauliflower(canvas):
    """Trois cageots de choux-fleurs empilés de guingois devant l'abri : chacun pose sur celui du dessous, un peu décalé (on
    ne voit des deux du bas que leur face, les choux par les jours) ; le cageot du haut montre son dedans, ses trois pommes
    dans leurs feuilles, et une feuille qui retombe sur la latte."""
    width, tall, depth = 20, 8, 7
    contact_shadow(canvas, ellipse(canvas, 18, TALL_FOOT, 13, 2.4)[0], alpha=100)
    for level, x0 in enumerate((6, 8, 5)):
        base, top = TALL_FOOT - level * tall, TALL_FOOT - (level + 1) * tall
        if level == 2:                                                         # le dedans du cageot du haut
            inside = box(canvas, x0, top - depth, x0 + width - 1, top - 1)
            canvas.paint(inside, to_ramp(0.1 + 0.12 * (canvas.ys < top - depth + 3), RAMPS["wood"]), normal=UP, height=standing(canvas, TALL_FOOT))
            rims = inside & ((canvas.ys == top - depth) | (canvas.xs == x0) | (canvas.xs == x0 + width - 1))
            canvas.paint(rims, to_ramps(0.9 - 0.25 * (canvas.xs - x0) / width, PALE, ramps_choice(rims, 0.5)), normal=UP,
                         height=standing(canvas, TALL_FOOT))
            outline(canvas, inside)
            spots = ((x0 + 4.5, top - 4.2), (x0 + 15.2, top - 4.6), (x0 + 9.8, top - 2.4))       # deux au fond, une devant
            cauliflowers(canvas, spots, 3.7, TALL_FOOT, 43, box(canvas, x0 - 1, 0, x0 + width, top + 1))
        outline(canvas, crate_face(canvas, x0, x0 + width - 1, top, base, TALL_FOOT, 41 + 4 * level))
    drape, major, minor = ellipse(canvas, 17, TALL_FOOT - 3 * tall + 1.5, 2.6, 2.0, 0.4)
    canvas.paint(drape, to_ramps(0.55 - 0.3 * minor + 0.15 * (np.abs(major) < 0.2), GLAUCOUS, ramps_choice(drape, 0.3)), normal=UP,
                 height=standing(canvas, TALL_FOOT))
    outline(canvas, drape)


def fallen_leaf(canvas, x, y, length, angle, seed):
    """Une feuille de chou-fleur tombée à plat : le limbe bleu-vert gaufré au bord ondulé, sa côte claire."""
    leaf, major, minor = ellipse(canvas, x, y, length, length * 0.62, angle)
    blister = noise_2d(canvas, 1.5, 1.5, seed)
    leaf &= (major ** 2 + minor ** 2) < 0.8 + 0.4 * blister
    canvas.paint(leaf, to_ramps(0.55 - 0.25 * minor + 0.22 * (blister - 0.5), GLAUCOUS, ramps_choice(leaf, 0.3)), normal=UP, height=1)
    canvas.paint(leaf & (np.abs(minor) < 0.14) & (major > -0.9) & (major < 0.7), RAMPS["marram"][5])
    outline(canvas, leaf)


def crate_empty(canvas):
    """Un cageot vide renversé sur le côté, la gueule au sud : dessus, son flanc à lattes et, par les jours, le noir du
    dedans ; dans la gueule, encadrée des deux bouts pleins, le fond à claire-voie dans l'ombre où passe le jour, et le
    flanc du bas éclairé, une feuille oubliée dessus ; deux feuilles de chou-fleur tombées devant."""
    x0, x1 = 5, 24
    across = (canvas.xs - x0) / (x1 - x0)
    mouth_top = ROW_FOOT - 12                                                  # sa profondeur, couchée, devient sa hauteur
    lid_top = mouth_top - 7                                                    # et sa hauteur devient sa profondeur au sol
    contact_shadow(canvas, ellipse(canvas, 16, ROW_FOOT, 13, 2.4)[0], alpha=100)
    lid = box(canvas, x0, lid_top, x1, mouth_top - 1)
    row = (canvas.ys - lid_top) % 3
    ends = (canvas.xs <= x0 + 1) | (canvas.xs >= x1 - 1)
    wood(canvas, lid, 0.8 - 0.2 * across + 0.08 * (row == 0), 52, UP, standing(canvas, ROW_FOOT), True, PALE_WOOD, 0.5)
    canvas.paint(lid & (row == 2) & ~ends, RAMPS["cave_dark"][2])
    mouth = box(canvas, x0, mouth_top, x1, ROW_FOOT - 1)
    wood(canvas, mouth & ends, 0.66 - 0.2 * (canvas.xs >= x1 - 1), 53, FACADE, standing(canvas, ROW_FOOT), False, PALE_WOOD, 0.4)
    hollow = mouth & ~ends & (canvas.ys > mouth_top) & (canvas.ys < ROW_FOOT - 1)
    floor = hollow & (canvas.ys >= ROW_FOOT - 4)                               # le flanc du bas, vu de dessus
    back = hollow & ~floor                                                     # le fond du cageot, debout
    back_row = (canvas.ys - mouth_top) % 3
    wood(canvas, back, 0.16 + 0.03 * (canvas.ys - mouth_top), 54, FACADE, standing(canvas, ROW_FOOT), True, PALE_WOOD, 0.3)
    canvas.paint(back & (back_row == 0) & (canvas.ys > mouth_top + 2), to_ramp(0.35 + 0.1 * across, EARTH))      # le jour du fond
    canvas.paint(back & (canvas.ys <= mouth_top + 1), RAMPS["cave_dark"][1])                                  # l'ombre sous le flanc
    wood(canvas, floor, 0.42 + 0.06 * (canvas.ys - ROW_FOOT + 4), 55, UP, 1, True, PALE_WOOD, 0.4)
    canvas.paint(floor & (canvas.ys == ROW_FOOT - 3), RAMPS["cave_dark"][3])
    edges = mouth & ~ends & ((canvas.ys == mouth_top) | (canvas.ys == ROW_FOOT - 1))
    wood(canvas, edges, 0.92 - 0.2 * across, 56, UP, standing(canvas, ROW_FOOT), True, PALE_WOOD, 0.5)
    for nail_y in (mouth_top + 2, ROW_FOOT - 3):
        dot(canvas, x0 + 1, nail_y, RAMPS["slate"][4])
        dot(canvas, x1 - 1, nail_y, RAMPS["slate"][2])
    outline(canvas, lid | mouth)
    for x, y, length, angle, seed in ((16, ROW_FOOT - 3.2, 3.0, 0.15, 57), (27.6, 22, 4.0, 1.25, 58), (8.5, 29.6, 4.2, -0.3, 59)):
        fallen_leaf(canvas, x, y, length, angle, seed)

# ---------------------------------------------------------------- le panier de poireaux

def leek_bunch(canvas, x, rim_y, ground, count, spread, rng):
    """Une botte de poireaux debout : des fûts blancs serrés, liés d'un brin d'osier, qui verdissent en haut et s'ouvrent
    en feuilles bleu-vert (les feuilles des poireaux du potager, pieces/marsh_gardens.py). Rend le masque des fûts."""
    shafts = np.zeros(canvas.xs.shape, bool)
    for index in range(count):
        offset = (index - (count - 1) / 2) * 2.2
        lean = offset * spread
        foot_x, top = (x + offset, rim_y + 2), (x + offset + lean, rim_y - 12)
        shaft, along = stroke(canvas, segment(foot_x, top, 16), 2.4, 2.0)
        shaded = canvas.xs + 0.5 > x + offset + lean * along                 # la moitié est du fût, à l'ombre
        canvas.paint(shaft & (along < 0.66), to_ramp(0.95 - 0.22 * shaded - 0.1 * along, RAMPS["chalk_cool"]), normal=UP,
                     height=standing(canvas, ground))
        canvas.paint(shaft & (along >= 0.66), to_ramps(0.75 - 0.25 * shaded, [RAMPS["fern"], RAMPS["marram"]], ramps_choice(shaft, 0.5)),
                     normal=UP, height=standing(canvas, ground))
        shafts |= shaft
        before = canvas.rgba.copy()
        for side in (-1, 1, -1):
            leaf_blade(canvas, top[0], top[1] + 1, side * rng.uniform(3, 7) + lean, rng.uniform(8, 12), side * rng.uniform(1.5, 3.5), 2.0,
                       0.22 + rng.uniform(0, 0.12), rng.uniform(0, 0.6), GLAUCOUS)
        lifted(canvas, (canvas.rgba != before).any(-1), ground)               # une feuille mesure sa hauteur depuis son pied
    tie = shafts & (np.abs(canvas.ys + 0.5 - (rim_y - 3)) < 0.8)
    canvas.paint(tie, to_ramp(0.75 - 0.3 * (canvas.xs > x), RAMPS["straw"]))
    outline(canvas, shafts)
    return shafts


def basket_leeks(canvas):
    """Le panier d'osier rond à deux anses, plein de bottes de poireaux debout : la panse tressée éclairée à l'ouest, le
    bord roulé, le noir du dedans entre les fûts blancs, les feuilles bleu-vert en gerbe au-dessus."""
    rng = np.random.default_rng(61)
    centre, rim_y, half = 16, TALL_FOOT - 11, 10.5
    contact_shadow(canvas, ellipse(canvas, centre + 2, TALL_FOOT, 12, 2.4)[0], alpha=100)
    mouth = ellipse(canvas, centre, rim_y, half - 1, 3.2)[0]
    canvas.paint(mouth, RAMPS["cave_dark"][2], normal=UP, height=standing(canvas, TALL_FOOT))
    for x, count, spread in ((11, 3, -0.5), (21, 3, 0.5), (16, 4, 0.15)):                 # deux bottes au fond, une devant
        leek_bunch(canvas, x, rim_y - (0 if count == 4 else 1), TALL_FOOT, count, spread, rng)
    width = half - 1.6 * np.clip((canvas.ys - rim_y) / (TALL_FOOT - rim_y), 0, 1) ** 2
    belly = (np.abs(canvas.xs + 0.5 - centre) <= width) & (canvas.ys >= rim_y) & (canvas.ys < TALL_FOOT)
    belly &= ~((canvas.ys >= TALL_FOOT - 2) & (np.abs(canvas.xs + 0.5 - centre) > width - 2))           # le cul arrondi
    across = (canvas.xs + 0.5 - centre) / half
    wicker(canvas, belly, 0.6 - 0.32 * across, TALL_FOOT)
    rim, major, minor = ellipse(canvas, centre, rim_y, half + 0.5, 3.8)
    rim &= ~ellipse(canvas, centre, rim_y - 0.6, half - 1.5, 2.6)[0] & (canvas.ys >= rim_y - 1)
    canvas.paint(rim, to_ramps(0.86 - 0.32 * across - 0.12 * (minor > 0.4), [RAMPS["straw"], RAMPS["oak"]], ramps_choice(rim, 0.3)),
                 normal=UP, height=standing(canvas, TALL_FOOT))
    handles = np.zeros(canvas.xs.shape, bool)
    for side in (-1, 1):
        loop_x = centre + side * (half - 0.5)
        ring = np.abs(np.hypot((canvas.xs + 0.5 - loop_x) * 1.2, canvas.ys + 0.5 - (rim_y - 1)) - 3.2) < 0.9
        handles |= ring & (canvas.ys < rim_y) & ~mouth
    canvas.paint(handles, to_ramp(0.8 - 0.35 * (canvas.xs > centre) - 0.2 * (canvas.ys > rim_y - 3), RAMPS["straw"]), normal=UP,
                 height=standing(canvas, TALL_FOOT))
    outline(canvas, belly | rim | handles)


# ---------------------------------------------------------------- la brouette, la bêche et la fourche

def painted_with(canvas, ramps):
    """Les points peints dans une des rampes `ramps`, tons mêlés compris : la vase grise d'un dessin déjà fait."""
    levels = np.linspace(0, 1, 241)
    weights = np.array([65536, 256, 1])
    packed = canvas.rgb.astype(np.int64) @ weights
    known = np.unique(np.concatenate([to_ramp(levels, colours).astype(np.int64) @ weights for colours in ramps]))
    return np.isin(packed, known) & (canvas.rgba[..., 3] == 255)


def crumbly(canvas, mask, value, normal, height, seed):
    """De la terre noire ameublie : des grumeaux, leur dessus clair au nord-ouest, les creux presque noirs."""
    lumps = noise_2d(canvas, 2, 2, seed)
    lit = (lumps - shift(lumps, 1, 1)) * 4                                     # la pente du grumeau face à la lumière
    canvas.paint(mask, to_ramp(value + 0.3 * (lumps - 0.5) - 0.25 * lit, EARTH), normal=normal, height=height)
    canvas.paint(mask & (lumps > 0.7) & (lit < -0.05), EARTH[5])


def clod(canvas, x, y, radius_x, radius_y, ground, seed):
    """Une motte de terre noire retournée, au bord bosselé. Rend son masque."""
    mound, major, minor = ellipse(canvas, x, y, radius_x, radius_y)
    mound &= (major ** 2 + minor ** 2) < 0.75 + 0.5 * noise_2d(canvas, 2, 2, seed + 1)
    crumbly(canvas, mound, 0.32 - 0.2 * (major + minor) / 2, dome_normal(major, minor), np.clip(ground - canvas.ys, 1, 255), seed)
    return mound


def wheelbarrow_earth(canvas):
    """La brouette de bois de pieces/marsh_cabins_3.py, telle quelle, roue à l'ouest ; sa charge de vase grise repeinte en
    terre noire du potager, et la bêche plantée dedans, le manche penché vers les bras."""
    x0 = 11                                                                    # la caisse centrée sur la case du pied
    for x, y, radius_x, radius_y in ((x0 + 8, TALL_FOOT, 6, 1.8), (x0 + 22, TALL_FOOT - 1, 13, 2.4), (x0 + 29, TALL_FOOT, 3.5, 1.4)):
        contact_shadow(canvas, ellipse(canvas, x, y, radius_x, radius_y)[0], alpha=90)
    wheelbarrow(canvas, x0, TALL_FOOT, 71)
    load = painted_with(canvas, (RAMPS[MUD], RAMPS["mud_sheen"]))
    rows = canvas.ys[load]
    down = (canvas.ys - rows.min()) / max(rows.max() - rows.min(), 1)
    crumbly(canvas, load, 0.36 - 0.22 * down - 0.1 * (canvas.xs - x0 - 21) / 13, UP, standing(canvas, TALL_FOOT), 72)
    outline(canvas, load)                                                      # le cerne repris sur la terre
    spade = tool(canvas, "spade", x0 + 25, TALL_FOOT - 21, x0 + 33, TALL_FOOT - 50)
    lifted(canvas, spade, TALL_FOOT)
    outline(canvas, clod(canvas, x0 + 25, TALL_FOOT - 22, 4.5, 2.2, TALL_FOOT, 73))


def patina(canvas, shapes, top_x, top_y):
    """La patine des mains sur un manche de frêne : sous la poignée, le bois foncé et lustré, un reflet clair."""
    worn = shapes & (canvas.ys >= top_y) & (canvas.ys <= top_y + 6)
    canvas.paint(worn, to_ramp(0.4 + 0.3 * (canvas.xs < top_x), RAMPS["oak"]))
    canvas.paint(worn & (canvas.xs < top_x) & (canvas.ys % 3 == 0), RAMPS["oak"][4])


def spade_fork(canvas):
    """La bêche et la fourche-bêche plantées côte à côte dans la terre retournée (les outils de pieces/marsh_cabins.py),
    leurs manches de frêne patinés ; la fourche a sa poignée en T. Au pied, la motte, des grumeaux semés autour."""
    rng = np.random.default_rng(81)
    contact_shadow(canvas, ellipse(canvas, 18, TALL_FOOT, 12, 2.4)[0], alpha=100)
    spade = tool(canvas, "spade", 11, TALL_FOOT - 4, 8, TALL_FOOT - 38)
    patina(canvas, spade, 8, TALL_FOOT - 38)
    fork = tool(canvas, "fork", 22, TALL_FOOT - 3, 24, TALL_FOOT - 36)
    grip = box(canvas, 21, TALL_FOOT - 39, 27, TALL_FOOT - 38) | box(canvas, 23, TALL_FOOT - 37, 25, TALL_FOOT - 36)
    canvas.paint(grip, to_ramp(0.75 - 0.3 * (canvas.xs > 24) - 0.15 * (canvas.ys > TALL_FOOT - 39), RAMPS["oak"]), normal=UP)
    outline(canvas, grip & ~fork)
    patina(canvas, fork, 24, TALL_FOOT - 35)
    lifted(canvas, spade | fork | grip, TALL_FOOT)
    outline(canvas, clod(canvas, 16.5, TALL_FOOT - 3, 11, 3.6, TALL_FOOT + 1, 82))
    for _ in range(6):
        crumb_x, crumb_y = rng.uniform(4, 29), rng.uniform(TALL_FOOT - 1, TALL_FOOT + 2.5)
        crumb = ellipse(canvas, crumb_x, crumb_y, 1.2, 0.9)[0] & (canvas.rgba[..., 3] < 255)
        canvas.paint(crumb, to_ramp(0.5 - 0.3 * (canvas.ys + 0.5 > crumb_y), EARTH), normal=UP, height=1)
        canvas.paint(shift(crumb, 1, 0) & ~crumb & (canvas.rgba[..., 3] < 255), EARTH[0])


# ---------------------------------------------------------------- le châssis de semis

def seed_frame(canvas):
    """Le châssis de semis : un coffre bas de planches ; dessus, le vitrage à petits bois incliné vers le sud, ses vitres
    posées en tuiles ; au travers, la terre noire et les rangs de plants verts, le ciel qui s'y reflète au nord et en
    écharpe."""
    x0, x1 = 2, 29
    front_top, back_top = ROW_FOOT - 4, ROW_FOOT - 20                      # le haut des planches du sud et du nord, à l'écran
    across = (canvas.xs - x0) / (x1 - x0)
    contact_shadow(canvas, ellipse(canvas, 17, ROW_FOOT, 15, 2.4)[0], alpha=100)
    board = box(canvas, x0, front_top, x1, ROW_FOOT - 1)
    wood(canvas, board, 0.42 - 0.16 * across + 0.12 * (canvas.ys == front_top + 3) - 0.14 * (canvas.ys == front_top + 2), 91, FACADE,
         standing(canvas, ROW_FOOT), True, ("oak", "wood"), 0.5)
    sash = box(canvas, x0, back_top, x1, front_top - 1)
    slope = (canvas.ys - back_top) / (front_top - 1 - back_top)                # 0 au nord, 1 au sud
    lift = 11 - 5 * slope                                                      # la hauteur du vitrage au-dessus du sol
    glass_normal = np.array([0.0, 0.42, 0.91])
    tint = np.clip(0.85 - 0.5 * slope, 0, 1)                                 # le ciel s'y reflète au nord, on voit au travers au sud
    canvas.paint(sash, to_ramps(0.62 - 0.22 * slope + 0.12 * (noise_2d(canvas, 2, 2, 92) - 0.5), [EARTH, RAMPS["glass"]], tint),
                 normal=glass_normal, height=lift)
    sprouts = sash & ((canvas.ys - back_top) % 3 >= 1) & (noise_2d(canvas, 1, 1, 93) > 0.3) & (slope > 0.25)
    canvas.paint(sprouts, to_ramps(0.62 + 0.25 * ((canvas.xs + canvas.ys) % 2 == 0) - 0.25 * ((canvas.ys - back_top) % 3 == 2),
                                   [RAMPS["fen"], RAMPS["glass"]], tint * 0.6))
    streaks = sash & ((np.abs(canvas.xs - x0 - (canvas.ys - back_top) * 1.2 - 3) < 1.2) | (np.abs(canvas.xs - x0 - (canvas.ys - back_top) * 1.2 - 15) < 0.7))
    canvas.paint(streaks, to_ramp(0.95 - 0.2 * slope, RAMPS["glass"]))
    bars = sash & ((canvas.xs <= x0 + 1) | (canvas.xs >= x1 - 1) | (np.abs(canvas.xs + 0.5 - 9.5) < 0.6) | (np.abs(canvas.xs + 0.5 - 16) < 0.6)
                   | (np.abs(canvas.xs + 0.5 - 22.5) < 0.6) | (canvas.ys <= back_top + 1) | (canvas.ys >= front_top - 2))
    laps = sash & ~bars & ((canvas.ys - back_top) % 5 == 4)                    # le recouvrement des vitres en tuiles
    canvas.paint(laps, to_ramp(0.62, RAMPS["glass"]))
    canvas.paint(bars, to_ramps(0.66 - 0.28 * across - 0.14 * (canvas.ys >= front_top - 1) + 0.1 * (canvas.xs == x0), [RAMPS["oak"], RAMPS["wood"]],
                                ramps_choice(sash, 0.4)), normal=glass_normal, height=lift + 1)
    darken(canvas, box(canvas, x0 + 2, front_top, x1, front_top))                 # l'ombre du vitrage sur la planche
    outline(canvas, board | sash)


# ---------------------------------------------------------------- la prairie de fauche

def hay_strands(canvas, region, count, angle_spread, length, rng, ramps=None):
    """Des brins de foin couchés dans `region`, chacun son ton, presque tous dans le sens est-ouest (± `angle_spread`) :
    une texture de paille qui ne se lit pas comme une étoffe. Rend leur masque."""
    strands = np.zeros(canvas.xs.shape, bool)
    rows, cols = np.nonzero(region)
    for _ in range(count):
        pick = rng.integers(len(rows))
        x, y = cols[pick] + 0.5, rows[pick] + 0.5
        angle = rng.uniform(-angle_spread, angle_spread)
        reach = rng.uniform(length * 0.5, length)
        line, _ = stroke(canvas, segment((x - np.cos(angle) * reach, y - np.sin(angle) * reach), (x + np.cos(angle) * reach, y + np.sin(angle) * reach), 10), 1.0)
        line &= region
        canvas.paint(line, to_ramps(np.full(line.shape, rng.uniform(0.45, 0.95)), ramps or HAY, ramps_choice(line, rng.uniform(0, 0.5))))
        strands |= line
    return strands


def profile(rise):
    """La demi-largeur du meulon, en part de celle de son pied, à la hauteur `rise` (de 0 au pied à 1 au sommet) : un cône
    au sommet arrondi."""
    return np.clip(1 - np.power(rise, 1.8), 0, 1) ** 0.6


def haycock(canvas):
    """Le meulon de foin : un cône arrondi d'une case et demie, peigné par la pluie en mèches qui descendent, doré au
    nord-ouest, plus sombre et plus vert au pied ; des brins qui dépassent ; la fourche à foin plantée dans son flanc."""
    rng = np.random.default_rng(101)
    centre, tall, base_half = 16, 46, 13.5
    contact_shadow(canvas, ellipse(canvas, centre + 2, TALL_FOOT, 15, 2.8)[0], alpha=110)
    up = TALL_FOOT - canvas.ys - 0.5
    rise = np.clip(up / tall, 0, 1)
    ragged = 1.4 * (noise_2d(canvas, 1, 2, 102) - 0.5) * (1 - rise)
    half = base_half * profile(rise) * (0.9 + 0.1 * np.clip(up / 4, 0, 1)) + ragged
    across = (canvas.xs + 0.5 - centre) / np.maximum(half, 0.5)
    body = (np.abs(across) <= 1) & (up >= 0) & (up <= tall)
    locks = noise_2d(canvas, 1.5, 6, 103) + 0.5 * noise_2d(canvas, 1, 3, 104)
    value = 0.6 - 0.36 * across + 0.2 * rise - 0.22 * (up < 5) + 0.36 * (locks / 1.5 - 0.5)
    hue = np.clip(0.1 + 0.4 * (up < 9) + 0.3 * (noise_2d(canvas, 2, 4, 105) - 0.5), 0, 1)
    normal = np.stack([across, 0.8 * (1 - rise), 0.35 + rise], -1)
    canvas.paint(body, to_ramps(value, HAY, hue), normal=normal / np.linalg.norm(normal, axis=-1, keepdims=True), height=standing(canvas, TALL_FOOT))
    strands = hay_strands(canvas, body & (rise > 0.08), 40, 1.3, 3.5, rng)
    canvas.paint(strands & (across > 0.3), to_ramps(0.35 + 0.2 * rise, HAY, ramps_choice(strands, 0.2)))
    wisps = np.zeros(canvas.xs.shape, bool)
    for _ in range(10):                                                        # des brins qui pendent du flanc
        level = rng.uniform(0.1, 0.8)
        side = rng.choice([-1, 1])
        start_y = TALL_FOOT - level * tall
        start = (centre + side * (base_half * profile(level) - 1), start_y)
        wisp, _ = stroke(canvas, segment(start, (start[0] + side * rng.uniform(1.5, 2.5), start_y + rng.uniform(2, 4)), 8), 1.0)
        wisps |= wisp & ~body
    canvas.paint(wisps, to_ramp(0.75 - 0.3 * (canvas.xs > centre), RAMPS["straw"]), normal=UP, height=standing(canvas, TALL_FOOT))
    outline(canvas, body | wisps)
    fallen = np.zeros(canvas.xs.shape, bool)
    for _ in range(9):
        straw_x, straw_y = rng.uniform(2, 30), rng.uniform(TALL_FOOT - 1, TALL_FOOT + 3)
        fallen |= stroke(canvas, segment((straw_x, straw_y), (straw_x + rng.uniform(-3, 3), straw_y + rng.uniform(-1, 1)), 6), 1.0)[0]
    fallen &= canvas.rgba[..., 3] < 255
    canvas.paint(fallen, to_ramp(0.6 + 0.2 * (canvas.xs % 2 == 0), RAMPS["straw"]), normal=UP, height=1)
    entry = (centre + 5, TALL_FOOT - 30)
    handle = rod(canvas, entry, (centre + 13, TALL_FOOT - 55), 2, "oak", 0.72, height=standing(canvas, TALL_FOOT))
    collar = box(canvas, entry[0] - 1, entry[1] - 1, entry[0] + 1, entry[1])
    canvas.paint(collar, RAMPS["slate"][3])
    outline(canvas, handle | collar)


def windrow(canvas):
    """L'andain : une bande de foin coupé couché sur l'herbe, d'ouest en est d'un bord à l'autre de la case (deux andains
    voisins se suivent, à peine échancrés à la jointure), bombée et floconneuse, ses brins couchés dans le sens du rang, encore verts par endroits ; des
    brins perdus dans l'herbe. Se traverse."""
    rng = np.random.default_rng(111)
    middle = ROW_FOOT - 9
    swell = 5.2 + 1.6 * (noise_2d(canvas, 5, 32, 112) - 0.5)
    offset = (canvas.ys + 0.5 - middle - 0.8 * np.sin(canvas.xs / 6)) / swell
    fluff = noise_2d(canvas, 2, 1, 116)
    band = np.abs(offset) <= 0.82 + 0.3 * fluff
    band &= np.minimum(canvas.xs, 31 - canvas.xs) >= 2.5 * noise_2d(canvas, 1, 2, 117)    # les bouts effilochés
    contact_shadow(canvas, shift(band, 2, 1) & ~band, alpha=90)
    value = 0.6 - 0.3 * offset + 0.2 * (noise_2d(canvas, 6, 1, 113) - 0.5)
    hue = np.clip(0.35 + 0.6 * (noise_2d(canvas, 4, 3, 115) - 0.5), 0, 1)
    canvas.paint(band, to_ramps(value, HAY, hue), normal=np.stack(np.broadcast_arrays(0.0, 0.6 * offset, 1.0), -1) / 1.2,
                 height=np.clip(5 - 4 * np.abs(offset), 1, 5))
    hay_strands(canvas, band, 70, 0.45, 4.5, rng)
    canvas.paint(band & (offset > 0.55), to_ramps(0.25 + 0.15 * fluff, HAY, hue))           # le dessous du rouleau, à l'ombre
    outline(canvas, band)
    loose = np.zeros(canvas.xs.shape, bool)
    for _ in range(12):
        straw_x = rng.uniform(1, 30)
        straw_y = middle + rng.choice([-1, 1]) * rng.uniform(6.5, 9)
        lean = rng.uniform(-4, 4)
        loose |= stroke(canvas, segment((straw_x, straw_y), (straw_x + lean, straw_y + rng.uniform(-1.5, 1.5)), 8), 1.0)[0]
    loose &= canvas.rgba[..., 3] < 255
    canvas.paint(loose, to_ramps(0.5 + 0.3 * (canvas.xs % 2 == 0), HAY, ramps_choice(loose, 0.4)), normal=UP, height=1)


PIECES = [
    Piece("marsh_crates_cauliflower", 1, 2, 0.5, TALL_FOOT / CELL, False, crates_cauliflower),
    Piece("marsh_crate_empty", 1, 1, 0.5, ROW_FOOT / CELL, False, crate_empty),
    Piece("marsh_basket_leeks", 1, 2, 0.5, TALL_FOOT / CELL, False, basket_leeks),
    Piece("marsh_wheelbarrow", 2, 2, 1.0, TALL_FOOT / CELL, False, wheelbarrow_earth),
    Piece("marsh_spade_fork", 1, 2, 0.5, TALL_FOOT / CELL, False, spade_fork),
    Piece("marsh_seed_frame", 1, 1, 0.5, ROW_FOOT / CELL, False, seed_frame),
    Piece("marsh_haycock", 1, 2, 0.5, TALL_FOOT / CELL, False, haycock),
    Piece("marsh_windrow", 1, 1, 0.5, ROW_FOOT / CELL, False, windrow),
]
