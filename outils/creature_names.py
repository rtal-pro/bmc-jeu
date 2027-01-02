"""Les nouveaux noms de bestioles (D122), zone 1/Mise-a-jour-noms.zip, seule source. Les livraisons gardent les anciens noms, et la fabrication s'en sert
pour les relier entre elles ; ils ne sont changés qu'à la fin, dans ce que le joueur voit (outils/assembler.py)."""
import json, pathlib, re, zipfile

DELIVERY = pathlib.Path(__file__).resolve().parent.parent / "zone 1/Mise-a-jour-noms.zip"


def table():
    script = zipfile.ZipFile(DELIVERY).read("bestiole/noms.js").decode("utf-8")
    found = re.findall(r"const nomsBestioles = (\{.*?\});", script, re.S)
    if len(found) != 1:
        raise SystemExit("noms des bestioles (D122) : leur liste n'est plus dans la livraison")
    return json.loads(found[0])


NAMES = table()
# le plus long d'abord (« Sablion II » avant « Sablion ») ; l'apostrophe droite ou courbe
OLD = re.compile(r"\b(?:" + "|".join(re.escape(name).replace("’", "['’]") for name in sorted(NAMES, key=len, reverse=True)) + r")\b")


def rename(text):
    """Le texte, avec les nouveaux noms ; « Brochet Crasse » garde son « Crasse »."""
    return OLD.sub(lambda found: NAMES[found[0].replace("'", "’")], text)


def rename_all(text):
    """Comme rename, et chaque nouveau nom doit y être : sinon une livraison a changé, et un ancien nom resterait à l'écran."""
    made = rename(text)
    lost = [name for name in NAMES.values() if name not in made]
    if lost:
        raise SystemExit(f"noms des bestioles (D122) : absents du jeu : {', '.join(lost)}")
    return made
