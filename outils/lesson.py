"""Les leçons des habitants, lues telles quelles dans les zips livrés, seule source : M. Delattre et le cercle des affinités (D97) ; à la
maison, la grande sœur et la fiche d'une bestiole, Grand-père et la confiance (D100), puis les
cadeaux d'adoption (D107). Le jeu les lance dans src/app/lesson.js."""
import pathlib, zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
ZONE = ROOT / "zone 1"
DELIVERIES = {"BMC_Ecole_Integration_V02.zip": "BMC_Ecole_Affinites_V02.js", "BMC_Maison_Integration_V01.zip": "BMC_Famille_V01.js",
              "BMC_Adoption_Integration_V01.zip": "BMC_Adoption_V01.js"}


def block():
    fit = f'<style>\n{(ROOT / "src/page/lesson_fit.css").read_text(encoding="utf-8")}</style>\n'                 # les écrans bas (D107)
    return fit + "".join(f'<script>\n{zipfile.ZipFile(ZONE / name).read(script).decode("utf-8")}</script>\n' for name, script in DELIVERIES.items())
