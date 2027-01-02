"""Les leçons des habitants, lues telles quelles dans les zips livrés, seule source : M. Delattre et le cercle des affinités (D97) ; à la
maison, la grande sœur et la fiche d'une bestiole, Grand-père et la confiance (D100), puis les
cadeaux d'adoption (D107). Le jeu les lance dans src/app/lesson.js. Et les soins de Solange (D110)
et de Maman (D111), lancés par src/app/care.js, comme la défaite de Quinquin (D116) ; les énigmes d'Émile (D112), par src/app/challenge.js ;
le 421 de Félix (D120, D123), par src/app/pastime.js ; la lanterne du marais (D126), par src/app/quest_hunt.js."""
import base64, json, pathlib, re, zipfile

import levels
from fight_screen import once

ROOT = pathlib.Path(__file__).resolve().parent.parent
ZONE = ROOT / "zone 1"
DELIVERIES = {"BMC_Ecole_Integration_V02.zip": "BMC_Ecole_Affinites_V02.js", "BMC_Maison_Integration_V01.zip": "BMC_Famille_V01.js",
              "BMC_Adoption_Integration_V01.zip": "BMC_Adoption_V01.js",
              "BMC_Soins_Maman_V01.zip": "BMC_Soins_Maman_V01.js",
              "BMC_Emile_Enigmes_V01.zip": "BMC_Emile_Enigmes_V01.js",
              "Interface-421-animee.zip": "bestiole/421.js"}


# la défaite (D116) : elle reprend la scène de soin du refuge avec ses images, et une image par bestiole, que le jeu lui donne déjà
CARE, DEFEAT = ("BMC_Refuge_Soins_V04.zip", "BMC_Refuge_V04.js"), ("BMC_Defaite_V01.zip", "BMC_Defaite_V01.js")
REFUGE_ART = re.compile(r"(?<=const DATA=)\{.*?\}(?=;\n)", re.S)
BEAST_ART = re.compile(r'(?<=^const sprites=)\{"BMC-001":.*?\}(?=,hero=\[)', re.M)


def read(name, script):
    return zipfile.ZipFile(ZONE / name).read(script).decode("utf-8")


def refuge_scenes():
    """Les deux scènes du refuge, leurs images communes embarquées une seule fois."""
    care, defeat = read(*CARE), read(*DEFEAT)
    art, same = REFUGE_ART.findall(care), REFUGE_ART.findall(defeat)
    if len(art) != 1 or art != same or len(BEAST_ART.findall(defeat)) != 1:
        raise SystemExit("la défaite (D116) : ses images ne sont plus celles de la scène de soin du refuge")
    shared = [REFUGE_ART.sub("REFUGE_ART", script) for script in (care, BEAST_ART.sub("{}", defeat) + "\nwindow.BMCDefaite=BMCDefaite;\n")]
    return [f"const REFUGE_ART={art[0]};", *shared]


def dice_table(script):
    """La table du 421 (D123) : le lot qu'elle montre est celui que le jeu donne avec la série (D121, src/app/pastime.js), et Félix y porte sa
    tenue du jeu (D120) ; la livraison avait pris celle du charron."""
    player = next((one for one in json.loads(levels.source("level/residents.json").read_text(encoding="utf-8")) if one.get("pastime")), None)
    if not player:                                      # une zone sans joueur de dés (D129)
        return ""
    face = base64.b64encode((ROOT / f"art/out/{player['tenue']}_s_idle0.png").read_bytes()).decode("ascii")
    hello = "« Assieds-te, biloute ! On s’fait un 421 pour l’honneur ? »"      # il accueille selon l'honneur, comme les autres (D125)
    bet = "'Gagne trois parties de suite pour obtenir Dédou, une bestiole de type Farfelu.'"      # un dicton du Nord à la place (D127)
    made, found = re.subn(r'(const portraits=\["[^"]+",)"[^"]+"(?=\])', rf'\1"data:image/png;base64,{face}"', script)
    close_up = "#des421 .portrait img{"                # notre page bride les images à la largeur de leur cadre : Félix y perdait son gros plan
    if found != 1 or "window.dedou.image" not in script or script.count(close_up) != 1 or script.count(hello) != 1 or script.count(bet) != 1:
        raise SystemExit("le 421 (D123) : ses portraits ou son lot ne sont plus au même endroit")
    return made.replace("window.dedou", "saveWins").replace(close_up, close_up + "max-width:none;").replace(hello, "« ${saveWins.greeting} »").replace(bet, "saveWins.saying")


def lantern_hunt():
    """La lanterne du marais (D126) : le dessin des lueurs et la scène d'approche. Les lieux, les indices et ce qui est trouvé sont dans la quête."""
    script = read("Lumibave-quete-interactive.zip", "bestiole/lanterne.js")
    start, end = "  const spots = [[", "  function draw("
    if script.count(start) != 1 or script.count(end) != 1:
        raise SystemExit("la lanterne (D126) : ses lieux ne sont plus au même endroit")
    script = script[:script.index(start)] + script[script.index(end):]
    for old, new in [
        ("function draw(ctx,view,map,profile,time)", "function draw(ctx,view,spots,time)"),
        ("spots.forEach(([x,y],i)=>{\n      if (found(profile,i)) return;", "spots.forEach(({x,y},i)=>{"),
        ("(map.ox+x+.5-view.camX)", "(x+.5-view.camX)"), ("(map.oy+y+.5-view.camY)", "(y+.5-view.camY)"),
        ("function open(hero,reward)", "function open(hero,image,reward)"), ("window.lumibave.image", "image"),
        ("return {draw,search,hint,count,open};", 'return {draw,open,isOpen:()=>!!document.getElementById("approche")};'),
    ]:
        script = once(script, old, new, "la lanterne (D126)")
    return script


def block():
    fit = "".join(f'<style>\n{(ROOT / "src/page" / name).read_text(encoding="utf-8")}</style>\n' for name in ("lesson_fit.css", "care_fit.css", "challenge_fit.css"))      # les écrans bas (D107, D110, D112)
    scripts = [*refuge_scenes(), *(read(name, script) for name, script in DELIVERIES.items())]
    scripts[-1] = dice_table(scripts[-1])
    scripts.append(lantern_hunt())
    return fit + "".join(f"<script>\n{script}</script>\n" for script in scripts)
