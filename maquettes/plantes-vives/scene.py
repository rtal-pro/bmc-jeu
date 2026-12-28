"""Les plantes en situation : python3 -I maquettes/plantes-vives/scene.py <sortie> <art/out> <image de bestiole>."""
import pathlib
import sys
import numpy as np
from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from dessins import PLANTS, paint, reed                                           # noqa: E402

OUT, ART, CREATURE = (pathlib.Path(value) for value in sys.argv[1:4])
CELL, COLS, ROWS = 32, 26, 15
rng = np.random.default_rng(4)
tiles = [Image.open(path).convert("RGBA") for path in sorted(ART.glob("marsh_meadow_full*.png")) if "relief" not in path.name]
tiles = tiles or [Image.new("RGBA", (CELL, CELL), (86, 142, 62, 255))]
scene = Image.new("RGBA", (COLS * CELL, ROWS * CELL))
for y in range(ROWS):
    for x in range(COLS):
        water = 4 <= y < 8 and x >= 9
        tile = Image.new("RGBA", (CELL, CELL), (44, 118, 132, 255)) if water else tiles[int(rng.integers(len(tiles)))]
        scene.paste(tile.crop((0, 0, CELL, CELL)), (x * CELL, y * CELL))
image = {entry[0]: Image.fromarray(paint(entry).rgba, "RGBA") for entry in PLANTS}
reeds = [Image.fromarray(paint((0, 0, 1, 2, reed(seed, plumes))).rgba, "RGBA") for seed, plumes in ((1, 1), (2, 0), (3, 0))]
stand = []
for y in range(2, 5):                                             # la roselière : deux touffes par case
    for x in range(0, 8):
        for step in range(2):
            stand.append((y * CELL + 12 + step * 16, x * CELL + rng.uniform(-6, 6) + step * 14, reeds[int(rng.integers(3))]))
rows = {4: ["Scirpe des lacs", "Massette étroite", "Sagittaire", "Butome", "Hottonie", "Sagittaire", "Massette étroite", "Hottonie"],
        8: ["Iris des marais", "Massette", "Salicaire", "Iris des marais", "Rubanier", "Lysimaque", "Menthe aquatique", "Reine-des-prés", "Eupatoire", "Touradon de laîche", "Salicaire", "Lysimaque", "Menthe aquatique"],
        10: ["Herbe haute"] * 5 + ["Jonc épars"] * 3, 11: ["Herbe haute"] * 6 + ["Jonc épars"] * 2,
        13: ["Carottes", "Choux-fleurs", "Poireaux", "Salades", "Potirons", "Haricots", "Potirons", "Carottes"]}
for y, names in rows.items():
    left, gap = {4: (9.6, 2), 8: (0.3, 1.95), 10: (0.5, 1), 11: (0, 1), 13: (0.5, 1)}[y]
    for index, name in enumerate(names):
        stand.append(((y + 1) * CELL + rng.uniform(-6, 6) * (y != 13), (left + index * gap) * CELL, image[name]))
for foot, x, picture in sorted(stand, key=lambda item: item[0]):
    scene.alpha_composite(picture, (max(0, min(int(x), COLS * CELL - picture.width)), max(0, int(foot) - picture.height)))
scene = scene.resize((scene.width * 2, scene.height * 2), 0)
creature = Image.open(CREATURE).convert("RGBA")
scene.alpha_composite(creature, (scene.width - creature.width - 160, scene.height - creature.height - 4))
scene.save(OUT / "scene-plantes.png")
