"""Les trois outils de capture (D71) : l'épuisette, le filet de pêche et la cage, redessinés en 64 × 64 pour le sac, l'épicerie, le
menu de capture et la carte. Chaque dessin remplace celui de ses écrans, sous le même nom (epu, fip, cag)."""
import io
import math

import numpy as np
from PIL import Image

SIZE, NIGHT = 64, (26, 17, 36)
WOOD = ((92, 45, 24), (146, 79, 36), (201, 122, 54), (243, 178, 92))
GOLD = ((132, 70, 20), (209, 130, 28), (250, 190, 52), (255, 240, 160))
STEEL = ((52, 66, 98), (104, 126, 160), (168, 192, 216), (240, 250, 255))
RED = ((116, 20, 36), (184, 34, 46), (232, 66, 62), (255, 150, 128))
CORD = ((150, 112, 72), (208, 172, 116), (244, 222, 170), (255, 250, 226))
YY, XX = np.mgrid[0:SIZE, 0:SIZE] + 0.5


class Sketch:
    def __init__(self):
        self.rgba = np.zeros((SIZE, SIZE, 4), np.uint8)

    def fill(self, mask, colour, alpha=255):
        self.rgba[mask] = (*colour, alpha)

    def edge(self, mask, width=1):
        """Le contour de nuit d'une forme, posé autour d'elle avant de la peindre."""
        grown = mask.copy()
        for _ in range(width):
            grown = grown | np.roll(grown, 1, 0) | np.roll(grown, -1, 0) | np.roll(grown, 1, 1) | np.roll(grown, -1, 1)
        self.fill(grown & ~mask, NIGHT)

    def tube(self, points, width, ramp, edge=1):
        """Un trait rond, éclairé d'en haut à gauche : quatre tons, du bord sombre au reflet."""
        best, side = np.full((SIZE, SIZE), 99.0), np.zeros((SIZE, SIZE))
        for (x0, y0), (x1, y1) in zip(points, points[1:]):
            dx, dy = x1 - x0, y1 - y0
            length = math.hypot(dx, dy) or 1
            along = np.clip(((XX - x0) * dx + (YY - y0) * dy) / length ** 2, 0, 1)
            ox, oy = XX - x0 - along * dx, YY - y0 - along * dy
            away = np.hypot(ox, oy)
            near = away < best
            best[near], side[near] = away[near], (-(ox + 1.3 * oy) / 1.64)[near]
        mask = best <= width / 2
        self.edge(mask, edge)
        level = np.digitize(side / (width / 2), (-0.45, 0.1, 0.62))
        for tone in range(4):
            self.fill(mask & (level == tone), ramp[tone])
        return mask

    def line(self, points, colour, within=None):
        for (x0, y0), (x1, y1) in zip(points, points[1:]):
            steps = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
            for step in range(steps + 1):
                x, y = int(x0 + (x1 - x0) * step / steps), int(y0 + (y1 - y0) * step / steps)
                if 0 <= x < SIZE and 0 <= y < SIZE and (within is None or within[y, x]):
                    self.rgba[y, x] = (*colour, 255)

    def ball(self, x, y, radius, ramp):
        away = np.hypot(XX - x, YY - y)
        mask = away <= radius
        self.edge(mask)
        light = np.hypot(XX - x + radius * 0.35, YY - y + radius * 0.4) / radius
        for tone, reach in enumerate((9, 1.05, 0.75, 0.34)):
            self.fill(mask & (light <= reach), ramp[tone])

    def png(self):
        out = io.BytesIO()
        Image.fromarray(self.rgba).save(out, "PNG")
        return out.getvalue()


def inside(points):
    """Les points d'un polygone."""
    mask = np.zeros((SIZE, SIZE), bool)
    for (x0, y0), (x1, y1) in zip(points, points[1:] + points[:1]):
        if y0 != y1:
            mask ^= ((YY < y0) != (YY < y1)) & (XX < x0 + (YY - y0) * (x1 - x0) / (y1 - y0))
    return mask


def ellipse(x, y, long, short, angle, start=0, end=360, steps=48):
    turn = math.radians(angle)
    made = []
    for step in range(steps + 1):
        theta = math.radians(start + (end - start) * step / steps)
        far, near = long * math.cos(theta), short * math.sin(theta)
        made.append((x + far * math.cos(turn) - near * math.sin(turn), y + far * math.sin(turn) + near * math.cos(turn)))
    return made


def landing_net():
    """L'épuisette : un manche de bois à poignée rouge, un cercle doré, et une vraie poche de corde qui pend."""
    art, cx, cy = Sketch(), 39, 17
    rim = ellipse(cx, cy, 19, 9.5, -24)
    left, right = min(rim), max(rim)

    def pocket(across, down):                          # across : −1 à 1 d'un bord à l'autre ; down : 0 au cercle, 1 au fond
        wide = (1 - down ** 2.6) ** 0.5
        top = (left[0] + (right[0] - left[0]) * (across + 1) / 2, left[1] + (right[1] - left[1]) * (across + 1) / 2)
        middle = (cx + 3 * down, cy + 41 * down)
        return middle[0] + (top[0] - cx) * wide, middle[1] + (top[1] - cy) * (1 - down) + 7 * (1 - across ** 2) * (1 - down) ** 0.5 * (down > 0)
    outline = [pocket(-1, depth / 24) for depth in range(25)] + [pocket(1, depth / 24) for depth in range(24, -1, -1)]
    bag = inside(outline) | inside(rim)
    art.edge(bag, 2)
    art.fill(bag, (62, 92, 104))
    art.fill(bag & (XX < cx - 3 + (YY - cy) * 0.1), (84, 120, 128))
    art.fill(inside(rim), (38, 56, 74))
    for shift in range(-7, 8):
        for way in (1, -1):
            points = [(shift / 2.5 + way * depth / 13, depth / 20) for depth in range(21)]
            art.line([pocket(across, depth) for across, depth in points if abs(across) <= 1], CORD[2 if way == 1 else 1], bag & ~inside(rim))
    for rank in range(-4, 5):                             # la poche se voit aussi par l'ouverture
        art.line([(cx + rank * 5 - 6, cy - 12), (cx + rank * 5 + 6, cy + 12)], (84, 104, 116), inside(rim))
        art.line([(cx + rank * 5 + 6, cy - 12), (cx + rank * 5 - 6, cy + 12)], (84, 104, 116), inside(rim))
    art.tube([(5, 58), (22, 25 + 6)], 5.4, WOOD, 2)
    art.tube([(5, 58), (12, 46)], 6.6, RED, 2)
    art.tube([(20.5, 33.5), (22.5, 29)], 7, GOLD, 1)
    art.tube(rim, 4, GOLD, 1)
    art.ball(12.6, 45, 2.4, GOLD)
    return art.png()


def fishing_net():
    """Le filet de pêche : un épervier suspendu à son nœud, qui s'évase en plis jusqu'aux plombs, flotteurs rouges en haut."""
    art, cx, top, low = Sketch(), 32, 17, 51

    def cloth(across, down):
        wide = 4 + 23 * down ** 0.8
        return cx + across * wide, top + (low - top) * down + down * (3.5 * math.cos(across * math.pi / 2) + 2.2 * abs(math.sin(across * math.pi * 2.5)))
    hem = [cloth(across / 30, 1) for across in range(-30, 31)]
    skirt = inside([cloth(-1, depth / 20) for depth in range(20)] + hem + [cloth(1, depth / 20) for depth in range(19, -1, -1)])
    art.edge(skirt, 2)
    share = np.clip((YY - top) / (low - top), 0.02, 1)
    fold = np.cos((XX - cx) / (4 + 23 * share ** 0.8) * math.pi * 2.5)
    for reach, colour in ((-2, (22, 74, 98)), (-0.45, (30, 104, 128)), (0.45, (48, 142, 160))):
        art.fill(skirt & (fold > reach), colour)
    for shift in range(-7, 8):
        for way in (1, -1):
            points = [(shift / 3 + way * depth / 18, depth / 24) for depth in range(25)]
            art.line([cloth(across, depth) for across, depth in points if abs(across) <= 1], CORD[3 if way == 1 else 2], skirt)
    art.tube(hem, 2.6, CORD, 1)
    for rank in range(7):
        x, y = cloth(-1 + rank / 3, 1)
        art.ball(x, y + 2, 3.1, STEEL)
    art.tube(ellipse(cx, 8, 5.5, 4.5, 0), 3, CORD, 1)
    art.tube([(cx - 5, 15), (cx + 5, 15)], 5, RED, 1)
    for side in (-1, 1):
        x, y = cloth(side * 0.98, 0.36)
        art.ball(x, y, 4.6, RED)
        art.line([(x - 3, y + 1), (x + 3, y + 1)], (255, 248, 230))
        art.line([(x - 3, y + 2), (x + 2, y + 2)], (222, 206, 196))
    return art.png()


def cage():
    """La cage métallique : une caisse d'acier vue de trois quarts, sa trappe levée sur le devant, cadenas de laiton."""
    art = Sketch()
    left, right, top, low, dx, dy = 6, 43, 25, 56, 14, -10
    hull = inside([(left, top), (left + dx, top + dy), (right + dx, top + dy), (right + dx, low + dy), (right, low), (left, low)])
    art.edge(hull, 2)
    art.fill(hull, (28, 34, 60))
    art.fill(inside([(left, top), (left + dx, top + dy), (right + dx, top + dy), (right, top)]), (62, 80, 112))
    art.fill(inside([(right, top), (right + dx, top + dy), (right + dx, low + dy), (right, low)]), (20, 25, 46))
    art.fill(inside([(left, low), (left + dx, low + dy), (right + dx, low + dy), (right, low)]) & hull & (XX < right), (74, 56, 58))
    for rank in range(1, 4):                              # la grille du dessus
        art.line([(left + rank * 9.25, top), (left + rank * 9.25 + dx, top + dy)], STEEL[1])
    for rank in range(1, 3):                              # les barreaux du côté
        x, y = right + dx * rank / 3, dy * rank / 3
        art.tube([(x, top + y), (x, low + y)], 2.2, STEEL, 1)
    for rank in range(1, 5):                              # et ceux du devant
        x = left + rank * (right - left) / 5
        art.tube([(x, top), (x, low)], 3, STEEL, 1)
    frame = 4.4
    art.tube([(left + dx, top + dy), (right + dx, top + dy), (right + dx, low + dy)], frame - 0.6, STEEL, 1)
    art.tube([(right, low), (right + dx, low + dy)], frame, STEEL, 1)
    art.tube([(right, top), (right + dx, top + dy)], frame, STEEL, 1)
    art.tube([(left, top), (left + dx, top + dy)], frame, STEEL, 1)
    art.tube([(left, low), (left, top), (right, top), (right, low), (left, low)], frame, STEEL, 1)
    art.tube(ellipse(32, 12, 7, 6, 0, 180, 360), 3.4, GOLD, 1)
    for x, y in ((left, top), (right, top), (left, low), (right, low), (right + dx, top + dy), (right + dx, low + dy)):
        art.ball(x, y, 2.9, GOLD)
    art.tube(ellipse(24.5, 36, 4, 5, 0, 180, 360), 2.4, STEEL, 1)
    lock = (abs(XX - 24.5) <= 6.5) & (abs(YY - 41.5) <= 5.5)
    art.edge(lock, 1)
    art.fill(lock, GOLD[2])
    art.fill(lock & (YY < 38), GOLD[3])
    art.fill(lock & ((YY > 45) | (XX > 29)), GOLD[1])
    art.fill((np.hypot(XX - 24.5, YY - 41) <= 1.7) | ((abs(XX - 24.5) <= 0.9) & (YY > 41) & (YY < 45)), NIGHT)
    return art.png()


# le nom de l'image dans ses écrans → ses octets ; et le nom du même outil dans son menu de capture
DRAWN = {"epu": landing_net, "fip": fishing_net, "cag": cage}
IN_FIGHT = {"filet": "epu", "nasse": "fip", "cage": "cag"}
IN_WORLD = {"epuisette": "epu", "filet_peche": "fip", "cage_metallique": "cag"}


def picture(name):
    return DRAWN[name]()
