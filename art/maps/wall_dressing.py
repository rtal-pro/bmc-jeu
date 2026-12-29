"""L'habillage des faces de l'enceinte (D29, tâche 40 : « plus de lierre, des fissures ») : les nappes de lierre et les
fissures (art/pieces/marsh_wall_dressing.py), posées sur la case devant une colonne de courtine — le fossé ou le talus —,
leur pied au pied de la face (leur `pos`, levels/marsh/tileset.js), dessinées juste après elle.

Une face est une suite de colonnes de courtine voisines sur un rang, hors des abords d'une porte (GATE_MARGIN
colonnes de part et d'autre de son passage) et des colonnes dont la case de devant n'est pas libre. Sur chaque face,
une fissure toutes les 6 à 10 colonnes (CRACK_EVERY), jamais à moins de 6 de la dernière du rang ; puis, d'ouest en
est, des nappes de 1 à 3 colonnes séparées par un vide tiré, d'une colonne au moins, dont la moyenne laisse au lierre
la part IVY_SHARE de la face ; une nappe qui tomberait sur une fissure attend la colonne suivante. Une pièce ne change pas le type de sa case : « _eau »
(eau calme) sur l'eau du fossé, « _sol » sur la terre ; la fissure de la face du fossé suit l'appareil de la courtine,
celle de la ville le sien (marsh_wall_crack_eau, marsh_wall_crack_sol).
"""
import numpy as np

from terrain import WALKABLE, WATER

GATE_MARGIN = 2                      # pas d'habillage à moins de 2 colonnes du passage d'une porte
CRACK_EVERY = (6, 10)                # une fissure toutes les 6 à 10 colonnes d'une face
IVY_SHARE = 0.6                      # la part d'une face libre sous le lierre, avant les fissures et les bouts : 26,9 %
                                     # de toutes les colonnes de courtine (mesuré ; le test veut de 25 à 40 %), dont un
                                     # tiers n'a pas sa case de devant libre ; plafonne au-delà (0,65 : 29,2 %, avant
                                     # l'écart minimal des fissures d'un rang)
IVY_WIDTHS = (1, 2, 2, 3)            # la largeur d'une nappe, en colonnes, tirée dans cette liste
SEED = 4051


def family(zone, blocked, names, cell_x, cell_y):
    """« eau » ou « sol » pour une case de devant libre (sans décor ni blocage), None sinon."""
    if names[cell_y, cell_x] or blocked[cell_y, cell_x]:
        return None
    if zone[cell_y, cell_x] == WATER:
        return "eau"
    return "sol" if zone[cell_y, cell_x] in WALKABLE else None


def faces(front, zone, blocked, names):
    """Les faces à habiller : (rang du pied, première colonne, dernière colonne, famille de chaque colonne)."""
    columns = {cell for cell, motif in front.decor.items() if motif.startswith("marsh_curtain_")}
    near_gate = {(x, row) for x, row in columns for x0, y0, x1, y1, _ in front.passages
                 if y0 <= row and row - 1 <= y1 and x0 - GATE_MARGIN <= x <= x1 + GATE_MARGIN}
    kinds = {(x, row): family(zone, blocked, names, x, row + 1) for x, row in columns - near_gate}
    usable = {cell for cell, kind in kinds.items() if kind}
    found = []
    for x, row in sorted(usable, key=lambda cell: (cell[1], cell[0])):
        if (x - 1, row) in usable:
            continue
        end = x
        while (end + 1, row) in usable:
            end += 1
        found.append((row, x, end, {column: kinds[(column, row)] for column in range(x, end + 1)}))
    return found


def lay(names, front, zone, blocked):
    """Pose l'habillage dans la couche de décors (D22), après le front (ramparts.lay). Rend {(x, y): motif}."""
    rng = np.random.default_rng(SEED)
    laid, last_crack = {}, {}                       # la dernière fissure de chaque rang : une face coupée en deux
    for row, first, last, kinds in faces(front, zone, blocked, names):     # ne rapproche pas ses fissures
        crack = max(first + int(rng.integers(0, CRACK_EVERY[0])), last_crack.get(row, -CRACK_EVERY[0]) + CRACK_EVERY[0])
        cracks = []
        while crack <= last:
            cracks.append(crack)
            crack += int(rng.integers(CRACK_EVERY[0], CRACK_EVERY[1] + 1))
        last_crack[row] = cracks[-1] if cracks else last_crack.get(row, -CRACK_EVERY[0])
        start = first + int(rng.integers(0, 3))
        while start <= last:
            width = int(rng.choice(IVY_WIDTHS))
            if start + width - 1 > last or any(column in cracks for column in range(start, start + width)):
                start += 1
                continue
            laid[(start, row + 1)] = f"marsh_wall_ivy_{width}_{kinds[start]}"
            gap = round(2 * width * (1 - IVY_SHARE) / IVY_SHARE)      # un vide moyen de width × (1 − part) / part
            start += width + int(rng.integers(1, max(gap, 1) + 1))
        for column in cracks:
            laid[(column, row + 1)] = f"marsh_wall_crack_{kinds[column]}"
    for (cell_x, cell_y), motif in laid.items():
        names[cell_y, cell_x] = motif
    return laid
