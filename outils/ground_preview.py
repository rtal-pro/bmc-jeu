"""Aperçu d'un ou plusieurs sols peints, posés comme le moteur les pose (grille décalée, matières des coins tirées au
hasard, parité des pleins, D15 et D20), sur une petite scène : pour régler un sol sans assembler la page.
Les carreaux des sols nommés sont redessinés dans art/out avant l'aperçu (sans refaire l'index : un sol nouveau doit
être passé une fois par python3 -I art/build.py).

Usage : python3 -I outils/ground_preview.py sortie.png sol_du_fond [sol_posé_dessus ...]
Le fond couvre tout ; chaque sol suivant couvre une tache ronde, plus petite que la précédente. Image agrandie 3 fois.
"""
import pathlib
import sys

import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "art"))
import build                                           # noqa: E402
import piece_index                                    # noqa: E402
from kit.canvas import Canvas                          # noqa: E402
from kit.charter import CELL                           # noqa: E402

OUT = ROOT / "art/out"
WIDTH, HEIGHT, ZOOM = 20, 14, 3


def scene(ground_count):
    """Le sol de chaque case : 0 le fond, puis des taches emboîtées, bord ondulé."""
    grid_y, grid_x = np.mgrid[0:HEIGHT, 0:WIDTH]
    cells = np.zeros((HEIGHT, WIDTH), int)
    rng = np.random.default_rng(5)
    for level in range(1, ground_count):
        radius = 6.5 - 1.8 * (level - 1)
        wobble = rng.uniform(-0.9, 0.9, (HEIGHT, WIDTH))
        inside = np.hypot((grid_x - WIDTH / 2 + 0.5) / 1.3, grid_y - HEIGHT / 2 + 0.5) + wobble < radius
        cells[inside] = level
    return cells


def tile_name(ground, kinds, cells, level, x, y, rng):
    corners, edges, parity = kinds
    inside = lambda cx, cy: level == 0 or (0 <= cx < WIDTH and 0 <= cy < HEIGHT and cells[cy, cx] >= level)
    mask = inside(x, y) * 1 | inside(x + 1, y) * 2 | inside(x, y + 1) * 4 | inside(x + 1, y + 1) * 8
    if not mask:
        return None
    if mask != 15 or not corners:
        return f"{ground}_{mask}" if mask != 15 else f"{ground}_15"
    labels = 0
    for bit, (cx, cy) in enumerate(((x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1))):
        whole = all(inside(cx + ox, cy + oy) for ox in (-1, 0, 1) for oy in (-1, 0, 1))
        if whole and rng.random() < 0.5:
            labels |= 1 << bit
    return f"{ground}_15_{labels}" + (f"_{(x + y) & 1}" if parity else "")


def redraw(grounds):
    for piece in build.collect():
        if piece.terrain in grounds:
            canvas = Canvas(1, 1)
            piece.draw(canvas)
            canvas.save(piece.name, OUT)


def main(target, grounds):
    redraw(set(grounds))
    kinds = piece_index.grounds(ROOT / "src/da/pieces_index.js")
    cells = scene(len(grounds))
    picture = Image.new("RGBA", ((WIDTH + 2) * CELL, (HEIGHT + 2) * CELL), (40, 44, 60, 255))   # une case de marge
    rng = np.random.default_rng(11)
    for level, ground in enumerate(grounds):
        for y in range(-1, HEIGHT):
            for x in range(-1, WIDTH):
                name = tile_name(ground, kinds[ground], cells, level, x, y, rng)
                if name:
                    tile = Image.open(OUT / f"{name}.png").convert("RGBA")
                    picture.alpha_composite(tile, (int((x + 1.5) * CELL), int((y + 1.5) * CELL)))
    picture = picture.crop((CELL, CELL, (WIDTH + 1) * CELL, (HEIGHT + 1) * CELL))
    picture.resize((WIDTH * CELL * ZOOM, HEIGHT * CELL * ZOOM), Image.NEAREST).save(target)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
