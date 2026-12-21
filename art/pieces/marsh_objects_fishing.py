"""Les objets de la pêche et de l'eau du marais audomarois (lot 8), posés au pied des pontons de pêche, devant la cabane
du pêcheur et près des vannes : nasses à anguilles, filet tanné qui sèche, rames, bourriche et seau, potrelles de rechange
des vannes, canards appelants, pieu d'amarrage (vers 1900 : bois, osier, fer, tôle, chanvre).

Chaque pièce est un objet d'une case (son pied), vu de trois quarts et éclairé du nord-ouest comme l'arrosoir
(pieces/marsh_gardens.py) : ombre de contact, normales, hauteur de chaque point, cerne. Les aides déjà peintes des
cabanes (pieces/marsh_cabins_3.py : nasse, séchoir à filets, rame, seau, corde lovée) sont reprises telles quelles.
Tout bloque le passage, sauf les appelants : ils flottent sur l'eau, que le moteur peint sous l'image transparente.
"""
import numpy as np
from kit.canvas import CELL, noise_2d, outline, shift, to_ramp, to_ramps
from kit.charter import RAMPS
from kit.strokes import bezier, contact_shadow, dome_normal, ellipse, stroke
from pieces import Piece
from pieces.marsh_cabins import FACADE, UP, box, dot, rod
from pieces.marsh_cabins_3 import bucket, fish_trap, net_rack, oar, rope_coil
from pieces.marsh_plants import FENS, leaf_blade

MARGIN = 4                                     # le pied d'un objet, en points au-dessus du bas de l'image (l'arrosoir)
WICKER = [RAMPS["straw"], RAMPS["ochre"]]      # l'osier écorcé, blond à brun clair
TARRED = [RAMPS["tar"], RAMPS["work_brown"]]   # le chêne goudronné, noir tirant sur le brun
WATER_DARK = np.array([22, 52, 56])            # le reflet sombre d'un objet sur l'eau vert-bleu du marais


def foot_of(cells_h):
    """La ligne du pied d'un objet haut de `cells_h` cases, en points depuis le haut de l'image."""
    return round(cells_h * CELL) - MARGIN


def painted_since(canvas, before):
    """Les points qu'un dessin a changés depuis `before` (une copie de canvas.rgba) : pour en corriger le relief."""
    return np.any(canvas.rgba != before, axis=-1)


def grass(canvas, x0, x1, foot, rng, count):
    """Quelques brins de l'herbe de la berge devant l'objet : ils le plantent dans le sol."""
    for _ in range(count):
        leaf_blade(canvas, rng.uniform(x0, x1), foot + rng.uniform(0, 2), rng.uniform(-3, 3), rng.uniform(3, 7), rng.uniform(-1, 1), 1.3,
                   0.05 + rng.uniform(0, 0.1), rng.uniform(0.2, 1.0), FENS)


# ---------------------------------------------------------------- 1. les nasses à anguilles

def eel_traps(canvas):
    """Trois nasses d'osier empilées sur l'herbe : deux couchées côte à côte, gueules opposées, la troisième dessus."""
    foot = foot_of(1)
    rng = np.random.default_rng(811)
    contact_shadow(canvas, ellipse(canvas, 16, foot - 1, 15, 3)[0], alpha=90)
    fish_trap(canvas, 28, foot - 10, 21, 5.0, 1, "oak", 812)                 # derrière, gueule à l'est
    fish_trap(canvas, 4, foot - 5, 23, 5.6, -1, "ochre", 813)                # devant, gueule à l'ouest
    before = canvas.rgba.copy()
    fish_trap(canvas, 9, foot - 15, 19, 4.8, -1, "ochre", 814)               # dessus, posée dans le creux des deux autres
    on_top = painted_since(canvas, before) & canvas.relief
    canvas.height[on_top] += 7
    grass(canvas, 26, 31, foot, rng, 3)


# ---------------------------------------------------------------- 2. le filet qui sèche

def net_drying(canvas):
    """Le filet tanné brun-roux qui sèche sur deux perches, ses lièges le long de la ralingue ; le sol se voit au travers."""
    foot = foot_of(2.5)
    rng = np.random.default_rng(821)
    meshes = net_rack(canvas, 12, 52, foot, foot - 70, 822)
    for post_x in (12, 52):
        grass(canvas, post_x - 4, post_x + 4, foot, rng, 3)
    outline(canvas, canvas.rgba[..., 3] > 0)
    canvas.rgba[meshes] = 0
    canvas.relief[meshes] = False
    for post_x in (12, 52):
        contact_shadow(canvas, ellipse(canvas, post_x + 1, foot, 5, 1.6)[0], alpha=100)


# ---------------------------------------------------------------- 3. les rames sur leur chevalet

def trestle(canvas, x0, x1, foot, depth, rise):
    """Le chevalet de bois : une traverse à hauteur de genou sur deux paires de pieds écartés. Rend son masque."""
    beam_y = foot - depth // 2 - rise
    back = rod(canvas, (x0 + 1, foot - depth), (x0 + 3, beam_y), 2, "bark", 0.3) | rod(canvas, (x1 - 1, foot - depth), (x1 - 3, beam_y), 2, "bark", 0.25)
    top = box(canvas, x0, beam_y - 2, x1, beam_y - 1)
    face = box(canvas, x0, beam_y, x1, beam_y + 2)
    grain = 0.08 * (noise_2d(canvas, 6, 1, 831) - 0.5)
    canvas.paint(top, to_ramp(0.78 - 0.2 * (canvas.xs - x0) / (x1 - x0) + grain, RAMPS["sandstone"]), normal=UP, height=rise)
    canvas.paint(face, to_ramp(0.5 - 0.15 * (canvas.xs - x0) / (x1 - x0) + grain, RAMPS["bark"]), normal=FACADE, height=rise - 1)
    front = rod(canvas, (x0 - 2, foot), (x0 + 3, beam_y + 2), 2, "bark", 0.6) | rod(canvas, (x1 + 2, foot), (x1 - 3, beam_y + 2), 2, "bark", 0.4)
    outline(canvas, back | top | face | front)
    return back | top | face | front


def oars(canvas):
    """Une paire de rames appuyées en croix sur un chevalet : les poignées dans l'herbe, les pelles peintes en l'air."""
    foot = foot_of(2)
    rng = np.random.default_rng(832)
    contact_shadow(canvas, ellipse(canvas, 16, foot - 3, 15, 4)[0], alpha=80)
    trestle(canvas, 6, 26, foot, 8, 16)
    for grip, blade in (((11, foot + 1), (25, foot - 56)), ((21, foot + 1), (7, foot - 56))):
        before = canvas.rgba.copy()
        oar(canvas, grip, blade, "boat_blue")
        changed = painted_since(canvas, before)
        canvas.height[changed] = np.clip(grip[1] - canvas.ys[changed], 1, 250)
        canvas.relief[changed] = True
    grass(canvas, 3, 29, foot + 1, rng, 6)


# ---------------------------------------------------------------- 4. la bourriche et le seau

def creel(canvas, centre, foot, half, tall, seed):
    """La bourriche : un haut panier d'osier étroit, un peu évasé, tressé en rangs serrés sur ses montants, deux cercles
    de brins tordus ; le couvercle bombé sous son ombre, fermé d'une cheville ; l'anse de corde. Rend son masque."""
    up = foot - canvas.ys - 0.5
    width = half * (0.86 + 0.14 * np.clip(up / tall, 0, 1))
    across = (canvas.xs + 0.5 - centre) / width
    body = (np.abs(across) <= 1) & (up >= 0) & (up < tall)
    stake = np.floor((np.arcsin(np.clip(across, -1, 1)) / np.pi + 0.5) * 6)            # les montants, serrés vers les bords
    row = np.floor(up / 2)
    over = (stake + row) % 2 == 0                                                       # le brin passe devant le montant
    bands = (np.abs(up - 2.5) < 1) | (np.abs(up - (tall - 3.5)) < 1)
    value = 0.62 - 0.42 * across + 0.14 * over - 0.3 * (up % 2 >= 1) + 0.2 * bands - 0.15 * (up < 1)
    hue = 0.55 + 0.3 * (noise_2d(canvas, 2, 3, seed) - 0.5) - 0.5 * bands
    normal = np.stack([across, np.full(across.shape, 0.8), np.zeros(across.shape)], -1)
    canvas.paint(body, to_ramps(value, WICKER, hue), normal=normal, height=np.clip(up + 1, 0, 255))
    canvas.paint(body & (up >= tall - 1.5), to_ramps(0.2 - 0.2 * across, WICKER, np.full(body.shape, 0.8)))   # l'ombre du couvercle
    lid, major, minor = ellipse(canvas, centre, foot - tall - 1, half + 0.8, 2.6)
    spokes = (np.floor(np.arctan2(minor, major) / (np.pi / 5)) % 2 == 0) & (np.hypot(major, minor) > 0.35)
    canvas.paint(lid, to_ramps(0.85 - 0.35 * (major + minor) / 2 - 0.18 * spokes, WICKER, np.full(lid.shape, 0.15)), normal=UP, height=tall + 1)
    canvas.paint(lid & (minor > 0.55), to_ramps(0.45 - 0.3 * major, WICKER, np.full(lid.shape, 0.5)))      # la tranche du couvercle
    handle, _ = stroke(canvas, bezier((centre - half + 1, foot - tall - 1), (centre, foot - tall - 12), (centre + half - 1, foot - tall - 1), 30), 1.2)
    handle &= ~lid | (canvas.ys < foot - tall - 2)
    canvas.paint(handle, to_ramp(0.7 - 0.35 * (canvas.xs > centre), RAMPS["straw"]), normal=FACADE, height=tall + 4)
    peg = box(canvas, centre - 1, foot - tall + 1, centre + 1, foot - tall + 3)
    canvas.paint(peg, to_ramp(0.75 - 0.4 * (canvas.xs > centre), RAMPS["oak"]))
    shapes = body | lid | handle | peg
    outline(canvas, shapes)
    return shapes


def fish_basket(canvas):
    """La bourriche à poisson debout dans l'herbe, et à côté le seau de bois cerclé de fer, une anguille qui en sort."""
    foot = foot_of(1.5)
    rng = np.random.default_rng(841)
    contact_shadow(canvas, ellipse(canvas, 16, foot, 14, 2.4)[0], alpha=100)
    creel(canvas, 11, foot, 5.5, 20, 842)
    before = canvas.rgba.copy()
    bucket(canvas, 24, foot + 1, "oak", "eel", height=10, half_top=5.5)
    hoops = painted_since(canvas, before) & ((canvas.ys == foot - 1) | (canvas.ys == foot - 7)) & (np.abs(canvas.xs + 0.5 - 24) <= 5.5)
    canvas.paint(hoops, to_ramp(0.75 - 0.4 * (canvas.xs + 0.5 - 24) / 5.5, RAMPS["slate"]))
    grass(canvas, 3, 29, foot + 1, rng, 6)


# ---------------------------------------------------------------- 5. les potrelles de rechange

def stop_plank(canvas, x0, x1, ground_y, depth, z0, thick, seed):
    """Un madrier de chêne goudronné couché d'est en ouest : son dessus luisant, sa face sud sombre veinée, l'arête usée
    qui montre le bois, les deux bouts ferrés et rivés. Rend son masque."""
    top = box(canvas, x0, ground_y - depth - z0 - thick, x1, ground_y - z0 - thick - 1)
    face = box(canvas, x0, ground_y - z0 - thick, x1, ground_y - z0 - 1)
    along = (canvas.xs - x0) / max(x1 - x0, 1)
    grain = noise_2d(canvas, 8, 1, seed) - 0.5
    sheen = top & (noise_2d(canvas, 9, 1, seed + 1) > 0.7) & ((canvas.ys + seed) % 2 == 0)
    back_edge = canvas.ys == ground_y - depth - z0 - thick
    arris = canvas.ys == ground_y - z0 - thick - 1
    canvas.paint(top, to_ramps(0.76 - 0.2 * along + 0.2 * grain - 0.35 * back_edge + 0.12 * arris, TARRED, np.full(top.shape, 0.6)), normal=UP,
                 height=z0 + thick)
    canvas.paint(sheen & ~back_edge & ~arris, to_ramp(0.6 - 0.25 * along, RAMPS["sandstone"]))                 # le goudron qui luit
    canvas.paint(face, to_ramps(0.22 - 0.1 * along + 0.15 * grain - 0.15 * (canvas.ys == ground_y - z0 - 1), TARRED, np.full(face.shape, 0.5)),
                 normal=FACADE, height=np.clip(ground_y - canvas.ys - 0.5, z0, z0 + thick))
    worn = arris & top & (noise_2d(canvas, 2, 1, seed + 2) > 0.8)
    canvas.paint(worn, RAMPS["oak"][2])
    shoes = (top | face) & ((canvas.xs <= x0 + 1) | (canvas.xs >= x1 - 1))
    canvas.paint(shoes, to_ramp(0.5 - 0.3 * face - 0.15 * (canvas.xs > (x0 + x1) / 2), RAMPS["slate"]))
    for rivet_x in (x0 + 1, x1 - 1):
        dot(canvas, rivet_x, ground_y - z0 - thick + 1, RAMPS["slate"][3])
    return top | face


# Les madriers de la pile, du nord au sud et de bas en haut (l'ordre où on les peint) : x0, x1, leur bord sud au sol
# en points depuis le pied de la pièce, leur rang.
PLANK_PILE = ((10, 56, -12, 0), (6, 52, -7, 0), (9, 57, -2, 0), (12, 54, -9, 1), (7, 50, -4, 1), (15, 47, -7, 2))


def stop_planks(canvas):
    """La pile de potrelles de rechange d'une vanne : des madriers goudronnés à bouts ferrés, à plat sur deux cales, en
    gradins (trois, deux, un) : chaque rang montre son dessus luisant et sa face sombre."""
    foot = foot_of(1.5)
    rng = np.random.default_rng(851)
    contact_shadow(canvas, box(canvas, 6, foot - 8, 58, foot + 1), alpha=120)
    shapes = np.zeros(canvas.xs.shape, bool)
    for chock_x in (15, 47):                                                # les deux cales, en travers sous la pile
        shapes |= stop_plank_chock(canvas, chock_x, foot, 17)
    for index, (x0, x1, ground, layer) in enumerate(PLANK_PILE):
        shapes |= stop_plank(canvas, x0, x1, foot + ground, 5, 3 + 4 * layer, 4, 852 + 3 * index)
    outline(canvas, shapes)
    grass(canvas, 2, 8, foot + 1, rng, 3)
    grass(canvas, 54, 62, foot + 1, rng, 3)


def stop_plank_chock(canvas, x, foot, depth):
    """Une cale de bois brut, en travers sous la pile : sa face sud et son dessus, un peu de mousse."""
    face = box(canvas, x - 3, foot - 3, x + 3, foot - 1)
    top = box(canvas, x - 3, foot - depth - 3, x + 3, foot - 4)
    canvas.paint(top, to_ramp(0.75 - 0.25 * (canvas.xs > x), RAMPS["bark"]), normal=UP, height=3)
    canvas.paint(face, to_ramp(0.5 - 0.25 * (canvas.xs > x), RAMPS["bark"]), normal=FACADE, height=np.clip(foot - canvas.ys, 0, 3))
    canvas.paint(face & (canvas.ys == foot - 1) & (canvas.xs % 2 == 0), RAMPS["fen"][3])
    return face | top


# ---------------------------------------------------------------- 6. les canards appelants

def decoy(canvas, x, waterline, facing, chipped, seed):
    """Un canard appelant de bois peint en colvert, à flot : tête verte, collier blanc, poitrine brune, flancs gris, miroir
    bleu, queue noire et blanche, bec jaune ; `chipped` : la peinture écaillée montre le bois. Rend son masque."""
    body, major, minor = ellipse(canvas, x, waterline - 1.5, 6.6, 3.6)
    body &= canvas.ys < waterline
    forward = major * facing
    tail, _ = stroke(canvas, bezier((x - facing * 5, waterline - 3), (x - facing * 7.5, waterline - 3.5), (x - facing * 8.5, waterline - 5.5), 10), 2.2, 1.0)
    neck, _, _ = ellipse(canvas, x + facing * 3.6, waterline - 5, 2.0, 2.0)
    head, head_major, head_minor = ellipse(canvas, x + facing * 4.6, waterline - 7.2, 2.6, 2.2)
    bill = box(canvas, min(x + facing * 6.5, x + facing * 8.5), waterline - 7, max(x + facing * 6.5, x + facing * 8.5), waterline - 6)
    flank = 0.62 - 0.3 * minor - 0.12 * major
    canvas.paint(body, to_ramp(flank, RAMPS["chalk_cool"]), normal=dome_normal(major, minor), height=np.clip(waterline - canvas.ys, 1, 12))
    canvas.paint(body & (minor < -0.35), to_ramp(0.36 - 0.15 * minor - 0.1 * major, RAMPS["sandstone"]))                   # le dos gris-brun
    canvas.paint(body & (forward > 0.5), to_ramp(0.62 - 0.3 * minor, RAMPS["earth_red"]))                     # la poitrine
    canvas.paint(body & (forward < -0.6), to_ramp(0.4 - 0.2 * minor, RAMPS["tar"]))                           # la queue
    canvas.paint(tail, RAMPS["tar"][2], normal=UP, height=4)
    canvas.paint(body & (np.abs(forward + 0.15) < 0.22) & (np.abs(minor + 0.05) < 0.25), RAMPS["boat_blue"][3])  # le miroir
    canvas.paint(neck | head, to_ramp(0.62 - 0.3 * (head_major + head_minor) / 2, RAMPS["shutter_green"]), normal=dome_normal(head_major, head_minor),
                 height=np.clip(waterline - canvas.ys, 1, 12))
    canvas.paint(neck & ~head & (canvas.ys == waterline - 5), RAMPS["whitewash"][5])                        # le collier blanc
    canvas.paint(bill, RAMPS["buttercup"][3], normal=UP, height=7)
    dot(canvas, int(x + facing * 5), int(waterline - 8), RAMPS["eye"][0])
    shapes = body | tail | neck | head | bill
    if chipped:
        flakes = (body | head) & ~bill & (noise_2d(canvas, 1.5, 1.5, seed) > 0.6)
        canvas.paint(flakes, to_ramp(0.85 - 0.3 * (canvas.ys > waterline - 3), RAMPS["sand"]))
    outline(canvas, shapes)
    return shapes


def water_marks(canvas, shapes, waterline_of, rings):
    """Sur l'eau, là où rien n'est peint : le liseré clair de la ride au pied de chaque appelant, son reflet sombre et
    ridé, renversé sous la ligne d'eau, et un rond qui s'éloigne. `rings` : (x, y, rayon) de chaque ride. Sans relief."""
    free = canvas.rgba[..., 3] == 0
    rows, cols = np.nonzero(shapes)
    lines = waterline_of[rows, cols]
    hem = np.zeros(shapes.shape, bool)
    hem[np.minimum(lines + 1, canvas.height_px - 1), cols] = True                        # sous le cerne de la coque
    hem = (hem | shift(hem, 0, 1) | shift(hem, 0, -1)) & free
    target = lines + 2 + (lines - 1 - rows) // 2
    keep = (target < canvas.height_px) & free[np.minimum(target, canvas.height_px - 1), cols]
    keep &= ~((target % 2 == 0) & (cols % 4 < 2))                                                  # l'eau ride le reflet
    canvas.rgba[target[keep], cols[keep], :3] = WATER_DARK
    canvas.rgba[target[keep], cols[keep], 3] = 120
    canvas.rgba[hem, :3] = RAMPS["mud_sheen"][4]
    canvas.rgba[hem, 3] = 210
    for x, y, radius in rings:
        ring = ellipse(canvas, x, y, radius, radius * 0.3)[0] & ~ellipse(canvas, x, y, radius - 1.2, radius * 0.3 - 0.7)[0]
        ring &= (canvas.rgba[..., 3] == 0) & (noise_2d(canvas, 2, 1, int(x)) > 0.35)
        canvas.rgba[ring, :3] = RAMPS["mud_sheen"][3]
        canvas.rgba[ring, 3] = 140


def cord(canvas, points, under):
    """La cordelette qui relie les appelants, à fleur d'eau : un fil de chanvre, noyé par endroits (`under` : la part
    noyée, d'un point sur combien)."""
    line, along = stroke(canvas, bezier(*points, 30), 1.0)
    line &= canvas.rgba[..., 3] == 0
    dry = line & (np.floor(along * 30) % under != 0)
    canvas.rgba[dry, :3] = RAMPS["straw"][2]
    canvas.rgba[dry, 3] = 230


DECOYS = ((15, 12, False, 861), (24, 20, True, 862), (13, 28, False, 863))   # x, ligne d'eau, écaillé, graine : tous face au courant
SINKER = (3.5, 20.0)                                                         # où la cordelette plonge vers le plomb


def decoy_ducks(canvas):
    """Trois appelants à flot, reliés par une cordelette à un petit poids qu'on devine sous l'eau ; leurs reflets, leurs
    rides. Le fond reste transparent : l'eau du jeu se voit dessous."""
    shapes = np.zeros(canvas.xs.shape, bool)
    waterline_of = np.zeros(canvas.xs.shape, int)
    for x, waterline, chipped, seed in DECOYS:
        duck = decoy(canvas, x, waterline, -1, chipped, seed)
        waterline_of[duck & ~shapes] = waterline
        shapes |= duck
    for x, waterline, _, _ in DECOYS:                                   # chaque appelant tiré par la poitrine vers le plomb
        breast = (x - 6, waterline - 1)
        cord(canvas, (breast, ((breast[0] + SINKER[0]) / 2, max(breast[1], SINKER[1]) + 1), SINKER), 4)
    weight = ellipse(canvas, SINKER[0], SINKER[1] + 1.5, 2.0, 1.2)[0] & (canvas.rgba[..., 3] == 0)          # le plomb, sous l'eau
    canvas.rgba[weight, :3] = RAMPS["slate"][2]
    canvas.rgba[weight, 3] = 150
    water_marks(canvas, shapes, waterline_of, [(x, waterline, 9) for x, waterline, _, _ in DECOYS] + [(SINKER[0], SINKER[1] + 0.5, 3)])


# ---------------------------------------------------------------- 7. le pieu d'amarrage

def tin_lantern(canvas, x, top):
    """La lanterne de tôle pendue à son crochet : l'anneau, le chapeau conique percé, la cage à quatre vitres et la
    bougie, le fond rond. Rend son masque ; (x, top + 7) est son cœur."""
    ring = (np.abs(np.hypot(canvas.xs + 0.5 - x, canvas.ys + 0.5 - top - 1.5) - 1.6) < 0.55) & (canvas.ys < top + 2)
    cap = (canvas.ys >= top + 2) & (canvas.ys <= top + 4) & (np.abs(canvas.xs + 0.5 - x) <= 1.5 + (canvas.ys - top - 2) * 1.2)
    cage = box(canvas, x - 3, top + 5, x + 2, top + 10)
    base = box(canvas, x - 3, top + 11, x + 2, top + 12)
    side = (canvas.xs + 0.5 - x) / 3
    canvas.paint(ring, RAMPS["iron"][2])
    canvas.paint(cap | base, to_ramp(0.75 - 0.35 * side - 0.15 * base, RAMPS["chalk_cool"]), normal=UP, height=40)
    canvas.paint(cage, to_ramp(0.55 - 0.3 * side, RAMPS["glass"]), normal=FACADE, height=36)
    canvas.paint(cage & ((canvas.xs == x - 3) | (canvas.xs == x + 2) | (canvas.xs == x)), to_ramp(0.6 - 0.35 * side, RAMPS["stone"]))
    flame = box(canvas, x - 2, top + 6, x - 1, top + 8)
    canvas.paint(flame, RAMPS["lamp"][3])
    canvas.paint(box(canvas, x - 2, top + 9, x - 1, top + 10), RAMPS["chalk_warm"][5])
    shapes = ring | cap | cage | base
    outline(canvas, shapes)
    return shapes


# Le haut de la lanterne du pieu (son anneau), en points dans l'image. Elle n'éclaire pas la nuit : la pièce ne déclare
# pas de lampe (Piece.lamp), qui prendrait une des seize lumières du rendu à chaque pieu posé.
LANTERN = (23, 19)


def mooring_post(canvas):
    """Le pieu d'amarrage de chêne noirci planté au bord de la berge : son bout arrondi par les ans, l'amarre tournée deux
    fois autour, lovée à son pied ; la lanterne de tôle pendue à un crochet."""
    foot = foot_of(2)
    rng = np.random.default_rng(871)
    centre, half, tall = 13, 3.5, 44
    contact_shadow(canvas, ellipse(canvas, 15, foot, 10, 2.4)[0], alpha=110)
    up = foot - canvas.ys - 0.5
    across = (canvas.xs + 0.5 - centre) / half
    post = (np.abs(across) <= 1) & (up >= 0) & (up <= tall)
    cracks = (noise_2d(canvas, 1, 6, 872) > 0.7) & (np.abs(across) < 0.8)
    value = 0.62 - 0.42 * across - 0.22 * cracks + 0.1 * (noise_2d(canvas, 2, 8, 873) - 0.5) - 0.1 * (up < 6)
    canvas.paint(post, to_ramps(value, [RAMPS["bark"], RAMPS["tar"]], np.full(post.shape, 0.3)),
                 normal=np.stack([across, np.full(across.shape, 0.8), np.zeros(across.shape)], -1), height=np.clip(up + 1, 0, 255))
    crown, major, minor = ellipse(canvas, centre, foot - tall, half, 1.8)
    canvas.paint(crown, to_ramp(0.7 - 0.3 * (major + minor) / 2 - 0.2 * ((np.hypot(major, minor) * 2.5) % 1 < 0.3), RAMPS["sandstone"]), normal=UP, height=tall)
    turns = np.zeros(post.shape, bool)
    for level in (25, 21.5):                                                    # deux tours d'amarre, en biais
        turns |= post & (np.abs(up - level - (canvas.xs - centre) * 0.45) < 0.9)
    canvas.paint(turns, to_ramp(0.78 - 0.4 * across - 0.22 * ((canvas.xs + canvas.ys) % 2 == 0), RAMPS["straw"]))
    hook = box(canvas, centre + 3, LANTERN[1] - 3, LANTERN[0] + 1, LANTERN[1] - 3) | box(canvas, LANTERN[0], LANTERN[1] - 3, LANTERN[0], LANTERN[1] - 1)
    canvas.paint(hook, RAMPS["iron"][1], normal=FACADE, height=foot - LANTERN[1] + 3)
    rope, _ = stroke(canvas, bezier((centre + 3, foot - 21), (centre + 6, foot - 12), (centre + 5, foot - 3), 24), 1.6)
    canvas.paint(rope & ~post, to_ramp(0.65, RAMPS["straw"]), normal=FACADE, height=np.clip(foot - canvas.ys, 1, 30))
    outline(canvas, post | crown | turns | hook | rope)
    rope_coil(canvas, 18, foot - 1)
    tin_lantern(canvas, *LANTERN)
    grass(canvas, 4, 12, foot + 1, rng, 4)


PIECES = [
    Piece("marsh_eel_traps", 1, 1, 0.5, foot_of(1) / CELL, False, eel_traps),
    Piece("marsh_net_drying", 2, 2.5, 1.0, foot_of(2.5) / CELL, False, net_drying),
    Piece("marsh_oars", 1, 2, 0.5, foot_of(2) / CELL, False, oars),
    Piece("marsh_fish_basket", 1, 1.5, 0.5, foot_of(1.5) / CELL, False, fish_basket),
    Piece("marsh_stop_planks", 2, 1.5, 1.0, foot_of(1.5) / CELL, False, stop_planks),
    Piece("marsh_decoy_ducks", 1, 1, 0.5, foot_of(1) / CELL, False, decoy_ducks),
    Piece("marsh_mooring_post", 1, 2, 0.5, foot_of(2) / CELL, False, mooring_post),
]
