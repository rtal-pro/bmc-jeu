"""Le sac, le bestiaire et l'épicerie de Rodolphe (D44, D46), lus tels quels dans son zip, seule source : page, style, scripts, images.
Le jeu l'affiche dans un cadre (src/app/bag_screen.js). Les seules retouches sont les PATCHES ci-dessous, chacun vérifié :
un texte introuvable arrête l'assemblage."""
import base64, json, pathlib, re, zipfile

import levels
from added_creatures import added, book_frame, registry, still
from creature_names import rename
from kit import capture_icons
from trainer_card import grocery

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCREENS = ROOT / "zone 1/BMC, les écrans du jeu (1).zip"
EVOLUTIONS = ROOT / "zone 1/BMC_Evolutions_Starters_V02.zip"      # la cinématique des bestioles de départ (D113)
KEEPER = ROOT / "zone 1/BMC_Refuge_Equipe_V01.zip"      # l'équipe, chez Solange (D115)
SCRIPTS = ("donnees.js", "commun.js", "glisser.js", "sac.js", "bestiaire.js", "boutique.js")
GROCER = 99      # Fricadou, qui tient l'épicerie
# Le menu de l'essai suit l'adresse de la page ; dans un cadre, il garde l'écran choisi en mémoire.
# La page des quêtes, dans ses propres pièces : ses poches, sa liste, sa carte.
QUESTS = '''
<div data-e="quetes"><div class="corps"><div><div class="tabs" id="q-poches"></div><div class="bac"><div class="grid" id="q-grille"></div></div></div>
<aside class="card" id="q-fiche" aria-label="Quête choisie"></aside></div></div>
'''
PATCHES = {
    "commun.js": [
        # les plantes ont leur poche (D70) ; les plus communes ne se vendent pas
        ("const unique=id=>", "POC.push(['plante','Plantes']);Object.assign(OBJ,JEU.plants);\nconst unique=id=>"),
        ("vendable=id=>unique(id)?0:combien(id)", "vendable=id=>unique(id)||OBJ[id][1]==='plante'&&!OBJ[id][3]?0:combien(id)"),
        # plusieurs bestioles de la même espèce : mille de plus par double, le reste est son numéro (D77, src/app/bag_screen.js)
        ("const D=n=>DEX.find(b=>b.n===n)", "const D=n=>DEX.find(b=>b.n===n%1000)"),
        ("GAUCHE.includes(n)", "GAUCHE.includes(b.n)"),
        # une image de son dossier devient une image de la page du jeu
        ('src="img/${n}.png"', 'src="${JEU.file(n)}"'),
        ("for(const t of TOUS)new Image().src='img/t_'+t+'.png';\n", ""),
        ('style="background-image:url(img/${p.k===\'labo\'?\'a\':\'b\'}/${n}.png);', 'style="background-image:url(${JEU.file((p.k===\'labo\'?\'a/\':\'b/\')+n)});'),
        ("im.src='img/num'+i+'.png'", "im.src=JEU.file('num'+i)"),
        ("const vig=(n,k='')=>{const i=D(n).i;", "const vig=(n,k='')=>{const i=D(n).i;if(D(n).seule)return`<i class=\"vig ${k}\" style=\"background:url(${JEU.file('v/'+n)}) center/contain no-repeat\"></i>`;"),
        # un trésor donné fait grandir une stat pour toujours (D49, src/core/training.json)
        ("if(m.pv<1)return null;", "if(m.pv<1)return null;if(JEU.training[id])return grandit(id,n);"),
        # le starter marche sur toute la largeur du sac, téléphone tourné compris (D48)
        ("P.style.right=getComputedStyle(HAUT).position==='absolute'?Math.round(P.parentElement.getBoundingClientRect().right-HAUT.getBoundingClientRect().left)+'px':'';", ""),
        # la même Forme qu'en combat (D45)
        ("const pvMax=(n,lv)=>Math.round(BASE[D(n).rare]*(1+(lv-1)*.07));", "const pvMax=(n,lv)=>JEU.forme(n,lv);"),
        # l'équipe du jeu peut être incomplète
        ("if(S.equipe.length<5)for(const n in S.mon)if(S.equipe.length<5&&!S.equipe.includes(+n))S.equipe.push(+n);\n", ""),
        # dans le jeu, l'épuisette et le filet se gagnent
        ("for(const id of['bll','epu','fip'])if(!S.bag.some(b=>b.id===id))S.bag.push({u:++S.uid,id,n:1,t:0,neu:false});\n", ""),
    ],
    "donnees.js": [
        # les bestioles livrées après ses écrans (D50) : la même ligne que les autres, avec sa propre vignette
        ("].map(([n,nom,type,zone,rare,lieu,evo,spr,prov,nuit],i)=>({n,nom,type,zone,rare,lieu,evo,spr,prov,nuit,i}));",
         "].concat(JEU.added).map(([n,nom,type,zone,rare,lieu,evo,spr,prov,nuit,seule],i)=>({n,nom,type,zone,rare,lieu,evo,spr,prov,nuit,seule,i}));"),
    ],
    "sac.js": [
        ("${p==='nour'?`<button class=\"go\"", "${p==='nour'||JEU.training[b.id]?`<button class=\"go\""),
        ("if(a==='use'){", "if(a==='use'&&JEU.training[b.id]){donner(b.u);return}\nif(a==='use'){"),
        ("const plat=OBJ[b.id][1]==='nour',", "const plat=OBJ[b.id][1]==='nour'||!!JEU.training[b.id],"),
        ("return m.pv<1?'K.-O.':b.id==='sou'", "return m.pv<1?'K.-O.':JEU.training[b.id]?recu(n,b.id)+' / '+JEU.most:b.id==='sou'"),
        # la poche Quête montre ce que Quinquin a vraiment ; vide, elle le dit avec les mots des autres poches
        ("const QST=()=>MIS[S.mis]||MIS[4];", "const QST=()=>[...MIS.flat().filter(q=>S.quetes.includes(q[0])),...S.cueillette];"),
        ("if(S.view==='q'){const Q=QST();", "if(S.view==='q'){const Q=QST();if(!Q.length){$('grid').innerHTML='<p class=\"none\">Cette poche est vide.</p>';$('card').dataset.p='quest';$('card').innerHTML=`<div class=\"ban\">${im('par')}Aucun objet choisi</div><p class=\"eff vide\">Touche un objet pour voir son effet.</p>`;save();return}"),
        ("for(const n of[...Object.keys(OBJ),...MIS.flat().map(q=>q[0]),'cs','dialr'])new Image().src='img/'+n+'.png';\n", ""),
    ],
    "index.html": [
        # son menu, plus les quêtes (D69, src/page/bag_quests.js) et le retour au jeu ; l'épicerie n'y est que chez l'épicière
        ('alt="">Épicerie</a></nav>', 'alt="">Épicerie</a><a href="#quetes"><img src="img/par.png" alt="">Quêtes</a><a href="#jeu" id="retour">Fermer</a></nav>'),
        ('</section>\n\n<div class="depot"', QUESTS + '</section>\n\n<div class="depot"'),
        ("boutique:'Épicerie'};", "boutique:'Épicerie',quetes:'Quêtes'};"),
        ("const e=TITRES[location.hash.slice(1)]?location.hash.slice(1):'sac',t=TITRES[e];", "const e=JEU.screen,t=TITRES[e];"),
        ("addEventListener('hashchange',montre);montre();",
         "document.querySelector('.nav a[href=\"#boutique\"]').hidden=JEU.screen!=='boutique';if(JEU.noBag)document.querySelectorAll('.nav a:is([href=\"#sac\"],[href=\"#bestiaire\"])').forEach(a=>a.hidden=true);document.querySelector('.nav').onclick=e=>{e.preventDefault();const a=e.target.closest('a');if(!a)return;if(a.id==='retour')JEU.close();else{JEU.screen=a.hash.slice(1);montre()}};montre();"),
    ],
    "bestiaire.js": [
        ("let choix=1,", "let choix=S.equipe[0]??DEX[0].n,"),
        ("aria-pressed=\"${b.n===choix}\" aria-label=\"${num(b.n)}", "aria-pressed=\"${b.n===choix%1000}\" aria-label=\"${num(b.n)}"),
        # la fiche dit le niveau, la Forme, les stats et les attaques (D47, src/page/bag_team.js) ; la zone n'y sert à rien
        ("const m=S.mon[b.n],eq=S.equipe.includes(b.n);", "const m=S.mon[choix],eq=S.equipe.includes(choix);if(m){c.innerHTML=FICHE.dessine(b,{n:choix,vue,pre,remplace});return}"),
        ("<p class=\"eff\">${b.zone?'Zone '+b.zone+', '+ZONES[b.zone]+'. ':''}${LIEU[b.lieu]}${b.nuit?', la nuit seulement':''}.${b.prov?' Nom provisoire.':''}</p>\n", ""),
        ("Capture-la pour lire toute sa fiche.", "Aperçue, pas encore à toi. Capture-la pour connaître ses stats et ses attaques."),
        ("${b.zone?'Elle vit dans la zone '+b.zone+', '+ZONES[b.zone]+'.':'Personne ne sait où la trouver.'}", "Tu ne l’as encore jamais croisée."),
        ("ECRANS.bestiaire=()=>{", "window.BESTIAIRE={va,fiche,choisi:()=>choix};ECRANS.bestiaire=()=>{"),
        ('style="background-image:url(img/z${b.zone||2}.png)"><b', 'style="background-image:url(${JEU.file(\'z\'+(b.zone||2))})"><b'),
        ('style="background-image:url(img/z${b.zone||2}.png)">${bete', 'style="background-image:url(${JEU.file(\'z\'+(b.zone||2))})">${bete'),
        # une place libre se prend sans remplacer
        ("if(a==='equipe'||a==='non'){remplace=a==='equipe';fiche()}", "if(a==='equipe'&&S.equipe.length<JEU.places){S.equipe.push(choix);fiche();save()}else if(a==='equipe'||a==='non'){remplace=a==='equipe';fiche()}"),
    ],
}


def once(text, old, new):
    if text.count(old) != 1:
        raise SystemExit(f"écran du sac : endroit introuvable dans sa page : {old[:70]}")
    return text.replace(old, new)


def starter_evolutions():
    """Sa cinématique, telle quelle (D113). Elle écrit elle-même les noms et les seuils : ils doivent être ceux du jeu."""
    archive = zipfile.ZipFile(EVOLUTIONS)
    levels_of = json.loads((ROOT / "src/core/evolution_levels.json").read_text(encoding="utf-8"))
    for pair in json.loads(archive.read("starter-pairs.json")):
        ours = levels_of[pair["from"]]
        if (pair["threshold"], rename(pair["name"]), pair["evolution"]) != (ours["level"], ours["from"], ours["to"]):
            raise SystemExit(f"évolution de {pair['name']} : la livraison dit {pair['evolution']} au niveau {pair['threshold']}, le jeu {ours}")
    return archive.read("BMC_StarterEvolution_V02.js").decode("utf-8")


def keeper_screen():
    """L'écran livré où l'on range son équipe chez Solange (D115) ; src/page/bag_refuge.js l'ouvre."""
    return zipfile.ZipFile(KEEPER).read("BMC_Refuge_Equipe_V01.js").decode("utf-8")


def unseen(name, kept):
    """Les grandes images des bestioles qu'on ne voit jamais restent dans le zip : leur case n'a qu'un « ? »."""
    found = re.fullmatch(r"img/[ab]/(\d+)\.png", name)
    return bool(found) and int(found.group(1)) not in kept


def screen(kept):
    archive = zipfile.ZipFile(SCREENS)
    texts = {name: archive.read(name).decode("utf-8") for name in ("index.html", "jeu.css", *SCRIPTS)}
    texts["boutique.js"] = grocery()                   # l'épicerie aux remises remplace celle de la maquette (D125)
    for name, patches in PATCHES.items():
        for old, new in patches:
            if texts[name].count(old) != 1:
                raise SystemExit(f"écran du sac : retouche introuvable dans {name} : {old[:70]}")
            texts[name] = texts[name].replace(old, new)
    page = texts.pop("index.html")
    page = page.replace('<link rel="stylesheet" href="jeu.css">', f"<style>{texts['jeu.css']}</style>")
    for name in SCRIPTS:
        tag = f'<script src="{name}"></script>'
        if page.count(tag) != 1:
            raise SystemExit(f"écran du sac : {name} n'est plus appelé par sa page")
        page = page.replace(tag, f"<script>{texts[name]}</script>")
    # nos ajouts (D47) : taille fixe, pages au lieu du défilement, moment de la journée
    fit = {kind: (ROOT / f"src/page/bag_fit.{kind}").read_text(encoding="utf-8") for kind in ("css", "js")}
    team = "\n".join((ROOT / f"src/page/{name}.js").read_text(encoding="utf-8") for name in ("bag_team", "bag_refuge", "bag_spells", "bag_quests"))
    page = once(page, "<script>\n{\nconst TITRES", f"<script>{starter_evolutions()}</script><script>{keeper_screen()}</script><script>{team}</script><script>\n{{\nconst TITRES")
    page = page.replace("<script>", "<!--moteur--><script>", 1)
    look = "".join((ROOT / f"src/page/{name}.css").read_text(encoding="utf-8") for name in ("bag_team", "bag_quests"))
    page = page.replace("</head>", f"<style>{fit['css']}{look}</style></head>", 1).replace("</body>", f"<script>{fit['js']}</script></body>", 1)
    files = {name: base64.b64encode(archive.read(name)).decode("ascii") for name in archive.namelist()
             if name.startswith("img/") and not name.endswith("/") and not unseen(name, kept)}
    files.update({f"img/{name}.png": base64.b64encode(capture_icons.picture(name)).decode("ascii") for name in capture_icons.DRAWN})      # D71
    new, numbers = added(), {record["n"]: int(code[4:]) for code, record in registry().items()}
    numbers.update({one["record"]["n"]: int(one["record"]["code"][4:]) for one in new})
    for one in new:                                    # sa vignette (v) et son image de fiche (b), animée si elle vient du carnet
        number, animated = int(one["record"]["code"][4:]), not one["record"].get("atlas")
        if number in kept:
            files[f"img/v/{number}.{'png' if animated else 'svg'}"] = base64.b64encode(still(one)).decode("ascii")
            if not animated:
                files[f"img/b/{number}.svg"] = files[f"img/v/{number}.svg"]
    missing = sorted({name for name in re.findall(r"img/[\w-]+\.\w+", page) if name not in files} - {"img/id.png"})   # id.png n'est qu'un mot de ses commentaires
    if missing:
        raise SystemExit(f"écran du sac : images absentes : {', '.join(missing)}")
    return {"page": page, "files": files, "codes": codes(texts), "added": [row(one["record"], numbers) for one in new]}


def row(record, numbers):
    """Sa ligne du bestiaire (l'ordre est écrit en tête de donnees.js)."""
    rarity = {"Commune": 0, "Rare": 1, "Très rare": 2, "Légendaire": 3}[record["rarete"]]
    met = {"Pêche exclusive": "p", "Terre et pêche": "m", "Terrestre": "t", "Évolution seule": "e", "Offerte": "s"}[record["rencontre"]]
    return [int(record["code"][4:]), record["n"], record["types"], int(record["zone"][1]) if record["zone"][1].isdigit() else 0, rarity, met, numbers.get(record["origine"], 0), 0 if record.get("atlas") else 2, 0, int(record.get("periode") == "nuit"), 1]


def codes(texts):
    """Son code à trois lettres pour chacun de ses 42 objets : les deux listes se rejoignent par le nom."""
    scripts = texts["commun.js"] + texts["sac.js"]
    named = {name.replace("\\'", "'"): code for code, name in re.findall(r"\b(\w{3}):\['((?:[^'\\]|\\.)+)'", scripts)}
    named.update({name: code for code, name in re.findall(r"\b(\w{3}):\[\"([^\"]+)\"", scripts)})
    named.update({name.replace("\\'", "'"): code for code, name in re.findall(r"\['(\w{3})','((?:[^'\\]|\\.)+)'", scripts)})
    things = levels.things()
    lost = [thing["nom"] for thing in things if thing["nom"] not in named]
    if lost or len(things) != 42:
        raise SystemExit(f"écran du sac : objets sans dessin dans l'écran : {lost}")
    return {thing["id"]: named[thing["nom"]] for thing in things}


def training(codes):
    """Les objets qui font grandir une stat (D49), sous ses codes."""
    made = json.loads((ROOT / "src/core/training.json").read_text(encoding="utf-8"))
    return {"training": {codes[name]: one for name, one in made["items"].items()}, "most": made["most"]}


def block(fight):
    # le moteur du combat et ses bestioles, numérotées comme dans le bestiaire : la fiche montre les vraies stats
    made = screen({*fight["fighters"], GROCER})
    data = json.dumps(fight["fighters"], ensure_ascii=False, separators=(",", ":"))
    made["page"] = made["page"].replace("<!--moteur-->", f"<script>const Registre={data};\n{fight.pop('engine')}</script>", 1)
    return '<script type="application/json" id="bag-screen">' + json.dumps({**made, "stats": fight["stats"], "names": {f"BMC-{number:03}": one["n"] for number, one in fight["fighters"].items()}, "frame": book_frame(), "sheets": fight["carnet"], "icons": fight["icons"], "book": fight["book"], "evolve": fight["evolve"], **training(made["codes"])}, ensure_ascii=False).replace("<", "\\u003c") + "</script>\n"
