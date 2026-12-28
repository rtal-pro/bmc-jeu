"""Les outils tenus par un personnage (D39) : la canne qui plie, l'épuisette et sa poche, la serpe. Chacun part de la main
et suit la direction `aim` de la pose, dans le repère du personnage ; la projection (Stage) donne les quatre vues.
"""
import numpy as np
from PIL import Image, ImageDraw
from .charter import RAMPS

ROD_LENGTH = 35.0                             # la canne
NET_HANDLE, NET_RING, NET_BAG = 19.0, 6.2, 9.0
FLAT = (-0.4, -0.5, 0.8)                      # la normale d'un manche, comme celle de la canne portée


def unit(vector):
    vector = np.asarray(vector, float)
    return vector / max(np.linalg.norm(vector), 1e-6)


def polyline(stage, points, width=1):
    """Un trait qui passe par des points du repère du personnage, net, de `width` points."""
    image = Image.new("1", (stage.px.shape[1], stage.px.shape[0]))
    flat = [tuple(np.floor(stage.project(point)[:2])) for point in points]
    ImageDraw.Draw(image).line(flat, fill=1, width=width)
    return np.asarray(image, bool)


def polygon(stage, points):
    image = Image.new("1", (stage.px.shape[1], stage.px.shape[0]))
    ImageDraw.Draw(image).polygon([tuple(np.floor(stage.project(point)[:2])) for point in points], fill=1)
    return np.asarray(image, bool)


def paint(stage, mask, ramp, shift=0.0, normal=FLAT):
    normals = np.broadcast_to(np.asarray(normal, float), mask.shape + (3,)).copy()
    stage.fill((mask, normals), ramp, shift, line=False)


def grip_point(rig):
    return np.asarray(rig.arms[0][2], float)


def seen_aim(stage, pose):
    """La direction de l'outil, vue de face ou de dos : pointé droit devant, il se réduirait à un trait devant le visage ;
    il s'écarte alors vers la gauche du personnage, d'autant plus qu'il pointe en avant."""
    aim = unit(pose.aim)
    if abs(stage.cos) > 0.5 and pose.tool != "sickle":
        aim = unit(aim + np.array([-0.75 * max(aim[2], 0.0), 0.0, 0.0]))
    return aim


def rod_curve(stage, rig, pose, count=16):
    """La canne, de la main au bout : `tool_bend` fait descendre le bout (le poids du poisson, ou le fouet du lancer)."""
    start, aim = grip_point(rig), seen_aim(stage, pose)
    tip = start + aim * ROD_LENGTH + np.array([0.0, -pose.tool_bend, pose.tool_bend * 0.35])
    control = start + aim * ROD_LENGTH * 0.62
    steps = np.linspace(0, 1, count)[:, None]
    return (1 - steps) ** 2 * start + 2 * (1 - steps) * steps * control + steps ** 2 * tip


def tool_tip_cells(stage, rig, pose, cell):
    """Le bout de l'outil en cases depuis le pied : celui de la canne, d'où part le fil ; le centre du cercle de l'épuisette ;
    la lame de la serpe."""
    if pose.tool == "rod":
        tip = rod_curve(stage, rig, pose)[-1]
    else:
        reach = 9.0 if pose.tool == "sickle" else NET_HANDLE + NET_RING
        tip = grip_point(rig) + unit(seen_aim(stage, pose)) * reach
    x, y, _ = stage.project(tip)
    return (x - stage.centre_x) / cell, (y - stage.foot_y) / cell


def draw_rod(stage, rig, pose):
    curve, aim = rod_curve(stage, rig, pose), seen_aim(stage, pose)
    start = grip_point(rig)
    paint(stage, polyline(stage, [start - aim * 5, *curve[:6]], 2), "straw", -0.12)
    paint(stage, polyline(stage, curve), "straw", 0.0)
    paint(stage, polyline(stage, [start - aim * 5, start + aim * 3], 2), "work_brown", 0.12)
    reel = stage.ellipsoid(start + aim * 4 + [0.0, -1.6, 0.0], 1.6, 1.6)
    stage.fill(reel, "stone", 0.05)


def ring_axes(stage, aim):
    """Deux axes du cercle de l'épuisette : le long du manche, et en travers, tourné vers la caméra : le cercle ne se
    voit jamais par la tranche."""
    aim = unit(aim)
    camera = np.array([stage.sin, 0.45, stage.cos])
    across = np.cross(aim, camera)
    return aim, unit(across) if np.linalg.norm(across) > 0.2 else unit(np.cross(aim, [0.0, 1.0, 0.0]))


def draw_net(stage, start, aim, trail, full=False, tail=5.0):
    aim, across = ring_axes(stage, aim)
    centre = start + aim * (NET_HANDLE + NET_RING)
    angles = np.linspace(0, 2 * np.pi, 20)
    ring = [centre + aim * np.cos(angle) * NET_RING + across * np.sin(angle) * NET_RING for angle in angles]
    deep = unit(trail) * (NET_BAG + (1.5 if full else 0.0))
    bottom = [centre + deep + (point - centre) * (0.62 if full else 0.34) for point in ring]
    bag = np.zeros(stage.px.shape, bool)
    for index in range(len(ring) - 1):
        bag |= polygon(stage, [ring[index], ring[index + 1], bottom[index + 1], bottom[index]])
    bag |= polygon(stage, bottom)
    columns, rows = stage.px.astype(int), stage.py.astype(int)
    mesh = (columns + rows) % 3 == 0                                   # les mailles, en biais : on voit à travers
    paint(stage, bag & (mesh | ((columns - rows) % 3 == 0)), "linen", -0.18)
    if full:                                                            # la prise, une masse sombre au fond de la poche
        lump = stage.ellipsoid(centre + deep * 0.9, 3.0, 2.4)
        stage.fill((lump[0] & bag, lump[1]), "boat_green", 0.0, line=False)
    paint(stage, polyline(stage, ring), "wood", 0.15)
    paint(stage, polyline(stage, [start - aim * tail, start + aim * NET_HANDLE], 2), "wood", 0.0)


def draw_sickle(stage, start, aim, across):
    aim = unit(aim)
    across = unit(np.asarray(across, float) - aim * (np.asarray(across, float) @ aim))
    paint(stage, polyline(stage, [start - aim * 1.5, start + aim * 4.0], 2), "work_brown", 0.1)
    heel = start + aim * 4.0
    arc = [heel + aim * (6.5 * np.sin(angle)) + across * (6.0 * (1 - np.cos(angle))) for angle in np.linspace(0, 2.5, 14)]
    paint(stage, polyline(stage, arc, 2), "slate", 0.1)
    paint(stage, polyline(stage, arc), "stone", 0.4)


def draw_tool(stage, rig, pose):
    start, aim = grip_point(rig), seen_aim(stage, pose)
    if pose.tool == "rod":
        draw_rod(stage, rig, pose)
    elif pose.tool == "net_butt":                                       # le manche devant, le filet derrière la main
        paint(stage, polyline(stage, [start, start + aim * 21], 2), "wood", 0.0)
        draw_net(stage, start + aim * 14, -aim, (0.0, -1.0, -0.3), tail=0.0)
    elif pose.tool == "sickle":
        draw_sickle(stage, start, aim, (-1.0, 0.1, 0.35))
    else:
        draw_net(stage, start, aim, pose.trail, pose.tool == "net_full")


def tool_depth(stage, rig, pose):
    """Où l'outil se peint : devant la tête s'il vient vers la caméra, derrière le corps s'il s'en éloigne."""
    start, aim = grip_point(rig), unit(pose.aim)
    middle = stage.toward(start + aim * (12.0 if pose.tool != "sickle" else 5.0))
    return 22.0 if middle > 1.0 else stage.toward(start) + (0.6 if middle > -2 else -4.0)
