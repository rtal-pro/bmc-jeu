"""Les mouvements de combat du carnet de Rodolphe (D56) : les retouches de son installer.cjs, reprises pour le labo V18, et les
effets de ses 21 attaques, lus dans son motifs.js. Même forme que les PATCHES de fight_screen.py : (texte cherché, texte posé)."""
import json, zipfile

from added_creatures import CARNET, ROOT

NEW = "Registre[id].version===20"


def patches():
    motifs = zipfile.ZipFile(ROOT / json.loads(CARNET.read_text(encoding="utf-8"))["archive"]).read("motifs.js").decode("utf-8")
    return {
        "acteurs": [
            ("   return perso;", f"""   if({NEW}){{
     const n=Number(code.slice(4));
     perso.poisson||=[185,186].includes(n);
     perso.lourd=[169,175,176,178,182,184,187,188,189].includes(n);
     perso.bond=[171,172,174,181,183,186].includes(n);
   }}
   return perso;"""),
            # une technique sur soi prend la pose de sa fonction ; ses planches regardent à droite, celles du labo à gauche
            ("""         if(frame>=0){
           // Les planches de frappe sont toutes dessinées vers la gauche.
           f=fauve[frame];inverse=k===0;e*=f.taille/a.echelle;""", f"""         if({NEW}&&!retour&&p.cible===k&&p.i>=2&&u>.23&&u<.82){{
           frame=-1;
           f=['heal','esquive'].includes(p.eff)?a.idle[1]:['couenne','counter'].includes(p.eff)?a.walk[0]:a.victory[1];
         }}
         if(frame>=0){{
           f=fauve[frame];inverse={NEW}?a.flip:k===0;e*=f.taille/a.echelle;"""),
            ("if(a.poisson&&['marais','plage'].includes(Terrains.choix.lieu))",
             f"if(a.poisson&&(['marais','plage'].includes(Terrains.choix.lieu)||({NEW}&&Terrains.choix.lieu==='ponton')))"),
            ("   const bas=Math.min(771,sol-z);", f"""   if({NEW}){{
     e=Math.min(e,(k?330:410)/f.w,(k?215:282)/f.h);
     z=Math.min(z,sol-f.h*e-6);
   }}
   const bas=Math.min(771,sol-z);"""),
        ],
        "effets": [
            (" function tir(p,t){", motifs + "\n function tir(p,t){"),
            ("""       if(e==='pifDown'){
         disque(xx""", f"""       if(p.i===1&&{NEW}){{
         motif21(Registre[id].code,xx,yy,d,t,i);
       }}else if(e==='pifDown'){{
         disque(xx"""),
        ],
    }
