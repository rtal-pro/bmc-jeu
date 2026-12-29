"""Les pièces du village (D12). Chaque module de ce dossier expose PIECES : list[Piece] ; art/build.py les
dessine toutes. Une pièce garde son nom à vie : la repeindre, c'est remplacer son dessin, pas la carte."""
from typing import Callable, NamedTuple, Optional, Tuple


class Piece(NamedTuple):
    name: str              # nom de l'emplacement sur la planche du moteur
    cells_w: float         # largeur de l'image, en cases
    cells_h: float         # hauteur de l'image, en cases
    anchor_x: float        # le pied de la pièce dans l'image, en cases depuis le coin haut gauche
    anchor_y: float
    tiling: bool           # carreau de sol qui se raccorde à lui-même (le moteur recopie ses bords)
    draw: Callable         # draw(canvas) peint la toile
    lamp: Optional[Tuple[float, float]] = None   # sa lanterne (un réverbère), en cases depuis son bord ouest et son pied
    spout: Optional[dict] = None           # le jet d'une fontaine (D21) : sa géométrie en cases, lue par src/app/ambiance.js
    smoke: Optional[tuple] = None          # les bouches de ses cheminées (D31) : ((x, y), ...) en cases depuis son bord ouest
                                           # et son pied (négatif : au-dessus), d'où src/app/ambiance.js fait monter la fumée
    turns: Optional[dict] = None           # ce qui tourne sur elle (D32) : {"images": n, "x", "y" : l'axe en cases depuis son
                                           # pied (négatif : au-dessus), "cadence" : images du jeu par image} ; ses images sont
                                           # les pièces <nom>_turn0 … <nom>_turn<n-1>, ancrées sur l'axe
    terrain: Optional[str] = None          # un carreau d'un sol peint (kit/terrain.py) : le nom du sol (D15)
    terrain_corners: bool = False          # ce sol a ses 16 carreaux pleins à coins (art/piece_index.py)
    terrain_edges: bool = False            # et ses carreaux de bord aussi (art/piece_index.py)
    terrain_parity: bool = False           # et ses 32 pleins à parité (D20, art/piece_index.py)
    terrain_mood_of: Optional[str] = None  # une humeur (D20) : le sol de base sur lequel elle est posée par plaques
    # Une image d'un personnage peint (D16) : (son nom, {animation : nombre d'images}, bout de la canne par
    # direction ou None). L'index n'a qu'une entrée par personnage, dont ses images se déduisent.
    figure: Optional[Tuple[str, dict, Optional[dict]]] = None
    idle_ms: Optional[tuple] = None        # ce personnage respire à ces durées, une par image de repos, en ms (D38)
    moves: Optional[tuple] = None          # ce qui bouge sur elle (D33) : ({"name": "flag", "images": n, "x", "y", "cadence"}, …),
                                           # comme `turns` ; ses images sont les pièces <nom>_<name>0 … <nom>_<name><n-1>,
                                           # ancrées sur leur point (x, y en cases depuis son pied, négatif : au-dessus)
    line_tips: Optional[Callable] = None   # ce personnage pêche : line_tips() rend le bout de sa canne, par direction,
                                           # animation et image, en cases depuis son pied (D39)
    glows: Optional[tuple] = None          # ses petites lumières (D58) : ((x, y), ...) comme `lamp`, où viennent les lucioles
    group: Optional[str] = None            # une petite image parmi d'autres de même taille (D39) : <groupe>_<nom>, une
                                           # seule entrée d'index pour tout le groupe
