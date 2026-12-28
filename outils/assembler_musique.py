"""Assemble la page d'écoute du thème (src/musique/) en un seul fichier hors ligne : dist/musique-ecoute.html."""
import pathlib
root = pathlib.Path(__file__).resolve().parent.parent
music = root / "src/musique"
script = "".join((music / name).read_text(encoding="utf-8") for name in ("theme_marais.js", "orchestre.js"))
page = (music / "ecoute.html").read_text(encoding="utf-8")
assert page.count("/*MUSIQUE*/") == 1, "repère /*MUSIQUE*/ absent ou en double dans ecoute.html"
output = root / "dist/musique-ecoute.html"
output.parent.mkdir(parents=True, exist_ok=True)
output.write_text(page.replace("/*MUSIQUE*/", script), encoding="utf-8")
print(output.relative_to(root), output.stat().st_size, "octets")
