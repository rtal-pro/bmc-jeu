"""Le grimoire de Rodolphe (D51), zone 1/BMC_Sorts_V02.json, seule source des sorts : ses règles et les douze sorts de chaque
bestiole embarquée. Ses statuts y sont décrits en mots ; src/core/status_effects.json en donne les chiffres au moteur
(src/page/fight_spells.js), et l'assemblage s'arrête si un statut manque ou si un chiffre n'est pas dans sa phrase."""
import json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
BOOK = ROOT / "zone 1/BMC_Sorts_V02.json"
EFFECTS = ROOT / "src/core/status_effects.json"
UNUSED = ("animationBrief", "upgrade")      # lus par sa page, pas par le jeu


def rules(book):
    effects = json.loads(EFFECTS.read_text(encoding="utf-8"))
    if set(effects) != set(book["rules"]["status"]):
        raise SystemExit(f"grimoire : statuts sans effet connu : {set(effects) ^ set(book['rules']['status'])}")
    for name, one in effects.items():
        words = book["rules"]["status"][name]["description"].replace("moitié", "50 %")
        said = {int(number) for number in re.findall(r"\d+", words)}
        for key, value in one.items():
            if type(value) is int and not {abs(value), abs(100 - value)} & said:
                raise SystemExit(f"grimoire : {name}, {key} = {value} n'est pas dans sa règle : {words}")
    kept = {key: value for key, value in book["rules"].items() if key not in ("instructions", "evolutionPowerBonus", "levels")}
    return {**kept, "status": {name: {**one, **effects[name]} for name, one in book["rules"]["status"].items()}}


def stronger(spells, book, stage):
    """Le bonus de puissance qu'une forme gagne en évoluant (règle de son grimoire : le rang du sort, puis les points)."""
    bonus = book["rules"]["evolutionPowerBonus"].get(str(stage), {})
    return [{**spell, "power": spell["power"] + bonus.get(str(rank), 0)} if spell["power"] else spell for rank, spell in enumerate(spells, 1)]


def borrowed(forms, lender, rank):
    if isinstance(lender, dict):                       # son nom, son type, son icône, sur le modèle d'un sort de « of » (D121)
        return {**forms[f"BMC-{lender['of']}"]["spells"][rank], **{key: value for key, value in lender.items() if key != "of"}}
    code, *name = [lender] if isinstance(lender, str) else lender
    spell = forms[f"BMC-{code}"]["spells"][rank]
    return {**spell, "name": name[0]} if name else spell


def own(one, book, forms):
    """Une bestiole livrée après le grimoire (D50, D56) : les quatre attaques de sa fiche, chacune sur le modèle d'un sort de base
    du grimoire, puis huit sorts appris : ceux de sa forme d'origine, ou ceux que sa fiche emprunte (learns, un par niveau ; [bestiole, nom]
    quand elle lui donne son propre nom, D112)."""
    record = one["record"]
    basics = [spell for form in book["forms"] for spell in form["spells"][:4]]
    models = [next(one for one in basics if one["cost"] == 0), next(one for one in basics if one["cost"] and one["power"])]
    for effect in record["eff"]:
        models.append(next(one for one in basics if not one["power"] and (one.get("healPct") if effect == "heal" else one.get("modifier") == effect)))
    kinds = ["Neutre", record["t"], "Technique", "Technique"]
    spells = [{**model, "name": name, "kind": kind, "id": one["icons"][i] if "icons" in one else f"{record['code']}-{i + 1:02}"} for i, (model, name, kind) in enumerate(zip(models, record["moves"], kinds))]
    for stage in range(2, record["stade"]):
        spells = stronger(spells, book, stage)
    spells += forms[one["from"]]["spells"][4:] if one.get("from") else [borrowed(forms, lender, rank) for rank, lender in enumerate(one["learns"], 4)]
    spells = stronger(spells, book, record["stade"])
    immune = [status for kind in record["types"].split("/") for status in book["rules"]["defaultImmunity"][kind]]
    return {"spells": spells, "immunities": one.get("immunities", immune[:book["rules"]["immunityLimit"]])}


def spell_book(records, new):
    book = json.loads(BOOK.read_text(encoding="utf-8"))
    forms = {one["code"]: one for one in book["forms"]}
    for one in new:
        forms[one["record"]["code"]] = own(one, book, forms)
    out = {}
    for record in records:
        form = forms[record["code"]]
        out[record["code"]] = {"spells": [{key: value for key, value in spell.items() if key not in UNUSED} for spell in form["spells"]], "immunities": form["immunities"]}
    return {"rules": rules(book), "forms": out}
