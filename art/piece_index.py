"""Le format de src/da/pieces_index.js, côté Python (art/build.py l'écrit ; art/test_build.py et
outils/assembler.py le lisent). Une pièce y a son entrée ; un sol peint n'en a qu'une, {"terrain": nom}, dont se
déduisent ses carreaux (D15). Côté moteur, la même règle est dans src/da/pieces.js (PIECE_ENTRIES).

Un carreau de sol est nommé par son masque : les coins de case qui sont sur le sol (bit 1 en haut à gauche, 2 en
haut à droite, 4 en bas à gauche, 8 en bas à droite ; 15 : plein). Quatre sortes de sols peints :
- simple : les 15 carreaux de bord et de plein (1 à 15) et trois variantes pleines (15b, 15c, 15d) ;
- à coins ({"coins": true}) : chaque coin de case porte une matière tirée au hasard (0 ou 1), deux tirages du même
  dessin ; les 14 carreaux de bord sont en matière 0, et le carreau plein dont les coins portent les matières k
  est 15_k (16 carreaux pleins) ;
- à coins jusqu'aux bords ({"coins": true, "bords": true}) : les carreaux de bord aussi portent les matières de
  leurs coins sur le sol, m_k avec k inclus dans m (80 carreaux). Pour un sol fait de bandes étroites (la falaise
  de la Côte d'Opale : 2 cases de haut partout), dont presque tous les carreaux sont des bords.
- à parité ({"coins": true, "parite": n}, D20) : les 14 carreaux de bord d'un sol à coins et ses pleins 15_k_p, p
  la parité de la case ((x + y) & 1) : deux cases voisines n'ont jamais le même plein. Le plein sans matière
  (k = 0), le seul d'un ruban de une ou deux cases (aucun coin n'y est entouré de pleins), a n tirages par parité :
  p = parité + 2 × tirage (n = PLAIN_DRAWS ; 30 + 2n pleins).
"""
import json

PLAIN_SUFFIXES = [str(mask) for mask in range(1, 16)] + ["15b", "15c", "15d"]
CORNER_SUFFIXES = [str(mask) for mask in range(1, 15)] + [f"15_{labels}" for labels in range(16)]
EDGE_CORNER_SUFFIXES = [f"{mask}_{labels}" for mask in range(1, 16) for labels in range(16) if not labels & ~mask]
PLAIN_DRAWS = 4                       # D20 : les tirages du plein sans matière, par parité (écrit dans l'index)


def parity_suffixes(draws):
    return [str(mask) for mask in range(1, 15)] + [f"15_{labels}_{side}" for labels in range(16)
                                                   for side in range(2 * draws if labels == 0 else 2)]


def suffixes(corners=False, edges=False, parity=False):
    """`parity` : faux, ou le nombre de tirages du plein sans matière (D20)."""
    if corners and parity:
        return parity_suffixes(parity)
    return EDGE_CORNER_SUFFIXES if corners and edges else CORNER_SUFFIXES if corners else PLAIN_SUFFIXES


def terrain_tile_names(terrain, corners=False, edges=False, parity=False):
    return [f"{terrain}_{suffix}" for suffix in suffixes(corners, edges, parity)]


def full_tile_names(terrain, corners=False, edges=False, parity=False):
    """Les carreaux pleins d'un sol peint (ceux qu'on voit le plus)."""
    return [name for name in terrain_tile_names(terrain, corners, edges, parity) if name[len(terrain) + 1:].startswith("15")]


def tile_names_by_mask(terrain, corners=False, edges=False, parity=False):
    """{masque : les carreaux de ce masque} (un masque a plusieurs carreaux : variantes, matières ou parités)."""
    names = {}
    for suffix in suffixes(corners, edges, parity):
        mask = int(suffix.split("_")[0].rstrip("bcd"))
        names.setdefault(mask, []).append(f"{terrain}_{suffix}")
    return names


# Un personnage peint (D16) n'a qu'une entrée, {"figure": nom, "poses": {animation: nombre d'images}, l, h, ax, ay,
# "canne": {direction: [x, y]} s'il pêche} : ses images se nomment <nom>_<direction>_<animation><numéro>, dans
# l'ordre des directions de FIGURE_VIEWS. Côté moteur, la même règle est dans src/da/pieces.js.
FIGURE_VIEWS = ("s", "n", "o", "e")


def figure_frame_names(entry):
    return [f"{entry['figure']}_{view}_{animation}{index}" for view in FIGURE_VIEWS
            for animation, count in entry["poses"].items() for index in range(count)]


def ground_kinds(entry):
    """Les drapeaux d'une entrée de sol peint, dans l'ordre des paramètres ci-dessus : (coins, bords, parité)."""
    return entry.get("coins", False), entry.get("bords", False), entry.get("parite", False)


def expanded(entries):
    """Les entrées de l'index, chaque sol peint remplacé par ses carreaux d'une case, jointifs, et chaque personnage
    par ses images."""
    pieces = []
    for entry in entries:
        if "terrain" in entry:
            pieces += [{"nom": name, "l": 1, "h": 1, "ax": 0, "ay": 0, "jointif": True}
                       for name in terrain_tile_names(entry["terrain"], *ground_kinds(entry))]
        elif "figure" in entry:
            pieces += [{"nom": name, "l": entry["l"], "h": entry["h"], "ax": entry["ax"], "ay": entry["ay"], "jointif": False}
                       for name in figure_frame_names(entry)]
        elif "groupe" in entry:                        # des images de même taille, <groupe>_<nom> (D39)
            pieces += [{"nom": f"{entry['groupe']}_{name}", "l": entry["l"], "h": entry["h"], "ax": entry["ax"], "ay": entry["ay"], "jointif": False}
                       for name in entry["noms"]]
        else:
            pieces.append(entry)
    return pieces


def raw(path):
    text = path.read_text(encoding="utf-8")
    return json.loads(text[text.index("=") + 1:].strip().rstrip(";"))


def grounds(path):
    """{sol peint : (coins, bords, parité)}, d'après l'index."""
    return {entry["terrain"]: ground_kinds(entry) for entry in raw(path) if "terrain" in entry}


def moods(path):
    """{humeur : son sol de base} (D20), d'après l'index."""
    return {entry["terrain"]: entry["humeurDe"] for entry in raw(path) if "humeurDe" in entry}


def read(path):
    return expanded(raw(path))
