"""L'accueil des habitants selon l'honneur de Quinquin (D124), zone 1/Dialogues-honneur-zone-1.zip, seule source : cinq répliques par habitant, du rang
le plus bas au plus haut ; null, il garde ses paroles d'habitude. Le jeu les dit dans src/app/greetings.js."""
import json, pathlib, re, zipfile

import levels

DELIVERY = pathlib.Path(__file__).resolve().parent.parent / "zone 1/Dialogues-honneur-zone-1.zip"
RANKS = 5                                                # les paliers de l'honneur (respectTier, src/wild/settings.js)


def table():
    """La liste est du JavaScript, dans un vieux moteur joint à la livraison : ses clés sans guillemets en reçoivent, le reste est déjà du JSON."""
    script = zipfile.ZipFile(DELIVERY).read("bestiole/jeu-98ab15cc7d.js").decode("utf-8")
    found = re.findall(r"const marshGreetings = (\{.*?\n  \});", script, re.S)
    if len(found) != 1:
        raise SystemExit("accueils des habitants (D124) : leur liste n'est plus dans la livraison")
    return json.loads(re.sub(r"^(\s*)(\w+):", r'\1"\2":', found[0], flags=re.M))


def block():
    made, known = table(), {one["id"] for one in levels.level()["residents"]}
    if unknown := sorted(set(made) - known):
        raise SystemExit(f"accueils des habitants (D124) : inconnus dans cette zone : {', '.join(unknown)}")
    if wrong := [who for who, said in made.items() if len(said) != RANKS]:
        raise SystemExit(f"accueils des habitants (D124) : il faut {RANKS} répliques à {', '.join(wrong)}")
    return '<script type="application/json" id="greeting-data">' + json.dumps(made, ensure_ascii=False).replace("<", "\\u003c") + "</script>\n"
