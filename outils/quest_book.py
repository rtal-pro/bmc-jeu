"""Les quêtes de Rodolphe (D59, D61) : ses fiches et son journal, lus dans son zip, seule source ; src/core/quest_steps.json y ajoute
l'habitant, les étapes et les répliques. Le journal s'affiche dans un cadre (src/app/journal.js) ; ses seules retouches sont les PATCHES,
chacune vérifiée : un texte introuvable arrête l'assemblage."""
import base64, io, json, pathlib, re, zipfile

import fight_screen
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
BOOK = ROOT / "zone 1/BMC_Quetes_Z01_V03.zip"
PATCHES = [
    # la partie coche, pas le joueur ; une quête jamais proposée ne se montre pas
    ("try{state=JSON.parse(localStorage.getItem(key))||{}}catch{$('#storage').hidden=false}", "const JEU=frameElement.game;state=JSON.parse(JEU.state());quests.push(...JEU.missions);cur=Math.max(0,quests.findIndex(q=>q.id===JEU.tracked()));"),
    ("function save(){try{localStorage.setItem(key,JSON.stringify(state))}catch{$('#storage').hidden=false}}", "function save(){}"),
    ("visible=quests.map((q,i)=>i).filter(i=>(", "visible=quests.map((q,i)=>i).filter(i=>statusOf(i)>0&&("),
    ("for(let n of new Set(quests.map(q=>q.pnj)))", "for(let n of new Set(quests.filter((q,i)=>statusOf(i)>0).map(q=>q.pnj)))"),
    ('<button data-f="0">À faire</button>', ""),
    ("Aucune quête pour ce filtre.<br><br><button id=\"all\">Voir les 20 quêtes</button>", "Aucune quête ici pour le moment.<br>Parle aux habitants : une bulle montre ceux qui ont besoin de toi."),
    ("fiche.innerHTML='<p>Choisis un autre filtre pour consulter les fiches.</p>';return", "fiche.innerHTML='<p>Tes quêtes s’écriront ici.</p>';return"),
    ("'<span><b>'+v.quantite+' ×</b> '+v.nom+'</span>'", "'<span><b>'+(JEU.had(q.id,k)??v.quantite+' ×')+'</b> '+v.nom+'</span>'"),
    ("<small>'+q.id+'</small>", "<small>'+(i>19?'Mission':q.id)+'</small>"),
    ("<div class=\"line over\">'+q.id+' · '+q.categorie", "<div class=\"line over\">'+(cur>19?'':q.id+' · ')+q.categorie"),
    ("q.ressources.map(v=>", "q.ressources.map((v,k)=>"),
    ("'<div class=\"actions\">'+(s?'<button class=\"minor\" data-s=\"'+(s-1)+'\">'+(s===2?'Rouvrir':'Abandonner')+'</button>':'')+(s!==2?'<button class=\"primary\" data-s=\"'+(s+1)+'\">'+(s?'Marquer comme terminée':'Accepter la quête')+'</button>':'<strong style=\"color:var(--lagon)\">✓ Terminée</strong>')+'</div>",
     "(s===2?'<div class=\"actions\"><strong style=\"color:var(--lagon)\">✓ Terminée</strong></div>':JEU.tracked()===q.id?'<div class=\"actions\"><strong style=\"color:var(--or)\">★ Quête suivie</strong></div>':'<div class=\"actions\"><button class=\"primary\" id=\"suivre\">★ Suivre cette quête</button></div>')+'"),
    # l'étape en cours est mise en avant, celles d'avant sont cochées (D60)
    ("q.objectifs.map(o=>'<li>'+o+'</li>')", "q.objectifs.map((o,k)=>'<li class=\"'+(k<JEU.step(q.id)?'fait':k===JEU.step(q.id)?'encours':'apres')+'\">'+o+'</li>')"),
    ("if(b.id==='comp')return $('#plan').showModal();", "if(b.id==='suivre'){JEU.follow(quests[cur].id);draw();return}\n if(b.id==='comp')return $('#plan').showModal();"),
    ("(locked(i)?'◆':['','●','✓'][s])", "(quests[i].id===JEU.tracked()?'<b style=\"color:#ffcf67\">★</b>':['','●','✓'][s])"),
    ("quests.map((q,i)=>'<b class=", "quests.slice(0,20).map((q,i)=>'<b class="),
    # une mission à nous n'a pas de case dans sa planche d'icônes : le dessin de l'objet qu'elle donne
    ("const icon=i=>'", "const icon=i=>i>19?'<span aria-hidden=\"true\" class=\"icon\" style=\"mix-blend-mode:normal;background:url('+JEU.picture(quests[i].image)+') center/72% no-repeat\"></span>':'"),
    ("@media(min-width:881px) and (max-width:1100px)", "li.fait{color:#8fb6ad}li.fait:before{content:'✓';color:#0a1c26;background:var(--lagon)}li.encours{color:#fff3d6;font-weight:bold}li.encours:before{background:var(--or);color:#19202a;border-color:#ffe6a4}li.apres{opacity:.55}\n@media(min-width:881px) and (max-width:1100px)"),
    ("if(s===1&&story.given)html+='<div class=\"actions\"><select id=\"choice\"", "if(false)html+='<div class=\"actions\"><select id=\"choice\""),
    ('<span>Suivi manuel · Sauvegarde locale</span><button id="clear">Réinitialiser</button>', '<span id="renom"></span><button id="clear" class="primary" style="flex:none;padding:10px 22px;font-size:16px">Fermer</button>'),
    ("$('#clear').onclick=()=>{$('#reset').returnValue='';$('#reset').showModal()};", "$('#clear').onclick=()=>JEU.close();$('#renom').textContent='Réputation au village : '+JEU.reputation+' / 100';"),
    # la quête principale (D61) : la partie la joue, son journal la raconte ; il s'ouvre à la page demandée
    ("const old=JSON.parse(localStorage.getItem(mainKey));", "const old=JEU.story();"),
    ("try{localStorage.setItem(mainKey,JSON.stringify(story))}catch{$('#storage').hidden=false}", ""),
    ("preview=0,mode='story';", "preview=0,mode=JEU.page;"),
    ("const act=(a,t,cl='primary')=>'<button", "const act=(a,t,cl='primary')=>a!=='side'?'':'<button"),
    ("'<button data-act=\"'+a+'\" class=\"questbtn\"><strong>'+t+'</strong>'+s+'</button>'", "'<div class=\"path\"><strong>'+t+'</strong><br>'+s+'</div>'"),
    ("<p class=\"tip\">Suivi manuel du journal. Les événements se jouent sur la carte de BMC.</p>", ""),
    ("'</div><footer><span>Suivi manuel · Sauvegarde locale</span>'", "'</div><footer><span></span><button class=\"primary\" style=\"padding:10px 22px;font-size:16px\" onclick=\"JEU.close()\">Fermer</button>'"),
    # la fiche d'un habitant ne montre que ses quêtes déjà proposées ; ses 23 petites quêtes du village ne se jouent pas encore
    (".filter(([q])=>q.portrait===id||q.intervenants?.includes(id))", ".filter(([q,i])=>statusOf(i)>0&&(q.portrait===id||q.intervenants?.includes(id)))"),
    ("v=villagers.find(v=>v.portrait===id);", "v=null;"),
]


def picture(data):
    """Son image au format WebP sans perte : les mêmes points, en plus léger."""
    out = io.BytesIO()
    Image.open(io.BytesIO(data)).save(out, "WEBP", lossless=True, quality=80, method=4)
    return "data:image/webp;base64," + base64.b64encode(out.getvalue()).decode("ascii")


def once(text, old, new):
    if text.count(old) != 1:
        raise SystemExit(f"journal des quêtes : retouche introuvable dans sa page : {old[:80]}")
    return text.replace(old, new)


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
        made["title"] = card["titre"]
        bricks = sum(count for item, count in one["reward"].get("items", []) if item == "brick")
        if bricks and f"{bricks} briques" not in card["recompense"]:
            raise SystemExit(f"quête {name} : {bricks} briques, mais sa fiche dit « {card['recompense']} »")
    for step in made.get("steps", []):
        if step.get("needs") == "ressources":
            step["needs"] = [{**things[found["id"]], "count": found["quantite"]} for found in card["ressources"]]
        for fish in step.get("fish", []):
            if not any(fish["name"] in line for line in made["objectives"]):
                raise SystemExit(f"quête {name} : {fish['name']} n'est pas dans ses objectifs")
        if step.get("team") == "equipe":
            codes = fight_screen.codes()
            step["team"] = [{"code": codes[foe["nom"]], "name": foe["nom"], "level": foe["niveau"]} for foe in card["equipe"]]
        if step.get("near") == "ressources":
            step["near"] = [things[found["id"]]["decor"] for found in card["ressources"]]
    return made


def mission(name, one, people):
    """Une mission à nous, dans la forme de ses fiches, pour son journal."""
    needs = next((step["needs"] for step in one.get("steps", []) if "needs" in step), [])
    items = (ROOT / "src/core/items.js").read_text(encoding="utf-8")
    label = lambda item: re.search(r'^\s+%s: \{ name: "([^"]+)"' % item, items, re.M).group(1)
    return {"id": name, "titre": one["title"], "pnj": people[one["giver"]].split(", ")[-1].capitalize().replace("Papa", "Père"), "portrait": one["portrait"], "categorie": "Mission", "difficulte": 1, "resume": one["summary"], "objectifs": one["objectives"],
            "ressources": [{"nom": label(need["item"]), "quantite": need["count"]} for need in needs], "choix": [], "recompense": one["rewardText"], "equipe": [],
            "image": (one.get("gift") or one["reward"])["tool"]}


# L'habitant et son portrait portent le même nom, à ceci près.
FACES = {"papa": "pere", "maman": "mere", "minot": "le_minot", "pecheur-1": "pecheur_01", "pecheur-2": "pecheur_02", "pecheur-3": "pecheur_03", "habitant-4": "habitant_04"}
FACELESS = {"pepere-marcel"}                    # pas dans sa planche


def faces(archive, people):
    """Ses portraits, et la case de chaque habitant : l'encart de parole (D66, src/app/speech.js) et son journal les montrent."""
    cells = {one["id"]: one["index"] for one in json.loads(archive.read("pnj/portraits.json"))["portraits"]}
    return {"sheet": picture(archive.read("pnj/PNJ_128.png")), "cells": {who: cells[FACES.get(who, who.replace("-", "_"))] for who in people if who not in FACELESS}}


def block():
    archive = zipfile.ZipFile(BOOK)
    ours = json.loads((ROOT / "src/core/quest_steps.json").read_text(encoding="utf-8"))
    cards = json.loads(archive.read("quetes.json"))
    people, by_id = residents(), {card["id"]: card for card in cards}
    quests = {name: quest(name, one, by_id, ours["things"], people) for name, one in ours["quests"].items()}
    page = archive.read("index.html").decode("utf-8")
    for old, new in PATCHES:
        page = once(page, old, new)
    for name in ("atlas.png", "marais.png", "compas.png", "principale.png", "objets/objets_64.png"):
        page = once(page, f"'{name}'", f"'{picture(archive.read(name))}'")
    page = once(page, "'pnj/PNJ_128.png'", "'@faces@'")
    page = once(page, "'Marais.woff'", f"'data:font/woff;base64,{base64.b64encode(archive.read('Marais.woff')).decode('ascii')}'")
    prologue = json.loads((ROOT / "src/core/prologue_lines.json").read_text(encoding="utf-8"))
    data = {"faces": faces(archive, people), "prologue": prologue, "quests": quests, "order": [card["id"] for card in cards], "missions": [mission(name, one, people) for name, one in ours["quests"].items() if not one.get("source")], "main": json.loads(archive.read("principale.json")), "journal": page}
    return '<script type="application/json" id="quest-data">' + json.dumps(data, ensure_ascii=False).replace("<", "\\u003c") + "</script>\n"
