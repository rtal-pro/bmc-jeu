"""Ce qui bouge sur les bâtiments du marais (lot 8, D33) : les images des mouvements que déclarent les pièces fixes de
pieces/marsh_houses.py (MOVES) — le drapeau de la mairie, les stores rayés, les enseignes en potence, le moulinet du
Minot, les fleurs de la maison d'habitant, le volet de Quinquin, les étincelles de l'atelier, les pigeons du refuge,
la cloche de l'école. L'image k d'un mouvement s'appelle marsh_house_<maison>_<nom><k> ; elle couvre la boîte du
mouvement, son ancre est le coin haut gauche de la boîte.

Une image est ce qui change entre la maison peinte avec la partie à cette pose et la pièce fixe (la maison sans la
partie) : posée sur la pièce fixe, elle redonne la maison entière au point près, couleur et relief. La maison n'est
pas repeinte d'une image à l'autre : son corps (murs, toit, baies, kit/marsh_house.draw_marsh_body) est gardé, seul
son métier se repeint par-dessus une copie. Ce que le kit ne peint pas — le volet qui bat, les étincelles, les
pigeons — se peint ici, par-dessus la pièce fixe.
"""
import copy

import numpy as np
from kit.canvas import Canvas, darken, outline, shift
from kit.charter import CELL, RAMPS
from kit.house_parts import FACADE_NORMAL, UP, shutter_panel
from kit.marsh_house import draw_marsh_body, dress_marsh_house, gable_outline, image_cells
from pieces import Piece
from pieces.marsh_fauna import Ink, stamp
from pieces.marsh_houses import MOVES, spec_of

_BODIES = {}                     # les derniers corps peints, par (maison, baies) : les images d'une maison se suivent
_FIXED = {}                      # la dernière pièce fixe peinte


def clone(canvas):
    """Une copie de la toile qu'on peut repeindre ; les grilles de points et la trame, jamais écrites, sont partagées."""
    twin = copy.copy(canvas)
    for name in ("rgba", "normal", "height", "relief", "occupied"):
        setattr(twin, name, getattr(canvas, name).copy())
    return twin


def body(house_id, spec):
    """Le corps de la maison (murs, toit, baies), sa géométrie et le tirage où il le laisse, peint une fois par jeu de
    baies (les fleurs de la maison d'habitant changent ses baies d'une image à l'autre)."""
    key = (house_id, repr(spec.ground), repr(spec.upper))
    if key not in _BODIES:
        if len(_BODIES) > 4:
            _BODIES.clear()
        canvas = Canvas(*image_cells(spec))
        rng = np.random.default_rng(spec.seed)
        geo = draw_marsh_body(canvas, spec, rng)
        _BODIES[key] = (canvas, geo, rng)
    return _BODIES[key]


def dressed(house_id, pose):
    """La maison entière dans une pose (pieces/marsh_houses.spec_of), et sa géométrie."""
    spec = spec_of(house_id, pose)
    canvas, geo, rng = body(house_id, spec)
    canvas, rng = clone(canvas), copy.deepcopy(rng)
    dress_marsh_house(canvas, spec, geo, rng)
    return canvas, spec, geo


def fixed(house_id):
    """La pièce fixe : la maison sans rien de ce qui bouge."""
    if house_id not in _FIXED:
        _FIXED.clear()
        _FIXED[house_id] = dressed(house_id, {})
    return _FIXED[house_id]


def posed_house(house_id, name, pose):
    """La maison avec la partie `name` dans la pose `pose`. Ce que le kit peint se repeint dans la maison ; le reste
    (PAINTERS) se peint par-dessus la pièce fixe."""
    if name in PAINTERS:
        canvas, spec, geo = fixed(house_id)
        canvas = clone(canvas)
        PAINTERS[name](canvas, spec, geo, pose)
        return canvas
    return dressed(house_id, {name: pose})[0]


def changes(canvas, base):
    """Les points où `canvas` diffère de `base` : couleur, normale, hauteur ou relief."""
    return ((canvas.rgba != base.rgba).any(-1) | (canvas.normal != base.normal).any(-1) | (canvas.height != base.height)
            | (canvas.relief != base.relief))


def move_image(house_id, name, box, pose):
    """Le peintre d'une image : ce qui change sur la pièce fixe, recopié dans la boîte."""
    x0, y0, x1, y1 = box

    def draw(canvas):
        posed = posed_house(house_id, name, pose)
        changed = changes(posed, fixed(house_id)[0])
        inside = np.zeros_like(changed)
        inside[y0:y1 + 1, x0:x1 + 1] = True
        assert not (changed & ~inside).any(), f"marsh_house_{house_id}_{name} : ce qui bouge dépasse sa boîte {box}"
        keep = changed[y0:y1 + 1, x0:x1 + 1]
        for layer in ("rgba", "normal", "height", "relief"):
            getattr(canvas, layer)[keep] = getattr(posed, layer)[y0:y1 + 1, x0:x1 + 1][keep]
    return draw


# ---------------------------------------------------------------- le volet qui bat (Quinquin)

def loose_shutter(canvas, spec, geo, pose):
    """Le volet qui bat : celui que la fenêtre marquée {"loose": côté} ne peint pas (kit/marsh_house.openings), peint à
    plat par house_parts.shutter_panel puis tourné sur ses gonds de `angle` degrés vers la rue. De trois quarts, un
    point qui avance vers le sud descend d'autant sur l'image : le bord libre descend et se rapproche des gonds. Le
    volet de droite, tourné vers l'ouest, prend le jour du nord-ouest : il s'éclaire à mesure qu'il s'ouvre."""
    item = next(item for item in spec.upper if len(item) > 2 and "loose" in item[2])
    side, middle = item[2]["loose"], int(item[1] * CELL)
    x0, x1, top, bottom = middle - 9, middle + 8, geo.eave + 8, geo.floor - 5          # la fenêtre (openings)
    left, low = x0 - 10 if side == "left" else x1 + 2, bottom - 4
    no_glass = np.zeros(canvas.xs.shape, bool)
    if not pose["angle"]:
        shutter_panel(canvas, left, top, low, RAMPS[spec.shutters], side, no_glass)
        return
    flat = Canvas(canvas.width_px / CELL, canvas.height_px / CELL)
    shutter_panel(flat, left, top, low, RAMPS[spec.shutters], side, no_glass)
    turn = np.radians(pose["angle"])
    hinge, outward = (left, 1) if side == "right" else (left + 9, -1)
    reach = (canvas.xs + 0.5 - hinge) * outward / np.cos(turn)                          # la distance aux gonds, à plat
    column = np.floor(hinge + outward * reach).astype(int)
    row = np.floor(canvas.ys + 0.5 - reach * np.sin(turn)).astype(int)
    panel = (reach >= 0) & (reach < 9) & (row >= top) & (row <= low)
    rows, columns = np.clip(row, 0, canvas.height_px - 1), np.clip(column, 0, canvas.width_px - 1)
    light = 1 + 0.32 * np.sin(turn) * outward
    colours = np.clip(flat.rgba[rows, columns, :3] * np.array([light, light * 0.97, light * 0.9]), 0, 255).astype(np.uint8)
    darken(canvas, shift(panel, 1, 1) & ~panel, (0.8, 0.8, 0.9))                        # son ombre sur le mur
    canvas.paint(panel, colours, normal=np.array([-np.sin(turn) * outward, np.cos(turn), 0.0]), height=geo.foot - rows)
    outline(canvas, panel)


# ---------------------------------------------------------------- les étincelles (l'atelier)

def sparks(canvas, spec, geo, pose):
    """Les étincelles de la forge, qui fusent entre les deux vantaux de la porte charretière quand le forgeron frappe :
    chaque coup (`burst`) les tire au sort, toujours les mêmes ; à chaque image (`age`) elles s'écartent, retombent et
    refroidissent, du blanc-jaune au rouge sombre, pendant que la fente rougeoie puis s'éteint."""
    if not pose:
        return
    lamp, age = RAMPS["lamp"], pose["age"]
    door = geo.door
    gap = (canvas.xs >= door - 1) & (canvas.xs <= door) & (canvas.ys >= geo.foot - 24) & (canvas.ys <= geo.foot - 4)
    glow = np.clip(1 - np.abs(canvas.ys + 0.5 - (geo.foot - 14)) / 10, 0, 1) * (1 - age / 3.5)
    canvas.paint(gap & (glow > 0.15), lamp[np.clip((glow * 4).astype(int), 0, 3)], normal=FACADE_NORMAL)
    rng = np.random.default_rng(31 * pose["burst"] + 7)
    for _ in range(20):
        speed_x, speed_y = rng.choice((-1, 1)) * rng.uniform(1.2, 4.5), rng.uniform(-3.0, 0.6)
        start_y = geo.foot - 14 + rng.uniform(-5, 5)
        heat = rng.uniform(0, 1)
        for trail, tone in ((-0.7, 2), (-0.35, 1), (0.0, 0)):                              # la traînée puis la tête
            time = age + 1 + trail
            x = int(np.floor(door + speed_x * time))
            y = int(np.floor(start_y + speed_y * time + 0.45 * time * time))
            if 0 <= y < geo.foot + 4 and 0 <= x < canvas.width_px:
                shade = int(np.clip(4 - age - tone - (heat < 0.35), 0, 4))
                spot = (canvas.xs == x) & (canvas.ys == y)
                canvas.paint(spot, lamp[shade], normal=FACADE_NORMAL, height=max(geo.foot - y, 1))


# ---------------------------------------------------------------- les pigeons (le refuge des bestioles)

PIGEON_INKS = {
    "H": Ink(RAMPS["slate"][5], 255, UP),                 # la tête gris-bleu
    "E": Ink(RAMPS["eye"][0], 255, FACADE_NORMAL),         # l'œil
    "k": Ink(RAMPS["slate"][1], 255, UP),                 # le bec
    "N": Ink(RAMPS["verdigris"][3], 255, FACADE_NORMAL),   # le cou, vert et pourpre
    "n": Ink(RAMPS["thrift"][1], 255, FACADE_NORMAL),
    "L": Ink(RAMPS["slate"][5], 255, UP),                 # le dos, au jour
    "B": Ink(RAMPS["slate"][4], 255, FACADE_NORMAL),       # le corps, le jabot
    "W": Ink(RAMPS["slate"][1], 255, FACADE_NORMAL),       # les deux barres noires de l'aile
    "b": Ink(RAMPS["slate"][3], 255, FACADE_NORMAL),       # le ventre, dans l'ombre
    "T": Ink(RAMPS["slate"][2], 255, FACADE_NORMAL),       # la queue
    "F": Ink(RAMPS["thrift"][2], 255, FACADE_NORMAL),      # les pattes roses
}
PIGEON = {                                                 # tourné vers l'est ; les pattes sur la dernière ligne
    "rest": ("........HHH.",
             ".......HHEHk",
             "........NnN.",
             "....LLLLnNBB",
             ".TTLWWLLLBBB",
             "TTTBBWBBBBBb",
             "....bbbbbbb.",
             "......F..F.."),
    "look": (".......HHH..",                               # la tête tournée vers la queue
             "......kHEHH.",
             ".......NnNN.",
             "....LLLLnNBB",
             ".TTLWWLLLBBB",
             "TTTBBWBBBBBb",
             "....bbbbbbb.",
             "......F..F.."),
    "peck": ("............",                               # le bec sur la pierre, la queue levée
             "............",
             "TT..........",
             ".TTLLLLL....",
             "..LWWLLLLN..",
             "...BWBBBBNn.",
             "....bbbbbHHH",
             "......F.FHEk"),
}


def pigeons(canvas, spec, geo, pose):
    """Deux pigeons posés sur le chaperon du fronton chantourné, de part et d'autre de l'épi : celui de l'ouest regarde
    l'ouest, l'autre l'est ; au repos, la tête tournée (`look`) ou picorant la pierre (`peck`)."""
    top, _ = gable_outline(spec, canvas, (geo.foot, geo.x0, geo.x1, geo.eave))
    middle = int(geo.mid)
    for bird, (east, perch_x) in (("west", (False, middle - 17)), ("east", (True, middle + 6))):
        rows = PIGEON[pose[bird]] if east else tuple(row[::-1] for row in PIGEON[pose[bird]])
        coping = int(np.ceil(top[0, perch_x + 6]))                                          # le chaperon sous ses pattes
        mask = stamp(canvas, perch_x, coping - len(rows), rows, PIGEON_INKS)
        canvas.height[mask] = np.clip(geo.foot - canvas.ys[mask], 0, 255)
        outline(canvas, mask)


PAINTERS = {"shutter": loose_shutter, "sparks": sparks, "pigeons": pigeons}


def move_pieces():
    pieces = []
    for house_id, moving in MOVES.items():
        for name, _, box, poses in moving:
            cells_w, cells_h = (box[2] - box[0] + 1) / CELL, (box[3] - box[1] + 1) / CELL
            pieces.extend(Piece(f"marsh_house_{house_id}_{name}{index}", cells_w, cells_h, 0, 0, False, move_image(house_id, name, box, pose))
                          for index, pose in enumerate(poses))
    return pieces


PIECES = move_pieces()
