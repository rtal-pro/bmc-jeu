"""Les petites fleurs semées dans l'herbe du marais, qui se traversent (lot 4, tâche 18 ; 16 × 16 points) : le populage (des
coupes jaune d'or sur des feuilles rondes luisantes), la cardamine des prés (de petites croix rose pâle sur des tiges fines).
Dans le trait des bestioles de combat depuis D57. Les hautes fleurs de la berge : pieces/marsh_vivid.py (D53).
"""
from kit.charter import VIVID
from kit.vivid import blob, bloom, close, stem
from pieces import Piece

LIME, DEEP, GOLD, ORANGE, ROSE = (VIVID[name] for name in ("lime", "deep_green", "gold", "orange", "rose"))
FOOT = 14


def marigold(canvas):
    for x, y in ((4, 12), (12, 12), (8, 12.6)):
        blob(canvas, FOOT, x, y, 3, 1.9, DEEP, 0.6)
    for x, y in ((4.4, 7.6), (11.8, 8), (8, 4.6)):
        bloom(canvas, FOOT, x, y, 3.3, 5, GOLD, ORANGE)
    close(canvas, FOOT, 8, 6, 1.4)


def cuckooflower(canvas):
    for x, y in ((3.8, 7), (12.2, 7.6), (8, 4)):
        stem(canvas, FOOT, [(8, 14), (x, y + 1)], LIME, 1.2)
        bloom(canvas, FOOT, x, y, 3, 4, ROSE, GOLD, turn=0.8)
    blob(canvas, FOOT, 6, 13, 2.4, 1.2, LIME, 0.6)
    blob(canvas, FOOT, 10.4, 13, 2.4, 1.2, LIME, 0.5)
    close(canvas, FOOT, 8, 4, 1.2)


PIECES = [
    Piece("marsh_marigold", 0.5, 0.5, 0.25, 0.44, False, marigold),
    Piece("marsh_cuckooflower", 0.5, 0.5, 0.25, 0.44, False, cuckooflower),
]
