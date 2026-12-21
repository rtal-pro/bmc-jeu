"""Les fenêtres allumées des bâtiments du marais, la nuit (lot 10, D37). Pour chaque bâtiment, une image
marsh_house_<maison>_lit que le moteur pose sur la pièce fixe quand la maison allume ses lampes
(src/app/lights.js) : ses vitres peintes à la couleur de la lampe, et autour d'elles, sans couleur, le code lumière
du relief (normale x = y = -1, donc R = G = 0, et la hauteur porte la force de 0 à 255). La passe de lumière du
moteur (src/rendu/shaders.js, FS_LUMIERE) éclaire en chaud tout point qui porte ce code : le cadre et les rideaux
de la fenêtre, le mur autour, la flaque de lumière sur le sol devant les baies du rez-de-chaussée. Ce qui passe
devant la maison (un passant, une enseigne qui bat) écrit son propre relief par-dessus : la lumière ne le traverse pas.

Les vitres : pendant que la maison se dessine, chaque fenêtre (sash_window) et chaque vitrine (shopfront,
kit/marsh_house_parts.py) rend sa zone vitrée ; on y garde les points restés à la couleur du verre — le verre mêlé à
la mer qu'il reflète pour une fenêtre, au noir du fond pour une vitrine (to_ramps, kit/canvas.py) — et non ce qui est
peint par-dessus : petits bois, dentelle, tentures, étalage. Ailleurs (tabatières, impostes, oculus), le verre est
peint d'une seule rampe, ses paliers compris (to_ramp). Première version : le verre cherché à la seule couleur exacte des rampes ne
trouvait, dans les fenêtres peintes en mélange, que l'ombre du petit bois du milieu — « des barres de néon »
(relecture de Rodolphe). Les tentures et la dentelle des fenêtres allumées s'éclairent par transparence.
L'image couvre la boîte de ce qui s'allume ; son ancre est le pied de la maison, posée au même point qu'elle.
"""
from functools import lru_cache

import numpy as np
from kit import marsh_house_parts as bits
from kit.canvas import Canvas, grow, to_ramps
from kit.charter import CELL, RAMPS
from kit.marsh_house import FOOT
from pieces import Piece
from pieces.marsh_houses import PIECES as HOUSES

UNLIT = {"marsh_house_chapelle"}        # des vitraux, pas du verre clair ; son clocher ne s'éclaire pas la nuit
LIGHT_NORMAL = np.array([-1.0, -1.0, 0.0])    # le code lumière : R = G = 0 sur la planche de relief (canvas.save)
POOL_ROWS = 34                          # la flaque de lumière descend jusqu'à un peu plus d'une case devant le pied
GROUND_FLOOR = 54                       # une vitre dont le bas est à moins de 54 points du pied éclaire le sol
FAINTEST = 0.03                         # en deçà, un point ne porte pas le code (il garderait son relief à plat)


def ramp_colours(*names):
    return np.concatenate([np.asarray(RAMPS[name])[:, :3] for name in names])


def colour_key(rgb):
    rgb = np.asarray(rgb).astype(np.int64)
    return (rgb[..., 0] << 16) | (rgb[..., 1] << 8) | rgb[..., 2]


def colour_mask(rgb, colours):
    return np.isin(colour_key(rgb), colour_key(colours))


@lru_cache(maxsize=None)
def blends(first, second):
    """Toutes les couleurs que to_ramps (kit/canvas.py) peut tirer de deux rampes, quels que soient ses paliers, et
    celles des deux rampes elles-mêmes."""
    value, choice = np.meshgrid(np.linspace(0, 1, 401), np.linspace(0, 1, 41))
    colours = [to_ramps(value, [RAMPS[first], RAMPS[second]], choice, steps, substeps).reshape(-1, 3)
               for steps in range(1, 7) for substeps in range(1, 7)]
    return np.unique(np.concatenate(colours + [ramp_colours(first, second)]), axis=0)


def drawn_with_glass(house, canvas):
    """Dessine la maison et rend ses zones vitrées : celles que rendent les fenêtres et les vitrines pendant le dessin,
    avec les deux rampes dont leur verre est peint."""
    found, window, shop = [], bits.sash_window, bits.shopfront

    def window_recorded(*args, **options):
        glass = window(*args, **options)
        found.append((glass, ("glass", "sea")))
        return glass

    def shop_recorded(*args, **options):
        glass = shop(*args, **options)
        found.append((glass, ("glass", "cave_dark")))
        return glass

    bits.sash_window, bits.shopfront = window_recorded, shop_recorded
    try:
        house.draw(canvas)
    finally:
        bits.sash_window, bits.shopfront = window, shop
    return found


def blur_rows(values, sigma):
    """Flou gaussien le long des colonnes d'un tableau 1D ou 2D (axe -1)."""
    reach = max(1, int(3 * sigma))
    kernel = np.exp(-0.5 * (np.arange(-reach, reach + 1) / sigma) ** 2)
    kernel /= kernel.sum()
    padded = np.pad(values, [(0, 0)] * (values.ndim - 1) + [(reach, reach)])
    return np.apply_along_axis(lambda row: np.convolve(row, kernel, mode="valid"), -1, padded)


def blur(mask, sigma):
    return blur_rows(blur_rows(mask.astype(float), sigma).T, sigma).T


@lru_cache(maxsize=None)
def analyse(house_name):
    """Ce qui s'allume sur un bâtiment : la couleur des vitres allumées, la force du code lumière, la boîte et le pied."""
    house = next(piece for piece in HOUSES if piece.name == house_name)
    canvas = Canvas(house.cells_w, house.cells_h)
    openings = drawn_with_glass(house, canvas)
    rgb, opaque = canvas.rgba[..., :3], canvas.rgba[..., 3] > 0
    clear = colour_mask(rgb, blends("glass", "glass")) & opaque                    # tabatières, impostes, oculus
    framed = np.zeros_like(opaque)                                                 # toute la baie, rideaux compris
    for opening, ramps in openings:
        clear |= opening & colour_mask(rgb, blends(*ramps))
        framed |= opening
    glass = clear & opaque
    height, width = glass.shape
    foot = height - FOOT
    # La couleur de la lampe, égale sur toute la vitre : la nuit, la vitre ne renvoie plus le ciel ni la rue (ses reflets
    # en biais, gardés, faisaient des traits de néon) ; seule l'ombre des petits bois reste plus sombre.
    level = rgb.astype(float).mean(-1) / 255
    lit = np.asarray(RAMPS["lamp"])[np.where(level < 0.25, 2, 3)]
    # Le code lumière : plein sur la vitre ; fort sur ce qui la touche (cadre, croisillons, rideau) ; puis le mur autour.
    glow = np.zeros((height + POOL_ROWS, width))
    facade = np.minimum(0.62, 1.1 * blur(glass, 3.5))
    facade[grow(glass, 2)] = np.maximum(facade[grow(glass, 2)], 0.6)
    glow[:height] = np.where(opaque, facade, 0)
    glow[:height][framed & opaque] = np.maximum(glow[:height][framed & opaque], 0.85)   # la dentelle, les tentures
    # La flaque devant les baies du rez-de-chaussée : plus large à mesure qu'elle s'éloigne du mur, puis s'efface.
    rows = np.arange(height)[:, None]
    low = (glass & (rows > foot - GROUND_FLOOR) & (rows < foot)).any(0).astype(float)
    for depth in range(POOL_ROWS - 4):
        reach = depth / (POOL_ROWS - 4)
        strength = 0.55 * np.sin(np.pi * min(1.0, 0.15 + reach)) ** 1.3
        row = foot + 2 + depth
        glow[row] = np.maximum(glow[row], strength * np.minimum(1, 1.25 * blur_rows(low, 3 + 7 * reach)))
    glow[:height][glass] = 1.0
    used = glow >= FAINTEST
    ys, xs = np.nonzero(used)
    box = (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))
    padded_glass = np.zeros_like(used)
    padded_glass[:height] = glass
    padded_lit = np.zeros((height + POOL_ROWS, width, 3), np.uint8)
    padded_lit[:height] = lit
    x0, y0, x1, y1 = box
    crop = (slice(y0, y1 + 1), slice(x0, x1 + 1))
    return padded_glass[crop], padded_lit[crop], glow[crop] * used[crop], box, foot


def lit_piece(house):
    glass, lit, glow, (x0, y0, x1, y1), foot = analyse(house.name)

    def draw(canvas):
        canvas.rgba[glass, :3] = lit[glass]
        canvas.rgba[glass, 3] = 255
        marked = glow > 0
        canvas.normal[marked] = LIGHT_NORMAL
        canvas.height[marked] = np.clip(np.round(glow[marked] * 255), 1, 255)
        canvas.relief[marked] = True
    return Piece(f"{house.name}_lit", (x1 - x0 + 1) / CELL, (y1 - y0 + 1) / CELL, -x0 / CELL, (foot - y0) / CELL, False, draw)


PIECES = [lit_piece(house) for house in HOUSES if house.name not in UNLIT]
