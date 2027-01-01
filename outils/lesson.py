"""Les leçons des habitants, lues telles quelles dans les zips livrés, seule source : M. Delattre et le cercle des affinités (D97) ; à la
maison, la grande sœur et la fiche d'une bestiole, Grand-père et la confiance (D100). Le jeu les lance dans src/app/lesson.js."""
import pathlib, zipfile

ZONE = pathlib.Path(__file__).resolve().parent.parent / "zone 1"
DELIVERIES = {"BMC_Ecole_Integration_V02.zip": "BMC_Ecole_Affinites_V02.js", "BMC_Maison_Integration_V01.zip": "BMC_Famille_V01.js"}


def block():
    return "".join(f'<script>\n{zipfile.ZipFile(ZONE / name).read(script).decode("utf-8")}</script>\n' for name, script in DELIVERIES.items())
