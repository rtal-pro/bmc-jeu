"""Les sols peints d'un jeu de tuiles (D12, D15) : 18 carreaux par matériau (30 avec les coins, 80 avec les coins
sur les bords, voir art/piece_index.py), que le moteur pose en grille décalée (src/rendu/pose.js) comme ses
propres terrains.

- Masque à 4 coins : bit 1 en haut à gauche, 2 en haut à droite, 4 en bas à gauche, 8 en bas à droite.
- Le carreau plein (15) a quatre variantes : 15, 15b, 15c, 15d.

Deux carreaux qui se touchent ont les mêmes coins le long de leur bord commun. Tout ce qui décide de ce bord
n'en dépend que : le poids des coins et un bruit périodique sur la case (la colonne 0 d'un carreau prolonge la
colonne 31 de son voisin de gauche).
"""
import numpy as np
from kit.canvas import Canvas, fbm, noise_2d
from kit.charter import CELL
from piece_index import PLAIN_DRAWS, terrain_tile_names
from pieces import Piece

EDGE = 0.5                          # poids des coins au-delà duquel le point est sur le matériau
FULL = 15


def corner_weight(canvas, mask, roughness=0.15, seed=41, shift_y=0):
    """Poids des coins sur le matériau en chaque point, et sur le bord gauche (= droit du voisin) et droit.
    `shift_y` lit le poids `shift_y` points plus haut (l'ombre que porte un bord sur ce qui est en dessous) :
    au-delà du haut du carreau, c'est le poids de son bord haut, celui que partage le carreau du dessus."""
    tile_x = (canvas.xs + 0.5) / CELL                                   # de 0 à 1 dans le carreau
    tile_y = np.clip((canvas.ys + 0.5 - shift_y) / CELL, 0, 1)
    top_left, top_right, bottom_left, bottom_right = (1.0 if mask & bit else 0.0 for bit in (1, 2, 4, 8))
    noise = (np.roll(noise_2d(canvas, 8, 8, seed), shift_y, axis=0) - 0.5) * 2 * roughness
    inside = (top_left * (1 - tile_x) * (1 - tile_y) + top_right * tile_x * (1 - tile_y) + bottom_left * (1 - tile_x) * tile_y
              + bottom_right * tile_x * tile_y + noise)
    left_edge = top_left * (1 - tile_y) + bottom_left * tile_y + noise[:, :1]
    right_edge = top_right * (1 - tile_y) + bottom_right * tile_y + noise[:, :1]
    return inside, left_edge, right_edge


PARITY_FRAME = 3                    # les deux parités d'un plein ont ce cadre en commun, en points (D20)


def terrain_pieces(name, draw_tile, corners=False, edges=False, details=None, composite=None, mood_of=None):
    """Les carreaux d'un sol peint. `draw_tile(canvas, mask, variant)` peint un carreau ; pour un sol simple,
    variant va de 0 (15) à 3 (15d) ; pour un sol à coins, variant est la matière (0 ou 1) et les carreaux
    « masque_matières » sont faits par corner_tile (art/piece_index.py). Avec `details(canvas, labels, parity)`, le
    sol est à parité (D20) : un plein 15_k_p est le plein à coins 15_k, puis ses détails, au cœur du carreau.
    `composite(canvas, mask, labels, draw_tile)` remplace corner_tile pour mêler les deux matières (un pavage les mêle
    pavé par pavé, jamais au milieu d'un pavé). `mood_of` fait du sol une humeur (D20) de ce sol de base : c'est la
    seule écriture de cette relation, l'index la porte au moteur et au générateur (« humeurDe »)."""
    composite = composite or corner_tile
    pieces = []
    parity = PLAIN_DRAWS if details is not None else False
    for name_with_suffix in terrain_tile_names(name, corners, edges, parity):
        suffix = name_with_suffix[len(name) + 1:]
        if suffix.count("_") == 2:                                    # « 15_4_1 » : matières 4, parité 1 (et tirage, D20)
            _, labels, side = (int(part) for part in suffix.split("_"))
            draw = lambda canvas, labels=labels, side=side: parity_tile(canvas, labels, side, draw_tile, details, composite)
        elif "_" in suffix:                                                             # « 12_4 » : masque 12, matières 4
            mask, labels = (int(part) for part in suffix.split("_"))
            draw = lambda canvas, mask=mask, labels=labels: composite(canvas, mask, labels, draw_tile)
        else:
            mask, variant = int(suffix.rstrip("bcd")), "bcd".find(suffix[-1]) + 1      # « 15c » : masque 15, variante 2
            draw = lambda canvas, mask=mask, variant=variant: draw_tile(canvas, mask, variant)
        pieces.append(Piece(name_with_suffix, 1, 1, 0, 0, True, draw, terrain=name, terrain_corners=corners,
                            terrain_edges=edges, terrain_parity=bool(parity), terrain_mood_of=mood_of))
    return pieces


def parity_tile(canvas, labels, side, draw_tile, details, composite=None):
    """Un plein à parité (D20) : le plein à coins, puis les détails de (labels, side), coupés hors du cœur du
    carreau pour que les deux parités gardent le même cadre."""
    (composite or corner_tile)(canvas, FULL, labels, draw_tile)
    frame = (canvas.rgba.copy(), canvas.normal.copy(), canvas.height.copy(), canvas.relief.copy())
    details(canvas, labels, side)
    edge = np.ones((CELL, CELL), bool)
    edge[PARITY_FRAME:-PARITY_FRAME, PARITY_FRAME:-PARITY_FRAME] = False
    for layer, kept in zip((canvas.rgba, canvas.normal, canvas.height, canvas.relief), frame):
        layer[edge] = kept[edge]


def border_fade(canvas, width=3):
    """De 0 sur la jointure du carreau à 1 à `width` points d'elle : un bord brouillé par un bruit propre au carreau
    s'éteint près de la jointure, et le voisin, de l'autre côté, tombe pareil (test_painted_ground_edges_meet)."""
    to_border = np.minimum(np.minimum(canvas.xs + 0.5, CELL - canvas.xs - 0.5), np.minimum(canvas.ys + 0.5, CELL - canvas.ys - 0.5))
    return np.clip((to_border - 0.5) / width, 0, 1)


def mood_cover(canvas, inside, seed, spread=0.17, floor=EDGE):
    """Les points d'une humeur (D20) : là où le poids des coins passe un seuil brouillé point par point, sans liseré
    ni ombre. Posée sur son sol de base, elle s'y fond au lieu d'y faire une marche. `inside` est le poids des coins
    de son sol de base (même graine) et `floor` le seuil où ce sol s'arrête : le seuil de l'humeur ne descend jamais
    sous lui, elle ne déborde pas sur le sol voisin (test_moods_stay_inside_their_base) ; il ne monte pas au-delà de
    floor + 2 × spread (0,84 pour la prairie), sous le poids d'un plein (1 ± 0,1) : un plein d'humeur n'a pas de trou."""
    return inside > floor + border_fade(canvas) * spread * 2 * noise_2d(canvas, 1, 1, seed)


def interior_points(seed, count, margin=PARITY_FRAME + 2):
    """Des points au cœur du carreau, pour les détails d'un plein à parité (D20)."""
    rng = np.random.default_rng(seed)
    return [(int(rng.integers(margin, CELL - margin)), int(rng.integers(margin, CELL - margin))) for _ in range(count)]


CORNER_JITTER_SEED = 47


def corner_tile(canvas, mask, labels, draw_tile):
    """Un carreau d'un sol à coins : la matière 1 autour des coins dont le bit est dans `labels`, la matière 0
    ailleurs, avec une frontière irrégulière. Sur un bord, seuls comptent les deux coins de ce bord, et la
    frontière est un bruit replié sur le carreau : deux carreaux voisins y peignent la même chose."""
    draw_tile(canvas, mask, 0)
    if not labels:
        return
    other = Canvas(1, 1)
    draw_tile(other, mask, 1)
    tile_x, tile_y = (canvas.xs + 0.5) / CELL, (canvas.ys + 0.5) / CELL
    top_left, top_right, bottom_left, bottom_right = (1.0 if labels & bit else 0.0 for bit in (1, 2, 4, 8))
    weight = (top_left * (1 - tile_x) * (1 - tile_y) + top_right * tile_x * (1 - tile_y) + bottom_left * (1 - tile_x) * tile_y
              + bottom_right * tile_x * tile_y)
    # La frontière ondule fort (jusqu'à presque une demi-case) sans jamais franchir 0,5 : sur un bord dont les deux
    # coins sont en matière 0, elle n'y fait pas entrer la 1 (le carreau de bord voisin est tout en 0).
    jitter = np.clip(1.6 * (fbm(canvas, 8, 8, CORNER_JITTER_SEED) - 0.5) + 0.1 * (canvas.dither - 0.5), -0.48, 0.48)
    chosen = weight + jitter > 0.5
    canvas.rgba[chosen] = other.rgba[chosen]
    canvas.normal[chosen] = other.normal[chosen]
    canvas.height[chosen] = other.height[chosen]
    canvas.relief[chosen] = other.relief[chosen]


def wrapped_offset(canvas, x, y, period_x=CELL, period_y=CELL):
    """L'écart de chaque point à (x, y), replié sur la période du carreau : un détail posé près d'un bord
    déborde sur le bord opposé, et le carreau se raccorde à lui-même. Une période None ne replie pas."""
    dx, dy = canvas.xs + 0.5 - x, canvas.ys + 0.5 - y
    if period_x:
        dx = (dx + period_x / 2) % period_x - period_x / 2
    if period_y:
        dy = (dy + period_y / 2) % period_y - period_y / 2
    return dx, dy


def edge_direction(canvas, mask):
    """Le sens dans lequel le matériau augmente, en chaque point (sans le bruit) : gy > 0, il est en dessous (le
    bord haut du matériau) ; gy < 0, au-dessus (son bord bas, son pied) ; gx de même de gauche à droite."""
    tile_x, tile_y = (canvas.xs + 0.5) / CELL, (canvas.ys + 0.5) / CELL
    top_left, top_right, bottom_left, bottom_right = (1.0 if mask & bit else 0.0 for bit in (1, 2, 4, 8))
    gx = (top_right - top_left) * (1 - tile_y) + (bottom_right - bottom_left) * tile_y
    gy = (bottom_left - top_left) * (1 - tile_x) + (bottom_right - top_right) * tile_x
    return gx, gy


def stamp(canvas, x, y, offsets):
    """Les points d'un petit motif posé en (x, y), replié sur le carreau : {(dx, dy): masque}. Un motif posé
    au même endroit sur tous les carreaux d'un sol se raccorde d'un carreau à l'autre."""
    xs, ys = canvas.xs.astype(int), canvas.ys.astype(int)
    return {(dx, dy): ((xs - int(x) - dx) % CELL == 0) & ((ys - int(y) - dy) % CELL == 0) for dx, dy in offsets}


def periodic_gradient(field):
    """Les pentes d'un champ périodique sur le carreau (différences centrées, repliées) : dx, dy."""
    return (np.roll(field, -1, 1) - np.roll(field, 1, 1)) / 2, (np.roll(field, -1, 0) - np.roll(field, 1, 0)) / 2


def bump_normal(height, strength):
    """La normale d'une surface presque plate dont `height` est la bosse, repliée sur le carreau."""
    dx, dy = periodic_gradient(height)
    normal = np.stack([-dx * strength, -dy * strength, np.ones_like(height)], -1)
    return normal / np.linalg.norm(normal, axis=-1, keepdims=True)


def varied(canvas, field, seed, variant):
    """Le champ (field(seed) → tableau) de la matière ou de la variante `variant` : chacune a ses graines."""
    return field(seed + 1000 * variant)


def varied_points(seed, count, variant):
    """Des points posés sur le carreau, propres à la matière ou à la variante (repliés par stamp, ils se
    raccordent d'un carreau de cette matière à l'autre)."""
    rng = np.random.default_rng(seed + 1000 * variant)
    return [(int(rng.integers(0, CELL)), int(rng.integers(0, CELL))) for _ in range(count)]
