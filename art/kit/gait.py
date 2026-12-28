"""Les poses des personnages peints (D16) : chaque animation est une suite de poses, une par image.

Une pose dit où sont les pieds et les mains, de combien le corps monte ou se tasse, et le retard de la tête, du
chapeau et du sac sur le corps (le mouvement secondaire). Les pieds et les mains se donnent par leur avance (vers
l'avant du personnage) et leur levée, en points ; art/kit/figure.py en tire le squelette et le peint de face, de
dos et des deux côtés.

La marche et la course suivent le cycle classique de l'animation : pose de contact (les deux pieds au sol, jambes
écartées), descente (le corps le plus bas), passage (le pied levé croise l'autre), montée (le corps le plus haut).
Un cycle fait deux pas, donc deux cases : le moteur tire l'image de la distance parcourue, les pieds ne glissent
pas sur le sol.
"""
import math
from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class Pose:
    bob: float = 0.0                          # le bassin monte (+) ou descend (-), en points
    lean: float = 0.0                         # le buste penche vers l'avant (+), en points au niveau des épaules
    breath: float = 0.0                       # la poitrine se soulève, de 0 à 1
    squash: float = 0.0                       # le corps se tasse (+) ou s'étire (-), en points
    feet: tuple = ((0.4, 0.0), (-0.4, 0.0))   # (avance, levée) du pied droit, puis du gauche
    hands: tuple = ((0.0, 0.0), (0.0, 0.0))   # (avance, montée) de la main droite, puis de la gauche
    elbow: float = 0.3                        # le coude plie, de 0 (bras tendu) à 1
    head_lag: float = 0.0                     # la tête suit le corps avec retard (points, vers le haut)
    head_tilt: float = 0.0                    # la tête avance (+) ou recule (-)
    hat_lag: float = 0.0                      # le chapeau suit la tête avec retard
    pack_lag: float = 0.0                     # le sac suit le dos avec retard
    spread: float = 0.0                       # les pieds s'écartent (l'atterrissage)
    blink: bool = False                       # les yeux fermés
    fishing: bool = False                     # les deux mains tiennent la canne devant
    airborne: bool = False                    # en l'air : pas d'ombre de contact sous les pieds
    # Les gestes (D39, art/kit/action_poses.py) : les mains placées depuis la poitrine, les épaules qui tournent, l'outil.
    grips: Optional[tuple] = None             # ((à droite, en haut, devant) de la main droite, puis de la gauche)
    twist: float = 0.0                        # l'épaule droite avance (+) ou recule (-), en radians
    tool: Optional[str] = None                # rod, net, net_full, net_butt, sickle (art/kit/figure_tools.py)
    aim: tuple = (0.0, 0.0, 1.0)              # où pointe l'outil
    tool_bend: float = 0.0                    # la canne plie, en points au bout
    trail: tuple = (0.0, -1.0, 0.0)           # où pend la poche du filet


def lagged(values, index, delay):
    """La valeur d'il y a `delay` images, moins celle de maintenant : de combien une partie traîne derrière."""
    return values[(index - delay) % len(values)] - values[index]


def stride(phase, stance, length, lift):
    """Un pied au fil du cycle (phase de 0 à 1) : au sol pendant la fraction `stance`, il recule de +length à
    -length sous le corps qui avance ; puis il se lève, passe devant et retombe en avant."""
    if phase < stance:
        return length * (1 - 2 * phase / stance), 0.0
    swing = (phase - stance) / (1 - stance)
    eased = swing * swing * (3 - 2 * swing)
    return -length + 2 * length * eased, lift * math.sin(math.pi * swing) ** 0.8


def cycle(count, stance, length, lift, bobs, lean, arm_swing, arm_rise, elbow):
    """Un cycle de deux pas en `count` images : le pied droit part en avant à l'image 0, le gauche une
    demi-phase plus tard ; les bras balancent à l'opposé des jambes du même côté."""
    poses = []
    for index in range(count):
        phase = index / count
        right = stride(phase, stance, length, lift)
        left = stride((phase + 0.5) % 1, stance, length, lift)
        hands = ((-arm_swing * right[0] / length, arm_rise * abs(right[0]) / length + arm_rise * 0.4),
                 (-arm_swing * left[0] / length, arm_rise * abs(left[0]) / length + arm_rise * 0.4))
        poses.append(Pose(bob=bobs[index], lean=lean, feet=(right, left), hands=hands, elbow=elbow,
                          head_lag=lagged(bobs, index, 1), hat_lag=max(-1.0, min(1.0, lagged(bobs, index, 2))),
                          pack_lag=lagged(bobs, index, 1), airborne=right[1] > 0 and left[1] > 0))
    return poses


def walk():
    """8 images, deux pas : contact, descente, passage, montée, puis l'autre pied."""
    return cycle(8, 0.5, 4.0, 3.0, (0, -1, 0, 1, 0, -1, 0, 1), lean=0.6, arm_swing=4.0, arm_rise=1.0, elbow=0.2)


def run():
    """8 images, deux foulées : le pied touche moins longtemps le sol, une phase de vol, le buste penché, les bras
    pliés qui pompent."""
    return cycle(8, 0.36, 5.6, 4.6, (-1, -2, 0, 1.5, -1, -2, 0, 1.5), lean=2.4, arm_swing=4.6, arm_rise=2.2, elbow=0.75)


def idle():
    """4 images de respiration : la poitrine monte d'un point et redescend. La tête et les mains suivent avec un
    temps de retard (elles finissent de monter quand la poitrine redescend) : l'inspiration et l'expiration ne
    sont pas la même image à l'envers, et le souffle a bien quatre temps."""
    breaths = (0.0, 0.5, 1.0, 0.5)
    poses = []
    for index, breath in enumerate(breaths):
        delay = lagged(breaths, index, 1)                         # de combien la tête et les mains traînent
        before = breath + delay                                   # la poitrine une image plus tôt
        poses.append(Pose(breath=breath, head_lag=0.6 * delay, hat_lag=0.3 * delay,
                          hands=((0.15 * before, 0.5 * before), (0.15 * before, 0.5 * before))))
    return poses


def blink():
    """La pose de repos, les yeux fermés : le moteur la montre un instant, de temps en temps."""
    return [Pose(blink=True)]


def jump():
    """4 images : l'élan (accroupi, bras en arrière), l'envol (étiré, bras levés, jambes en arrière), le sommet
    (genoux repliés), la descente (jambes tendues vers le sol). L'élan sert aussi à l'atterrissage."""
    return [
        Pose(bob=-3.0, squash=1.4, lean=1.6, hands=((-3.0, 1.0), (-3.0, 1.0)), elbow=0.2, hat_lag=1.0, head_lag=-0.5,
             feet=((0.6, 0.0), (-0.6, 0.0)), spread=0.6),
        Pose(bob=1.0, squash=-1.0, lean=1.0, hands=((2.5, 4.5), (2.5, 4.5)), elbow=0.5, hat_lag=-1.0, head_lag=-0.6,
             feet=((-1.5, 2.5), (-2.5, 1.5)), airborne=True),
        Pose(bob=1.5, hands=((1.5, 5.5), (1.5, 5.5)), elbow=0.7, feet=((1.5, 5.0), (0.5, 4.0)), airborne=True),
        Pose(bob=0.5, squash=-0.5, hands=((1.5, 2.5), (1.5, 2.5)), elbow=0.4, hat_lag=0.8,
             feet=((1.2, 1.2), (-0.8, 0.8)), spread=0.4, airborne=True),
    ]


def bump():
    """2 images : le choc (le corps tassé contre l'obstacle, la tête en avant), puis le recul."""
    return [
        Pose(lean=2.0, head_tilt=1.0, squash=0.8, feet=((2.4, 0.0), (-1.2, 0.0)), hands=((3.0, 2.5), (3.0, 2.5)),
             elbow=0.5, hat_lag=0.8),
        Pose(lean=-1.6, head_tilt=-1.0, feet=((1.0, 0.0), (-1.6, 1.2)), hands=((-1.0, 2.0), (-1.0, 2.0)),
             elbow=0.4, hat_lag=-0.6, spread=0.3),
    ]


def fish():
    """La pêche : les deux mains devant, qui tiennent la canne."""
    return [Pose(fishing=True, hands=((4.0, 6.0), (4.0, 6.0)), elbow=0.6, lean=0.4)]


# Les animations, dans l'ordre où l'index des pièces les nomme ; le moteur choisit l'image (src/da/figures.js).
HERO_POSES = {"idle": idle(), "blink": blink(), "walk": walk(), "run": run(), "jump": jump(), "bump": bump(), "fish": fish()}
VILLAGER_POSES = {"idle": idle(), "blink": blink()}
# Les habitants du marais (lot 9, D35) flânent : la marche du héros, au pas.
RESIDENT_POSES = {"idle": idle(), "blink": blink(), "walk": walk()}
