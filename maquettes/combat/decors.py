"""Les fonds de combat : un par lieu et par moment du jour, composés avec les pièces du jeu (art/out). Le sol est le
vrai sol du lieu, couché en perspective ; l'horizon porte ses maisons, ses arbres, son moulin.
Chaque fond fait 480 × 340 points, l'horizon à la rangée 140 : la page le cadre selon l'écran."""
import json
import pathlib
import numpy as np
from PIL import Image

OUT = pathlib.Path(__file__).resolve().parents[2] / "art/out"
INDEX = {entry["nom"]: entry for entry in (json.loads(line.strip().rstrip(",")) for line in
         (OUT.parents[1] / "src/da/pieces_index.js").read_text().splitlines() if line.strip().startswith('{"nom"'))}
W, H, HORIZON = 480, 340, 140
WATER = {"marais": (143, 188), "cote": (141, 158)}                # les rangées d'eau, que la page fait onduler
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 - 0.47
rgb = lambda text: np.array([int(text[i:i + 2], 16) for i in (1, 3, 5)], float)
SKY = {
    "jour": ["#3f9be0", "#5fb4ec", "#8accf2", "#b8e2f4", "#dff2ee"],
    "soir": ["#3d3f86", "#7a4f98", "#c8648c", "#f28f6a", "#ffc873"],
    "nuit": ["#0b1030", "#121a44", "#1b2858", "#27396c", "#3a4f80"],
}
LIGHT = {"jour": (1, 1, 1), "soir": (1.0, 0.80, 0.72), "nuit": (0.46, 0.55, 0.84)}
HAZE = {"jour": "#b9dcec", "soir": "#e79a80", "nuit": "#31467a"}


def piece(name, scale=1.0, lit=False):
    image = Image.open(OUT / f"{name}.png").convert("RGBA")
    data = np.asarray(image).astype(float)
    if lit:                                                       # la nuit, les vitres s'allument
        data = data.copy()
        if name in ("street_lamp", "lighthouse"):
            data[(data[..., 0] > 200) & (data[..., 1] > 120) & (data[..., 2] < 150) & (data[..., 0] > data[..., 2] + 80)
                 & (np.arange(data.shape[0])[:, None] < data.shape[0] * 0.35), :3] = (640, 500, 260)
        elif f"{name}_lit" in INDEX:                             # les vitres allumées du jeu (D37), à leur place
            glow, home = INDEX[f"{name}_lit"], INDEX[name]
            panes = np.asarray(Image.open(OUT / f"{name}_lit.png").convert("RGBA")).astype(float)
            top, left = round((home["ay"] - glow["ay"]) * 32), round((home["ax"] - glow["ax"]) * 32)
            y1, x1 = min(top + panes.shape[0], data.shape[0]), min(left + panes.shape[1], data.shape[1])
            panes = panes[:y1 - top, :x1 - left]
            on = panes[..., 3] > 90
            part = data[top:y1, left:x1]
            part[on, :3] = panes[on, :3] * 2.2 + 60
    if scale != 1:                                                # réduite par moyenne, le contour reste franc
        size = (max(1, round(image.width * scale)), max(1, round(image.height * scale)))
        alpha = data[..., 3] / 255
        planes = [np.asarray(Image.fromarray((plane * alpha).astype(np.float32)).resize(size, Image.Resampling.BOX))
                  for plane in (data[..., 0], data[..., 1], data[..., 2])]
        cover = np.asarray(Image.fromarray(alpha.astype(np.float32)).resize(size, Image.Resampling.BOX))
        data = np.dstack([plane / np.maximum(cover, 1e-3) for plane in planes] + [(cover > 0.5) * 255.0])
    return data


def place(canvas, name, x, foot, scale=1.0, haze=0.0, moment="jour", flip=False, lit=False):
    data = piece(name, scale, lit and moment == "nuit")
    if flip:
        data = data[:, ::-1]
    h, w = data.shape[:2]
    left, top = round(x - w / 2), round(foot - h)
    x0, y0, x1, y1 = max(left, 0), max(top, 0), min(left + w, W), min(top + h, H)
    if x0 >= x1 or y0 >= y1:
        return
    part = data[y0 - top:y1 - top, x0 - left:x1 - left]
    alpha = part[..., 3:] / 255
    colour = part[..., :3] * (1 - haze) + rgb(HAZE["jour"]) * haze
    canvas[y0:y1, x0:x1] = canvas[y0:y1, x0:x1] * (1 - alpha) + colour * alpha


def texture(terrain):
    import re
    names = sorted(path.stem for path in OUT.glob(f"{terrain}_15_0_*.png") if re.fullmatch(rf"{terrain}_15_0_\d+", path.stem))
    if not names and terrain == "marsh_pier":
        names = ["marsh_pier"]
    if not names:
        names = sorted(path.stem for path in OUT.glob(f"{terrain}_15*.png") if "relief" not in path.stem)
    rng = np.random.default_rng(7)
    sheet = np.zeros((256, 256, 3))
    for row in range(8):
        for column in range(8):
            tile = piece(names[rng.integers(len(names))])
            sheet[row * 32:row * 32 + 32, column * 32:column * 32 + 32] = tile[..., :3]
    return sheet


def floor(canvas, terrain, start, near=1.0, shade=0.0):
    """Le sol du jeu couché en perspective : au bas de l'écran un point du sol vaut un point, loin il est moyenné."""
    sheet = texture(terrain)
    for y in range(start, H):
        d = y - HORIZON + 0.5
        zoom = 80 / d / near
        step = 1.7 * 6400 / d / d / near
        v0 = -1.7 * 6400 / d / near
        n, m = max(1, min(8, round(zoom))), max(1, min(24, round(step)))
        total = np.zeros((W, 3))
        for i in range(n):
            u = np.floor((np.arange(W) - W / 2 + (i + 0.5) / n) * zoom).astype(int) % 256
            for j in range(m):
                v = int(np.floor(v0 + step * (j + 0.5) / m)) % 256
                total += sheet[v, u]
        far = np.clip(1 - d / 70, 0, 1) * 0.28
        canvas[y] = total / (n * m) * (1 - far) + rgb(HAZE["jour"]) * far


def sky(moment):
    stops = np.array([rgb(c) for c in SKY[moment]])
    t = np.clip((np.arange(H)[:, None] - 20) / (HORIZON - 14), 0, 1) * (len(stops) - 1)
    bands = 3                                                    # des bandes franches et leur trame, comme les pièces
    t = np.clip(np.round(t * bands + BAYER[np.arange(H)[:, None] % 4, np.arange(W)[None] % 4] * 0.9) / bands, 0, len(stops) - 1)
    low = np.minimum(t.astype(int), len(stops) - 2)
    part = (t - low)[..., None]
    canvas = stops[low] * (1 - part) + stops[low + 1] * part
    if moment == "nuit":
        rng = np.random.default_rng(3)
        for _ in range(150):
            x, y = rng.integers(W), rng.integers(0, 118)
            canvas[y, x] = rgb("#dfe8ff") * rng.uniform(0.5, 1)
        yy, xx = np.mgrid[0:H, 0:W]
        moon = np.hypot(xx - 262, yy - 84)
        canvas[moon < 9] = rgb("#fdf6d8")
        canvas[(np.hypot(xx - 259, yy - 82) < 2.4) | (np.hypot(xx - 265, yy - 87) < 1.8)] = rgb("#e2d9b8")
        ring = (moon >= 9) & (moon < 16) & ((xx + yy) % 2 == 0)
        canvas[ring] = canvas[ring] * 0.72 + rgb("#fdf6d8") * 0.28
    if moment == "soir":
        yy, xx = np.mgrid[0:H, 0:W]
        sun = np.hypot(xx - 262, yy - 122)
        canvas[sun < 14] = rgb("#fff0b0")
        ring = (sun >= 14) & (sun < 24) & ((xx + yy) % 2 == 0)
        canvas[ring] = canvas[ring] * 0.6 + rgb("#ffe08a") * 0.4
    return canvas


def bumps(canvas, base, height, colour, seed, scale):
    """Une lisière lointaine : des houppiers en silhouette, le dessus plus clair."""
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:H, 0:W]
    mask = np.zeros((H, W), bool)
    x = -10
    while x < W + 10:
        r = rng.uniform(0.6, 1.2) * scale
        mask |= ((xx - x) / r) ** 2 + ((yy - base) / (height * rng.uniform(0.55, 1))) ** 2 < 1
        x += r * rng.uniform(0.6, 1.2)
    mask &= yy <= base
    canvas[mask] = rgb(colour)
    top = mask & (~np.roll(mask, 2, 0) | ~np.roll(mask, 2, 1))
    canvas[top] = rgb(colour) * 0.8 + np.array([255, 250, 190]) * 0.2


def reflect(canvas, first, last, tint, strength=0.42):
    """L'eau : le miroir de ce qui est au-dessus, teinté, avec des traits clairs."""
    rng = np.random.default_rng(5)
    source = canvas.copy()
    for y in range(first, last):
        mirror = source[max(0, first - 1 - round((y - first) * 1.25))]
        deep = (y - first) / (last - first)
        canvas[y] = mirror * (1 - strength - 0.2 * deep) + rgb(tint) * (strength + 0.2 * deep)
        for _ in range(3):
            x, n = rng.integers(W), rng.integers(3, 12)
            canvas[y, x:x + n] = canvas[y, x:x + n] * 0.6 + 255 * 0.4 * np.array([0.9, 1, 1])


def bank(canvas, y, colours, seed):
    """Le bord de la berge : une frange de touffes qui mord sur l'eau, et son ombre."""
    rng = np.random.default_rng(seed)
    height = 2 + np.convolve(rng.uniform(-1.5, 2.5, W + 4), np.ones(5) / 5, "valid")
    for x in range(W):
        h = max(1, round(height[x] + rng.integers(0, 2)))
        canvas[y - h:y + 1, x] = rgb(colours[1])
        canvas[y - h, x] = rgb(colours[2])
        canvas[y + 1:y + 2, x] = rgb(colours[0])


def marais(moment):
    c = sky(moment)
    bumps(c, 141, 13, "#7fb0a6", 1, 13)
    place(c, "marsh_mill_post", 356, 143, 0.30, 0.3)
    place(c, "marsh_house_chapelle", 92, 142, 0.16, 0.42)
    place(c, "marsh_house_habitant", 128, 142, 0.17, 0.42)
    place(c, "marsh_house_maraicher", 58, 142, 0.17, 0.42)
    bumps(c, 142, 7, "#4f8f6c", 2, 9)
    for i, x in enumerate((18, 150, 180, 250, 312, 402, 440, 468)):
        place(c, "marsh_pollard_willow_" + "ab"[i % 2], x, 144, 0.5, 0.12, flip=i % 3 == 0)
    place(c, "marsh_cabin_fisher", 214, 144, 0.28, 0.12, moment, lit=True)
    first, last = WATER["marais"]
    reflect(c, first, last, "#4d8f8a")
    for x, y, s, n in ((300, 153, 0.42, "marsh_bacove"), (150, 156, 0.4, "marsh_reed_b"), (168, 158, 0.45, "marsh_reed_a"), (402, 157, 0.45, "marsh_reed_c"),
                       (30, 160, 0.5, "marsh_reed_a"), (456, 162, 0.5, "marsh_reed_b")):
        place(c, n, x, y, s)
    rng = np.random.default_rng(12)
    yy, xx = np.mgrid[0:H, 0:W]
    for _ in range(46):                                           # les nénuphars : des feuilles couchées, une fleur parfois
        y = rng.integers(first + 12, last - 5)
        x, r = rng.choice([rng.normal(214, 16), rng.normal(112, 26), rng.normal(424, 22), rng.normal(20, 14)]), 2.2 + (y - first) * 0.09
        leaf = ((xx - x) / r) ** 2 + ((yy - y) / (r * 0.42)) ** 2 <= 1
        c[np.roll(leaf, 1, 0)] = c[np.roll(leaf, 1, 0)] * 0.6
        c[leaf] = rgb("#3b9640")
        c[leaf & (yy < y - r * 0.1)] = rgb("#72c46d")
        c[leaf & (np.abs(xx - x) < r * 0.2) & (yy > y)] = rgb("#1f7350")
        if rng.random() < 0.3:
            c[int(y) - 2:int(y), int(x) - 1:int(x) + 2] = rgb("#fff6ea")
            c[int(y) - 1, int(x)] = rgb("#ffd23f")
    floor(c, "marsh_meadow", last)
    bank(c, last, ("#0f3a40", "#1f7350", "#72c46d"), 4)
    for x, s, n in ((8, 0.8, "a"), (40, 0.7, "b"), (150, 0.6, "c"), (172, 0.55, "a"), (322, 0.6, "b"), (346, 0.7, "c"), (430, 0.8, "a"), (466, 0.8, "c")):
        place(c, f"marsh_reed_{n}", x, last + 5, s)
    for x, y, n in ((130, 206, "marsh_iris_a"), (352, 212, "marsh_iris_b"), (104, 238, "marsh_loosestrife_a"), (386, 236, "marsh_loosestrife_b"),
                    (56, 222, "marsh_meadowsweet_a"), (424, 262, "marsh_meadowsweet_b"), (236, 204, "marsh_tussock")):
        place(c, n, x, y, 0.8)
    return c


def place_ville(moment):
    c = sky(moment)
    bumps(c, 146, 26, "#8fb6a8", 9, 20)
    x = -14
    for name in ("marsh_house_habitant", "marsh_house_boulangerie", "marsh_house_poste", "marsh_house_mairie", "marsh_house_epicerie",
                 "marsh_house_estaminet", "marsh_house_minot"):
        width = Image.open(OUT / f"{name}.png").width * 0.31
        place(c, name, x + width / 2, 151 if "mairie" not in name else 150, 0.31, 0.08, moment, lit=True)
        x += width - 1
    floor(c, "marsh_square", 151)
    c[151:153] *= 0.55
    c[153:155] *= 0.8
    for x in (100, 196, 292, 388):
        place(c, "street_lamp", x, 158, 0.62, 0, moment, lit=True)
    place(c, "marsh_fountain_vasque", 246, 171, 0.42)
    for x, n, s in ((150, "marsh_flower_tub", 0.7), (338, "marsh_flower_tub", 0.7), (60, "marsh_barrels", 0.8), (420, "marsh_crates_cauliflower", 0.8), (120, "marsh_bench", 0.7), (372, "marsh_bench", 0.7)):
        place(c, n, x, 166, s)
    return c


def cote(moment):
    c = sky(moment)
    first, last = WATER["cote"]
    c[HORIZON:first] = rgb("#2b8aa2")
    for y in range(first, last):
        t = (y - first) / (last - first)
        c[y] = rgb("#237496") * (1 - t) + rgb("#5cc4c0") * t
    rng = np.random.default_rng(8)
    for _ in range(90):
        y = rng.integers(first, last)
        x, n = rng.integers(W), rng.integers(3, 6 + (y - first))
        c[y, x:x + n] = c[y, x:x + n] * 0.45 + 255 * 0.55
    # la falaise de craie, à droite, qui recule vers le large
    ramp = [rgb(v) for v in ("#7f7c9c", "#a9a6bd", "#cfcbd2", "#ebe5da", "#fffaea")]
    for x in range(286, W):
        top = 112 - 10 * np.sin((x - 286) / 75) - (x - 286) * 0.10 + 1.5 * np.sin(x * 0.35) + (12 * np.exp(-(x - 286) / 7))
        foot = 150 + (x - 286) * 0.05
        fold = 0.5 + 0.5 * np.sin(x * 0.21 + 1.2 * np.sin(x * 0.05))
        for y in range(int(top), int(foot)):
            band = 0.18 if (y + int(2 * np.sin(x * 0.06))) % 7 == 0 else 0
            level = np.clip(1.0 + 3.1 * fold - 3 * band - (y - top) * 0.02, 0, 4)
            c[y, x] = ramp[int(level + (BAYER[y % 4, x % 4]) * 0.6) if 0 < level < 4 else int(level)]
        c[int(top) - 3:int(top) + 1, x] = rgb("#58973f")
        c[int(top) - 3, x] = rgb("#b2d76a")
    place(c, "lighthouse", 392, 96, 0.42, 0.05, moment, lit=True)
    place(c, "house_maison_bleue", 436, 94, 0.22, 0.12)
    place(c, "house_maison_rouge", 466, 92, 0.22, 0.12)
    place(c, "boat", 170, 153, 0.35)
    floor(c, "opal_grass", last)
    # la plage d'abord, puis l'herbe de la dune : une frange de sable au bord de l'eau
    sand = c.copy()
    floor(sand, "opal_sand", last)
    edge = 13 + 5 * np.sin(np.arange(W) * 0.035) + 2 * np.sin(np.arange(W) * 0.21)
    for x in range(W):
        cut = last + int(edge[x])
        c[last:cut, x] = sand[last:cut, x]
        c[cut:cut + 1, x] = rgb("#285a33")
        c[cut + 1, x] = rgb("#b2d76a")
    c[last:last + 1] = 250
    for x, y, n in ((120, 196, "opal_buckthorn"), (366, 200, "opal_buckthorn"), (60, 220, "opal_buckthorn"), (430, 236, "opal_buckthorn"), (240, 184, "opal_buckthorn")):
        place(c, n, x, y, 0.8)
    place(c, "marsh_fence", 330, 184, 0.7)
    place(c, "marsh_fence", 352, 184, 0.7)
    return c


def grade(canvas, moment):
    if moment == "jour":
        return canvas
    light = np.array(LIGHT[moment])
    out = canvas * light
    if moment == "nuit":                                         # ce qui éclaire garde sa couleur
        glow = (canvas[..., 0] > 300)
        out[glow] = np.clip(canvas[glow] * (0.5, 0.5, 0.55), 0, 255)
        warm = np.zeros((H, W))
        ys, xs = np.nonzero(glow)
        yy, xx = np.mgrid[-9:10, -9:10]
        kernel = np.clip(1 - np.hypot(xx, yy) / 9, 0, 1) ** 2 * 0.02
        for y, x in zip(ys, xs):
            y0, x0, y1, x1 = max(0, y - 9), max(0, x - 9), min(H, y + 10), min(W, x + 10)
            warm[y0:y1, x0:x1] += kernel[y0 - y + 9:y1 - y + 9, x0 - x + 9:x1 - x + 9]
        out += np.clip(warm, 0, 0.5)[..., None] * np.array([255, 170, 70])
    return out


def background(place_name, moment):
    empty = sky(moment)
    canvas = {"marais": marais, "ville": place_ville, "cote": cote}[place_name](moment)
    graded = grade(canvas, moment)
    same = np.abs(canvas - empty).sum(-1) < 1                    # le ciel a déjà la couleur de son heure
    same[HORIZON:] = False
    graded[same] = canvas[same]
    return Image.fromarray(np.clip(graded, 0, 255).astype(np.uint8)).quantize(160, dither=Image.Dither.NONE)


def ring(terrain, rim, edge):
    """Le socle d'un combattant : un rond du sol du lieu, couché, avec son bord."""
    w, h = 104, 30
    sheet = texture(terrain)
    yy, xx = np.mgrid[0:h + 5, 0:w]
    u, v = (xx - w / 2 + 0.5) / (w / 2), (yy - h / 2 + 0.5) / (h / 2)
    r = np.hypot(u, v)
    out = np.zeros((h + 5, w, 4))
    side = (np.hypot(u, (yy - 4 - h / 2 + 0.5) / (h / 2)) <= 1)
    out[side] = (*rgb(edge), 255)
    top = r <= 1
    ty, tx = np.nonzero(top)
    out[ty, tx, :3] = sheet[(ty * 2) % 256, tx % 256]
    out[ty, tx, 3] = 255
    border = top & (r > 0.90)
    out[border, :3] = rgb(rim)
    lit = top & (r > 0.90) & (v < 0) & (u < 0.3)
    out[lit, :3] = np.clip(rgb(rim) * 1.22, 0, 255)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


RINGS = {"marais": ("marsh_pier", "#a37843", "#3a2620"), "ville": ("marsh_slabs", "#dcc8a4", "#574a59"), "cote": ("opal_sand", "#efdfb2", "#977d65")}
