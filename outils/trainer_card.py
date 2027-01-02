"""La fiche de dresseur et le guide de l'honneur (D124), l'accueil des habitants et l'épicerie aux remises (D125), lus dans leurs zips, seule source. Chaque
livraison est un ancien jeu entier : on n'y prend que ces morceaux, dans la dernière ; l'épicerie n'est que dans celle des remises. src/app/trainer_card.js leur donne les chiffres de la partie. Les retouches sont vérifiées."""
import json, pathlib, re, zipfile

from fight_screen import once

ZONE = pathlib.Path(__file__).resolve().parent.parent / "zone 1"
DELIVERY, GROCERY = ZONE / "Lumibave-quete-interactive.zip", ZONE / "Remises-Ginette.zip"
PATCHES = [
    ('/5")}', '/"+TEAM_MOST)}'),                                   # six dans l'équipe (D77)
    ("${window.dedou.image}", "${prizeImage()}"),
    ("<p>Chez Ginette, tu", "<p>Dans chaque épicerie, tu"),         # la règle vaut pour toutes (D125)
    # la lanterne du marais est une quête du jeu (D126, src/app/trainer_card.js)
    ("window.lumibave.image", "lanternImage()"),
    ("lantern===3?window.lanternHunt.hint(profile):lanternSteps[lantern].hint", "lanternHint(profile)"),
    # l'adoption ou la capture de la première bestiole compte déjà, plus fort que les suivantes (src/app/prologue.js)
    ("Tu commences à <b>50 sur 100</b>.", "Il commence à <b>50 sur 100</b>. Ta première bestiole le fait passer à 60 si tu l’adoptes, à 35 si tu la captures."),
    ("<b>+2 à l’adoption.</b>", "Ensuite, <b>+2 à l’adoption.</b>"),
]


def between(text, start, end):
    if text.count(start) != 1 or text.count(end) != 1:
        raise SystemExit(f"fiche de dresseur (D124) : passage introuvable dans {DELIVERY.name} : {start}")
    return text[text.index(start):text.index(end)]


def grocery():
    """Le script de son épicerie (D125) : sa page est le début d'un bloc de données coupé en morceaux."""
    data = zipfile.ZipFile(GROCERY).read("bestiole/bag-screen-0-d685aeee0a.txt").decode("utf-8")
    page = json.JSONDecoder().raw_decode(data, data.index('"page": ') + len('"page": '))[0]
    found = [script for script in re.findall(r"<script>(.*?)</script>", page, re.S) if "const VENTE=" in script]
    if len(found) != 1 or "JEU.discount" not in found[0]:
        raise SystemExit(f"épicerie (D125) : son script n'est plus dans {GROCERY.name}")
    return found[0]


def block():
    engine = zipfile.ZipFile(DELIVERY).read("bestiole/jeu-98ab15cc7d.js").decode("utf-8")
    # entre les deux premiers, sa quête : elle est dans levels/marsh/quests.json (D126)
    script = (between(engine, "  const honorRanks = ", "  // L’honneur ouvre la quête.") + between(engine, "  const shopDiscount = ", "  function trainerStats(")
              + between(engine, "  function installTrainerCard(", "  function createBagScreen(")
              + between(engine, "  function createHonorGuide(", "  function createMeeting("))
    # « ligne » est déjà, dans le sac, une quête de la liste (src/page/bag_quests.css)
    script = re.sub(r"(?<=\.)ligne\b|(?<=class=\")ligne\b", "mesure", script)
    for old, new in PATCHES:
        script = once(script, old, new, DELIVERY.name)
    return ("<script>\nwindow.BMCFiche = ({ PIECE_IMAGES, TEAM_MOST, teamOf, bagImage, prizeImage, trainerStats, lanternStage, lanternHint, lanternImage }) => {\n"
            + script + "  return { installTrainerCard, createHonorGuide, honorRank, marshGreeting, shopDiscount };\n};\n</script>\n")
