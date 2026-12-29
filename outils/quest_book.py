"""Les quêtes de Rodolphe (D59, D61) : ses fiches, lues dans son zip, seule source ; src/core/quest_steps.json y ajoute l'habitant, les
étapes et les répliques. Elles se consultent dans la page « Quêtes » du sac (D69) ; sa page de journal reste dans le zip."""
import base64, io, json, pathlib, re, zipfile

import fight_screen
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
BOOK = ROOT / "zone 1/BMC_Quetes_Z01_V03.zip"


def picture(data):
    """Son image au format WebP sans perte : les mêmes points, en plus léger."""
    out = io.BytesIO()
    Image.open(io.BytesIO(data)).save(out, "WEBP", lossless=True, quality=80, method=4)
    return "data:image/webp;base64," + base64.b64encode(out.getvalue()).decode("ascii")


def residents():
    text = "".join((ROOT / f"src/biomes/{name}.js").read_text(encoding="utf-8") for name in ("marsh_family", "marsh_fishers", "marsh_villagers", "marsh_people"))
    return dict(re.findall(r'^\s+id: "([\w-]+)", nom: "([^"]+)"', text, re.M))


def quest(name, one, cards, things, people):
    """Une fiche du moteur : la sienne, plus nos étapes. Une prime qui ne se lit pas dans sa phrase arrête l'assemblage."""
    made = {key: value for key, value in one.items() if key != "source"}
    if one["giver"] not in people:
        raise SystemExit(f"quête {name} : habitant inconnu : {one['giver']}")
    card = cards.get(one.get("source"))
    made["objectives"] = card["objectifs"] if card else one["objectives"]
    if made.get("steps") and len(made["steps"]) != len(made["objectives"]):
        raise SystemExit(f"quête {name} : {len(made['steps'])} étapes pour {len(made['objectives'])} objectifs")
    if card:
        made["title"], made["summary"], made["rewardText"] = card["titre"], card["resume"], card["recompense"]
        bricks = sum(count for item, count in one["reward"].get("items", []) if item == "brick")
        if bricks and f"{bricks} briques" not in card["recompense"]:
            raise SystemExit(f"quête {name} : {bricks} briques, mais sa fiche dit « {card['recompense']} »")
    for step in made.get("steps", []):
        if step.get("needs") == "ressources":
            only = step.pop("only", None)                   # une partie de ses ressources seulement (D72)
            step["needs"] = [{**things[found["id"]], "count": found["quantite"]} for found in card["ressources"] if not only or found["id"] in only]
        if step.get("ways"):                                # ses choix, dans son ordre : à nous ce que chacun entraîne (D72)
            if len(step["ways"]) != len(card["choix"]):
                raise SystemExit(f"quête {name} : {len(step['ways'])} suites pour {len(card['choix'])} choix")
            step["ways"] = [{**way, "text": text} for way, text in zip(step["ways"], card["choix"])]
        for fish in step.get("fish", []):
            if not any(fish["name"] in line for line in made["objectives"]):
                raise SystemExit(f"quête {name} : {fish['name']} n'est pas dans ses objectifs")
        if step.get("team") == "equipe":
            codes = fight_screen.codes()
            step["team"] = [{"code": codes[foe["nom"]], "name": foe["nom"], "level": foe["niveau"]} for foe in card["equipe"]]
        if step.get("near") == "ressources":
            step["near"] = [things[found["id"]]["decor"] for found in card["ressources"]]
    return made


# L'habitant et son portrait portent le même nom, à ceci près.
FACES = {"papa": "pere", "maman": "mere", "minot": "le_minot", "pecheur-1": "pecheur_01", "pecheur-2": "pecheur_02", "pecheur-3": "pecheur_03", "habitant-4": "habitant_04"}
FACELESS = {"pepere-marcel"}                    # pas dans sa planche


def faces(archive, people):
    """Ses portraits, et la case de chaque habitant : l'encart de parole (D66, src/app/speech.js) et les quêtes les montrent."""
    cells = {one["id"]: one["index"] for one in json.loads(archive.read("pnj/portraits.json"))["portraits"]}
    return {"sheet": picture(archive.read("pnj/PNJ_128.png")), "cells": {who: cells[FACES.get(who, who.replace("-", "_"))] for who in people if who not in FACELESS}}


def block():
    archive = zipfile.ZipFile(BOOK)
    ours = json.loads((ROOT / "src/core/quest_steps.json").read_text(encoding="utf-8"))
    cards = json.loads(archive.read("quetes.json"))
    people, by_id = residents(), {card["id"]: card for card in cards}
    quests = {name: quest(name, one, by_id, ours["things"], people) for name, one in ours["quests"].items()}
    prologue = json.loads((ROOT / "src/core/prologue_lines.json").read_text(encoding="utf-8"))
    data = {"faces": faces(archive, people), "prologue": prologue, "quests": quests, "main": json.loads(archive.read("principale.json"))}
    return '<script type="application/json" id="quest-data">' + json.dumps(data, ensure_ascii=False).replace("<", "\\u003c") + "</script>\n"
