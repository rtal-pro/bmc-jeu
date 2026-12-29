"""L'enceinte habillée de ses pièces (lot 5, D25, D27, D28) : le front sud et sa porte témoin, puis le reste des murs
(tâche 34) et les trois autres portes (tâche 35).

Le mur est un relief de 3 cases. Une case de mur dont la voisine du sud n'est pas du mur montre sa face : une colonne
de courtine (art/pieces/marsh_ramparts.py), au pied mouillé si le sud est le fossé, au pied sec si c'est la ville
(marsh_walls.py, la face d'un mur du nord vue de la ville). La colonne d'une case porte aussi le dessus de la case au
nord : celle-ci reste du rempart nu. Toute autre case de mur porte son seul dessus, relevé de 3 cases (les murs de
l'ouest et de l'est, dont la face n'a pas de largeur à l'écran, et les angles rentrants des redans) ; son nom dit
quels bords donnent sur le fossé (moat) et la ville (town). Chaque joint vertical d'une file de colonnes porte l'une de
deux matières, tirée ici ; une colonne prend la matière de ses deux joints (son motif : marsh_curtain_<ouest><est>,
levels/marsh/tileset.js, qui tire lui-même son détail). Au coude d'un redan, la colonne dont le mur continue au nord
prend un coude, son dessus continue le chemin de ronde (elbow_motif).

La porte et les tours de porte sont des décors posés sur la case de leur pied, à la fraction de case près (leur
`pos`) ; une tour d'angle ou de redan, sur la case au nord de son pied, que la tour cache : la case du pied garde son
dessus de mur. Le mur passe aussi sous une tour, qui le cache (aucun trou où une tour ronde rencontre un mur carré).
Les portes du nord, de l'ouest et de l'est (D28) : une porte de l'ouest ou de l'est n'est que ses deux tours (son
arche n'a pas de largeur à l'écran), celle du nord se voit de la ville par une arche vide ; une tour de porte dont le
pied tombe sur le mur est portée par la case au nord, comme une tour d'angle, et le pied d'une tour dans la ville est
pavé. Le pont de pierre remplace le pont de bois devant les portes du sud et du nord. Le passage garde le pavé de la ville
(D23 : un seul pavé), assombri par l'ombre de la voûte, un tapis. Ce que l'image d'un rempart couvre au nord de son
pied est bloqué : on ne marche pas où l'on ne se voit pas, sauf dans la rue d'une porte (GATE_REACH), où le héros passe caché, dans la fenêtre de D26.
"""
import math
import pathlib
from dataclasses import dataclass

import numpy as np
from PIL import Image

from terrain import BOARDWALK, DEEP, GATE_TOWER_RADIUS, RAMPART, SIZE, STREET, WALKABLE, WATER, erode, islands

import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from kit.charter import CELL as CELL_POINTS           # noqa: E402  les points d'une case dans les pièces

ART = pathlib.Path(__file__).resolve().parent.parent
PIECES_OUT = ART / "out"                              # les images des pièces (art/build.py)

JOINT_SEED = 2512                         # les joints du front sud ; ceux des autres files : JOINT_SEED + leur rang
RAMPART_CORE = "marsh_rampart"            # bloqué, sans dessin : l'image d'un rempart voisin couvre la case
GATE, VAULT, STONE_BRIDGE = "marsh_gate_south", "marsh_gate_south_vault", "marsh_stone_bridge"
GATE_NORTH = "marsh_gate_north"           # la porte du nord vue de la ville (art/pieces/marsh_walls.py)
CORNER_TOWER = "marsh_tower_corner"      # la tour d'un coin, à l'angle du milieu de ses trois angles saillants (D29)
GATE_TOWER_WEST, GATE_TOWER_EAST = "marsh_tower_gate_w", "marsh_tower_gate_e"     # d'une porte d'un mur nord ou sud
GATE_TOWER_NORTH, GATE_TOWER_SOUTH = "marsh_tower_gate_n", "marsh_tower_gate_s"   # d'une porte d'un mur ouest ou est
DRY = "_dry"                              # le motif d'une tour au pied hors de l'eau : sans la vase (relecture du lot 5)
WALL_HEIGHT = 3                           # le relief du mur, en cases : le `haut` des dessus (levels/marsh/tileset.js)
# Les dessins de chaque motif, pour mesurer ce que son image couvre (l'index des pièces donne taille et ancre).
DRAWINGS = {CORNER_TOWER: "marsh_tower_corner", GATE_TOWER_WEST: "marsh_tower_gate",
            GATE_TOWER_EAST: "marsh_tower_gate", GATE_TOWER_NORTH: "marsh_tower_gate", GATE_TOWER_SOUTH: "marsh_tower_gate",
            GATE_TOWER_WEST + DRY: "marsh_tower_gate_dry", GATE_TOWER_EAST + DRY: "marsh_tower_gate_dry",
            GATE: "marsh_gate_south", GATE_NORTH: "marsh_gate_north"}
CURTAIN_DRAWING = "marsh_curtain_00_0"    # toutes les colonnes ont la même taille et la même ancre
INNER_CURTAIN_DRAWING = "marsh_curtain_inner_00_0"
# Les dessus peints (art/pieces/marsh_walls.py, TOPS) : le motif d'un dessus, son dessin et s'il est retourné. Un dessus
# dont les bords ne sont pas dans la liste reste du rempart nu.
TOPS = {"moat_w": ("moat", False), "moat_e": ("moat", True), "town_w": ("town", False), "town_e": ("town", True),
        "town_n": ("town_n", False), "town_nw": ("town_nw", False), "town_ne": ("town_nw", True),
        "moat_corner_sw": ("moat_corner", False), "moat_corner_se": ("moat_corner", True),
        # D29, les coins du nord des angles saillants sans tour : retournés sur le côté qui l'est le long du mur.
        "moat_nw": ("moat_nw", False), "moat_ne": ("moat_nw", True), "moat_n_w": ("moat_n", True),
        "moat_n_e": ("moat_n", False), "town_corner_se": ("town_corner", True), "town_corner_sw": ("town_corner", False)}
# Le héros debout dans sa case, en cases : de x + 0,2 à x + 0,8, de son pied (y + 0,9) à 1,55 case au-dessus (il est
# peint 53 points de haut, art/kit/figure). Le générateur bloque une case dès que l'image d'un rempart, dessinée après
# lui, en couvre le quart (HIDDEN_SHARE) ; test_generate.test_nothing_walkable_hides_behind_ramparts vérifie qu'aucun
# héros n'y est couvert à plus de moitié.
HERO_LEFT, HERO_RIGHT, HERO_FOOT, HERO_TALL = 0.2, 0.8, 0.9, 1.55
HIDDEN_SHARE = 0.25
# La rue d'une porte : son passage prolongé de 8 cases de part et d'autre, où le héros passe caché par la porte et ses
# tours, dans la fenêtre de D26 (la porte du sud, haute de 8,25 cases, cache 8 rangs de la rue au nord de son mur).
GATE_REACH = 8


@dataclass
class Front:
    row: int                              # le rang sud du mur sud
    decor: dict                           # (x, y) -> motif posé sur la case
    hidden: np.ndarray                    # les cases que couvre l'image d'un rempart, à bloquer
    passages: list                        # le passage de chaque porte (gate_passages)
    streets: np.ndarray                   # les rues des portes, où le héros passe caché (GATE_REACH)
    vaults: list                          # l'ombre des voûtes, un tapis sur le passage
    clear: np.ndarray                     # l'enceinte, ce que ses images couvrent, et une case autour : la flore n'y
                                          # pousse pas
    footing: np.ndarray                   # l'emprise des murs et des tours, et ce que leurs images couvrent : rien n'y
                                          # flotte (la case du pied d'une tour coupait un herbier en deux)
    roofed: np.ndarray                    # sous une tour de porte, hors de son pied : on y passe caché (D36)


def south_wall(wall_rects):
    """Le rang sud du mur le plus au sud, et ses colonnes d'angle à angle."""
    west, _, east, row = max(wall_rects, key=lambda rect: rect[3])
    return row, range(west, east + 1)


def foot_cell(foot_x, foot_y):
    """La case d'un pied et sa place dans la case : x dans [0, 1), y dans (0, 1] (un pied sur le bord sud d'une case
    reste à elle)."""
    cell_x, cell_y = math.floor(foot_x + 1e-6), math.ceil(foot_y - 1e-6) - 1
    return cell_x, cell_y


def curtain_motifs(columns, rng, prefix="marsh_curtain_", elbows=None):
    """Les motifs des colonnes, d'ouest en est : une matière tirée par joint, celle du joint est d'une colonne étant
    celle du joint ouest de la suivante. Une colonne de coude (`elbows` : son motif par x) a ses deux joints de la
    matière 0 (marsh_walls.inner_elbow), et sa voisine s'y raccorde ; les tirages des autres joints ne changent pas."""
    elbows = elbows or {}
    joints = rng.integers(0, 2, len(columns) + 1)
    for index, column in enumerate(columns):
        if column in elbows:
            joints[index] = joints[index + 1] = 0
    return [elbows.get(column, f"{prefix}{joints[index]}{joints[index + 1]}") for index, column in enumerate(columns)]


def elbow_motif(wall, enclosure, cell_x, face_y, inner=True):
    """La colonne d'un coude, où le mur continue au nord de son dessus. Vue de la ville (`inner`), au coude d'un redan
    (le mur de l'ouest ou de l'est tombe sur cette face) : « corner » si ses côtés sont du mur, la couvertine au seul
    coin qui touche le fossé ; « lip » si un côté donne sur la ville, la lèvre d'herbe de ce côté. Vue du fossé, à un
    angle saillant sans tour (D29) : « end » au bout du front, le fossé sur un côté ; « turn » sa voisine, toute en
    mur, la ville au coin nord de l'autre côté. None pour une colonne ordinaire."""
    def side(x, y):
        return "wall" if wall[y, x] else ("town" if enclosure[y, x] else "moat")
    if side(cell_x, face_y - 2) != "wall":
        return None
    own, other = ("town", "moat") if inner else ("moat", "town")       # ce que regarde la face, et l'autre côté du mur
    sides = (side(cell_x - 1, face_y - 1), side(cell_x + 1, face_y - 1), side(cell_x - 1, face_y), side(cell_x + 1, face_y))
    if sides == ("wall",) * 4:
        corners = [letters for letters, step_x in (("nw", -1), ("ne", 1)) if side(cell_x + step_x, face_y - 2) == other]
        name = (f"corner_{corners[0]}" if inner else {"ne": "turn_w", "nw": "turn_e"}[corners[0]]) if len(corners) == 1 else None
    else:
        name = {("wall", own, "wall", own): "e", (own, "wall", own, "wall"): "w"}.get(sides)
        name = name and ("lip_" if inner else "end_") + name
    return f"marsh_curtain_{'inner_' if inner else ''}{name}" if name else None


def runs(cells):
    """Les files de cases voisines d'un même rang, d'ouest en est."""
    found, run = [], []
    for x in sorted(cells):
        if run and x != run[-1] + 1:
            found.append(run)
            run = []
        run.append(x)
    return found + ([run] if run else [])


def wall_plan(zone, wall_rects):
    """L'enceinte (les rectangles en redans) et son mur : la bande de 2 cases, hors des passages des portes."""
    grid_y, grid_x = np.mgrid[0:SIZE, 0:SIZE]
    enclosure = np.zeros((SIZE, SIZE), dtype=bool)
    for x0, y0, x1, y1 in wall_rects:
        enclosure |= (grid_x >= x0) & (grid_x <= x1) & (grid_y >= y0) & (grid_y <= y1)
    return enclosure, enclosure & ~erode(erode(enclosure)) & (zone != STREET)


def gate_passages(enclosure, wall, zone):
    """Le passage de chaque porte, (x0, y0, x1, y1) cases comprises, et s'il se traverse du nord au sud : le mur
    continue à son ouest ou à son est (terrain.build_enclosure)."""
    band = enclosure & ~erode(erode(enclosure))
    found = []
    for cells in islands(band & (zone == STREET)):
        (y0, x0), (y1, x1) = np.array(cells).min(axis=0), np.array(cells).max(axis=0)
        middle = (y0 + y1) // 2
        found.append((int(x0), int(y0), int(x1), int(y1), bool(wall[middle, x0 - 1] or wall[middle, x1 + 1])))
    return found


def gate_streets(passages):
    streets = np.zeros((SIZE, SIZE), dtype=bool)
    for x0, y0, x1, y1, north_south in passages:
        if north_south:
            streets[max(y0 - GATE_REACH, 0):y1 + GATE_REACH + 1, x0:x1 + 1] = True
        else:
            streets[y0:y1 + 1, max(x0 - GATE_REACH, 0):x1 + GATE_REACH + 1] = True
    return streets


def gate_tower_motif(tower_x, tower_y, gates):
    """Le motif d'une tour de porte, selon son côté du passage de la porte la plus proche."""
    gate_x, gate_y = min(gates, key=lambda gate: (gate[0] - tower_x) ** 2 + (gate[1] - tower_y) ** 2)
    if abs(tower_y - gate_y) < 0.5:                       # une porte d'un mur du nord ou du sud
        return GATE_TOWER_WEST if tower_x < gate_x else GATE_TOWER_EAST
    return GATE_TOWER_NORTH if tower_y < gate_y else GATE_TOWER_SOUTH


def in_water(zone, foot_x, foot_y, radius):
    """Le pied d'une tour touche l'eau : une case d'eau sous son disque, au rang de son pied. Sinon (la porte du nord,
    sur le pavé), la tour prend son motif sans vase (DRY) ; une tour d'angle est toujours dans le fossé (DRAWINGS)."""
    _, row = foot_cell(foot_x, foot_y)
    return bool(np.isin(zone[row, math.floor(foot_x - radius):math.floor(foot_x + radius) + 1], (WATER, DEEP)).any())


def top_motif(wall, enclosure, cell_x, cell_y):
    """Le dessus de la case : ses bords ouverts (nord, ouest, est), tous sur le fossé ou tous sur la ville ; sans bord
    ouvert, le coin qui touche le fossé, ou à défaut la ville (un angle saillant, D29). None si ce dessus n'est pas
    peint."""
    def side(x, y):
        return "wall" if wall[y, x] else ("town" if enclosure[y, x] else "moat")
    opened = {letter: side(cell_x + step_x, cell_y + step_y)
              for letter, (step_x, step_y) in (("n", (0, -1)), ("w", (-1, 0)), ("e", (1, 0)))}
    opened = {letter: kind for letter, kind in opened.items() if kind != "wall"}
    if opened:
        kinds = set(opened.values())
        name = f"{kinds.pop()}_{''.join(opened)}" if len(kinds) == 1 else None
        if name == "moat_n":              # D29 : le bout nord du mur de l'ouest (la ville au sud-est) ou de l'est
            name += "_w" if side(cell_x + 1, cell_y + 2) == "town" else "_e"
    else:
        diagonals = (("sw", (-1, 1)), ("se", (1, 1)), ("nw", (-1, -1)), ("ne", (1, -1)))
        corners = [letters for letters, (step_x, step_y) in diagonals if side(cell_x + step_x, cell_y + step_y) == "moat"]
        towns = [letters for letters, (step_x, step_y) in diagonals if side(cell_x + step_x, cell_y + step_y) == "town"]
        name = (f"moat_corner_{corners[0]}" if len(corners) == 1 else
                f"town_corner_{towns[0]}" if not corners and len(towns) == 1 else None)   # D29 : un angle saillant
    return f"marsh_wall_top_{name}" if name in TOPS else None


def enclosure_front(zone, wall_rects, towers, gates, entries):
    """Ce qu'il faut poser sur l'enceinte : les motifs par case, les cases cachées, le passage de la porte du sud et
    son ombre. Le mur qui touche le fossé et le bas des tours dans le fossé deviennent l'eau du fossé (`zone` en est
    changé) : leur image les couvre, et l'eau passe dessous jusqu'au pied du mur, sans la falaise de craie du sol des
    remparts ni la frange de terre d'une berge."""
    row, columns = south_wall(wall_rects)
    enclosure, wall = wall_plan(zone, wall_rects)
    grid_y, grid_x = np.mgrid[0:SIZE, 0:SIZE]
    gate_x, gate_y = max(gates, key=lambda gate: gate[1])
    gate_columns = range(math.floor(gate_x - 1.5), math.floor(gate_x + 1.5) + 1)
    passages = gate_passages(enclosure, wall, zone)
    # Le mur sous une tour de porte dont l'image se dessinerait après elle (son pied n'est pas plus au nord que celui
    # de la tour) : la tour le cache, rien n'y est posé. Le rang au nord du passage d'une porte de l'ouest ou de l'est.
    covered = np.zeros((SIZE, SIZE), dtype=bool)
    for tower_x, tower_y, radius in towers:
        if radius == GATE_TOWER_RADIUS:
            covered |= (((grid_x - tower_x) ** 2 + (grid_y - tower_y) ** 2 <= radius ** 2)
                        & (grid_y + 1 >= tower_y + 0.5 + radius - 1e-6) & wall)
    dressed = wall
    touches_moat = np.zeros((SIZE, SIZE), dtype=bool)
    for step_y in (-1, 0, 1):
        for step_x in (-1, 0, 1):
            touches_moat |= ~np.roll(np.roll(enclosure, step_y, axis=0), step_x, axis=1)
    under = dressed & touches_moat
    for tower_x, tower_y, radius in towers:
        under |= ((grid_x - tower_x) ** 2 + (grid_y - tower_y) ** 2 <= radius ** 2) & ~enclosure & (zone == RAMPART)
    zone[under] = WATER
    # Le pied d'une tour dans la ville : du pavé, bloqué (la tour le couvre) ; le sol des remparts y montrait sa falaise
    # de craie, des éclats blancs au pied des tours vues de la ville (tâche 35).
    paved = np.zeros((SIZE, SIZE), dtype=bool)
    for tower_x, tower_y, radius in towers:
        paved |= ((grid_x - tower_x) ** 2 + (grid_y - tower_y) ** 2 <= radius ** 2) & erode(erode(enclosure)) & (zone == RAMPART)
    zone[paved] = STREET
    decor, images = {}, []              # images : (dessin, pied x, pied y, relevé, retourné)
    gate_feet = {}                      # l'image d'une tour de porte (son rang dans images) -> son pied rond (D36)
    for cell_y, cell_x in zip(*np.nonzero(covered)):
        decor[(int(cell_x), int(cell_y))] = RAMPART_CORE
    for x in gate_columns:                      # la porte du sud couvre ses quatre colonnes de mur
        for y in (row - 1, row):
            if wall[y, x]:
                decor[(x, y)] = RAMPART_CORE
    face = dressed & ~np.roll(wall, -1, axis=0) & ~covered
    face[row - 1:row + 1, gate_columns.start:gate_columns.stop] = False
    for face_y in sorted(set(np.nonzero(face)[0].tolist()), key=lambda y: (y != row, y)):   # le front sud d'abord
        rng = np.random.default_rng(JOINT_SEED if face_y == row else JOINT_SEED + face_y)
        for inner in (False, True):
            cells = [x for x in np.nonzero(face[face_y])[0].tolist() if enclosure[face_y + 1, x] == inner]
            prefix, drawing = ("marsh_curtain_inner_", INNER_CURTAIN_DRAWING) if inner else ("marsh_curtain_", CURTAIN_DRAWING)
            for run in runs(cells):
                elbows = {x: elbow_motif(wall, enclosure, x, face_y, inner) for x in run}
                for x, motif in zip(run, curtain_motifs(run, rng, prefix, {x: name for x, name in elbows.items() if name})):
                    decor[(x, face_y)] = motif
                    if wall[face_y - 1, x]:
                        decor[(x, face_y - 1)] = RAMPART_CORE              # le dessus de la colonne la couvre
                    images.append((drawing, x + 0.5, face_y + 1.0, 0, False))
    for cell_y, cell_x in zip(*np.nonzero(dressed)):
        if (cell_x, cell_y) in decor:
            continue
        motif = top_motif(wall, enclosure, cell_x, cell_y)
        decor[(cell_x, cell_y)] = motif or RAMPART_CORE
        if motif:
            drawing, flipped = TOPS[motif.removeprefix("marsh_wall_top_")]
            images.append((f"marsh_wall_top_{drawing}", cell_x + 0.5, cell_y + 1.0, WALL_HEIGHT, flipped))
    for tower_x, tower_y, radius in towers:
        foot_x, foot_y = tower_x + 0.5, tower_y + 0.5 + radius
        motif = CORNER_TOWER if radius != GATE_TOWER_RADIUS else gate_tower_motif(tower_x, tower_y, gates)
        motif += "" if in_water(zone, foot_x, foot_y, radius) else DRY
        cell_x, cell_y = foot_cell(foot_x, foot_y)
        # La case au nord du pied, cachée par la tour : celle du pied garde son dessus de mur, dessiné devant elle
        # (levels/marsh/tileset.js : pos y au-delà de 1). Toujours pour une tour d'angle ou de redan ; pour une tour de
        # porte, quand son pied tombe sur le mur (celles des portes de l'ouest et de l'est).
        if radius != GATE_TOWER_RADIUS or wall[cell_y, cell_x]:
            cell_y -= 1
        decor[(cell_x, cell_y)] = motif                         # la tour prend cette case, et son mur
        if radius == GATE_TOWER_RADIUS:
            gate_feet[len(images)] = (tower_x, tower_y, radius)
        images.append((DRAWINGS[motif], foot_x, foot_y, 0, False))
    decor[foot_cell(gate_x + 0.5, row + 1.0)] = GATE
    images.append((DRAWINGS[GATE], gate_x + 0.5, row + 1.0, 0, False))
    vaults = [{"genre": "tapis", "motif": VAULT, "x": gate_columns[0], "y": row - 1, "l": len(gate_columns), "h": 2}]
    for x0, y0, x1, y1, north_south in passages:
        if north_south and y1 != row:      # la porte du nord, vue de la ville : son pied au milieu du bord sud du mur
            decor[(x0, y1)] = GATE_NORTH
            images.append((DRAWINGS[GATE_NORTH], (x0 + x1 + 1) / 2, y1 + 1.0, 0, False))
            vaults.append({"genre": "tapis", "motif": VAULT, "x": x0, "y": y0, "l": x1 - x0 + 1, "h": y1 - y0 + 1})
    hidden, roofed = np.zeros((SIZE, SIZE), dtype=bool), np.zeros((SIZE, SIZE), dtype=bool)
    streets = gate_streets(passages)
    hidden |= paved
    for index, (drawing, foot_x, foot_y, raised, flipped) in enumerate(images):
        entry, gate_foot = entries[drawing], gate_feet.get(index)
        under_roof = (lambda x, y: (x - gate_foot[0]) ** 2 + (y - gate_foot[1]) ** 2 > gate_foot[2] ** 2) if gate_foot else None
        left = foot_x - entry["ax"]                          # retournée, une image garde sa place (src/rendu/monde.js)
        top = foot_y - entry["ay"] - raised
        for cell_y in range(max(math.floor(top), 0), math.ceil(foot_y)):
            for cell_x in range(max(math.floor(left), 0), min(math.ceil(left + entry["l"]), SIZE)):
                behind = cell_y + HERO_FOOT < foot_y            # le héros de cette case est dessiné avant l'image
                if behind and not streets[cell_y, cell_x] and hero_covered(drawing, left, top, cell_x, cell_y, flipped) > HIDDEN_SHARE:
                    # Sous le toit d'une tour de porte, hors de son pied (le même disque que son pavé), on passe (D36).
                    (roofed if under_roof and under_roof(cell_x, cell_y) else hidden)[cell_y, cell_x] = True
    roofed &= ~hidden
    footprint = under.copy()
    for x, y in decor:
        footprint[y, x] = True
    covered_all = footprint | hidden | roofed                # rien n'y pousse ni ne s'y pose, comme avant D36
    return Front(row, decor, hidden, passages, streets, vaults, widen(covered_all), covered_all, roofed)


def widen(mask):
    """Le masque et une case autour, coins compris."""
    wide = mask.copy()
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            wide |= np.roll(np.roll(mask, dy, axis=0), dx, axis=1)
    return wide


OPAQUE = {}


def opaque(drawing):
    """Les points opaques d'une pièce, lus dans son image."""
    if drawing not in OPAQUE:
        OPAQUE[drawing] = np.asarray(Image.open(PIECES_OUT / f"{drawing}.png").convert("RGBA"))[..., 3] > 127
    return OPAQUE[drawing]


def hero_covered(drawing, left, top, cell_x, cell_y, flipped=False):
    """La part du héros debout dans la case (cell_x, cell_y) que couvrent les points opaques de la pièce `drawing`,
    posée avec son coin haut gauche en (left, top), en cases ; retournée d'est en ouest si `flipped`."""
    mask = opaque(drawing)[:, ::-1] if flipped else opaque(drawing)
    x0, x1 = round((cell_x + HERO_LEFT - left) * CELL_POINTS), round((cell_x + HERO_RIGHT - left) * CELL_POINTS)
    y0 = round((cell_y + HERO_FOOT - HERO_TALL - top) * CELL_POINTS)
    y1 = round((cell_y + HERO_FOOT - top) * CELL_POINTS)
    box = mask[max(y0, 0):max(y1, 0), max(x0, 0):max(x1, 0)]
    return box.sum() / ((y1 - y0) * (x1 - x0))


def lay(names, front, zone):
    """Écrit le front dans la couche de décors (D22) : les cases cachées bloquées, les pièces, et le pont de pierre des
    portes du nord et du sud : du passage vers le dehors, les rangs de planches qui ont l'eau du fossé d'un côté au
    moins (le dernier du sud touche la berge à l'est ; celui de la porte du nord continue en ponton, sur la terre)."""
    names[front.hidden | front.roofed & ~np.isin(zone, WALKABLE)] = RAMPART_CORE   # sous une tour, le sol s'ouvre (D36)
    for (x, y), motif in front.decor.items():
        names[y, x] = motif
    liquid = np.isin(zone, (WATER, DEEP))
    for x0, y0, x1, y1, north_south in front.passages:
        for outward, y in ((-1, y0 - 1), (1, y1 + 1)) if north_south else ():
            while (0 <= y < SIZE and all(zone[y, x] == BOARDWALK for x in range(x0, x1 + 1))
                   and (liquid[y, x0 - 1] or liquid[y, x1 + 1])):
                names[y, x0:x1 + 1] = STONE_BRIDGE
                y += outward
