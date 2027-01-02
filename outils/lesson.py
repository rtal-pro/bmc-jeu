"""Les leçons des habitants, lues telles quelles dans les zips livrés, seule source : M. Delattre et le cercle des affinités (D97) ; à la
maison, la grande sœur et la fiche d'une bestiole, Grand-père et la confiance (D100), puis les
cadeaux d'adoption (D107). Le jeu les lance dans src/app/lesson.js. Et les soins de Solange (D110)
et de Maman (D111), lancés par src/app/care.js, comme la défaite de Quinquin (D116) ; les énigmes d'Émile (D112), par src/app/challenge.js ;
le 421 de Félix (D120), par src/app/pastime.js."""
import pathlib, re, zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
ZONE = ROOT / "zone 1"
DELIVERIES = {"BMC_Ecole_Integration_V02.zip": "BMC_Ecole_Affinites_V02.js", "BMC_Maison_Integration_V01.zip": "BMC_Famille_V01.js",
              "BMC_Adoption_Integration_V01.zip": "BMC_Adoption_V01.js",
              "BMC_Soins_Maman_V01.zip": "BMC_Soins_Maman_V01.js",
              "BMC_Emile_Enigmes_V01.zip": "BMC_Emile_Enigmes_V01.js",
              "Ajout-Felix-421-Dedou.zip": "bestiole/421.js"}


# la défaite (D116) : elle reprend la scène de soin du refuge avec ses images, et une image par bestiole, que le jeu lui donne déjà
CARE, DEFEAT = ("BMC_Refuge_Soins_V04.zip", "BMC_Refuge_V04.js"), ("BMC_Defaite_V01.zip", "BMC_Defaite_V01.js")
REFUGE_ART = re.compile(r"(?<=const DATA=)\{.*?\}(?=;\n)", re.S)
BEAST_ART = re.compile(r'(?<=^const sprites=)\{"BMC-001":.*?\}(?=,hero=\[)', re.M)


def read(name, script):
    return zipfile.ZipFile(ZONE / name).read(script).decode("utf-8")


def refuge_scenes():
    """Les deux scènes du refuge, leurs images communes embarquées une seule fois."""
    care, defeat = read(*CARE), read(*DEFEAT)
    art, same = REFUGE_ART.findall(care), REFUGE_ART.findall(defeat)
    if len(art) != 1 or art != same or len(BEAST_ART.findall(defeat)) != 1:
        raise SystemExit("la défaite (D116) : ses images ne sont plus celles de la scène de soin du refuge")
    shared = [REFUGE_ART.sub("REFUGE_ART", script) for script in (care, BEAST_ART.sub("{}", defeat) + "\nwindow.BMCDefaite=BMCDefaite;\n")]
    return [f"const REFUGE_ART={art[0]};", *shared]


def prize(script):
    """Le 421 montre le lot gagné : son image est celle que le jeu lui donne avec la série (D121, src/app/pastime.js)."""
    if script.count("window.dedou.image") != 1:
        raise SystemExit("le 421 (D121) : il ne montre plus son lot au même endroit")
    return script.replace("window.dedou.image", "saveWins.image")


def block():
    fit = "".join(f'<style>\n{(ROOT / "src/page" / name).read_text(encoding="utf-8")}</style>\n' for name in ("lesson_fit.css", "care_fit.css", "challenge_fit.css", "pastime_fit.css"))      # les écrans bas (D107, D110, D112)
    scripts = [*refuge_scenes(), *(read(name, script) for name, script in DELIVERIES.items())]
    scripts[-1] = prize(scripts[-1])
    return fit + "".join(f"<script>\n{script}</script>\n" for script in scripts)
