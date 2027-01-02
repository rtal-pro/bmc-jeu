"""L'écran de combat de Rodolphe (D45), lu tel quel dans son labo V18, seule source : sa page, son style, son moteur, ses
animations, ses images, sa musique. Le jeu l'affiche dans un cadre (src/app/fight_screen.js). Les seules retouches sont les
PATCHES ci-dessous, chacun vérifié : un texte introuvable arrête l'assemblage. Le labo porte 141 bestioles et 24 décors ;
le jeu n'embarque que celles du marais et les décors sauvages où l'on peut se battre."""
import base64, json, pathlib, re, zipfile

from quest_book import picture

import acted_motion
import carnet_motion
import levels
import marsh_motion
import trainers
from kit import capture_icons
from added_creatures import BLOWS, added, cells, data_url, join_families, poses
from spell_book import spell_book

ROOT = pathlib.Path(__file__).resolve().parent.parent
ICONS = ROOT / "zone 1/BMC_Icones_V02.zip"      # ses icônes de sorts et de boutons
DUEL = ROOT / "zone 1/BMC_Ajout_Minot_V18.zip"      # le Minot en duel : ses gestes, son entrée en scène (D62)
SKILLS = ROOT / "zone 1/BMC_Competences_V01.zip"      # la fiche d'une attaque apprise (D114)
RELAY = ROOT / "zone 1/BMC_Relais_V01.zip"      # la relève en plein combat (D117)
LAB = ROOT / "maquettes/labo-combat-v18/index.html"
SCRIPTS = ("bestiaire", "sprites", "moteur", "decors", "gabarits", "capture", "acteurs", "effets", "rencontres", "jeu")
LEVEL = levels.level()                          # la zone jouée : ses bestioles, ses décors de combat (D75)
PLACES = LEVEL["fight"]["places"]
PATCHES = {
    "capture": [
        # équipe complète : c'est Quinquin qui dira où elle va (D77)
        ("'Bienvenue au refuge !'", "'Elle est à toi !'"),
        # l'épuisette s'abat sur la bestiole au lieu de passer dessous (D71, src/page/fight_net.js)
        ("const durees=[3080,3340,3610];", "const durees=[3700,3340,3610];"),
        ("   rencontre(ctx,p,a,f,copier,ombre,rides,stable,u,v);\n  }else{", "   rencontre(ctx,p,a,f,copier,ombre,rides,stable,u,v);\n  }else if(outil===0){\n   epuisette(ctx,{p,a,f,u,stable,copier,ombre,rides,sol,centre,temps:u*durees[0]});\n  }else{"),
    ],
    "rencontres": [
        # la première debout de l'équipe ouvre le combat ; plusieurs de la même espèce peuvent être à lui (D77)
        ("if(camp!=='joueur'||r.acces==='Minot')return false;", "return camp==='joueur'&&id===JEU.lead;"),
        ("  return r.acces!=='équipe'||!!p?.prises[id]&&p.equipe.includes(id);\n", ""),
        ("if(p.prises[id]&&legendaire(id))return [];", "if(JEU.owned(id)&&legendaire(id))return [];"),
        ("  if(!ancien){\n   p.respect=", "  {\n   if(!JEU.owned(id))p.respect="),
        # les aliments et les outils sont ceux du sac
        ("return outils.map((nom,i)=>({nom,taux:bareme[R[id].rarete][i]}));",
         # l'épuisette suit l'écart de niveau avec celle qui combat (D95) ; le filet et la cage gardent son barème
         "return outils.map((nom,i)=>({nom,taux:i?bareme[R[id].rarete][i]:JEU.net(f.niveau,s.acteurs[0].niveau),stock:JEU.tools[i]?undefined:0}));"),
        ("else{c.stock[i]--;", "else{c.stock[i]--;JEU.eat(i);"),
        ("p.equipe.length<5", "JEU.room()"),
    ],
    "acteurs": [
        # la même vignette, mais qui respire : ses images de repos, à leur rythme
        (" async function chargerDuel(ids){", """ let vivant=0;
 async function vivante(c,id){
   const moi=++vivant,p=Planches.acteurs[id][1],vues=await Promise.all(p.idle.map(cadre)),g=c.getContext('2d');
   const s=Math.min(...vues.map(f=>Math.min((c.width-4)/f.w,(c.height-12)/f.h)));
   const image=t=>{
     if(moi!==vivant||!c.isConnected)return;
     if(c.offsetParent){
       const f=vues[Math.floor(t/140)%vues.length],saut=vues.length>1?0:Math.abs(Math.sin(t/260))*8;
       g.clearRect(0,0,c.width,c.height);copier(g,f,c.width/2,c.height-2-saut,s,!p.flip);
     }
     requestAnimationFrame(image);
   };
   requestAnimationFrame(image);
 }
 async function chargerDuel(ids){"""),
        ("miniature,", "miniature,vivante,"),
        ("if(Terrains.sauvage||!atlas.naturalWidth)return;", "if(Terrains.sauvage||JEU.foe.name&&!JEU.foe.trainer||!atlas.naturalWidth)return;"),
    ],
    "jeu": [
        # qui se bat, où, à quelle heure : la partie le dit
        ("const ids=[0,4],", "const ids=[JEU.lead,JEU.rival],"),
        ("sauvage:4};", "sauvage:JEU.rival};"),
        # le duel du Minot (D62) : sa bestiole colore son entrée, et on ne le quitte pas en route
        (" ajusterDuo();\n duelActif=false;", " ajusterDuo();\n $('terrain').dataset.element=Registre[ids[1]].types;\n duelActif=false;"),
        ("if(!autorise(ids[0],0))ids[0]=0;", "if(!autorise(ids[0],0))ids[0]=JEU.lead;"),
        ("changerTerrain(Terrains.choix);\nwindow.BMC", "changerTerrain({mode:JEU.mode,lieu:JEU.place,heure:JEU.hour});\nwindow.BMC"),
        # ses stats comptent les objets reçus (D49) ; on change d'équipe au refuge du village, pas ici
        ("p=refuge.prises[id],f=Duel.acteur(id,p),actif", "p=refuge.prises[id],f=JEU.grown(Duel.acteur(id,p)),actif"),
        ("$('ouvrirRefuge').hidden=n!=='prepa'||!Terrains.sauvage;", "$('ouvrirRefuge').hidden=true;"),
        # la bestiole garde la Forme et l'humeur de la rencontre
        ("etat.rencontre=Terrains.choix;", "etat.rencontre=Terrains.choix;etat.acteurs[0].un=JEU.leader;JEU.tired(etat.acteurs[1]);JEU.rested(etat.acteurs[0]);JEU.armed(etat.acteurs[0],Duel.equiper);"),
        ("A.debut(etat,refuge);", "A.debut(etat,refuge);JEU.mood(etat.contact);"),
        # seules les images du marais sont embarquées
        ("$('collection').append(btn);Scene.miniature(btn.firstChild,i);", "$('collection').append(btn);if(autorise(i,0))Scene.miniature(btn.firstChild,i);"),
        ("audio=$('musique');", "audio=$('musique');audio.src=JEU.music;"),
        ("document.addEventListener('visibilitychange',jouerSon);", "document.addEventListener('visibilitychange',jouerSon);document.addEventListener('click',()=>{if(audio.paused)jouerSon()});"),
        # une icône par attaque, celle de ce qu'elle fait
        ("const pic=i===0?'griffe':i===1?(a.type==='Flotte'?'vague':types[a.type]):['counter','couenne'].includes(eff)?'bouclier':eff==='heal'?'feuille':eff==='patate'?'griffe':'vent';", "const s=Duel.coup(a,i),pic=JEU.icons.attacks[r.code][a.sorts[i]];el.hidden=!s;if(!s)return;"),
        # les sorts du grimoire (D51) : quatre au choix, l'ultime, et passer son tour ; un coup préparé part tout seul
        ("const cout=Duel.cout[i],ok=Duel.dispo(a,i),eff=r.eff[i-2];", "const ok=Duel.dispo(a,i);"),
        ("const d=i<2?Duel.force(a,b,i)+' dégâts · '+Duel.precision(a,b,i)+' %'+(i===0?' · +1 Jus si touché':' · ×'+Duel.coefficient(a,b,i).toFixed(2).replace('.',',')):Duel.description[eff]+(eff==='heal'?'':' · 3 tours');", "const cout=Duel.cout(a,i),d=Duel.resume(a,b,i);"),
        ("'</span><span>'+r.moves[i]+'<span class=\"detail\">'+d+'</span></span><span class=\"cout '+(i===0?'gratuit':'')+'\">'+(ok?cout+' Jus':'Manque '+(cout-a.jus)+' Jus')+'</span>';", "'</span><span>'+s.name+'<span class=\"detail\">'+d+'</span></span><span class=\"cout '+(cout?'':'gratuit')+'\">'+(ok?cout+' Jus':Duel.refus(a,i))+'</span>';"),
        ("el.setAttribute('aria-label',r.moves[i]+', '+d+', '+cout+' Jus'+(ok?'':', Jus insuffisant'));", "el.setAttribute('aria-label',s.name+', '+d+', '+cout+' Jus'+(ok?'':', '+Duel.refus(a,i)));"),
        ("pointer(boutons[vise].disabled?0:vise,clavier);", "const libre=[vise,0,1,2,3,4].find(i=>!boutons[i].hidden&&!boutons[i].disabled);pointer(libre??0,clavier&&libre!==undefined);if(clavier&&libre===undefined)$('passerTour').focus();"),
        ("const boutons=Array.from({length:4},", "$('passerTour').onclick=()=>lancer(Duel.PASSER);\nconst boutons=Array.from({length:Duel.regles.ultimateSlot},"),
        ("vise=index;await executer(calcul);", "vise=Math.max(0,index);await executer(calcul);"),
        ("['Digit1','Digit2','Digit3','Digit4'].indexOf(e.code);", "['Digit1','Digit2','Digit3','Digit4','Digit5'].indexOf(e.code);"),
        ("if(validation&&document.activeElement!==$('retour'))", "if(validation&&!['retour','passerTour'].includes(document.activeElement.id))"),
        ("const next=[vise^adj,vise^(3-adj),vise^3,vise].find(i=>!boutons[i].disabled);", "const next=(vise>3?[1,3,0,2]:adj===1&&vise&1&&!boutons[4].hidden&&!boutons[4].disabled?[4]:[vise^adj,vise^(3-adj),vise^3]).find(i=>!boutons[i].hidden&&!boutons[i].disabled)??vise;"),
        ("await FX.capacite(p,reduit.matches);", "if(!p.muet)await FX.capacite(p,reduit.matches);"),
        ("  else{\n   accueil(false);", "  else if(etat.acteurs[0].prep)await executer(Duel.jouer(etat,0));\n  else{\n   accueil(false);"),
        ("Object.entries(f.effets).map(([q,n])=>'<span class=\"'+(q==='pifDown'?'malus':'')+'\" title=\"'+Duel.description[q]+'\">'+Duel.pastilles[q]+' '+n+' t</span>').join('');", "Duel.etiquettes(f);"),
        (" const note=actifs.length?", " actifs.push(...duo.flatMap((f,k)=>f.statuts.map(s=>(a.nom===b.nom?labels[k]:f.nom)+' · '+s.nom+' : '+Duel.regles.status[s.nom].description)));\n const note=actifs.length?"),
        ("document.querySelectorAll('[data-pic]').forEach(x=>x.innerHTML=icone(x.dataset.pic));", "Object.assign(dessins,JEU.icons.drawings);document.querySelectorAll('[data-pic]').forEach(x=>x.innerHTML=icone(x.dataset.pic));"),
        # une bestiole à deux types porte l'icône du premier
        ("'Ferraille/Braise':'forge'};", "'Ferraille/Braise':'forge'};for(const r of Registre)types[r.types]??=types[r.t];"),
        # la fiche de capture : la bestiole bouge, son type, son niveau et son XP ont leurs cadres
        ("$('typePrise').textContent=r.types+' · Niv. '+p.niveau+' · XP '+xpTexte(p);", "$('typePrise').innerHTML='<span class=\"plaque\" data-t=\"'+r.t+'\"><span data-pic>'+icone(types[r.types])+'</span>'+r.types+'</span><span class=\"plaque or\">Niv. '+p.niveau+'</span><span class=\"plaque xp\"><span>XP</span><i><u style=\"width:'+(Duel.seuilXP(p.niveau)?100*p.xp/Duel.seuilXP(p.niveau):100)+'%\"></u></i>'+xpTexte(p)+'</span>';"),
        ("infos.map(([nom],i)=>'<div>'+nom+' <b>'", "infos.map(([nom],i)=>'<div><span data-pic>'+icone(['coeur','gant','bouclier','eclair','cible','goutte'][i])+'</span>'+nom+' <b>'"),
        ("r.moves.map(n=>'<span>'+n+'</span>')", "f.sorts.slice(0,Duel.regles.slots).map(i=>'<span><span data-pic>'+icone(JEU.icons.attacks[r.code][i])+'</span>'+Duel.sorts(id)[i].name+'</span>')"),
        ("Scene.miniature($('imagePrise'),id,0);", "Scene.vivante($('imagePrise'),id);"),
        # sans équipière à choisir, le combat commence tout de suite
        ("if(await Scene.chargerDuel(ids))$('jouer').disabled=false;", "if(await Scene.chargerDuel(ids)){$('jouer').disabled=false;if(JEU.ready(refuge.equipe.length))depart()}"),
        ("}catch(e){console.error(e);$('jouer').textContent='Réessayer';", "}catch(e){JEU.ready(1);console.error(e);$('jouer').textContent='Réessayer';"),
        # changer de combat devient quitter le combat
        ("sauvage?'Changer le combat':'Changer le duel'", "sauvage?'Quitter le combat':'Quitter le duel'"),
        # combien il en reste de chaque côté (D68), à côté du niveau
        ("<div class=\"niveaubande\">Niv. '+f.niveau+'</div>'+", "<div class=\"niveaubande\">Niv. '+f.niveau+'<span class=\"reste\" role=\"img\"></span></div>'+"),
        ("box.querySelector('.bonus').innerHTML=Duel.etiquettes(f);", "box.querySelector('.bonus').innerHTML=Duel.etiquettes(f);compter(box.querySelector('.reste'),f,k);"),
        # les duels des habitants (D64) : leur nom, leur bestiole et son niveau ; derrière elle, le Minot, ou l'habitant qui a sa planche (outils/trainers.py)
        ("!Terrains.sauvage&&contreAuto&&cible>=0", "!Terrains.sauvage&&!JEU.foe.name&&contreAuto&&cible>=0"),
        ("const adversaires={duel:", "const adversaires={duel:JEU.foe.name?JEU.rival:"),
        ("$('voirDuos').hidden=n!=='prepa'||Terrains.sauvage;", "$('voirDuos').hidden=true;"),
        ("ids[1]===A.contre(ids[0])?'Minot · Contre'", "!JEU.foe.name&&ids[1]===A.contre(ids[0])?'Minot · Contre'"),
        ("labels[1]=sauvage?'Sauvage':'Le Minot';", "labels[1]=sauvage?'Sauvage':JEU.foe.name??'Le Minot';"),
        ("'Duel contre le Minot')", "'Duel contre '+(JEU.foe.name??'le Minot').replace(/^Le /,'le '))"),
        ("$('bleu').textContent=sauvage?'Sauvage':'Le Minot';", "$('bleu').textContent=sauvage?'Sauvage':JEU.foe.name??'Le Minot';"),
        ("$('bleu').textContent=Terrains.sauvage?Registre[ids[1]].n:'Le Minot';", "$('bleu').textContent=Terrains.sauvage?Registre[ids[1]].n:JEU.foe.name??'Le Minot';"),
        ("' apparaît !':'Le Minot te défie !'", "' apparaît !':(JEU.foe.name??'Le Minot')+(JEU.foe.round?' envoie '+Registre[ids[1]].n+' !':' te défie !')"),
        ("niveauAdverse=null;", "niveauAdverse=JEU.foe.level??null;"),
        ("$('nouveau').hidden=n==='prepa'||(n==='message'&&!etat.termine);", "$('nouveau').hidden=(n==='message'||!Terrains.sauvage)&&!etat?.termine;"),
        ("$('nouveau').onclick=()=>etat.termine?preparer():", "$('nouveau').onclick=()=>etat.termine||mode==='prepa'?JEU.leave(etat):"),
        ("$('quitter').onclick=()=>{$('confirmation').close();preparer()};", "$('quitter').onclick=()=>{$('confirmation').close();JEU.leave(etat)};"),
        ("$('rejouer').focus({preventScroll:true});", "try{await instruire(gain)}finally{sortir(gain?.niveaux?1900:1100)}"),
        # l'expérience gagnée monte pendant la fin de combat (D73, src/page/fight_gain.js) ; un combat interrompu fait sortir aussi
        ("try{await FX.fin(g,reduit.matches)}", "try{await Promise.all([FX.fin(g,reduit.matches),montrerGain(gain)])}"),
        ("raconter('Pause','Action interrompue.','Relance le duel.');$('nouveau').hidden=$('rejouer').hidden=false}", f"raconter('Pause','Action interrompue.','{LEVEL['fight']['back']}');sortir(1700)}}"),
        ("['Quinquin glisse l’épuisette sous la bestiole…',", "['Quinquin abat l’épuisette sur la bestiole…',"),
        ("if(mode!=='menu')return;\n if(k==='escape'", "if(mode!=='menu')return;\n if(releve&&choisirReleve(e,k,validation))return;\n if(k==='escape'"),
        ("async function lancer(index){\n if(mode!=='menu')return;", "async function lancer(index){\n if(mode!=='menu')return;\n if(releve){relayer(index);return}"),
        # changer de bestiole (D54, src/page/fight_relay.js) : à la place d'un tour, ou quand la sienne est K.-O.
        ("vise=0;journal=[];", "vise=0;journal=[];releve=null;banc={};"),
        ("$('sac').hidden=$('equipeInactive').hidden=sauvage;", "$('sac').hidden=true;boutonEquipe();"),
        ("if(etat.termine)await terminer();", "if(etat.termine&&etat.gagnant===1&&remplacantes().length){etat.termine=false;etat.tour++;JEU.bench(etat.acteurs[0]);appeler(true)}\n  else if(etat.termine)await terminer();"),
        ("document.activeElement!==$('adopter')&&", "document.activeElement!==$('adopter')&&document.activeElement!==$('equipeInactive')&&"),
        ("$('retour').onclick=()=>accueil(true);", "$('retour').onclick=()=>releve?renoncer():accueil(true);"),
        ("if(k==='escape'||k==='backspace'){e.preventDefault();accueil(true);return}", "if(k==='escape'||k==='backspace'){e.preventDefault();$('retour').click();return}"),
        ("$('fermerPrise').onclick=$('continuerPrise').onclick=()=>$('fichePrise').close();",
         "$('fermerPrise').onclick=$('continuerPrise').onclick=()=>{$('fichePrise').close();if(mode!=='prepa')JEU.leave(etat)};"),
        # recrutée au combat : la scène et la fiche livrées (D118, src/app/welcome.js) ; la fiche du labo ne sert qu'à une espèce qu'elles ignorent
        (" fichePrise(f.id,true);", " if(await JEU.welcome(essai.i)){JEU.leave(etat);return}\n fichePrise(f.id,true);"),
        ("prepa.forEach((b,k)=>b.onclick=()=>galerie(k));", "prepa[0].onclick=()=>galerie(0);"),
        # l'expérience va à celle qui se bat ; équipe pleine, la rencontre demande ensuite où va la nouvelle (D77, src/wild/meeting.js)
        ("if(gain)sauvegarder(etat.acteurs[0].id,gain);", "if(gain)JEU.gain(etat.acteurs[0].un,Duel.progression(gain));"),
        ("possede=refuge.prises[id],", "possede=JEU.owned(id),"),
        ("?'Équipe':'Refuge'}", "?'Équipe':'Équipe complète'}"),
        ("' rejoint '+(refuge.equipe.includes(f.id)?'ton équipe.':'le refuge.')", "(refuge.equipe.includes(f.id)?' rejoint ton équipe.':' est à toi !')"),
        # un outil qui n'est pas dans le sac
        (":'Réutilisable')", ":v.stock===0?'Pas dans ton sac':'Réutilisable')"),
        ("'Plus de portion adaptée pour cette rencontre.'", "(ad?'Rien dans ton sac ne lui plaît.':'Il te faut un outil de capture.')"),
        ("$('tenter').disabled=true;$('tenter').textContent='Offrir'", "$('tenter').disabled=true;$('tenter').textContent=ad?'Offrir':'Utiliser'"),
    ],
}


def codes():
    """Le code de chaque bestiole de son labo, par nom : ses fiches de quête nomment les équipes (outils/quest_book.py)."""
    page, mark = LAB.read_text(encoding="utf-8"), "const Registre = "
    return {one["n"]: one["code"] for one in json.JSONDecoder().raw_decode(page, page.index(mark) + len(mark))[0]}


def once(text, old, new, where):
    if text.count(old) != 1:
        raise SystemExit(f"écran de combat : retouche introuvable dans {where} : {old[:70]}")
    return text.replace(old, new)


def relay():
    """La relève livrée (D117), en deux morceaux : son film, qui se joue dans la scène du combat, et l'échange des deux bestioles."""
    parts = zipfile.ZipFile(RELAY).read("BMC_Relais_V01.js").decode("utf-8").split("let passageBMC=false;")
    if len(parts) != 2:
        raise SystemExit("écran de combat : la relève livrée ne se coupe plus en deux")
    # la première image peut dater d'un instant avant le départ : le temps était négatif, et le film s'annulait
    parts[0] = once(parts[0], "let t=now-start;", "let t=Math.max(0,now-start);", "la relève")
    return parts[0], "let passageBMC=false;" + parts[1]


def screen():
    page = LAB.read_text(encoding="utf-8")
    found = re.findall(r"<script>\n(.*?)\n</script>", page, re.S)
    if len(found) != len(SCRIPTS):
        raise SystemExit(f"écran de combat : {len(found)} scripts dans le labo, {len(SCRIPTS)} attendus")
    texts, whole = dict(zip(SCRIPTS, found)), dict(zip(SCRIPTS, found))
    minot = duel(texts)
    # dans cet ordre : celles du marais (D106) se posent sur celles du carnet
    steps = (PATCHES, carnet_motion.patches(), marsh_motion.patches(), acted_motion.patches())
    for name in {name for step in steps for name in step}:
        for old, new in [pair for step in steps for pair in step.get(name, [])]:
            texts[name] = once(texts[name], old, new, name)

    film, swap = relay()
    scene = "return {chargerDuel,miniature,vivante,etape,visee"
    texts["acteurs"] = once(texts["acteurs"], scene, f"{film}\n {scene},relaisFilm", "acteurs")
    lesson = zipfile.ZipFile(SKILLS).read("BMC_Competences_V01.js").decode("utf-8") + "\n" + swap + "\n"
    lesson += "".join((ROOT / f"src/page/{name}.js").read_text(encoding="utf-8") for name in ("fight_relay", "fight_lesson", "fight_gain"))
    texts["jeu"] = once(texts["jeu"], "\nwindow.BMC=", "\n" + lesson + "window.BMC=", "jeu")
    texts["capture"] = once(texts["capture"], " function dessiner(ctx,p,temps,a,f,copier,ombre,rides,stable){", (ROOT / "src/page/fight_net.js").read_text(encoding="utf-8") + " function dessiner(ctx,p,temps,a,f,copier,ombre,rides,stable){", "capture")
    engine = texts["moteur"] = spells(texts["moteur"])

    # Les planches des bestioles : celles du marais (et Chiconou), sans toucher à leur numéro.
    records = json.loads(re.search(r"const Registre = (\[.*\]);?", texts["bestiaire"], re.S).group(1))
    new = added()
    records += [one["record"] for one in new]
    join_families(records)
    texts["bestiaire"] = re.sub(r"const Registre = \[.*\]", lambda _: "const Registre = " + json.dumps(records, ensure_ascii=False, separators=(",", ":")), texts["bestiaire"], count=1, flags=re.S)
    kept = [i for i, one in enumerate(records) if one["zone"].startswith(LEVEL["zone"]) and one["categorie"] == "Base" and not one.get("acces")]
    # et les formes en lesquelles elles évoluent (D48)
    named = {one["n"]: i for i, one in enumerate(records)}
    for i in kept:
        if records[i]["evolution"] in named:
            kept.append(named[records[i]["evolution"]])
    # celles du Minot, une par bestiole de départ : elles se battent, mais ne sont ni au bestiaire ni dans le marais (D62)
    foes = [i for i, one in enumerate(records) if one.get("acces") == "Minot" and one["stade"] == 1]
    sheets = json.loads(re.search(r"const Planches=(\{.*\});?", texts["sprites"], re.S).group(1))
    for one in new:
        sheets["sources"].append(data_url(one["atlas"]))
        sheets["acteurs"].append(poses(one, len(sheets["sources"]) - 1))
        if not one["record"].get("atlas"):
            sheets["frappes"][one["record"]["code"]] = cells(len(sheets["sources"]) - 1, BLOWS)
    # les bestioles retravaillées du marais (D106) quittent leurs anciennes planches ; leurs poses s'installent dans la page
    places, redrawn = {one["code"]: i for i, one in enumerate(records)}, {}
    for code, sheet in marsh_motion.sheets().items():
        sheets["sources"].append(sheet)
        redrawn[code] = len(sheets["sources"]) - 1
        sheets["acteurs"][places[code]] = None
        for old in ("frappes", "grands"):
            sheets[old].pop(code, None)
    # celles qui ont leurs propres animations (D112) gardent leur planche pour leurs vignettes, et jouent sur leur atlas
    acted = {}
    for code, sheet in acted_motion.sheets(new).items():
        sheets["sources"].append(sheet)
        acted[code] = len(sheets["sources"]) - 1
    used = {*redrawn.values(), *acted.values()}

    def walk(cell):
        if isinstance(cell, list) and len(cell) == 5 and all(isinstance(one, (int, float)) for one in cell):
            used.add(cell[0])
        elif isinstance(cell, (list, dict)):
            for one in cell.values() if isinstance(cell, dict) else cell:
                walk(one)
    for i in kept + foes:
        code = records[i]["code"]
        walk([sheets["acteurs"][i], sheets["frappes"].get(code), sheets["grands"].get(code)])
    sources = {str(i): sheets["sources"][i] for i in sorted(used)}
    rest = {key: value for key, value in sheets.items() if key != "sources"}
    texts["sprites"] = f"const Planches={{sources:JEU.sheets,...{json.dumps(rest, ensure_ascii=False, separators=(',', ':'))}}};\n" + marsh_motion.setup(redrawn) + acted_motion.setup(new, acted)

    drawn = re.search(r"const images=(\{.*?\});", texts["decors"], re.S)
    every = json.loads(drawn.group(1))
    scenes = {f"sauvage/{place}-{hour}": every[f"sauvage/{place}-{hour}"] for place in PLACES for hour in ("jour", "nuit")}
    texts["decors"] = texts["decors"].replace(drawn.group(1), "JEU.scenes")

    quinquin = re.findall(r'\.src="(data:image/png;base64,[^"]+)"', texts["capture"])
    if len(quinquin) != 2:
        raise SystemExit("écran de combat : les deux planches de Quinquin ne sont plus dans le labo")
    for number, picture in enumerate(quinquin):
        texts["capture"] = texts["capture"].replace(f'"{picture}"', f"JEU.quinquin[{number}]")

    music = re.search(r'<audio id="musique" src="([^"]+)"', page).group(1)
    page = page.replace(f' src="{music}"', "")
    for name in SCRIPTS:
        page = page.replace(f"<script>\n{whole[name]}\n</script>", f"<script>\n{texts[name]}\n</script>")
    page = once(page, '<button class="jaune" id="quitter">Changer</button>', '<button class="jaune" id="quitter">Quitter</button>', "la page")
    page = once(page, '<button id="retour">Retour</button>', '<button id="retour">Retour</button><button id="passerTour" title="Reprend du Jus">Passer</button>', "la page")
    page = re.sub(r'<button id="equipeInactive".*?</button>', '<button id="equipeInactive" class="action recrutement"><span data-pic="patte"></span><span>Équipe<small id="indiceEquipe"></small></span></button>', page, count=1)
    look = (ROOT / "src/page/fight_card.css").read_text(encoding="utf-8")
    look += "".join(line + "\n" for line in minot["style"])
    page = once(page, "</head>", f"<style>{look}</style></head>", "la page")
    book = spell_book([records[i] for i in kept + foes], new)
    # le bestiaire montre les mêmes planches : le nom de son image, et leur numéro ici
    carnet = {f"img/b/{int(records[i]['code'][4:])}.png": str(sheets["acteurs"][i][0]["idle"][0][0]) for i in kept if records[i].get("version") == 20}
    return {"page": page, "carnet": carnet, "sheets": sources, "scenes": scenes, "quinquin": quinquin, "minot": minot["sheet"], "trainers": trainers.sheets(), "music": music,
            "numbers": {records[i]["code"]: i for i in kept + foes}, "foes": {records[i]["contre"]: {"code": records[i]["code"], "name": records[i]["n"]} for i in foes}, "stats": stats(records, kept, texts["moteur"]),
            "icons": icons(texts["jeu"], book["forms"]), "engine": engine, "evolve": evolution(), "book": book, "ranks": ranks(texts["rencontres"]),
            "fighters": {int(records[i]["code"][4:]): {key: records[i][key] for key in ("n", "code", "t", "s", "rang", "types")} for i in kept}}


def duel(texts):
    """Le Minot dans ses duels (D62) : son ajout au labo V18, tel quel. Ses versions des animations et des effets remplacent celles
    du labo avant nos retouches ; son dessinateur (minot.js) part avec elles."""
    archive = zipfile.ZipFile(DUEL)
    read = lambda name: archive.read(f"sources/{name}").decode("utf-8")
    texts["effets"] = read("effets.js")
    texts["acteurs"] = once(read("minot.js"), "'Minot.png'", "JEU.minot", "minot.js") + "\n" + read("acteurs.js").replace("'use strict';", "", 1)
    texts["decors"] = once(texts["decors"], "const cle=mode+'/'+lieu+'-'+heure;", "const cle='sauvage/'+lieu+'-'+heure;", "decors")
    return {"sheet": picture(archive.read("sources/Minot.png")), "style": [line for line in read("jeu.css").split("\n") if "defiMinot" in line]}


def spells(engine):
    """Son moteur, puis les sorts de son grimoire posés dessus (D51, src/page/fight_spells.js)."""
    return once(engine, "const Duel = (", "const DuelV18 = (", "moteur").replace("module.exports=Duel;", "module.exports=DuelV18;") + "\n" + (ROOT / "src/page/fight_spells.js").read_text(encoding="utf-8")


def evolution():
    """Le niveau où chaque bestiole évolue (D52, src/core/evolution_levels.json), par code."""
    made = json.loads((ROOT / "src/core/evolution_levels.json").read_text(encoding="utf-8"))
    return {code: one["level"] for code, one in made.items()}


def ranks(script):
    """Les cinq rangs de l'honneur (D124), du plus bas au plus haut : la rencontre, sur la carte, montre ceux de son labo."""
    found = re.search(r"const titres=\[(.*?)\];", script)
    names = re.findall(r"'([^']+)'", found.group(1)) if found else []
    if len(names) != 5:
        raise SystemExit("écran de combat : les cinq rangs de l'honneur ne sont plus dans le labo")
    return names


def icons(script, forms):
    """Les dessins de son combat, ses icônes pour les sorts de chaque bestiole (D49, D51), et les nôtres pour les gestes."""
    made = json.loads((ROOT / "src/da/action_icons.json").read_text(encoding="utf-8"))
    own = dict(re.findall(r"(\w+):'(<.*?)'", re.search(r"dessins=\{(.*?)\n\s*\};", script, re.S).group(1)))
    archive, folder = zipfile.ZipFile(ICONS), "BMC_Icones_V02/"
    index = json.loads(archive.read(folder + "index.json"))
    attacks = {code: [spell["id"] for spell in form["spells"]] for code, form in forms.items()}      # un sort porte le numéro de son icône
    pictures = {}
    drawn_here = {**own, **made["drawings"]}                # une icône de son combat peut servir à un sort (D121)
    # rangés : la page reste identique d'une fabrication à l'autre
    for name in sorted({name for names in attacks.values() for name in names} - set(drawn_here)):
        data = base64.b64encode(archive.read(folder + index["icons"][name]["png64"])).decode("ascii")
        pictures[name] = f'<image href="data:image/png;base64,{data}" width="16" height="16"/>'
    for name, drawn in capture_icons.IN_FIGHT.items():
        pictures[name] = f'<image href="data:image/png;base64,{base64.b64encode(capture_icons.picture(drawn)).decode("ascii")}" width="16" height="16"/>'
    return {"drawings": {**drawn_here, **pictures}, "attacks": attacks}


def stats(records, kept, engine):
    """Le type et les six stats de chaque bestiole au niveau 1, avant arrondi : le sac et les leçons montrent celles du combat."""
    ranks = {name: int(value) for name, value in re.findall(r"'([^']+)':(\d+)", re.search(r"const indices=Object\.freeze\(\{(.*?)\}\)", engine).group(1))}
    return {int(records[i]["code"][4:]): {"type": records[i].get("types") or records[i]["t"], "base": [value * ranks[records[i]["rang"]] / 100 for value in records[i]["s"]]} for i in kept}


def block(made):
    made = {key: value for key, value in made.items() if key not in ("icons", "book", "evolve", "carnet", "ranks")}      # ceux-là partent avec le sac (bag_screen.py)
    return '<script type="application/json" id="fight-screen">' + json.dumps(made, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c") + "</script>\n"
