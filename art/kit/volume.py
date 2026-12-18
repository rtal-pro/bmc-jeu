"""Un volume vu de trois quarts (lot 5, D25) : les tours, les portes, tout ce qui a une hauteur par point du sol.

La vue de la charte : un point du monde (x est, y sud, z ciel, en points) se peint au point (x, y - z) de la toile.
Le sol garde ses proportions ; ce qui monte se décale vers le haut de l'image. Le volume est donné par sa hauteur
au-dessus de chaque point du sol, `height_at(x, y)`, 0 là où il n'y a rien ; et, s'il ne touche pas le sol partout,
par le dessous de sa masse, `floor_at(x, y)` (une voûte, un toit qui déborde du mur).

Pour un point de la toile, les points du monde qui s'y peignent sont (x, y + z, z) ; celui qu'on voit est le plus
haut qui est dans le volume (z ≤ hauteur), car c'est le plus proche de l'œil. On descend z pas à pas : le premier
point plein rencontré est le dessus du volume s'il affleure sa hauteur, sinon une face verticale tournée vers le sud.
"""
from typing import NamedTuple
import numpy as np

STEP = 0.5                      # le pas de la descente, en points
SIDE_PROBE = 1.5                # l'écart, en points, pour lire de quel côté une face donne
MAX_SLOPE = 3.0                 # au-delà (en points de hauteur par point), ce n'est plus une pente mais une arête


class Hit(NamedTuple):
    solid: np.ndarray           # le point de la toile montre le volume
    top: np.ndarray             # …son dessus
    side: np.ndarray            # …une de ses faces verticales
    x: np.ndarray               # le point vu, dans le monde (points)
    y: np.ndarray
    z: np.ndarray
    normal: np.ndarray          # sa normale (x est, y sud, z ciel), unitaire


def march(canvas, height_at, top_height, floor_at=None):
    """Lance un rayon par point de la toile dans le volume `height_at` (dessous : `floor_at`, le sol par défaut),
    haut de `top_height` points au plus ; rend ce que chaque point voit (Hit)."""
    sx, sy = canvas.xs, canvas.ys
    floor_at = floor_at or (lambda world_x, world_y: np.zeros(np.shape(world_x)))
    solid = np.zeros(sx.shape, bool)
    top = np.zeros(sx.shape, bool)
    found_z = np.zeros(sx.shape)
    for z in np.arange(np.ceil(top_height / STEP) * STEP, -STEP / 2, -STEP):
        heights = height_at(sx, sy + z)
        fresh = ~solid & (heights > 0) & (heights >= z) & (floor_at(sx, sy + z) <= z)
        top |= fresh & (heights - z < STEP)
        found_z[fresh] = z
        solid |= fresh
    world_x, world_y = sx, sy + found_z
    normal = np.zeros(sx.shape + (3,))
    normal[..., 2] = 1.0
    # Le dessus : la pente de la hauteur (un toit). Une face : le côté où le volume s'arrête, à la hauteur vue.
    centre = height_at(world_x, world_y)

    def beside(dx, dy):                  # la hauteur voisine, ou celle du point si le volume s'arrête là (une arête)
        around = height_at(world_x + dx, world_y + dy)
        return np.where((around > 0) & (np.abs(around - centre) <= MAX_SLOPE), around, centre)

    slope_x = (beside(1, 0) - beside(-1, 0)) / 2
    slope_y = (beside(0, 1) - beside(0, -1)) / 2
    flat = np.stack([-slope_x, -slope_y, np.ones(sx.shape)], axis=-1)
    full = lambda dx, dy: ((height_at(world_x + dx, world_y + dy) >= found_z)
                           & (floor_at(world_x + dx, world_y + dy) <= found_z)).astype(float)
    facing = np.stack([full(-SIDE_PROBE, 0) - full(SIDE_PROBE, 0), full(0, -SIDE_PROBE) - full(0, SIDE_PROBE),
                       np.zeros(sx.shape)], axis=-1)
    facing[(np.abs(facing).sum(-1) == 0)] = (0, 1, 0)            # une arête : vue de face
    side = solid & ~top
    normal[top] = flat[top]
    normal[side] = facing[side]
    normal /= np.linalg.norm(normal, axis=-1, keepdims=True)
    return Hit(solid, top & solid, side, world_x, world_y, found_z, normal)
