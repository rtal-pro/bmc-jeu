"""Des traits et des formes pour les petites pièces peintes (brins d'herbe, tiges, algues, rames, coquillages) :
des masques numpy, à peindre ensuite avec canvas.paint. Communs aux jeux de tuiles (D15)."""
import numpy as np


def bezier(start, control, end, count=48):
    """Les points d'une courbe de Bézier quadratique, de start à end, tirée vers control."""
    fraction = np.linspace(0, 1, count)[:, None]
    start, control, end = (np.asarray(point, float) for point in (start, control, end))
    return (1 - fraction) ** 2 * start + 2 * (1 - fraction) * fraction * control + fraction ** 2 * end


def segment(start, end, count=24):
    """Les points d'un segment droit, de start à end : un trait (stroke) pose un disque par point, deux points ne
    feraient que deux taches."""
    start, end = np.asarray(start, float), np.asarray(end, float)
    return bezier(start, (start + end) / 2, end, count)


def stroke(canvas, points, width_start, width_end=None):
    """Un trait épais le long d'une suite de points : (masque, fraction) où fraction va de 0 (début) à 1 (fin) au point le plus
    proche du trait. La largeur passe de width_start à width_end (un brin s'affine vers sa pointe)."""
    width_end = width_start if width_end is None else width_end
    mask = np.zeros(canvas.xs.shape, bool)
    along = np.zeros(canvas.xs.shape)
    best = np.full(canvas.xs.shape, np.inf)
    count = len(points)
    for index, (x, y) in enumerate(points):
        fraction = index / max(count - 1, 1)
        radius = (width_start + (width_end - width_start) * fraction) / 2
        distance = (canvas.xs + 0.5 - x) ** 2 + (canvas.ys + 0.5 - y) ** 2
        inside = distance <= max(radius, 0.5) ** 2
        closer = inside & (distance < best)
        along[closer], best[closer] = fraction, distance[closer]
        mask |= inside
    return mask, along


def ellipse(canvas, centre_x, centre_y, radius_x, radius_y, angle=0.0):
    """Une ellipse pleine, tournée de `angle` (radians) : (masque, major, minor) où major, minor sont les coordonnées du point
    dans l'ellipse, de -1 à 1 le long de chaque axe."""
    dx, dy = canvas.xs + 0.5 - centre_x, canvas.ys + 0.5 - centre_y
    cos, sin = np.cos(angle), np.sin(angle)
    major = (dx * cos + dy * sin) / radius_x
    minor = (-dx * sin + dy * cos) / radius_y
    return major * major + minor * minor <= 1, major, minor


def dome_normal(major, minor):
    """La normale d'un petit dôme (un caillou, un coquillage bombé) aux coordonnées major, minor de son ellipse."""
    z = np.sqrt(np.clip(1 - major * major - minor * minor, 0.05, 1))
    normal = np.stack([major, minor, z * 1.4], -1)
    return normal / np.linalg.norm(normal, axis=-1, keepdims=True)


def contact_shadow(canvas, mask, alpha=90, colour=(24, 28, 52)):
    """L'ombre douce d'un petit objet posé au sol, là où rien n'est encore peint."""
    free = mask & (canvas.rgba[..., 3] == 0)
    canvas.rgba[free, :3] = colour
    canvas.rgba[free, 3] = alpha
