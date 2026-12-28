"""Les petites fleurs semées dans l'herbe du marais, qui se traversent (lot 4, tâche 18 ; 16 × 16 points, comme les fleurs de
la côte, opal_plants.grass_flowers) : le populage (des coupes jaune d'or sur des feuilles rondes luisantes), la cardamine
des prés (de petites croix rose pâle). Les hautes fleurs de la berge : pieces/marsh_vivid.py (D53).
"""
from pieces import Piece
from pieces.opal_plants import grass_flowers

PIECES = [
    Piece("marsh_marigold", 0.5, 0.5, 0.25, 0.44, False, grass_flowers(611, "buttercup", "trefoil", 6, 3, 2.6, 6)),
    Piece("marsh_cuckooflower", 0.5, 0.5, 0.25, 0.44, False, grass_flowers(621, "clover_flower", "thrift", 4, 4, 1.8, 4)),
]
