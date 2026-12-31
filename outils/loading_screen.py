"""L'écran de chargement de Rodolphe (D91), lu dans son zip, seule source : les quatre bestioles montent le mur du logo pendant que le jeu
arrive. Il passe en tête de page, avec ses images, pour s'afficher avant les données. L'avancée vient de src/page/loading.js.
Son écran titre (trois parties, réglages) reste dans le zip : le jeu n'a encore ni l'un ni l'autre. Chaque retouche est vérifiée."""
import base64, json, pathlib, re, zipfile

from fight_screen import once

ROOT = pathlib.Path(__file__).resolve().parent.parent
DELIVERY = ROOT / "zone 1/BMC, les écrans du jeu (2).zip"
MIME = {"png": "image/png", "webp": "image/webp", "woff": "font/woff"}
WORKSITE = [("i.src='img/'+n+'.png'", "i.src=IMAGES[n]")]
# Des conseils de sa maquette, ceux que le jeu suit déjà.
TIPS = ("Sans appât sur ta ligne, tu ne remontes que des objets.",
        "La Sauce samouraï se pose au sol : elle ne sert à rien à la pêche.",
        "Tes outils de capture ne s\\'usent jamais, même après un échec.")
SCREEN = [
    # la barre suit le jeu et non les images de la maquette ; le jeu prêt, les maçons se pressent
    ("const but=Math.min(1,pret/IMAGES.length);p=Math.min(t>BUTOIR?1:but,", "const but=LOADING.progress();if(but===1)vite=4;p=Math.min(but,"),
    ("DUREE=8400,BUTOIR=15000; // durée minimale, et attente maximale si une image ne vient pas", "DUREE=8400; // le temps de monter le mur sans se presser"),
    ("pret=0;for(const s of IMAGES){const i=new Image();i.onload=i.onerror=()=>pret++;i.src=s}\n", ""),
    # la première image peut être datée d'avant le lancement : sans cela, « -1 % »
    ("const d=Math.min(50,n-avant)", "const d=Math.max(0,Math.min(50,n-avant))"),
    # ni logo posé ni écran titre : le mur fini, l'image se referme sur Quinquin et le jeu commence
    ("C.querySelector('.logo').before(chantier.T)", "C.querySelector('.bas').before(chantier.T)"),
    ("$('logo').style.zoom=zo;scene.style.setProperty('--lh',106*zo+'px');", ""),
    ("if(getComputedStyle($('tourne')).display==='none'){t+=", "{t+="),
    ("{C.classList.add('titre');titre.montre(direct)}", "C.classList.add('ferme')"),
    ("t-fin>(doux.matches?200:900)", "t-fin>(doux.matches?700:2600)"),
    ("C.hidden=true;document.querySelector('main').inert=false;traverse();apres?.focus?.();apres=null", "LOADING.close()"),
    ("titre.cache();", ""),
    ("document.querySelector('main').inert=true;", ""),
    ("$('t-titre').onclick=e=>chargement(e.currentTarget,true);\n$('t-charge').onclick=e=>chargement(e.currentTarget);\nchargement();",
     "LOADING.isOpen()?chargement():LOADING.close();"),
]


def between(text, start, end):
    if text.count(start) != 1 or end not in text.split(start)[1]:
        raise SystemExit(f"écran de chargement : passage introuvable dans {DELIVERY.name} : {start[:60]}")
    return start + text.split(start)[1].split(end)[0]


def block(size):
    """size : ce que pèse la page, en caractères, pour que la barre dise vrai."""
    archive = zipfile.ZipFile(DELIVERY)
    read = lambda name: archive.read(name).decode("utf-8")
    data = lambda name: f"data:{MIME[name.rsplit('.', 1)[1]]};base64,{base64.b64encode(archive.read(name)).decode('ascii')}"
    sheet = read("jeu.css")
    style = between(sheet, "/* écran de chargement */", "/* écran titre")
    style = style.replace(between(style, "#charge .logo{", "#charge .bas{"), "")
    style = between(sheet, "@font-face{font-family:Marais", "\n") + "\n" + style + between(sheet, "#charge .bas{pointer-events:none}", "#charge :is") + "\n"
    style += between(sheet, ".chantier{position:absolute", ".titre .chantier")
    style += "\n@media(orientation:portrait){#charge .astuce{display:none}#charge .infos{justify-content:space-between}}"      # tenu droit, le conseil cachait le mur
    style = re.sub(r"url\((img/[^)]+)\)", lambda found: f"url({data(found[1])})", style)
    scene = between(read("index.html"), '<div id="charge">', '<div class="pom chute"')
    scene = scene.replace(between(scene, '<div class="logo">', '<div class="bas">'), "")
    scene = once(scene, '<div id="charge">', f'<div id="charge" data-size="{size}"><style>{style}</style>', DELIVERY.name)
    worksite, screen = read("chantier.js"), read("chargement.js")
    for old, new in WORKSITE:
        worksite = once(worksite, old, new, "chantier.js")
    screen = once(screen, between(screen, "const ASTUCES=[", "\nconst IMAGES="), "const ASTUCES=['" + "','".join(TIPS) + "'];", "chargement.js")
    screen = once(screen, between(screen, "const IMAGES=", "\nC.querySelector"), "", "chargement.js")
    for old, new in SCREEN:
        screen = once(screen, old, new, "chargement.js")
    images = json.dumps({name: data(f"img/{name}.png") for name in ("mur", "starters", "guet")})
    counter = (ROOT / "src/page/loading.js").read_text(encoding="utf-8")
    return f"{scene}<script>\n{counter}</script>\n<script>\n{{\nconst $=id=>document.getElementById(id),IMAGES={images};\n{worksite}\n{screen}\n}}\n</script>\n"
