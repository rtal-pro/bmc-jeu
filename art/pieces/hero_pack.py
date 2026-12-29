"""Quinquin tel que Rodolphe l'a dessiné (D41) : la marche, la course et les gestes sont ses images, point pour point, lues
dans son archive, seule source. Rien n'est repeint ni réduit : ses planches sont à l'échelle du jeu (32 points par case).
Le tonneau à casser vient de la même archive ; les images des objets, de BMC_Objets_Carte_V01.zip.
"""
import io
import json
import pathlib
import zipfile

import numpy as np
from PIL import Image

from kit.capture_icons import IN_WORLD, picture as redrawn
from kit.charter import CELL
from piece_index import FIGURE_VIEWS
from pieces import Piece

ROOT = pathlib.Path(__file__).resolve().parents[2]
PACK, OBJECTS = ROOT / "zone 1/BMC_Quinquin_Peche_V03.zip", ROOT / "BMC_Objets_Carte_V01.zip"
ROWS = {"s": 0, "e": 1, "n": 2, "o": 3}                # bas, droite, haut, gauche : les lignes de ses planches


def read(archive, name):
    with zipfile.ZipFile(archive) as opened:
        return opened.read(name)


def picture(archive, name):
    return np.asarray(Image.open(io.BytesIO(read(archive, name))).convert("RGBA"))


def cut(sheet, column, row, width, height):
    def draw(canvas):
        canvas.rgba[:] = sheet[row * height:(row + 1) * height, column * width:(column + 1) * width]
    return draw


# La marche (planche de 9 × 4 images de 32 × 48) : le repos, quatre images de marche, quatre de course.
WALK_SHEET = picture(PACK, "sources/pack/Quinquin_32x48.png")
WALK = {"idle": [0], "walk": [1, 2, 3, 4], "run": [5, 6, 7, 8]}
WALK_COUNTS = {animation: len(columns) for animation, columns in WALK.items()}
PIECES = [Piece(f"heros_{view}_{animation}{index}", 1, 1.5, 0.5, 1.5, False, cut(WALK_SHEET, column, ROWS[view], 32, 48),
                figure=("heros", WALK_COUNTS, None))
          for view in FIGURE_VIEWS for animation, columns in WALK.items() for index, column in enumerate(columns)]

# Les gestes (images de 96 × 96) : chaque geste du jeu, par les noms de ses colonnes. Il n'a pas dessiné de serpe : couper se
# fait à la main. kick, bait, feed, pet, look et bag sont ses clips tels quels.
ACTION_SHEET = picture(PACK, "sources/v2/Quinquin_Actions_V02.png")
SHEET = json.loads(read(PACK, "sources/v2/animations.json"))
CLIPS = SHEET["clips"]
ACTIONS = {
    "cast": CLIPS["lancer"], "wait": CLIPS["attente"], "bite": ["touche"], "aim": ["ferrer", "mouliner", "tirer"],
    "land": [*CLIPS["ferrage"], "montrer", "joie"], "net": CLIPS["epuisette"],
    "miss": ["ferrer", "surpris", "rate"], "ready": ["filet_haut"], "sneak": ["filet_haut"],
    "swing": ["filet_haut", "filet_haut", "filet_milieu", "filet_bas", "filet_bas", "filet_milieu"],
    "catch": ["filet_bas", "filet_milieu", "montrer", "joie"], "empty": ["filet_bas", "filet_milieu", "rate"],
    "hitnet": ["filet_haut", "filet_haut", "filet_milieu", "filet_bas", "filet_milieu", "filet_haut"],
    "hitrod": ["preparer", "armer", "lancer", "allonger", "attendre", "preparer"],
    "kick": ["elan", "genou", "frappe", "retour"],
    "cut": ["pencher", "accroupi", "saisir", "saisir", "remonter", "remonter"],
    "search": ["pencher", "accroupi", "fouille", "inspecter", "fouille", "remonter"],
    "pick": ["pencher", "accroupi", "saisir", "remonter"], "gather": CLIPS["ramassage"], "show": ["accroupi", "montrer", "joie", "montrer"],
    "bait": CLIPS["appat"], "toss": ["sac", "fouille", "offrir", "offrir"], "feed": CLIPS["nourrir"], "pet": CLIPS["caresse"], "look": CLIPS["examiner"], "bag": CLIPS["inventaire"],
}
COUNTS = {name: len(columns) for name, columns in ACTIONS.items()}
ANCHOR = [value / CELL for value in SHEET["ancre"]]
TIPPED = ("cast", "wait", "bite", "aim", "land", "swing", "catch")


def tool_tips():
    """Le bout de la canne ou du filet, image par image, en centièmes de case depuis le pied : ses « pointes »."""
    def tip(column, view):
        point = SHEET["pointes"].get(f"{column}_{ROWS[view]}") or SHEET["mains"].get(f"{column}_{ROWS[view]}") or SHEET["ancre"]
        return [round((value - origin) / CELL * 100) for value, origin in zip(point, SHEET["ancre"])]
    return {view: {name: [value for column in ACTIONS[name] for value in tip(column, view)] for name in TIPPED} for view in FIGURE_VIEWS}


PIECES += [Piece(f"heros_act_{view}_{name}{index}", 3, 3, *ANCHOR, False,
                 cut(ACTION_SHEET, SHEET["colonnes"].index(column), ROWS[view], 96, 96), figure=("heros_act", COUNTS, None), line_tips=tool_tips)
           for view in FIGURE_VIEWS for name, columns in ACTIONS.items() for index, column in enumerate(columns)]

# Son tonneau (images de 64 × 64, posées par leur point 32, 55) : entier, fendu, en morceaux.
PROPS = picture(PACK, "sources/v2/Accessoires_V02.png")
PIECES += [Piece(f"stash_{name}", 2, 2, 1, 55 / CELL, False, cut(PROPS, column, 0, 64, 64), group="stash")
           for column, name in ((0, "barrel"), (1, "cracked"), (2, "broken"), (10, "heart"), (11, "float"))]

# Ses 42 objets, dans sa taille « carte » ; les outils de capture sont redessinés (D71).
def small(thing):
    if thing["id"] not in IN_WORLD:
        return picture(OBJECTS, f"BMC_Objets_Carte_V01/images/carte_32/{thing['image']}")
    sheet = np.asarray(Image.open(io.BytesIO(redrawn(IN_WORLD[thing["id"]]))).resize((32, 32), Image.BOX)).copy()
    sheet[..., 3] = np.where(sheet[..., 3] > 110, 255, 0)
    return sheet


CATALOGUE = json.loads(read(OBJECTS, "BMC_Objets_Carte_V01/objets.json"))["objets"]
PIECES += [Piece(f"bmc_{thing['id']}", 1, 1, 0.5, 0.94, False,
                 cut(small(thing), 0, 0, 32, 32), group="bmc")
           for thing in CATALOGUE]
