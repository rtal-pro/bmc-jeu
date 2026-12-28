"""Les icônes de l'interface de combat, dessinées point par point. Un glyphe d'affinité est clair sur sa pastille ;
les autres ont leurs couleurs. « . » est vide."""
import numpy as np
from PIL import Image

INK = {"#": "fff6df", "k": "1b2036", "r": "d8432f", "R": "8f1f2c", "p": "ff9a82", "o": "ffa52b", "O": "c9641a", "y": "ffe07a",
       "g": "4fa34a", "G": "24603a", "b": "4a86cc", "B": "1f3a73", "w": "fffbf0", "s": "cfc7b8", "n": "8a5630", "N": "4a2c22", "m": "c69c5c"}

TYPES = {
    "Verdure": """
.........##
......#####
....######.
...###.###.
..###.####.
..##.####..
..#.####...
..#####....
.##........
##.........
#..........""",
    "Braise": """
.....#.....
.....##....
....###....
.#..####...
.##.####.#.
.#########.
####.######
###...#####
###....###.
.###...##..
..######...""",
    "Flotte": """
.....#.....
.....#.....
....###....
....###....
...#####...
..#######..
.###.#####.
.##.######.
.##.######.
..#######..
...#####...""",
    "Gadoue": """
...........
.......##..
..##...##..
..##.......
......###..
....#####..
...#######.
..#########
.####.#####
###########
.#########.""",
    "Bourrasque": """
......###..
.....#...#.
.........#.
#########..
...........
###########
...........
#######....
.......#...
...#...#...
....###....""",
    "Brut": """
.....#.....
.#...#...#.
..#.###.#..
...#####...
..#######..
###########
..#######..
...#####...
..#.###.#..
.#...#...#.
.....#.....""",
}

ICONS = {
    "forme": """
.kkk...kkk.
kpprk.krrrk
kpwrrkrrrrk
kprrrrrrrrk
krrrrrrrrRk
.krrrrrrRk.
..krrrrRk..
...krrRk...
....kRk....
.....k.....""",
    "jus": """
....kkkk...
....knnk...
....kwwk...
...kwyyok..
..kwyyyook.
.kwyyooooOk
.kyyooooOOk
.kyooooOOOk
.kooooOOOOk
..kOOOOOOk.
...kkkkkk..""",
    "sacoche": """
.....kkkkkk.....
....kNkkkkNk....
...kNk....kNk...
..kkkkkkkkkkkk..
.knnmmmmmmmnnnk.
.knmmmmmmmmmnnk.
.knnnnnnnnnnnnk.
.kNNNNNyyNNNNNk.
.knnnnnyynnnnnk.
.knnnnnkknnnnnk.
.knmnnnnnnnnnnk.
.knnnnnnnnnnnnk.
.kNnnnnnnnnnnNk.
..kNNNNNNNNNNk..
...kkkkkkkkkk...""",
    "bestioles": """
....kkk..kkk....
...kwwwkkwwwk...
...kwwwkkwwwk...
.kkkwwwkkwwwkkk.
kwwwkkk..kkkwwwk
kwwwk.kkkk.kwwwk
kwwwkkwwwwkkwwwk
.kkkkwwwwwwkkkk.
...kwwwwwwwwk...
..kwwwwwwwwwwk..
..kwwwwwwwwwwk..
..kwwwwwwwwwwk..
...kwwwkkwwwk...
....kkk..kkk....""",
    "repos": """
......kkkk......
....kkyyyyk.....
...kyyyykk......
..kyyyyk....kkkk
..kyyyk.....kwwk
.kyyyyk......kwk
.kyyyyk.....kwk.
.kyyyyk.....kwwk
.kyyyyyk....kkkk
..kyyyyyk......k
..kyyyyyykkkkkyk
...kyyyyyyyyyyk.
....kkyyyyyykk..
......kkkkkk....""",
    "abandon": """
.kk.............
kmmk.kkkk.......
kmmkkwwwwkk.kkk.
.kmkwwwwwwwkwwk.
.kmkwwwwwwwwwwk.
.kmkwwwwwwwwwsk.
.kmkwwwwwwwwwsk.
.kmkwwwwwwwwssk.
.kmkssswwwwssk..
.kmkkkksssskk...
.kmk..kkkkk.....
.kmk............
.kmk............
.kNk............
..k.............""",
    "tarte": """
................
.......kkkkk....
....kkkyyyyyk...
..kkyyyyoyyyyk..
.kyyoyyyyyyoyyk.
kyyyyyyoyyyyyyyk
kooyyyyyyyyoyyok
kmmoooyyyyoooomk
knmmmmooooommmnk
.knnmmmmmmmmnnk.
..kknnnnnnnnkk..
....kkkkkkkk....""",
    "gaufre": """
..kkkkkkkkkkkk..
.kyyoyyoyyoyyok.
kyOOyOOyOOyOOyok
kyOOyOOyOOyOOyok
koyyoyyoyyoyyook
kyOOyOOyOOyOOyok
kyOOyOOyOOyOOyok
koyyoyyoyyoyyook
kyOOyOOyOOyOOyok
.kooooooooooook.
..kwwwwwwwwwwk..
...kkkkkkkkkk...""",
    "chicoree": """
.....s...s......
....s...s.......
.....s...s......
.kkkkkkkkkkkk...
.kNNNNNNNNNNkkk.
.kwbwwbwwbwwkwwk
.kwwwwwwwwwwkkwk
.kbbbbbbbbbbk.wk
.kwwwwwwwwwskkwk
.kwwwwwwwwsskwk.
..kwwwwwwsskkk..
...kkkkkkkk.....""",
    "betise": """
................
kk..........kk..
kwkk.kkkk.kkwk..
kwwwkwgwwkwwwk..
.kwkwggwwgkwk...
.kkwwgwwggwkk...
.kkwgwwggwwkk...
.kwkgwggwwkwk...
kwwwkwgwwkwwwk..
kwkk.kkkk.kkwk..
kk..........kk..""",
}


def paint(text):
    rows = text.strip("\n").split("\n")
    width = max(map(len, rows))
    image = np.zeros((len(rows), width, 4), np.uint8)
    for y, row in enumerate(rows):
        for x, letter in enumerate(row):
            if letter != ".":
                colour = INK[letter]
                image[y, x] = (*(int(colour[i:i + 2], 16) for i in (0, 2, 4)), 255)
    return Image.fromarray(image)


def claws():
    """Trois coups de griffe : l'icône des attaques."""
    height, width = 18, 22
    inside = np.zeros((height, width), bool)
    yy, xx = np.mgrid[0:height, 0:width]
    for middle in (5, 10.5, 16):
        for t in np.linspace(0, 1, 60):
            x, y = middle + 3.4 - 6.8 * t + 1.4 * np.sin(np.pi * t), 1.5 + 15 * t
            inside |= np.hypot(xx - x, (yy - y) * 0.8) <= 1.55 * np.sin(np.pi * min(1, t * 0.9 + 0.08)) ** 0.6
    around = inside.copy()
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        around |= np.roll(inside, (dy, dx), (0, 1))
    image = np.zeros((height, width, 4), np.uint8)
    image[around] = (27, 32, 54, 255)
    image[inside] = (255, 251, 240, 255)
    return Image.fromarray(image)
