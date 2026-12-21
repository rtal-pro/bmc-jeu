"""Les vannes à volant du marais (lot 7, D32 ; recherche, « Les ouvrages de l'eau » : « batardeaux, vanne à volant » ;
les potrelles qu'on glisse dans les coulisses d'un ouvrage de planches entre de gros poteaux).

Une vanne barre un canal de berge à berge : SLUICE_SPAN cases, le canal et une case de berge de chaque côté (le plan,
art/maps/marsh_plan.py). Le même ouvrage dans les deux sens :
- marsh_sluice_ns, en travers d'un canal qui coule du nord au sud : il court d'ouest en est, on voit sa face aval (sud) ;
- marsh_sluice_we, en travers d'un canal qui coule d'ouest en est : il court du sud au nord, on le voit par le bout, sa
  passerelle monte vers le haut de l'image, le volant de profil (une ellipse fine), le panneau de chant.

L'ouvrage est décrit une seule fois, en blocs, dans son propre repère, en points : `along` le long de l'ouvrage (de la
berge ouest ou sud), `back` vers l'amont depuis le plan des potrelles, `z` au-dessus de l'eau. Une vue (Frame) les projette
comme les maisons (kit/volume.py) : un point à `d` points au nord et `z` au-dessus de l'eau se peint `d + z` points plus
haut. Le point vu est le plus haut, le plus proche de l'œil : chaque point de la toile retient la hauteur de ce qui y est
peint (sa hauteur de relief), un bloc ne recouvre que ce qui est derrière lui.

En travers, de l'aval à l'amont : les coulisses aval, le plan des potrelles (le panneau de la vanne au milieu, levé d'une
main, et les potrelles fixes de part et d'autre), les coulisses amont, puis le portique : le chapeau de chêne d'un poteau à
l'autre sur ses jambes de force, la passerelle d'une planche et son garde-corps de perches. Sur la passerelle, la chaise de
fonte porte l'arbre du pignon ; la crémaillère monte du panneau au-dessus du volant de fonte noire, tourné vers l'aval. Les
gros poteaux ont le pied goudronné, une frette de fer sous le chapeau, des taquets cloués sur le poteau ouest pour y monter,
et une échelle de crue émaillée sur la coulisse ouest ; une chaîne cadenassée bloque le volant. Le moteur dessine l'eau et le bouillon de la chute (WEIRS) : ici,
seulement l'écume qui sort sous le panneau.
"""
from typing import NamedTuple
import numpy as np
from kit.canvas import outline, to_ramp, to_ramps
from kit.charter import CELL, COLOURS, OUTLINE_FACTOR, RAMPS
from kit.finish import finish
from kit.house_parts import FACADE_NORMAL, UP
from maps.marsh_plan import SLUICE_PIECES, SLUICE_SPAN
from pieces import Piece
from pieces.marsh_piers import BRIDGE_WOOD, GREY_WOOD

SPAN = SLUICE_SPAN * CELL                    # la portée, en points
MIDDLE = SPAN / 2                            # l'axe du canal et de la vanne
# Les gros poteaux, au milieu des cases de berge : leur côté le long de l'ouvrage, leur épaisseur en travers, leur haut.
POST = 18
POST_INSET = (CELL - POST) // 2
POST_BACK, POST_TOP = (-1, 19), 86
WEST_POST, EAST_POST = (POST_INSET, POST_INSET + POST), (SPAN - POST_INSET - POST, SPAN - POST_INSET)
# Le plan des potrelles et ses coulisses (deux montants par côté, l'un à l'aval, l'autre à l'amont du panneau : on voit le
# panneau de chant entre eux dans marsh_sluice_we), en travers ; en long, le jour de la vanne et la largeur d'un montant.
DOWNSTREAM_GUIDE, BOARDS_BACK, UPSTREAM_GUIDE = (-3, 0), (0, 4), (4, 7)
GATE_HALF, GUIDE, BOARD, GATE_BOARD = 15, 6, 5, 6
# Le panneau levé d'une main ; les potrelles fixes ; le haut du cadre de la vanne, et ses traverses de fer.
LIFT, GATE_TOP, DAM_TOP, FRAME_TOP = 5, 35, 18, 44
# Le portique : le chapeau, la planche de la passerelle, le garde-corps (main courante, lisse, potelets), les jambes de force.
BEAM_BACK, BEAM_Z = (7, 19), (52, 62)
DECK_BACK, DECK_Z = (6, 19), (62, 65)
RAIL_BACK, RAIL_Z, MID_RAIL_Z = (16.5, 18.5), (83, 85), (73, 75)
RAIL_POSTS = (SPAN * 0.3, SPAN * 0.7)
BRACE_BACK, BRACE_FOOT, BRACE_RUN = (9, 17), 30, 22
PLANK_LENGTH = 58                            # les planches de la passerelle, bout à bout
# Le mécanisme : la crémaillère à côté de l'arbre (le pignon engrène sur sa face ouest), la chaise, le volant.
RACK_AT, RACK_HALF, RACK_BACK, RACK_TOP = MIDDLE + 5, 2, (1, 3), 104
CHAIR_BACK, HUB, WHEEL_RADIUS, WHEEL_BACK, SPOKES = (4, 8), 84, 13, -8, 6
HANDLE_ANGLE = np.radians(35)                # la poignée du volant, en haut à droite
CHAIN_LINKS, CHAIN_SAG = 9, 3
FOAM_REACH = 16                              # l'écume court sur autant de points en aval du panneau
EDGE_STEP = 1.5                              # un voisin plus proche de l'œil d'au moins autant : le cerne passe ici
NOISE_SIZE = 64
# Les images : marsh_sluice_ns a la portée en largeur ; marsh_sluice_we, la portée et la hauteur de l'ouvrage en hauteur.
# Le pied de chacune (son ancre) est à FOOT_MARGIN points du bas de l'image.
NS_ROWS, WE_COLUMNS, WE_RISE = 5, 3, 3
FOOT_MARGIN = CELL / 2

OAK = [RAMPS[name] for name in BRIDGE_WOOD]                   # le chêne du pont du marais, brun et grisé
GREY = [RAMPS[name] for name in GREY_WOOD]                    # le chêne lavé des pontons
CAST_IRON = np.concatenate([RAMPS["iron"], RAMPS["slate"][3:5]])   # la fonte noire et ses reflets froids


class Face(NamedTuple):
    """Les points d'un bloc vus sur la toile : où ils sont dans l'ouvrage, en points, et sur la face qu'on voit."""
    top: np.ndarray        # sur le dessus du bloc (sinon sur sa face sud)
    along: np.ndarray      # le long de l'ouvrage
    back: np.ndarray       # vers l'amont, depuis le plan des potrelles
    z: np.ndarray          # au-dessus de l'eau
    west: np.ndarray       # la distance au bord gauche de la face, à l'écran
    east: np.ndarray       # au bord droit
    lip: np.ndarray        # sur le dessus, la distance à l'arête sud (celle qui prend la lumière)
    bounds: tuple          # le bloc : (along, back, z), chacun (début, fin)


class Frame:
    """L'ouvrage vu sur une toile, dans un sens : où se peint chacun de ses points, et ce qui est devant."""

    def __init__(self, canvas, turned):
        self.canvas, self.turned = canvas, turned
        if turned:          # marsh_sluice_we : l'ouvrage monte vers le nord, l'amont est à l'ouest (à gauche)
            self.origin_x = canvas.width_px / 2 + sum(POST_BACK) / 2
            self.origin_y = canvas.height_px - FOOT_MARGIN + POST_INSET
            self.column = self.origin_x - (canvas.xs + 0.5)          # back, par colonne
            self.foot = self.origin_y - POST_INSET                   # le pied du poteau sud
        else:               # marsh_sluice_ns : l'ouvrage court vers l'est, on voit l'aval (le sud)
            self.origin_x, self.origin_y = 0.0, canvas.height_px - FOOT_MARGIN
            self.column = canvas.xs + 0.5 - self.origin_x            # along, par colonne
            self.foot = self.origin_y                                # le pied de la face aval, au ras de l'eau
        self.level = self.origin_y - (canvas.ys + 0.5)               # par rang : la profondeur vers le nord, plus z
        self.near = np.full(canvas.xs.shape, -np.inf)                # la hauteur du point peint, le plus proche de l'œil
        self.part = np.zeros(canvas.xs.shape, int)                   # la pièce de bois ou de fer qu'il montre
        self.parts = 0

    def new_part(self):
        self.parts += 1
        return self.parts

    def block(self, along, back, rise, material, part=None):
        """Un bloc de l'ouvrage : peint son dessus et sa face sud là où rien de plus proche n'est peint. `material(face)`
        rend ses couleurs, ou (couleurs, masque des points gardés). Rend le numéro de la pièce."""
        across, deep = (back, along) if self.turned else (along, back)
        inside = (self.column >= across[0]) & (self.column < across[1])
        front_z, top_deep = self.level - deep[0], self.level - rise[1]
        front = inside & (front_z >= rise[0]) & (front_z < rise[1])
        top = inside & (top_deep >= deep[0]) & (top_deep < deep[1])
        part = self.new_part() if part is None else part
        shown = front | top
        if not shown.any():
            return part
        rows, cols = np.nonzero(shown.any(1))[0], np.nonzero(shown.any(0))[0]
        window = (slice(rows[0], rows[-1] + 1), slice(cols[0], cols[-1] + 1))      # la matière ne se calcule qu'ici
        top, front_z, top_deep, column = top[window], front_z[window], top_deep[window], self.column[window]
        z = np.where(top, float(rise[1]), front_z)
        depth = np.where(top, top_deep, float(deep[0]))
        low, high = column - across[0], across[1] - column
        face = Face(top, *((depth, column) if self.turned else (column, depth)), z,
                    *((high, low) if self.turned else (low, high)), top_deep - deep[0], (along, back, rise))
        colours, keep = material(face), shown[window]
        if isinstance(colours, tuple):
            colours, kept = colours
            keep = keep & kept
        whole_colours, whole_z = np.zeros(self.canvas.rgba.shape[:2] + (3,), np.uint8), np.zeros(shown.shape)
        whole_keep, whole_top = np.zeros(shown.shape, bool), np.zeros(shown.shape, bool)
        whole_colours[window], whole_z[window], whole_keep[window], whole_top[window] = colours, z, keep, top
        return self.paint(whole_keep, whole_colours, whole_z, np.where(whole_top[..., None], UP, FACADE_NORMAL), part)

    def paint(self, mask, colours, z, normal, part=None):
        """Peint là où le point est plus proche de l'œil que ce qui y est déjà ; retient sa hauteur et sa pièce."""
        part = self.new_part() if part is None else part
        z = np.broadcast_to(np.asarray(z, float), mask.shape)
        seen = mask & (z >= self.near)
        self.canvas.paint(seen, colours, normal=normal, height=np.clip(z, 0, 255))
        self.near[seen], self.part[seen] = z[seen], part
        return part

    def screen(self, along, back, z):
        """Le point de la toile où se peint le point (along, back, z) de l'ouvrage."""
        if self.turned:
            return self.origin_x - back, self.origin_y - along - z
        return self.origin_x + along, self.origin_y - back - z

    def on_plane(self, back):
        """Les coordonnées (along, z) de chaque point de la toile sur le plan vertical `back` (NS seulement)."""
        return self.column, self.level - back


def fibre(first, second, first_scale, second_scale, seed):
    """Un bruit lissé de valeur, de 0 à 1, aux coordonnées (first, second) de l'ouvrage, en points : le fil du bois suit
    l'ouvrage et non l'image, le même dans les deux vues."""
    table = np.random.default_rng(seed).random((NOISE_SIZE, NOISE_SIZE))
    fu, fv = np.asarray(first, float) / first_scale, np.asarray(second, float) / second_scale
    iu, iv = np.floor(fu).astype(int), np.floor(fv).astype(int)
    tu, tv = fu - iu, fv - iv
    tu, tv = tu * tu * (3 - 2 * tu), tv * tv * (3 - 2 * tv)

    def at(du, dv):
        return table[(iv + dv) % NOISE_SIZE, (iu + du) % NOISE_SIZE]
    return (at(0, 0) * (1 - tu) + at(1, 0) * tu) * (1 - tv) + (at(0, 1) * (1 - tu) + at(1, 1) * tu) * tv


def where(mask, colours, rgb):
    """Les couleurs `colours` (une couleur ou une image) là où `mask` est vrai, `rgb` ailleurs."""
    return np.where(mask[..., None], colours, rgb).astype(np.uint8)


# --- Les matières ------------------------------------------------------------------------------------------------------

def standing_oak(seed, grey=0.45, tar=0.0, lichen=0.0):
    """Le chêne debout d'un poteau ou d'une coulisse : le fil monte, des gerces, le bord ouest qui prend le jour ; sa tête
    en bois de bout (des cernes, une fente) ; le pied goudronné sur `tar` points ; du lichen gris-vert par places."""
    def material(face):
        across = face.along - face.back                          # le travers de la face sud, dans les deux vues
        streak = fibre(across, face.z, 1.3, 16, seed) - 0.5
        broad = fibre(across, face.z, 6, 50, seed + 1) - 0.5
        check = fibre(across, face.z, 0.8, 70, seed + 2) > 0.84
        side = 0.18 * (face.west < 1) + 0.07 * (face.west < 2.5) - 0.14 * (face.east < 1.5)
        front = 0.44 + 0.2 * streak + 0.12 * broad + side - 0.16 * check
        (a0, a1), (n0, n1), _ = face.bounds
        ring = np.hypot(face.along - (a0 + a1) / 2, (face.back - (n0 + n1) / 2) * 0.8)
        split = np.abs(face.along - face.back * 0.3 - (a0 + a1) / 2 + 2) < 0.6
        top = 0.66 + 0.1 * (np.mod(ring + 2 * broad, 3) < 1) + 0.14 * (face.lip < 1) - 0.2 * split + 0.1 * streak
        rgb = to_ramps(np.where(face.top, top, front), OAK, np.clip(grey + 0.5 * broad + 0.15 * face.top, 0, 1), steps=6)
        tarred = ~face.top & (face.z < tar + 4 * broad)
        sheen = 0.25 * (face.west < 1.5) + 0.2 * (fibre(across, face.z, 3, 2, seed + 3) > 0.7)
        rgb = where(tarred, to_ramp(0.2 + 0.25 * streak + sheen, RAMPS["tar"]), rgb)
        spots = ~tarred & (fibre(across, face.z * 1.5 + face.back, 2.5, 2.5, seed + 4) > 0.9 - lichen)
        return where(spots, to_ramp(0.55 + 0.5 * streak + 0.2 * face.top, RAMPS["silt"]), rgb)
    return material


def lying_oak(seed, grey=0.3, base=0.44):
    """Le chêne couché d'une poutre : le fil court le long de l'ouvrage, l'arête du dessus éclairée, le dessous sombre."""
    def material(face):
        across = face.z - face.back
        streak = fibre(face.along, across, 18, 1.2, seed) - 0.5
        broad = fibre(face.along, across, 70, 6, seed + 1) - 0.5
        z0, z1 = face.bounds[2]
        front = base + 0.1 * (face.z > z1 - 1.5) - 0.12 * (face.z < z0 + 1.5) + 0.08 * (face.west < 1)
        top = base + 0.24 + 0.12 * (face.lip < 1)
        value = np.where(face.top, top, front) + 0.2 * streak + 0.1 * broad
        knots = fibre(face.along, across, 3, 3, seed + 2) > 0.9
        return to_ramps(value - 0.2 * knots, OAK, np.clip(grey + 0.6 * broad, 0, 1), steps=6)
    return material


def deck_plank(seed):
    """La planche de la passerelle, du chêne lavé des pontons : posée bout à bout, clouée au chapeau, usée au milieu."""
    def material(face):
        streak = fibre(face.along, face.back + face.z, 14, 1.1, seed) - 0.5
        piece = np.mod(face.along - WEST_POST[1], PLANK_LENGTH)
        joint = piece < 1
        (n0, n1) = face.bounds[1]
        from_middle = np.abs(face.back - (n0 + n1) / 2)                         # usée au milieu, clouée sur les bords
        nail = ((np.abs(piece - 3) < 0.6) | (np.abs(piece - PLANK_LENGTH + 3) < 0.6)) & (from_middle > 2.5) \
            & (np.mod(face.back, 5) < 1) & face.top
        wear = from_middle < 3
        top = 0.62 + 0.14 * (face.lip < 1) - 0.1 * (face.back > n1 - 1.5) + 0.06 * wear
        value = np.where(face.top, top, 0.5 - 0.12 * (face.z < DECK_Z[0] + 1)) + 0.16 * streak - 0.3 * joint
        silver = np.clip(0.55 + 0.5 * (fibre(face.along, face.back, 40, 9, seed + 1) - 0.5), 0, 1)
        rgb = to_ramps(value, GREY, silver, steps=6, substeps=5)
        moss = face.top & (face.back > n1 - 3) & (fibre(face.along, face.back, 4, 2, seed + 2) > 0.66)
        rgb = where(moss, to_ramp(0.35 + 0.3 * streak, RAMPS["algae"]), rgb)
        return where(nail, RAMPS["iron"][1], rgb)
    return material


def boards(seed, board=BOARD, tarred=False):
    """Des planches couchées dans les coulisses, une par rang de `board` points, chacune son ton ; un joint sombre entre
    deux ; mouillées et verdies au ras de l'eau. Les potrelles fixes sont du chêne lavé des pontons ; le panneau de la
    vanne (`tarred`) est goudronné, noir de l'eau qu'il retient, et luit : l'arête mouillée de chaque planche, des coulures."""
    def material(face):
        z0 = face.bounds[2][0]
        row = np.floor((face.z - z0) / board).astype(int)
        within = face.z - z0 - row * board
        rng = np.random.default_rng(seed)
        tone, silver = rng.uniform(-0.07, 0.07, 16)[row % 16], rng.uniform(0.2, 0.7, 16)[row % 16]
        streak = fibre(face.along, face.z - face.back, 16, 1, seed + 1) - 0.5
        wet = np.clip(1 - face.z / 12, 0, 1)
        edge = (within > board - 1.2)
        front = 0.5 + tone + 0.16 * streak + 0.1 * edge - 0.24 * (within < 1) - 0.2 * wet + 0.12 * (face.west < 1) \
            - 0.1 * (face.east < 1)
        top = 0.68 + 0.14 * (face.lip < 1) + 0.12 * streak
        value = np.where(face.top, top, front)
        if tarred:
            choice = np.where(face.top, 0.1, np.clip(0.4 + silver - 0.5 * wet, 0, 1))   # le dessus, noir de goudron
            value = np.where(face.top, 0.62 + 0.15 * streak, value)
            rgb = to_ramps(value - 0.06, [RAMPS["tar"], RAMPS["wood"]], choice, steps=6)
            glint = ~face.top & edge & (fibre(face.along, row * 7.3, 2.5, 1, seed + 4) > 0.58 + 0.25 * (face.east < face.west))
            glint |= face.top & (face.lip < 1) & (fibre(face.along + face.back, 0, 2, 1, seed + 6) > 0.35)
            drip = ~face.top & ~edge & (within >= 1) & (fibre(face.along, face.z, 1.1, 14, seed + 5) > 0.8)
            rgb = where(drip, to_ramp(0.35 + 0.3 * streak, RAMPS["wet_chalk"]), rgb)
            return where(glint, to_ramp(0.75 + 0.6 * streak, RAMPS["fall"][2:]), rgb)
        rgb = to_ramps(value, GREY, np.clip(silver + 0.4 * wet, 0, 1), steps=6, substeps=5)
        slime = ~face.top & (face.z < 3 + 3 * fibre(face.along, 0, 4, 1, seed + 2))
        rgb = where(slime, to_ramp(0.25 + 0.4 * edge + 0.3 * streak, RAMPS["algae"]), rgb)
        moss = ~face.top & ~slime & (fibre(face.along, face.z, 3, 2, seed + 3) > 0.78 - 0.2 * wet)
        return where(moss, to_ramp(0.4 + 0.3 * streak, RAMPS["moss_wool"]), rgb)
    return material


def cast_iron(seed, rust=0.0, base=0.3):
    """La fonte noire : presque noire de face, son arête gauche et son dessus qui accrochent un reflet froid ; de la rouille."""
    def material(face):
        grain = fibre(face.along + face.back, face.z, 2, 2, seed) - 0.5
        value = np.where(face.top, base + 0.3, base) + 0.4 * (face.west < 1) - 0.12 * (face.east < 1) + 0.12 * grain
        rgb = to_ramp(value, CAST_IRON)
        rusty = fibre(face.along - face.back, face.z, 1.5, 4, seed + 1) > 0.86 - rust
        return where(rusty, to_ramp(0.35 + 0.3 * grain, RAMPS["sandstone_rust"]), rgb)
    return material


def pole(seed):
    """Une perche brute du garde-corps : ronde, l'écorce grise par plaques, le dessus éclairé."""
    def material(face):
        z0, z1 = face.bounds[2]
        streak = fibre(face.along + face.back, face.z, 9, 1, seed) - 0.5
        value = np.where(face.top, 0.72, 0.42 + 0.2 * (face.z > (z0 + z1) / 2)) + 0.14 * (face.west < 1) + 0.16 * streak
        bark = fibre(face.along + face.back, face.z, 6, 6, seed + 1) > 0.6
        return where(bark, to_ramp(value - 0.05, RAMPS["bark"]), to_ramps(value, OAK, np.full(value.shape, 0.55), steps=6))
    return material


def rack_teeth(seed):
    """Les dents de la crémaillère, une tous les trois points."""
    iron = cast_iron(seed, base=0.36)

    def material(face):
        return iron(face), np.mod(face.z, 3) < 1.5
    return material


def gauge_plate(face):
    """L'échelle de crue émaillée, passée : blanc cassé, ses graduations noires en peigne sur le bord gauche, un trait plus
    long et un chiffre rouge tous les dix points."""
    long_tick = np.mod(face.z, 10) < 1
    tick = ((np.mod(face.z, 4) < 1.5) & (face.west < 1.5)) | (long_tick & (face.east >= 1))
    rgb = where(face.west < 1, RAMPS["whitewash"][5], np.broadcast_to(RAMPS["whitewash"][4], face.z.shape + (3,)))
    rgb = where(tick, RAMPS["tar"][1], rgb)
    numeral = (np.mod(face.z, 10) >= 4) & (np.mod(face.z, 10) < 7) & (face.west >= 1.5) & (face.east >= 1)
    return where(numeral, RAMPS["shutter_red"][1], rgb)


# --- L'ouvrage -----------------------------------------------------------------------------------------------------------

def gantry(frame):
    """Les deux gros poteaux et leurs frettes, le chapeau sur ses jambes de force, la passerelle et son garde-corps."""
    for index, (west, east) in enumerate((WEST_POST, EAST_POST)):
        post = frame.block((west, east), POST_BACK, (0, POST_TOP), standing_oak(810 + index, tar=14, lichen=0.04))
        frame.block((west + 2, east - 2), (POST_BACK[0] + 2, POST_BACK[1] - 2), (POST_TOP, POST_TOP + 2),
                    standing_oak(812 + index, grey=0.6), post)                     # la tête chanfreinée
        frame.block((west - 1, east + 1), (POST_BACK[0] - 0.7, POST_BACK[1]), (BEAM_Z[0] + 3, BEAM_Z[0] + 6),
                    cast_iron(814 + index, rust=0.12))                             # la frette sous le chapeau
        inner, toward = (east, 1) if index == 0 else (west, -1)
        brace = frame.new_part()
        for step in range(BRACE_RUN):                                              # la jambe de force, pas à pas
            start = inner + toward * step
            middle = BRACE_FOOT + (BEAM_Z[0] - BRACE_FOOT) * (step + 0.5) / BRACE_RUN
            frame.block(sorted((start, start + toward)), BRACE_BACK, (middle - 4, min(middle + 4, BEAM_Z[0])),
                        lying_oak(816 + index, base=0.4), brace)
    for cleat_z in range(10, DECK_Z[1], 11):                                      # les taquets pour monter
        frame.block((WEST_POST[0] + 5, WEST_POST[1] - 5), (POST_BACK[0] - 2, POST_BACK[0]), (cleat_z, cleat_z + 2),
                    lying_oak(820 + cleat_z, grey=0.6, base=0.46))
    inner_span = (WEST_POST[1], EAST_POST[0])
    beam = frame.block(inner_span, BEAM_BACK, BEAM_Z, lying_oak(830))
    for bolt_at in (WEST_POST[1] + 3, MIDDLE - GATE_HALF - 3, MIDDLE + GATE_HALF + 3, EAST_POST[0] - 4):
        frame.block((bolt_at - 1, bolt_at + 1), (BEAM_BACK[0] - 0.7, BEAM_BACK[0]), (BEAM_Z[0] + 4, BEAM_Z[0] + 6),
                    cast_iron(832, base=0.45), beam)
    frame.block(inner_span, DECK_BACK, DECK_Z, deck_plank(840))
    rail = frame.new_part()
    for rail_at in RAIL_POSTS:
        frame.block((rail_at - 1.5, rail_at + 1.5), (RAIL_BACK[0] - 0.5, RAIL_BACK[1] + 0.5), (DECK_Z[1], RAIL_Z[1] + 2),
                    pole(850), rail)                                              # le potelet dépasse de la main courante
    frame.block(inner_span, RAIL_BACK, MID_RAIL_Z, pole(852), rail)
    frame.block(inner_span, RAIL_BACK, RAIL_Z, pole(854), rail)


def dam(frame):
    """Le cadre de la vanne (deux montants de chaque côté : celui de l'amont monte sous le chapeau qui le tient, celui de
    l'aval s'arrête au haut du cadre ; leurs traverses de fer), les potrelles fixes, le panneau goudronné levé d'une main,
    ses pentures et son étrier, l'échelle de crue."""
    west_jamb, east_jamb = (MIDDLE - GATE_HALF - GUIDE, MIDDLE - GATE_HALF), (MIDDLE + GATE_HALF, MIDDLE + GATE_HALF + GUIDE)
    frame_span = (west_jamb[0], east_jamb[1])
    for index, jamb in enumerate((west_jamb, east_jamb)):
        for side, (back, top) in enumerate(((DOWNSTREAM_GUIDE, FRAME_TOP), (UPSTREAM_GUIDE, BEAM_Z[0]))):
            frame.block(jamb, back, (0, top), standing_oak(860 + 2 * index + side, grey=0.55, tar=6))
    for back in ((DOWNSTREAM_GUIDE[0] - 0.7, DOWNSTREAM_GUIDE[0]), (UPSTREAM_GUIDE[1], UPSTREAM_GUIDE[1] + 0.7)):
        frame.block(frame_span, back, (FRAME_TOP - 4, FRAME_TOP - 1), cast_iron(868, rust=0.1))   # les traverses
    frame.block((WEST_POST[1], west_jamb[0]), BOARDS_BACK, (0, DAM_TOP), boards(870))
    frame.block((east_jamb[1], EAST_POST[0]), BOARDS_BACK, (0, DAM_TOP), boards(872))
    frame.block(frame_span, BOARDS_BACK, (LIFT, GATE_TOP), boards(880, GATE_BOARD, tarred=True))
    strap = frame.new_part()
    for strap_at in (MIDDLE - 11, MIDDLE - 1, MIDDLE + 9):
        frame.block((strap_at, strap_at + 2), (-0.7, 0), (LIFT, GATE_TOP - 2), cast_iron(882, rust=0.12, base=0.36), strap)
    frame.block(west_jamb[1:] + east_jamb[:1], (-0.7, 0), (GATE_TOP - 2, GATE_TOP), cast_iron(884, rust=0.08, base=0.4), strap)
    frame.block((RACK_AT - 3, RACK_AT + 3), (-1.6, 0), (GATE_TOP - 5, GATE_TOP + 2), cast_iron(886, base=0.36))  # l'étrier
    frame.block((west_jamb[0] + 1, west_jamb[1] - 1), (DOWNSTREAM_GUIDE[0] - 0.7, DOWNSTREAM_GUIDE[0]), (1, 33), gauge_plate)


def winch(frame):
    """La crémaillère, la chaise de fonte et l'arbre, le volant et sa poignée."""
    rack = frame.block((RACK_AT - RACK_HALF, RACK_AT + RACK_HALF), RACK_BACK, (GATE_TOP - 5, RACK_TOP), cast_iron(900))
    frame.block((RACK_AT - RACK_HALF - 1.5, RACK_AT - RACK_HALF), RACK_BACK, (GATE_TOP, RACK_TOP - 2), rack_teeth(901), rack)
    frame.block((RACK_AT - RACK_HALF - 0.5, RACK_AT + RACK_HALF + 0.5), (RACK_BACK[0] - 0.5, RACK_BACK[1] + 0.5),
                (RACK_TOP, RACK_TOP + 2), cast_iron(902, base=0.45), rack)        # la tête de la crémaillère
    chair, rise = frame.new_part(), HUB - DECK_Z[1] - 2
    frame.block((MIDDLE - 12, MIDDLE + 12), (CHAIR_BACK[0], CHAIR_BACK[1] + 2), (DECK_Z[1], DECK_Z[1] + 2),
                cast_iron(904, base=0.38), chair)                                  # la semelle boulonnée
    for step in range(rise):
        level = DECK_Z[1] + 2 + step
        half = 9.5 - 5.5 * step / rise
        for side in (-1, 1):                                                       # les deux jambes de la chaise
            frame.block(sorted((MIDDLE + side * half, MIDDLE + side * (half - 3))), CHAIR_BACK, (level, level + 1),
                        cast_iron(906), chair)
    frame.block((MIDDLE - 5, MIDDLE + 5), CHAIR_BACK, (HUB - 5, HUB + 5), cast_iron(908, rust=0.05), chair)
    frame.block((MIDDLE - 1.5, MIDDLE + 1.5), (WHEEL_BACK, CHAIR_BACK[0]), (HUB - 1.5, HUB + 1.5), cast_iron(910, base=0.4))
    wheel = (wheel_edge if frame.turned else wheel_face)(frame)
    handle_x, handle_z = MIDDLE + WHEEL_RADIUS * np.cos(HANDLE_ANGLE) - 1, HUB + WHEEL_RADIUS * np.sin(HANDLE_ANGLE) - 1
    frame.block((handle_x, handle_x + 2.5), (WHEEL_BACK - 5, WHEEL_BACK), (handle_z, handle_z + 2.5),
                standing_oak(912, grey=0.2), wheel)                               # la poignée de bois tourné
    padlock(frame)


def padlock(frame):
    """La chaîne qui bloque le volant à la semelle de la chaise, maille à maille, et son cadenas de laiton : la vanne est
    réglée, on n'y touche pas."""
    rim = np.radians(-118)
    start = np.array([MIDDLE + (WHEEL_RADIUS - 1) * np.cos(rim), WHEEL_BACK + 0.5, HUB + (WHEEL_RADIUS - 1) * np.sin(rim)])
    end = np.array([MIDDLE - 11, CHAIR_BACK[0] - 0.5, DECK_Z[1] + 1.5])
    chain = frame.new_part()
    for index, fraction in enumerate(np.linspace(0, 1, CHAIN_LINKS)):
        along, back, z = start + (end - start) * fraction - np.array([0, 0, CHAIN_SAG * 4 * fraction * (1 - fraction)])
        x, y = frame.screen(along, back, z)
        link = (frame.canvas.xs == np.floor(x)) & (frame.canvas.ys == np.floor(y))
        frame.paint(link, CAST_IRON[4 if index % 2 else 2], z, FACADE_NORMAL, chain)
    x, y = frame.screen(start[0], start[1] - 1, start[2])
    body = (np.abs(frame.canvas.xs + 0.5 - x) < 2) & (frame.canvas.ys + 0.5 - y > 0.5) & (frame.canvas.ys + 0.5 - y < 4.5)
    shackle = (np.abs(frame.canvas.xs + 0.5 - x) < 1.5) & (np.abs(frame.canvas.ys + 0.5 - y) < 0.6)
    brass = to_ramp(0.75 - 0.35 * (frame.canvas.xs + 0.5 > x) - 0.15 * (frame.canvas.ys + 0.5 - y > 3), RAMPS["buttercup"])
    frame.paint(body, brass, start[2] + 1, FACADE_NORMAL)
    frame.paint(shackle & ~body, CAST_IRON[3], start[2] + 1, FACADE_NORMAL)


def wheel_face(frame):
    """Le volant vu de face (marsh_sluice_ns) : la jante, six rayons, le moyeu et son écrou ; éclairé d'en haut à gauche."""
    along, z = frame.on_plane(WHEEL_BACK)
    da, dz = along - MIDDLE, z - HUB
    radius = np.hypot(da, dz)
    angle = np.arctan2(dz, da)
    toward_light = np.clip((-0.6 * da + 0.8 * dz) / np.maximum(radius, 0.5), -1, 1)
    rim = (radius <= WHEEL_RADIUS) & (radius > WHEEL_RADIUS - 2.6)
    spoke_angle = np.mod(angle + np.pi / 2, 2 * np.pi / SPOKES) - np.pi / SPOKES
    spoke = (np.abs(spoke_angle) * radius < 0.85) & (radius <= WHEEL_RADIUS - 2) & (radius > 3)
    hub = radius <= 3.4
    outer = radius > WHEEL_RADIUS - 1.3
    value = np.where(rim, 0.3 + 0.35 * toward_light * np.where(outer, 1, -0.6), 0.3 + 0.25 * (spoke_angle < 0))
    value = np.where(hub, 0.42 + 0.3 * toward_light - 0.3 * (radius < 1.2), value)
    shape = rim | spoke | hub
    part = frame.paint(shape, to_ramp(value, CAST_IRON), z, FACADE_NORMAL)
    glint = rim & outer & (toward_light > 0.75)
    frame.canvas.rgba[glint & (frame.part == part), :3] = RAMPS["slate"][5]
    return part


def wheel_edge(frame):
    """Le volant vu de profil (marsh_sluice_we) : une ellipse fine, la jante éclairée sur son bord gauche."""
    canvas = frame.canvas
    centre_x, centre_y = frame.origin_x - WHEEL_BACK, frame.origin_y - MIDDLE - HUB
    across, up = (canvas.xs + 0.5 - centre_x) / 2.6, (canvas.ys + 0.5 - centre_y) / (WHEEL_RADIUS * 1.25)
    reach = np.hypot(across, up)
    inner = np.hypot((canvas.xs + 0.5 - centre_x) / 1.2, (canvas.ys + 0.5 - centre_y) / (WHEEL_RADIUS * 1.25 - 2.2))
    rim = (reach <= 1) & (inner > 1)
    value = 0.3 + 0.35 * (across < -0.2) - 0.1 * (up > 0.5) + 0.15 * (up < -0.6)
    return frame.paint(rim, to_ramp(value, CAST_IRON), HUB + WHEEL_RADIUS, FACADE_NORMAL)


def foam(frame, part):
    """L'écume blanche qui sort sous le panneau et file vers l'aval en traînées qui s'élargissent et s'éclaircissent (le
    moteur peint l'eau et le bouillon autour). Dans marsh_sluice_ns, aussi la lame d'eau qui jaillit sous le panneau."""
    along, back = (frame.level, frame.column) if frame.turned else (frame.column, frame.level)
    run = -back                                                    # en aval du panneau, en points
    spread = GATE_HALF - 1 + 0.6 * np.clip(run, 0, None)
    across = np.abs(along - MIDDLE) / spread
    froth = 0.55 * fibre(along, run, 2.5, 8, 950) + 0.3 * fibre(along, run, 1.4, 3, 951) + 0.15 * fibre(along, run, 6, 4, 953)
    density = np.clip(1 - ((run - 2) / (FOAM_REACH - 2)) ** 2, 0, 1) * (1 - across ** 3)   # dense au sortir du cadre
    surface = (run >= -0.5) & (run < FOAM_REACH) & (across < 1) & ((froth > 1.02 - 0.75 * density) | (run < 1.5))
    colour = to_ramp(0.45 + 1.1 * (froth - 0.5) + 0.5 * density, RAMPS["fall"][2:])
    colour = where((froth > 0.95 - 0.45 * density) | (run < 1.5), COLOURS["foam"], colour)
    frame.paint(surface, colour, 0.0, UP, part)
    if not frame.turned:
        along, z = frame.on_plane(0)
        jet = (z >= 0) & (z < LIFT) & (np.abs(along - MIDDLE) < GATE_HALF)
        streak = fibre(along, z, 1.4, 6, 952)
        tone = np.where(z < 1.5, 0.95, 0.5 + 0.6 * (streak - 0.5) + 0.08 * z)
        frame.paint(jet, where(streak > 0.68, COLOURS["foam"], to_ramp(tone, RAMPS["fall"][1:])), z, FACADE_NORMAL, part)


def neighbour(array, dy, dx, fill):
    """Le voisin de chaque point à (dy, dx), `fill` hors de la toile."""
    out = np.full_like(array, fill)
    rows, cols = array.shape
    out[max(-dy, 0):rows - max(dy, 0), max(-dx, 0):cols - max(dx, 0)] = array[max(dy, 0):rows + min(dy, 0), max(dx, 0):cols + min(dx, 0)]
    return out


def inner_outlines(frame):
    """Le cerne entre deux pièces (D14) : un point dont un voisin d'une autre pièce est nettement plus proche de l'œil est
    au bord de ce qui le cache ; il prend sa couleur assombrie presque jusqu'au noir."""
    behind = np.zeros(frame.part.shape, bool)
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        other = neighbour(frame.part, dy, dx, 0)
        behind |= (frame.part > 0) & (other > 0) & (other != frame.part) & (neighbour(frame.near, dy, dx, -np.inf) > frame.near + EDGE_STEP)
    rgb = frame.canvas.rgba[..., :3]
    rgb[behind] = np.round(rgb[behind] * np.array(OUTLINE_FACTOR)).astype(np.uint8)


def sluice(turned):
    """Le dessin de la vanne dans un sens : l'ouvrage, sa finition et ses cernes, puis l'écume sous le panneau."""
    def draw(canvas):
        frame = Frame(canvas, turned)
        gantry(frame)
        dam(frame)
        winch(frame)
        structure = canvas.rgba[..., 3] > 0
        finish(canvas, frame.foot)
        inner_outlines(frame)
        foam(frame, frame.new_part())
        outline(canvas, structure)
    return draw


# L'ancre de marsh_sluice_we : le bas de la dernière case d'eau au sud, où le générateur la pose (art/maps/waters.py,
# sluices, D32) ; le bout sud de l'ouvrage (POST_INSET points sous le pied du poteau) est au bas de la case de berge,
# une case plus bas.
WE_ANCHOR_Y = SLUICE_SPAN + WE_RISE - FOOT_MARGIN / CELL + POST_INSET / CELL - 1

PIECES = [
    Piece(SLUICE_PIECES["ns"], SLUICE_SPAN, NS_ROWS, SLUICE_SPAN / 2, NS_ROWS - FOOT_MARGIN / CELL, False, sluice(False)),
    Piece(SLUICE_PIECES["we"], WE_COLUMNS, SLUICE_SPAN + WE_RISE, WE_COLUMNS / 2, WE_ANCHOR_Y, False, sluice(True)),
]
