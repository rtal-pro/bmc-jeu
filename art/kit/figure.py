"""Les personnages peints (D16) : un corps de volumes simples (capsules, ellipsoïdes) posé sur un squelette en trois
dimensions, vu de face (s), de dos (n) et des deux côtés (e, o) par la même projection, et peint comme le reste du
jeu : la lumière de la charte sur chaque volume, des rampes qui tirent vers le violet dans l'ombre et vers le chaud
dans la lumière, un trait intérieur là où une partie passe devant une autre, un liseré de lumière froide sur le bord
à contre-jour, le cerne autour du tout.

Le repère du personnage : `lateral` vers sa droite, `up` vers le haut, `forward` vers l'avant, en points, le sol à 0.
Une case vaut 32 points (la charte) ; la vue du jeu est de trois quarts : un point qui vient vers la caméra descend
de DEPTH_SLOPE à l'écran. Les poses viennent de art/kit/gait.py, les tenues de art/pieces/characters.py.
"""
import math
from dataclasses import dataclass
from typing import Optional
import numpy as np
from .canvas import grow, outline, to_ramp
from .charter import LIGHT, RAMPS
from .finish import finish

DEPTH_SLOPE = 0.42
CAMERA_YAW = {"s": 0.0, "e": math.pi / 2, "n": math.pi, "o": -math.pi / 2}   # où est la caméra, vue du personnage
ANKLE = 2.2                       # la cheville au-dessus du sol
INNER_LINE = 0.6                  # le trait intérieur entre deux matières : la couleur de devant, assombrie
SEAM_LINE = 0.78                  # entre deux parties de la même étoffe (la manche sur le ciré), plus léger
GLOSSY = {"oilskin": 0.55, "rubber": 0.45}     # les matières qui brillent, et de combien
HALFWAY = (LIGHT + [0.0, 0.0, 1.0]) / np.linalg.norm(LIGHT + [0.0, 0.0, 1.0])
RIM = np.array([176.0, 204.0, 255.0])
CONTACT = np.array([24, 28, 52])  # l'ombre de contact sous les pieds (strokes.contact_shadow)
BRIM_SLOPE = 0.3                  # un bord de chapeau se voit plus de face que le sol, sans quoi il cache les yeux


@dataclass(frozen=True)
class Body:
    """Les mesures d'un corps debout, en points."""
    hip: float                    # hauteur du bassin
    shoulder: float               # hauteur des épaules
    head: float                   # hauteur du centre de la tête
    head_rx: float
    head_ry: float
    hip_half: float = 3.0
    shoulder_half: float = 6.4
    chest_half: float = 7.0       # demi-largeur du buste, de face
    chest_depth: float = 4.8      # demi-épaisseur du buste, de profil
    waist_half: float = 6.4
    leg: float = 2.5              # rayon de la cuisse
    arm: float = 2.0              # rayon du bras
    arm_length: float = 10.5
    hand: float = 1.9
    stoop: float = 0.0            # un vieux : la tête et les épaules avancent


@dataclass(frozen=True)
class Outfit:
    """Ce que porte un personnage : des noms de rampes de la charte et des formes."""
    top: str                      # le vêtement du haut, manches comprises
    bottom: str                   # le pantalon (ou la jupe)
    hat: str                      # souwester, cap, felt, beanie, straw, none
    hat_ramp: str
    skin: str = "skin"
    hair: str = "hair_brown"
    hair_style: str = "short"     # short, bun, long
    beard: Optional[str] = None   # la rampe de la barbe
    hem: float = -3.0             # le bas du haut, en points sous le bassin (une veste longue descend plus bas)
    skirt: bool = False
    apron: Optional[str] = None
    shoes: str = "rubber"
    tall_boots: bool = False
    band: Optional[str] = None    # le ruban du chapeau
    buttons: bool = True
    pack: bool = False
    rod: bool = False


def lighting(normal):
    """La lumière d'une normale, de 0 à un peu plus de 1 : diffuse enveloppante (le volume ne tombe jamais au noir) et
    un peu de lumière renvoyée par le sol sous les formes."""
    unit = normal / np.maximum(np.linalg.norm(normal, axis=-1, keepdims=True), 1e-6)
    wrapped = np.clip((unit @ LIGHT + 0.42) / 1.42, 0, 1)
    return 0.06 + 0.9 * wrapped + 0.1 * np.clip(unit[..., 1], 0, 1)


def bend(root, tip, upper, lower, toward):
    """Le genou ou le coude : l'articulation de deux os de longueurs `upper` et `lower` entre root et tip, pliée du
    côté `toward`. Trop loin, le bout est ramené à portée (le membre se tend)."""
    root, tip, toward = (np.asarray(value, float) for value in (root, tip, toward))
    reach = tip - root
    distance = max(np.linalg.norm(reach), 1e-6)
    if distance > upper + lower - 0.05:
        tip = root + reach / distance * (upper + lower - 0.05)
        reach, distance = tip - root, upper + lower - 0.05
    along = reach / distance
    middle = (upper * upper - lower * lower + distance * distance) / (2 * distance)
    rise = math.sqrt(max(upper * upper - middle * middle, 0.0))
    side = toward - along * (toward @ along)
    side = side / max(np.linalg.norm(side), 1e-6)
    return root + along * middle + side * rise, tip


class Rig:
    """Les articulations d'un corps dans une pose, dans le repère du personnage."""

    def __init__(self, body, pose):
        squash, lean = pose.squash, pose.lean
        self.pelvis = np.array([0.0, body.hip + pose.bob - squash * 0.6, lean * 0.25])
        self.chest = np.array([0.0, body.shoulder + pose.bob - squash + pose.breath * 0.6, lean + body.stoop * 0.5])
        self.head = np.array([0.0, body.head + pose.bob - squash * 1.1 + pose.breath * 0.8 + pose.head_lag,
                              lean * 1.1 + body.stoop + pose.head_tilt])
        thigh = (body.hip - ANKLE) / 2 + 0.35
        self.legs, self.arms = [], []
        for index, sign in enumerate((1.0, -1.0)):                        # le côté droit, puis le gauche
            hip = self.pelvis + [sign * body.hip_half, -0.6, 0.0]
            forward, lift = pose.feet[index]
            foot = np.array([sign * (body.hip_half + 0.3 + pose.spread), lift + ANKLE, forward])
            knee, foot = bend(hip, foot, thigh, thigh, [sign * 0.15, 0.0, 1.0])
            self.legs.append((hip, knee, foot))
            shoulder = self.chest + [sign * body.shoulder_half, -1.4, 0.0]
            forward, rise = pose.hands[index]
            spread = -sign * (body.shoulder_half - 1.6) if pose.fishing else sign * 1.7
            hand = shoulder + [spread, -body.arm_length * (1 - 0.35 * pose.elbow) + rise, forward]
            upper = body.arm_length * 0.52
            elbow, hand = bend(shoulder, hand, upper, body.arm_length - upper + 0.4, [sign * 0.5, 0.0, -1.0])
            self.arms.append((shoulder, elbow, hand))


class Stage:
    """La toile vue d'une direction : la projection, les volumes, et leur peinture."""

    def __init__(self, canvas, view, centre_x, foot_y):
        self.canvas, self.view, self.centre_x, self.foot_y = canvas, view, centre_x, foot_y
        yaw = CAMERA_YAW[view]
        self.cos, self.sin = math.cos(yaw), math.sin(yaw)
        self.px, self.py = canvas.xs + 0.5, canvas.ys + 0.5
        self.figure = np.zeros(canvas.xs.shape, bool)
        self.material = np.full(canvas.xs.shape, "", dtype=object)    # la rampe peinte en chaque point

    def project(self, point):
        """(x, y) à l'écran, et la profondeur : de combien le point vient vers la caméra."""
        lateral, up, forward = point
        right = -lateral * self.cos + forward * self.sin
        toward = forward * self.cos + lateral * self.sin
        return self.centre_x + right, self.foot_y - up + toward * DEPTH_SLOPE, toward

    def toward(self, point):
        return self.project(point)[2]

    def surface(self, yaw):
        """Où se voit un point de la surface d'un volume rond, à `yaw` de l'avant vers la droite du personnage :
        (décalage à l'écran, de -1 à 1, et cosinus de face : positif s'il regarde la caméra)."""
        relative = yaw - math.atan2(self.sin, self.cos)
        return -math.sin(relative), math.cos(relative)

    def to_body(self, normal):
        """Une normale de l'écran dans le repère du personnage : (lateral, up, forward)."""
        nx, ny, nz = normal[..., 0], normal[..., 1], normal[..., 2]
        return -nx * self.cos + nz * self.sin, -ny, nx * self.sin + nz * self.cos

    def side_width(self, front, side):
        """La demi-largeur à l'écran d'un volume large de `front` de face et de `side` de profil."""
        return math.hypot(front * self.cos, side * self.sin)

    # Les volumes : chacun rend (masque, normale).
    def capsule(self, start, end, radius_start, radius_end):
        ax, ay, _ = self.project(start)
        bx, by, _ = self.project(end)
        vx, vy = bx - ax, by - ay
        along = np.clip(((self.px - ax) * vx + (self.py - ay) * vy) / max(vx * vx + vy * vy, 1e-6), 0, 1)
        radius = radius_start + (radius_end - radius_start) * along
        dx, dy = (self.px - ax - vx * along) / radius, (self.py - ay - vy * along) / radius
        squared = dx * dx + dy * dy
        return squared <= 1, np.stack([dx, dy, np.sqrt(np.clip(1 - squared, 0, 1))], -1)

    def ellipsoid(self, centre, radius_x, radius_y):
        cx, cy, _ = self.project(centre)
        dx, dy = (self.px - cx) / radius_x, (self.py - cy) / radius_y
        squared = dx * dx + dy * dy
        return squared <= 1, np.stack([dx, dy, np.sqrt(np.clip(1 - squared, 0, 1))], -1)

    def disc(self, centre, radius, back=0.0):
        """Un disque à plat (le bord d'un chapeau), vu de trois quarts ; `back` l'allonge vers l'arrière."""
        cx, cy, _ = self.project(np.asarray(centre) + [0.0, 0.0, -back / 2])
        radius_x, radius_y = radius + back / 2 * abs(self.sin), (radius + back / 2 * abs(self.cos)) * BRIM_SLOPE
        dx, dy = (self.px - cx) / radius_x, (self.py - cy) / radius_y
        squared = dx * dx + dy * dy
        normal = np.stack([dx * 0.35, np.full(dx.shape, -1.0), np.full(dx.shape, 0.55)], -1)
        return squared <= 1, normal

    def union(self, shapes):
        """Plusieurs volumes en un seul (un bras, une jambe) : là où ils se chevauchent, la surface la plus proche."""
        mask = np.zeros(self.px.shape, bool)
        normal = np.zeros(self.px.shape + (3,))
        best = np.full(self.px.shape, -1.0)
        for shape_mask, shape_normal in shapes:
            closer = shape_mask & (shape_normal[..., 2] > best)
            normal[closer], best[closer] = shape_normal[closer], shape_normal[closer][..., 2]
            mask |= shape_mask
        return mask, normal

    def trunk(self, bottom, top, half_bottom, half_top, depth_bottom, flare=0.0):
        """Le buste (ou une jupe) : un cylindre aplati qui s'évase vers le bas, les épaules arrondies, l'ourlet courbé
        par la vue de trois quarts."""
        bx, by, _ = self.project(bottom)
        tx, ty, _ = self.project(top)
        along = (by - self.py) / max(by - ty, 1e-6)                         # 0 à l'ourlet, 1 aux épaules
        centre = bx + (tx - bx) * np.clip(along, 0, 1)
        half = half_bottom + flare + (half_top - half_bottom - flare) * np.clip(along, 0, 1) ** 0.8
        shoulder = np.clip((along - 0.72) / 0.28, 0, 1)
        half = half * (1 - shoulder ** 3) ** (1 / 3)
        across = (self.px - centre) / np.maximum(half, 0.5)
        hem = depth_bottom * DEPTH_SLOPE * np.sqrt(np.clip(1 - across * across, 0, 1))
        mask = (np.abs(across) <= 1) & (along <= 1) & (self.py <= by + hem)
        ny = -0.6 * shoulder + 0.25 * np.clip(0.2 - along, 0, 1) / 0.2
        nz = np.sqrt(np.clip(1 - across * across * 0.85 - ny * ny, 0.04, 1))
        return mask, np.stack([across * 0.92, ny, nz], -1)

    # La peinture.
    def fill(self, shape, ramp, shift=0.0, line=True, value=None):
        """Peint un volume avec une rampe de la charte, sa lumière décalée de `shift` ; trace le trait intérieur là
        où il passe devant ce qui est déjà peint."""
        mask, normal = shape
        mask = mask & (self.py < self.foot_y + 2)
        if not mask.any():
            return
        lit = (lighting(normal) if value is None else value) + shift
        if ramp in GLOSSY:                                               # le reflet du soleil sur le ciré, le caoutchouc
            unit = normal / np.maximum(np.linalg.norm(normal, axis=-1, keepdims=True), 1e-6)
            lit = lit + GLOSSY[ramp] * np.clip(unit @ HALFWAY, 0, 1) ** 18
        before = self.canvas.rgba[..., 3] > 0
        under = self.material.copy()
        height = np.clip(self.foot_y - self.py, 0, 255)
        self.canvas.paint(mask, to_ramp(lit, RAMPS[ramp]), normal=normal, height=height)
        self.figure |= mask
        self.material[mask] = ramp
        if line:
            edge = mask & grow(~mask) & before
            factor = np.where(under[edge] == ramp, SEAM_LINE, INNER_LINE)[:, None]
            self.canvas.rgba[edge, :3] = np.round(self.canvas.rgba[edge, :3] * factor).astype(np.uint8)

    def dot(self, x, y, colour, width=1, height=1):
        """Quelques points d'une couleur (un œil, un bouton), sans relief à eux."""
        left, top = int(round(x - width / 2)), int(round(y - height / 2))
        rows = slice(max(top, 0), max(top + height, 0))
        cols = slice(max(left, 0), max(left + width, 0))
        self.canvas.rgba[rows, cols, :3] = colour
        self.canvas.rgba[rows, cols, 3] = 255
        self.figure[rows, cols] = True


def paint_figure(canvas, body, outfit, pose, view, centre_x, foot_y, rod_tip=None):
    """Peint un personnage dans une pose, vu de `view`, les pieds en (centre_x, foot_y)."""
    stage, rig = Stage(canvas, view, centre_x, foot_y), Rig(body, pose)
    parts = []                                                            # (profondeur, ordre, dessin)

    def add(depth, draw):
        parts.append((depth, len(parts), draw))

    side_view = view in ("e", "o")
    for hip, knee, foot in rig.legs:
        far = stage.toward(hip) < -0.5
        add(-3.0 + stage.toward(hip) * 0.3, lambda hip=hip, knee=knee, foot=foot, far=far: legs(stage, body, outfit, hip, knee, foot, far))
    add(0.0, lambda: torso(stage, body, outfit, rig, pose))
    for shoulder, elbow, hand in rig.arms:
        depth = (stage.toward(shoulder) + stage.toward(hand)) / 2
        far = side_view and stage.toward(shoulder) < 0
        bias = 1.5 if not side_view else 0.0
        add(depth + bias, lambda shoulder=shoulder, elbow=elbow, hand=hand, far=far: arm(stage, body, outfit, shoulder, elbow, hand, far))
    if outfit.pack:
        pack_centre = rig.chest + [0.0, -6.0 + pose.pack_lag * 0.6, -(body.chest_depth + 2.6)]
        add(stage.toward(pack_centre), lambda: backpack(stage, body, outfit, pack_centre))
    if outfit.rod:
        if pose.fishing:
            hands = (rig.arms[0][2] + rig.arms[1][2]) / 2
            add(stage.toward(hands) + 0.5, lambda: held_rod(stage, hands, rod_tip))
        else:
            start = rig.chest + [4.5, -13.0, -(body.chest_depth + 2.5)]
            end = rig.chest + [-7.0, 19.0 + pose.pack_lag, -(body.chest_depth + 9.0)]
            depth = stage.toward((start + end) / 2)
            add(20.5 if depth > 0 else depth, lambda: carried_rod(stage, start, end))     # de dos, devant la tête
    add(20.0, lambda: head(stage, body, outfit, rig.head, pose))
    add(21.0, lambda: hat(stage, body, outfit, rig.head + [0.0, pose.hat_lag, 0.0]))
    for _, _, draw in sorted(parts, key=lambda part: (part[0], part[1])):
        draw()
    rim_light(stage)
    finish(canvas, foot_y, warmth=0.06, coolness=0.1, contact=3)
    outline(canvas, stage.figure)
    if not pose.airborne:
        shadow = ((stage.px - centre_x) / (body.hip_half + 4.5)) ** 2 + ((stage.py - foot_y - 0.5) / 2.2) ** 2 <= 1
        free = shadow & (canvas.rgba[..., 3] == 0)
        canvas.rgba[free, :3], canvas.rgba[free, 3] = CONTACT, 70


def legs(stage, body, outfit, hip, knee, foot, far):
    shift = -0.12 if far else 0.0
    trouser = stage.union([stage.capsule(hip, knee, body.leg, body.leg * 0.9), stage.capsule(knee, foot, body.leg * 0.9, body.leg * 0.8)])
    stage.fill(trouser, outfit.bottom, shift)
    toe = foot + [0.0, -ANKLE + 1.1, 2.0]
    boot = [stage.capsule(foot + [0.0, -0.6, -0.4], toe, body.leg * 0.95, body.leg * 0.85)]
    if outfit.tall_boots:
        boot.append(stage.capsule(foot, foot + (knee - foot) * 0.55, body.leg * 1.05, body.leg * 1.05))
    stage.fill(stage.union(boot), outfit.shoes, shift)


def torso(stage, body, outfit, rig, pose):
    hem_point = rig.pelvis + [0.0, outfit.hem, 0.0]
    neck = rig.chest + [0.0, 0.8, 0.0]
    half_bottom = stage.side_width(body.waist_half, body.chest_depth * 0.95)
    half_top = stage.side_width(body.chest_half, body.chest_depth)
    flare = 2.2 if outfit.skirt else 0.6
    coat = stage.trunk(hem_point, neck, half_bottom, half_top, body.chest_depth, flare)
    stage.fill(coat, outfit.top)
    if outfit.skirt:
        skirt_top = rig.pelvis + [0.0, 1.5, 0.0]
        skirt = stage.trunk(rig.pelvis + [0.0, -body.hip * 0.55, 0.0], skirt_top, half_bottom + 1.0, half_bottom, body.chest_depth, 2.6)
        stage.fill(skirt, outfit.bottom)
    facing = stage.surface(0.0)
    if outfit.apron and facing[1] > 0.5:
        apron = stage.trunk(rig.pelvis + [0.0, -body.hip * 0.5, body.chest_depth], rig.chest + [0.0, -0.5, body.chest_depth],
                            half_bottom * 0.78, half_top * 0.62, 1.0, 0.6)
        stage.fill(apron, outfit.apron, 0.05)
        _, waist_y, _ = stage.project(rig.pelvis + [0.0, 3.0, body.chest_depth])
        tie = apron[0] & (np.abs(stage.py - waist_y) < 0.6)                  # le cordon noué à la taille
        stage.fill((tie, apron[1]), outfit.apron, -0.25, line=False)
    # le col, rabattu autour du cou
    collar = stage.ellipsoid(rig.chest + [0.0, 0.9, 0.0], stage.side_width(4.6, 3.6), 1.9)
    stage.fill(collar, outfit.top, -0.08)
    x, _, _ = stage.project(rig.chest)
    if outfit.buttons and facing[1] > 0.7:
        for drop in (3.5, 6.5, 9.5):
            _, y, _ = stage.project(rig.chest + [0.0, -drop, body.chest_depth])
            if coat[0][int(y), int(x)]:
                stage.dot(x, y, RAMPS[outfit.top][1], 2, 1)
                stage.dot(x - 0.5, y - 1, RAMPS[outfit.top][-1], 1, 1)
    if outfit.pack and facing[1] > 0.5:                                    # les bretelles du sac, sur le devant
        for sign in (1.0, -1.0):
            strap = stage.capsule(rig.chest + [sign * 3.8, -0.2, body.chest_depth * 0.6], rig.chest + [sign * 3.6, -5.5, body.chest_depth], 0.7, 0.7)
            stage.fill((strap[0] & coat[0], strap[1]), "pack_red", -0.12, line=False)


def arm(stage, body, outfit, shoulder, elbow, hand, far):
    shift = -0.14 if far else 0.0
    sleeve = stage.union([stage.capsule(shoulder, elbow, body.arm * 1.05, body.arm), stage.capsule(elbow, hand, body.arm, body.arm * 0.85)])
    stage.fill(sleeve, outfit.top, shift - 0.09)
    cuff = stage.capsule(elbow + (hand - elbow) * 0.72, hand, body.arm * 1.02, body.arm * 0.9)
    stage.fill((cuff[0] & sleeve[0], cuff[1]), outfit.top, shift - 0.16, line=False)
    stage.fill(stage.ellipsoid(hand + [0.0, -0.6, 0.0], body.hand, body.hand), outfit.skin, shift)


def backpack(stage, body, outfit, centre):
    half = stage.side_width(5.4, 3.0)
    stage.fill(stage.ellipsoid(centre, half, 6.0), "pack_red")
    flap = stage.ellipsoid(centre + [0.0, 3.2, 0.4], half * 0.92, 3.0)
    stage.fill(flap, "pack_red", -0.1)
    roll = stage.capsule(centre + [-4.6, 5.6, 0.0], centre + [4.6, 5.6, 0.0], 1.7, 1.7)    # la couverture roulée
    stage.fill(roll, "work_brown", 0.05)


def pixel_line(stage, start_xy, end_xy):
    """Un trait d'un point de large, un point par pas sur l'axe le plus long : une diagonale nette, sans escalier
    irrégulier (ce que donnerait une capsule plus fine qu'un point)."""
    (x0, y0), (x1, y1) = start_xy, end_xy
    steps = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    mask = np.zeros(stage.px.shape, bool)
    for fraction in np.linspace(0, 1, steps):
        x, y = int(np.floor(x0 + (x1 - x0) * fraction)), int(np.floor(y0 + (y1 - y0) * fraction))
        if 0 <= y < mask.shape[0] and 0 <= x < mask.shape[1]:
            mask[y, x] = True
    return mask


def rod_shape(stage, start_xy, end_xy):
    mask = pixel_line(stage, start_xy, end_xy)
    normal = np.broadcast_to(np.array([-0.4, -0.5, 0.8]), mask.shape + (3,)).copy()
    return mask, normal


def carried_rod(stage, start, end):
    sx, sy, _ = stage.project(start)
    ex, ey, _ = stage.project(end)
    stage.fill(rod_shape(stage, (sx, sy), (ex, ey)), "straw", -0.05, line=False)
    stage.fill(stage.ellipsoid(end + [0.0, -1.5, 0.0], 1.4, 1.4), "pack_red", 0.1)


def held_rod(stage, hands, tip):
    """La canne tenue devant : des mains jusqu'au bout que le moteur prolonge par le fil (ROD_TIPS)."""
    hx, hy, _ = stage.project(hands)
    tx, ty = stage.centre_x + tip[0] * 32, stage.foot_y + tip[1] * 32
    stage.fill(rod_shape(stage, (hx, hy), (tx, ty)), "straw", -0.05, line=False)
    grip = rod_shape(stage, (hx, hy), (hx + (tx - hx) * 0.18, hy + (ty - hy) * 0.18))
    stage.fill(grip, "work_brown", 0.1, line=False)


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
        stage.fill((beard, face[1]), outfit.beard, value=lighting(face[1]) + 0.06 * np.sin(lateral * 18), line=False)
    features(stage, body, outfit, centre, pose)


def features(stage, body, outfit, centre, pose):
    """Les yeux, les joues, la bouche, le nez de profil, l'oreille."""
    hx, hy, _ = stage.project(centre)
    radius_x = stage.side_width(body.head_rx, body.head_rx * 0.95)
    eye_ramp = RAMPS["eye"]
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
        "straw": (rx * 1.45, 0.0, rx * 0.76, ry * 0.5, ry * 0.28),
        "felt": (rx * 1.2, 0.0, rx * 0.8, ry * 0.68, ry * 0.42),
        "cap": (0.0, 0.0, rx * 0.95, ry * 0.62, ry * 0.12),
        "beanie": (0.0, 0.0, rx * 1.0, ry * 0.74, ry * 0.18),
    }
    brim, back, crown_rx, crown_ry, crown_up = shapes[outfit.hat]
    if outfit.hat == "cap":                                                # la visière, devant
        visor_centre = brim_level + [0.0, -0.6, rx * 0.75]
        visor = stage.disc(visor_centre, rx * 0.62)
        stage.fill(visor, outfit.hat_ramp, -0.12)
    if brim:
        under = stage.disc(brim_level + [0.0, -0.9, 0.0], brim, back)
        stage.fill(under, outfit.hat_ramp, -0.3)
        stage.fill(stage.disc(brim_level, brim, back), outfit.hat_ramp, value=0.62 + 0.08 * ((stage.px.astype(int) + stage.py.astype(int)) % 2 if outfit.hat == "straw" else 0))
    crown_centre = brim_level + [0.0, crown_up, -0.4]
    crown = stage.ellipsoid(crown_centre, stage.side_width(crown_rx, crown_rx * 0.95), crown_ry)
    _, bottom_y, _ = stage.project(brim_level)
    crown = (crown[0] & (stage.py <= bottom_y + 0.5), crown[1])
    stage.fill(crown, outfit.hat_ramp)
    if outfit.hat == "beanie":                                             # le revers tricoté, en côtes
        cuff = crown[0] & (stage.py > bottom_y - 3.2)
        ribs = (stage.px.astype(int) % 2) * 0.1
        stage.fill((cuff, crown[1]), outfit.hat_ramp, -0.12 - ribs, line=False)
        stage.fill((cuff & ~grow(cuff & ~(stage.py > bottom_y - 3.0)) & (stage.py <= bottom_y - 2.6), crown[1]), outfit.hat_ramp, -0.3, line=False)
    if outfit.band:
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
