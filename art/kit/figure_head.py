"""La tête des personnages peints (D16) : le visage, les cheveux, la barbe, les yeux, les chapeaux, et le liseré de
lumière froide sur le bord à contre-jour ; la lumière d'une normale, que le corps partage (art/kit/figure.py). Sorti
de figure.py au lot 9 (D35), sans rien changer à une image, pour que les habits neufs y trouvent leur place.
"""
import numpy as np
from .canvas import grow
from .charter import LIGHT, RAMPS
from .figure_hoodie import bucket_crown, plaster, tousled

RIM = np.array([176.0, 204.0, 255.0])


def lighting(normal):
    """La lumière d'une normale, de 0 à un peu plus de 1 : diffuse enveloppante (le volume ne tombe jamais au noir) et
    un peu de lumière renvoyée par le sol sous les formes."""
    unit = normal / np.maximum(np.linalg.norm(normal, axis=-1, keepdims=True), 1e-6)
    wrapped = np.clip((unit @ LIGHT + 0.42) / 1.42, 0, 1)
    return 0.06 + 0.9 * wrapped + 0.1 * np.clip(unit[..., 1], 0, 1)


def head(stage, body, outfit, centre, pose):
    radius_x = stage.side_width(body.head_rx, body.head_rx * 0.95)
    face = stage.ellipsoid(centre, radius_x, body.head_ry)
    stage.fill(face, outfit.skin, 0.04)
    lateral, up, forward = stage.to_body(face[1])
    sides = (np.abs(lateral) > 0.72) & (up > -0.3) & (forward < -0.05)    # derrière l'oreille, pas sur la joue
    nape = -0.95 if outfit.hair_style == "long" else -0.62                   # les cheveux courts s'arrêtent à la nuque
    hair = face[0] & ((up > 0.22) | ((forward < -0.25) & (up > nape)) | sides)
    fringe = face[0] & (forward > 0) & (up > 0.05 + 0.12 * np.abs(np.sin(lateral * 9.0)))
    hair_mask = hair | fringe
    if outfit.hair_style == "long":
        hair_mask |= face[0] & (forward < 0.1) & (np.abs(lateral) > 0.5)
    strands = lighting(face[1]) + 0.07 * np.sin(lateral * 22 + up * 5) + 0.18 * np.clip(lighting(face[1]) - 0.75, 0, 1)
    stage.fill((hair_mask, face[1]), outfit.hair, value=strands, line=False)
    if outfit.hair_style == "tousled":
        tousled(stage, body, centre, outfit.hair)
    if outfit.hair_style in ("bun", "long"):
        back = centre + [0.0, -body.head_ry * 0.1 if outfit.hair_style == "bun" else -body.head_ry * 0.7, -body.head_rx * 0.85]
        size = 3.8 if outfit.hair_style == "bun" else 4.4
        lock = stage.ellipsoid(back, size, size * (1.0 if outfit.hair_style == "bun" else 1.5))
        if stage.toward(back) < stage.toward(centre):
            lock = (lock[0] & ~face[0], lock[1])
        stage.fill(lock, outfit.hair)
    if outfit.beard:
        # Le menton et la mâchoire, les favoris sur les côtés, la moustache sous le nez : les joues restent nues.
        chin = (up < -0.5 + 0.22 * np.abs(lateral)) & (forward > -0.35)
        sideburns = (np.abs(lateral) > 0.62) & (up < 0.1) & (forward > -0.3) & (forward < 0.2)    # devant l'oreille
        moustache = (forward > 0.55) & (up > -0.47) & (up < -0.3) & (np.abs(lateral) < 0.38)
        beard = face[0] & (chin | sideburns | moustache) & ~(hair & (forward < -0.18))
        if outfit.beard_style == "moustache":           # la moustache seule, plus fournie (lot 9)
            beard = face[0] & (forward > 0.45) & (up > -0.52) & (up < -0.26) & (np.abs(lateral) < 0.52)
        stage.fill((beard, face[1]), outfit.beard, value=lighting(face[1]) + 0.06 * np.sin(lateral * 18), line=False)
    features(stage, body, outfit, centre, pose)


def features(stage, body, outfit, centre, pose):
    """Les yeux, les joues, la bouche, le nez de profil, l'oreille."""
    hx, hy, _ = stage.project(centre)
    radius_x = stage.side_width(body.head_rx, body.head_rx * 0.95)
    eye_ramp = RAMPS[outfit.eyes]
    for yaw in (0.55, -0.55):
        offset, facing = stage.surface(yaw)
        if facing <= 0.3:
            continue
        x, y = hx + offset * radius_x * 0.78, hy + 1.2
        if pose.blink:
            stage.dot(x, y + 1, eye_ramp[0], 2, 1)
        else:
            stage.dot(x, y, eye_ramp[0], 2, 3)
            stage.dot(x, y + 1, eye_ramp[2], 2, 1)
            stage.dot(x - 0.5 + (0.5 if offset > 0 else 0), y - 1, (255, 252, 240), 1, 1)
        cheek_x = hx + offset * radius_x * 0.86
        if facing > 0.5 and not outfit.beard:
            blush = RAMPS["blush"][1]
            left, top = int(round(cheek_x - 1)), int(round(y + 3))
            stage.canvas.rgba[top, left:left + 2, :3] = np.round(stage.canvas.rgba[top, left:left + 2, :3] * 0.5 + blush * 0.5)
    if outfit.plaster:
        plaster(stage, body, centre)
    offset, facing = stage.surface(0.0)
    if facing > 0.7 and not outfit.beard:
        stage.dot(hx, hy + 5.2, RAMPS[outfit.skin][1], 2, 1)
    if abs(offset) > 0.9:                                                  # de profil : le nez, l'oreille
        stage.dot(hx + offset * (radius_x + 0.6), hy + 2.2, RAMPS[outfit.skin][3], 2, 2)
        ear_x = hx - offset * radius_x * 0.15
        stage.dot(ear_x, hy + 1.5, RAMPS[outfit.skin][3], 2, 3)
        stage.dot(ear_x, hy + 1.5, RAMPS[outfit.skin][2], 1, 1)


def hat(stage, body, outfit, centre):
    if outfit.hat == "none":
        return
    rx, ry = body.head_rx, body.head_ry
    brim_level = centre + [0.0, ry * 0.62, 0.0]
    shapes = {                                     # (rayon du bord, allongement vers l'arrière, calotte rx, ry, hauteur)
        "souwester": (rx * 1.12, 3.0, rx * 0.84, ry * 0.56, ry * 0.3),
        "bucket": (rx * 1.16, 0.0, rx * 0.92, ry * 0.72, ry * 0.24),      # le bob : une calotte haute, un bord court (D40)
        "straw": (rx * 1.45, 0.0, rx * 0.76, ry * 0.5, ry * 0.28),
        "felt": (rx * 1.2, 0.0, rx * 0.8, ry * 0.68, ry * 0.42),
        "cap": (0.0, 0.0, rx * 0.95, ry * 0.62, ry * 0.12),
        "beanie": (0.0, 0.0, rx * 1.0, ry * 0.74, ry * 0.18),
        "kepi": (0.0, 0.0, rx * 0.88, ry * 0.78, ry * 0.5),          # lot 9 : le képi des gardes, à visière
        "beret": (0.0, 0.0, rx * 1.12, ry * 0.42, ry * 0.2),         # le béret, large et plat
        "toque": (0.0, 0.0, rx * 0.8, ry * 1.0, ry * 0.85),          # la toque du boulanger, haute et blanche
    }
    brim, back, crown_rx, crown_ry, crown_up = shapes[outfit.hat]
    if outfit.hat == "bucket":                                             # porté un peu haut : les mèches passent dessous
        brim_level = brim_level + [0.0, 1.2, 0.0]
    if outfit.hat in ("cap", "kepi"):                                     # la visière, devant
        visor_centre = brim_level + [0.0, -0.6, rx * 0.75]
        visor = stage.disc(visor_centre, rx * 0.62)
        stage.fill(visor, outfit.hat_ramp, -0.12)
    if brim:
        under = stage.disc(brim_level + [0.0, -0.9, 0.0], brim, back)
        stage.fill(under, outfit.hat_ramp, -0.3)
        if outfit.hat == "bucket":                                       # le liseré blanc du bord
            stage.fill(stage.disc(brim_level + [0.0, -0.9, 0.0], brim, back), outfit.band, value=np.full(stage.px.shape, 0.86), line=False)
            brim_level = brim_level + [0.0, 1.1, 0.0]
        stage.fill(stage.disc(brim_level, brim, back), outfit.hat_ramp, value=0.62 + 0.08 * ((stage.px.astype(int) + stage.py.astype(int)) % 2 if outfit.hat == "straw" else 0))
    crown_centre = brim_level + [0.0, crown_up, -0.4]
    crown = stage.ellipsoid(crown_centre, stage.side_width(crown_rx, crown_rx * 0.95), crown_ry)
    _, bottom_y, _ = stage.project(brim_level)
    crown = (crown[0] & (stage.py <= bottom_y + 0.5), crown[1])
    if outfit.hat == "kepi":                                               # le dessus plat
        _, top_y, _ = stage.project(crown_centre + [0.0, crown_ry * 0.72, 0.0])
        crown = (crown[0] & (stage.py >= top_y), crown[1])
    if outfit.hat == "toque":                                              # le haut bouffant
        puff = stage.ellipsoid(crown_centre + [0.0, crown_ry * 0.75, 0.0], stage.side_width(crown_rx * 1.2, crown_rx * 1.15), crown_ry * 0.45)
        stage.fill(puff, outfit.hat_ramp, 0.06)
    if outfit.hat == "bucket":
        crown_mask, crown_normal, seam = bucket_crown(stage, brim_level, rx * 0.78, rx * 0.97, ry * 0.96)
        stage.fill((crown_mask, crown_normal), outfit.hat_ramp)
        stage.fill((seam, crown_normal), outfit.hat_ramp, -0.16, line=False)
        return
    stage.fill(crown, outfit.hat_ramp)
    if outfit.hat == "beret":                                              # la queue sur le dessus
        _, top_y, _ = stage.project(crown_centre + [0.0, crown_ry, 0.0])
        tail_x, _, _ = stage.project(crown_centre)
        stage.dot(tail_x, top_y - 1, RAMPS[outfit.hat_ramp][1], 1, 2)
    if outfit.hat == "beanie":                                             # le revers tricoté, en côtes
        cuff = crown[0] & (stage.py > bottom_y - 3.2)
        ribs = (stage.px.astype(int) % 2) * 0.1
        stage.fill((cuff, crown[1]), outfit.hat_ramp, -0.12 - ribs, line=False)
        stage.fill((cuff & ~grow(cuff & ~(stage.py > bottom_y - 3.0)) & (stage.py <= bottom_y - 2.6), crown[1]), outfit.hat_ramp, -0.3, line=False)
    if outfit.band and outfit.hat != "bucket":
        band = crown[0] & (stage.py > bottom_y - 2.2)
        stage.fill((band, crown[1]), outfit.band, line=False)


def rim_light(stage):
    """Le liseré de lumière froide (le ciel derrière) sur le bord du personnage qui tourne le dos au soleil."""
    figure = stage.figure
    edge = figure & grow(~figure)
    away = (stage.canvas.normal @ LIGHT) < -0.05
    lit = edge & away
    rgb = stage.canvas.rgba[..., :3].astype(float)
    rgb[lit] += (RIM - rgb[lit]) * 0.32
    stage.canvas.rgba[lit, :3] = np.round(np.clip(rgb[lit], 0, 255)).astype(np.uint8)
