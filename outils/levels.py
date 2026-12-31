"""La zone jouée (D75) : le dossier levels/<zone>/ que nomme levels/start.json, plus ce que toutes les zones partagent
(levels/common/). La page la lit dans son bloc « level-data » (src/core/level.js). Un fichier absent arrête l'assemblage, sauf
l'histoire et les quêtes, posées à la finition (D74), si level.json les dit en attente (pending). BMC_LEVEL=<dossier> assemble
une autre zone que celle du jeu."""
import json, os, pathlib, zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
LEVELS = ROOT / "levels"
THINGS = ROOT / "BMC_Objets_Carte_V01.zip"      # les 42 objets de Rodolphe (D41), communs à toutes les zones
FILES = ("residents", "items", "harvest", "creatures", "fishing", "fight", "ambience")
LAST = ("story", "quests", "prologue")          # à la finition
IN_BOOK = ("quests", "prologue")                # mis en forme avec le zip des quêtes, dans leur propre bloc (outils/quest_book.py)


def read(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise SystemExit(f"zone incomplète : {path} manque")
    except json.JSONDecodeError as error:
        raise SystemExit(f"{path} illisible : {error}")


def folder():
    return LEVELS / (os.environ.get("BMC_LEVEL") or read(LEVELS / "start.json")["start"])


def source(name):
    """Un fichier de src/ordre.json : dans src/, ou dans le dossier de la zone s'il commence par « level/ »."""
    return folder() / name.removeprefix("level/") if name.startswith("level/") else ROOT / "src" / name


def level():
    """Les champs de level.json, puis un champ par fichier du dossier ; null pour ce qui est en attente."""
    made = read(folder() / "level.json")
    waiting = made.get("pending", [])
    if wrong := set(waiting) - set(LAST):
        raise SystemExit(f"zone incomplète : {', '.join(sorted(wrong))} ne peut pas attendre la finition")
    return {**made, **{name: None if name in waiting else read(folder() / f"{name}.json") for name in FILES + LAST}}


def things():
    return json.loads(zipfile.ZipFile(THINGS).read("BMC_Objets_Carte_V01/objets.json"))["objets"]


def block():
    kept = {name: value for name, value in level().items() if name not in IN_BOOK}
    found = [{key: thing.get(key) for key in ("id", "nom", "categorie", "effet", "types")} for thing in things()]
    data = {"common": {"items": read(LEVELS / "common/items.json"), "things": found}, "level": kept}
    return '<script type="application/json" id="level-data">' + json.dumps(data, ensure_ascii=False).replace("<", "\\u003c") + "</script>\n"
