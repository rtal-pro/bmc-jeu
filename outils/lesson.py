"""La leçon de M. Delattre (D97), lue telle quelle dans le zip de Rodolphe, seule source : l'école, le travelling sur l'instituteur, puis
le cercle des affinités au tableau. Le jeu la lance dans src/app/lesson.js."""
import pathlib, zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
DELIVERY = ROOT / "zone 1/BMC_Ecole_Integration_V02.zip"


def block():
    return f'<script>\n{zipfile.ZipFile(DELIVERY).read("BMC_Ecole_Affinites_V02.js").decode("utf-8")}</script>\n'
