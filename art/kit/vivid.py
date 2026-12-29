"""Le trait des bestioles de combat, pour les plantes (D53) : un cerne sombre autour de la silhouette, un trait intérieur
du côté de l'ombre, des aplats en tons francs (charter.VIVID), peu de feuilles mais larges et lisibles."""
import numpy as np
from .canvas import outline, shift
from .charter import VIVID
from .strokes import bezier, dome_normal, ellipse

LIME, GOLD = VIVID["lime"], VIVID["gold"]


def lay(canvas, foot, mask, ramp, value, normal=(0.0, 0.3, 0.95), line=True):
    """Pose une forme : son trait intérieur, du côté de l'ombre, sur ce qui est déjà peint, puis ses tons francs."""
    if line:
        rim = (shift(mask, 1, 0) | shift(mask, 0, 1)) & ~mask & (canvas.rgba[..., 3] > 0)
        canvas.paint(rim, ramp[0])
    level = np.clip(np.round(np.broadcast_to(value, mask.shape) * (len(ramp) - 1)), 0, len(ramp) - 1).astype(int)
    canvas.paint(mask, ramp[level], normal=np.asarray(normal), height=np.clip(foot - canvas.ys, 0, 255))


def ribbon(canvas, foot, start, bend, end, width, ramp, value=0.5, profile="leaf", line=True):
    """Une feuille le long d'une courbe : moitié éclairée, moitié à l'ombre, le pied sombre, la pointe claire."""
    points = bezier(start, bend, end, 70)
    along = np.linspace(0, 1, 70)
    if profile == "leaf":                                    # large au milieu, pointue aux deux bouts
        half = width / 2 * np.sin(np.pi * np.clip(along * 0.88 + 0.1, 0, 1)) ** 0.7
    elif profile == "sword":                                 # large au pied, pointue en haut
        half = width / 2 * np.clip((1 - along) * 3.2, 0, 1) ** 0.8
    else:
        half = np.full(70, width / 2)
    pad = half.max() + 2                                     # le calcul se fait dans la seule fenêtre de la feuille
    left, top = np.maximum(np.floor(points.min(0) - pad), 0).astype(int)
    right, bottom = np.maximum(np.ceil(points.max(0) + pad), 0).astype(int)
    window = (slice(top, bottom), slice(left, right))
    mask, light = np.zeros(canvas.xs.shape, bool), np.zeros(canvas.xs.shape)
    if mask[window].size == 0:
        return mask
    dx, dy = canvas.xs[window][..., None] + 0.5 - points[:, 0], canvas.ys[window][..., None] + 0.5 - points[:, 1]
    gap = np.hypot(dx, dy) - np.maximum(half, 0.5)
    near = gap.argmin(-1)
    mask[window] = np.take_along_axis(gap, near[..., None], -1)[..., 0] <= 0
    tangent = np.gradient(points, axis=0)[near]
    off_x, off_y = np.take_along_axis(dx, near[..., None], -1)[..., 0], np.take_along_axis(dy, near[..., None], -1)[..., 0]
    normal_x, normal_y = -tangent[..., 1], tangent[..., 0]
    flip = np.where(normal_x + normal_y > 0, -1, 1)          # la lumière vient du nord-ouest
    lit = (off_x * normal_x + off_y * normal_y) * flip > 0
    light[window] = value - 0.22 + 0.32 * along[near] + np.where(lit, 0.16, -0.08)
    lay(canvas, foot, mask, ramp, light, line=line)
    return mask


def blob(canvas, foot, x, y, rx, ry, ramp, value=0.55, angle=0.0, line=True, contrast=0.42):
    """Une forme ronde (pétale, fruit, pompon), éclairée en haut à gauche par paliers."""
    mask, major, minor = ellipse(canvas, x, y, rx, ry, angle)
    light = value - contrast * ((canvas.xs + 0.5 - x) / rx + (canvas.ys + 0.5 - y) / ry) / 1.6
    lay(canvas, foot, mask, ramp, light, dome_normal(major, minor), line)
    return mask


def stem(canvas, foot, points, ramp=LIME, width=1.6, value=0.55):
    for start, end in zip(points, points[1:]):
        ribbon(canvas, foot, start, ((start[0] + end[0]) / 2, (start[1] + end[1]) / 2), end, width, ramp, value, "stem")


def bloom(canvas, foot, x, y, radius, count, ramp, heart, turn=-np.pi / 2, squash=0.85, fat=0.62, core=0.34):
    """Une fleur ouverte : ses pétales, et son cœur."""
    for index in np.argsort(-np.sin(turn + np.arange(count) * 2 * np.pi / count))[::-1]:
        angle = turn + index * 2 * np.pi / count
        px, py = x + np.cos(angle) * radius * 0.58, y + np.sin(angle) * radius * 0.58 * squash
        blob(canvas, foot, px, py, radius * 0.55, radius * fat * 0.62, ramp, 0.72 - 0.1 * np.sin(angle), angle, line=False, contrast=0.2)
    if heart is not None:
        blob(canvas, foot, x, y, radius * core, radius * core, heart, 0.6, line=False)


def close(canvas, foot, x=16, rx=11, ry=2.4, water=False):
    """Le cerne de la silhouette, puis l'ombre au sol (ou le rond d'eau)."""
    outline(canvas, canvas.rgba[..., 3] > 0)
    ground, _, _ = ellipse(canvas, x, foot + 0.6, rx, ry)
    free = ground & (canvas.rgba[..., 3] == 0)
    canvas.rgba[free] = (18, 40, 58, 105) if not water else (190, 240, 240, 110)
