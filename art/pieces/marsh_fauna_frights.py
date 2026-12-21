"""Les bêtes que le héros dérange (lot 10, D37) : le colvert et sa cane qui s'envolent (deux images d'ailes, hautes et
basses) et la grenouille verte du bord de l'eau et des nénuphars (assise, la gorge gonflée, en plein saut). Peintes
point par point comme la faune du lot 8 (pieces/marsh_fauna.py), dont elles prennent les encres ; elles regardent
l'est, le moteur les retourne pour l'ouest (src/app/faune.js).
"""
import numpy as np
from kit.canvas import outline
from kit.charter import RAMPS
from pieces import Piece
from pieces.marsh_fauna import DRAKE, FLANK, HEN, UP, Ink, rise, stamp

DRAKE_FLYING = (
    ("........BB..........",                       # ailes hautes
     ".......BBb..........",
     "......BBbb..........",
     ".....LBBb.......GG..",
     "....LLBB.......gGeG.",
     "..kLLLLLLLLLWWgGGGYy",
     ".kwFFSSFFFFFCCC.....",
     "..wFFFFFFFFCCc......",
     "....ffffffff........",
     "....................",
     "...................."),
    ("....................",                       # ailes basses
     "....................",
     "....................",
     "................GG..",
     "...............gGeG.",
     "..kLLLLLLLLLWWgGGGYy",
     ".kwFFSSBBBFFCCC.....",
     "..wFFFBBBbFCCc......",
     "....ffBBbbff........",
     ".....BBbb...........",
     "......Bb............"),
)
HEN_FLYING = (
    ("........MM..........",
     ".......MMm..........",
     "......MMmp..........",
     ".....pMMm.......cc..",
     "....pMMM.......HseH.",
     "..tMMMMMMpMMMMHHHHOn",
     ".ttMMSSMMpMMMm......",
     "..tmMMpMmMMMm.......",
     "....mMMmMMmM........",
     "....................",
     "...................."),
    ("....................",
     "....................",
     "....................",
     "................cc..",
     "...............HseH.",
     "..tMMMMMMpMMMMHHHHOn",
     ".ttMMSSMMMMMMm......",
     "..tmMMpMMmMMm.......",
     "....mMMmMMmM........",
     ".....MMmp...........",
     "......Mm............"),
)
FROG = (
    ("............",                               # assise
     ".......ee...",
     "....gggEeg..",
     "..gGGGGGGGg.",
     ".gGdGGGdGGGl",
     "gGGGGddGGGy.",
     "gddgGGGGyy..",
     ".gggg.gg.y.."),
    ("............",                               # la gorge gonflée
     ".......ee...",
     "....gggEeg..",
     "..gGGGGGGGg.",
     ".gGdGGGdGGGl",
     "gGGGGddGGYY.",
     "gddgGGGGYYY.",
     ".gggg.gg.Y.."),
    ("..........ee",                               # en plein saut, les pattes tendues derrière
     ".......gGGEg",
     ".....gGGGGGl",
     "...gGGdGGyy.",
     ".gGGGGGyy...",
     "gg..gg......",
     "g....g......",
     "............"),
)
FROG_INKS = {
    "G": Ink(RAMPS["shutter_green"][4], 255, UP),        # le dos vert vif
    "g": Ink(RAMPS["shutter_green"][2], 255, FLANK),     # le flanc et les pattes, plus sombres
    "d": Ink(RAMPS["shutter_green"][1], 255, UP),        # les taches du dos
    "e": Ink(RAMPS["buttercup"][3], 255, UP),            # l'œil doré, saillant
    "E": Ink(RAMPS["eye"][0], 255, FLANK),               # sa pupille
    "l": Ink(RAMPS["shutter_green"][1], 255, FLANK),     # la commissure
    "y": Ink(RAMPS["buttercup"][2], 255, FLANK),         # la gorge jaunâtre
    "Y": Ink(RAMPS["whitewash"][5], 235, FLANK),         # le sac vocal gonflé, pâle
}
FLY_LEFT, FLY_TOP = 6, 9
FROG_LEFT, FROG_TOP = 10, 14
FROG_FOOT = FROG_TOP + 8                           # sous les pattes : la case de la pièce est d'une case de côté


def flying(kind, rows):
    def draw(canvas):
        bird = stamp(canvas, FLY_LEFT, FLY_TOP, rows, kind["inks"])
        rise(canvas, bird, FLY_TOP + len(rows))
        outline(canvas, bird)
    return draw


def frog(rows):
    def draw(canvas):
        body = stamp(canvas, FROG_LEFT, FROG_TOP, rows, FROG_INKS)
        rise(canvas, body, FROG_FOOT)
        outline(canvas, body)
    return draw


PIECES = [
    *[Piece(f"marsh_duck_flying_{name}_{index}", 1, 1, 0.5, 0.75, False, flying(kind, rows))
      for name, kind, frames in (("drake", DRAKE, DRAKE_FLYING), ("hen", HEN, HEN_FLYING)) for index, rows in enumerate(frames)],
    *[Piece(f"marsh_frog_{index}", 1, 1, 0.5, FROG_FOOT / 32, False, frog(rows)) for index, rows in enumerate(FROG)],
]
