"""La tenue de Quinquin (D40), relevée sur les images de l'Histoire V05 : le sweat à capuche rouge (chevron blanc sur la
poitrine, deux bandes blanches par manche, cordons blancs, manches retroussées), le revers clair du jean, la semelle crème
des bottines, les mèches qui sortent du bob, le pansement sur la joue droite. Chaque fonction peint par-dessus une partie
déjà posée par art/kit/figure.py ou art/kit/figure_head.py.
"""
import numpy as np
from .charter import RAMPS

WHITE = "whitewash"
STRIPES = ((0.3, 0.56), (0.8, 1.06))          # les deux bandes d'une manche, en part de l'épaule au coude
ROLLED = 0.38                                 # où s'arrête la manche retroussée, en part du coude à la main

# Les mèches : où elles partent sur la tête (vers la droite, le haut, l'avant, en parts de la tête), où elles vont en points.
TUFTS = ((0.6, 0.42, 0.72, 0.6, -2.6), (0.1, 0.46, 0.9, 0.9, -2.4), (-0.42, 0.44, 0.82, -0.8, -2.6), (-0.8, 0.4, 0.5, -0.8, -3.0),
         (0.92, 0.1, -0.1, 2.0, -2.6), (-0.92, 0.1, -0.1, -2.0, -2.6), (0.8, -0.1, -0.5, 1.8, -2.4), (-0.8, -0.1, -0.5, -1.8, -2.4),
         (0.3, -0.2, -0.9, 0.6, -2.4), (-0.3, -0.2, -0.9, -0.6, -2.4))


def hood(stage, body, rig, ramp):
    """La capuche rabattue : un bourrelet derrière la nuque, qui déborde de chaque côté du cou."""
    centre = rig.chest + [0.0, 0.6, -body.chest_depth * 0.55]
    stage.fill(stage.ellipsoid(centre, stage.side_width(6.6, 4.4), 3.3), ramp, -0.06)
    if stage.toward([0.0, 0.0, 1.0]) < -0.5:                                # de dos : l'ouverture, en creux
        fold = stage.ellipsoid(centre + [0.0, 1.7, 0.0], 4.6, 1.5)
        stage.fill(fold, ramp, -0.34, line=False)


def chest_print(stage, body, rig, coat):
    """Le chevron blanc, pointe en bas, et les deux cordons de la capuche. Rien dans le dos."""
    mask, normal = coat
    lateral, _, forward = stage.to_body(normal)
    _, neck_y, _ = stage.project(rig.chest)
    drop = stage.py - neck_y
    chevron = mask & (forward > (0.12 if abs(stage.cos) > 0.5 else 0.55)) & (np.abs(drop - (9.6 - 5.6 * np.abs(lateral))) < 1.1)
    stage.fill((chevron, normal), WHITE, 0.06, line=False)
    if stage.toward([0.0, 0.0, 1.0]) < 0.5:
        return
    for side in (1.0, -1.0):
        x, y, _ = stage.project(rig.chest + [side * 1.7, -0.6, body.chest_depth])
        stage.dot(x, y + 0.5, RAMPS[WHITE][4], 1, 2)


def sleeve_stripes(stage, shoulder, elbow, sleeve, shift):
    ax, ay, _ = stage.project(shoulder)
    bx, by, _ = stage.project(elbow)
    vx, vy = bx - ax, by - ay
    along = ((stage.px - ax) * vx + (stage.py - ay) * vy) / max(vx * vx + vy * vy, 1e-6)
    for start, end in STRIPES:
        stage.fill((sleeve[0] & (along >= start) & (along < end), sleeve[1]), WHITE, shift, line=False)


def turn_up(stage, body, knee, foot, ramp, shift):
    """Le revers du jean, au-dessus de la bottine."""
    middle = foot + (knee - foot) * 0.42
    around = stage.capsule(foot, knee, body.leg * 1.08, body.leg * 1.08)
    _, middle_y, _ = stage.project(middle)
    stage.fill((around[0] & (np.abs(stage.py - middle_y) < 1.1), around[1]), ramp, shift)


def sole(stage, boot, ramp, shift):
    """La semelle : le dernier rang de points de la bottine."""
    below = np.zeros_like(boot[0])
    below[:-1] = boot[0][1:]
    stage.fill((boot[0] & ~below, boot[1]), ramp, shift, line=False)


def tousled(stage, body, centre, ramp):
    """Les mèches qui dépassent du bob, sur les tempes et la nuque."""
    for lateral, up, forward, out, down in TUFTS:
        root = centre + np.array([lateral * body.head_rx, up * body.head_ry, forward * body.head_rx])
        if stage.toward(root - centre) < -0.35 * body.head_rx:              # de l'autre côté de la tête
            continue
        stage.fill(stage.capsule(root, root + [out, down, 0.0], 1.7, 0.6), ramp, 0.04, line=False)


def plaster(stage, body, centre):
    """Le pansement de la joue droite."""
    offset, facing = stage.surface(0.8)
    if facing < 0.3:
        return
    x, y, _ = stage.project(centre)
    x += offset * stage.side_width(body.head_rx, body.head_rx * 0.95) * 0.8
    stage.dot(x, y + 4.0, RAMPS["plaster"][1], 3, 2)
    stage.dot(x, y + 3.5, RAMPS["plaster"][2], 1, 1)
    stage.dot(x + 1, y + 4.5, RAMPS["plaster"][0], 1, 1)


def bucket_crown(stage, centre, half_top, half_bottom, height):
    """La calotte du bob : des flancs presque droits, un dessus à peine bombé, et la couture qui en fait le tour."""
    middle, base, _ = stage.project(centre)
    along = (base - stage.py) / height                                     # 0 au bord, 1 au sommet
    half = half_bottom + (half_top - half_bottom) * np.clip(along, 0, 1)
    across = (stage.px - middle) / half
    top = 1.0 - 0.3 * np.clip(np.abs(across), 0, 1) ** 2.4
    mask = (np.abs(across) <= 1) & (along <= top) & (along >= -0.12)
    rise = np.clip((along - 0.62) / 0.38, 0, 1)
    normal = np.stack([across * 0.9, -0.25 - 0.75 * rise, np.sqrt(np.clip(1 - across * across * 0.8, 0.05, 1))], -1)
    seam = mask & (np.abs(along - 0.72 * top) * height < 0.5)
    return mask, normal, seam
