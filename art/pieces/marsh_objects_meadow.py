"""Les objets de la prairie et de la berge du marais audomarois (lot 8) : ce qu'on croise en longeant les pâtures et
les fossés autour de Saint-Omer vers 1900. Bois, fonte, pierre, osier ; ni moteur ni plastique.

- `marsh_flemish_gate` : la barrière flamande d'une pâture, un portillon de chêne grisé à cinq lisses et son écharpe
  en diagonale, pendu entre deux poteaux équarris, vu de face (est-ouest).
- `marsh_fence` : un pan de clôture de prairie, trois piquets de saule (l'un a repris racine et bourgeonne) et deux
  perches liées d'osier ; les perches touchent les deux bords de la case : des pans voisins se raccordent.
- `marsh_stork_platform` : la plateforme à cigogne, un haut mât de bois, une vieille roue de charrette posée à plat, le
  gros nid de branches, et la cigogne blanche debout (bec et pattes rouges, rémiges noires).
- `marsh_hand_pump` : la pompe à bras de fonte vert sombre, son long levier relevé, son bec au-dessus d'une auge de grès
  où reste un peu d'eau.
- `marsh_willow_faggots` : le tas de fagots de saule têtard (on étête les saules tous les cinq ans), liés d'osier.
- `marsh_log_pile` : les bûches de saule rangées sur deux cales, la hachette fichée dans le billot.
- `marsh_dredge_mound` : le curage d'un fossé, un bourrelet de vase noire et luisante semé de lentille d'eau, la grèpe
  couchée en travers.
- `marsh_milestone` : la borne de chemin en pierre blanche, tête ronde, liseré rouge, chiffre gravé (deux traits).

Chaque objet tient sur une case (son pied) et bloque le passage ; son pied est à EDGE points du bas de l'image, comme
l'arrosoir (marsh_gardens.py) ; l'ancre est au milieu de sa largeur. Vue de la charte : le sol n'est pas raccourci, un
point à z points au-dessus du sol monte à l'écran de z ; lumière du nord-ouest. Aides reprises, jamais recopiées : rod
(marsh_cabins), log_pile et grepe (marsh_cabins_3), paint_ramps, local_stroke et le chêne grisé SILVER_WOOD
(marsh_landmarks), leaf_blade (marsh_plants), standing (opal_plants), finish (kit/finish.py).
"""
import numpy as np
from kit.canvas import Canvas, fbm, noise_2d, outline, shade, shift, to_ramp
from kit.charter import CELL, RAMPS
from kit.finish import finish
from kit.strokes import bezier, contact_shadow, dome_normal, ellipse, segment
from pieces import Piece
from pieces.marsh_cabins import FACADE, UP, box, rod
from pieces.marsh_cabins_3 import grepe, log_pile
from pieces.marsh_landmarks import SILVER_WOOD, local_stroke, paint_ramps
from pieces.marsh_plants import leaf_blade
from pieces.opal_plants import standing

EDGE = 4                                          # le pied de l'objet, en points au-dessus du bas de l'image
IRON_GREEN = ("shutter_green", "boat_green")      # la fonte peinte vert sombre de la pompe
WILLOW_BARK = ("fen_earth", "bark")               # l'écorce gris-brun des piquets de saule
OSIER = ("work_brown", "fen_warm", "earth_red")   # les brins de saule des fagots : gris-brun, vert-olive, rouge
WHITE_STONE = ("chalk",)                          # la pierre blanche de la borne


# ---------------------------------------------------------------- les aides communes

def foot_of(canvas):
    """Le pied de l'objet dans son image, en points depuis le haut."""
    return canvas.height_px - EDGE


def lit_x(canvas, west, east):
    """La place de chaque point entre west (0) et east (1) : ce qui regarde l'ouest prend la lumière."""
    return np.clip((canvas.xs + 0.5 - west) / max(east - west, 1), 0, 1)


def spot(canvas, x, y, colour, height=1):
    """Un point de détail, avec sa hauteur."""
    canvas.paint(box(canvas, int(x), int(y), int(x), int(y)), colour, normal=UP, height=height)


def grass_tuft(canvas, x, foot, rng, count=8, tall=7.0, spread=3.0):
    """Une touffe d'herbe au pied d'un objet : des brins courbes, sombres au pied, clairs à la pointe."""
    for _ in range(count):
        leaf_blade(canvas, x + rng.uniform(-spread, spread), foot + rng.uniform(0, 1.5), rng.uniform(-1.4, 1.4) * spread,
                   rng.uniform(0.5, 1.0) * tall, rng.uniform(-1.5, 1.5), rng.uniform(1.4, 2.0), rng.uniform(0.0, 0.12), rng.uniform(0, 1))


def dandelion(canvas, x, foot, tall):
    """Un pissenlit : la rosette de feuilles dentées à plat, la tige, la fleur jaune d'or."""
    rosette = np.zeros(canvas.xs.shape, bool)
    for angle in (-2.8, -2.0, -0.9, -0.2, 0.5):
        leaf, major, minor = ellipse(canvas, x + 3 * np.cos(angle), foot + 1.2 * np.sin(angle), 3.2, 1.0, angle)
        rosette |= leaf & ~((np.abs(minor) > 0.5) & ((canvas.xs + canvas.ys) % 2 == 0))
    canvas.paint(rosette, to_ramp(0.6 + 0.2 * (canvas.ys < foot), RAMPS["fen"]), normal=UP, height=1)
    stems = local_stroke(canvas, segment((x, foot), (x - 0.5, foot - tall), 12), 1.0)[0]
    canvas.paint(stems, RAMPS["fen"][7], normal=FACADE, height=standing(canvas, foot))
    head, major, minor = ellipse(canvas, x - 0.5, foot - tall - 0.5, 2.2, 1.7)
    canvas.paint(head, to_ramp(0.8 - 0.3 * (major + minor) / 2, RAMPS["buttercup"]), normal=dome_normal(major, minor), height=tall)
    return head


# ---------------------------------------------------------------- la barrière flamande

GATE_POSTS = (1, 27)                    # le bord ouest de ses deux poteaux, en points
POST_W, POST_Z, POST_DEPTH = 4, 30, 3   # un poteau : largeur, hauteur, profondeur de son dessus (points)
RAILS_Z = (3, 9, 15, 21, 27)            # le bas des cinq lisses, en points au-dessus du sol (chacune deux points)
LEAF_X = (6, 25)                        # le portillon : du montant des gonds (ouest) au montant du loquet (est)


def square_post(canvas, west, foot, seed):
    """Un poteau de chêne équarri et grisé : sa face sud veinée et lichénée, son dessus en pointe de diamant."""
    east = west + POST_W - 1
    face = box(canvas, west, foot - POST_Z, east, foot)
    grain = noise_2d(canvas, 1, 5, seed) - 0.5
    across = lit_x(canvas, west, east + 1)
    paint_ramps(canvas, face, 0.62 - 0.32 * across + 0.14 * grain - 0.12 * (canvas.ys > foot - 4), SILVER_WOOD, 0.2 + 0.3 * grain,
                normal=FACADE, height=standing(canvas, foot))
    lichen = face & (noise_2d(canvas, 1, 1, seed + 1) > 0.9) & (canvas.xs < west + 2)
    canvas.paint(lichen, to_ramp(0.6, RAMPS["marram"]), normal=FACADE, height=standing(canvas, foot))
    top = box(canvas, west, foot - POST_Z - POST_DEPTH, east, foot - POST_Z - 1)
    paint_ramps(canvas, top, 0.92 - 0.4 * across, SILVER_WOOD, 0.3, normal=UP, height=POST_Z)
    return face | top


def gate_leaf(canvas, foot):
    """Le portillon : cinq lisses entre deux montants, l'écharpe qui monte du gond bas vers le loquet ; rend son masque."""
    west, east = LEAF_X
    grain = noise_2d(canvas, 6, 1, 5011) - 0.5
    across = lit_x(canvas, west, east)
    rails = np.zeros(canvas.xs.shape, bool)
    for rail_z in RAILS_Z:
        rail = box(canvas, west + 2, foot - rail_z - 1, east - 2, foot - rail_z)
        top_row = canvas.ys == foot - rail_z - 1
        crack = (canvas.ys == foot - rail_z) & (grain > 0.25)
        paint_ramps(canvas, rail, 0.5 + 0.32 * top_row - 0.18 * across + 0.16 * grain - 0.3 * crack, SILVER_WOOD, 0.15 + 0.3 * grain,
                    normal=FACADE, height=standing(canvas, foot))
        rails |= rail
    stiles = box(canvas, west, foot - RAILS_Z[-1] - 2, west + 2, foot - 2) | box(canvas, east - 2, foot - RAILS_Z[-1] - 2, east, foot - 2)
    paint_ramps(canvas, stiles, 0.6 - 0.25 * across + 0.2 * ((canvas.xs == west) | (canvas.xs == east - 2)) + 0.1 * grain, SILVER_WOOD,
                0.25, normal=FACADE, height=standing(canvas, foot))
    brace, along = local_stroke(canvas, segment((west + 2.5, foot - RAILS_Z[0] - 1), (east - 2.5, foot - RAILS_Z[-1]), 32), 2.8)
    paint_ramps(canvas, brace, 0.66 - 0.18 * across + 0.1 * grain, SILVER_WOOD, 0.2, normal=FACADE, height=standing(canvas, foot))
    under = shift(brace, 1, 1) & ~brace & (rails | stiles)                      # l'écharpe est clouée sur les lisses
    paint_ramps(canvas, under, 0.2, SILVER_WOOD, 0.5, normal=FACADE, height=standing(canvas, foot))
    caps = (canvas.ys == foot - RAILS_Z[-1] - 2) & stiles
    paint_ramps(canvas, caps, 0.95, SILVER_WOOD, 0.3, normal=UP, height=RAILS_Z[-1] + 2)
    return rails | stiles | brace, rails


def open_gaps(canvas, ring, rails, solid):
    """Rouvre les jours entre les lisses : le cerne ne garde que l'ombre sous chaque lisse, l'herbe paraît au-dessus."""
    above_rail = shift(rails, -1, 0) & ~solid & ~(shift(solid & ~rails, 0, 1) | shift(solid & ~rails, 0, -1))
    above_rail &= canvas.ys > canvas.ys[rails].min()                          # le dessus de la lisse haute garde son cerne
    canvas.rgba[ring & above_rail] = 0


def gate_iron(canvas, foot):
    """Les ferrures : deux pentures qui courent sur les lisses du haut et du bas, leurs gonds, et le loquet à l'est."""
    iron = np.zeros(canvas.xs.shape, bool)
    hinge_x = GATE_POSTS[0] + POST_W - 1
    for rail_z in (RAILS_Z[0], RAILS_Z[-1]):
        strap = box(canvas, hinge_x, foot - rail_z, LEAF_X[0] + 8, foot - rail_z)
        knuckle = box(canvas, hinge_x, foot - rail_z - 2, hinge_x + 1, foot - rail_z)
        canvas.paint(strap | knuckle, to_ramp(0.55 - 0.3 * (canvas.xs > hinge_x + 2), RAMPS["iron"]), normal=FACADE, height=rail_z)
        canvas.paint(box(canvas, LEAF_X[0] + 4, foot - rail_z, LEAF_X[0] + 4, foot - rail_z), RAMPS["slate"][4], normal=FACADE, height=rail_z)
        iron |= strap | knuckle
    latch = box(canvas, LEAF_X[1] - 1, foot - RAILS_Z[-1] + 1, GATE_POSTS[1] + 1, foot - RAILS_Z[-1] + 2)
    canvas.paint(latch, to_ramp(0.6 - 0.4 * (canvas.ys > foot - RAILS_Z[-1] + 1), RAMPS["iron"]), normal=FACADE, height=RAILS_Z[-1])
    return iron | latch


def flemish_gate(canvas):
    """La barrière flamande : deux poteaux, le portillon à cinq lisses et son écharpe, ses ferrures, l'herbe au pied."""
    foot = foot_of(canvas)
    rng = np.random.default_rng(5001)
    contact_shadow(canvas, ellipse(canvas, 17, foot + 0.5, 16, 2.2)[0], alpha=80)
    posts = square_post(canvas, GATE_POSTS[0], foot, 5003) | square_post(canvas, GATE_POSTS[1], foot, 5007)
    leaf, rails = gate_leaf(canvas, foot)
    iron = gate_iron(canvas, foot)
    finish(canvas, foot)
    solid = posts | leaf | iron
    open_gaps(canvas, outline(canvas, solid), rails, solid)
    for post_x in GATE_POSTS:
        grass_tuft(canvas, post_x + POST_W / 2, foot, rng, count=7, tall=6, spread=2.5)
    grass_tuft(canvas, 15, foot, rng, count=5, tall=4, spread=5)


# ---------------------------------------------------------------- la clôture de prairie

STAKES = ((5, 23, -0.6), (16, 26, 0.5), (27, 22, 0.4))   # un piquet : son pied (x), sa hauteur (z), son penchant (points)
PERCHES_Z = (8, 17)                                      # la hauteur des deux perches au-dessus du sol


def willow_sprout(canvas, x, y):
    """Le piquet de saule qui a repris : une pousse et ses feuilles étroites gris-vert au sommet."""
    twig = local_stroke(canvas, bezier((x, y), (x + 1, y - 3), (x + 3, y - 5)), 1.0)[0]
    canvas.paint(twig, RAMPS["earth_red"][2], normal=FACADE, height=30)
    leaves = np.zeros(canvas.xs.shape, bool)
    for leaf_x, leaf_y, angle in ((x - 1.5, y - 3, -0.9), (x + 3.5, y - 3.5, 0.5), (x + 1.5, y - 6, -0.3), (x + 4.5, y - 6.5, 0.9)):
        leaf, major, minor = ellipse(canvas, leaf_x, leaf_y, 2.4, 0.9, angle)
        canvas.paint(leaf, to_ramp(0.55 - 0.3 * minor - 0.2 * (leaf_x > x + 2), RAMPS["marram"]), normal=UP, height=31)
        leaves |= leaf
    return twig | leaves


def fence(canvas):
    """Le pan de clôture : trois piquets de saule fichés en terre, deux perches liées d'osier, une touffe au pied."""
    foot = foot_of(canvas)
    rng = np.random.default_rng(5101)
    contact_shadow(canvas, box(canvas, 0, foot - 1, 31, foot + 1), alpha=60)
    shapes = np.zeros(canvas.xs.shape, bool)
    tops = []
    for stake_x, stake_z, lean in STAKES:
        top = (stake_x + lean, foot - stake_z)
        stake = rod(canvas, (stake_x, foot + 1), top, 3, WILLOW_BARK[0], 0.5)
        knots = stake & (noise_2d(canvas, 1, 2, stake_x) > 0.8)
        canvas.paint(knots, RAMPS["bark"][1], normal=FACADE, height=standing(canvas, foot))
        cut, major, minor = ellipse(canvas, top[0], top[1] + 0.5, 1.6, 0.9)
        canvas.paint(cut, to_ramp(0.85 - 0.3 * major, RAMPS["oak"]), normal=UP, height=stake_z)
        shapes |= stake | cut
        tops.append(top)
    for perch_z in PERCHES_Z:
        perch, along, _, offset_y = local_stroke(canvas, bezier((-1, foot - perch_z), (16, foot - perch_z + 1.4), (33, foot - perch_z)),
                                                 2.6, across=True)
        paint_ramps(canvas, perch, 0.62 - 0.3 * offset_y + 0.1 * (noise_2d(canvas, 5, 1, perch_z) - 0.5), WILLOW_BARK, 0.25,
                    normal=FACADE, height=perch_z)
        shapes |= perch
        for stake_x, _, lean in STAKES:
            tie_x = stake_x + lean * perch_z / 24
            tie = box(canvas, tie_x - 1, foot - perch_z - 2, tie_x + 1, foot - perch_z + 1) & ((canvas.xs + canvas.ys) % 2 == 0)
            canvas.paint(tie, to_ramp(0.75 - 0.3 * (canvas.ys > foot - perch_z), RAMPS["straw"]), normal=FACADE, height=perch_z)
            shapes |= tie
    shapes |= willow_sprout(canvas, *tops[1])
    finish(canvas, foot)
    outline(canvas, shapes)
    grass_tuft(canvas, STAKES[1][0], foot, rng, count=11, tall=9, spread=3.5)
    for stake_x, _, _ in (STAKES[0], STAKES[2]):
        grass_tuft(canvas, stake_x, foot, rng, count=4, tall=5, spread=2)


# ---------------------------------------------------------------- la plateforme à cigogne

MAST_X = 32                              # l'axe du mât, en points (milieu de l'image de deux cases)
WHEEL_Y, WHEEL_RX, WHEEL_RY = 46, 16.5, 6.5


def cart_wheel(canvas):
    """La vieille roue de charrette posée à plat : la jante de bois, le bandage de fer dont on voit la tranche, les rais."""
    dx, dy = (canvas.xs + 0.5 - MAST_X) / WHEEL_RX, (canvas.ys + 0.5 - WHEEL_Y) / WHEEL_RY
    distance, angle = np.hypot(dx, dy), np.arctan2(dy, dx)
    disc = distance <= 1
    tyre = ~disc & (shift(disc, 2, 0) | shift(disc, 1, 0))
    tyre &= canvas.ys > WHEEL_Y
    felloe = disc & (distance > 0.8)
    spokes = disc & ~felloe & ((((angle * 12 / (2 * np.pi)) % 1) < 0.22) | (distance < 0.2))
    height = 60
    canvas.paint(tyre, to_ramp(0.55 - 0.35 * dx, RAMPS["iron"]), normal=FACADE, height=height - 1)
    canvas.paint(felloe, to_ramp(0.62 - 0.25 * dx - 0.2 * dy, RAMPS["oak"]), normal=UP, height=height)
    canvas.paint(spokes, to_ramp(0.5 - 0.2 * dx - 0.2 * (distance < 0.2), RAMPS["oak"]), normal=UP, height=height)
    return tyre | felloe | spokes


def nest(canvas, rng):
    """Le nid : un gros tas de branches mêlées qui déborde de la roue, la coupe garnie d'herbe sèche, les fientes blanches."""
    centre_y = WHEEL_Y - 8
    mass, major, minor = ellipse(canvas, MAST_X, centre_y, 18, 7)
    mass &= (major ** 2 + minor ** 2) < 0.78 + 0.35 * noise_2d(canvas, 3, 2, 5201)
    canvas.paint(mass, to_ramp(0.35 - 0.25 * minor, RAMPS["bark"]), normal=UP, height=64)
    sticks = np.zeros(canvas.xs.shape, bool)
    for _ in range(70):
        x, y = MAST_X + rng.uniform(-18, 18), centre_y + rng.uniform(-6, 6)
        angle, length = rng.uniform(-0.5, 0.5) + (np.pi if rng.random() < 0.5 else 0), rng.uniform(4, 9)
        stick = local_stroke(canvas, segment((x, y), (x + length * np.cos(angle), y + length * np.sin(angle)), 12), 1.0)[0]
        ramp = ("bark", "oak", "work_brown", "straw")[int(rng.integers(0, 4))]
        rise = (centre_y + 7 - y) / 14
        canvas.paint(stick, to_ramp(0.2 + 0.55 * rise + rng.uniform(-0.1, 0.1), RAMPS[ramp]), normal=UP, height=64)
        sticks |= stick
    cup, major, minor = ellipse(canvas, MAST_X + 1, centre_y - 3, 10, 3.2)
    lining = cup & (noise_2d(canvas, 1, 1, 5203) > 0.45)
    canvas.paint(cup, to_ramp(0.3 + 0.3 * minor, RAMPS["work_brown"]), normal=UP, height=66)
    canvas.paint(lining, to_ramp(0.55 + 0.3 * minor, RAMPS["straw"]), normal=UP, height=66)
    droppings = np.zeros(canvas.xs.shape, bool)
    for drip_x, drip_top, drip_len in ((MAST_X - 13, centre_y + 4, 3), (MAST_X - 4, centre_y + 6, 5), (MAST_X + 9, centre_y + 5, 2),
                                       (MAST_X + 1, WHEEL_Y + 7, 4)):
        droppings |= box(canvas, drip_x, drip_top, drip_x, drip_top + drip_len) | box(canvas, drip_x - 1, drip_top, drip_x + 1, drip_top)
    canvas.paint(droppings, to_ramp(0.85 - 0.3 * (canvas.ys % 3 == 0), RAMPS["whitewash"]), normal=FACADE, height=60)
    return mass | sticks, centre_y - 3


def stork(canvas, feet_x, feet_y):
    """La cigogne blanche debout, tournée vers l'ouest : pattes et bec rouges, corps blanc, rémiges noires sur l'arrière."""
    legs = (box(canvas, feet_x - 1, feet_y - 9, feet_x - 1, feet_y) | box(canvas, feet_x + 2, feet_y - 9, feet_x + 2, feet_y - 1)
            | box(canvas, feet_x - 3, feet_y, feet_x - 1, feet_y) | box(canvas, feet_x + 2, feet_y - 1, feet_x + 4, feet_y - 1))
    canvas.paint(legs, to_ramp(0.62 - 0.3 * (canvas.xs > feet_x), RAMPS["shutter_red"]), normal=FACADE, height=standing(canvas, feet_y) + 66)
    body, major, minor = ellipse(canvas, feet_x + 2, feet_y - 12, 7, 3.8, 0.15)
    canvas.paint(body, to_ramp(0.8 - 0.35 * minor - 0.1 * major, RAMPS["whitewash"]), normal=dome_normal(major, minor),
                 height=standing(canvas, feet_y) + 66)
    primaries = body & (major > -0.1) & (minor > -0.15)
    tail, along = local_stroke(canvas, segment((feet_x + 6, feet_y - 11), (feet_x + 11, feet_y - 9), 10), 2.6, 1.2)
    canvas.paint(primaries | tail, to_ramp(0.35 - 0.2 * minor, RAMPS["hair_black"]), normal=FACADE, height=standing(canvas, feet_y) + 66)
    neck, along = local_stroke(canvas, bezier((feet_x - 3, feet_y - 13), (feet_x - 7, feet_y - 17), (feet_x - 4, feet_y - 22)), 2.8, 2.2)
    canvas.paint(neck, to_ramp(0.85 - 0.25 * (canvas.xs > feet_x - 5), RAMPS["whitewash"]), normal=FACADE, height=standing(canvas, feet_y) + 66)
    head, major, minor = ellipse(canvas, feet_x - 4.5, feet_y - 23, 2.3, 1.8)
    canvas.paint(head, to_ramp(0.9 - 0.3 * minor, RAMPS["whitewash"]), normal=dome_normal(major, minor), height=standing(canvas, feet_y) + 66)
    beak, along = local_stroke(canvas, segment((feet_x - 6, feet_y - 23), (feet_x - 12, feet_y - 20), 12), 1.8, 0.9)
    canvas.paint(beak, to_ramp(0.75 - 0.3 * along, RAMPS["geranium"]), normal=FACADE, height=standing(canvas, feet_y) + 66)
    canvas.paint(box(canvas, feet_x - 5, feet_y - 24, feet_x - 5, feet_y - 24), RAMPS["eye"][0], normal=FACADE, height=90)
    return body | tail | neck | head | beak                      # les pattes fines restent sans cerne


def stork_platform(canvas):
    """La plateforme à cigogne : le mât sur ses jambes de force, la roue à plat sur deux aisseliers, le nid, la cigogne."""
    foot = foot_of(canvas)
    rng = np.random.default_rng(5201)
    contact_shadow(canvas, ellipse(canvas, MAST_X + 2, foot + 0.5, 9, 2.4)[0], alpha=100)
    mast = rod(canvas, (MAST_X, foot), (MAST_X, WHEEL_Y + 3), 5, "oak", 0.45)
    struts = rod(canvas, (MAST_X - 8, foot), (MAST_X - 1, foot - 13), 2, "oak", 0.5) | rod(canvas, (MAST_X + 8, foot), (MAST_X + 1, foot - 13), 2, "oak", 0.35)
    braces = rod(canvas, (MAST_X - 1, WHEEL_Y + 16), (MAST_X - 11, WHEEL_Y + 4), 2, "oak", 0.5, height=40)
    braces |= rod(canvas, (MAST_X + 1, WHEEL_Y + 16), (MAST_X + 11, WHEEL_Y + 4), 2, "oak", 0.35, height=40)
    wheel = cart_wheel(canvas)
    sticks, cup_y = nest(canvas, rng)
    finish(canvas, foot)
    outline(canvas, mast | struts | braces | wheel | sticks)
    bird = stork(canvas, MAST_X + 1, cup_y + 1)
    outline(canvas, bird)
    grass_tuft(canvas, MAST_X, foot, rng, count=9, tall=7, spread=4)


# ---------------------------------------------------------------- la pompe à bras

PUMP_X = 25                            # l'axe de la colonne de fonte, en points
TROUGH = (30, 51, 8, 7)                # l'auge : ouest, est, profondeur et hauteur de sa face (points)


def trough(canvas, foot):
    """L'auge de grès : sa face sud, son rebord vu de dessus, l'ombre de sa paroi du fond et l'eau qui reste au fond."""
    west, east, depth, rise = TROUGH
    across = lit_x(canvas, west, east)
    grain = fbm(canvas, 4, 3, 5301) - 0.5
    face = box(canvas, west, foot - rise, east, foot)
    paint_ramps(canvas, face, 0.5 - 0.2 * across + 0.18 * grain + 0.15 * (canvas.ys == foot - rise), ("sandstone", "sandstone_blue"), 0.4 + grain,
                normal=FACADE, height=standing(canvas, foot))
    rim = box(canvas, west, foot - rise - depth, east, foot - rise - 1)
    paint_ramps(canvas, rim, 0.85 - 0.25 * across + 0.12 * grain, ("sandstone", "sandstone_blue"), 0.3, normal=UP, height=rise)
    hollow = box(canvas, west + 2, foot - rise - depth + 2, east - 2, foot - rise - 2)
    inner_wall = hollow & (canvas.ys < foot - rise - depth + 5)
    paint_ramps(canvas, inner_wall, 0.25 - 0.1 * across, ("sandstone_blue",), normal=FACADE, height=rise - 1)
    water = hollow & ~inner_wall
    glint = water & (np.abs(canvas.xs - canvas.ys * 1.5 - (west - foot * 1.5 + 30)) < 1.2)
    canvas.paint(water, to_ramp(0.3 + 0.16 * across, RAMPS["wet_chalk"]), normal=UP, height=3)
    canvas.paint(glint, RAMPS["wet_chalk"][5], normal=UP, height=3)
    moss = face & (canvas.ys > foot - 3) & (noise_2d(canvas, 2, 1, 5303) > 0.55)
    canvas.paint(moss, to_ramp(0.5 + 0.2 * (canvas.ys == foot - 2), RAMPS["fen"]), normal=FACADE, height=1)
    return face | rim


def pump(canvas, foot):
    """La pompe de fonte vert sombre : sa dalle, sa colonne cannelée et ses bagues, son chapeau, son bec, son levier."""
    slab_top = box(canvas, PUMP_X - 6, foot - 5, PUMP_X + 5, foot - 3)
    slab_face = box(canvas, PUMP_X - 6, foot - 2, PUMP_X + 5, foot)
    paint_ramps(canvas, slab_top, 0.8 - 0.3 * lit_x(canvas, PUMP_X - 6, PUMP_X + 5), ("sandstone",), normal=UP, height=2)
    paint_ramps(canvas, slab_face, 0.45, ("sandstone",), normal=FACADE, height=standing(canvas, foot))
    base = foot - 4
    side = (canvas.xs + 0.5 - PUMP_X) / 2.6
    column = (np.abs(side) <= 1) & (canvas.ys <= base) & (canvas.ys >= base - 24)
    fluting = (canvas.xs == PUMP_X) & (canvas.ys > base - 19) & (canvas.ys < base - 4)
    collars = np.zeros(canvas.xs.shape, bool)
    for collar_y, half in ((base - 1, 4.2), (base - 3, 3.4), (base - 18, 3.6), (base - 24, 3.8)):
        collars |= (np.abs(canvas.xs + 0.5 - PUMP_X) <= half) & (canvas.ys >= collar_y - 1) & (canvas.ys <= collar_y)
    normal = np.stack([side, np.full(side.shape, 0.8), np.zeros(side.shape)], -1)
    paint_ramps(canvas, column, 0.55 - 0.4 * side - 0.12 * fluting, IRON_GREEN, 0.35, normal=normal, height=standing(canvas, base) + 2)
    paint_ramps(canvas, collars, 0.68 - 0.4 * (canvas.xs + 0.5 - PUMP_X) / 4 + 0.15 * (canvas.ys % 2 == 0), IRON_GREEN, 0.35, normal=normal,
                height=standing(canvas, base) + 2)
    cap, major, minor = ellipse(canvas, PUMP_X, base - 27, 3.6, 2.6)
    finial, fin_major, fin_minor = ellipse(canvas, PUMP_X, base - 30, 1.4, 1.4)
    paint_ramps(canvas, cap | finial, 0.7 - 0.3 * (canvas.xs + 0.5 - PUMP_X) / 3.6 - 0.2 * (canvas.ys > base - 27), IRON_GREEN, 0.35,
                normal=UP, height=29)
    spout, along = local_stroke(canvas, bezier((PUMP_X + 2, base - 15), (PUMP_X + 10, base - 17), (PUMP_X + 11, base - 11)), 2.8, 2.2)
    paint_ramps(canvas, spout, 0.62 - 0.35 * along, IRON_GREEN, 0.35, normal=FACADE, height=17)
    mouth = box(canvas, PUMP_X + 10, base - 11, PUMP_X + 12, base - 10)
    canvas.paint(mouth, RAMPS["shutter_green"][0], normal=FACADE, height=15)
    lever, along = local_stroke(canvas, bezier((PUMP_X + 2, base - 29), (PUMP_X - 7, base - 33), (PUMP_X - 15, base - 37)), 2.2, 1.6)
    paint_ramps(canvas, lever, 0.6 - 0.2 * along, IRON_GREEN, 0.35, normal=FACADE, height=33)
    knob, major, minor = ellipse(canvas, PUMP_X - 15.5, base - 37.5, 1.8, 1.6)
    paint_ramps(canvas, knob, 0.7 - 0.3 * (major + minor) / 2, ("oak",), normal=dome_normal(major, minor), height=35)
    link = box(canvas, PUMP_X + 1, base - 30, PUMP_X + 2, base - 27)
    canvas.paint(link, RAMPS["iron"][1], normal=FACADE, height=30)
    drop = box(canvas, PUMP_X + 11, base - 7, PUMP_X + 11, base - 6)
    canvas.paint(drop, RAMPS["fall"][4], normal=FACADE, height=10)
    return slab_top | slab_face | column | collars | cap | finial | spout | mouth | lever | knob | link | drop


def hand_pump(canvas):
    """La pompe à bras et son auge, sur l'herbe mouillée de leur coin de pâture."""
    foot = foot_of(canvas)
    rng = np.random.default_rng(5301)
    contact_shadow(canvas, ellipse(canvas, 38, foot + 0.5, 17, 2.4)[0], alpha=100)
    basin = trough(canvas, foot)
    iron = pump(canvas, foot)
    finish(canvas, foot)
    outline(canvas, basin | iron)
    grass_tuft(canvas, TROUGH[1], foot, rng, count=7, tall=6, spread=2.5)
    grass_tuft(canvas, PUMP_X - 6, foot, rng, count=6, tall=5, spread=2.5)


# ---------------------------------------------------------------- les fagots de saule

def faggot(canvas, west, east, centre_y, radius, seed):
    """Un fagot couché, le gros bout taillé tourné vers le sud-ouest : des brins serrés en long, chacun sa teinte et ses
    nœuds, deux liens d'osier tordu, les bouts coupés clairs, et les pointes fines en éventail à l'est. Rend son masque."""
    rng = np.random.default_rng(seed)
    length = east - west
    along = (canvas.xs + 0.5 - west) / length
    across = (canvas.ys + 0.5 - centre_y) / radius
    ties = (0.32, 0.72)
    pinch = sum(0.14 * np.exp(-((along - tie) * length / 1.6) ** 2) for tie in ties)
    body = (along >= 0) & (along <= 1) & (np.abs(across) <= 1 - 0.12 * along - pinch)
    row = np.clip((canvas.ys - int(centre_y - radius - 1)).astype(int), 0, 31)
    tone, hue = rng.uniform(-0.16, 0.16, 32)[row], rng.uniform(0, 1, 32)[row] ** 1.6
    crease = (rng.random(32) < 0.3)[row]                                    # l'ombre entre deux brins
    period, phase = rng.integers(6, 12, 32)[row], rng.integers(0, 12, 32)[row]
    node = (canvas.xs + phase) % period == 0                                # un nœud, le bout d'un brin
    value = 0.6 - 0.36 * across + tone - 0.26 * crease - 0.2 * node
    height = np.clip(centre_y + radius - canvas.ys, 1, 30)
    paint_ramps(canvas, body, value, OSIER, hue, normal=np.stack([np.zeros(across.shape), across * 0.8, 1 - 0.5 * np.abs(across)], -1),
                height=height)
    butt, major, minor = ellipse(canvas, west + 0.5, centre_y, 2.4, radius)
    cut_ends = (canvas.xs * 2 + canvas.ys * 3) % 4 != 0
    canvas.paint(butt, to_ramp(0.3 - 0.2 * minor, RAMPS["oak"]), normal=FACADE, height=height)
    canvas.paint(butt & cut_ends, to_ramp(0.95 - 0.35 * minor - 0.2 * major, RAMPS["straw"]), normal=FACADE, height=height)
    bands = np.zeros(canvas.xs.shape, bool)
    for tie in ties:
        band = body & (np.abs(along - tie) * length < 1.1)
        twist = (canvas.xs + canvas.ys) % 3 == 0
        canvas.paint(band, to_ramp(0.75 - 0.4 * across - 0.3 * twist, RAMPS["straw"]), normal=UP, height=height)
        bands |= band
    fan = np.zeros(canvas.xs.shape, bool)
    for index in range(9):
        start_y = centre_y + (index - 4) * radius / 5
        spread = (index - 4) / 4
        reach = rng.uniform(5, 9)
        twig = local_stroke(canvas, bezier((east - 2, start_y), (east + reach * 0.5, start_y + spread * 1.5),
                                           (east + reach, start_y + spread * 4 + rng.uniform(-1, 1))), 1.0)[0]
        canvas.paint(twig & ~body, to_ramp(0.5 - 0.25 * spread + rng.uniform(-0.1, 0.1), RAMPS[OSIER[index % 2]]), normal=UP, height=height)
        fan |= twig
    return body | butt | bands | fan


def willow_faggots(canvas):
    """Le tas de fagots : deux fagots couchés au sol, l'un derrière l'autre, un troisième à cheval sur eux."""
    foot = foot_of(canvas)
    rng = np.random.default_rng(5401)
    contact_shadow(canvas, ellipse(canvas, 33, foot + 0.5, 24, 2.6)[0], alpha=100)
    for west, east, centre_y, seed in ((13, 46, foot - 13, 5403), (19, 50, foot - 20, 5405), (9, 43, foot - 6, 5407)):
        outline(canvas, faggot(canvas, west, east, centre_y, 5.5, seed))
    grass_tuft(canvas, 10, foot, rng, count=5, tall=5, spread=2)
    grass_tuft(canvas, 46, foot, rng, count=6, tall=6, spread=3)


# ---------------------------------------------------------------- le tas de bûches

PILE_X = (9, 37)                       # le tas de bûches, d'ouest en est (points)
BLOCK_X = 46                           # l'axe du billot


def chopping_block(canvas, foot):
    """Le billot : une rouelle de tronc debout, son écorce, son dessus de bois clair à cernes et la hachette fichée dedans."""
    side = (canvas.xs + 0.5 - BLOCK_X) / 5.5
    top_y = foot - 10
    body = (np.abs(side) <= 1) & (canvas.ys >= top_y) & (canvas.ys <= foot - 1 + np.sqrt(np.clip(1 - side ** 2, 0, 1)) * 1.5)
    furrows = (canvas.xs % 3 == 0) & (noise_2d(canvas, 1, 2, 5502) > 0.35)
    paint_ramps(canvas, body, 0.55 - 0.35 * side + 0.15 * (noise_2d(canvas, 1, 3, 5501) - 0.5) - 0.25 * furrows, ("bark", "work_brown"), 0.5,
                normal=np.stack([side, np.full(side.shape, 0.8), np.zeros(side.shape)], -1), height=standing(canvas, foot))
    top, major, minor = ellipse(canvas, BLOCK_X, top_y, 5.5, 2.6)
    rings = (np.hypot(major, minor) * 2.6) % 1 < 0.28
    paint_ramps(canvas, top, 0.9 - 0.25 * major - 0.2 * rings, ("sand",), normal=UP, height=10)
    handle, along = local_stroke(canvas, bezier((BLOCK_X + 1, top_y - 2), (BLOCK_X + 6, top_y - 6), (BLOCK_X + 10, top_y - 12)), 2.0, 1.8)
    paint_ramps(canvas, handle, 0.78 - 0.3 * along, ("oak",), normal=FACADE, height=12)
    head = (box(canvas, BLOCK_X - 4, top_y - 3, BLOCK_X + 1, top_y - 1) & ~((canvas.xs == BLOCK_X - 4) & (canvas.ys == top_y - 3))) & ~handle
    canvas.paint(head, to_ramp(0.7 - 0.35 * (canvas.xs > BLOCK_X - 2) + 0.3 * (canvas.ys == top_y - 3), RAMPS["slate"]), normal=FACADE, height=12)
    return body | top | head | handle


def log_stack(canvas):
    """Le tas de bûches de saule sur ses deux cales, le billot et sa hachette, quelques copeaux dans l'herbe."""
    foot = foot_of(canvas)
    rng = np.random.default_rng(5501)
    contact_shadow(canvas, ellipse(canvas, 32, foot + 0.5, 24, 2.6)[0], alpha=100)
    under = box(canvas, PILE_X[0] + 1, foot - 3, PILE_X[1] - 1, foot)
    canvas.paint(under, RAMPS["cave_dark"][2], normal=UP, height=0)
    chocks = box(canvas, PILE_X[0] + 3, foot - 3, PILE_X[0] + 7, foot) | box(canvas, PILE_X[1] - 7, foot - 3, PILE_X[1] - 3, foot)
    paint_ramps(canvas, chocks, 0.55 - 0.25 * (canvas.ys > foot - 2) + 0.1 * ((canvas.xs + canvas.ys) % 3 == 0), ("oak",), normal=FACADE,
                height=standing(canvas, foot))
    outline(canvas, chocks)
    log_pile(canvas, PILE_X[0], PILE_X[1], foot - 3, 4, 5503)
    block = chopping_block(canvas, foot)
    finish(canvas, foot)
    outline(canvas, block)
    for _ in range(6):
        chip_x, chip_y = BLOCK_X + rng.uniform(-9, 9), foot + rng.uniform(-1, 2)
        if canvas.rgba[int(chip_y), int(chip_x), 3] < 255:
            spot(canvas, chip_x, chip_y, RAMPS["oak"][int(rng.integers(3, 5))])
    grass_tuft(canvas, PILE_X[1] + 2, foot, rng, count=5, tall=5, spread=2)


# ---------------------------------------------------------------- le curage du fossé

def laid_down(canvas, draw, buried):
    """Couche un outil peint debout par `draw` : peint sur une toile à part, retourné haut-bas (son croc pique vers le
    sol), puis posé, sauf là où `buried` le dit enfoncé dans la vase. Rend son masque."""
    scratch = Canvas(canvas.width_px / CELL, canvas.height_px / CELL)
    draw(scratch)
    laid = (scratch.rgba[::-1, :, 3] > 0) & ~buried
    canvas.paint(laid, scratch.rgba[::-1, :, :3], normal=scratch.normal[::-1] * np.array([1.0, -1.0, 1.0]), height=3)
    return laid


def dredge_mound(canvas):
    """Le bourrelet de vase noire tirée du fossé : des mottes luisantes semées de lentille d'eau, deux flaques au pied,
    la grèpe couchée en travers, le croc piqué dans la vase."""
    foot = foot_of(canvas)
    rng = np.random.default_rng(5601)
    contact_shadow(canvas, ellipse(canvas, 33, foot + 0.5, 28, 2.8)[0], alpha=110)
    spread = (canvas.xs + 0.5 - 31) / 27
    lumps = fbm(canvas, 6, 4, 5603)
    crest = foot - 13 * np.clip(1 - spread ** 2, 0, 1) ** 0.6 - 5 * (lumps - 0.5)
    mound = (np.abs(spread) <= 1) & (canvas.ys >= crest) & (canvas.ys <= foot)
    rise = np.clip((foot - canvas.ys) / 13, 0, 1)
    slope_y, slope_x = np.gradient(lumps * 9 - (crest - foot) * 0.3)
    lit = shade(-slope_x, -slope_y - 0.4, np.ones(lumps.shape))
    paint_ramps(canvas, mound, 0.08 + 0.2 * rise + 0.45 * (lit - 0.5), ("tar", "mud"), 0.3 + 0.5 * noise_2d(canvas, 6, 3, 5605),
                normal=np.stack([-slope_x, -slope_y - 0.4, np.ones(lumps.shape)], -1), height=np.clip(foot - canvas.ys, 0, 14))
    glints = mound & (lit > 0.82) & (canvas.ys < foot - 2) & (noise_2d(canvas, 1, 1, 5607) > 0.35)
    canvas.paint(glints, to_ramp(0.35 + 0.5 * (lit - 0.82) / 0.18, RAMPS["mud_sheen"]), normal=UP, height=np.clip(foot - canvas.ys, 0, 14))
    puddles = (ellipse(canvas, 7, foot - 0.5, 5, 1.5)[0] | ellipse(canvas, 57, foot, 4, 1.3)[0]) & ~mound
    canvas.paint(puddles, to_ramp(0.12 + 0.25 * (canvas.ys < foot - 1), RAMPS["wet_chalk"]), normal=UP, height=0)
    spot(canvas, 5, foot - 1, RAMPS["wet_chalk"][4], height=0)
    finish(canvas, foot)
    outline(canvas, mound)
    duckweed = mound & (fbm(canvas, 4, 3, 5609) > 0.6) & (noise_2d(canvas, 1, 1, 5611) > 0.6)
    canvas.paint(duckweed, to_ramp(0.72 + 0.25 * noise_2d(canvas, 1, 1, 5613), RAMPS["fen"]), normal=UP, height=np.clip(foot - canvas.ys + 1, 0, 15))
    for _ in range(4):
        spot(canvas, rng.uniform(3, 12), foot - rng.uniform(0, 1.5), RAMPS["fen"][7], height=1)
    flip = canvas.height_px - 1                       # une ligne y de la toile couchée est la ligne flip - y de l'outil debout
    head_x, head_y = 49, foot - 13
    buried = (canvas.xs > head_x - 7) & (canvas.ys > head_y + 2)
    laid_down(canvas, lambda scratch: grepe(scratch, (4, flip - (foot - 4)), (head_x, flip - head_y), 5615), buried)


# ---------------------------------------------------------------- la borne de chemin

STONE_X, STONE_HALF, STONE_DEPTH = 14, 6.5, 5  # l'axe, la demi-largeur et la profondeur de la borne (points)
SHOULDER_Z = 10                               # la hauteur où la tête arrondie commence


def milestone(canvas):
    """La borne : un bloc de pierre blanche à tête ronde, le liseré rouge sous la tête, deux traits gravés, l'herbe et le
    pissenlit au pied."""
    foot = foot_of(canvas)
    rng = np.random.default_rng(5701)
    contact_shadow(canvas, ellipse(canvas, STONE_X + 2, foot + 0.5, 9, 2.2)[0], alpha=100)
    dx = canvas.xs + 0.5 - STONE_X
    shoulder = foot - SHOULDER_Z

    def front_at(lift):
        """La face sud de la borne, remontée de `lift` points (sa tranche à une profondeur donnée)."""
        base_y = canvas.ys + lift
        return (np.abs(dx) <= STONE_HALF) & (base_y <= foot) & ((base_y >= shoulder) | (dx ** 2 + (base_y - shoulder) ** 2 <= STONE_HALF ** 2))

    face = front_at(0)
    top = np.zeros(canvas.xs.shape, bool)
    for lift in range(1, STONE_DEPTH + 1):
        top |= front_at(lift)
    top &= ~face
    across = np.clip(dx / STONE_HALF, -1, 1)
    grain = noise_2d(canvas, 2, 2, 5703) - 0.5
    paint_ramps(canvas, face, 0.72 - 0.22 * across + 0.08 * grain - 0.15 * (canvas.ys > foot - 3), WHITE_STONE, normal=FACADE,
                height=standing(canvas, foot))
    crown_normal = np.stack([across, np.full(across.shape, -0.2), np.sqrt(np.clip(1 - across ** 2, 0.05, 1))], -1)
    paint_ramps(canvas, top, 0.95 - 0.35 * across + 0.06 * grain, WHITE_STONE, normal=crown_normal, height=SHOULDER_Z + STONE_HALF)
    band = face & (canvas.ys >= shoulder - 1) & (canvas.ys <= shoulder)
    canvas.paint(band, to_ramp(0.62 - 0.3 * across, RAMPS["shutter_red"]), normal=FACADE, height=SHOULDER_Z)
    for stroke_x in (STONE_X - 2, STONE_X + 1):
        cut = box(canvas, stroke_x, shoulder + 3, stroke_x, shoulder + 5)
        canvas.paint(cut, RAMPS["chalk"][2], normal=FACADE, height=SHOULDER_Z - 4)
        canvas.paint(shift(cut, 0, 1), RAMPS["chalk"][6], normal=FACADE, height=SHOULDER_Z - 4)
    moss = face & (canvas.ys > foot - 4) & (noise_2d(canvas, 1, 1, 5705) > 0.6)
    canvas.paint(moss, to_ramp(0.5, RAMPS["fen"]), normal=FACADE, height=2)
    finish(canvas, foot)
    outline(canvas, face | top)
    grass_tuft(canvas, STONE_X - 4, foot, rng, count=7, tall=5, spread=3)
    grass_tuft(canvas, STONE_X + 3, foot, rng, count=5, tall=5, spread=2)
    flower = dandelion(canvas, STONE_X + 13, foot, 4)
    outline(canvas, flower)


def object_piece(name, cells_w, cells_h, draw):
    """La pièce d'un objet posé : l'ancre au milieu de sa largeur, à son pied."""
    return Piece(name, cells_w, cells_h, cells_w / 2, cells_h - EDGE / CELL, False, draw)


PIECES = [
    object_piece("marsh_flemish_gate", 1, 1.25, flemish_gate),
    object_piece("marsh_fence", 1, 1.25, fence),
    object_piece("marsh_stork_platform", 2, 3, stork_platform),
    object_piece("marsh_hand_pump", 2, 1.5, hand_pump),
    object_piece("marsh_willow_faggots", 2, 1.25, willow_faggots),
    object_piece("marsh_log_pile", 2, 1.25, log_stack),
    object_piece("marsh_dredge_mound", 2, 1, dredge_mound),
    object_piece("marsh_milestone", 1, 1, milestone),
]
