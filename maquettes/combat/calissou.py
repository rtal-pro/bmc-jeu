"""Calissou, la bestiole de feu du Minot (planche « Le Minot, le rival »), dessiné pour la maquette de combat en
64 × 64 points, tourné vers la gauche, ancrage (32, 58) comme les bestioles des archives. Provisoire : une archive de
dessinateur le remplacera."""
import math
import numpy as np

N = 64
Y, X = np.mgrid[0:N, 0:N].astype(float) + 0.5
hexa = lambda colours: [tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) for c in colours.split()]
ORANGE = hexa("8a2a1e c4441c ee7422 ffa03a ffcb63")
BELLY = hexa("b8691f e8a336 ffd35c ffeb95")
RED = hexa("6b1424 a82028 dc3a2c ff6a3c")
MOUTH = hexa("4a0f22 7a1a2c")
FIRE = hexa("d8341c ff7a1c ffc22e fff3a0")
CLAW = hexa("d8c0a0 fff6df")
OUTLINE = (52, 14, 28)


class Sheet:
    def __init__(self):
        self.rgba = np.zeros((N, N, 4), np.uint8)

    def fill(self, mask, light, ramp, line=True):
        if line:                                                 # le trait intérieur, là où la partie passe devant
            around = np.zeros_like(mask)
            around[1:] |= mask[:-1]; around[:-1] |= mask[1:]; around[:, 1:] |= mask[:, :-1]; around[:, :-1] |= mask[:, 1:]
            edge = around & ~mask & (self.rgba[..., 3] > 0)
            self.rgba[edge, :3] = (self.rgba[edge, :3] * 0.5 + np.array(ramp[0]) * 0.32).astype(np.uint8)
        index = np.clip((light * len(ramp)).astype(int), 0, len(ramp) - 1)
        self.rgba[mask, :3] = np.array(ramp)[index][mask]
        self.rgba[mask, 3] = 255

    def ball(self, cx, cy, rx, ry, ramp, turn=0.0, line=True, clip=None):
        c, s = math.cos(turn), math.sin(turn)
        u, v = ((X - cx) * c + (Y - cy) * s) / rx, (-(X - cx) * s + (Y - cy) * c) / ry
        r = u * u + v * v
        z = np.sqrt(np.clip(1 - r, 0, 1))
        nx, ny = u * c - v * s, u * s + v * c
        mask = r <= 1
        if clip is not None:
            mask &= clip
        self.fill(mask, np.clip(0.44 - 0.34 * nx - 0.5 * ny + 0.16 * z, 0, 0.999), ramp, line)

    def tube(self, points, radii, ramp, line=True):
        best, light = np.full((N, N), 9.0), np.zeros((N, N))
        for (ax, ay), (bx, by), ra, rb in zip(points, points[1:], radii, radii[1:]):
            for t in np.linspace(0, 1, 24):
                cx, cy, r = ax + (bx - ax) * t, ay + (by - ay) * t, ra + (rb - ra) * t
                d = np.hypot(X - cx, Y - cy) / max(r, 0.4)
                closer = d < best
                best = np.where(closer, d, best)
                light = np.where(closer, 0.5 - 0.3 * (X - cx) / max(r, 0.4) - 0.42 * (Y - cy) / max(r, 0.4), light)
        self.fill(best <= 1, np.clip(light, 0, 0.999), ramp, line)

    def polygon(self, points, ramp, light=0.6, line=True):
        inside = np.zeros((N, N), bool)
        for (ax, ay), (bx, by) in zip(points, points[1:] + points[:1]):
            crosses = (ay > Y) != (by > Y)
            with np.errstate(divide="ignore", invalid="ignore"):
                inside ^= crosses & (X < (bx - ax) * (Y - ay) / (by - ay) + ax)
        top, bottom = min(p[1] for p in points), max(p[1] for p in points)
        self.fill(inside, np.clip(light + 0.45 * (bottom - Y) / max(bottom - top, 1) - 0.25, 0, 0.999), ramp, line)

    def dots(self, points, colour):
        for x, y in points:
            if 0 <= int(x) < N and 0 <= int(y) < N:
                self.rgba[int(y), int(x)] = (*colour, 255)

    def finish(self):
        solid = self.rgba[..., 3] > 0
        around = np.zeros_like(solid)
        around[1:] |= solid[:-1]; around[:-1] |= solid[1:]; around[:, 1:] |= solid[:, :-1]; around[:, :-1] |= solid[:, 1:]
        self.rgba[around & ~solid] = (*OUTLINE, 255)
        return self.rgba


def flame(sheet, x, y, size, phase):
    sway = math.sin(phase) * 1.6
    for scale, first in ((1.0, 0), (0.66, 1), (0.36, 2)):
        r, h = 5.2 * size * scale, 13 * size * scale
        tip = (x + sway * scale, y - h + math.cos(phase * 2) * 1.2)
        side = 1.5 * math.sin(phase * 1.7)
        points = [(x - r, y - 1), (x - r * 0.9, y - h * 0.45 + side), (x - r * 0.35, y - h * 0.4), tip,
                  (x + r * 0.45, y - h * 0.38), (x + r * 0.95, y - h * 0.55 - side), (x + r, y - 1), (x + r * 0.5, y + r * 0.6), (x - r * 0.5, y + r * 0.6)]
        sheet.polygon(points, FIRE[first:first + 1], line=False)


def draw(breath=0.0, lean=0.0, jaw=0.35, phase=0.0, eyes="open", arm=0.0, tail=0.0):
    """breath : la respiration (points) ; lean : la tête et le buste vers l'avant ; jaw : la gueule, de 0 à 1."""
    s = Sheet()
    hx, hy = 25 - lean, 23 + breath + abs(lean) * 0.25
    bx, by = 37 - lean * 0.45, 42 + breath * 0.5
    # la queue, sa flamme
    tip = (57 + tail, 33 + breath)
    flame(s, tip[0], tip[1] - 1, 1.0, phase)
    s.tube([(42, 51), (51, 54), (58, 48), tip], [6, 5, 3.6, 2.2], ORANGE)
    s.dots([(52, 51), (53, 51), (57, 45), (57, 44)], RED[1])
    # la crête : de la tête au bas du dos
    for x, y, w, h, a in ((hx - 3, hy - 9, 4, 9, 0.1), (hx + 4, hy - 8, 4.5, 11, 0.55), (hx + 10, hy - 3, 4.5, 10, 1.0),
                          (bx + 8, by - 9, 4, 8, 1.15), (bx + 11, by - 1, 3.6, 7, 1.35)):
        dx, dy = math.sin(a), -math.cos(a)
        s.polygon([(x + dy * w * 0.8 - dx * 4, y - dx * w * 0.8 - dy * 4), (x + dx * h, y + dy * h), (x - dy * w * 0.8 - dx * 4, y + dx * w * 0.8 - dy * 4)], RED, 0.7)
    # la patte et le bras du fond
    s.ball(29, 55, 5, 2.8, ORANGE)
    s.tube([(bx - 7, by - 4), (bx - 13 - arm, by - 3 - arm * 0.5)], [3, 2.4], ORANGE[:4])
    # le corps, le ventre
    s.ball(bx, by, 11, 13.2, ORANGE)
    s.ball(bx - 4.5, by + 1.5, 7, 10.5, BELLY, line=False, clip=np.hypot((X - bx) / 10.2, (Y - by) / 12.4) < 1)
    for row in (-4, 0, 4, 8):
        s.dots([(bx - 9 + i, by + row) for i in range(1, 8)], BELLY[1])
    # la cuisse, le pied, les griffes
    s.ball(43, 50, 6.4, 6.6, ORANGE)
    s.ball(39, 56, 6.4, 2.8, ORANGE)
    for x in (24.5, 27, 33.5, 36):
        s.dots([(x, 56), (x, 57)], CLAW[1])
    s.dots([(bx + 6, by - 6), (bx + 7, by - 6), (bx + 7, by - 5), (bx + 8, by), (bx + 8, by + 1), (45, 48), (46, 48), (46, 49)], RED[2])
    # le bras de devant
    hand = (bx - 10 - arm * 1.5, by + 2 - arm * 1.6)
    s.tube([(bx + 1, by - 4), (bx - 4, by + 2), hand], [3.8, 3.2, 2.8], ORANGE)
    s.dots([(hand[0] - 3, hand[1] - 1), (hand[0] - 3, hand[1] + 1), (hand[0] - 2, hand[1] + 3)], CLAW[1])
    # la gueule : le fond, la mâchoire, puis le crâne et le museau par-dessus
    drop = 2.5 + jaw * 6
    s.ball(hx - 6, hy + 8, 9.5, 3 + drop * 0.7, MOUTH)
    s.ball(hx - 5, hy + 7 + drop, 8.6, 3, BELLY)
    if jaw > 0.25:
        s.ball(hx - 6, hy + 5.4 + drop, 4.4, 1.6, RED[2:3], line=False)
        s.dots([(hx - 12, hy + 5 + drop), (hx - 12, hy + 4 + drop), (hx - 9, hy + 4.6 + drop)], CLAW[1])
    s.ball(hx + 2, hy, 13.4, 11, ORANGE)
    s.ball(hx - 8, hy + 4, 8.4, 5, ORANGE)
    s.ball(hx + 7, hy + 7, 5, 3.6, ORANGE[1:4], line=False)
    s.dots([(hx - 15, hy + 9), (hx - 15, hy + 10), (hx - 11, hy + 9), (hx - 11, hy + 10), (hx - 6, hy + 9), (hx - 6, hy + 8.5)], CLAW[1])
    s.dots([(hx - 14, hy + 2), (hx - 11, hy + 1.5)], RED[0])
    s.dots([(hx + 7, hy - 5), (hx + 8, hy - 5), (hx + 8, hy - 4), (hx + 10, hy - 1), (hx + 11, hy - 1), (hx + 10, hy)], RED[2])
    # l'œil et le sourcil froncé
    if eyes == "open":
        s.ball(hx - 2, hy - 2, 4.4, 4.8, [(255, 250, 235)])
        s.ball(hx - 3.2, hy - 1.4, 2.4, 3.2, [(40, 14, 36)], line=False)
        s.dots([(hx - 4, hy - 3), (hx - 3, hy - 3)], (255, 255, 255))
        s.dots([(hx - 3, hy + 1)], (232, 120, 40))
        for i in range(10):
            s.dots([(hx - 7 + i, hy - 4.6 - i * 0.42 + 1), (hx - 7 + i, hy - 5.6 - i * 0.42 + 1)], RED[0])
    elif eyes == "blink":
        s.dots([(hx - 6 + i, hy - 1) for i in range(8)], RED[0])
    else:                                                        # touché : l'œil plissé
        for i in range(4):
            s.dots([(hx - 5 + i, hy - 4 + i), (hx - 5 + i, hy + 3 - i), (hx - 4 + i, hy - 4 + i), (hx - 4 + i, hy + 3 - i)], RED[0])
    return s.finish()


def frames():
    idle = [draw(breath=round(0.7 - 0.7 * math.cos(i * math.pi / 4)), phase=i * math.pi / 2.0, eyes="blink" if i == 5 else "open",
                 tail=math.sin(i * math.pi / 4)) for i in range(8)]
    attack = [draw(lean=-3, jaw=0.1, phase=0.6, arm=-1), draw(lean=-4, breath=1, jaw=0.0, phase=2, arm=-2),
              draw(lean=6, jaw=1, phase=3.5, arm=4), draw(lean=4, jaw=0.8, phase=5, arm=3)]
    hurt = [draw(lean=-4, jaw=0.7, phase=1, eyes="hurt", arm=1), draw(lean=-2, jaw=0.4, phase=3, eyes="hurt")]
    return {"idle": idle, "attack": attack, "hurt": hurt}
