"""La petite faune du marais (lot 8) : les images d'animation des bêtes que le moteur fait vivre au-dessus de l'eau et
des prés — les libellules (l'anax empereur, bleu ; le sympétrum, rouge), les papillons (la piéride, le citron, le paon
du jour), les canards qui nagent (le colvert et sa cane) et le gardon qui saute. Ce ne sont pas des objets posés au
sol : le moteur les déplace et alterne leurs images. Chaque bête regarde l'est ; il la retourne en miroir pour l'ouest.

Redessinées dans le style des bestioles de combat (D57) : des corps ronds, de grosses ailes, des aplats francs, un cerne.
Le gabarit point par point du début (Ink, stamp) sert encore aux pigeons de pieces/marsh_house_moves.py.
"""
from typing import NamedTuple, Optional

import numpy as np
from kit.canvas import CELL, outline
from kit.charter import VIVID
from kit.strokes import ellipse
from kit.vivid import blob, ribbon
from pieces import Piece
from pieces.marsh_objects_vivid_gear import DRAKE, HEN, duck

UP = np.array([0.0, 0.0, 1.0])
FLIGHT = 16                                   # la hauteur de vol d'un insecte, en points (une demi-case)
DUCK_WATER = 20                               # la ligne d'eau d'un canard, en points depuis le haut de l'image
FISH_WATER = 56                               # le point d'eau d'où sort le gardon (ancre 1,75 case)
WHITE, STEEL, INK, GOLD, RED, BLUE, LIME, ORANGE, BROWN = (VIVID[name] for name in (
    "white", "steel", "ink", "gold", "red", "blue", "lime", "orange", "brown"))
FOAM = (200, 244, 244)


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


def in_flight(canvas):
    """Le cerne d'une bête en l'air, sa hauteur."""
    outline(canvas, canvas.rgba[..., 3] > 0)
    canvas.height[canvas.rgba[..., 3] > 0] = FLIGHT


# ---------------------------------------------------------------- les insectes, vus d'en haut, la tête à l'est

def dragonfly(tail, chest, reach, beating):
    """Une libellule : quatre longues ailes bleu pâle (repliées vers l'arrière quand elles battent), un corps annelé, deux
    gros yeux."""
    def draw(canvas):
        for side in (-1, 1):
            for base, tip in ((17, -3 if beating else 1), (20, 0 if beating else 5)):
                ribbon(canvas, 24, (base, 16), (base + tip * 0.4, 16 + side * reach * 0.5), (base + tip, 16 + side * reach * (0.7 if beating else 1)), 4.6, STEEL, 0.78)
        ribbon(canvas, 24, (19, 16), (12, 16), (5, 16), 3.4, tail, 0.6, "stem")
        canvas.paint((canvas.ys >= 14) & (canvas.ys < 18) & np.isin(canvas.xs, (8, 12)) & (canvas.rgba[..., 3] > 0), tail[1])
        blob(canvas, 24, 19.6, 16, 3.4, 2.8, chest, 0.62)
        for side in (-1, 1):
            blob(canvas, 24, 23.6, 16 + side * 1.6, 1.9, 1.7, chest, 0.8)
        in_flight(canvas)
    return draw


def butterfly(wing, tip, spot, closed):
    """Un papillon : quatre grosses ailes rondes à bord foncé et à taches ; fermées, une seule voile dressée."""
    def draw(canvas):
        if closed:
            ribbon(canvas, 24, (16, 19), (11, 14), (12, 7), 9, tip, 0.5)
            blob(canvas, 24, 14.4, 14, 4, 4.8, wing, 0.62, -0.3)
            canvas.paint(ellipse(canvas, 13.6, 12.6, 1.2, 1.2)[0], spot)
        else:
            for side in (-1, 1):
                blob(canvas, 24, 12.6, 16 + side * 4, 3.8, 3.4, wing, 0.52)
                blob(canvas, 24, 18.4, 16 + side * 5.4, 4.4, 4.6, tip, 0.5, side * 0.5)
                blob(canvas, 24, 17.4, 16 + side * 4.6, 3.6, 3.6, wing, 0.64, side * 0.5, line=False)
                canvas.paint(ellipse(canvas, 18, 16 + side * 5.2, 1.2, 1.2)[0], spot)
                canvas.paint(ellipse(canvas, 12.4, 16 + side * 4.4, 0.8, 0.8)[0], spot)
        ribbon(canvas, 24, (10.6, 16 + 2 * closed), (16, 16 + 2 * closed), (22, 16 + closed), 2.4, INK, 0.6, "stem")
        for side in (-1, 1):                                                       # les antennes
            canvas.paint(ellipse(canvas, 23.6, 16 + closed + side * 2, 0.8, 0.8)[0], INK[1])
        in_flight(canvas)
    return draw


# ---------------------------------------------------------------- les canards et le gardon

def swimming(coat, dipped):
    """Un canard qui nage : enfoncé d'un point une image sur deux, son sillage clair."""
    def draw(canvas):
        duck(canvas, DUCK_WATER, 15, 16 + dipped, 1, coat)
        outline(canvas, canvas.rgba[..., 3] > 0)
        canvas.rgba[canvas.ys > DUCK_WATER] = 0
        for x, y, reach in ((15, DUCK_WATER + 1, 10), (13 - dipped, DUCK_WATER + 3, 6), (4 + dipped, DUCK_WATER - 1, 2)):
            wake = (np.abs(canvas.xs - x) <= reach) & (canvas.ys == y) & (canvas.rgba[..., 3] == 0)
            canvas.rgba[wake] = (*FOAM, 210)
    return draw


def water_ring(canvas, reach, thick=1.3):
    ring = ellipse(canvas, 16, FISH_WATER, reach, reach * 0.32)[0] & ~ellipse(canvas, 16, FISH_WATER, reach - thick, reach * 0.32 - 1)[0] & (canvas.rgba[..., 3] == 0)
    canvas.rgba[ring] = (*FOAM, 200)


def fish(canvas, tail, bend, head):
    """Un gardon le long d'une courbe : un corps argenté rebondi, le dos bleu, la queue et les nageoires rouges, l'œil d'or."""
    way = np.arctan2(bend[1] - tail[1], bend[0] - tail[0])
    for side in (-0.6, 0.6):
        ribbon(canvas, FISH_WATER, tail, (tail[0] - np.cos(way + side) * 2.4, tail[1] - np.sin(way + side) * 2.4),
               (tail[0] - np.cos(way + side) * 5, tail[1] - np.sin(way + side) * 5), 3.4, RED, 0.55)
    blob(canvas, FISH_WATER, bend[0], (bend[1] * 2 + tail[1] + head[1]) / 4 - 2.4, 2.6, 2, RED, 0.6)
    ribbon(canvas, FISH_WATER, tail, bend, head, 7.6, STEEL, 0.62)
    ribbon(canvas, FISH_WATER, (tail[0], tail[1] - 1), (bend[0], bend[1] - 2), (head[0] - 1, head[1] - 1), 2.8, BLUE, 0.5, line=False)
    look = np.arctan2(head[1] - bend[1], head[0] - bend[0])
    eye_x, eye_y = head[0] - np.cos(look) * 3, head[1] - np.sin(look) * 3
    canvas.paint(ellipse(canvas, eye_x, eye_y, 1.4, 1.4)[0], GOLD[3])
    canvas.paint(ellipse(canvas, eye_x, eye_y, 0.7, 0.7)[0], INK[0])


def fish_jump(frame):
    """Le saut, en quatre images : la tête sort, l'arc en l'air, la plongée, la gerbe."""
    def draw(canvas):
        if frame == 0:
            fish(canvas, (13, 62), (14, 54), (18, 45))
        elif frame == 1:
            fish(canvas, (8, 40), (16, 27), (25, 38))
        elif frame == 2:
            fish(canvas, (13, 41), (17, 46), (20, 60))
        outline(canvas, canvas.rgba[..., 3] > 0)
        if frame != 1:
            canvas.rgba[canvas.ys >= FISH_WATER] = 0
        crowns = {0: ((-6, 4), (6, 5)), 1: ((-3, 10), (0, 5)), 2: ((-5, 5), (9, 6)), 3: ((-9, 6), (-5, 11), (0, 14), (5, 11), (9, 6))}[frame]
        drops = np.zeros(canvas.xs.shape, bool)
        for x, up in crowns:                                                       # les gouttes
            blob(canvas, FISH_WATER, 16 + x, FISH_WATER - up, 1.7, 2.1, BLUE, 0.85, contrast=0.3)
            drops |= ellipse(canvas, 16 + x, FISH_WATER - up, 1.7, 2.1)[0]
        if frame == 3:
            for x, reach in ((-4, 6), (4, 6), (0, 9)):
                ribbon(canvas, FISH_WATER, (16 + x * 0.6, FISH_WATER), (16 + x, FISH_WATER - 3), (16 + x * 1.5, FISH_WATER - reach), 3.6, WHITE, 0.7)
                drops |= ellipse(canvas, 16 + x, FISH_WATER - 3, 3, 4)[0] & (canvas.rgba[..., 3] == 255)
        outline(canvas, drops, (0.35, 0.5, 0.7))
        water_ring(canvas, (7, 9, 10, 13)[frame])
    return draw


PIECES = [
    *[Piece(f"marsh_dragonfly_{name}_{index}", 1, 1, 0.5, 0.5, False, dragonfly(tail, chest, reach, bool(index)))
      for name, tail, chest, reach in (("blue", BLUE, LIME, 11), ("red", RED, ORANGE, 9.5)) for index in (0, 1)],
    *[Piece(f"marsh_butterfly_{name}_{index}", 1, 1, 0.5, 0.5, False, butterfly(wing, tip, spot, bool(index)))
      for name, wing, tip, spot in (("white", WHITE, INK, INK[1]), ("yellow", GOLD, ORANGE, RED[2]), ("peacock", RED, BROWN, BLUE[3])) for index in (0, 1)],
    *[Piece(f"marsh_duck_{name}_{index}", 1, 1, 0.5, DUCK_WATER / CELL, False, swimming(coat, index)) for name, coat in (("drake", DRAKE), ("hen", HEN)) for index in (0, 1)],
    *[Piece(f"marsh_fish_jump_{frame}", 1, 2, 0.5, FISH_WATER / CELL, False, fish_jump(frame)) for frame in range(4)],
]
