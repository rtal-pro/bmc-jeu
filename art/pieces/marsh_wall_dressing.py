"""L'habillage des faces de l'enceinte du marais (D29, tâche 40 : « plus de lierre, des fissures ») : des pièces posées
devant une colonne de courtine, non peintes dans la colonne, pour que le lierre passe d'une colonne à l'autre et que
le générateur (art/maps/wall_dressing.py) en règle la part.

- La nappe de lierre (`marsh_wall_ivy_<colonnes>_<tirage>`), de 1, 2 ou 3 colonnes : une nappe serrée sous le bord du
  parapet, au bas déchiqueté, des tiges qui pendent en zigzag, des feuilles éparses en bas, quelques feuilles qui
  débordent sur le bord du dessus. Le même lierre que celui de certaines colonnes (marsh_ramparts.ivy).
- La fissure (`marsh_wall_crack_<outer|inner>_<tirage>`) : un escalier qui suit les joints de la brique, le long d'un
  joint montant puis d'un lit ; la face du fossé et celle de la ville n'ont pas leurs rangs calés pareil (PLINTH_TOP,
  SOCLE_TOP), d'où deux jeux de dessins.

Chaque pièce a la taille d'une colonne de sa largeur (COLUMN_CELLS de haut), son pied au pied de la face, au milieu de
sa première colonne ; elle prend le dégradé de lumière de la colonne (finish, du haut de la colonne à son pied).
"""
import numpy as np
from kit.canvas import noise_2d, to_ramp
from kit.charter import CELL, RAMPS
from kit.finish import COOL, WARM
from kit.house_parts import FACADE_NORMAL
from pieces import Piece
from pieces.marsh_ramparts import (BOND, BOND_SHIFT, COLUMN_CELLS, COURSE, CRACK, FACE, PLINTH_TOP, STRETCHER,
                                   STRING_LOW, TOP, paint_leaves)
from pieces.marsh_walls import SOCLE_TOP

IVY_WIDTHS, IVY_DRAWS = (1, 2, 3), 2
IVY_TOP = FACE - 2                   # le haut de la nappe, sous le bord du parapet, en points au-dessus du pied
MAT_DEPTH = (5, 24)                  # l'épaisseur de la nappe serrée, tirée d'un bruit le long de la face
SPILL = 7                            # les feuilles qui débordent sur le bord du dessus (couvertine ou lèvre d'herbe)
CRACK_DRAWS = 3
CRACK_COURSES = (5, 7, 10)           # la longueur de chaque dessin de fissure, en rangs de briques


def column_light(canvas):
    """Le dégradé de lumière de la colonne sous la pièce (kit.finish, warmth 0,06, coolness 0,1) : chaud en haut, froid
    en bas, compté du haut de l'image (le haut de la colonne) à son pied — et non du haut de ce qui est peint."""
    opaque = canvas.rgba[..., 3] > 0
    rise = np.clip((canvas.height_px - canvas.ys) / canvas.height_px, 0, 1)
    rgb = canvas.rgba[..., :3].astype(float)
    rgb += (WARM - rgb) * (0.06 * rise)[..., None] + (COOL - rgb) * (0.1 * (1 - rise) ** 2)[..., None]
    canvas.rgba[opaque, :3] = np.round(np.clip(rgb[opaque], 0, 255)).astype(np.uint8)


def ivy_sheet(columns, seed):
    """La nappe de lierre de `columns` colonnes."""
    def paint(canvas):
        rng = np.random.default_rng(seed)
        up = canvas.height_px - 1 - canvas.ys
        span = columns * CELL
        lattice = rng.random(columns * 5 + 1)                        # l'épaisseur de la nappe, tous les 6 à 7 points
        depth = np.interp(np.arange(span), np.linspace(0, span, len(lattice)), lattice)
        depth = MAT_DEPTH[0] + (MAT_DEPTH[1] - MAT_DEPTH[0]) * depth
        ends = np.minimum(np.arange(span), span - 1 - np.arange(span))
        depth *= np.clip(ends / 10, 0.3, 1)                          # la nappe s'amincit à ses deux bouts
        leaves, stems = [], np.zeros(up.shape, bool)
        for x in np.arange(1.5, span - 1.5, 1.2):
            mat = depth[int(x)]
            for _ in range(int(rng.poisson(mat / 2.4))):
                drop = rng.uniform(0, mat)
                leaves.append((x + rng.uniform(-0.8, 0.8), IVY_TOP - drop, rng.uniform(-1, 1) + 0.6 * (1 - drop / mat)))
        for _ in range(int(rng.integers(2 * columns, 3 * columns + 1))):
            x = rng.uniform(3, span - 3)
            start = IVY_TOP - rng.uniform(4, depth[int(x)])
            length = rng.uniform(18, 66)
            for step in np.arange(0, length, 1.5):
                x = float(np.clip(x + rng.uniform(-0.9, 0.9), 2, span - 2))
                centre_up = start - step
                stems |= (np.abs(canvas.xs - x) < 0.6) & (np.abs(up - centre_up) < 0.8)
                density = 1 - step / length
                for _ in range(int(rng.poisson(0.5 + 1.5 * density))):
                    spread = 1.5 + 3 * density
                    leaves.append((x + rng.uniform(-spread, spread), centre_up + rng.uniform(-1, 1), rng.uniform(-1, 1)))
        spill = (canvas.ys >= TOP - SPILL) & (canvas.ys < TOP) & (canvas.xs >= 2) & (canvas.xs <= span - 3) \
            & (noise_2d(canvas, 3, 3, seed + 1) > 0.5) & (canvas.ys >= TOP - depth[canvas.xs.astype(int)] / 3)
        canvas.paint(spill, to_ramp(np.full(up.shape, 0.62), RAMPS["leaf"]))
        paint_leaves(canvas, canvas.xs, up, leaves, stems)
        column_light(canvas)
    return paint


def joint_staircase(rng, base, courses, low, high):
    """Le tracé d'une fissure sur les joints de l'appareil calé sur `base` (marsh_ramparts.brick_bond) : partie d'un
    lit haut dans la brique, elle descend d'un rang à chaque marche — le long du lit jusqu'au joint montant le plus
    proche dans son sens, puis le long de ce joint jusqu'au lit d'en dessous ; elle change de sens une fois sur quatre.
    Rend les points (x, hauteur) du tracé."""
    top_course = (STRING_LOW - 4 - base) // COURSE - int(rng.integers(0, 4))
    x = int(rng.integers(low + 4, high - 4))
    heading = 1 if rng.random() < 0.5 else -1
    path = []
    for course in range(top_course, max(top_course - courses, 1), -1):
        bed = base + course * COURSE + COURSE - 1                   # le lit au-dessus des briques du rang
        joints = [column for column in range(low, high + 1)
                  if (column + BOND_SHIFT + 8 * (course % 2)) % BOND in (STRETCHER - 1, BOND - 1)]
        if rng.random() < 0.25:
            heading = -heading
        ahead = [column for column in joints if (column - x) * heading >= 0] or joints
        target = min(ahead, key=lambda column: abs(column - x))
        path += [(column, bed) for column in range(min(x, target), max(x, target) + 1)]
        for height in range(bed - 1, bed - COURSE, -1):
            path.append((target, height))
        x = target
    return path


def crack(base, courses, seed):
    """Une fissure de `courses` rangs sur la face dont la brique est calée sur `base`."""
    def paint(canvas):
        rng = np.random.default_rng(seed)
        height_px = canvas.height_px
        core = np.zeros(canvas.rgba.shape[:2], bool)
        for column, height in joint_staircase(rng, base, courses, 3, CELL - 4):
            core[height_px - 1 - height, column] = True
        canvas.paint(core, np.array(CRACK), normal=FACADE_NORMAL, height=height_px - 1 - canvas.ys)
        column_light(canvas)
    return paint


PIECES = [Piece(f"marsh_wall_ivy_{columns}_{draw}", columns, COLUMN_CELLS, 0.5, COLUMN_CELLS, False,
                ivy_sheet(columns, 1201 + 10 * columns + draw))
          for columns in IVY_WIDTHS for draw in range(IVY_DRAWS)]
PIECES += [Piece(f"marsh_wall_crack_{face}_{draw}", 1, COLUMN_CELLS, 0.5, COLUMN_CELLS, False,
                 crack(base, CRACK_COURSES[draw], 1301 + 10 * index + draw))
           for index, (face, base) in enumerate((("outer", PLINTH_TOP), ("inner", SOCLE_TOP)))
           for draw in range(CRACK_DRAWS)]
