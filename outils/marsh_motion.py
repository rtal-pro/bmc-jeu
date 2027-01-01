"""Les bestioles du marais retravaillées pour le combat (D105) : 17 planches, leurs poses et leurs effets, lus dans la livraison
« Correctif Combat Zone 1 ». Ses animations (anims.cjs) et ses grands blocs (patch.cjs) sont pris tels quels ; les petites retouches
de son patch.cjs sont reprises ici, même forme que les PATCHES de fight_screen.py : (texte cherché, texte posé)."""
import base64, json, re, zipfile

from added_creatures import ROOT

DELIVERY = ROOT / "zone 1/BMC_Correctif_Combat_Z01_V01.zip"
MOVES = "['attaque','impact'].includes(m.action)){"


def read(name):
    return zipfile.ZipFile(DELIVERY).read(f"outils/{name}")


def only(pattern, text, where):
    """Le seul passage qui répond à ce motif : une livraison d'une autre forme arrête la fabrication."""
    found = re.findall(pattern, text, re.S)
    if len(found) != 1:
        raise SystemExit(f"combat du marais : {len(found)} passage(s) au lieu d'un dans {where} : {pattern[:60]}")
    return found[0]


def sheets():
    """La planche de chaque bestiole retravaillée, par code."""
    return {code: "data:image/webp;base64," + base64.b64encode(read(one["file"])).decode("ascii")
            for code, one in json.loads(read("planches.json")).items()}


def setup(numbers):
    """Le script qui installe les poses ; numbers : le numéro de la planche de chaque code dans le combat."""
    poses = {code: {"poses": one["poses"]} for code, one in json.loads(read("planches.json")).items()}
    made = only(r"const c=require\('\./planches\.json'\);\n(.*)\nmodule\.exports=cfg;", read("anims.cjs").decode("utf-8"), "anims.cjs")
    dump = lambda value: json.dumps(value, separators=(",", ":"))
    return (f"const SHEETS={dump(numbers)};\nconst CONFIG=(c=>{{\n{made}\nreturn cfg;\n}})({dump(poses)});\n"
            + (ROOT / "src/page/fight_marsh.js").read_text(encoding="utf-8"))


def patches():
    script = read("patch.cjs").decode("utf-8")
    block = lambda name: only(rf"\nconst {name}=`(.*?)`;\n", script, "patch.cjs")
    rush = only(r"once\(s,'   const avancée=!!Planches\.frappes\[Registre\[id\]\.code\];',`(.*?)`\);", script, "patch.cjs")
    return {
        "acteurs": [
            # ses cellules sont plus grandes que celles du labo, et lissées
            ("fond.width=Math.max(360,", "fond.width=Math.max(512,"),
            ("fond.height=Math.max(360,", "fond.height=Math.max(512,"),
            ("const rect={img,x:x+l,y:y+t,w:r-l+1,h:b-t+1};", "const rect={img,x:x+l,y:y+t,w:r-l+1,h:b-t+1,maraisHD:MaraisHD.ids.has(id)};"),
            ("g.save();g.imageSmoothingEnabled=false;\n   g.translate(Math.round(x),Math.round(y));",
             "g.save();g.imageSmoothingEnabled=!!f.maraisHD;g.imageSmoothingQuality=\"high\";\n   g.translate(Math.round(x),Math.round(y));"),
            ("const grand=k===1&&Terrains.sauvage&&Gabarits[code];", "const grand=!poses.hd&&k===1&&Terrains.sauvage&&Gabarits[code];"),
            ("   return perso;", block("buildActor") + "   return perso;"),
            ("Capture.dessiner(ctx,scene.p,u,a,pause(a,t),copier,ombre,rides,repos.matches);",
             "Capture.dessiner(ctx,scene.p,u,a,a.hd?a.idle[0]:pause(a,t),copier,ombre,rides,repos.matches);"),
            # la vignette qui respire (fiche de capture) : chaque pose garde sa taille
            ("const s=Math.min(...vues.map(f=>Math.min((c.width-4)/f.w,(c.height-12)/f.h)));",
             "const reg=MaraisHD.config[Registre[id].code],facteurs=vues.map((f,i)=>reg?vues[0].w*reg.poses[reg.idle[i]][4]/reg.poses[0][4]/f.w:1);"
             "const s=Math.min(...vues.map((f,i)=>Math.min((c.width-4)/f.w,(c.height-12)/f.h)/facteurs[i]));"),
            ("copier(g,f,c.width/2,c.height-2-saut,s,!p.flip);", "copier(g,f,c.width/2,c.height-2-saut,s*facteurs[Math.floor(t/140)%vues.length],!p.flip);"),
            ("const frappe=a.coups?.[2]||", "const frappe=(a.hd&&a.hd[a.cfg.contact])||a.coups?.[2]||"),
            ("const tir=a.coups?.[3]||frappe;", "const tir=(a.hd&&a.hd[a.cfg.tir])||a.coups?.[3]||frappe;"),
            ("   if(a.grand&&m&&" + MOVES, block("anim") + "   if(a.grand&&m&&" + MOVES),
        ],
        "effets": [
            (" function tir(p,t){", block("motifs") + " function tir(p,t){"),
            ("   const avancée=!!Planches.frappes[Registre[id].code];", rush),
            ("if(p.i===1&&Registre[id].version===20){", "if(baseType){motifMarais(hd.n,xx,yy,d,t,i);}else if(p.i===1&&Registre[id].version===20){"),
        ],
    }
