"""La finition d'un objet posé (lots 3 et 4, D15) : la lumière du jour chauffe le haut de l'objet, le reflet froid
du sol bleuit son bas, et le contact avec le sol le noircit sur quelques points (occlusion). Un dégradé de
température de couleur, technique de Sea of Stars (couleurs chatoyantes), jamais ses dessins.

À appeler avant le cerne (outline), qui doit rester sombre ; le relief (normales, hauteurs) n'est pas touché.
"""
import numpy as np

WARM = np.array([255.0, 214.0, 150.0])     # la lumière du jour, sur le haut des objets
COOL = np.array([52.0, 60.0, 124.0])       # le reflet du ciel et l'ombre du sol, sur leur bas


def finish(canvas, foot, warmth=0.08, coolness=0.14, contact=4):
    """Le dégradé chaud en haut, froid en bas, et le noir de contact sur `contact` points au-dessus du pied."""
    opaque = canvas.rgba[..., 3] > 0
    if not opaque.any():
        return
    top = canvas.ys[opaque].min()
    rise = np.clip((foot - canvas.ys) / max(foot - top, 1), 0, 1)               # 0 au pied, 1 au sommet
    rgb = canvas.rgba[..., :3].astype(float)
    rgb += (WARM - rgb) * (warmth * rise)[..., None] + (COOL - rgb) * (coolness * (1 - rise) ** 2)[..., None]
    near = np.clip(1 - (foot - canvas.ys) / contact, 0, 1) * (canvas.ys <= foot)
    rgb *= (1 - 0.2 * near)[..., None]
    canvas.rgba[opaque, :3] = np.round(np.clip(rgb[opaque], 0, 255)).astype(np.uint8)
