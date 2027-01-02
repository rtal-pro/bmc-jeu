"""Le fond de la mer de la Côte d'Opale, zone 2 (D132, jalon 3) : les maisons que la mer a englouties, leurs murets, une rue pavée, le varech et les
rochers. Des tapis (src/rendu/pose.js) : posés à plat sur l'eau, à demi transparents, ils laissent passer ses rides et ses éclats.

La charte demande de dessiner le fond, puis de l'assombrir selon sa profondeur, le rouge plus que le vert et le vert plus que le bleu (`sink`).
Les maisons sont celles du village (houses.py), toit crevé et murs verdis : on les reconnaît."""
import numpy as np
from kit.canvas import fbm, grow, noise_2d, outline, shade, to_ramp, to_ramps
from kit.charter import CELL, RAMPS
from kit.strokes import bezier, dome_normal, ellipse, stroke
from pieces import Piece, houses

WATER = np.array([52, 152, 166.0])                    # la couleur que prend ce qui est loin sous l'eau
KEPT = np.array([0.5, 0.72, 0.84])                    # ce que l'eau garde du rouge, du vert et du bleu
HOUSES = {piece.name: piece for piece in houses.PIECES}


def sink(canvas, top, bottom, seed):
    """Met le dessin sous l'eau : son opacité va de `top` (en haut de l'image, le toit, près de la surface) à `bottom` (le pied, au fond), ses bords se
    troublent, et il perd son relief : la lumière d'une lampe ne l'atteint pas."""
    shift = np.round(1.2 * np.sin(np.arange(canvas.height_px) / 5.0 + seed)).astype(int)      # la réfraction : chaque rang glisse d'un point
    for row, by in enumerate(shift):
        canvas.rgba[row] = np.roll(canvas.rgba[row], by, axis=0)
    down = canvas.ys / canvas.height_px
    veil = (0.25 + 0.3 * down)[..., None]
    drowned = canvas.rgb * KEPT * (1 - veil) + WATER * veil
    canvas.rgba[..., :3] = np.clip(drowned, 0, 255).astype(np.uint8)
    clear = (top + (bottom - top) * down) * (0.86 + 0.28 * fbm(canvas, 20, 12, seed + 40, 2))
    canvas.rgba[..., 3] = np.round(canvas.rgba[..., 3] * np.clip(clear, 0, 1)).astype(np.uint8)
    canvas.relief[:] = False


def seaweed(canvas, x, y, height, lean, ramp, seed):
    """Une touffe d'algues : des lanières qui montent du pied et se couchent dans le même courant."""
    rng = np.random.default_rng(seed)
    for _ in range(11):
        root, tip = x + rng.uniform(-5, 5), height * rng.uniform(0.6, 1)
        points = bezier((root, y), (root + lean * 0.1, y - tip * 0.7), (root + lean * rng.uniform(0.5, 1.1), y - tip))
        strand, along = stroke(canvas, points, 3.4, 1.2)
        canvas.paint(strand, to_ramp(0.25 + 0.6 * along, RAMPS[ramp], 6))


def sunken_house(name, seed, holes):
    """Une maison du village sous l'eau. `holes` : les trous du toit (x, y, demi-largeur, demi-hauteur, en cases), où l'on voit le noir et les chevrons."""
    source = HOUSES[name]

    def draw(canvas):
        source.draw(canvas)
        canvas.rgba[canvas.rgba[..., 3] < 255] = 0                       # l'ombre portée reste à terre
        body, rough = canvas.rgba[..., 3] == 255, fbm(canvas, 9, 9, seed, 3) - 0.5
        for x, y, half_width, half_height in holes:
            away = np.hypot((canvas.xs / CELL - x) / half_width, (canvas.ys / CELL - y) / half_height) + rough * 0.9
            hole, edge = body & (away < 1), body & (away >= 1) & (away < 1.18)
            canvas.paint(hole, RAMPS["slate"][0])
            canvas.paint(hole & ((canvas.xs + canvas.ys * 0.15) % 9 < 2.2), RAMPS["wood"][2])            # les chevrons
            canvas.paint(edge, to_ramp(0.75 + rough, RAMPS["roof_tile"], 4))
        # Les algues gagnent par plaques, surtout vers le bas ; quelques touffes au pied des murs.
        green = body & (fbm(canvas, 14, 10, seed + 7, 3) + 0.22 * canvas.ys / canvas.height_px > 0.73)
        canvas.paint(green, to_ramp(0.35 + 0.5 * noise_2d(canvas, 3, 3, seed + 9), RAMPS["algae"], 4))
        for rank, x in enumerate(np.linspace(10, canvas.width_px - 14, 4)):
            seaweed(canvas, x, canvas.height_px - 9, 20 + 6 * (rank % 2), 9, "algae" if rank % 2 else "wrack_brown", seed + rank)
        sink(canvas, 0.86, 0.62, seed)
        foot = np.clip((canvas.height_px - 2 - canvas.ys + rough * 14) / 22, 0.1, 1)        # le pied se perd dans le sable
        canvas.rgba[..., 3] = np.round(canvas.rgba[..., 3] * foot).astype(np.uint8)
    return Piece(f"opal_sunken_{name.removeprefix('house_')}", source.cells_w, source.cells_h, 0, 0, False, draw)


def sunken_walls(canvas):
    """Ce qui reste d'une maison : ses quatre murs arasés, vus d'en haut, une porte au sud, les éboulis dedans."""
    x, y = canvas.xs, canvas.ys
    rough = fbm(canvas, 12, 12, 611, 3) - 0.5
    left, right, top, bottom = 8, canvas.width_px - 10, 14, canvas.height_px - 26
    inside = (x > left + 9) & (x < right - 9) & (y > top + 9) & (y < bottom - 2)
    walls = (x > left) & (x < right) & (y > top) & (y < bottom + 7) & ~inside & ~((np.abs(x - canvas.width_px * 0.6) < 11) & (y > bottom - 14))
    walls &= rough > -0.2
    canvas.paint(inside, to_ramp(0.35 + rough * 0.6, RAMPS["wet_beach"], 4))
    rubble = inside & (noise_2d(canvas, 5, 5, 613) > 0.66)
    canvas.paint(rubble, to_ramp(0.35 + 0.6 * noise_2d(canvas, 3, 3, 614), RAMPS["brick"], 4))
    joint = (y % 6 < 1) | ((x + 5 * (y // 6 % 2)) % 10 < 1)
    face = np.zeros_like(walls)                                          # la hauteur du mur, vue de face : huit points sous son dessus
    for drop in range(1, 12):
        face[drop:] |= walls[:-drop]
    face &= ~walls
    canvas.paint(face, to_ramp(0.28 - 0.14 * joint + rough * 0.3, RAMPS["brick"], 4))
    canvas.paint(walls, to_ramp(0.68 - 0.3 * joint + rough * 0.5, RAMPS["brick"], 4))
    for rank, (root_x, root_y) in enumerate(((20, 84), (canvas.width_px - 22, 82), (54, 52))):
        seaweed(canvas, root_x, root_y, 24, 10, "wrack_brown" if rank % 2 else "algae", 620 + rank)
    outline(canvas, canvas.rgba[..., 3] == 255)
    sink(canvas, 0.66, 0.66, 6)


def sunken_street(canvas):
    """Un bout de la vieille rue : ses pavés sortent du sable par plaques."""
    rough = fbm(canvas, 22, 18, 631, 3)
    border = np.minimum.reduce([canvas.xs, canvas.width_px - 1 - canvas.xs, canvas.ys, canvas.height_px - 1 - canvas.ys]) / 26
    bare = np.minimum(border, 1) * 0.6 + rough * 0.75 > 0.72
    row = canvas.ys // 7
    joint = (canvas.ys % 7 < 1.2) | ((canvas.xs + 5 * (row % 2)) % 10 < 1.2)
    stone = np.sin(row * 12.9 + (canvas.xs + 5 * (row % 2)) // 10 * 78.2) * 0.5 + 0.5
    canvas.paint(bare, to_ramp(0.42 + 0.3 * stone - 0.32 * joint, RAMPS["cobble"], 4))
    sink(canvas, 0.5, 0.5, 9)


def kelp(seed, clumps):
    def draw(canvas):
        for rank, (x, y, height) in enumerate(sorted(clumps, key=lambda one: one[1])):
            shadow, _, _ = ellipse(canvas, x + 4, y + 1, 10, 4)
            canvas.paint(shadow, RAMPS["algae"][0])
            seaweed(canvas, x, y, height, 15, "wrack_brown" if rank % 3 == 0 else "algae", seed + rank * 3)
        sink(canvas, 0.72, 0.6, seed)
    return draw


def sunken_rocks(seed, stones):
    """Des rochers bruns arrondis, coiffés d'algues, leur pied perdu dans le sable."""
    def draw(canvas):
        rough = fbm(canvas, 8, 8, seed, 3) - 0.5
        for x, y, radius_x, radius_y in sorted(stones, key=lambda one: one[1]):
            foot, _, _ = ellipse(canvas, x + 3, y + 5, radius_x + 3, radius_y + 2)
            canvas.paint(foot, RAMPS["slate"][0])
            body, major, minor = ellipse(canvas, x, y, radius_x, radius_y)
            normal = dome_normal(major, minor)
            light = 0.12 + 0.6 * shade(normal[..., 0], normal[..., 1], normal[..., 2]) + rough * 0.5
            canvas.paint(body, to_ramps(light, [RAMPS["slate"], RAMPS["stone"]], np.full(light.shape, 0.6), 3, 4))
            canvas.paint(body & (minor + rough * 1.4 < -0.25), to_ramp(light + 0.1, RAMPS["algae"], 4))
        sink(canvas, 0.74, 0.6, seed)
    return draw


PIECES = [
    sunken_house("house_maison_rouge", 501, [(1.7, 1.9, 0.9, 0.7)]),
    sunken_house("house_maison_bleue", 521, [(3.3, 1.7, 0.8, 0.9), (1.2, 2.5, 0.5, 0.4)]),
    sunken_house("house_maisonnette", 541, [(2.3, 2.2, 1.1, 0.9)]),
    Piece("opal_sunken_walls", 4, 3, 0, 0, False, sunken_walls),
    Piece("opal_sunken_street", 4, 4, 0, 0, False, sunken_street),
    Piece("opal_kelp_a", 2, 2, 0, 0, False, kelp(651, [(14, 56, 34), (34, 50, 40), (26, 34, 26)])),
    Piece("opal_kelp_b", 3, 2, 0, 0, False, kelp(671, [(16, 44, 30), (40, 56, 42), (64, 46, 32), (52, 34, 24)])),
    Piece("opal_kelp_c", 2, 3, 0, 0, False, kelp(681, [(18, 86, 46), (38, 74, 38), (20, 54, 30), (40, 44, 26)])),
    Piece("opal_sunken_rocks_a", 3, 2, 0, 0, False, sunken_rocks(691, [(26, 30, 20, 13), (58, 40, 18, 11), (62, 20, 11, 8)])),
    Piece("opal_sunken_rocks_b", 2, 2, 0, 0, False, sunken_rocks(701, [(28, 36, 21, 14), (46, 20, 10, 8)])),
    Piece("opal_sunken_rocks_c", 3, 3, 0, 0, False, sunken_rocks(711, [(30, 62, 23, 15), (66, 54, 17, 12), (52, 28, 15, 11), (22, 34, 8, 6)])),
]
