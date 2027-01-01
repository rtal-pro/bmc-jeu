"""L'animation du début d'une partie (D103), livrée par l'utilisateur : `zone 1/BMC_Intro_B5_V05.mp4`, seule source. La page embarque sa
version allégée, src/page/intro.mp4 (12,3 Mo → 4,8 Mo, même taille d'image, même durée), refaite ainsi quand la source change :
    ffmpeg -i "zone 1/BMC_Intro_B5_V05.mp4" -c:v libx264 -preset slower -crf 26 -tune animation -pix_fmt yuv420p -c:a aac -b:a 112k \\
      -movflags +faststart src/page/intro.mp4
src/page/intro.webp en est la première image, montrée en attendant la vidéo."""
import base64, pathlib, re

PAGE = pathlib.Path(__file__).resolve().parent.parent / "src/page"


def screen():
    """Ce qui passe en tête de page : l'image, les boutons et ce qui les fait marcher."""
    poster = base64.b64encode((PAGE / "intro.webp").read_bytes()).decode("ascii")
    satchel = re.search(r'SATCHEL_KEY = "([^"]+)"', (PAGE.parent / "core/satchel.js").read_text(encoding="utf-8"))[1]
    script = (PAGE / "intro.js").read_text(encoding="utf-8").replace('"{satchel}"', f'"{satchel}"')
    full = (PAGE / "fullscreen.js").read_text(encoding="utf-8")      # le plein écran des téléphones (D104), dès l'animation
    return (f'<script>\n{full}</script>\n<div id="intro"><style>{(PAGE / "intro.css").read_text(encoding="utf-8")}</style>'
            f'<canvas width="64" height="36" aria-hidden="true"></canvas><video playsinline poster="data:image/webp;base64,{poster}"></video>'
            f'<button type="button" id="introSound"></button><button type="button" id="introSkip">Passer</button></div><script>\n{script}</script>\n')


def film():
    """La vidéo, après l'écran de chargement et avant les données du jeu."""
    data = base64.b64encode((PAGE / "intro.mp4").read_bytes()).decode("ascii")
    return f'<script type="text/plain" id="introVideo">{data}</script>\n<script>INTRO.arrived();</script>\n'
