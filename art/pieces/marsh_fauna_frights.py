"""Les bêtes que le héros dérange (lot 10, D37) : le colvert et sa cane qui s'envolent (deux images d'ailes, hautes et
basses) et la grenouille verte du bord de l'eau et des nénuphars (assise, la gorge gonflée, en plein saut). Redessinées dans
le style des bestioles de combat (D57) ; elles regardent l'est, le moteur les retourne pour l'ouest (src/app/faune.js).
"""
from kit.canvas import outline
from kit.charter import VIVID
from kit.strokes import ellipse
from kit.vivid import blob, ribbon
from pieces import Piece
from pieces.marsh_objects_vivid_gear import DRAKE, HEN

LIME, DEEP, GOLD, WHITE, INK, BLUE = (VIVID[name] for name in ("lime", "deep_green", "gold", "white", "ink", "blue"))
FLY_FOOT = 24
FROG_FOOT = 22                                     # sous les pattes : la case de la pièce est d'une case de côté


def flying(coat, lowered):
    """Un canard en vol : le cou tendu, la queue courte, deux grandes ailes hautes ou basses."""
    def draw(canvas):
        y = 15
        tip = y + 9 if lowered else y - 12
        ribbon(canvas, FLY_FOOT, (17, y - 1), (13, (y + tip) / 2 - 1), (9 if lowered else 13, tip + 1), 6, *coat["tail"])      # l'aile du fond
        ribbon(canvas, FLY_FOOT, (8, y), (5, y), (2.4, y - 2), 4.4, *coat["tail"])
        blob(canvas, FLY_FOOT, 13, y, 7.6, 4, *coat["body"])
        blob(canvas, FLY_FOOT, 18.4, y, 3.6, 3.4, *coat["chest"])
        ribbon(canvas, FLY_FOOT, (20, y - 1), (22, y - 1.6), (25, y - 2.4), 3.4, *coat["collar"], "stem")
        ribbon(canvas, FLY_FOOT, (26, y - 2.6), (28.4, y - 2.4), (31, y - 1.6), 3, *coat["beak"])
        blob(canvas, FLY_FOOT, 25, y - 3, 3.4, 3.1, *coat["head"])
        canvas.paint(ellipse(canvas, 26, y - 3.4, 0.8, 0.9)[0], INK[0])
        ribbon(canvas, FLY_FOOT, (15.4, y - 1), (12, (y + tip) / 2), (7 if lowered else 9, tip), 7.6, *coat["wing"])           # l'aile de devant
        canvas.paint(ellipse(canvas, 13, y + (3 if lowered else -4), 1.5, 1)[0], BLUE[2])
        outline(canvas, canvas.rgba[..., 3] > 0)
    return draw


def frog(pose):
    """La grenouille : 0 assise, 1 la gorge gonflée, 2 en plein saut."""
    def draw(canvas):
        foot = FROG_FOOT
        if pose == 2:
            ribbon(canvas, foot, (13, 15), (7, 14), (3, 20), 4, DEEP, 0.55)
            ribbon(canvas, foot, (12, 16), (8, 19), (6, 23), 3.6, DEEP, 0.6)
            blob(canvas, foot, 16, 14, 7, 4.2, LIME, 0.56, -0.35)
            ribbon(canvas, foot, (20, 14), (24, 16), (27, 14), 3, LIME, 0.6)
            blob(canvas, foot, 22, 10.6, 4, 3.4, LIME, 0.62)
            eye_x, eye_y = 22.6, 7.6
        else:
            blob(canvas, foot, 11.4, 17.6, 5.6, 4.4, DEEP, 0.6)
            blob(canvas, foot, 15.4, 15.6, 6.8, 5.6, LIME, 0.54)
            if pose == 1:
                blob(canvas, foot, 22.4, 18.6, 4, 3.6, WHITE, 0.72)
            else:
                blob(canvas, foot, 18.6, 18.6, 4, 2.6, GOLD, 0.72, contrast=0.2)
            blob(canvas, foot, 20, 13.4, 5, 4, LIME, 0.62)
            ribbon(canvas, foot, (8, 20.6), (12, 22), (16, 21), 3, DEEP, 0.5)
            ribbon(canvas, foot, (18, 18), (19, 20), (22, 21.6), 2.8, LIME, 0.6)
            eye_x, eye_y = 20.6, 9.4
        blob(canvas, foot, eye_x, eye_y, 2.6, 2.6, GOLD, 0.7)
        canvas.paint(ellipse(canvas, eye_x + 0.6, eye_y, 1, 1.3)[0], INK[0])
        outline(canvas, canvas.rgba[..., 3] > 0)
    return draw


PIECES = [
    *[Piece(f"marsh_duck_flying_{name}_{index}", 1, 1, 0.5, 0.75, False, flying(coat, bool(index))) for name, coat in (("drake", DRAKE), ("hen", HEN)) for index in (0, 1)],
    *[Piece(f"marsh_frog_{pose}", 1, 1, 0.5, FROG_FOOT / 32, False, frog(pose)) for pose in range(3)],
]
