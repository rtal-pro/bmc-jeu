"""Les bestioles livrées avec leurs propres animations de combat (D112, « motion » dans art/sources/added_creatures.json) : leur script, leurs
poses et leur atlas, pris tels quels dans leur zip. src/page/fight_acted.js les branche sur le combat ; les retouches ont la forme des PATCHES de
fight_screen.py : (texte cherché, texte posé)."""
import base64, json, re, zipfile

from added_creatures import ROOT


def sheets(new):
    """L'atlas de chacune, par code."""
    read = lambda one: zipfile.ZipFile(ROOT / one["archive"]).read(one["motion"]["sheet"])
    return {one["record"]["code"]: "data:image/webp;base64," + base64.b64encode(read(one)).decode("ascii") for one in new if one.get("motion")}


def module(script, code):
    """Son script, écrit pour être importé : ici, une fonction qui rend ce qu'il exportait."""
    names = re.findall(r"^export (?:const|function) (\w+)", script, re.M)
    if not {"clips", "state", "geometry", "drawActor", "drawEffects"} <= set(names):
        raise SystemExit(f"animations de {code} : il manque une fonction, trouvé {names}")
    return f"(()=>{{\n{re.sub(r'^export ', '', script, flags=re.M)}\nreturn {{{','.join(names)}}};\n}})()"


def setup(new, numbers):
    """Le script qui installe leurs animations ; numbers : le numéro de l'atlas de chaque code dans le combat."""
    made = []
    for one in new:
        if not one.get("motion"):
            continue
        archive, code = zipfile.ZipFile(ROOT / one["archive"]), one["record"]["code"]
        poses = [{key: pose[key] for key in ("anchor", "scale", "atlas")} for pose in json.loads(archive.read(one["motion"]["poses"]))["poses"]]
        motion = module(archive.read(one["motion"]["script"]).decode("utf-8"), code)
        made.append(f'"{code}":{{sheet:{numbers[code]},poses:{json.dumps(poses, separators=(",", ":"))},motion:{motion}}}')
    return f"const ACTED={{{','.join(made)}}};\n" + (ROOT / "src/page/fight_acted.js").read_text(encoding="utf-8")


def patches():
    return {
        "acteurs": [
            ("   return perso;", "   if(Acted.ids.has(id)){perso.acted=await Acted.load(id,charger);perso.ailes=true}\n   return perso;"),
            (" function dessin(a,now){", " function dessin(a,now){\n"
             "   if(a.acted)return Acted.draw(ctx,a,now,{scene,base:positions[a.k],target:positions[1-a.k],ombre,stable:repos.matches});"),
            ("   const centre=bas-cibleH*.49;", "   const centre=b.acted?ty-Acted.middle(p.cible):bas-cibleH*.49;"),
            # ses effets vont jusqu'à sa cible : elle se dessine devant
            ("scene?.p?.qui===1&&scene.p.i===0?0:1;", "scene?.p?.qui===1&&(scene.p.i===0||equipe[1].acted)?0:1;"),
        ],
        "effets": [
            (" function tir(p,t){", " function tir(p,t){\n   if(Acted.covers(p))return;"),
            ("const ms=r?270:p.i===0?740:p.i===1?850:670;", "const ms=r?270:Acted.lasts(p,p.i===0?740:p.i===1?850:670);"),
        ],
    }
