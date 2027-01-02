"""Les quêtes de Rodolphe (D59, D61) : ses fiches, lues dans son zip, seule source ; levels/<zone>/quests.json (D75) y ajoute l'habitant, les
étapes et les répliques. Elles se consultent dans la page « Quêtes » du sac (D69) ; sa page de journal reste dans le zip."""
import base64, io, json, pathlib, re, zipfile

import fight_screen
import levels
from creature_names import rename
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
LATER_FACES = {"emile": ("BMC_Emile_Enigmes_V01.zip", "Emile_portrait_128.png")}      # livrés après sa planche de portraits (D112)


def picture(data):
    """Son image au format WebP sans perte : les mêmes points, en plus léger."""
    out = io.BytesIO()
    Image.open(io.BytesIO(data)).save(out, "WEBP", lossless=True, quality=80, method=4)
    return "data:image/webp;base64," + base64.b64encode(out.getvalue()).decode("ascii")


def quest(name, one, cards, ours, people):
    """Une fiche du moteur : la sienne, plus nos étapes, et ses équipes de duel au niveau de la zone (duelLevels, D94). Une prime qui ne se lit pas dans sa phrase arrête l'assemblage."""
    made, things = {key: value for key, value in one.items() if key != "source"}, ours["things"]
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
            if not any(fish["name"] in rename(line) for line in made["objectives"]):
                raise SystemExit(f"quête {name} : {fish['name']} n'est pas dans ses objectifs")
        if step.get("team") == "equipe":
            codes = fight_screen.codes()
            step["team"] = [{"code": codes[foe["nom"]], "name": foe["nom"], "level": max(1, foe["niveau"] + ours.get("duelLevels", 0))} for foe in card["equipe"]]
        if step.get("near") == "ressources":
            step["near"] = [things[found["id"]]["decor"] for found in card["ressources"]]
    return made


def faces(archive, people):
    """Ses portraits, et la case de chaque habitant : l'encart de parole (D66, src/app/speech.js) et les quêtes les montrent.
    face, dans residents.json : le nom de son portrait s'il n'a pas le sien ; null, absent de la planche."""
    cells = {one["id"]: one["index"] for one in json.loads(archive.read("pnj/portraits.json"))["portraits"]}
    named = {who: one.get("face", who.replace("-", "_")) for who, one in people.items()}
    sheet = Image.open(io.BytesIO(archive.read("pnj/PNJ_128.png"))).convert("RGBA")
    for face, (pack, file) in LATER_FACES.items():         # dans la première case libre de sa planche
        cells[face] = index = max(cells.values()) + 1
        spot = (index % 6 * 128, index // 6 * 128)
        if sheet.crop((*spot, spot[0] + 128, spot[1] + 128)).getbbox():
            raise SystemExit(f"portraits : la case {index} est déjà prise, {face} n'a pas de place")
        sheet.paste(Image.open(io.BytesIO(zipfile.ZipFile(ROOT / "zone 1" / pack).read(file))).convert("RGBA"), spot)
    out = io.BytesIO()
    sheet.save(out, "PNG")
    return {"sheet": picture(out.getvalue()), "cells": {who: cells[face] for who, face in named.items() if face}}


def block():
    level = levels.level()
    if level["quests"] is None:                             # posées à la finition de la zone (D74)
        return '<script type="application/json" id="quest-data">{"quests":{}}</script>\n'
    archive, ours = zipfile.ZipFile(ROOT / level["questBook"]), level["quests"]
    cards = json.loads(archive.read("quetes.json"))
    people, by_id = {one["id"]: one for one in level["residents"]}, {card["id"]: card for card in cards}
    quests = {name: quest(name, one, by_id, ours, people) for name, one in ours["quests"].items()}
    data = {"faces": faces(archive, people), "prologue": level["prologue"], "quests": quests, "main": json.loads(archive.read("principale.json"))}
    return '<script type="application/json" id="quest-data">' + json.dumps(data, ensure_ascii=False).replace("<", "\\u003c") + "</script>\n"
