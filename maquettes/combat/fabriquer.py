"""Assemble la maquette de combat en une seule page autonome : dist/maquette-combat.html.
Usage : python3 -I maquettes/combat/fabriquer.py   (après python3 -I art/build.py, qui dessine les pièces)

Les bestioles sont lues dans les archives de leurs dessinateurs (Starter/, zone 1/), les fonds et Quinquin dans les
pièces du jeu. C'est une maquette : rien ici n'est branché sur le jeu.
"""
import base64
import io
import json
import pathlib
import sys
import zipfile

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import numpy as np                    # noqa: E402
from PIL import Image                 # noqa: E402
import calissou                       # noqa: E402
import decors                         # noqa: E402
import dresseurs                      # noqa: E402
import icones                         # noqa: E402

PIECES = ROOT / "art/out"


def uri(image, kind="PNG", **options):
    buffer = io.BytesIO()
    image.save(buffer, kind, **({"optimize": True} if kind == "PNG" else {}), **options)
    return f"data:image/{kind.lower()};base64,{base64.b64encode(buffer.getvalue()).decode()}"


def strip(animations, durations=None):
    """Toutes les images d'une figure sur une bande ; le rang de départ et le nombre d'images de chaque animation."""
    images, index = [], {}
    for name, frames in animations.items():
        index[name] = [len(images), len(frames)]
        images += [frame if isinstance(frame, Image.Image) else Image.fromarray(frame) for frame in frames]
    width, height = images[0].size
    sheet = Image.new("RGBA", (width * len(images), height))
    for i, image in enumerate(images):
        sheet.paste(image, (i * width, 0))
    return {"src": uri(sheet), "l": width, "h": height, "anims": index, **({"durees": durations} if durations else {})}


def mirror(image):
    return image.transpose(Image.Transpose.FLIP_LEFT_RIGHT)


def drawn(archive, prefix, side, reaction, flip_reaction):
    """Une bestiole au format 8 × 9 cases (Chiconou, Nénugrog…) : attente, marche, et sa réaction pour l'attaque."""
    with zipfile.ZipFile(ROOT / archive) as opened:
        read = lambda name: Image.open(io.BytesIO(opened.read(f"{prefix}frames/{name}.png"))).convert("RGBA")
        sheet = next(name for name in opened.namelist() if name.startswith(prefix) and name.count("/") == prefix.count("/") and name.endswith(".json"))
        durations = json.loads(opened.read(sheet))["animations"][f"attente_{side}"]["durationsMs"]
        acts = [read(f"{reaction}_{i}") for i in range(8)]
        return strip({"idle": [read(f"attente_{side}_{i}") for i in range(8)], "walk": [read(f"{side}_{i}") for i in range(8)],
                      "attack": [mirror(image) for image in acts] if flip_reaction else acts}, durations)


def wild(archive, name, view):
    """Une bestiole des bestiaires : attente, marche, attaque, touché."""
    with zipfile.ZipFile(ROOT / archive) as opened:
        read = lambda animation, i: Image.open(io.BytesIO(opened.read(f"{name}/{name}_{view}_{animation}{i}.png"))).convert("RGBA")
        return strip({animation: [read(animation, i) for i in range(count)]
                      for animation, count in (("idle", 4), ("walk", 8), ("attack", 4), ("hurt", 2))})


def small(name, scale):
    return uri(Image.fromarray(np.clip(decors.piece(name, scale), 0, 255).astype(np.uint8)))


def main():
    hero = lambda animation, count: [Image.open(PIECES / f"heros_e_{animation}{i}.png").convert("RGBA") for i in range(count)]
    minot = lambda animation, count: [dresseurs.paint("o", animation, i) for i in range(count)]
    trainer = lambda source: strip({"idle": source("idle", 4), "walk": source("walk", 8), "order": source("bump", 2)})
    data = {
        "figures": {
            "chiconou": drawn("Starter/BMC_Chiconou_V01.zip", "", "droite", "salut", False),
            "nenugrog": drawn("zone 1/BMC_Nenugrog_V02.zip", "BMC_Nenugrog_V02/", "droite", "reaction", True),
            "pinchon": drawn("zone 1/BMC_Pinchon_V02.zip", "BMC_Pinchon_V02/", "droite", "reaction", True),
            "anguibulle": drawn("zone 1/BMC_Anguibulle_V02.zip", "", "droite", "reaction", True),
            "chauvelune": wild("zone 1/bestiaire_air_frames.zip", "chauvelune", "e"),
            "calissou": strip(calissou.frames()),
            "briquol": wild("zone 1/bestiaire_gadoue_frames.zip", "briquol", "o"),
            "moustikik": wild("zone 1/bestiaire_air_frames.zip", "moustikik", "o"),
            "quinquin": trainer(hero),
            "minot": trainer(minot),
        },
        "fonds": {f"{place}-{moment}": uri(decors.background(place, moment)) for place in decors.RINGS for moment in decors.LIGHT},
        "socles": {place: uri(decors.ring(*ring)) for place, ring in decors.RINGS.items()},
        "eau": decors.WATER,
        "lumiere": decors.LIGHT,
        "ailes": [small(f"marsh_mill_post_turn{i}", 0.3) for i in range(6)],
        "roseaux": [small(f"marsh_reed_{letter}", 1) for letter in "ac"],
        "libellule": [small(f"marsh_dragonfly_red_{i}", 1) for i in range(2)],
        "types": {name: uri(icones.paint(text)) for name, text in icones.TYPES.items()},
        "icones": {"attaques": uri(icones.claws()), **{name: uri(icones.paint(text)) for name, text in icones.ICONS.items()}},
    }
    page = (HERE / "page.html").read_text()
    for name in ("Jersey10", "Jersey15"):
        page = page.replace(f"@@{name}@@", base64.b64encode((HERE / f"fonts/{name}.woff2").read_bytes()).decode())
    page = page.replace("@@DONNEES@@", json.dumps(data, ensure_ascii=False))
    page = page.replace("@@SCRIPT@@", "\n".join((HERE / name).read_text() for name in ("regles.js", "scene.js", "combat.js")))
    target = ROOT / "dist/maquette-combat.html"
    target.parent.mkdir(exist_ok=True)
    target.write_text(page)
    print(f"{target} : {len(page) / 1e6:.1f} Mo")


main()
