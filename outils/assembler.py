"""Assemble les modules de src/ en une seule page HTML jouable hors ligne (dist/), l'ordre étant celui de src/ordre.json."""
import base64, importlib, json, pathlib, sys
ici = pathlib.Path(__file__).resolve().parent.parent
ordre = json.loads((ici / "src/ordre.json").read_text(encoding="utf-8"))
sys.path.insert(0, str(ici / "outils"))
import levels                                            # noqa: E402  la zone jouée (D75) : « level/ » dans l'ordre, c'est son dossier
morceaux = [levels.source(rel).read_text(encoding="utf-8") for rel in ordre]
page = "".join(morceaux)
page = page[:-1] if page.endswith("\n\n") else page
# Les images des pièces (D12, art/build.py) : un bloc de données lu au démarrage, avant le script.
# Une image absente arrête l'assemblage : sinon la page partirait avec des boîtes grises et tous les contrôles
# au vert. Le gris reste réservé à une image qui ne se décode pas dans le navigateur.
sys.path.insert(0, str(ici / "art"))
import piece_index                                       # un sol peint : une entrée, 18 carreaux (D15)
names = [entry["nom"] for entry in piece_index.read(ici / "src/da/pieces_index.js")]
missing = [name for name in names if not (ici / "art/out" / f"{name}.png").exists()]
if missing:
    sys.exit(f"pièces sans image dans art/out/ (lancer python3 -I art/build.py) : {', '.join(missing)}")
images = {name: "data:image/png;base64," + base64.b64encode((ici / "art/out" / f"{name}.png").read_bytes()).decode("ascii")
          for name in names}
data_block = '<script type="application/json" id="piece-images">' + json.dumps(images) + "</script>\n"
# Leurs reliefs (D11) : normale et hauteur de chaque point, lues par la passe de lumière.
missing = [name for name in names if not (ici / "art/out" / f"{name}.relief.png").exists()]
if missing:
    sys.exit(f"pièces sans relief dans art/out/ (lancer python3 -I art/build.py) : {', '.join(missing)}")
reliefs = {name: "data:image/png;base64," + base64.b64encode((ici / "art/out" / f"{name}.relief.png").read_bytes()).decode("ascii")
           for name in names}
data_block += '<script type="application/json" id="piece-reliefs">' + json.dumps(reliefs) + "</script>\n"
# Le catalogue de chaque biome (D18) : ses onglets et la place de chaque pièce, sans image (ce sont celles du jeu).
import catalogue                                         # noqa: E402
layouts = catalogue.layout()
shown = [place[0] for biome in layouts.values() for tab in biome["tabs"] for place in tab["views"]["landscape"]["places"]]
missing = sorted(set(shown) - set(images))
if missing:
    sys.exit(f"pièces du catalogue sans image dans le jeu (src/da/pieces_index.js) : {', '.join(missing)}")
data_block += ('<script type="application/json" id="catalogue-layout">'
               + json.dumps(layouts, ensure_ascii=False).replace("</", "<\\/") + "</script>\n")
# Les cartes fabriquées (D19) : l'assemblage relance leur générateur, pour que la page parte toujours avec la carte
# que donne le plan aujourd'hui (cahier du marais, « Où ça vit »). Leur liste et leur
# générateur : maps et mapMaker, dans level.json (mapMaker null : des cartes faites à la main).
zone = levels.level()
if zone["mapMaker"]:
    maker = ici / zone["mapMaker"]
    sys.path.insert(0, str(maker.parent))
    importlib.import_module(maker.stem).main()
map_files = {name: ici / rel for name, rel in zone["maps"].items()}
missing = [str(file.relative_to(ici)) for file in map_files.values() if not file.exists()]
if missing:
    sys.exit(f"cartes absentes (lancer {zone['mapMaker']}) : {', '.join(missing)}")
maps = {name: json.loads(file.read_text(encoding="utf-8")) for name, file in map_files.items()}
data_block += levels.block()
delivered = ('<script type="application/json" id="map-data">'
             + json.dumps(maps, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + "</script>\n")
import fight_screen                                      # noqa: E402  l'écran de combat (D45)
fight = fight_screen.screen()
import welcome_scene                                     # noqa: E402  l'arrivée d'une bestiole (D118)
delivered += welcome_scene.block(fight)
delivered += fight_screen.block(fight)
import bag_screen                                        # noqa: E402  le sac, le bestiaire et l'épicerie (D44, D46)
delivered += bag_screen.block(fight)
import quest_book                                        # noqa: E402  les quêtes et leur journal (D59)
delivered += quest_book.block()
import map_return                                        # noqa: E402  le retour à la carte (D84)
delivered += map_return.block()
import lesson                                            # noqa: E402  les leçons, à l'école et à la maison (D97, D100)
delivered += lesson.block()
import greetings                                         # noqa: E402  l'accueil des habitants selon l'honneur (D124)
delivered += greetings.block()
import creature_names                                    # noqa: E402  les nouveaux noms des bestioles (D122)
data_block += creature_names.rename_all(delivered)
page = page.replace("<script>", data_block + "<script>", 1)
import loading_screen                                    # noqa: E402  l'écran de chargement (D91), avant tout le reste
import intro_screen                                      # noqa: E402  l'animation du début d'une partie (D103), par-dessus
film = creature_names.rename(intro_screen.film())
page = fight_screen.once(page, '<div id="app">', intro_screen.screen() + loading_screen.block(len(page) + len(film)) + film + '<div id="app">', "src/page/tete.html")
sortie = ici / (sys.argv[1] if len(sys.argv) > 1 else "dist/bmc-jeu.html")
sortie.parent.mkdir(parents=True, exist_ok=True)
sortie.write_text(page, encoding="utf-8")
print(sortie.relative_to(ici), len(page.encode("utf-8")), "octets,", page.count("\n"), "lignes")
print(f"catalogue : {len(layouts)} biome(s), {sum(len(biome['tabs']) for biome in layouts.values())} onglets, {len(shown)} pièces")
