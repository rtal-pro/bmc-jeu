"""Les bestioles que Rodolphe a livrées après son labo V18 (D50) : une ligne par bestiole dans art/sources/added_creatures.json ;
sa fiche et ses images restent dans son zip, seule source. Lu par l'écran de combat, le bestiaire et la carte du marais."""
import base64, json, pathlib, re, struct, zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
LAB = ROOT / "maquettes/labo-combat-v18/index.html"
POSES = {"idle": "repos", "walk": "repos", "attack": "attaque", "hurt": "repos", "victory": "repos"}


def registry():
    """Son registre, tel que le labo V18 le porte : une fiche par code."""
    found = re.search(r"const Registre = (\[.*?\]);?\n", LAB.read_text(encoding="utf-8"), re.S)
    return {record["code"]: record for record in json.loads(found.group(1))}


def added():
    out = []
    for one in json.loads((ROOT / "art/sources/added_creatures.json").read_text(encoding="utf-8")):
        archive = zipfile.ZipFile(ROOT / one["archive"])
        out.append({**one, "record": json.loads(archive.read(one["record"])), "atlas": archive.read(one["atlas"])})
    return out


def data_url(data):
    return "data:image/png;base64," + base64.b64encode(data).decode("ascii")


def poses(one, sheet):
    """Ses cases, vues par le moteur du labo : à gauche (le joueur) elle regarde à droite, en face elle regarde à gauche."""
    atlas = one["record"]["atlas"]
    size = [atlas["largeurCase"], atlas["hauteurCase"]]
    return [{**{act: [[sheet, *atlas["cases"][f"{pose}_{side}"], *size]] for act, pose in POSES.items()}, "times": [1000]} for side in ("droite", "gauche")]


def still(one):
    """Son repos, seul, pour le bestiaire : l'atlas entier dans une image SVG cadrée sur une case carrée."""
    atlas = one["record"]["atlas"]
    wide, high = struct.unpack(">II", one["atlas"][16:24])
    x, y = atlas["cases"]["repos_gauche"]
    side, tall = atlas["largeurCase"], atlas["hauteurCase"]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {side} {side}"><svg y="{(side - tall) // 2}" width="{side}" height="{tall}" '
            f'viewBox="{x} {y} {side} {tall}"><image href="{data_url(one["atlas"])}" width="{wide}" height="{high}"/></svg></svg>').encode()
