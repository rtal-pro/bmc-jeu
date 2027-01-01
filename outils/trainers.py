"""Les habitants dessinés derrière leur bestiole pendant un duel (D112), comme le Minot (D62). Chacun est rangé dans une planche de la forme de la sienne,
seize poses de 320 points, les pieds sur la même ligne : il prend sa place et ses gestes (minot.js), avec les dessins de sa propre livraison."""
import io, zipfile, pathlib

from PIL import Image

from quest_book import picture

ROOT = pathlib.Path(__file__).resolve().parent.parent
CELL, FEET, TALL = 320, 302, 262                       # la case du Minot, la ligne de ses pieds, la taille d'un habitant debout
# Pour chacune des seize poses du Minot, la case (colonne, rangée) de la planche livrée. Émile : rangée 0 de face, rangée 1 tourné vers Quinquin.
FRONT, SIDE, LUNGE, STEP, STRIDE = (0, 0), (0, 1), (1, 1), (2, 1), (3, 1)
TRAINERS = {"emile": {"archive": "zone 1/BMC_Emile_Enigmes_V01.zip", "sheet": "planches/Emile_source.png", "grid": 4, "standing": SIDE,
                      "poses": (SIDE, SIDE, SIDE, SIDE, STRIDE, LUNGE, LUNGE, LUNGE, STEP, FRONT, STEP, FRONT, STEP, LUNGE, FRONT, FRONT)}}
BREATH = 1                                             # la deuxième pose d'attente du Minot : ici la même, un peu tassée, pour qu'il respire


def sheet(one):
    source = Image.open(io.BytesIO(zipfile.ZipFile(ROOT / one["archive"]).read(one["sheet"]))).convert("RGBA")
    side = source.width / one["grid"]

    def figure(place):
        column, row = place
        cell = source.crop((round(column * side), round(row * side), round((column + 1) * side), round((row + 1) * side)))
        return cell.crop(cell.getchannel("A").point(lambda alpha: 255 if alpha >= 144 else 0).getbbox())
    ratio = TALL / figure(one["standing"]).height
    made = Image.new("RGBA", (4 * CELL, 4 * CELL))
    for index, place in enumerate(one["poses"]):
        drawn = figure(place)
        drawn = drawn.resize((round(drawn.width * ratio), round(drawn.height * ratio) - 4 * (index == BREATH)), Image.LANCZOS)
        made.alpha_composite(drawn, (index % 4 * CELL + (CELL - drawn.width) // 2, index // 4 * CELL + FEET - drawn.height))
    out = io.BytesIO()
    made.save(out, "PNG")
    return picture(out.getvalue())


def sheets():
    return {who: sheet(one) for who, one in TRAINERS.items()}
