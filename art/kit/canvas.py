"""La toile d'une pièce et les outils de dessin repris des essais de finesse (essais/finesse/).
Une toile porte la couleur (rgba), et le relief (normale, hauteur, masque) qui servira aux variations de
lumière (D11). Tous les outils prennent la toile en argument : aucune variable globale.
"""
import pathlib
import numpy as np
from PIL import Image
from .charter import BAYER, CELL, LIGHT, OUTLINE_FACTOR, RAMP_SUBSTEPS, SHADOW_FACTOR


class Canvas:
    def __init__(self, width_cells, height_cells):
        self.width_px, self.height_px = round(width_cells * CELL), round(height_cells * CELL)
        self.rgba = np.zeros((self.height_px, self.width_px, 4), np.uint8)
        self.normal = np.zeros((self.height_px, self.width_px, 3))
        self.normal[..., 2] = 1.0
        self.height = np.zeros((self.height_px, self.width_px))
        self.relief = np.zeros((self.height_px, self.width_px), bool)
        self.occupied = np.zeros((self.height_px, self.width_px), bool)
        self.ys, self.xs = np.mgrid[0:self.height_px, 0:self.width_px].astype(float)
        self.dither = BAYER[self.ys.astype(int) % 4, self.xs.astype(int) % 4]

    @property
    def rgb(self):
        return self.rgba[..., :3]

    def paint(self, mask, colours, normal=None, height=None):
        """Peint `colours` (une couleur, ou une image de couleurs) là où `mask` est vrai ; rend le point opaque."""
        colours = np.asarray(colours, np.uint8)
        self.rgba[mask, :3] = colours if colours.ndim == 1 else colours[mask]
        self.rgba[mask, 3] = 255
        if normal is not None:
            normal = np.asarray(normal, float)
            self.normal[mask] = normal if normal.ndim == 1 else normal[mask]
            self.relief[mask] = True
        if height is not None:
            self.height[mask] = height if np.ndim(height) == 0 else height[mask]
            self.relief[mask] = True

    def save(self, name, out_dir):
        """Écrit <name>.png (la couleur) et <name>.relief.png (R, G : normale x, y de [-1, 1] vers [0, 255] ;
        B : hauteur en points ; A : 255 là où le point a un relief)."""
        too_high = self.relief & (self.height > 255)
        if too_high.any():
            raise ValueError(f"{name} : hauteur de {self.height[too_high].max():.0f} points, au-delà des 255 que porte le relief")
        out_dir = pathlib.Path(out_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        colour_path, relief_path = out_dir / f"{name}.png", out_dir / f"{name}.relief.png"
        Image.fromarray(self.rgba, "RGBA").save(colour_path, optimize=True)
        relief = np.zeros((self.height_px, self.width_px, 4), np.uint8)
        relief[..., 0] = np.clip(np.round((self.normal[..., 0] + 1) / 2 * 255), 0, 255)
        relief[..., 1] = np.clip(np.round((self.normal[..., 1] + 1) / 2 * 255), 0, 255)
        relief[..., 2] = np.clip(np.round(self.height), 0, 255)
        relief[..., 3] = np.where(self.relief, 255, 0)
        Image.fromarray(relief, "RGBA").save(relief_path, optimize=True)
        return colour_path, relief_path


def noise_2d(canvas, scale_x, scale_y, seed, drift=False):
    """Bruit lissé de valeur, périodique sur la toile : un carreau qui le porte se raccorde à lui-même.

    drift : la grille du bruit est décalée par la graine. Sans lui, sa pente s'annule toujours sur les mêmes lignes
    du carreau, et la lumière d'un sol y dessine des bandes plates qui reviennent à chaque case (17/12)."""
    cells_x, cells_y = max(1, round(canvas.width_px / scale_x)), max(1, round(canvas.height_px / scale_y))
    rng = np.random.default_rng(seed)
    lattice = rng.random((cells_y, cells_x))
    offset_x, offset_y = rng.random(2) if drift else (0.0, 0.0)
    fx, fy = canvas.xs * cells_x / canvas.width_px + offset_x, canvas.ys * cells_y / canvas.height_px + offset_y
    ix, iy = np.floor(fx).astype(int), np.floor(fy).astype(int)
    tx, ty = fx - ix, fy - iy
    tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
    x0, x1, y0, y1 = ix % cells_x, (ix + 1) % cells_x, iy % cells_y, (iy + 1) % cells_y
    top_left, top_right, bottom_left, bottom_right = lattice[y0, x0], lattice[y0, x1], lattice[y1, x0], lattice[y1, x1]
    return top_left + (top_right - top_left) * tx + (bottom_left - top_left) * ty + (top_left - top_right - bottom_left + bottom_right) * tx * ty


def fbm(canvas, scale_x, scale_y, seed, octaves=4, drift=False):
    total, amp, norm = 0, 1.0, 0
    for octave in range(octaves):
        total = total + amp * noise_2d(canvas, scale_x / 2 ** octave, scale_y / 2 ** octave, seed + octave, drift)
        norm += amp
        amp *= 0.5
    return total / norm


def shade(nx, ny, nz):
    """Éclairement d'une normale (pas forcément unitaire) par la lumière de la charte, de 0 à 1."""
    length = np.sqrt(nx * nx + ny * ny + nz * nz)
    return np.clip((nx * LIGHT[0] + ny * LIGHT[1] + nz * LIGHT[2]) / length, 0, 1)


def to_ramp(value, colours, substeps=RAMP_SUBSTEPS):
    """Une valeur de 0 (ombre) à 1 (lumière) vers la rampe : le ton le plus proche parmi ceux de la rampe et les
    substeps - 1 tons mêlés entre deux tons voisins (D14). Un sol calme en prend plus (un dégradé plus fin)."""
    last = len(colours) - 1
    position = np.round(np.clip(value, 0, 1) * last * substeps) / substeps
    darker = np.minimum(np.floor(position), last).astype(int)
    lighter = np.minimum(darker + 1, last)
    mix = (position - darker)[..., None]
    colours = colours.astype(float)
    return np.round(colours[darker] * (1 - mix) + colours[lighter] * mix).astype(np.uint8)


def to_ramps(value, ramps, choice, steps=3, substeps=RAMP_SUBSTEPS):
    """Comme to_ramp, sur plusieurs rampes voisines (froide, moyenne, chaude…) : `choice` de 0 (la première) à 1
    (la dernière) mêle les deux rampes encadrantes par paliers de 1/steps. Un sol y prend ses taches de teinte et
    ses couleurs en plus (D15)."""
    position = np.round(np.clip(choice, 0, 1) * (len(ramps) - 1) * steps) / steps
    lower = np.minimum(np.floor(position), len(ramps) - 2).astype(int)
    mix = (position - lower)[..., None]
    shades = np.stack([to_ramp(value, ramp_colours, substeps).astype(float) for ramp_colours in ramps])     # rampe, y, x, rvb
    rows, cols = np.indices(np.shape(value))
    return np.round(shades[lower, rows, cols] * (1 - mix) + shades[lower + 1, rows, cols] * mix).astype(np.uint8)


def dithered_ramp(canvas, value, colours, strength=0.5):
    """Comme to_ramp, avec une trame de Bayer entre deux tons voisins (pour les dégradés lents)."""
    level = np.clip(value, 0, 1) * (len(colours) - 1) + (canvas.dither - 0.5) * strength
    return colours[np.clip(np.round(level), 0, len(colours) - 1).astype(int)]


def nearest_palette(canvas, rgb, palette, strength=12):
    """Ramène une image calculée en couleurs libres (l'eau absorbée) à la palette, avec la trame."""
    jitter = (canvas.dither[..., None] - 0.5) * strength
    distance = ((rgb[..., None, :] + jitter[..., None, :] - palette[None, None].astype(float)) ** 2).sum(-1)
    return palette[distance.argmin(-1)]


def grow(mask, steps=1):
    """Élargit un masque d'un point dans les quatre directions, `steps` fois (sans repli sur les bords)."""
    for _ in range(steps):
        grown = mask.copy()
        grown[1:] |= mask[:-1]
        grown[:-1] |= mask[1:]
        grown[:, 1:] |= mask[:, :-1]
        grown[:, :-1] |= mask[:, 1:]
        mask = grown
    return mask


def shift(mask, dy, dx):
    """Décale un masque sans repli : ce qui sort de la toile est perdu."""
    out = np.zeros_like(mask)
    rows, cols = mask.shape
    out[max(dy, 0):rows + min(dy, 0), max(dx, 0):cols + min(dx, 0)] = mask[max(-dy, 0):rows - max(dy, 0), max(-dx, 0):cols - max(dx, 0)]
    return out


def darken(canvas, mask, factor=SHADOW_FACTOR):
    """Assombrit ce qui est déjà peint sous `mask` (ombre portée froide) ; un point vide reste vide."""
    mask = mask & (canvas.rgba[..., 3] > 0)
    canvas.rgba[mask, :3] = np.clip(canvas.rgba[mask, :3].astype(float) * np.array(factor), 0, 255).astype(np.uint8)


def outline(canvas, mask, factor=OUTLINE_FACTOR):
    """Le cerne autour de `mask` : chaque point du liseré prend la couleur de son voisin dans le masque,
    assombrie presque jusqu'au noir et tirée vers le violet (OUTLINE_FACTOR, D14)."""
    ring = grow(mask) & ~mask
    source = np.zeros(canvas.rgb.shape, float)
    found = np.zeros(mask.shape, bool)
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):            # le voisin du dessous d'abord : le pied du dessin
        neighbour = shift(mask, -dy, -dx) & ring & ~found
        moved = np.zeros(canvas.rgb.shape, np.uint8)
        rows, cols = mask.shape
        moved[max(-dy, 0):rows - max(dy, 0), max(-dx, 0):cols - max(dx, 0)] = canvas.rgb[max(dy, 0):rows + min(dy, 0), max(dx, 0):cols + min(dx, 0)]
        source[neighbour] = moved[neighbour]
        found |= neighbour
    canvas.rgba[ring, :3] = np.clip(source[ring] * np.array(factor), 0, 255).astype(np.uint8)
    canvas.rgba[ring, 3] = 255
    return ring
