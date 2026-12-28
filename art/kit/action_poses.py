"""Les poses des gestes de Quinquin (D39) : pêcher, attraper au filet, frapper, couper, fouiller, ramasser, brandir.

Chaque pose place les mains (`grips`, depuis la poitrine : vers sa droite, vers le haut, vers l'avant, en points) et
dirige l'outil (`aim`, même repère). Le squelette et les quatre vues s'en déduisent (art/kit/figure.py), l'outil est
peint par art/kit/figure_tools.py. Un geste suit les temps de l'animation : l'élan, l'action, l'impact, le retour. On écrit ses poses clés ;
les poses entre deux clés sont calculées (fluid), pour un mouvement continu : le moteur ne lit que des images.
"""
from dataclasses import replace
from .gait import Pose, cycle

STANCE = ((3.2, 0.0), (-2.6, 0.0))            # un pied devant, l'autre derrière
WIDE = ((4.6, 0.0), (-3.8, 0.0))
BACK = ((1.4, 0.0), (-4.4, 0.0))              # le poids sur la jambe arrière


def both(right, up, forward, gap=2.6):
    """Les deux mains sur un manche : la droite en (right, up, forward), la gauche un peu plus bas et en arrière."""
    return ((right, up, forward), (right - 1.6, up - gap * 0.6, forward - gap * 0.7))


def rod(aim, bend=0.0, **pose):
    return Pose(tool="rod", aim=aim, tool_bend=bend, **pose)


def net(aim, trail=(0.0, -1.0, 0.0), full=False, **pose):
    return Pose(tool="net_full" if full else "net", aim=aim, trail=trail, **pose)


def rod_arm():
    """L'élan : la canne quitte l'avant, passe à la verticale, puis part derrière l'épaule."""
    return [rod((-0.15, 0.75, 0.6), grips=both(1.0, -5.0, 6.0), feet=STANCE),
            rod((0.15, 0.97, 0.0), grips=both(3.0, -2.0, 4.0), feet=STANCE, lean=-0.8, twist=-0.25),
            rod((0.35, 0.7, -0.6), 2.0, grips=both(5.0, 1.0, 1.0), feet=BACK, lean=-1.8, twist=-0.5, bob=-1.0, hat_lag=0.5)]


def rod_cast():
    """Le lancer : tout derrière, le fouet au-dessus de la tête, le bras devant, le corps qui suit, le retour."""
    return [rod((0.4, 0.45, -0.8), 3.0, grips=both(5.5, 1.5, -0.5), feet=BACK, lean=-2.4, twist=-0.65, bob=-1.6, squash=0.6),
            rod((0.15, 0.98, -0.1), -4.0, grips=both(3.4, 4.0, 4.0), feet=STANCE, lean=0.4, twist=-0.1, squash=-0.8, hat_lag=-0.8),
            rod((0.0, 0.62, 0.78), -5.0, grips=both(1.0, 0.0, 8.0), feet=WIDE, lean=2.4, twist=0.35, head_tilt=0.6),
            rod((-0.12, 0.1, 0.98), 2.0, grips=both(0.0, -4.0, 9.0), feet=WIDE, lean=3.0, twist=0.45, bob=-1.4, hat_lag=0.8, pack_lag=1.0),
            rod((-0.22, 0.32, 0.92), 0.5, grips=both(0.6, -5.4, 7.0), feet=STANCE, lean=1.0, twist=0.15, bob=-0.4)]


def rod_wait():
    """L'attente : le souffle, la canne qui monte et descend d'un rien."""
    return [rod((-0.24, 0.36 + rise, 0.9), 0.6, grips=both(0.8, -5.6 + breath * 0.6, 6.4), feet=STANCE, breath=breath,
                head_lag=lag, lean=0.4) for breath, rise, lag in ((0.0, 0.0, 0.0), (0.5, 0.025, -0.4), (1.0, 0.05, 0.0), (0.6, 0.02, 0.5))]


def rod_bite():
    """La touche : le bout de la canne plonge, Quinquin se redresse d'un coup."""
    return [rod((-0.2, 0.12, 0.97), 5.0, grips=both(0.8, -5.0, 7.4), feet=STANCE, lean=1.2, bob=0.6, head_lag=0.8, hat_lag=1.0),
            rod((-0.2, 0.24, 0.95), 2.5, grips=both(0.8, -4.4, 7.0), feet=STANCE, lean=0.6, bob=0.0, head_lag=0.2, hat_lag=-0.4)]


def rod_hook():
    """Le ferrage : la canne remonte sec, le corps bascule en arrière."""
    return [rod((-0.1, 0.55, 0.82), 6.0, grips=both(0.8, -3.0, 6.6), feet=STANCE, lean=0.2, bob=-1.0, squash=0.6),
            rod((0.0, 0.88, 0.46), 9.0, grips=both(1.4, 0.6, 5.0), feet=BACK, lean=-2.2, bob=-0.6, hat_lag=0.8),
            rod((0.05, 0.93, 0.32), 11.0, grips=both(1.8, 0.0, 4.6), feet=BACK, lean=-3.0, bob=-1.6, squash=0.4, head_tilt=-0.4)]


def rod_reel():
    """Mouliner : la main gauche fait le tour de la manivelle, le corps tire puis rend."""
    turns = ((0.0, 1.8), (1.6, 0.9), (1.6, -0.9), (0.0, -1.8), (-1.6, -0.9), (-1.6, 0.9))
    pulls = (0.0, 0.5, 1.0, 1.0, 0.5, 0.1)
    return [rod((0.0, 0.8 + pull * 0.12, 0.55 - pull * 0.2), 8.0 + pull * 3, grips=((1.8, -2.6 + pull * 1.6, 5.8 - pull), (-1.4 + across, -4.4 + up, 6.6 - pull)),
                feet=BACK, lean=-0.8 - pull * 2.2, bob=-0.8 - pull * 0.8, hat_lag=0.4 - pull * 0.6) for (across, up), pull in zip(turns, pulls)]


def rod_land():
    """Sortir la prise : la canne haute, la main libre va au fil et le ramène à soi."""
    return [rod((0.1, 0.92, 0.38), 8.0, grips=((2.6, 0.4, 5.0), (-2.0, -4.0, 7.0)), feet=STANCE, lean=-1.2, bob=-0.6),
            rod((0.25, 0.96, 0.12), 4.0, grips=((4.0, 2.0, 3.4), (-2.4, -1.0, 9.0)), feet=STANCE, lean=0.0, head_tilt=0.4),
            rod((0.4, 0.91, 0.0), 1.0, grips=((5.4, 0.0, 3.0), (-2.0, 1.4, 8.4)), feet=STANCE, lean=0.4, head_lag=0.6),
            rod((0.45, 0.89, -0.05), 0.0, grips=((5.8, -2.0, 2.4), (-1.6, 0.0, 6.6)), lean=0.2, breath=0.6)]


def rod_miss():
    """Raté : la ligne revient sans poids, il vacille, puis baisse la tête."""
    return [rod((0.1, 0.98, 0.1), -3.0, grips=both(2.0, 1.0, 4.0), feet=((0.6, 0.0), (-3.6, 1.4)), lean=-3.0, hat_lag=-1.0, bob=0.6),
            rod((0.1, 0.9, 0.42), 1.0, grips=both(1.6, -4.0, 5.0), feet=STANCE, lean=0.4, squash=0.8, head_lag=-0.8),
            rod((-0.1, 0.45, 0.88), 0.0, grips=both(1.0, -7.4, 5.0), lean=1.6, squash=1.6, head_tilt=1.4, head_lag=-1.4, blink=True)]


def net_ready():
    """Guetter : le filet levé, prêt à tomber."""
    return [net((0.35, 0.93, -0.1 + sway), (sway * 2, -1.0, -0.4), grips=((4.6, 1.4 + breath, 3.4), (0.6, -2.4 + breath, 5.0)),
                feet=STANCE, bob=-1.6, squash=0.6, lean=1.4, breath=breath, head_tilt=0.6)
            for breath, sway in ((0.0, 0.0), (0.5, 0.05), (1.0, 0.1), (0.5, 0.06))]


def net_sneak():
    """Le pas de loup : la marche, ramassée sur elle-même, le filet levé qui ne bouge pas."""
    steps = cycle(8, 0.62, 3.2, 3.6, (-2.4, -3.0, -2.4, -1.8, -2.4, -3.0, -2.4, -1.8), lean=2.2, arm_swing=0.0, arm_rise=0.0, elbow=0.4)
    return [replace(pose, tool="net", aim=(0.35, 0.93, -0.05), trail=(0.0, -1.0, -0.4), grips=((4.6, 1.2, 3.4), (0.6, -2.6, 5.0)),
                    squash=0.8, head_tilt=1.0, airborne=False) for pose in steps]


def net_swing():
    """Abattre le filet : l'élan, le sommet, la chute, le sol, le balayage, le retour."""
    return [net((0.5, 0.6, -0.62), (0.0, -0.8, -0.8), grips=((6.0, 1.6, -1.0), (2.0, 0.0, 3.4)), feet=BACK, lean=-2.4, twist=-0.6, bob=-1.2),
            net((0.2, 0.97, 0.1), (0.0, 0.1, -1.0), grips=((3.6, 4.4, 3.6), (0.6, 2.0, 5.0)), feet=STANCE, lean=0.0, squash=-1.0, hat_lag=-0.8),
            net((0.05, 0.45, 0.89), (0.0, 0.8, -0.7), grips=((1.4, -0.6, 8.4), (-0.4, -2.4, 6.4)), feet=WIDE, lean=2.8, twist=0.4),
            net((0.0, -0.5, 0.87), (0.0, 1.0, -0.2), grips=((0.8, -5.4, 9.0), (-0.8, -5.0, 6.4)), feet=WIDE, lean=4.0, twist=0.5, bob=-3.0, squash=1.2, hat_lag=1.0),
            net((-0.55, -0.42, 0.72), (0.6, 0.6, -0.3), grips=((-0.6, -5.6, 8.6), (-2.6, -5.0, 6.0)), feet=WIDE, lean=3.4, twist=0.7, bob=-2.6, squash=0.8),
            net((-0.2, 0.2, 0.95), (0.0, -1.0, 0.0), grips=((1.2, -5.0, 7.0), (-0.8, -5.4, 5.0)), feet=STANCE, lean=1.4, twist=0.2, bob=-1.0)]


def net_catch():
    """Attrapé : le filet refermé remonte, ça gigote dedans, il se penche pour voir."""
    return [net((-0.1, 0.1, 0.98), (0.3, -1.0, 0.0), True, grips=((1.6, -4.6, 6.8), (-0.6, -5.0, 5.0)), feet=STANCE, lean=1.6, bob=-1.6),
            net((-0.15, 0.45, 0.87), (-0.5, -1.0, 0.1), True, grips=((1.8, -3.0, 6.0), (-0.6, -4.0, 5.0)), feet=STANCE, lean=0.8, head_tilt=0.8),
            net((-0.15, 0.5, 0.85), (0.5, -1.0, 0.1), True, grips=((1.8, -2.6, 6.0), (-0.6, -3.6, 5.0)), lean=0.6, head_tilt=1.4, head_lag=0.6),
            net((-0.15, 0.47, 0.86), (-0.2, -1.0, 0.0), True, grips=((1.8, -2.8, 6.0), (-0.6, -3.8, 5.0)), lean=0.6, head_tilt=1.0, breath=0.8)]


def net_empty():
    """Rien dans le filet : il le relève, le retourne, hausse les épaules."""
    return [net((-0.1, 0.35, 0.93), (0.2, -1.0, 0.0), grips=((1.6, -4.0, 6.4), (-0.6, -4.8, 5.0)), feet=STANCE, lean=1.4, head_tilt=1.0),
            net((0.3, 0.85, 0.4), (0.4, -1.0, 0.2), grips=((3.4, -1.6, 4.6), (-5.0, -5.6, 3.6)), lean=0.0, breath=1.0, head_lag=0.6),
            net((0.35, 0.9, 0.2), (-0.2, -1.0, 0.0), grips=((4.2, -5.0, 4.0), (-5.6, -7.4, 2.0)), lean=0.6, squash=1.0, head_lag=-0.8, head_tilt=0.6)]


def strike(tool):
    """Frapper du manche : l'élan, le sommet, la descente, l'impact, le rebond, le retour."""
    def blow(aim, bend=0.0, **pose):
        return Pose(tool=tool, aim=aim, tool_bend=bend, **pose)
    return [blow((0.4, 0.6, -0.68), 1.0, grips=both(5.0, 1.4, 0.0), feet=BACK, lean=-2.0, twist=-0.5, bob=-1.0),
            blow((0.12, 0.99, -0.1), -1.0, grips=both(2.6, 4.6, 4.0), feet=STANCE, lean=-0.4, squash=-1.2, hat_lag=-0.8, bob=0.6),
            blow((0.05, 0.6, 0.8), -3.0, grips=both(1.4, 0.4, 8.0), feet=WIDE, lean=2.4, twist=0.3),
            blow((0.0, -0.22, 0.97), 1.0, grips=both(0.8, -4.8, 9.0), feet=WIDE, lean=3.8, twist=0.45, bob=-2.6, squash=1.6, hat_lag=1.2, blink=True),
            blow((0.06, 0.3, 0.95), 3.0, grips=both(1.2, -2.8, 7.6), feet=WIDE, lean=1.6, twist=0.2, bob=-1.0, squash=-0.4),
            blow((0.1, 0.62, 0.78), 0.0, grips=both(1.6, -4.4, 5.8), feet=STANCE, lean=0.6, bob=-0.4)]


def cut():
    """Couper : la main gauche empoigne la touffe, la serpe part de côté, passe au ras du sol, et la gerbe se lève."""
    def swipe(aim, right, left, **pose):
        return Pose(tool="sickle", aim=aim, grips=(right, left), **pose)
    return [swipe((0.8, 0.5, 0.2), (7.4, -3.0, 1.6), (-2.0, -5.0, 8.6), feet=STANCE, lean=2.0, bob=-2.0, twist=-0.3),
            swipe((0.95, 0.1, -0.3), (9.0, -4.4, -1.0), (-1.0, -7.0, 9.0), feet=WIDE, lean=3.6, bob=-4.4, twist=-0.6, squash=0.8, head_tilt=0.8),
            swipe((0.5, -0.1, 0.86), (5.0, -7.6, 7.6), (-1.0, -6.6, 9.0), feet=WIDE, lean=4.4, bob=-5.2, twist=0.1, squash=1.0, head_tilt=0.8),
            swipe((-0.75, 0.0, 0.66), (-1.6, -7.4, 8.6), (-2.4, -5.0, 9.0), feet=WIDE, lean=4.0, bob=-4.8, twist=0.6, squash=0.8, hat_lag=0.8),
            swipe((-0.6, 0.6, 0.5), (0.6, -5.0, 6.0), (-3.0, 1.0, 8.0), feet=STANCE, lean=1.4, bob=-1.8, twist=0.3, head_lag=0.6),
            swipe((0.3, 0.8, 0.5), (4.6, -6.0, 4.0), (-3.4, -1.6, 6.6), feet=STANCE, lean=0.6, bob=-0.6)]


def search():
    """Fouiller : un genou à terre, les deux mains creusent l'une après l'autre, puis il en sort quelque chose."""
    digs = (((3.0, -5.0, 9.0), (-2.0, -8.6, 7.6)), ((3.2, -7.4, 9.4), (-3.0, -6.4, 6.0)), ((2.0, -8.8, 7.4), (-3.0, -4.8, 9.0)),
            ((3.6, -6.2, 6.0), (-2.4, -7.6, 9.4)), ((2.0, -8.2, 8.6), (-2.0, -8.4, 8.6)), ((2.0, -3.0, 8.0), (-2.0, -3.2, 8.0)))
    leans = (3.2, 4.0, 4.4, 4.0, 4.6, 1.6)
    return [Pose(grips=grips, feet=((3.4, 0.0), (-5.0, 0.6)), bob=-6.4 + (0.0, -0.6, 0.0, -0.6, -1.0, 1.4)[index], lean=lean, squash=1.0,
                 head_tilt=1.0 - 0.8 * (index == 5), twist=(0.2, 0.35, 0.0, -0.35, 0.0, 0.0)[index], hat_lag=(0, 0.6, 0, 0.6, 0.8, -0.8)[index])
            for index, (grips, lean) in enumerate(zip(digs, leans))]


def pick():
    """Ramasser : il plie, sa main touche le sol, se referme, et il range derrière lui."""
    return [Pose(grips=((3.0, -8.0, 7.0), (-6.4, -8.0, -1.0)), feet=STANCE, lean=2.4, bob=-3.0, squash=0.6, head_tilt=0.8),
            Pose(grips=((2.0, -10.0, 8.0), (-6.4, -6.0, -3.0)), feet=WIDE, lean=4.4, bob=-6.0, squash=1.4, head_tilt=1.0, hat_lag=1.0),
            Pose(grips=((2.6, -4.0, 7.6), (-6.4, -8.0, -1.0)), feet=STANCE, lean=1.4, bob=-2.0, hat_lag=-0.8, head_lag=0.6),
            Pose(grips=((7.4, -1.0, -3.0), (-6.4, -8.4, 1.0)), lean=0.2, twist=-0.4, pack_lag=-0.8)]


def show():
    """Brandir : il s'accroupit, saute sur ses pieds, les deux mains au-dessus de la tête."""
    return [Pose(grips=((4.0, -6.0, 6.0), (-4.0, -6.0, 6.0)), feet=((0.6, 0.0), (-0.6, 0.0)), bob=-3.4, squash=1.4, lean=1.0, spread=0.6),
            Pose(grips=((10.5, 7.4, 2.0), (-10.5, 7.4, 2.0)), feet=((0.4, 1.8), (-0.4, 1.8)), bob=2.2, squash=-1.4, hat_lag=-1.0, airborne=True),
            Pose(grips=((9.6, 8.4, 1.0), (-9.6, 8.4, 1.0)), feet=((0.6, 0.0), (-0.6, 0.0)), spread=0.8, squash=-0.4, head_lag=0.6, hat_lag=0.8),
            Pose(grips=((10.2, 7.6, 1.0), (-10.2, 7.6, 1.0)), feet=((0.6, 0.0), (-0.6, 0.0)), spread=0.8, breath=1.0, head_lag=0.2, blink=True)]


def blend(before, start, end, after, share):
    """Entre deux poses clés, une courbe qui passe par elles sans angle (Catmull-Rom), champ par champ ; ce qui ne se mélange
    pas (l'outil, les yeux fermés) prend la clé la plus proche."""
    def mixed(previous, one, other, following):
        if isinstance(one, tuple):
            return tuple(mixed(*values) for values in zip(previous, one, other, following))
        return 0.5 * (2 * one + (other - previous) * share + (2 * previous - 5 * one + 4 * other - following) * share ** 2
                      + (3 * one - previous - 3 * other + following) * share ** 3)
    fields = {}
    for field in Pose.__dataclass_fields__:
        values = [getattr(pose, field) for pose in (before, start, end, after)]
        if any(value is None or isinstance(value, (bool, str)) for value in values):
            fields[field] = values[1] if share < 0.5 else values[2]
        else:
            fields[field] = mixed(*values)
    return Pose(**fields)


def fluid(keys, steps, loop):
    """Les poses clés et `steps` - 1 poses entre deux clés ; un geste en boucle rejoint sa première clé."""
    count = len(keys)
    at = (lambda index: keys[index % count]) if loop else (lambda index: keys[min(max(index, 0), count - 1)])
    poses = [blend(at(index - 1), at(index), at(index + 1), at(index + 2), step / steps)
             for index in range(count if loop else count - 1) for step in range(steps)]
    return poses if loop else poses + [keys[-1]]


KEY_POSES = {"arm": rod_arm(), "cast": rod_cast(), "wait": rod_wait(), "bite": rod_bite(), "hook": rod_hook(),
                "reel": rod_reel(), "land": rod_land(), "miss": rod_miss(), "ready": net_ready(), "sneak": net_sneak(),
                "swing": net_swing(), "catch": net_catch(), "empty": net_empty(), "hitnet": strike("net_butt"),
                "hitrod": strike("rod"), "cut": cut(), "search": search(), "pick": pick(), "show": show()}
# Combien d'images par pose clé : trois là où le geste est vif, deux ailleurs. Chaque image pèse 100 × 100 points dans la planche.
STEPS = {"bite": 1, "cast": 3, "land": 3, "swing": 3, "catch": 3, "cut": 3, "show": 3, "sneak": 1}
LOOPS = ("wait", "bite", "reel", "ready", "sneak")
ACTION_POSES = {name: fluid(keys, STEPS.get(name, 2), name in LOOPS) for name, keys in KEY_POSES.items()}
# Les animations dont l'index porte la place du bout de l'outil, image par image (« bouts ») : le bout de la canne, où part le
# fil ; le cercle de l'épuisette et la lame de la serpe, qui laissent une traînée.
TIP_ANIMATIONS = ("arm", "cast", "wait", "bite", "hook", "reel", "swing", "catch", "cut")
