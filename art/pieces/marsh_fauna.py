"""La petite faune du marais (lot 8) : les images d'animation des bêtes que le moteur fait vivre au-dessus de l'eau et
des prés — les libellules (l'anax empereur, bleu ; le sympétrum, rouge), les papillons (la piéride, le citron, le paon
du jour), les canards qui nagent (le colvert et sa cane) et le gardon qui saute. Ce ne sont pas des objets posés au
sol : le moteur les déplace et alterne leurs images. Chaque bête regarde l'est ; il la retourne en miroir pour l'ouest.

Les bêtes font de 8 à 14 points : à cette taille une ellipse bave, elles sont donc peintes point par point d'après de
petits gabarits de caractères (une lettre = une encre, « . » = rien). Les ailes, les rides et les reflets sont
translucides (alpha sous 255) : le moteur garde le relief de l'eau sous un point couvert à moins de moitié. Le
poisson, lui, se plie à chaque image : il est tracé le long d'une courbe. Lumière du nord-ouest (charte) ; le corps de
chaque bête est cerné, ses ailes et ses gouttes d'un cerne léger.
"""
from typing import NamedTuple, Optional

import numpy as np
from kit.canvas import CELL, grow, outline
from kit.charter import COLOURS, RAMPS
from kit.strokes import bezier, ellipse
from pieces import Piece

UP = np.array([0.0, 0.0, 1.0])
FLANK = np.array([0.0, 0.6, 0.8])            # un flanc tourné vers le sud, vu de trois quarts
FLIGHT = 16                                   # la hauteur de vol d'un insecte, en points (une demi-case)
DUCK_WATER = 20                               # la ligne d'eau d'un canard, en points depuis le haut de l'image
FISH_WATER = 56                               # le point d'eau d'où sort le gardon (ancre 1,75 case)


class Ink(NamedTuple):
    colour: tuple
    alpha: int = 255
    normal: Optional[np.ndarray] = None


def cells(canvas, left, top, rows, chars):
    """Le masque des points d'un gabarit qui portent l'un des caractères `chars` : la ligne j, colonne i du gabarit est
    le point (left + i, top + j)."""
    grid = np.array([list(row) for row in rows])
    assert len({len(row) for row in rows}) == 1, "les lignes d'un gabarit ont toutes la même longueur"
    rows_hit, cols_hit = np.nonzero(np.isin(grid, list(chars)))
    mask = np.zeros(canvas.xs.shape, bool)
    mask[top + rows_hit, left + cols_hit] = True
    return mask


def stamp(canvas, left, top, rows, inks, lowest=None):
    """Peint un gabarit : chaque caractère prend son encre `inks[caractère]` (« . » : rien). Une encre translucide se
    pose par-dessus ce qui est peint (fondu « over »). `lowest` : aucun point sous cette ligne (le canard enfoncé dans
    l'eau). Rend le masque des points peints."""
    unknown = set("".join(rows)) - set(inks) - {"."}
    assert not unknown, f"encre inconnue : {unknown}"
    painted = np.zeros(canvas.xs.shape, bool)
    for char, ink in inks.items():
        hit = cells(canvas, left, top, rows, char)
        if lowest is not None:
            hit &= canvas.ys <= lowest
        veil(canvas, hit, ink.colour, ink.alpha, ink.normal)
        painted |= hit
    return painted


def veil(canvas, mask, colour, alpha, normal=None):
    """Pose une couleur d'opacité `alpha` par-dessus ce qui est déjà peint (un point vide la prend telle quelle)."""
    if alpha >= 255:
        canvas.paint(mask, colour, normal=normal, height=FLIGHT if normal is not None else None)
        return
    below = canvas.rgba[mask].astype(float)
    cover = alpha / 255.0
    total = cover + below[:, 3] / 255.0 * (1 - cover)
    mixed = (np.asarray(colour, float) * cover + below[:, :3] * (below[:, 3:] / 255.0) * (1 - cover)) / np.maximum(total, 1e-6)[:, None]
    canvas.rgba[mask, :3] = np.round(mixed).astype(np.uint8)
    canvas.rgba[mask, 3] = np.round(total * 255).astype(np.uint8)


def halo(canvas, mask, colour, alpha):
    """Un cerne léger autour de `mask`, là où rien n'est peint : une goutte, une aile, qu'un cerne noir alourdirait."""
    ring = grow(mask) & ~mask & (canvas.rgba[..., 3] == 0)
    canvas.rgba[ring, :3] = colour
    canvas.rgba[ring, 3] = alpha


def rise(canvas, mask, foot):
    """La hauteur de chaque point au-dessus de `foot` (l'eau), pour le relief."""
    canvas.height[mask] = np.clip(foot - canvas.ys[mask], 0, 255)
    canvas.relief[mask] = True


def mirrored(rows):
    """Les lignes d'un gabarit retournées de haut en bas (les ailes du sud d'après celles du nord), sans reflet de
    lumière : la lumière vient du nord, le reflet « h » devient membrane « w »."""
    return tuple(row.replace("h", "w") for row in reversed(rows))


# ---------------------------------------------------------------- les libellules

WING_INKS = {
    "w": Ink(RAMPS["glass"][5], 95),                      # la membrane, presque incolore
    "v": Ink(RAMPS["chalk_cool"][5], 175),                # la nervure du bord d'attaque, qui accroche le jour
    "h": Ink(COLOURS["foam"], 225),                       # le reflet du ciel
    "i": Ink(RAMPS["thrift"][3], 150),                    # l'irisation rose
}
ANAX = {                                                  # l'anax empereur : thorax vert pomme, abdomen bleu ciel
    "wings": (
        "......v......v...",
        ".....wv.....ws...",
        ".....hwv....wv...",
        ".....wwv....wv...",
        "......wiv..wv....",
        ".......wwv.hv....",
        "........wwvwv....",
        ".........wvwv....",
    ),
    "body": (
        "..kakaakaatttee..",
        "........AATTTEE..",
    ),
    "inks": {
        "s": Ink(RAMPS["ochre"][2], 235),                 # le ptérostigma brun-jaune
        "k": Ink(RAMPS["tar"][1], 255, UP),               # la ligne noire du dos, les appendices
        "a": Ink(RAMPS["fall"][3], 255, UP),              # le dessus de l'abdomen
        "A": Ink(RAMPS["boat_blue"][3], 255, FLANK),
        "t": Ink(RAMPS["fen"][7], 255, UP),               # le thorax
        "T": Ink(RAMPS["fen"][4], 255, FLANK),
        "e": Ink(RAMPS["verdigris"][4], 255, UP),         # les gros yeux bleu-vert
        "E": Ink(RAMPS["boat_blue"][2], 255, FLANK),
    },
    "fan": ((19.5, -122, -68), (17.5, -150, -104), 8.2),  # le battement : (base x, angles) des ailes avant, arrière ; longueur
}
DARTER = {                                                # le sympétrum : plus petit, rouge sang, ailes ambrées à la base
    "wings": (
        ".................",
        ".................",
        "......v.....v....",
        ".....wv....ws....",
        ".....hwv...wv....",
        "......wiv.wv.....",
        ".......wwvhv.....",
        "........ggwg.....",
    ),
    "body": (
        "...krkrrrrttee...",
        "........RRTTEE...",
    ),
    "inks": {
        "s": Ink(RAMPS["shutter_red"][1], 235),
        "g": Ink(RAMPS["trefoil"][1], 150),               # l'ambre de la base des ailes
        "k": Ink(RAMPS["tar"][1], 255, UP),
        "r": Ink(RAMPS["geranium"][2], 255, UP),
        "R": Ink(RAMPS["shutter_red"][1], 255, FLANK),
        "t": Ink(RAMPS["earth_red"][3], 255, UP),
        "T": Ink(RAMPS["work_brown"][2], 255, FLANK),
        "e": Ink(RAMPS["shutter_red"][3], 255, UP),
        "E": Ink(RAMPS["work_brown"][1], 255, FLANK),
    },
    "fan": ((18.5, -120, -68), (16.5, -148, -104), 6.6),
}
WING_LEFT, WING_TOP, BODY_TOP = 8, 8, 16                  # le coin des gabarits ; la ligne du dos


def wing_fan(canvas, base_x, base_y, low, high, length, south):
    """Le battement d'une aile : l'éventail qu'elle balaie, entre les angles `low` et `high` (degrés, l'est à 0, le nord
    à -90), voilé, plus marqué au bord de fuite où l'aile s'attarde."""
    dx, dy = canvas.xs + 0.5 - base_x, canvas.ys + 0.5 - base_y
    angle = np.degrees(np.arctan2(-dy if south else dy, dx))
    reach = np.hypot(dx, dy)
    fan = (angle >= low) & (angle <= high) & (reach >= 1.0) & (reach <= length)
    edge = fan & ((angle <= low + 9) | (angle >= high - 9) | (reach > length - 1.1))
    veil(canvas, fan & ~edge, RAMPS["glass"][5], 62)
    veil(canvas, edge, RAMPS["glass"][5], 118)
    return fan


def dragonfly(kind, beating):
    """Une libellule vue de dessus, tournée vers l'est : quatre ailes de verre (image 0) ou leur battement flou (image 1),
    puis le corps fin et long, cerné."""
    def draw(canvas):
        inks = {**WING_INKS, **kind["inks"]}
        if beating:
            (fore_x, fore_low, fore_high), (hind_x, hind_low, hind_high), length = kind["fan"]
            wings = np.zeros(canvas.xs.shape, bool)
            for south, base_y in ((False, BODY_TOP), (True, BODY_TOP + 2)):
                wings |= wing_fan(canvas, hind_x, base_y, hind_low, hind_high, length, south)
                wings |= wing_fan(canvas, fore_x, base_y, fore_low, fore_high, length, south)
        else:
            wings = stamp(canvas, WING_LEFT, WING_TOP, kind["wings"], inks)
            wings |= stamp(canvas, WING_LEFT, BODY_TOP + 2, mirrored(kind["wings"]), inks)
        body = stamp(canvas, WING_LEFT, BODY_TOP, kind["body"], inks)
        outline(canvas, body)
        halo(canvas, wings, RAMPS["sea"][12], 70)
    return draw


# ---------------------------------------------------------------- les papillons

BODY_INKS = {
    "b": Ink(RAMPS["hair_black"][2], 255, UP),            # le corps velu
    "q": Ink(RAMPS["hair_black"][3], 255, UP),            # la tête
    "a": Ink(RAMPS["hair_black"][1], 255),                # les antennes
}
BUTTERFLY_LEFT, OPEN_TOP, CLOSED_TOP = 12, 12, 11         # le corps sur la ligne 16 dans les deux images
WHITE = {                                                 # la piéride : blanc crème, pointes et taches noires
    "open": (
        ".....wkk",
        ".ww.wwwk",
        ".wwwwkw.",
        "..gggwa.",
        "bbbbq...",
        "..gggwa.",
        ".wwwwkw.",
        ".ww.wwwk",
        ".....wkk",
    ),
    "closed": (
        "...uu...",
        "..yuu...",
        ".yyyuk..",
        "yyyyyua.",
        "dyyyya..",
        "bbbbq...",
    ),
    "inks": {
        "w": Ink(RAMPS["whitewash"][6], 255, UP),
        "g": Ink(RAMPS["whitewash"][4], 255, UP),         # la base des ailes, poudrée de gris
        "k": Ink(RAMPS["tar"][2], 255, UP),
        "u": Ink(RAMPS["whitewash"][5], 255, FLANK),      # le dessous de l'aile avant
        "y": Ink(RAMPS["meadow_warm"][6], 255, FLANK),    # le dessous jaune pâle de l'aile arrière
        "d": Ink(RAMPS["meadow_warm"][5], 255, FLANK),
    },
}
YELLOW = {                                                # le citron : jaune soufre, ailes pointues, un point orange
    "open": (
        "......yy",
        ".yy.yyyY",
        "yyyyyoy.",
        "..YYYya.",
        "bbbbq...",
        "..YYYya.",
        "yyyyyoy.",
        ".yy.yyyY",
        "......yy",
    ),
    "closed": (
        "....l...",
        "...ll...",
        "..llvl..",
        ".lvlola.",
        "lvllla..",
        "bbbbq...",
    ),
    "inks": {
        "y": Ink(RAMPS["buttercup"][4], 255, UP),
        "Y": Ink(RAMPS["buttercup"][3], 255, UP),
        "o": Ink(RAMPS["shell_orange"][2], 255, UP),
        "l": Ink(RAMPS["meadow_warm"][6], 255, FLANK),    # le dessous vert-jaune, une feuille
        "v": Ink(RAMPS["meadow_warm"][4], 255, FLANK),    # sa nervure
    },
}
PEACOCK = {                                               # le paon du jour : rouge-brun, bords sombres, quatre ocelles
    "open": (
        ".....ddd",
        ".di.reid",
        ".drrrrr.",
        "..RRRra.",
        "bbbbq...",
        "..RRRra.",
        ".drrrrr.",
        ".di.reid",
        ".....ddd",
    ),
    "closed": (
        "...nn...",
        "..nnm...",
        ".nmnnn..",
        "nnnmnna.",
        "nnmnna..",
        "bbbbq...",
    ),
    "inks": {
        "r": Ink(RAMPS["brick"][4], 255, UP),
        "R": Ink(RAMPS["brick"][3], 255, UP),             # le rouge plus sombre près du corps
        "d": Ink(RAMPS["bark"][1], 255, UP),              # le bord brun-noir
        "e": Ink(RAMPS["trefoil"][2], 255, UP),           # l'ocelle de l'aile avant : jaune pâle et bleu
        "i": Ink(RAMPS["forget_me_not"][2], 255, UP),     # l'ocelle bleu (et celui de l'aile arrière)
        "n": Ink(RAMPS["bark"][0], 255, FLANK),           # le dessous presque noir, une feuille morte
        "m": Ink(RAMPS["bark"][2], 255, FLANK),           # ses stries
    },
}


def butterfly(kind, closed):
    """Un papillon tourné vers l'est : ailes ouvertes vues de dessus (image 0), ou presque fermées, dressées, de profil
    (image 1) ; le corps reste sur la même ligne d'une image à l'autre."""
    def draw(canvas):
        inks = {**BODY_INKS, **kind["inks"]}
        rows, top = (kind["closed"], CLOSED_TOP) if closed else (kind["open"], OPEN_TOP)
        insect = stamp(canvas, BUTTERFLY_LEFT, top, rows, inks)
        outline(canvas, insect & ~cells(canvas, BUTTERFLY_LEFT, top, rows, "a"))
    return draw


# ---------------------------------------------------------------- les canards

DRAKE = {                                                 # le colvert : tête verte, collier blanc, poitrine brune
    "rows": (
        "..........GG...",
        ".........gGeG..",
        ".........gGGGYy",
        "..k.LLLL..WWC..",
        ".kkBBbBBBBCCCC.",
        "..wFSSFFFFFCCC.",
        "...FFFFFFFFCc..",
        "....ffffffff...",
    ),
    "inks": {
        "G": Ink(RAMPS["shutter_green"][3], 255, UP),
        "g": Ink(RAMPS["shutter_green"][1], 255, FLANK),
        "e": Ink(RAMPS["eye"][0], 255, FLANK),
        "Y": Ink(RAMPS["buttercup"][3], 255, UP),          # le bec jaune
        "y": Ink(RAMPS["ochre"][2], 255, UP),              # l'onglet du bec
        "W": Ink(RAMPS["whitewash"][6], 255, FLANK),       # le collier
        "k": Ink(RAMPS["tar"][1], 255, UP),                # la queue noire et sa boucle
        "w": Ink(RAMPS["whitewash"][5], 255, FLANK),       # les rectrices blanches
        "L": Ink(RAMPS["chalk"][3], 255, UP),              # le dos gris, au soleil
        "B": Ink(RAMPS["felt"][4], 255, UP),               # les ailes pliées, gris-brun
        "b": Ink(RAMPS["felt"][2], 255, UP),               # les tertiaires sombres
        "S": Ink(RAMPS["boat_blue"][3], 255, FLANK),       # le miroir bleu
        "C": Ink(RAMPS["earth_red"][2], 255, FLANK),       # la poitrine châtaine
        "c": Ink(RAMPS["earth_red"][1], 255, FLANK),
        "F": Ink(RAMPS["chalk"][4], 255, FLANK),           # le flanc gris perle
        "f": Ink(RAMPS["chalk"][3], 255, FLANK),
    },
}
HEN = {                                                   # la cane : brune mouchetée, sourcil sombre, bec orange taché
    "rows": (
        "..........cc...",
        ".........HseH..",
        ".........HHHHOn",
        "....pMMp..HHM..",
        ".ttMmMMpMmMMMM.",
        "..tMSSmMMpMMMm.",
        "...mMMpMmMMMm..",
        "....mMMmMMmM...",
    ),
    "inks": {
        "c": Ink(RAMPS["work_brown"][3], 255, UP),         # la calotte
        "H": Ink(RAMPS["earth"][4], 255, FLANK),           # la face chamois
        "s": Ink(RAMPS["work_brown"][1], 255, FLANK),      # le trait de l'œil
        "e": Ink(RAMPS["eye"][0], 255, FLANK),
        "O": Ink(RAMPS["shell_orange"][2], 255, UP),       # le bec orange
        "n": Ink(RAMPS["work_brown"][1], 255, UP),         # sa tache sombre
        "t": Ink(RAMPS["sand"][2], 255, UP),               # la queue claire
        "M": Ink(RAMPS["work_brown"][4], 255, FLANK),      # le plumage brun
        "m": Ink(RAMPS["work_brown"][2], 255, FLANK),      # le cœur sombre des plumes
        "p": Ink(RAMPS["sand"][3], 255, FLANK),            # leur liseré pâle
        "S": Ink(RAMPS["boat_blue"][3], 255, FLANK),
    },
}
RIPPLES = (                                               # sous la ligne d'eau : r reflet sombre, l ride claire, L écume
    ("........................",                          # les deux bras du sillage partent de la queue vers l'ouest ;
     "..ll....................",                          # le bourrelet d'écume devant la poitrine
     ".....lll................",
     "....................lL..",
     ".....lll..lLlllllllL.l..",
     "..lll......rrrrrrrr..ll.",
     "ll..........ssssss......"),
    ("........................",                          # image 1 : le sillage recule d'un point, la ride de l'avant
     ".ll.....................",                          # avance d'un point
     "....lll.................",
     ".....................lL.",
     "....lll...lLlllllllL..l.",
     ".lll.......rrrrrrrr...ll",
     "l...........ssssss......"),
)
RIPPLE_INKS = {
    "r": Ink(RAMPS["sea"][1], 95),
    "s": Ink(RAMPS["sea"][1], 55),
    "l": Ink(RAMPS["fall"][4], 165),
    "L": Ink(COLOURS["foam"], 215),
}
DUCK_LEFT, DUCK_TOP, RIPPLE_LEFT, RIPPLE_TOP = 9, 12, 2, 16


def duck(kind, dipped):
    """Un canard qui nage vers l'est, de trois quarts : le corps posé sur l'eau, la tête dressée ; sous la ligne d'eau,
    son reflet sombre et la ride claire. Image 1 (`dipped`) : le corps un point plus bas, la ride de l'avant décalée."""
    def draw(canvas):
        stamp(canvas, RIPPLE_LEFT, RIPPLE_TOP, RIPPLES[dipped], RIPPLE_INKS)
        bird = stamp(canvas, DUCK_LEFT, DUCK_TOP + dipped, kind["rows"], kind["inks"], lowest=DUCK_WATER - 1)
        rise(canvas, bird, DUCK_WATER)
        keep_water(canvas, bird, DUCK_WATER)
    return draw


def keep_water(canvas, mask, surface):
    """Le cerne de `mask`, sauf sous la surface : là, la bête continue dans l'eau, on garde la ride et le reflet."""
    water = canvas.rgba.copy()
    ring = outline(canvas, mask)
    under = ring & (canvas.ys >= surface)
    canvas.rgba[under] = water[under]


# ---------------------------------------------------------------- le gardon qui saute

def fish_body(canvas, tail, bend, head):
    """Le gardon le long d'une courbe, de la queue à la tête : le masque, la place de chaque point le long du corps (0 à
    la tête, 1 à la queue), son côté (négatif : le dos, à gauche du sens de la nage) et les points de la courbe."""
    points = bezier(tail, bend, head, 40)[::-1]                       # de la tête à la queue
    along_body = np.linspace(0, 1, len(points))
    radius = np.where(along_body < 0.35, 0.7 + along_body / 0.35 * 0.85, 1.55 - (along_body - 0.35) / 0.65 * 1.05)
    forward = -np.gradient(points, axis=0)                            # vers la tête
    forward /= np.hypot(forward[:, 0], forward[:, 1])[:, None]
    mask = np.zeros(canvas.xs.shape, bool)
    best = np.full(canvas.xs.shape, np.inf)
    along, side = np.zeros(canvas.xs.shape), np.zeros(canvas.xs.shape)
    for index, (x, y) in enumerate(points):
        dx, dy = canvas.xs + 0.5 - x, canvas.ys + 0.5 - y
        distance = np.hypot(dx, dy)
        closer = (distance <= radius[index]) & (distance < best)
        best[closer], along[closer] = distance[closer], along_body[index]
        side[closer] = ((forward[index][0] * dy - forward[index][1] * dx) / radius[index])[closer]
        mask |= closer
    return mask, along, side, points, forward


def pixel(canvas, x, y):
    """Le point qui contient (x, y) ; vide hors de la toile."""
    return (canvas.xs == np.floor(x)) & (canvas.ys == np.floor(y))


def roach(canvas, tail, bend, head, surface):
    """Le gardon : le dos bleu-vert, les flancs d'argent, le ventre blanc, l'œil rouge, les nageoires rouges, la queue
    fourchue. Seuls les points au-dessus de `surface` sont peints (le reste est dans l'eau). Rend le masque peint."""
    body, along, side, points, forward = fish_body(canvas, tail, bend, head)
    back = np.where(along > 0.55, 2, 3)
    colours = np.where((side < -0.35)[..., None], RAMPS["mussel"][back],
                       np.where((side < 0.3)[..., None], RAMPS["chalk_cool"][5], RAMPS["whitewash"][6]))
    seen = canvas.ys < surface
    canvas.paint(body & seen, colours.astype(np.uint8), normal=UP)
    end, last = points[-1], forward[-1]
    across = np.array([-last[1], last[0]])
    tail_fin = np.zeros(canvas.xs.shape, bool)
    for spread in (-1, 1):                                            # la queue fourchue, gris rougeâtre
        tail_fin |= pixel(canvas, *(end - last * 1.4 + across * spread * 1.1))
    tail_fin &= ~body & seen
    canvas.paint(tail_fin, RAMPS["brick"][3], normal=UP)
    fins = np.zeros(canvas.xs.shape, bool)
    for at, spread, colour in ((0.42, -1, RAMPS["brick"][2]), (0.62, 1, RAMPS["shell_orange"][1])):
        index = int(at * (len(points) - 1))
        outward = np.array([forward[index][1], -forward[index][0]]) * -spread   # le dos à gauche du sens de la nage
        fin = pixel(canvas, *(points[index] + outward * 2.1)) & ~body & seen
        canvas.paint(fin, colour, normal=UP)
        fins |= fin
    canvas.paint(pixel(canvas, *points[4]) & seen, RAMPS["geranium"][3])                    # l'œil rouge du gardon
    fish = (body | tail_fin | fins) & seen
    rise(canvas, fish, FISH_WATER)
    keep_water(canvas, fish, surface)
    return fish


def water_ring(canvas, centre_x, radius_x, radius_y, alpha):
    """Un anneau de ride sur l'eau autour de (centre_x, FISH_WATER), vu de trois quarts : la moitié de devant plus claire."""
    outer = ellipse(canvas, centre_x, FISH_WATER, radius_x + 0.5, radius_y + 0.5)[0]
    inner = ellipse(canvas, centre_x, FISH_WATER, radius_x - 0.5, max(radius_y - 0.5, 0.3))[0]
    ring = outer & ~inner
    front = canvas.ys + 0.5 >= FISH_WATER
    veil(canvas, ring & front, RAMPS["fall"][4], alpha)
    veil(canvas, ring & ~front, RAMPS["fall"][4], int(alpha * 0.6))


def drops(canvas, spots):
    """Des gouttes claires, cernées légèrement : (x, y, taille) ; une goutte de taille 2 est allongée (elle file)."""
    beads = np.zeros(canvas.xs.shape, bool)
    for x, y, size in spots:
        beads |= (canvas.xs == x) & (canvas.ys >= y) & (canvas.ys < y + size)
    canvas.paint(beads, COLOURS["foam"], normal=UP)
    rise(canvas, beads, FISH_WATER)
    halo(canvas, beads, RAMPS["sea"][12], 150)


def jets(canvas, spouts):
    """La gerbe : des filets d'eau qui montent de la surface, (x, hauteur), plus clairs en haut, voilés."""
    for x, tall in spouts:
        for lift in range(tall):
            spot = (canvas.xs == x) & (canvas.ys == FISH_WATER - 1 - lift)
            veil(canvas, spot, COLOURS["foam"] if lift >= tall - 2 else RAMPS["fall"][4], 150 + 60 * (lift >= tall - 2))


def fish_jump(frame):
    """Le gardon qui saute, image `frame` : 0 la tête perce, 1 en l'air, 2 il replonge, 3 la couronne et l'anneau."""
    def draw(canvas):
        if frame == 0:
            water_ring(canvas, 15.5, 4, 1.5, 170)
            jets(canvas, ((13, 3), (18, 2), (12, 1)))
            roach(canvas, (12.0, 66.0), (13.5, 59.0), (17.5, 50.0), FISH_WATER)
            drops(canvas, ((12, 49, 1), (19, 48, 1), (11, 52, 2), (20, 51, 1)))
        elif frame == 1:
            water_ring(canvas, 15.5, 7, 2.5, 120)
            roach(canvas, (10.5, 40.0), (16.0, 33.0), (21.5, 39.5), FISH_WATER)
            drops(canvas, ((10, 44, 2), (12, 48, 1), (9, 50, 1), (14, 52, 1)))
        elif frame == 2:
            water_ring(canvas, 15.5, 9, 3.0, 70)
            water_ring(canvas, 19.0, 3, 1.2, 170)
            jets(canvas, ((17, 4), (21, 3), (16, 2), (22, 1)))
            roach(canvas, (14.5, 45.5), (16.5, 47.5), (21.0, 61.0), FISH_WATER)
            drops(canvas, ((15, 49, 1), (23, 50, 1), (22, 47, 1)))
        else:
            water_ring(canvas, 17.5, 10, 3.5, 90)
            water_ring(canvas, 19.0, 5, 1.8, 170)
            jets(canvas, ((15, 3), (16, 4), (22, 4), (23, 3), (19, 2)))
            drops(canvas, ((14, 49, 1), (17, 47, 1), (21, 47, 1), (24, 49, 1), (19, 50, 2)))
    return draw


PIECES = [
    Piece("marsh_dragonfly_blue_0", 1, 1, 0.5, 0.5, False, dragonfly(ANAX, False)),
    Piece("marsh_dragonfly_blue_1", 1, 1, 0.5, 0.5, False, dragonfly(ANAX, True)),
    Piece("marsh_dragonfly_red_0", 1, 1, 0.5, 0.5, False, dragonfly(DARTER, False)),
    Piece("marsh_dragonfly_red_1", 1, 1, 0.5, 0.5, False, dragonfly(DARTER, True)),
    Piece("marsh_butterfly_white_0", 1, 1, 0.5, 0.5, False, butterfly(WHITE, False)),
    Piece("marsh_butterfly_white_1", 1, 1, 0.5, 0.5, False, butterfly(WHITE, True)),
    Piece("marsh_butterfly_yellow_0", 1, 1, 0.5, 0.5, False, butterfly(YELLOW, False)),
    Piece("marsh_butterfly_yellow_1", 1, 1, 0.5, 0.5, False, butterfly(YELLOW, True)),
    Piece("marsh_butterfly_peacock_0", 1, 1, 0.5, 0.5, False, butterfly(PEACOCK, False)),
    Piece("marsh_butterfly_peacock_1", 1, 1, 0.5, 0.5, False, butterfly(PEACOCK, True)),
    Piece("marsh_duck_drake_0", 1, 1, 0.5, DUCK_WATER / CELL, False, duck(DRAKE, 0)),
    Piece("marsh_duck_drake_1", 1, 1, 0.5, DUCK_WATER / CELL, False, duck(DRAKE, 1)),
    Piece("marsh_duck_hen_0", 1, 1, 0.5, DUCK_WATER / CELL, False, duck(HEN, 0)),
    Piece("marsh_duck_hen_1", 1, 1, 0.5, DUCK_WATER / CELL, False, duck(HEN, 1)),
    Piece("marsh_fish_jump_0", 1, 2, 0.5, FISH_WATER / CELL, False, fish_jump(0)),
    Piece("marsh_fish_jump_1", 1, 2, 0.5, FISH_WATER / CELL, False, fish_jump(1)),
    Piece("marsh_fish_jump_2", 1, 2, 0.5, FISH_WATER / CELL, False, fish_jump(2)),
    Piece("marsh_fish_jump_3", 1, 2, 0.5, FISH_WATER / CELL, False, fish_jump(3)),
]
