"""L'image du plan de masse du marais (5 points par case) : les genres de case en couleurs plates, le courant des
canaux, les bâtiments numérotés, les lieux en lettres, les tours, les portes, les ponts, les îlots secrets, les
constructions. C'est l'image que Rodolphe juge avant la page du jeu."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from terrain import (BOARDWALK, CANAL, DEEP, FLOWERS, FOUNTAIN, GARDEN, MEADOW, MUD, PATH, RAMPART, REEDS, SIZE,
                     STREET, TALL_GRASS, WATER, WOOD)

SCALE = 5
COLORS = {
    MEADOW: (143, 179, 90), TALL_GRASS: (124, 164, 78), REEDS: (176, 172, 92), WOOD: (70, 112, 58),
    WATER: (79, 143, 138), DEEP: (47, 107, 110), CANAL: (63, 132, 150), MUD: (122, 92, 60), FLOWERS: (214, 120, 170),
    GARDEN: (107, 76, 48), PATH: (222, 196, 140), BOARDWALK: (140, 92, 52), STREET: (176, 170, 162),
    RAMPART: (176, 96, 72), FOUNTAIN: (120, 200, 220),
}
FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def draw(result, plan, path):
    zone = result["zone"]
    grain = np.random.default_rng(18).random((SIZE, SIZE)) * 0.10 - 0.05
    cells = np.zeros((SIZE, SIZE, 3), dtype=np.float32)
    for kind, color in COLORS.items():
        mask = zone == kind
        cells[mask] = (1 + grain)[mask][:, None] * np.array(color, dtype=np.float32)
    image = np.kron(cells, np.ones((SCALE, SCALE, 1), dtype=np.float32))
    picture = Image.fromarray(np.clip(image, 0, 255).astype(np.uint8))
    pen = ImageDraw.Draw(picture)
    font, small = ImageFont.truetype(FONT_PATH, 22), ImageFont.truetype(FONT_PATH, 17)

    def marker(x, y, text, fill=(255, 250, 235), ink=(30, 34, 40), radius=15, use_font=font):
        centre_x, centre_y = x * SCALE, y * SCALE
        pen.ellipse([centre_x - radius, centre_y - radius, centre_x + radius, centre_y + radius], fill=fill, outline=ink, width=3)
        pen.text((centre_x, centre_y + 1), text, fill=ink, font=use_font, anchor="mm")

    for canal in plan.CANALS:                         # le sens du courant
        flow_x, flow_y = canal["flow"]
        along = [point[0] if canal["axis"] == "we" else point[1] for point in canal["points"]]
        across = [point[1] if canal["axis"] == "we" else point[0] for point in canal["points"]]
        for step in range(int(min(along)) + 14, int(max(along)), 26):
            middle = float(np.interp(step, along, across))
            x, y = (step, middle) if canal["axis"] == "we" else (middle, step)
            tip_x, tip_y = (x + 3 * np.sign(flow_x), y) if flow_x else (x, y + 3 * np.sign(flow_y))
            side_x, side_y = (0, 1.5) if flow_x else (1.5, 0)
            pen.polygon([((x - side_x) * SCALE, (y - side_y) * SCALE), (tip_x * SCALE, tip_y * SCALE),
                         ((x + side_x) * SCALE, (y + side_y) * SCALE)], fill=(225, 240, 245))
    for thing in result["buildings"] + result["constructions"]:
        pen.rectangle([thing["x"] * SCALE, thing["y"] * SCALE, (thing["x"] + thing["l"]) * SCALE - 1,
                       (thing["y"] + thing["h"]) * SCALE - 1], fill=(120, 60, 48), outline=(40, 26, 18), width=2)
    for number, thing in enumerate(result["buildings"], start=1):
        marker(thing["x"] + thing["l"] / 2, thing["y"] + thing["h"] / 2, str(number), fill=(250, 236, 200), radius=13, use_font=small)
    for thing in result["constructions"]:
        centre_x, centre_y = (thing["x"] + thing["l"] / 2) * SCALE, (thing["y"] + thing["h"] / 2) * SCALE
        if thing["kind"] == "moulin":  # les quatre ailes ; une cabane ou un abri : une petite maison
            for arm_x, arm_y in ((1, 1), (1, -1)):
                pen.line([(centre_x - 15 * arm_x, centre_y - 15 * arm_y), (centre_x + 15 * arm_x, centre_y + 15 * arm_y)], fill=(40, 26, 18), width=8)
                pen.line([(centre_x - 14 * arm_x, centre_y - 14 * arm_y), (centre_x + 14 * arm_x, centre_y + 14 * arm_y)], fill=(255, 255, 255), width=4)
        else:
            pen.polygon([(centre_x - 9, centre_y - 2), (centre_x, centre_y - 12), (centre_x + 9, centre_y - 2),
                         (centre_x + 9, centre_y + 9), (centre_x - 9, centre_y + 9)], fill=(150, 98, 56), outline=(40, 26, 18), width=3)
    for tower_x, tower_y, radius in result["towers"]:
        pen.ellipse([(tower_x - radius + 0.5) * SCALE, (tower_y - radius + 0.5) * SCALE, (tower_x + radius + 0.5) * SCALE,
                     (tower_y + radius + 0.5) * SCALE], outline=(70, 34, 26), width=3)
    for gate_x, gate_y in result["gates"]:
        centre_x, centre_y = (gate_x + 0.5) * SCALE, (gate_y + 0.5) * SCALE
        pen.arc([centre_x - 9, centre_y - 9, centre_x + 9, centre_y + 9], 180, 360, fill=(255, 244, 214), width=4)
    for cells in result["bridges"]:
        cells = np.array(cells)
        (y_low, x_low), (y_high, x_high) = cells.min(axis=0), cells.max(axis=0)
        pen.rectangle([x_low * SCALE - 2, y_low * SCALE - 2, (x_high + 1) * SCALE + 1, (y_high + 1) * SCALE + 1], outline=(255, 255, 255), width=3)
    for islet_x, islet_y in result["secret_islets"]:
        centre_x, centre_y = islet_x * SCALE, islet_y * SCALE
        pen.polygon([(centre_x, centre_y - 11), (centre_x + 11, centre_y), (centre_x, centre_y + 11), (centre_x - 11, centre_y)],
                    fill=(255, 255, 255), outline=(30, 34, 40), width=3)
    for boat in result["boats"]:
        pen.rounded_rectangle([boat["x"] * SCALE, boat["y"] * SCALE + 1, (boat["x"] + 2) * SCALE, (boat["y"] + 1) * SCALE - 1],
                              radius=3, fill=(196, 84, 60), outline=(40, 26, 18))
    for letter, x, y, _, _ in plan.PLACES:
        marker(x, y, letter, fill=(255, 214, 102))
    start_x, start_y = result["start"]
    marker(start_x + 0.5, start_y + 0.5, "★", fill=(255, 90, 60), radius=12, use_font=small)
    pen.rectangle([10, SIZE * SCALE - 26, 10 + 20 * SCALE, SIZE * SCALE - 18], fill=(255, 255, 255), outline=(30, 34, 40))
    pen.text((10 + 20 * SCALE + 8, SIZE * SCALE - 22), "20 cases", fill=(255, 255, 255), font=small, anchor="lm",
             stroke_width=2, stroke_fill=(30, 34, 40))
    picture.save(path, optimize=True)
