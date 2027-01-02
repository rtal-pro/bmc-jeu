"""Tests de la fabrication des pièces. Usage : python3 -I art/test_build.py (pas de pytest sur ce poste)."""
import importlib
import json
import pathlib
import re
import sys

import numpy as np

ART = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ART), str(ART.parent / "outils")]
from PIL import Image                                 # noqa: E402
import build                                          # noqa: E402
import levels                                         # noqa: E402  la zone jouée (D75)
import piece_index                                    # noqa: E402
from kit.charter import CELL                          # noqa: E402

INDEX = ART.parent / "src/da/pieces_index.js"


def read_index():
    return piece_index.read(INDEX)


def test_index_matches_images():
    build.main()
    entries = read_index()
    assert {entry["nom"] for entry in entries} >= {"lighthouse", "house_epicerie"}
    for entry in entries:
        image = Image.open(ART / "out" / f"{entry['nom']}.png")
        assert image.size == (round(entry["l"] * CELL), round(entry["h"] * CELL)), (entry["nom"], image.size)
        relief = Image.open(ART / "out" / f"{entry['nom']}.relief.png")
        assert relief.size == image.size, entry["nom"]


def test_index_is_small():
    """L'index ne porte que des noms et des tailles (les images sont ailleurs, en mégaoctets). Plafond relevé de
    10 000 à 12 000 octets au lot 2 du marais (mesuré : 10 123, les 20 sols ajoutent une ligne chacun), puis à 16 000
    au lot 4 (mesuré : 13 914, les 42 plantes, arbres, légumes et ouvrages de bois ajoutent une ligne chacun), puis à
    20 000 au lot 5 (mesuré : 16 823, les 22 pièces des remparts et des portes ajoutent une ligne chacune), puis à
    24 000 à sa finition (mesuré : 20 469 ; 19 000 avant elle, les 18 pièces des angles saillants et de l'habillage des
    faces ajoutent une ligne de 80 octets environ chacune), puis à 40 000 au lot 6 (mesuré : 34 709 ; les 16 façades et
    les quelque 160 meubles, sols et murs des intérieurs ajoutent une ligne chacun, D31), puis à 48 000 au lot 8
    (mesuré : 41 783 ; 37 709 au lot 7 ; les 32 objets posés et les 18 images de la faune ajoutent une ligne chacun,
    D33), puis à 64 000 avec ce qui bouge sur les bâtiments (mesuré : 60 765 ; les 172 images des maisons et les 8 de
    l'étendard ajoutent une ligne chacune, D33), puis à 72 000 au lot 10 (mesuré : 65 910 ; 63 190 avant lui ; les 15
    images allumées des bâtiments, les 3 lumières, les 7 images des bêtes dérangées et les 4 bateliers ajoutent une ligne
    chacun, D37), puis à 73 000 avec les cinq espèces de réserve (mesuré : 72 409 ; 71 995 avant elles, une ligne
    chacune, D53), puis à 76 000 avec le grand arbre et sa pièce (mesuré : 75 203 ; les 13 images de l'arbre et de ce qui
    vole autour, et les meubles de la pièce, ajoutent une ligne chacun, D58)."""
    assert INDEX.stat().st_size < 76_000, INDEX.stat().st_size


def test_no_duplicate_piece_names():
    names = [piece.name for piece in build.collect()]
    assert len(names) == len(set(names)), sorted({name for name in names if names.count(name) > 1})


def test_painted_light_matches_charter():
    """La lumière peinte dans les pièces (LIGHT de la charte) n'a qu'une source : le moteur la lit dans
    src/da/painted_light.js, fabriqué par build.py (D11)."""
    from kit.charter import LIGHT
    text = build.PAINTED_LIGHT_JS.read_text(encoding="utf-8")
    values = json.loads(text[text.index("=") + 1:].strip().rstrip(";"))
    assert len(values) == 3 and all(abs(value - expected) < 1e-6 for value, expected in zip(values, LIGHT)), values


# Tous les sols peints de l'index (src/tilesets/) : la liste se lit, elle ne se recopie pas.
PAINTED_GROUNDS = tuple(piece_index.grounds(INDEX))
# Le cahier du marais (« La variété des surfaces planes ») : le nombre de carreaux pleins de chaque sol, au moins.
# Les cinq plus vus en ont 32, les quinze autres 16.
MOST_SEEN = ("marsh_meadow", "marsh_path", "marsh_mud", "marsh_street", "marsh_planks")
MARSH_FULL_TILES = {ground: 32 if ground in MOST_SEEN else 16 for ground in (
    "marsh_mud", "marsh_cracked_mud", "marsh_bank", "marsh_reed_ground", "marsh_path", "marsh_track", "marsh_garden_soil",
    "marsh_wall_walk", "marsh_yard", "marsh_slabs", "marsh_street", "marsh_herringbone", "marsh_square", "marsh_planks",
    "marsh_willow_floor", "marsh_rampart_bank", "marsh_meadow", "marsh_meadow_flowers", "marsh_meadow_mown",
    "marsh_pasture", "marsh_weedy_yard", "marsh_weedy_yard_light")}
PARITY_FRAME = 3                     # le cadre commun aux deux parités d'un plein (D20), en points


# Relecture du lot 2. Le contraste répété : l'image moyenne des pleins d'un sol (chacun au poids de sa fréquence sur la
# carte), floutée sur 7 × 7 points — ce qui
# revient au même endroit dans chaque case et dessine la grille (D15 : « peu de contraste dans la tuile »). Repères
# mesurés sur la côte : herbe 5,8, sable 5,2, chemin 2,9, pavé de la place 10,4. Les motifs réguliers par nature
# (dalles, rues, place, briques, planches) n'ont pas de plafond.
ORGANIC_REPEAT_LIMIT, PIECES_REPEAT_LIMIT = 9.0, 12.0
PIECE_GROUNDS = ("marsh_yard", "marsh_weedy_yard", "marsh_weedy_yard_light", "marsh_cracked_mud")
REGULAR_GROUNDS = ("marsh_slabs", "marsh_street", "marsh_square", "marsh_herringbone", "marsh_planks")
# Part des points d'un bord d'humeur autorisée à différer de tous ses pleins : le relief que la toile donne au bord de
# ce qui est peint (mesuré : 3,4 % au plus, 3 points) ; un bord dessiné en fait 30 à 80 %.
MOOD_EDGE_TOLERANCE = 0.05


def grow(mask, steps):
    """Le masque étendu de `steps` points (4 voisins)."""
    grown = mask.copy()
    for _ in range(steps):
        grown = grown | np.roll(grown, 1, 0) | np.roll(grown, -1, 0) | np.roll(grown, 1, 1) | np.roll(grown, -1, 1)
    return grown


def repeated_contrast(ground, names):
    """Chaque plein pèse ce qu'il pèse sur la carte : le moteur tire la matière de chaque coin à pile ou face
    (matieresDesCoins, src/rendu/pose.js), les 16 jeux de matières (« 15_k ») sont aussi fréquents l'un que l'autre et
    se partagent entre leurs tirages (huit pour k = 0, deux sinon)."""
    labels = [name[len(ground) + 1:].split("_")[1] if name[len(ground) + 1:].count("_") == 2 else name for name in names]
    weights = np.array([1 / labels.count(label) for label in labels])
    images = np.array([np.asarray(Image.open(build.OUT / f"{name}.png").convert("RGB"), float) for name in names])
    periodic = np.tensordot(weights / weights.sum(), images, 1)
    blurred = sum(np.roll(np.roll(periodic, dy, 0), dx, 1) for dy in range(-3, 4) for dx in range(-3, 4)) / 49
    return float(np.sqrt(blurred.reshape(-1, 3).var(0).sum()))


def test_marsh_grounds_hide_the_grid():
    """Sur un grand champ d'un sol du marais, l'œil ne devine pas la case : ce qui revient à chaque case (la moyenne
    de ses pleins) a peu de contraste."""
    kinds = piece_index.grounds(INDEX)
    loud = []
    for ground in MARSH_FULL_TILES:
        if ground in REGULAR_GROUNDS:
            continue
        limit = PIECES_REPEAT_LIMIT if ground in PIECE_GROUNDS else ORGANIC_REPEAT_LIMIT
        contrast = repeated_contrast(ground, piece_index.full_tile_names(ground, *kinds[ground]))
        if contrast > limit:
            loud.append(f"{ground} : {contrast:.1f} (plafond {limit})")
    assert not loud, loud


def test_moods_stay_inside_their_base():
    """Une humeur (D20) ne déborde jamais de son sol de base : pour chaque carreau de bord, ses points peints sont dans
    ceux du carreau du sol de base de mêmes coins (sinon elle bave sur le sol voisin). La relation humeur → sol de
    base est écrite une seule fois, dans la pièce Python, et l'index la porte (« humeurDe »)."""
    moods = piece_index.moods(INDEX)
    # huit au marais, dont le pavé herbu (tâche 36) et son second rang (tâche 41) ; trois sur la Côte d'Opale (D131)
    assert len(moods) == 11, moods
    kinds = piece_index.grounds(INDEX)
    spills = []
    for mood, base in moods.items():
        base_tiles = piece_index.tile_names_by_mask(base, *kinds[base])
        for mask, names in piece_index.tile_names_by_mask(mood, *kinds[mood]).items():
            if mask in (0, 15):
                continue
            base_opaque = np.zeros((CELL, CELL), bool)
            for name in base_tiles[mask]:
                base_opaque |= np.asarray(Image.open(build.OUT / f"{name}.png"))[..., 3] > 127
            for name in names:
                opaque = np.asarray(Image.open(build.OUT / f"{name}.png"))[..., 3] > 127
                spill = int((opaque & ~base_opaque).sum())
                if spill > 0.005 * max(int(opaque.sum()), 1):
                    spills.append(f"{name} : {spill} points hors de {base}")
    assert not spills, spills[:8]


def test_mood_relation_is_written_once():
    """La relation humeur → sol de base (D20) est écrite une fois, dans la pièce Python (terrain_pieces, mood_of) :
    l'index la porte (« humeurDe ») au moteur, qui la lit dans PIECE_INDEX (src/biomes/registre.js), et au
    générateur (art/maps/soils.py). Recopiée dans un jeu de tuiles, une copie modifiée seule poserait l'humeur sur
    un autre sol que celui sur lequel elle a été peinte."""
    root = INDEX.parent.parent.parent
    copies = [path.name for path in sorted((root / "src/tilesets").glob("*.js")) if "humeurDe" in path.read_text(encoding="utf-8")]
    assert not copies, copies
    registry = (root / "src/biomes/registre.js").read_text(encoding="utf-8")
    assert "PIECE_INDEX" in registry and "humeurDe" in registry
    soils = (root / "art/maps/soils.py").read_text(encoding="utf-8")
    assert "piece_index.moods" in soils


def test_mood_edges_are_cut_from_the_full_tile():
    """Une humeur se fond dans son sol de base, sans liseré ni ombre (D20) : un carreau de bord d'une humeur est
    découpé dans son plein — aux points qu'il peint, à moins de 8 points du bord du carreau (les détails d'un plein
    sont plus au cœur), il a les couleurs de l'un des pleins sans matière 15_0_p (un détail peut déborder d'un
    tirage, pas de tous). Un bord dessiné (terre qui s'effrite, herbe, vase gorgée, ombre) y fait des couleurs
    qu'aucun plein n'a."""
    kinds = piece_index.grounds(INDEX)
    ring = np.ones((CELL, CELL), bool)
    ring[8:-8, 8:-8] = False
    drawn_edges = []
    for mood in piece_index.moods(INDEX):
        fulls = np.stack([np.asarray(Image.open(build.OUT / f"{mood}_15_0_{draw}.png"), int)
                          for draw in range(2 * piece_index.PLAIN_DRAWS)])
        for mask, names in piece_index.tile_names_by_mask(mood, *kinds[mood]).items():
            if mask in (0, 15):
                continue
            for name in names:
                rgba = np.asarray(Image.open(build.OUT / f"{name}.png"), int)
                painted = (rgba[..., 3] > 127) & ring
                same = ((np.abs(rgba[None, ..., :3] - fulls[..., :3]).sum(-1) == 0) & (fulls[..., 3] > 127)).any(0)
                differ = painted & ~same
                if differ.sum() > MOOD_EDGE_TOLERANCE * max(int(painted.sum()), 1):
                    drawn_edges.append(f"{name} : {int(differ.sum())} points sur {int(painted.sum())}")
    assert not drawn_edges, drawn_edges[:8]


def test_weedy_yard_is_the_yard_with_grass_in_its_joints():
    """L'herbe dans les joints près des murs (cahier, « Le pavage de la ville » ; lot 5, tâche 36) : le pavé herbu est
    une humeur du pavé de la ville (D23 : un seul pavé), aux mêmes pierres, plein pour plein, avec du vert dans ses
    joints ; il reste un pavé, pas une prairie. Repères mesurés : le pavé a 1,3 % de points verts, le talus 90 %."""
    assert piece_index.moods(INDEX).get("marsh_weedy_yard") == "marsh_yard"
    kinds = piece_index.grounds(INDEX)
    load = lambda name: np.asarray(Image.open(build.OUT / f"{name}.png").convert("RGB")).astype(int)
    green = lambda image: (image[..., 1] > image[..., 0] + 10) & (image[..., 1] > image[..., 2] + 10)
    yard_green, weedy_green, kept = [], [], []
    for yard_name in piece_index.full_tile_names("marsh_yard", *kinds["marsh_yard"]):
        yard, weedy = load(yard_name), load("marsh_weedy_yard" + yard_name[len("marsh_yard"):])
        yard_green.append(green(yard).mean())
        weedy_green.append(green(weedy).mean())
        kept.append((yard == weedy).all(-1).mean())
    assert np.mean(weedy_green) >= 0.06 and np.mean(weedy_green) >= 4 * np.mean(yard_green), (np.mean(weedy_green), np.mean(yard_green))
    assert max(weedy_green) <= 0.35, max(weedy_green)
    assert min(kept) >= 0.5, min(kept)


def test_weedy_yard_fades_in_two_rows():
    """D29, tâche 41 (Rodolphe : « deux rangs en dégradé ») : le second rang est une humeur plus légère du même pavé
    (D23 : un seul pavé), aux mêmes pierres, plein pour plein ; le vert décroît du premier rang au second puis au pavé
    net, le second en a de 35 à 65 % du premier (« la moitié de la mousse ») ; il sème moitié moins de touffes."""
    assert piece_index.moods(INDEX).get("marsh_weedy_yard_light") == "marsh_yard"
    kinds = piece_index.grounds(INDEX)
    load = lambda name: np.asarray(Image.open(build.OUT / f"{name}.png").convert("RGB")).astype(int)
    green = lambda image: (image[..., 1] > image[..., 0] + 10) & (image[..., 1] > image[..., 2] + 10)
    shares = {"marsh_yard": [], "marsh_weedy_yard": [], "marsh_weedy_yard_light": []}
    kept = []
    for yard_name in piece_index.full_tile_names("marsh_yard", *kinds["marsh_yard"]):
        suffix = yard_name[len("marsh_yard"):]
        for ground in shares:
            shares[ground].append(green(load(ground + suffix)).mean())
        kept.append((load(yard_name) == load("marsh_weedy_yard_light" + suffix)).all(-1).mean())
    yard, first, second = (float(np.mean(shares[ground])) for ground in shares)
    assert first > second > yard and 0.35 <= second / first <= 0.65 and min(kept) >= 0.5, (yard, first, second, min(kept))
    tileset = levels.source("level/tileset.js").read_text(encoding="utf-8")
    sown = {ground: float(re.search(rf'paintedTerrain\("{ground}", \{{[^\n]*?semis: \{{ p: ([0-9.]+)', tileset).group(1))
            for ground in ("marsh_weedy_yard", "marsh_weedy_yard_light")}
    assert sown["marsh_weedy_yard_light"] == sown["marsh_weedy_yard"] / 2, sown


def test_weedy_yard_sows_grass_tufts():
    """Les touffes du pavé herbu (tâche 36) : un semis (src/rendu/pose.js), une touffe posée au hasard dans la case,
    hors de la grille ; peintes dans les joints de chaque carreau, elles revenaient au même endroit et dessinaient la
    grille (test_marsh_grounds_hide_the_grid). Une touffe est petite et verte, son pied au bas de l'image."""
    tileset = levels.source("level/tileset.js").read_text(encoding="utf-8")
    declaration = re.search(r'paintedTerrain\("marsh_weedy_yard", (\{.*\})\);', tileset)
    sown = re.findall(r'"(marsh_joint_grass_\w+)"', declaration.group(1) if declaration else "")
    assert len(sown) >= 2 and "semis" in declaration.group(1), declaration and declaration.group(1)
    for name in sown:
        entry = next(entry for entry in read_index() if entry.get("nom") == name)
        assert (entry["l"], entry["h"]) == (0.5, 0.5), entry
        rgba = np.asarray(Image.open(build.OUT / f"{name}.png")).astype(int)
        opaque = rgba[..., 3] > 127
        greens = opaque & (rgba[..., 1] > rgba[..., 0] + 10) & (rgba[..., 1] > rgba[..., 2])
        rows = np.nonzero(opaque.any(1))[0]
        assert 0.08 <= opaque.mean() <= 0.45 and greens.sum() >= 0.6 * opaque.sum() and rows.max() >= 12, (name, opaque.mean(), greens.sum(), rows)


def test_painted_ground_edges_meet():
    """Chaque sol peint se raccorde à lui-même (tâche 2.3, D15) : deux carreaux qui peuvent se toucher (mêmes
    coins le long du bord commun) ont la même transparence de part et d'autre de ce bord, à 2 points près.
    Le carreau 0 (aucun coin sur le sol) n'est pas dessiné : il compte comme vide. Une humeur (D20) n'est pas jugée
    ici : son sol de base est toujours posé dessous, ce qu'on voit à sa place a la transparence de ce sol, jugé ici,
    puisqu'elle ne le déborde pas (test_moods_stay_inside_their_base) ; ses pavés sont entiers des deux côtés d'un
    bord (test_stones_are_whole_across_seams), et le reste est transparent sur le sol de base."""
    seams = []
    kinds = piece_index.grounds(INDEX)
    moods = piece_index.moods(INDEX)
    for ground in PAINTED_GROUNDS:
        if ground in moods:
            continue
        names = piece_index.tile_names_by_mask(ground, *kinds[ground])
        opaque = {0: [np.zeros((CELL, CELL), bool)]}
        for mask, tile_names in names.items():
            opaque[mask] = [np.asarray(Image.open(build.OUT / f"{name}.png"))[..., 3] > 127 for name in tile_names]
        bit = lambda mask, value: bool(mask & value)
        for first in range(16):
            for second in range(16):
                # bord vertical : coins droits (2, 8) du carreau de gauche = coins gauches (1, 4) de celui de droite
                if bit(first, 2) == bit(second, 1) and bit(first, 8) == bit(second, 4):
                    for left in opaque[first]:
                        for right in opaque[second]:
                            gap = int((left[:, -1] != right[:, 0]).sum())
                            if gap > 2:
                                seams.append(f"{ground} {first} | {second} : {gap} points")
                # bord horizontal : coins bas (4, 8) du carreau du haut = coins hauts (1, 2) de celui du bas
                if bit(first, 4) == bit(second, 1) and bit(first, 8) == bit(second, 2):
                    for top in opaque[first]:
                        for bottom in opaque[second]:
                            gap = int((top[-1] != bottom[0]).sum())
                            if gap > 2:
                                seams.append(f"{ground} {first} / {second} : {gap} points")
    assert not seams, sorted(set(seams))[:8]


def test_stones_are_whole_across_seams():
    """Un pavé à cheval sur deux carreaux voisins est entier ou absent des deux côtés (marsh_paving.laid) : aux
    rangées (colonnes) où le tracé franchit le bord, deux carreaux qui peuvent se toucher posent les mêmes points, à
    2 points près (le poids des coins, d'un point à son voisin). Sinon la case coupe un pavé en deux."""
    from kit.canvas import Canvas
    from pieces.marsh_built import herringbone_layout, plank_layout, slab_layout
    from pieces.marsh_mud import MUD_WEIGHTS, ROUGHNESS as MUD_ROUGHNESS
    from pieces.marsh_paving import YARD_WEIGHTS, laid, row_layout, voronoi_layout
    from pieces.marsh_wetland import plate_layout
    canvas = Canvas(1, 1)
    pavings = {"cour": (voronoi_layout(canvas), {"seed": YARD_WEIGHTS}), "rue": (row_layout(canvas), {"seed": 631}),
               "dalles": (slab_layout(canvas), {"seed": YARD_WEIGHTS}), "planches": (plank_layout(canvas), {"seed": 851}),
               "briques": (herringbone_layout(canvas), {"seed": 811}),
               "plaques": (plate_layout(canvas), {"seed": MUD_WEIGHTS, "roughness": MUD_ROUGHNESS})}
    cut = []
    for paving, (layout, options) in pavings.items():
        stone_id = layout[0]
        rows, columns = stone_id[:, 0] == stone_id[:, -1], stone_id[0, :] == stone_id[-1, :]
        stones = {mask: laid(canvas, layout, mask, **options)[0] for mask in range(1, 16)}
        stones[0] = np.zeros((CELL, CELL), bool)
        bit = lambda mask, value: bool(mask & value)
        for first in range(16):
            for second in range(16):
                if bit(first, 2) == bit(second, 1) and bit(first, 8) == bit(second, 4):
                    gap = int((stones[first][rows, -1] != stones[second][rows, 0]).sum())
                    if gap > 2:
                        cut.append(f"{paving} {first} | {second} : {gap} points")
                if bit(first, 4) == bit(second, 1) and bit(first, 8) == bit(second, 2):
                    gap = int((stones[first][-1, columns] != stones[second][0, columns]).sum())
                    if gap > 2:
                        cut.append(f"{paving} {first} / {second} : {gap} points")
    assert not cut, cut[:8]


def test_pier_deck_is_seamless():
    """D23 (Rodolphe, (100, 53) : « pourquoi il y a des triples pontons ? ») : le plancher d'un ponton est d'un seul
    tenant — ses lames vont d'un bord à l'autre de la case, sans longeron sombre sur les côtés ; un longeron borde
    seulement le côté de l'ouvrage qui donne dehors (une variante par côté : _w, _e, _we ; couchées : _n, _s, _ns)."""
    from kit.canvas import Canvas
    from pieces import marsh_piers
    pieces = {piece.name: piece for piece in marsh_piers.PIECES}

    def sides(name, rows=False):
        canvas = Canvas(1, 1)
        pieces[name].draw(canvas)
        light = canvas.rgba[..., :3].astype(float).mean(axis=2)
        opaque = canvas.rgba[..., 3] > 0
        if rows:
            light, opaque = light.T, opaque.T
        band = lambda columns: float(light[:, columns][opaque[:, columns]].mean())
        middle = band(slice(8, CELL - 8))
        return band(slice(0, 3)) / middle, band(slice(CELL - 3, CELL)) / middle

    expected = {"marsh_pier": (False, False), "marsh_pier_w": (True, False), "marsh_pier_e": (False, True),
                "marsh_pier_we": (True, True)}
    wrong = {}
    for name, (west, east) in expected.items():
        if name not in pieces:
            wrong[name] = "absente"
            continue
        ratios = sides(name)
        if (ratios[0] < 0.8) != west or (ratios[1] < 0.8) != east:
            wrong[name] = tuple(round(ratio, 2) for ratio in ratios)
    # Couchées, les longerons bordent le nord et le sud : les mêmes bandes, prises en rangs.
    expected_turned = {"marsh_pier_eo": (False, False), "marsh_pier_eo_n": (True, False), "marsh_pier_eo_s": (False, True),
                       "marsh_pier_eo_ns": (True, True)}
    for name, (north, south) in expected_turned.items():
        if name not in pieces:
            wrong[name] = "absente"
            continue
        ratios = sides(name, rows=True)
        if (ratios[0] < 0.8) != north or (ratios[1] < 0.8) != south:
            wrong[name] = tuple(round(ratio, 2) for ratio in ratios)
    assert not wrong, wrong


def test_pier_end_heads_outward():
    """Relecture du lot 4 bis (le bout de ponton gardait ses longerons et posait sa poutre de tête et son échelle au
    milieu de la plate-forme des pontons tournés vers le nord ou l'ouest) : un bout de ponton par sens (_n, _s, _e,
    _w) ; ses côtés et son bord intérieur sont du plancher (aucune bande sombre), sa poutre de tête est au bord
    extérieur, dans son sens."""
    from kit.canvas import Canvas
    from pieces import marsh_piers
    pieces = {piece.name: piece for piece in marsh_piers.PIECES}
    wrong = {}
    for heading in ("n", "s", "e", "w"):
        name = f"marsh_pier_end_{heading}"
        if name not in pieces:
            wrong[name] = "absente"
            continue
        canvas = Canvas(1, 1)
        pieces[name].draw(canvas)
        light = canvas.rgba[..., :3].astype(float).mean(axis=2)
        if heading in ("e", "w"):
            light = light.T                                  # couché : la tête à l'est ou à l'ouest, prise en rangs
        deck = slice(0, 20) if heading in ("s", "e") else slice(CELL - 20, CELL)     # les rangs du plancher
        middle = float(light[deck, 8:CELL - 8].mean())
        sides = (float(light[deck, :3].mean()) / middle, float(light[deck, CELL - 3:].mean()) / middle)
        inner = float((light[:3] if heading in ("s", "e") else light[CELL - 3:]).mean()) / middle
        head_rows = range(CELL - 8, CELL - 5) if heading in ("s", "e") else range(5, 8)
        head = float(light[list(head_rows)].mean()) / middle
        if min(sides) < 0.8 or inner < 0.8 or head >= 0.8:
            wrong[name] = {"côtés": [round(ratio, 2) for ratio in sides], "intérieur": round(inner, 2), "tête": round(head, 2)}
    assert not wrong, wrong



RAMPART_PIECES = {**{f"marsh_curtain_{joints}_{draw}": (1, 5) for joints in ("00", "01", "10", "11") for draw in range(4)},
                  "marsh_tower_corner": None, "marsh_tower_gate": None, "marsh_gate_south": None,
                  "marsh_gate_south_vault": None, "marsh_stone_bridge": (1, 1), "marsh_stone_bridge_rail": None}


def rampart_pieces():
    from pieces import marsh_gates, marsh_ramparts
    return {piece.name: piece for piece in marsh_ramparts.PIECES + marsh_gates.PIECES}


def test_rampart_pieces_exist():
    """Lot 5, D25 : les pièces du front sud — 16 colonnes de courtine d'une case sur cinq (4 couples de joints,
    4 tirages), les tours, la porte du Marais et sa voûte, le pont de pierre ; chaque pièce peinte, de sa taille."""
    pieces = rampart_pieces()
    wrong = {}
    for name, size in RAMPART_PIECES.items():
        piece = pieces.get(name)
        if piece is None:
            wrong[name] = "absente"
        elif size is not None and (piece.cells_w, piece.cells_h) != size:
            wrong[name] = (piece.cells_w, piece.cells_h)
    assert not wrong, wrong


def curtain_light(piece):
    from kit.canvas import Canvas
    canvas = Canvas(piece.cells_w, piece.cells_h)
    piece.draw(canvas)
    return canvas.rgba[..., :3].astype(float)


def test_curtain_columns_meet():
    """D25 : deux colonnes de courtine qui partagent un joint (le joint est de l'une, ouest de l'autre, de même
    matière) se raccordent. Le bord d'une colonne coupe toujours une brique en son milieu (BOND_SHIFT) : l'écart de
    couleur entre la dernière colonne de points de l'une et la première de l'autre reste du même ordre qu'entre deux
    colonnes de points voisines dans une même brique, sur la face. Une brique dont la teinte suivrait la colonne au
    lieu du joint double au moins cet écart (mesuré au lot 5 : 2,21 contre 1,46 ; 6,61 sous cette mutation)."""
    from pieces.marsh_ramparts import BOND, BOND_SHIFT, COLUMN_CELLS, STRETCHER, WALL_FACE_CELLS
    pieces = rampart_pieces()
    light = {name: curtain_light(piece) for name, piece in pieces.items() if name.startswith("marsh_curtain_")}
    assert len(light) == 16, sorted(light)
    joints = {x for x in range(CELL) for course_shift in (0, 8)
              if (x + BOND_SHIFT + course_shift) % BOND in (STRETCHER - 1, BOND - 1)}
    face = slice((COLUMN_CELLS - WALL_FACE_CELLS) * CELL, COLUMN_CELLS * CELL)
    assert CELL - 1 not in joints and 0 not in joints, sorted(joints)
    in_brick = np.mean([np.abs(image[face, column] - image[face, column + 1]).mean()
                        for name, image in light.items() if name.endswith("_0")
                        for column in range(6, CELL - 7) if column not in joints and column + 1 not in joints])
    seams = {}
    for west_name, west in light.items():
        for east_name, east in light.items():
            if west_name.split("_")[2][1] == east_name.split("_")[2][0]:
                seams[(west_name, east_name)] = float(np.abs(west[face, CELL - 1] - east[face, 0]).mean())
    worst = max(seams, key=seams.get)
    assert seams[worst] <= 2 * in_brick, (worst, round(seams[worst], 2), round(float(in_brick), 2))


SALIENT_ENDS = ("end_w", "turn_w", "turn_e", "end_e")      # d'ouest en est, aux deux bouts d'un front du fossé
WALL_PIECES = {**{f"marsh_curtain_inner_{joints}_{draw}": (1, 5) for joints in ("00", "01", "10", "11") for draw in range(4)},
               **{f"marsh_wall_top_{name}": (1, 1) for name in ("moat", "town", "town_n", "town_nw", "moat_corner",
                                                               "moat_n", "moat_nw", "town_corner")},   # D29 : les angles saillants
               **{f"marsh_curtain_inner_{elbow}": (1, 5) for elbow in ("corner_nw", "corner_ne", "lip_e", "lip_w")},
               **{f"marsh_curtain_{end}": (1, 5) for end in SALIENT_ENDS},
               "marsh_gate_north": (2, 5)}


def wall_pieces():
    from pieces import marsh_ramparts, marsh_walls
    return {piece.name: piece for piece in marsh_ramparts.PIECES + marsh_walls.PIECES}


def test_wall_pieces_exist():
    """Lot 5, tâche 34 : le reste de l'enceinte — 12 colonnes du dedans (4 couples de joints, 3 tirages), 8 dessus de
    mur d'une case, les 4 colonnes des coudes des redans ; depuis D29 (une tour par coin), les 4 colonnes des bouts de
    front aux angles saillants, et plus de tour des redans. Chaque pièce de sa taille."""
    pieces = wall_pieces()
    wrong = {name: "absente" if name not in pieces else (pieces[name].cells_w, pieces[name].cells_h)
             for name, size in WALL_PIECES.items()
             if name not in pieces or (size is not None and (pieces[name].cells_w, pieces[name].cells_h) != size)}
    assert not wrong, wrong


def greenness(image):
    """Le vert d'un morceau d'image : le vert moins la moyenne du rouge et du bleu, en moyenne sur ses points."""
    return float((image[..., 1] - (image[..., 0] + image[..., 2]) / 2).mean())


def curtain_alpha(piece):
    from kit.canvas import Canvas
    canvas = Canvas(piece.cells_w, piece.cells_h)
    piece.draw(canvas)
    return canvas.rgba[..., 3]


def joint_step(images):
    """D30 : le saut de lumière d'un joint de dalles dans un dessus de mur (le plus fort d'un rang au suivant, en
    moyenne sur les dessus donnés). Un raccord entre deux dessus tombe sur un joint et doit lui ressembler."""
    return float(np.mean([max(np.abs(image[row] - image[row + 1]).mean() for row in range(CELL - 1)) for image in images]))


def test_inner_curtain_foot_is_dry():
    """La colonne du dedans a son pied sur le pavé : ses 5 points du bas sont de la pierre (sans vert), quand le pied de
    la courtine du fossé porte ses algues (vert). Son dessus est retourné (D30) : le parapet crénelé au nord, où l'on
    voit à travers les créneaux (points vides entre deux merlons pleins), et le muret de la ville au sud, au-dessus de
    la face, plus clair que les dalles ; plus d'herbe sur aucun dessus. Mesuré : merlon plein, créneau vide sur les
    12 rangs du haut ; muret 189 contre 112 sur les dalles ; vert moyen du dessus -4,6 et -7,3."""
    from pieces.marsh_ramparts import TOP
    from pieces.marsh_wall_walk import MERLON_RISE
    pieces = wall_pieces()
    inner, outer = curtain_light(pieces["marsh_curtain_inner_00_0"]), curtain_light(pieces["marsh_curtain_00_0"])
    alpha = curtain_alpha(pieces["marsh_curtain_inner_00_0"])
    measures = {"pied du dedans": greenness(inner[-5:]), "pied du fossé": greenness(outer[-5:]),
                "dessus du dedans": greenness(inner[:TOP]), "dessus du fossé": greenness(outer[:TOP])}
    assert measures["pied du dedans"] < 0 < measures["pied du fossé"], measures
    assert max(measures["dessus du dedans"], measures["dessus du fossé"]) < 0, measures
    crenel = np.concatenate([alpha[:MERLON_RISE, :4], alpha[:MERLON_RISE, -4:]], axis=1)
    assert crenel.max() == 0 and alpha[:MERLON_RISE, 9:23].min() > 0, (int(crenel.max()), int(alpha[:MERLON_RISE, 9:23].min()))
    rows = lambda first, last: [float(inner[row].mean()) for row in range(first, last)]
    parados, slabs = max(rows(TOP - 14, TOP - 2)), float(np.median(rows(TOP // 2 - 6, TOP // 2 + 6)))
    assert parados > slabs + 40, (round(parados), round(slabs))


def test_inner_face_has_its_repair():
    """Le cahier (« au moins 16 carreaux pour chaque face droite ») : la face vue de la ville a 4 tirages par couple de
    joints, comme celle du fossé (relecture du lot 5 : elle en avait 3, sans fente de tir ni anneau d'amarrage). Le
    quatrième est un rapiéçage, les « briques plus claires des réparations » : par rapport au tirage nu, des points
    plus clairs seulement, au moins 60, sur des rangs de briques entiers (du bas d'un rang au haut d'un autre), loin
    des joints de la colonne (DETAIL_SPAN, à une demi-brique près)."""
    from pieces.marsh_ramparts import COURSE, DETAIL_SPAN, TOP
    from pieces.marsh_walls import SOCLE_TOP
    pieces = wall_pieces()
    problems = {}
    for joints in ("00", "01", "10", "11"):
        plain = curtain_light(pieces[f"marsh_curtain_inner_{joints}_0"])[TOP:]
        repaired = curtain_light(pieces[f"marsh_curtain_inner_{joints}_3"])[TOP:]
        changed = np.nonzero((plain != repaired).any(axis=2))
        ups = plain.shape[0] - 1 - changed[0]
        darker = int((repaired.sum(axis=2) < plain.sum(axis=2)).sum())
        if (len(ups) < 60 or darker or (ups.min() - SOCLE_TOP) % COURSE or (ups.max() + 1 - SOCLE_TOP) % COURSE
                or changed[1].min() < DETAIL_SPAN[0] - 4 or changed[1].max() > DETAIL_SPAN[1] + 4):
            problems[joints] = {"points": len(ups), "plus sombres": darker, "rangs": (int(ups.min()), int(ups.max())) if len(ups) else None,
                                "colonnes": (int(changed[1].min()), int(changed[1].max())) if len(ups) else None}
    assert not problems, problems


def test_elbow_columns_turn_the_walkway():
    """Au coude d'un redan, le dessus de la colonne continue le chemin de ronde du mur qui arrive du nord (D30) : la
    colonne du côté du fossé ne garde le merlon qu'à son coin du fossé, les dalles à côté, là où la colonne ordinaire a
    son merlon sur tout son bord nord ; celle du côté de la ville porte le muret de la ville sur ce côté, plus clair que
    les dalles de la colonne ordinaire au même endroit. Leur face est celle de la colonne ordinaire aux joints de
    matière 0, au raccord près. Mesuré : merlon 155 à 159, dalles 117 à 131 ; muret 163, dalles 121 à 125."""
    from pieces.marsh_ramparts import TOP
    pieces = wall_pieces()
    image = {name: curtain_light(pieces[f"marsh_curtain_inner_{name}"]) for name in
             ("00_0", "corner_nw", "corner_ne", "lip_e", "lip_w")}
    north = lambda name, x0, x1: float(image[name][1:10, x0:x1].mean())
    merlons = {"ordinaire, nord": north("00_0", 13, 20), "coin nord-ouest, son coin": north("corner_nw", 1, 10),
               "coin nord-est, son coin": north("corner_ne", 22, 31)}
    slabs = {"coin nord-ouest, à côté": north("corner_nw", 13, 20), "coin nord-est, à côté": north("corner_ne", 12, 19)}
    assert min(merlons.values()) > max(slabs.values()) + 15, (merlons, slabs)
    side = lambda name, x0, x1: float(image[name][2:TOP - 8, x0:x1].mean())
    rims = {"lèvre est": side("lip_e", CELL - 8, CELL - 3) - side("00_0", CELL - 8, CELL - 3),
            "lèvre ouest": side("lip_w", 2, 7) - side("00_0", 2, 7)}
    assert min(rims.values()) > 25, rims
    assert max(greenness(picture[:TOP]) for picture in image.values()) < 0, {name: greenness(picture[:TOP]) for name, picture in image.items()}
    faces = {name: float(np.abs(image[name][TOP:] - image["00_0"][TOP:]).mean()) for name in image if name != "00_0"}
    assert max(faces.values()) < 2, faces


def test_salient_ends_turn_the_walkway():
    """D29 : un angle saillant sans tour. Le front du fossé y finit par deux colonnes dont le dessus tourne le chemin de
    ronde vers le mur qui monte au nord. Celle du bout (end) porte le parapet du fossé (pierre, plus clair) sur son bord
    du fossé, où la colonne ordinaire a ses dalles (D30 ; mesuré : 146 contre 129) ; ses pierres d'angle, claires et sans la couleur de la brique,
    marquent l'arête de sa face. Le reste des faces est celui de la colonne ordinaire aux joints 0. Les dessus se
    raccordent à leurs voisins : au nord, aux dessus du mur qui arrive (fossé et ville, retournés à l'est) ; entre eux ;
    à la colonne ordinaire. Un raccord tombe sur un joint de dalles (D30) : son écart reste sous une fois et demie le
    saut d'un joint à l'intérieur d'un dessus."""
    from pieces.marsh_ramparts import PLINTH_TOP, STRING_LOW, TOP
    pieces = wall_pieces()
    ends = {name: curtain_light(pieces[f"marsh_curtain_{name}"]) for name in SALIENT_ENDS}
    plain = curtain_light(rampart_pieces()["marsh_curtain_00_0"])
    rims = {"bout ouest, bord ouest": float(ends["end_w"][10:TOP - 14, 1:8].mean()),
            "bout est, bord est": float(ends["end_e"][10:TOP - 14, -8:-1].mean()),
            "ordinaire, bord ouest": float(plain[10:TOP - 14, 1:8].mean())}
    assert min(rims["bout ouest, bord ouest"], rims["bout est, bord est"]) > rims["ordinaire, bord ouest"] + 10, rims
    height = plain.shape[0]
    bricks = slice(height - STRING_LOW, height - PLINTH_TOP)
    colour = lambda image, columns: float((image[bricks, columns].max(axis=2) - image[bricks, columns].min(axis=2)).mean())
    quoins = {"bout ouest": colour(ends["end_w"], slice(0, 5)), "bout est": colour(ends["end_e"], slice(-5, None)),
              "brique": colour(plain, slice(0, 5))}
    assert max(quoins["bout ouest"], quoins["bout est"]) < 0.6 * quoins["brique"], quoins
    light = {"bout ouest": float(ends["end_w"][bricks, :5].mean()), "bout est": float(ends["end_e"][bricks, -5:].mean()),
             "brique": float(plain[bricks, :5].mean())}
    assert min(light["bout ouest"], light["bout est"]) > light["brique"] + 8, light
    faces = {"coude ouest": np.abs(ends["turn_w"][TOP:] - plain[TOP:]).mean(),
             "coude est": np.abs(ends["turn_e"][TOP:] - plain[TOP:]).mean(),
             "bout ouest, loin de l'arête": np.abs(ends["end_w"][TOP:, 14:] - plain[TOP:, 14:]).mean(),
             "bout est, loin de l'arête": np.abs(ends["end_e"][TOP:, :-14] - plain[TOP:, :-14]).mean()}
    assert max(faces.values()) < 2, faces
    tops = {name: curtain_light(pieces[f"marsh_wall_top_{name}"]) for name in ("moat", "town")}
    inside = joint_step(tops.values())
    top = {name: image[:TOP] for name, image in ends.items()}
    seams = {"bout ouest | dessus du fossé": np.abs(top["end_w"][0] - tops["moat"][-1]).mean(),
             "coude ouest | dessus de la ville": np.abs(top["turn_w"][0] - tops["town"][:, ::-1][-1]).mean(),
             "coude est | dessus de la ville": np.abs(top["turn_e"][0] - tops["town"][-1]).mean(),
             "bout est | dessus du fossé": np.abs(top["end_e"][0] - tops["moat"][:, ::-1][-1]).mean(),
             "bout | coude, ouest": np.abs(top["end_w"][:, -1] - top["turn_w"][:, 0]).mean(),
             "coude ouest | ordinaire": np.abs(top["turn_w"][:, -1] - plain[:TOP, 0]).mean(),
             "ordinaire | coude est": np.abs(plain[:TOP, -1] - top["turn_e"][:, 0]).mean(),
             "coude | bout, est": np.abs(top["turn_e"][:, -1] - top["end_e"][:, 0]).mean()}
    worst = max(seams, key=seams.get)
    assert seams[worst] <= 1.5 * inside, ({name: round(float(value), 2) for name, value in seams.items()}, round(float(inside), 2))


def test_salient_corner_tops_meet():
    """D29 : au coin nord d'un angle saillant sans tour, les dessus se raccordent à leurs voisins comme le long d'un mur.
    Coin nord-ouest, relevé sur le plan (73-74, 76-78) : le coin (moat_nw, à l'endroit) sur le dessus du fossé ; sa
    voisine du rang nord (moat_n) et celle du rang suivant (town_corner), retournées comme le côté ville du mur de
    l'ouest (town_e), entre le coin et la face du dedans du mur du nord (la colonne du dedans, ses deux cases). Le coin
    nord-est en est le miroir. Entre dessus de mur, un raccord tombe sur un joint de dalles (D30) : son écart reste sous
    une fois et demie le saut d'un joint à l'intérieur d'un dessus. Contre le dessus de la colonne du dedans, peint autrement (retourné du nord au sud, son propre
    bruit), le raccord n'est pas meilleur aux coudes des redans depuis la tâche 34 (mesuré : 14,1 et 13,7) : il n'y est
    pas pire qu'eux, à un quart près. Un dessus retourné à tort y donnait 29 à 49."""
    from pieces.marsh_ramparts import TOP
    pieces = wall_pieces()
    tops = {name: curtain_light(pieces[f"marsh_wall_top_{name}"]) for name in ("moat", "town", "moat_nw", "moat_n", "town_corner")}
    inner = curtain_light(pieces["marsh_curtain_inner_00_0"])[:TOP]
    flip = lambda name: tops[name][:, ::-1]
    inside = joint_step([tops["moat"], tops["town"]])
    west = {"coin | fossé, au sud": (tops["moat_nw"][-1], tops["moat"][0]),
            "rang nord | rang suivant": (flip("moat_n")[-1], flip("town_corner")[0]),
            "rang suivant | ville, au sud": (flip("town_corner")[-1], flip("town")[0]),
            "coin | rang nord": (tops["moat_nw"][:, -1], flip("moat_n")[:, 0]),
            "fossé | rang suivant": (tops["moat"][:, -1], flip("town_corner")[:, 0]),
            "rang nord | colonne du dedans": (flip("moat_n")[:, -1], inner[:CELL, 0]),
            "rang suivant | colonne du dedans": (flip("town_corner")[:, -1], inner[CELL:, 0])}
    east = {"coin | fossé, au sud": (flip("moat_nw")[-1], flip("moat")[0]),
            "rang nord | rang suivant": (tops["moat_n"][-1], tops["town_corner"][0]),
            "rang suivant | ville, au sud": (tops["town_corner"][-1], tops["town"][0]),
            "rang nord | coin": (tops["moat_n"][:, -1], flip("moat_nw")[:, 0]),
            "rang suivant | fossé": (tops["town_corner"][:, -1], flip("moat")[:, 0]),
            "colonne du dedans | rang nord": (inner[:CELL, -1], tops["moat_n"][:, 0]),
            "colonne du dedans | rang suivant": (inner[CELL:, -1], tops["town_corner"][:, 0])}
    seams = {f"{corner} : {name}": round(float(np.abs(one - other).mean()), 2)
             for corner, pairs in (("ouest", west), ("est", east)) for name, (one, other) in pairs.items()}
    against = {name: value for name, value in seams.items() if "colonne" in name}
    between = {name: value for name, value in seams.items() if name not in against}
    assert max(between.values()) <= 1.5 * inside, (between, round(float(inside), 2))
    elbows = {name: curtain_light(pieces[f"marsh_curtain_inner_{name}"])[:TOP] for name in ("10_0", "01_0", "corner_nw", "corner_ne")}
    elbow = max(np.abs(elbows["10_0"][:, -1] - elbows["corner_nw"][:, 0]).mean(),
                np.abs(elbows["corner_ne"][:, -1] - elbows["01_0"][:, 0]).mean())
    assert max(against.values()) <= 1.25 * elbow, (against, round(float(elbow), 2))


def test_north_gate_opens_an_arch_on_its_passage():
    """Tâche 35 : la porte du nord vue de la ville, sur les 2 cases de son passage et 5 de haut, ancrée au milieu de son
    pied comme une colonne du dedans. Son arche est vide jusqu'à 1,6 case au-dessus du pied, au milieu : le sol du
    passage, sous l'ombre de sa voûte, et le héros qui la passe s'y voient. Ses piédroits sont pleins, la face aussi
    au-dessus de la clé ; son dessus est plein sous les merlons (D30) — on ne voit à travers qu'entre deux merlons,
    sur leurs 12 rangs du haut — sans herbe, le muret de la ville au sud plus clair que les dalles."""
    from kit.canvas import Canvas
    from pieces.marsh_ramparts import TOP
    from pieces.marsh_wall_walk import MERLON_RISE
    piece = wall_pieces()["marsh_gate_north"]
    assert (piece.anchor_x, piece.anchor_y) == (1, 5), (piece.anchor_x, piece.anchor_y)
    canvas = Canvas(piece.cells_w, piece.cells_h)
    piece.draw(canvas)
    alpha, light = canvas.rgba[..., 3], canvas.rgba[..., :3].astype(float)
    foot, middle = canvas.height_px, canvas.width_px // 2
    parts = {"arche": alpha[foot - round(1.6 * CELL):foot, middle - 8:middle + 8],
             "piédroits": np.concatenate([alpha[foot - CELL:foot - 1, 1:5], alpha[foot - CELL:foot - 1, -5:-1]]),
             "sur la clé": alpha[TOP + 1:TOP + 6, middle - 8:middle + 8], "dessus": alpha[MERLON_RISE:TOP]}
    assert parts["arche"].max() == 0 and parts["piédroits"].min() > 0 and parts["sur la clé"].min() > 0, \
        {name: (int(part.min()), int(part.max())) for name, part in parts.items()}
    assert (parts["dessus"] > 0).mean() > 0.97, float((parts["dessus"] > 0).mean())
    rows = [float(light[row, 6:-6].mean()) for row in range(TOP)]
    measures = {"vert du dessus": greenness(light[:TOP, 6:-6]), "muret": max(rows[TOP - 14:TOP - 2]),
                "dalles": float(np.median(rows[TOP // 2 - 6:TOP // 2 + 6]))}
    assert measures["vert du dessus"] < 0 and measures["muret"] > measures["dalles"] + 25, measures


def test_tower_door_fits_above_walkway():
    """D29, tâche 38 (choix de Rodolphe : rehausser toutes les tours) : le fût monte au-dessus du chemin de ronde
    (relevé de WALL_FACE_CELLS, 3 cases) d'assez pour qu'une porte y laisse passer le héros — sa hauteur peinte,
    mesurée sur son image (50 points), et 8 points de linteau. C'est la porte du lot 6 ; à 4 cases, il restait 32
    points."""
    from kit.canvas import Canvas
    from pieces import hero_pack
    from pieces.marsh_ramparts import TOWER_BODY_CELLS, WALL_FACE_CELLS
    hero = next(piece for piece in hero_pack.PIECES if piece.name == "heros_s_idle0")
    canvas = Canvas(hero.cells_w, hero.cells_h)
    hero.draw(canvas)
    tall = hero.anchor_y * CELL - np.nonzero((canvas.rgba[..., 3] > 0).any(axis=1))[0].min()
    above = (TOWER_BODY_CELLS - WALL_FACE_CELLS) * CELL
    assert above >= tall + 8, (above, round(float(tall), 1))


IVY_SHEETS = {f"marsh_wall_ivy_{width}_{draw}": width for width in (1, 2, 3) for draw in range(2)}
CRACKS = {f"marsh_wall_crack_{face}_{draw}": face for face in ("outer", "inner") for draw in range(3)}


def dressing_images():
    """Les pièces d'habillage des faces (D29, tâche 40) peintes : nom → RGBA."""
    from kit.canvas import Canvas
    from pieces import marsh_wall_dressing
    images = {}
    for piece in marsh_wall_dressing.PIECES:
        canvas = Canvas(piece.cells_w, piece.cells_h)
        piece.draw(canvas)
        images[piece.name] = (piece, canvas.rgba)
    return images


def test_wall_dressing_pieces_exist():
    """D29, tâche 40 : des nappes de lierre de 1, 2 et 3 colonnes (2 tirages chacune) et des fissures (3 dessins pour
    la face du fossé, 3 pour celle de la ville, dont les rangs de briques ne sont pas calés pareil) ; chaque pièce de la
    hauteur d'une colonne (le pied au pied de la face), de la largeur de ses colonnes, son pied au milieu de la
    première, et peinte."""
    from pieces.marsh_ramparts import COLUMN_CELLS
    images = dressing_images()
    expected = {**IVY_SHEETS, **{name: 1 for name in CRACKS}}
    wrong = {name: "absente" if name not in images else
             (images[name][0].cells_w, images[name][0].cells_h, images[name][0].anchor_x, images[name][0].anchor_y,
              int((images[name][1][..., 3] > 0).sum()))
             for name, width in expected.items()
             if name not in images or (images[name][0].cells_w, images[name][0].cells_h) != (width, COLUMN_CELLS)
             or (images[name][0].anchor_x, images[name][0].anchor_y) != (0.5, COLUMN_CELLS)
             or (images[name][1][..., 3] > 0).sum() < 40}
    assert not wrong and set(images) == set(expected), (wrong, sorted(set(images) ^ set(expected)))


def test_ivy_crosses_column_seams():
    """D29, tâche 40 : une nappe de lierre de 2 ou 3 colonnes est d'un seul tenant : à chaque joint de deux colonnes,
    au moins 8 rangs de points sont opaques des deux côtés du joint (la dernière colonne de points de l'une, la première
    de l'autre). Une nappe ne déborde pas sur le dessus du mur au-delà de la couvertine (COPING)."""
    from pieces.marsh_ramparts import COPING
    images = dressing_images()
    wrong = {}
    for name, width in IVY_SHEETS.items():
        rgba = images[name][1]
        opaque = rgba[..., 3] > 0
        for seam in range(1, width):
            both = int((opaque[:, seam * CELL - 1] & opaque[:, seam * CELL]).sum())
            if both < 8:
                wrong[f"{name} joint {seam}"] = both
        if opaque[:COPING - 2].any():
            wrong[f"{name} au-dessus de la couvertine"] = int(opaque[:COPING - 2].sum())
    assert not wrong, wrong


def test_cracks_follow_the_joints():
    """D29, tâche 40 : une fissure suit les joints de la brique de sa face — l'appareil de la courtine du fossé (calé
    sur PLINTH_TOP) ou celui de la face de la ville (calé sur SOCLE_TOP) : 85 % au moins de ses points sombres tombent
    sur un joint, et elle en couvre 24 points au moins, sur 3 rangs de briques au moins."""
    from kit.canvas import Canvas
    from pieces.marsh_ramparts import COURSE, PLINTH_TOP, brick_bond
    from pieces.marsh_walls import SOCLE_TOP
    images = dressing_images()
    wrong = {}
    for name, face in CRACKS.items():
        piece, rgba = images[name]
        canvas = Canvas(piece.cells_w, piece.cells_h)
        up = canvas.height_px - 1 - canvas.ys
        _, _, _, bed, head, _, _ = brick_bond(canvas, up, 0, 0, PLINTH_TOP if face == "outer" else SOCLE_TOP)
        dark = (rgba[..., 3] > 128) & (rgba[..., :3].astype(float).mean(axis=2) < 70)
        on_joints = float((dark & (bed | head)).sum() / max(1, dark.sum()))
        courses = len(np.unique(np.floor(up[dark] / COURSE)))
        if on_joints < 0.85 or dark.sum() < 24 or courses < 3:
            wrong[name] = {"sur les joints": round(on_joints, 2), "points": int(dark.sum()), "rangs": courses}
    assert not wrong, wrong


def tower_image(name):
    from kit.canvas import Canvas
    piece = rampart_pieces()[name]
    canvas = Canvas(piece.cells_w, piece.cells_h)
    piece.draw(canvas)
    return canvas.rgba


def test_towers_have_machicolations():
    """D29, tâche 38 : en haut du fût, une couronne en saillie de 4 points sur des consoles, des jours sombres entre
    elles — sous le parapet crénelé d'une tour d'angle, sous le débord de la poivrière d'une tour de porte. L'image de
    la tour d'angle est plus large de 6 points au moins au rang de la couronne qu'au milieu du fût (la poivrière, elle,
    déborde déjà). Sous la couronne, sur le devant de chaque tour, le quart le plus sombre des points (les jours) est
    plus sombre que la moitié du quart le plus clair (les consoles)."""
    from pieces.marsh_ramparts import CORNER_TOWER_RADIUS, GATE_ROOF_CELLS, GATE_TOWER_RADIUS, TOWER_BODY_CELLS, tower_frame
    body = TOWER_BODY_CELLS * CELL
    image = tower_image("marsh_tower_corner")
    _, _, (centre_x, centre_y), _ = tower_frame(CORNER_TOWER_RADIUS, 0)
    alpha = image[..., 3] > 0
    extent = lambda row: int(np.ptp(np.nonzero(alpha[round(row)])[0]))
    widths = {"couronne": extent(centre_y - body + 6), "fût": extent(centre_y - body + 48)}
    assert widths["couronne"] >= widths["fût"] + 6, widths
    from pieces.marsh_ramparts import CONSOLE_DROP, MACHICOLATION_BAND
    contrast = {}
    for name, radius_cells, roof_cells in (("marsh_tower_corner", CORNER_TOWER_RADIUS, 0),
                                           ("marsh_tower_gate", GATE_TOWER_RADIUS, GATE_ROOF_CELLS)):
        light = tower_image(name)[..., :3].astype(float).mean(axis=2)
        _, _, (centre_x, centre_y), _ = tower_frame(radius_cells, roof_cells)
        radius = radius_cells * CELL
        # Le devant de la tour, sous le bandeau de la couronne (vu 4 points plus bas que le fût : sa saillie), au milieu
        # (au quart du rayon de part et d'autre, le fût n'y recule que de 3 points).
        rows = slice(round(centre_y + radius - body + MACHICOLATION_BAND + 5),
                     round(centre_y + radius - body + MACHICOLATION_BAND + CONSOLE_DROP - 1))
        band = np.sort(light[rows, round(centre_x - radius / 4):round(centre_x + radius / 4)].ravel())
        quarter = len(band) // 4
        contrast[name] = round(float(band[:quarter].mean() / band[-quarter:].mean()), 2)
    assert max(contrast.values()) < 0.5, contrast


def foot_band(image, feet):
    """Le bord de la bande sale de chaque colonne de points (`feet` : x → rang de son pied), en points au-dessus du
    pied : le premier point, en montant, plus clair que les 8 dixièmes de la brique (sa médiane de 30 à 60 points
    au-dessus du pied). Rend les bords, le vert moyen sous eux et celui de la brique."""
    light = image.mean(axis=2)
    green = image[..., 1] - (image[..., 0] + image[..., 2]) / 2
    edges, band, brick = [], [], []
    for x, foot in feet.items():
        rising = light[foot::-1, x]
        edge = next((up for up, value in enumerate(rising[:40]) if value >= 0.8 * np.median(rising[30:60])), 40)
        edges.append(edge)
        band.append(green[foot - edge + 1:foot + 1, x].mean() if edge else 0.0)
        brick.append(green[foot - 59:foot - 29, x].mean())
    return np.array(edges), float(np.mean(band)), float(np.mean(brick))


def test_wet_foot_is_dirty():
    """D29, tâche 39 (« un mur qui touche l'eau est toujours un peu sale ») : au pied d'une colonne du fossé et d'une
    tour, la vase et les algues montent sur le cordon de pierre jusqu'à un bord irrégulier (foot_band). Mesuré avant
    (courtine 00_0) : le bord à 5 points partout, 8 aux joints du cordon — le cordon, clair, au ras de l'eau. Exigé, sur
    les courtines nues (les quatre couples de joints) et sur le devant des deux tours : la moitié des colonnes de points
    au moins à 8 points ; 3 points au moins entre le dixième le plus bas et le dixième le plus haut des bords ; sous le
    bord, la bande plus verte que la brique. Les faces au pied sec ne changent pas (test_inner_curtain_foot_is_dry)."""
    from pieces.marsh_ramparts import CORNER_TOWER_RADIUS, GATE_ROOF_CELLS, GATE_TOWER_RADIUS, tower_frame
    pieces = rampart_pieces()
    images = {}
    for joints in ("00", "01", "10", "11"):
        image = curtain_light(pieces[f"marsh_curtain_{joints}_0"])
        images[f"courtine {joints}"] = (image, {x: image.shape[0] - 1 for x in range(CELL)})
    for name, radius_cells, roof_cells in (("marsh_tower_corner", CORNER_TOWER_RADIUS, 0),
                                           ("marsh_tower_gate", GATE_TOWER_RADIUS, GATE_ROOF_CELLS)):
        rgba = tower_image(name)
        _, _, (centre_x, _), _ = tower_frame(radius_cells, roof_cells)
        quarter = radius_cells * CELL / 4
        columns = range(round(centre_x - quarter), round(centre_x + quarter))
        images[name] = (rgba[..., :3].astype(float), {x: int(np.nonzero(rgba[:, x, 3])[0].max()) for x in columns})
    measures = {}
    for name, (image, feet) in images.items():
        edges, band, brick = foot_band(image, feet)
        measures[name] = {"bord médian": float(np.median(edges)),
                          "écart des bords": float(np.percentile(edges, 90) - np.percentile(edges, 10)),
                          "vert de la bande": round(band, 1), "vert de la brique": round(brick, 1)}
    wrong = {name: values for name, values in measures.items()
             if values["bord médian"] < 8 or values["écart des bords"] < 3 or values["vert de la bande"] <= values["vert de la brique"]}
    assert not wrong, wrong


def test_dry_tower_foot_is_clean():
    """Relecture du lot 5 (le plan, tâche 39 : « le pied d'une tour dans l'eau » ; « les faces au pied sec ne changent
    pas ») : les deux tours de la porte du nord ont le pied sur le pavé de la ville, et portaient la vase du fossé. Leur
    dessin, marsh_tower_gate_dry, n'a ni vase ni algues : sur le devant, ses 5 points du bas sont sans vert quand ceux de
    marsh_tower_gate en portent, et son bord sale (foot_band) reste sous 8 points en médiane ; à 24 points au-dessus du
    pied, les deux dessins sont les mêmes (même fissure, même lierre)."""
    from pieces.marsh_ramparts import GATE_ROOF_CELLS, GATE_TOWER_RADIUS, tower_frame
    _, _, (centre_x, _), _ = tower_frame(GATE_TOWER_RADIUS, GATE_ROOF_CELLS)
    quarter = GATE_TOWER_RADIUS * CELL / 4
    front = range(round(centre_x - quarter), round(centre_x + quarter))
    images = {name: tower_image(name) for name in ("marsh_tower_gate", "marsh_tower_gate_dry")}
    measures = {}
    for name, rgba in images.items():
        image = rgba[..., :3].astype(float)
        feet = {x: int(np.nonzero(rgba[:, x, 3])[0].max()) for x in front}
        edges, _, _ = foot_band(image, feet)
        measures[name] = {"vert du pied": round(greenness(np.array([image[feet[x] - 4:feet[x] + 1, x] for x in front])), 1),
                          "bord médian": float(np.median(edges))}
    wet, dry = images.values()
    opaque = [x for x in range(wet.shape[1]) if wet[:, x, 3].any()]
    measures["points différents à 24 points du pied"] = sum(
        int((wet[:int(np.nonzero(wet[:, x, 3])[0].max()) - 24, x] != dry[:int(np.nonzero(wet[:, x, 3])[0].max()) - 24, x]).any(axis=1).sum())
        for x in opaque)
    assert measures["marsh_tower_gate_dry"]["vert du pied"] < 0 < measures["marsh_tower_gate"]["vert du pied"], measures
    assert measures["marsh_tower_gate_dry"]["bord médian"] < 8 and measures["points différents à 24 points du pied"] == 0, measures


def test_wall_tops_put_the_coping_on_the_moat():
    """D30 : le dessus du côté du fossé porte le parapet de pierre (appui et merlons) sur son bord ouest, plus clair que
    les dalles juste après ; celui du côté ville, le muret de la ville sur son bord ouest, plus clair que ses dalles.
    Ni herbe ni terre : vert moyen négatif. Mesuré : parapet 141 à 171, muret 161 à 183, dalles 104 à 135."""
    pieces = wall_pieces()
    moat, town = curtain_light(pieces["marsh_wall_top_moat"]), curtain_light(pieces["marsh_wall_top_town"])
    measures = {"parapet": float(moat[:, 2:10].mean()), "dalles du fossé": float(moat[:, 13:19].mean()),
                "muret": float(town[:, 1:5].mean()), "dalles de la ville": float(town[:, 8:19].mean())}
    assert measures["parapet"] > measures["dalles du fossé"] + 25 and measures["muret"] > measures["dalles de la ville"] + 25, measures
    assert max(greenness(moat), greenness(town)) < 0, (greenness(moat), greenness(town))


def test_wall_tops_run_along_the_wall():
    """Une file de dessus de mur se raccorde : d'une case à la suivante du nord au sud (le bas d'un dessus contre le
    haut du suivant), et d'un côté du mur à l'autre (le dessus du fossé contre le miroir de celui de la ville, à
    l'ouest ; l'inverse à l'est). Un raccord tombe sur un joint de dalles (D30) : son écart reste sous une fois et demie
    le saut d'un joint à l'intérieur d'un dessus. Le parapet et le muret, qui n'ont pas de joint, filent d'une case à
    l'autre : leur écart au raccord nord-sud ne dépasse pas le plus fort saut d'un de leurs rangs au suivant (une
    tache de lichen y saute aussi ; mesuré : 0,8 et 10,5)."""
    pieces = wall_pieces()
    images = {name: curtain_light(pieces[f"marsh_wall_top_{name}"]) for name in ("moat", "town")}
    inside = joint_step(images.values())
    seams = {f"{name} nord-sud": float(np.abs(image[-1] - image[0]).mean()) for name, image in images.items()}
    seams["ouest : fossé | ville"] = float(np.abs(images["moat"][:, -1] - images["town"][:, ::-1][:, 0]).mean())
    seams["est : ville | fossé"] = float(np.abs(images["town"][:, -1] - images["moat"][:, ::-1][:, 0]).mean())
    worst = max(seams, key=seams.get)
    assert seams[worst] <= 1.5 * inside, (worst, round(seams[worst], 2), round(float(inside), 2))
    bands = {"parapet": images["moat"][:, :12], "muret": images["town"][:, :6]}
    runs = {name: (float(np.abs(band[-1] - band[0]).mean()), max(float(np.abs(band[row] - band[row + 1]).mean()) for row in range(CELL - 1)))
            for name, band in bands.items()}
    assert all(seam <= step for seam, step in runs.values()), runs


def test_marsh_grounds_have_their_full_tiles():
    """Chaque sol du marais a les carreaux pleins que demande le cahier, et il est à parité (D20)."""
    kinds = piece_index.grounds(INDEX)
    problems = [f"{ground} absent de l'index" for ground in MARSH_FULL_TILES if ground not in kinds]
    for ground, wanted in MARSH_FULL_TILES.items():
        if ground in kinds:
            count = len(piece_index.full_tile_names(ground, *kinds[ground]))
            if count < wanted or not kinds[ground][2]:
                problems.append(f"{ground} : {count} pleins, parité {kinds[ground][2]}")
    assert not problems, problems


def test_parity_tiles_share_their_edges():
    """Les pleins d'une même matière (D20) ont le même cadre (couleur et relief) et diffèrent deux à deux au cœur du
    carreau : les deux parités, et pour le plein sans matière, ses tirages (piece_index.PLAIN_DRAWS par parité)."""
    problems = []
    frame = np.ones((CELL, CELL), bool)
    frame[PARITY_FRAME:-PARITY_FRAME, PARITY_FRAME:-PARITY_FRAME] = False
    for ground, (corners, edges, parity) in piece_index.grounds(INDEX).items():
        if not parity:
            continue
        if parity != piece_index.PLAIN_DRAWS:
            problems.append(f"{ground} : {parity} tirages dans l'index au lieu de {piece_index.PLAIN_DRAWS}")
        for labels in range(16):
            sides = range(2 * piece_index.PLAIN_DRAWS if labels == 0 else 2)
            images = [[np.asarray(Image.open(build.OUT / f"{ground}_15_{labels}_{side}{kind}.png")).astype(int)
                       for kind in ("", ".relief")] for side in sides]
            for side, other in zip(sides, images[1:]):
                for first, second in zip(images[0], other):
                    if (first[frame] != second[frame]).any():
                        problems.append(f"{ground}_15_{labels}_{side + 1} : cadre différent du 15_{labels}_0")
            for first in range(len(images)):
                for second in range(first + 1, len(images)):
                    if int((images[first][0] != images[second][0]).any(axis=-1).sum()) < 12:
                        problems.append(f"{ground}_15_{labels} : {first} et {second} presque identiques")
    assert not problems, sorted(set(problems))[:8]


def colour_count(names):
    """Le nombre de couleurs des points opaques de ces pièces, prises ensemble."""
    colours = set()
    for name in names:
        rgba = np.asarray(Image.open(build.OUT / f"{name}.png").convert("RGBA"))
        colours |= {tuple(pixel) for pixel in rgba[rgba[..., 3] > 127][:, :3]}
    return len(colours)


# Rodolphe, le 17/12 : « l'ensemble des choses qui composent le tileset doivent être en au moins 60 couleurs ou
# 90 couleurs, pour ajouter de la profondeur et du détail ». Un carreau plein, une touffe, une grotte : 60 chacun.
# Un coquillage de 16 points n'en porte pas 60 : c'est sa famille (les semis d'un même sol) qui les porte.
OPAL_PIECES = ("opal_tuft_a", "opal_tuft_b", "opal_marram_a", "opal_marram_b", "opal_stairs", "cave_mouth", "boat", "boat_green",
               "lighthouse", "opal_tree_a", "opal_tree_b", "opal_tree_c", "opal_buckthorn", "opal_pier", "opal_pier_rail",
               "stall_fish", "stall_grocery", "stall_baskets", "street_lamp", "fish_crates", "barrels", "bench", "hand_pump")
# Tous les bâtiments du village sont peints (lot 3) : chacun est tenu au même seuil, lu dans la carte.
INTERIOR_MODULES = ("interior_room", "interior_furniture", "workshop_furniture")
OPAL_SEED_FAMILIES = {"sable": ("opal_shell_cockle", "opal_shell_mussel", "opal_shell_whelk", "opal_pebbles", "opal_starfish", "opal_wrack"),
                      "herbe": ("opal_daisies", "opal_clover", "opal_thrift", "opal_buttercups")}


def test_opal_tileset_has_sixty_colours():
    poor = []
    kinds = piece_index.grounds(INDEX)
    for ground in PAINTED_GROUNDS:
        for name in piece_index.full_tile_names(ground, *kinds[ground]):
            count = colour_count([name])
            if count < 60:
                poor.append(f"{name} : {count}")
    from kit.village_map import buildings
    # Le jeu de tuiles des intérieurs (lot 4) : chacune de ses pièces, sols et murs compris.
    interior = tuple(piece.name for module in INTERIOR_MODULES for piece in importlib.import_module(f"pieces.{module}").PIECES)
    for name in OPAL_PIECES + tuple(building.name for building in buildings()) + interior:
        count = colour_count([name])
        if count < 60:
            poor.append(f"{name} : {count}")
    for family, names in OPAL_SEED_FAMILIES.items():
        count = colour_count(names)
        if count < 60:
            poor.append(f"semis du {family} : {count}")
    assert not poor, poor


def test_figures_move_in_every_pose():
    """Les personnages peints (D16) : chaque image que l'index annonce est dessinée et porte ses 60 couleurs, et
    les images d'une même animation diffèrent toutes (un personnage qui marche ne reste jamais figé)."""
    from pieces.resident_packs import FIGURES
    problems = []
    for entry in piece_index.raw(INDEX):
        if "figure" not in entry or entry["figure"] in ("heros", "heros_act", "marsh_minot", *FIGURES):     # test_hero_is_the_pack (D41), test_minot_is_the_pack (D81), test_residents_are_the_packs (D105, D109)
            continue
        for view in piece_index.FIGURE_VIEWS:
            for animation, count in entry["poses"].items():
                names = [f"{entry['figure']}_{view}_{animation}{index}" for index in range(count)]
                images = [np.asarray(Image.open(build.OUT / f"{name}.png").convert("RGBA")) for name in names]
                problems += [f"{name} : {colour_count([name])} couleurs" for name in names if colour_count([name]) < 60]
                for index in range(count):
                    for other in range(index + 1, count):
                        if np.array_equal(images[index], images[other]):
                            problems.append(f"{names[index]} = {names[other]}")
    assert not problems, problems[:12]


def test_hero_is_the_pack():
    """D41 : Quinquin est celui de son dessinateur. Chaque image de ses planches utilisée par le jeu y est point pour point,
    et toutes celles de l'index en viennent."""
    from pieces.hero_pack import ACTIONS, ACTION_SHEET, ROWS, SHEET, WALK, WALK_SHEET
    seen, wrong = 0, []
    for figure, sheet, width, height, clips in (("heros", WALK_SHEET, 32, 48, WALK), ("heros_act", ACTION_SHEET, 96, 96, ACTIONS)):
        entry = next(entry for entry in piece_index.raw(INDEX) if entry.get("figure") == figure)
        assert entry["poses"] == {name: len(columns) for name, columns in clips.items()}, figure
        for view, row in ROWS.items():
            for name, columns in clips.items():
                for index, column in enumerate(columns):
                    column = SHEET["colonnes"].index(column) if isinstance(column, str) else column
                    source = sheet[row * height:(row + 1) * height, column * width:(column + 1) * width]
                    image = np.asarray(Image.open(build.OUT / f"{figure}_{view}_{name}{index}.png").convert("RGBA"))
                    seen += 1
                    if not np.array_equal(image, source):
                        wrong.append(f"{figure}_{view}_{name}{index}")
    assert seen > 300 and not wrong, (seen, wrong[:8])


def test_minot_is_the_pack():
    """D81 : le Minot est celui de sa planche. Chaque point a une couleur de la planche, le pied touche le bas de l'image, rien ne
    déborde sur les côtés, et ses deux pas diffèrent entre eux et du repos."""
    from pieces.minot_pack import COUNTS, sheet
    entry = next(entry for entry in piece_index.raw(INDEX) if entry.get("figure") == "marsh_minot")
    assert entry["poses"] == COUNTS, entry["poses"]
    source = sheet()
    known = {tuple(colour) for colour in source[source[..., 3] > 0][:, :3].tolist()}
    problems = []
    for view in piece_index.FIGURE_VIEWS:
        images = {name: np.asarray(Image.open(build.OUT / f"marsh_minot_{view}_{name}.png").convert("RGBA"))
                  for name in ("idle0", "idle1", "walk0", "walk1", "walk2", "walk3")}
        for name, image in images.items():
            solid = image[..., 3] > 0
            if not {tuple(colour) for colour in image[solid][:, :3].tolist()} <= known:
                problems.append(f"{view} {name} : couleur absente de la planche")
            if not solid[-1].any() or solid[:, 0].any() or solid[:, -1].any() or solid[0].any() or not 50 <= solid.any(1).sum() <= 58:
                problems.append(f"{view} {name} : mal posé")
        problems += [f"{view} : {one} = {other}" for one, other in (("idle0", "idle1"), ("walk0", "walk2"), ("walk0", "walk1"), ("walk2", "walk3"))
                     if np.array_equal(images[one], images[other])]
    assert not problems, problems


def test_residents_are_the_packs():
    """D105, D109 : la famille de Quinquin et Solange sont celles de leurs planches. Chaque image et chaque relief du jeu y est point pour point, les pieds sur
    la même ligne que les autres habitants. Elles répètent des poses exprès, mais bougent : six poses de marche sur huit, jamais trois pareilles
    de suite, et un repos en deux temps."""
    from pieces.resident_packs import COUNTS, FIGURES, images
    poses = {entry["figure"]: entry["poses"] for entry in piece_index.raw(INDEX) if "figure" in entry}
    assert all(poses[figure] == COUNTS for figure in FIGURES), poses
    wrong, delivered = [], images()
    for name, sources in delivered.items():
        made = [np.asarray(Image.open(build.OUT / f"{name}{end}.png").convert("RGBA")) for end in ("", ".relief")]
        if not all(np.array_equal(one, other) for one, other in zip(made, sources)):
            wrong.append(f"{name} : différente de la planche")
        if "walk" not in name and np.flatnonzero(made[0][..., 3].any(1))[-1] != 61:
            wrong.append(f"{name} : mal posée")
    for figure in FIGURES:
        for view in piece_index.FIGURE_VIEWS:
            walk, idle = ([delivered[f"{figure}_{view}_{animation}{index}"][0].tobytes() for index in range(COUNTS[animation])] for animation in ("walk", "idle"))
            if len(set(walk)) < 6 or len(set(idle)) < 2 or any(len({walk[index - back] for back in range(3)}) == 1 for index in range(len(walk))):
                wrong.append(f"{figure} {view} : reste figé")
    assert len(delivered) == 52 * len(FIGURES) and not wrong, (len(delivered), wrong[:8])


def painted_house_images():
    """Les maisons peintes par le générateur : (bâtiment de la carte, réglages, image)."""
    from kit.village_map import buildings
    from pieces.houses import HOUSE_SPECS
    found = [(building, HOUSE_SPECS[building.name], Image.open(ART / "out" / f"{building.name}.png").convert("RGBA"))
             for building in buildings() if building.name in HOUSE_SPECS]
    assert len(found) >= 2, [building.name for building, _, _ in found]
    return found


def test_painted_doors_match_map():
    """La porte peinte tombe sur la case de porte de la carte (au milieu de la façade pour une maison fermée,
    là où se tient l'habitant du seuil) : 20 points au-dessus du pied, au centre de cette case, c'est la porte."""
    import numpy as np
    from kit.charter import RAMPS
    for building, spec, image in painted_house_images():
        door_x = building.width // 2 if building.door_x is None else building.door_x
        foot_px = round((building.height + 2 - 0.25) * CELL)
        pixel = np.asarray(image)[foot_px - 20, door_x * CELL + CELL // 2, :3]
        assert any((pixel == colour).all() for colour in RAMPS[spec.door]), (building.name, door_x, pixel)


def test_houses_differ():
    """Deux maisons du même générateur ne se ressemblent pas : alignées par le pied, elles diffèrent sur au moins
    60 % des points où l'une des deux est peinte."""
    import numpy as np
    images = [np.asarray(image) for _, _, image in painted_house_images()[:2]]
    rows, cols = min(image.shape[0] for image in images), min(image.shape[1] for image in images)
    first, second = (image[-rows:, :cols] for image in images)
    painted = (first[..., 3] > 0) | (second[..., 3] > 0)
    differ = painted & (np.abs(first[..., :3].astype(int) - second[..., :3].astype(int)).sum(-1) > 24)
    assert differ.sum() >= 0.6 * painted.sum(), differ.sum() / painted.sum()


def test_village_pieces_exist():
    """Chaque dessin que nomme la carte du village (bâtiment, meuble, tenue de la bestiole) a sa pièce."""
    village = (ART.parent / "src/biomes/opal_coast.js").read_text(encoding="utf-8")
    market = {"stall_fish", "stall_grocery", "stall_baskets", "street_lamp", "fish_crates", "barrels", "bench", "hand_pump"}
    named = set(re.findall(r'motif: "((?:house_|lighthouse|market_stall|boat|cave_mouth)[a-z_]*)"', village))
    named |= set(re.findall(r'motif: "(%s)"' % "|".join(sorted(market)), village))
    named |= {f"seal_{direction}0" for direction in "snoe"}
    missing = named - {entry["nom"] for entry in read_index()}
    assert len(named) >= 24 and not missing, sorted(missing)
    assert market <= named and "market_stall" not in named, sorted(market - named)


def colour_facts(name, box=None):
    """Les points opaques d'une pièce (ou d'un rectangle gauche, haut, droite, bas de la pièce) : nombre de couleurs,
    saturation moyenne (0 = gris, 1 = couleur pure) et part des points presque noirs (le plus fort canal sous 46)."""
    image = np.asarray(Image.open(ART / f"out/{name}.png").convert("RGBA")).astype(float)
    if box:
        image = image[box[1]: box[3], box[0]: box[2]]
    rgb = image[image[..., 3] > 0][:, :3]
    top, bottom = rgb.max(axis=1), rgb.min(axis=1)
    saturation = np.where(top > 0, (top - bottom) / np.maximum(top, 1e-6), 0).mean()
    return len(np.unique(rgb, axis=0)), saturation, (top < 46).mean()


def test_village_objects_are_outlined_vivid_and_detailed():
    """Cerne et couleurs (D14, 17/12, Rodolphe : « Cerne + couleurs ») : chaque objet est cerné de presque noir,
    les couleurs sont plus franches, et les cagettes et volets de l'épicerie sont détaillés. Mesuré le 17/12 au
    même nombre de points par case, face à l'image de référence de Rodolphe : nos cagettes 14 couleurs et aucun point presque
    noir, sa caisse 81 et 14 % ; notre volet 14 couleurs et 1 %, le sien 38 et 12 % ; saturation de l'épicerie
    0,33 et de la maison rouge 0,60, son image 0,76. Les seuils sont à mi-chemin."""
    crates = colour_facts("house_epicerie", (11, 200, 94, 222))           # les cagettes devant la devanture
    assert crates[0] >= 40 and crates[2] >= 0.07, crates
    shutter = colour_facts("house_epicerie", (138, 166, 149, 194))         # le volet droit de la fenêtre de droite
    assert shutter[0] >= 24 and shutter[2] >= 0.06, shutter
    assert colour_facts("house_epicerie")[1] >= 0.40, colour_facts("house_epicerie")
    assert colour_facts("house_maison_rouge")[1] >= 0.68, colour_facts("house_maison_rouge")


def test_house_lantern_comes_from_its_piece():
    """La lanterne de l'épicerie est dans l'index, à la place où le générateur la peint ; la carte ne recopie
    aucune lampe de maison peinte (une porte déplacée emporterait sinon la lanterne peinte, pas sa lumière)."""
    entry = next(entry for entry in read_index() if entry["nom"] == "house_epicerie")
    lamp_x, lamp_y = entry["lampe"]
    assert 0 < lamp_x < entry["l"] and -entry["ay"] < lamp_y < 0, entry
    village = (ART.parent / "src/biomes/opal_coast.js").read_text(encoding="utf-8")
    copied = re.findall(r'batiment\("(house_[a-z_]+)", \{[^}]*lampes:', village)
    assert not copied, copied


def test_fountain_spout_comes_from_its_piece():
    """D21 : la géométrie d'une fontaine (sa lèvre, ses coupes, la bouche de son jet) est écrite dans sa pièce et passe
    par l'index des pièces ; le jeu de tuiles ne la recopie pas (une vasque retouchée laisserait sinon ses gouttes
    tomber dans le vide)."""
    from pieces import marsh_fountain
    vasque = next(piece for piece in marsh_fountain.PIECES if piece.name == "marsh_fountain_vasque")
    assert vasque.spout, "la vasque ne déclare pas son jet"
    entry = next(entry for entry in read_index() if entry.get("nom") == "marsh_fountain_vasque")
    assert entry.get("jaillit") == {key: round(value, 4) for key, value in vasque.spout.items()}, entry
    copied = re.findall(r"jaillit: \{", (ART.parent / "levels/marsh/tileset.js").read_text(encoding="utf-8"))
    assert not copied, "le jeu de tuiles recopie la géométrie de la fontaine"


def test_street_lamp_carries_its_lantern():
    """Le réverbère porte sa lanterne dans l'index (une seule source : sa pièce) ; elle est dans son image,
    au-dessus de son pied."""
    entry = next(entry for entry in read_index() if entry["nom"] == "street_lamp")
    lamp_x, lamp_y = entry["lampe"]
    assert 0 <= lamp_x <= entry["l"] and -entry["ay"] <= lamp_y < 0, entry



def village_layout():
    """Les bâtiments et les habitants du village, lus par kit/village_map.py dans la carte (la seule source)."""
    from kit.village_map import buildings, people
    return [(building.name, building.x, building.y, building.width, building.height) for building in buildings()], people()


def test_village_nothing_hidden_behind_roofs():
    """Une image de bâtiment monte au-dessus de son emprise (le toit) et se dessine par-dessus ce qui est au nord :
    aucune porte, aucun seuil, aucun habitant ne doit se trouver sous le toit d'un autre bâtiment."""
    buildings, people = village_layout()
    image_height = {entry["nom"]: entry["h"] for entry in read_index()}
    looked_at = [(who, x, y) for who, x, y in people]
    for name, x, y, width, height in buildings:                       # la porte dessinée au milieu, et son seuil
        looked_at += [(f"porte de {name}", x + width // 2, y + height - 1), (f"seuil de {name}", x + width // 2, y + height)]
    hidden = []
    for what, cell_x, cell_y in looked_at:
        for name, x, y, width, height in buildings:
            rise = image_height[name] - height
            if x <= cell_x < x + width and y - rise <= cell_y < y:
                hidden.append(f"{what} ({cell_x}, {cell_y}) sous {name}")
    assert len(looked_at) >= 30 and not hidden, hidden


def test_names_follow_d7():
    """D7 : un nom d'une lettre seulement pour i, j (boucles) et x, y, z (coordonnées), dans tout le code de art/."""
    import ast
    allowed = {"i", "j", "x", "y", "z", "_"}
    found = []
    for path in sorted(ART.rglob("*.py")):
        if "out" in path.parts:
            continue
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            names = []
            if isinstance(node, ast.arg):
                names = [node.arg]
            elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
                names = [node.id]
            elif isinstance(node, ast.Attribute) and isinstance(node.ctx, ast.Store):
                names = [node.attr]
            elif isinstance(node, ast.ExceptHandler) and node.name:
                names = [node.name]
            found += [f"{path.relative_to(ART)}:{node.lineno} {name}" for name in names if len(name) == 1 and name not in allowed]
    assert not found, found


# Les fichiers du moteur qui suivent D7 : le moteur d'avant D7 en a encore des centaines (pose.js, monde.js…) ; un
# fichier neuf entre dans cette liste et n'en sort plus (un cliquet : la dette ne grossit pas).
# Les contrôles neufs du lot 4 du marais y entrent (relecture du lot 4 : `b` dans check_works.js) ; les lumières et
# les barques du lot 10 (D37) aussi.
D7_CLEAN_JS = ("src/app/ambiance.js", "src/app/faune.js", "outils/check_works.js", "outils/check_leaf_underside.js",
               "src/app/lights.js", "src/app/boats.js", "src/app/companion.js", "src/core/level.js", "src/biomes/level.js", "src/core/items.js",
               "src/core/harvest.js", "src/core/fishing.js", "src/core/satchel.js", "src/core/quests.js", "src/app/quest_beast.js", "src/app/quest_talk.js", "src/app/quest_icons.js", "src/app/quest_list.js", "src/app/quest_tracker.js", "src/app/prologue.js", "src/app/speech.js", "src/core/story.js", "src/app/loot.js",
               "src/app/action_fx.js", "src/app/angling.js", "src/app/actions.js", "src/app/satchel_view.js", "src/app/bag_screen.js", "src/app/fight_screen.js",
               "src/wild/settings.js", "src/wild/creatures.js", "src/wild/bait.js", "src/wild/meeting.js", "src/wild/approach.js",
               "src/app/workshop.js", "src/app/picture.js", "src/app/demo.js",
               "src/app/restart.js", "outils/check_restart.js", "outils/check_story.js", "src/page/loading.js", "outils/check_loading.js", "outils/check_map_return.js", "outils/check_levels.js", "outils/check_lessons.js", "src/page/intro.js", "outils/check_intro.js", "src/page/fullscreen.js", "outils/check_phone.js", "src/app/care.js", "outils/check_care.js", "src/app/challenge.js", "src/page/fight_acted.js", "outils/check_challenge.js", "outils/check_evolution.js", "outils/check_skills.js", "outils/check_refuge_team.js", "outils/check_defeat.js", "outils/check_relay.js", "src/app/welcome.js", "src/app/header.js", "src/app/pastime.js", "outils/check_pastime.js", "outils/check_prize.js", "outils/check_prize_fight.js", "outils/check_trainer_card.js", "outils/check_honor.js", "outils/check_lantern.js", "src/app/quest_hunt.js", "src/app/bed.js", "outils/check_bed.js", "src/app/trainer_card.js", "outils/check_welcome.js", "src/app/lesson.js",
               "site/worker.js")


def single_letter_js_names(text):
    """Les noms d'une lettre que le code JavaScript déclare (variables, paramètres), hors i, j, x, y, z et _ ; les
    clés des données (`{ a: 0.95 }`, `vue.l`) ne sont pas des déclarations."""
    code = re.sub(r"//[^\n]*|`(?:\\.|[^`\\])*`|\"(?:\\.|[^\"\\])*\"|'(?:\\.|[^'\\])*'", " ", text)
    names = re.findall(r"\b(?:const|let|var)\s+([A-Za-z])\b", code)
    names += re.findall(r",\s*([A-Za-z])\s*=(?!=)", code)
    for parameters in re.findall(r"function\s*\w*\s*\(([^)]*)\)", code) + re.findall(r"\(([^()]*)\)\s*=>", code):
        names += [name.strip() for name in parameters.split(",") if len(name.strip()) == 1 and name.strip().isalpha()]
    names += re.findall(r"\b([A-Za-z])\s*=>", code)
    return sorted(set(name for name in names if name not in "ijxyz_"))


def test_new_engine_code_follows_d7():
    """D7 dans le moteur : les fichiers de D7_CLEAN_JS ne déclarent aucun nom d'une lettre hors i, j, x, y, z."""
    found = {path: single_letter_js_names((ART.parent / path).read_text(encoding="utf-8")) for path in D7_CLEAN_JS}
    assert not any(found.values()), found
    assert single_letter_js_names("const r = 2, ok = (a) => a; function f(b, x) {}") == ["a", "b", "r"]
    assert single_letter_js_names("rows.filter(([, x, y]) => x > y)") == []        # une déstructuration n'est pas un nom


def test_village_duels_suit_the_zone():
    """Les équipes de duel (D64, D65) : les bestioles de ses fiches, dans son ordre, quatre niveaux plus bas dans le marais (D94)."""
    import zipfile
    importlib.import_module("fight_screen")                  # le premier des deux, comme dans l'assembleur : ils se citent l'un l'autre
    quest_book = importlib.import_module("quest_book")
    cards = {card["id"]: card for card in json.loads(zipfile.ZipFile(ART.parent / levels.level()["questBook"]).read("quetes.json"))}
    quests = json.loads(re.search(r">(.*)</script>", quest_book.block()).group(1))["quests"]
    teams = {name: step["team"] for name, one in quests.items() for step in one.get("steps", []) if step["kind"] == "duel"}
    assert {name: [one["level"] for one in team] for name, team in teams.items()} == {"QS12": [1, 2, 4], "QS13": [2, 3, 5], "QS14": [4, 5, 6, 8]}, teams
    for name, team in teams.items():
        assert [(one["name"], one["level"] + 4) for one in team] == [(foe["nom"], foe["niveau"]) for foe in cards[name]["equipe"]], name


if __name__ == "__main__":
    failed = 0
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            try:
                fn()
                print("ok   ", name)
            except Exception as error:                    # un test raté ne cache pas les suivants
                failed += 1
                print("ÉCHEC", name, type(error).__name__, error)
    print(f"{failed} échec(s)")
    sys.exit(1 if failed else 0)
