"""Fabrique zonage-marais.html : la carte du marais et ses bestioles sauvages à placer au doigt, en un seul fichier.
    python3 maquettes/zonage-marais/fabriquer.py [dossier « sources » du labo V18]
Écrit aussi objets-marais.html, le même outil pour les objets à ramasser (BMC_Objets_Carte_V01.zip, à la racine).
Avec le dossier du labo, relit les bestioles et leurs dessins (bestioles.json) ; sans lui, garde ceux déjà lus.
La carte vient toujours du plan (art/maps/marsh_plan.py)."""
import base64, io, json, subprocess, sys, tempfile, zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "art/maps"), str(ROOT / "outils"), str(HERE)]
import cachettes, generate, marsh_plan, plan_image, terrain  # noqa: E402
from added_creatures import CELL, added  # noqa: E402
from PIL import Image  # noqa: E402

SPRITE = 128
KIND_NAMES = {"MEADOW": "prairie", "TALL_GRASS": "hautes herbes", "REEDS": "roselière", "WOOD": "bois", "WATER": "eau libre",
              "DEEP": "eau profonde", "CANAL": "canal", "MUD": "gadoue", "FLOWERS": "îlot fleuri", "GARDEN": "potager",
              "PATH": "chemin", "BOARDWALK": "ponton", "STREET": "rue", "RAMPART": "remparts", "FOUNTAIN": "fontaine"}


def data_url(png):
    return "data:image/png;base64," + base64.b64encode(png).decode()


def read_creatures(sources):
    raw = subprocess.check_output(["node", str(HERE / "extraire.cjs"), sources])
    creatures = json.loads(raw)
    # puis celles du carnet qui se rencontrent (D56) : leur pose d'attente, la première case de leur planche
    creatures += [{"code": record["code"], "nom": record["n"], "type": record["t"], "rarete": record["rarete"], "rencontre": record["rencontre"],
                   "box": [0, 0, CELL, CELL], "source": data_url(one["atlas"])}
                  for one in added() for record in [one["record"]] if record["version"] == 20 and record["categorie"] == "Base" and record["rencontre"] != "Offerte"]
    for creature in creatures:
        sheet = Image.open(io.BytesIO(base64.b64decode(creature.pop("source").split(",", 1)[1]))).convert("RGBA")
        x, y, w, h = creature.pop("box")
        pose = sheet.crop((x, y, x + w, y + h))
        pose = pose.crop(pose.getchannel("A").point(lambda a: 255 if a >= 144 else 0).getbbox())
        ratio = SPRITE / max(pose.size)
        pose = pose.resize([max(1, round(side * ratio)) for side in pose.size], Image.NEAREST if ratio > 1 else Image.LANCZOS)
        square = Image.new("RGBA", (SPRITE, SPRITE))
        square.paste(pose, ((SPRITE - pose.width) // 2, (SPRITE - pose.height) // 2))
        out = io.BytesIO()
        square.save(out, "PNG", optimize=True)
        creature["image"] = data_url(out.getvalue())
    (HERE / "bestioles.json").write_text(json.dumps(creatures, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def read_objects():
    """Les objets que l'on ramasse dans le marais : posables, sans la mission ni les bricoles des autres villes."""
    pack, folder = zipfile.ZipFile(ROOT / "BMC_Objets_Carte_V01.zip"), "BMC_Objets_Carte_V01/"
    kinds = {"nourriture": "Nourriture", "tresor": "Trésor", "combat": "Combat"}
    return [{"code": thing["id"], "nom": thing["nom"], "type": kinds[thing["categorie"]], "rarete": thing["rarete"], "effet": thing["effet"],
             "rencontre": "sol", "image": data_url(pack.read(folder + "images/sac_64/" + thing["image"]))}
            for thing in json.loads(pack.read(folder + "objets.json"))["objets"]
            if thing["sur_la_carte"] and thing["categorie"] in kinds]


def write_page(name, data):
    page = (HERE / "modele.html").read_text(encoding="utf-8")
    page = page.replace("/*DONNEES*/", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))
    (HERE / name).write_text(page, encoding="utf-8")
    print(name, len(data["bestioles"]), "à placer,", len(page) // 1024, "Ko")


def main():
    if len(sys.argv) > 1:
        read_creatures(sys.argv[1])
    result = generate.build(marsh_plan)
    with tempfile.NamedTemporaryFile(suffix=".png") as picture:
        plan_image.draw(result, marsh_plan, picture.name)
        image = data_url(Path(picture.name).read_bytes())
    data = {
        "bestioles": json.loads((HERE / "bestioles.json").read_text(encoding="utf-8")),
        "carte": image,
        "terrain": "".join("abcdefghijklmno"[kind] for kind in result["zone"].ravel()),
        "atteint": "".join("01"[bool(cell)] for cell in terrain.reach(result["zone"], result["start"], result["decor_blocked"])[1].ravel()),
        "marche": [int(kind) for kind in terrain.WALKABLE], "eau": [int(kind) for kind in terrain.WET],
        "lieux": [{"x": x, "y": y, "nom": name} for _, x, y, name, _ in marsh_plan.PLACES],
    }
    data["genres"] = [next(KIND_NAMES[name] for name in KIND_NAMES if getattr(terrain, name) == kind) for kind in range(15)]
    write_page("zonage-marais.html", {**data, "mode": "bestioles"})
    names = list(cachettes.KNOWN)
    cells = [-1 if place is None else 0 if place == "barrel" else 1 + names.index(place) for row in cachettes.hiding_places(result, terrain) for place in row]
    write_page("objets-marais.html", {**data, "cachettes": {"cases": cells, "noms": list(cachettes.KNOWN.values())}, "mode": "objets", "bestioles": read_objects()})


main()
