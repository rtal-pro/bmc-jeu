"""Les leçons des habitants, lues telles quelles dans les zips livrés, seule source : M. Delattre et le cercle des affinités (D97) ; à la
maison, la grande sœur et la fiche d'une bestiole, Grand-père et la confiance (D100), puis les
cadeaux d'adoption (D107). Le jeu les lance dans src/app/lesson.js. Et les soins de Solange (D110)
et de Maman (D111), lancés par src/app/care.js ; les énigmes d'Émile (D112), par src/app/challenge.js."""
import pathlib, zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
ZONE = ROOT / "zone 1"
DELIVERIES = {"BMC_Ecole_Integration_V02.zip": "BMC_Ecole_Affinites_V02.js", "BMC_Maison_Integration_V01.zip": "BMC_Famille_V01.js",
              "BMC_Adoption_Integration_V01.zip": "BMC_Adoption_V01.js",
              "BMC_Refuge_Soins_V04.zip": "BMC_Refuge_V04.js", "BMC_Soins_Maman_V01.zip": "BMC_Soins_Maman_V01.js",
              "BMC_Emile_Enigmes_V01.zip": "BMC_Emile_Enigmes_V01.js"}


def block():
    fit = "".join(f'<style>\n{(ROOT / "src/page" / name).read_text(encoding="utf-8")}</style>\n' for name in ("lesson_fit.css", "care_fit.css", "challenge_fit.css"))      # les écrans bas (D107, D110, D112)
    return fit + "".join(f'<script>\n{zipfile.ZipFile(ZONE / name).read(script).decode("utf-8")}</script>\n' for name, script in DELIVERIES.items())
