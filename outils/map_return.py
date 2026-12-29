"""Le retour à la carte de Rodolphe (D78), lu tel quel dans son zip, seule source : l'iris se ferme sur Quinquin, son chapeau vole, la
carte s'ouvre. Le jeu le lance dans src/app/map_return.js. Les retouches ci-dessous sont vérifiées, comme celles du combat."""
import pathlib, zipfile

from fight_screen import once

ROOT = pathlib.Path(__file__).resolve().parent.parent
DELIVERY = ROOT / "zone 1/BMC_Retour_Marais_V01.zip"
PATCHES = [
    # sans plafond à 1, l'animation ne finissait jamais : jouer() attend que son avancée vaille exactement 1
    ("borne=x=>Math.max(0,Math.min(x))", "borne=x=>Math.max(0,Math.min(1,x))"),
    # posé sur les vrais écrans plutôt que sur deux images d'eux : « carte » est la fonction qui montre la carte, l'iris fermé
    ("ctx.drawImage(ouverture?carte:combat,0,0,w,h);", "ctx.clearRect(0,0,w,h);if(ouverture)carte();"),
]


def block():
    script = zipfile.ZipFile(DELIVERY).read("BMC_Retour_Marais_V01.js").decode("utf-8")
    for old, new in PATCHES:
        script = once(script, old, new, DELIVERY.name)
    return f"<script>\n{script}</script>\n"
