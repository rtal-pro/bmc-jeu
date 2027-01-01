"""La scène de bienvenue d'une nouvelle bestiole et sa fiche (D118), lues dans le zip livré, seule source. Le jeu la lance dans
src/app/welcome.js et lui rend ce qu'il possède déjà : les chiffres, les attaques, les décors du marais et la planche de Quinquin.
On ne garde donc du zip que le nouveau : les textes, les portraits, les silhouettes et la scène elle-même."""
import hashlib, json, pathlib, zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
DELIVERY, SCRIPT = ROOT / "zone 1/BMC_Bienvenue_V01.zip", "BMC_Bienvenue_V01.js"
BEFORE, AFTER = "const {data,day,night,q,cells,font}=", ";\nconst first=new WeakSet"
OWN = ("desc", "art", "next", "types")      # ce que la fiche a de nouveau ; les deux types d'une bestiole, le combat n'en lit qu'un


def digest(url):
    return hashlib.sha256(url.encode()).hexdigest()


def block(fight):
    """fight : les données de l'écran de combat, qui portent la planche de Quinquin et les attaques."""
    text = zipfile.ZipFile(DELIVERY).read(SCRIPT).decode("utf-8")
    if text.count(BEFORE) != 1 or text.count(AFTER) != 1:
        raise SystemExit("bienvenue (D118) : la livraison ne commence plus par ses données")
    head, rest = text.split(BEFORE)
    found, tail = rest.split(AFTER)
    given = json.loads(found)
    if digest(given["q"]) != digest(fight["quinquin"][1]):
        raise SystemExit("bienvenue (D118) : la planche de Quinquin n'est plus celle du combat")
    for code, one in given["data"].items():
        ours = [[spell["name"], spell["level"], spell["cost"]] for spell in fight["book"]["forms"][code]["spells"]]
        if ours != one["moves"]:
            raise SystemExit(f"bienvenue (D118) : les attaques de {one['n']} ne sont plus celles du jeu")
    own = {"cells": given["cells"], "beasts": {code: {key: one[key] for key in OWN if key in one} for code, one in given["data"].items()}}
    data = json.dumps(own, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    return (f'<script type="application/json" id="welcome-scene">{data}</script>\n'
            f"<script>\nfunction createWelcomeScene(source){{\n{head}{BEFORE}source{AFTER}{tail}\nreturn globalThis.BMCAccueil;\n}}\n</script>\n")
