"""L'étendard des tours de porte du marais (lot 8, D33) : une flamme à deux pointes aux couleurs de la ville, d'or au
chevron de sable — les armoiries de la porte du Marais (marsh_gates.py) et la bannière des tours d'angle
(marsh_ramparts.flag) —, au bout d'une hampe de fer plantée sur l'épi de la poivrière. Elle flotte au vent d'ouest,
vers l'est.

Les images `marsh_banner0` … sont partagées par les quatre tours de porte, de même toit ; chacune couvre la boîte
marsh_ramparts.banner_box() de la toile d'une tour, son ancre au coin haut gauche (D33). La tour garde son épi : la
hampe en sort, par-dessus le cerne de son sommet.

Le tissu ondule vers l'avant et l'arrière (le sud et le nord) : une onde qui court de la hampe vers les pointes, nulle
contre la hampe, plus ample au bout. La vue de trois quarts montre un pli tourné vers le sud plus bas à l'écran ; un pli
tourné vers l'ouest prend la lumière, peint clair à la main comme toute face sud (charte) ; et le tissu plissé raccourcit.
"""
import numpy as np
from kit.canvas import outline, to_ramp
from kit.charter import CELL, RAMPS
from kit.finish import WARM
from kit.house_parts import FACADE_NORMAL, UP
from pieces import Piece
from pieces.marsh_ramparts import BANNER_FRAMES, banner_box

# Dans la boîte de l'image, en points :
POLE = (1, 2)                        # les deux colonnes de la hampe, celles du milieu de l'épi
POLE_TOP = 4                         # le haut de la hampe ; la pomme d'or au-dessus
CLOTH_TOP = 5                        # le haut du tissu contre la hampe
HOIST = 3                            # le premier point du tissu, contre la hampe
LENGTH, DEPTH, TAPER = 32, 16, 3     # le tissu à plat : sa longueur, sa hauteur à la hampe, ce qu'il perd au bout
NOTCH, TAIL_END = 10, 1.5            # l'entaille entre les deux pointes, depuis le bout ; une pointe garde 1,5 point au
                                     # bout (une pointe d'un point scintille d'une image à l'autre)
SWING = 2.5                          # l'ampleur de l'onde au bout, en points
WAVE = 2 * np.pi / 19                # l'onde : 19 points de long, un peu plus d'une et demie sur le tissu
TOP_WARMTH = 0.06                    # la chaleur du haut d'une tour (marsh_ramparts.tower, finish), où flotte l'étendard


def cloth_profile(frame):
    """Le tissu le long de sa longueur, à l'image `frame` : la longueur à plat, la place à l'écran depuis la hampe
    (raccourcie par les plis), l'avancée vers le sud et la pente du pli."""
    along = np.linspace(0, LENGTH, 561)
    reach = (along / LENGTH) ** 0.8                                    # nulle contre la hampe, entière au bout
    phase = WAVE * along - 2 * np.pi * frame / BANNER_FRAMES           # l'onde court vers l'est
    depth = SWING * reach * np.sin(phase)
    slope = np.gradient(depth, along)
    across = np.concatenate([[0.0], np.cumsum(np.diff(along) / np.sqrt(1 + slope[:-1] ** 2))])
    return along, across, depth, slope


def banner(frame):
    """L'image `frame` de l'étendard."""
    def paint(canvas):
        xs, ys = canvas.xs, canvas.ys
        along, across, depth, slope = cloth_profile(frame)
        here = xs + 0.5 - HOIST                                        # à l'écran, depuis la hampe
        place = np.interp(here, across, along)
        down = ys + 0.5 - CLOTH_TOP - np.interp(here, across, depth)   # depuis le haut du tissu
        tilt = np.interp(here, across, slope)
        height = DEPTH - TAPER * place / LENGTH
        notch = np.abs(down - height / 2) < np.clip(place - (LENGTH - NOTCH), 0, NOTCH) / NOTCH * (height / 2 - TAIL_END)
        cloth = (here >= 0) & (here < across[-1]) & (down >= 0) & (down < height) & ~notch
        # Le chevron de sable, la pointe en haut, près de la hampe ; il suit les plis.
        chevron = cloth & (np.abs(down - (4 + 0.75 * np.abs(place - 11))) < 2.2) & (place < 23)
        turn = tilt / np.sqrt(1 + tilt ** 2)                           # le pli tourné vers l'ouest (> 0) prend le jour
        value = 0.56 + 0.42 * turn + 0.06 * (down < 2) - 0.08 * (down > height - 3)
        normal = np.stack([-turn, np.sqrt(1 - turn ** 2), np.zeros(turn.shape)], axis=-1)
        canvas.paint(cloth, to_ramp(value, RAMPS["buttercup"]), normal=normal, height=255)
        canvas.paint(chevron, to_ramp(value - 0.1, RAMPS["iron"]))
        # La hampe de fer, claire à l'ouest comme l'épi qu'elle prolonge ; la pomme d'or à son sommet.
        pole = (xs >= POLE[0]) & (xs <= POLE[1]) & (ys >= POLE_TOP)
        canvas.paint(pole, to_ramp(0.4 + 0.4 * (xs == POLE[0]), RAMPS["iron"]), normal=FACADE_NORMAL, height=255)
        centre_x = (POLE[0] + POLE[1] + 1) / 2
        knob = np.hypot(xs + 0.5 - centre_x, ys + 0.5 - (POLE_TOP - 1)) < 1.6
        canvas.paint(knob, to_ramp(0.55 + 0.35 * ((xs + 0.5 < centre_x) & (ys < POLE_TOP - 1)), RAMPS["buttercup"]),
                     normal=UP, height=255)
        shape = cloth | pole | knob
        rgb = canvas.rgba[shape, :3].astype(float)
        canvas.rgba[shape, :3] = np.round(rgb + (WARM - rgb) * TOP_WARMTH).astype(np.uint8)
        outline(canvas, shape)
    return paint


_, _, BOX_W, BOX_H = banner_box()

PIECES = [Piece(f"marsh_banner{frame}", BOX_W / CELL, BOX_H / CELL, 0, 0, False, banner(frame))
          for frame in range(BANNER_FRAMES)]
