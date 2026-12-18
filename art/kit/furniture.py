"""Les outils des meubles peints (lot 4, D15) : des volumes vus de trois quarts — un dessus éclairé, une façade
tournée vers le sud — et les petits objets qu'on pose dessus (bocaux, bouteilles, boîtes, livres, assiettes, sacs).

Le bois mêle deux essences (chêne et bois clair) dont le grain suit la planche : c'est ce qui donne ses nuances
à un meuble (charte : au moins 60 couleurs par élément). La lumière vient du nord-ouest (charte) : un dessus est
plus clair qu'une façade, la gauche plus claire que la droite.
"""
import numpy as np
from kit.canvas import noise_2d, to_ramp, to_ramps
from kit.charter import RAMPS
from kit.house_parts import FACADE_NORMAL, UP, box, dot

WOODS = ("oak", "wood")          # les deux essences du bois des meubles


def standing(canvas, foot):
    """La hauteur au-dessus du sol d'une face qui se dresse depuis la ligne de pied."""
    return np.clip(foot - canvas.ys, 0, 255)


def wood(canvas, mask, value, seed, normal, height, along_x=True, ramps=WOODS, hue=0.45):
    """Du bois : un grain allongé dans le sens de la planche, deux essences mêlées pour les nuances."""
    grain = noise_2d(canvas, 8, 1.5, seed) if along_x else noise_2d(canvas, 1.5, 8, seed)
    fine = noise_2d(canvas, 1, 1, seed + 1)
    shades = value + 0.18 * (grain - 0.5) + 0.05 * (fine - 0.5)
    canvas.paint(mask, to_ramps(shades, [RAMPS[name] for name in ramps], hue + 0.3 * (grain - 0.5), steps=4, substeps=5),
                 normal=normal, height=height)


def block(canvas, x0, top, x1, foot, depth, seed, ramps=WOODS, hue=0.45, front=0.45, lid=0.74, panels=0):
    """Un meuble en caisse : son dessus (sur `depth` points) puis sa façade jusqu'au pied, partagée en `panels`
    panneaux moulurés. Rend le masque du meuble."""
    top_face = box(canvas, x0, top, x1, top + depth - 1)
    front_face = box(canvas, x0, top + depth, x1, foot)
    across = (canvas.xs - x0) / max(x1 - x0, 1)
    wood(canvas, top_face, lid - 0.12 * across, seed, UP, foot - top, True, ramps, hue)
    wood(canvas, front_face, front - 0.14 * across, seed + 7, FACADE_NORMAL, standing(canvas, foot), True, ramps, hue)
    canvas.paint(box(canvas, x0, top, x1, top), to_ramp(0.95 - 0.2 * across, RAMPS[ramps[0]]))            # l'arête au jour
    canvas.paint(box(canvas, x0, top + depth, x1, top + depth), to_ramp(0.2 - 0.1 * across, RAMPS[ramps[0]]))  # l'ombre sous le plateau
    if panels:
        width = (x1 - x0 - 2) / panels
        for panel in range(panels):
            left, right = round(x0 + 2 + panel * width), round(x0 + (panel + 1) * width) - 1
            inner = box(canvas, left + 1, top + depth + 3, right - 1, foot - 3)
            canvas.paint(box(canvas, left, top + depth + 2, right, top + depth + 2) & ~inner, to_ramp(0.25 - 0.1 * across, RAMPS[ramps[0]]))
            canvas.paint(box(canvas, left, foot - 2, right, foot - 2), to_ramp(0.8 - 0.2 * across, RAMPS[ramps[0]]))
            canvas.paint(box(canvas, right, top + depth + 2, right, foot - 2), to_ramp(0.72, RAMPS[ramps[0]]))
            canvas.paint(box(canvas, left, top + depth + 2, left, foot - 2), to_ramp(0.22, RAMPS[ramps[0]]))
    return top_face | front_face


def legs(canvas, positions, top, foot, seed, width=2):
    """Des pieds de bois carrés, chacun éclairé à gauche."""
    mask = np.zeros(canvas.rgba.shape[:2], bool)
    for left in positions:
        leg = box(canvas, left, top, left + width - 1, foot)
        wood(canvas, leg, 0.42 - 0.2 * (canvas.xs - left) / max(width - 1, 1), seed + left, FACADE_NORMAL, standing(canvas, foot), False)
        mask |= leg
    return mask


def jar(canvas, centre, bottom, half_width, height, contents, foot):
    """Un bocal de verre : son contenu coloré, son reflet, son couvercle de fer."""
    body = box(canvas, centre - half_width, bottom - height + 2, centre + half_width - 1, bottom)
    across = (canvas.xs + 0.5 - centre) / max(half_width, 1)
    canvas.paint(body, to_ramp(0.72 - 0.4 * (across + 1) / 2 - 0.1 * (noise_2d(canvas, 1, 1, centre) > 0.6), RAMPS[contents]),
                 normal=FACADE_NORMAL, height=standing(canvas, foot))
    canvas.paint(body & (np.abs(across + 0.5) < 0.3) & (canvas.ys < bottom - 1), RAMPS["glass"][-1])        # le reflet
    lid = box(canvas, centre - half_width, bottom - height, centre + half_width - 1, bottom - height + 1)
    canvas.paint(lid, to_ramp(0.75 - 0.5 * (across + 1) / 2, RAMPS["iron"]), normal=UP, height=foot - bottom + height)
    return body | lid


def bottle(canvas, centre, bottom, height, ramp, foot):
    """Une bouteille : une panse, un col, un bouchon, un reflet."""
    across = (canvas.xs + 0.5 - centre) / 2
    belly = box(canvas, centre - 2, bottom - height + 4, centre + 1, bottom)
    neck = box(canvas, centre - 1, bottom - height + 1, centre, bottom - height + 3)
    canvas.paint(belly | neck, to_ramp(0.7 - 0.45 * (across + 1) / 2, RAMPS[ramp]), normal=FACADE_NORMAL, height=standing(canvas, foot))
    canvas.paint(box(canvas, centre - 1, bottom - height, centre, bottom - height), RAMPS["oak"][3])
    canvas.paint(box(canvas, centre - 2, bottom - height + 5, centre - 2, bottom - 2), RAMPS["glass"][-1])
    return belly | neck | box(canvas, centre - 1, bottom - height, centre, bottom - height)


def tin(canvas, centre, bottom, half_width, height, label, foot):
    """Une boîte de fer-blanc à étiquette de couleur."""
    body = box(canvas, centre - half_width, bottom - height, centre + half_width - 1, bottom)
    across = (canvas.xs + 0.5 - centre) / max(half_width, 1)
    canvas.paint(body, to_ramp(0.8 - 0.5 * (across + 1) / 2, RAMPS["slate"]), normal=FACADE_NORMAL, height=standing(canvas, foot))
    band = body & (canvas.ys >= bottom - height + 2) & (canvas.ys <= bottom - 2)
    canvas.paint(band, to_ramp(0.75 - 0.45 * (across + 1) / 2, RAMPS[label]))
    canvas.paint(box(canvas, centre - half_width, bottom - height, centre + half_width - 1, bottom - height), RAMPS["slate"][-1])
    return body


def books(canvas, x0, x1, bottom, height, seed, foot):
    """Une rangée de livres de hauteurs et de couleurs différentes, dos éclairés à gauche."""
    rng = np.random.default_rng(seed)
    covers = ("shutter_red", "shutter_blue", "shutter_green", "oak", "wash_ochre", "brick")
    mask = np.zeros(canvas.rgba.shape[:2], bool)
    left = x0
    while left < x1 - 1:
        width = int(rng.integers(2, 4))
        tall = height - int(rng.integers(0, 4))
        spine = box(canvas, left, bottom - tall + 1, min(left + width - 1, x1), bottom)
        ramp = RAMPS[covers[int(rng.integers(len(covers)))]]
        canvas.paint(spine, to_ramp(0.62 - 0.3 * (canvas.xs - left) / max(width - 1, 1), ramp), normal=FACADE_NORMAL, height=standing(canvas, foot))
        canvas.paint(spine & (canvas.ys == bottom - tall + 3), RAMPS["trefoil"][1])                       # le titre doré
        mask |= spine
        left += width
    return mask


def plate(canvas, centre_x, centre_y, radius, rim_ramp, foot):
    """Une assiette dressée debout : un disque de faïence blanche, son marli de couleur, son creux."""
    distance = np.hypot(canvas.xs + 0.5 - centre_x, canvas.ys + 0.5 - centre_y) / radius
    disc = distance < 1
    canvas.paint(disc, to_ramp(0.92 - 0.3 * (canvas.xs + 0.5 - centre_x) / radius - 0.25 * (distance < 0.55), RAMPS["whitewash"]),
                 normal=FACADE_NORMAL, height=standing(canvas, foot))
    canvas.paint(disc & (distance > 0.72) & (distance < 0.88), to_ramp(0.6 - 0.2 * (canvas.xs + 0.5 - centre_x) / radius, RAMPS[rim_ramp]))
    return disc


def sack(canvas, centre, foot, half_width, height, seed):
    """Un sac de toile de jute, ventru, noué en haut ; la trame se devine."""
    rise = np.clip((foot - canvas.ys) / height, 0, 1)
    bulge = half_width * (0.75 + 0.35 * np.sin(np.pi * np.clip(rise * 1.1, 0, 1)) - 0.45 * (rise > 0.85))
    across = (canvas.xs + 0.5 - centre) / np.maximum(bulge, 1)
    body = (np.abs(across) <= 1) & (canvas.ys <= foot) & (canvas.ys >= foot - height)
    weave = 0.08 * (((canvas.xs + canvas.ys) % 2) - 0.5) + 0.08 * (noise_2d(canvas, 2, 2, seed) - 0.5)
    canvas.paint(body, to_ramps(0.72 - 0.38 * (across + 1) / 2 + weave - 0.12 * (rise < 0.12), [RAMPS["straw"], RAMPS["sand"]], 0.4, steps=4, substeps=5),
                 normal=np.stack([across, np.full_like(across, 0.6), np.full_like(across, 0.5)], -1), height=standing(canvas, foot))
    tie = body & (rise > 0.8) & (rise < 0.87)
    canvas.paint(tie, RAMPS["oak"][1])
    return body


def glow(canvas, centre_x, centre_y, radius, strength=1.0):
    """Une flamme ou une lumière dans l'image : un cœur blanc-jaune, puis l'or, puis l'orangé, sans relief."""
    distance = np.hypot(canvas.xs + 0.5 - centre_x, (canvas.ys + 0.5 - centre_y) * 1.2) / radius
    core = distance < 1
    canvas.paint(core, to_ramp(strength * (1.05 - distance), RAMPS["lamp"]))
    return core


__all__ = ["WOODS", "standing", "wood", "block", "legs", "jar", "bottle", "tin", "books", "plate", "sack", "glow", "box", "dot"]
