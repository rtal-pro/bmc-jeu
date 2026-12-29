"""La suite des objets posés du marais dans le style des bestioles de combat (D57) : la pêche, le jardin, le pré, le village.
Les outils du trait et les dix premiers objets : pieces/marsh_objects_vivid.py."""
import numpy as np
from kit.canvas import outline
from kit.charter import VIVID
from kit.strokes import bezier, ellipse, stroke
from kit.vivid import blob, lay, ribbon, close
from pieces.marsh_objects_vivid import (BLUE, BROWN, DEEP, GOLD, INK, LIME, ORANGE, RED, SOIL, STEEL, STONE, TEAK, TIMBER, WHITE, plank, polygon, shine,
                                        standing_object, tufts)

SEA = VIVID["sea_green"]


def rope(canvas, foot, points, width=2.2, ramp=GOLD):
    """Une corde ou un fil épais, le long d'une courbe."""
    mask, along = stroke(canvas, bezier(*points), width)
    lay(canvas, foot, mask, ramp, 0.62 - 0.25 * (np.mod(along * 24, 2) < 0.7))
    return mask


def wheel(canvas, foot, x, y, radius):
    """Une roue cerclée de fer, ses gros rayons, son moyeu d'or."""
    blob(canvas, foot, x, y, radius, radius, STEEL, 0.4, contrast=0.3)
    ring = np.hypot(canvas.xs + 0.5 - x, canvas.ys + 0.5 - y) / radius
    way = np.arctan2(canvas.ys + 0.5 - y, canvas.xs + 0.5 - x)
    lay(canvas, foot, ring < 0.8, TIMBER, 0.6 - 0.2 * (canvas.xs + canvas.ys > x + y), line=False)
    canvas.paint((ring > 0.3) & (ring < 0.6) & (np.abs(np.sin(way * 3)) > 0.55), SOIL[0])
    blob(canvas, foot, x, y, radius * 0.26, radius * 0.26, GOLD, 0.65)


DRAKE = {"body": (WHITE, 0.45), "chest": (BROWN, 0.6), "wing": (STEEL, 0.45), "tail": (INK, 0.6), "collar": (WHITE, 0.8), "head": (DEEP, 0.62), "beak": (GOLD, 0.6)}
HEN = {"body": (TIMBER, 0.5), "chest": (TIMBER, 0.62), "wing": (BROWN, 0.55), "tail": (BROWN, 0.4), "collar": (TIMBER, 0.66), "head": (BROWN, 0.68), "beak": (ORANGE, 0.55)}


def duck(canvas, foot, x, y, flip=1, coat=DRAKE):
    """Un canard rond : son corps, son poitrail, son aile à miroir bleu, son collier, sa grosse tête, son bec. `coat` : ses tons."""
    ribbon(canvas, foot, (x - flip * 6, y), (x - flip * 9, y - 1), (x - flip * 10.5, y - 4.5), 4.4, *coat["tail"])
    blob(canvas, foot, x, y, 8, 4.8, *coat["body"])
    blob(canvas, foot, x + flip * 4.4, y + 0.4, 3.8, 4, *coat["chest"])
    ribbon(canvas, foot, (x + flip * 2.4, y - 1.4), (x - flip * 2, y + 1), (x - flip * 7, y - 1.6), 4.4, *coat["wing"])
    canvas.paint(ellipse(canvas, x - flip * 2, y - 0.4, 1.6, 1)[0], BLUE[2])
    blob(canvas, foot, x + flip * 5.4, y - 3.4, 2.7, 1.5, *coat["collar"])
    ribbon(canvas, foot, (x + flip * 7.6, y - 6.4), (x + flip * 10, y - 6.6), (x + flip * 12, y - 5.2), 3.2, *coat["beak"])
    blob(canvas, foot, x + flip * 5.6, y - 7, 3.9, 3.7, *coat["head"])
    canvas.paint(ellipse(canvas, x + flip * 6.8, y - 7.4, 0.9, 1)[0], INK[0])


# ---------------------------------------------------------------- la pêche

def net_drying(canvas):
    """Le filet qui sèche : deux gros poteaux, une perche, un filet bleu à larges mailles qui pend en poches, ses flotteurs rouges."""
    foot = 76
    drop = 50 + 7 * np.sin((canvas.xs - 10) / 44 * 3 * np.pi) - 5 * np.abs(canvas.xs - 32) / 22 * -1
    net = (canvas.xs > 9) & (canvas.xs < 54) & (canvas.ys > 14) & (canvas.ys < drop)
    sag = canvas.ys + 2.5 * np.sin(canvas.xs / 6)
    mesh = (np.mod(canvas.xs + sag, 8) < 1.7) | (np.mod(canvas.xs - sag, 8) < 1.7) | (canvas.ys > drop - 2.4)
    lay(canvas, foot, net & mesh, BLUE, 0.82 - 0.4 * (canvas.ys - 14) / 45, line=False)
    for x in (9, 55):
        plank(canvas, foot, (x, 74), (x, 7), 6.6, BROWN, 0.6)
        blob(canvas, foot, x, 5.6, 4, 2.6, TIMBER, 0.75)
    plank(canvas, foot, (4, 13), (60, 13), 5.4, TIMBER, 0.6)
    for x in (16, 24, 32, 40, 48):
        blob(canvas, foot, x, 17, 3.2, 3.2, RED, 0.6)
        shine(canvas, x - 1, 16, 0.8, 0.8)
    tufts(canvas, foot, ((5, 9), (13, 7), (52, 7), (59, 9)))
    close(canvas, foot, 32, 27, 2.6)


def oars(canvas):
    """Deux avirons croisés sur un tréteau : de larges pales à bande bleue et blanche."""
    foot = 60
    for x, lean in ((9, -3), (23, 3)):
        plank(canvas, foot, (x, 41), (x + lean, 59), 4, BROWN, 0.5)
    for side in (-1, 1):
        plank(canvas, foot, (16 - side * 6, 59), (16 + side * 7, 24), 3.2, TIMBER, 0.56)
        blade = ribbon(canvas, foot, (16 + side * 6, 28), (16 + side * 9.6, 16), (16 + side * 11, 2), 9.4, TIMBER, 0.6)
        lay(canvas, foot, blade & (canvas.ys > 8) & (canvas.ys < 14), WHITE, 0.7, line=False)
        lay(canvas, foot, blade & (canvas.ys < 8), BLUE, 0.6 - 0.05 * side * (canvas.xs - 16 - side * 10), line=False)
    plank(canvas, foot, (4, 41), (28, 41), 5.4, BROWN, 0.66)
    tufts(canvas, foot, ((16, 9),))
    close(canvas, foot, 16, 14, 2.6)


def fish_basket(canvas):
    """La bourriche : un gros panier ventru d'où sortent deux poissons argentés, un seau bleu à côté."""
    foot = 44
    for x, lean, ramp in ((8, -4, STEEL), (15, 3, SEA)):                        # les poissons, la queue en l'air
        ribbon(canvas, foot, (x, 24), (x + lean * 0.4, 15), (x + lean, 8), 7, ramp, 0.6)
        for side in (-1, 1):
            ribbon(canvas, foot, (x + lean, 10), (x + lean + side * 2, 7), (x + lean + side * 4.4, 3.4), 3.6, ramp, 0.55)
    body = polygon(canvas, ((2, 20), (21, 20), (22, 30), (19, 43), (4, 43), (1, 30)))
    weave = (np.mod(canvas.xs // 4 + canvas.ys // 4, 2) == 0)
    lay(canvas, foot, body, GOLD, 0.68 - 0.022 * (canvas.xs - 4) - 0.2 * weave)
    plank(canvas, foot, (2.5, 21), (20.5, 21), 4.4, ORANGE, 0.55)
    bucket = polygon(canvas, ((20, 33), (31, 33), (29.4, 43.5), (21.6, 43.5)))
    rope(canvas, foot, ((21, 33), (25.5, 23), (30.4, 33)), 1.5, STEEL)
    lay(canvas, foot, bucket, BLUE, 0.7 - 0.045 * (canvas.xs - 21))
    blob(canvas, foot, 25.5, 33, 5.4, 1.9, STEEL, 0.75)
    close(canvas, foot, 16, 14, 2.6)


def stop_planks(canvas):
    """Les poutrelles de l'écluse : trois énormes madriers empilés, leurs bouts ferrés, sur deux cales."""
    foot = 44
    for x in (15, 49):
        plank(canvas, foot, (x - 4, 41), (x + 4, 41), 6, SOIL, 0.6)
    for y, left, right, ramp in ((33, 4, 60, BROWN), (23, 7, 58, TIMBER), (13, 13, 52, BROWN)):
        beam = (canvas.xs >= left) & (canvas.xs < right) & (np.abs(canvas.ys + 0.5 - y) < 5)
        lay(canvas, foot, beam, ramp, 0.55 + 0.3 * (canvas.ys < y - 2) - 0.22 * (canvas.ys > y + 2))
        for start, reach in ((left + 13, 9), (right - 22, 7)):                 # le fil du bois
            canvas.paint((canvas.xs > start) & (canvas.xs < start + reach) & (canvas.ys == y), ramp[1])
        for x in (left + 2.5, right - 2.5):
            cap = (np.abs(canvas.xs + 0.5 - x) < 3) & (np.abs(canvas.ys + 0.5 - y) < 5)
            lay(canvas, foot, cap, STEEL, 0.55 - 0.05 * (canvas.ys - y))
            canvas.paint(ellipse(canvas, x, y, 1, 1)[0], STEEL[0])
    tufts(canvas, foot, ((4, 9), (32, 7), (61, 9)))
    close(canvas, foot, 32, 29, 2.8)


def decoy_ducks(canvas):
    """Les appelants : deux gros canards de bois peint qui flottent, leur rond d'eau dessous."""
    for x, y, flip in ((18, 12, -1), (13, 25, 1)):
        duck(canvas, 28, x, y, flip)
    outline(canvas, canvas.rgba[..., 3] > 0)
    for x, y in ((18, 17.4), (13, 30)):
        ring = ellipse(canvas, x, y - 0.6, 12, 2.2)[0] & (canvas.rgba[..., 3] == 0)
        canvas.rgba[ring] = (190, 240, 240, 150)


def mooring_post(canvas):
    """Le pieu d'amarrage : un gros poteau à bague blanche, une lanterne allumée, une corde lovée."""
    foot = 60
    plank(canvas, foot, (11, 14), (25, 14), 3, INK, 0.7)
    plank(canvas, foot, (11, 58), (11, 9), 10, BROWN, 0.6)
    blob(canvas, foot, 11, 8, 5.6, 3.4, TIMBER, 0.72)
    lay(canvas, foot, (np.abs(canvas.xs + 0.5 - 11) < 5) & (canvas.ys > 21) & (canvas.ys < 27), WHITE, 0.7 - 0.05 * (canvas.xs - 9))
    lay(canvas, foot, (np.abs(canvas.xs + 0.5 - 11) < 5) & (canvas.ys >= 27) & (canvas.ys < 31), RED, 0.62 - 0.05 * (canvas.xs - 9))
    lay(canvas, foot, polygon(canvas, ((20, 21), (24.5, 16), (29, 21))), INK, 0.7)       # la lanterne
    blob(canvas, foot, 24.5, 26, 4.2, 5.4, GOLD, 0.8, contrast=0.3)
    canvas.paint(ellipse(canvas, 24.5, 26.4, 1.4, 2.4)[0], WHITE[4])
    lay(canvas, foot, (np.abs(canvas.xs + 0.5 - 24.5) < 4.6) & (canvas.ys > 30) & (canvas.ys < 34), INK, 0.7)
    for y, half in ((56.5, 9), (53, 7.6), (49.8, 5.6)):                          # la corde lovée au pied
        blob(canvas, foot, 20.6, y, half, 2.9, GOLD, 0.58)
    canvas.paint(ellipse(canvas, 20.6, 49.4, 2.2, 0.9)[0], GOLD[0])
    tufts(canvas, foot, ((4, 9),))
    close(canvas, foot, 16, 13, 2.6)


# ---------------------------------------------------------------- le jardin

def slatted(canvas, foot, x, bottom, half, tall, ramp=TIMBER):
    """Un cageot : trois lattes épaisses, le vide sombre entre elles, un montant à chaque bout."""
    inside = (np.abs(canvas.xs + 0.5 - x) < half) & (canvas.ys < bottom) & (canvas.ys >= bottom - tall)
    lay(canvas, foot, inside, SOIL, 0.1)
    step = tall / 3
    for index in range(3):
        slat = inside & (canvas.ys >= bottom - tall + index * step) & (canvas.ys < bottom - tall + index * step + step - 1.2)
        lay(canvas, foot, slat, ramp, 0.62 + 0.2 * (canvas.ys < bottom - tall + index * step + 1), line=False)
    for side in (-1, 1):
        lay(canvas, foot, inside & (np.abs(canvas.xs + 0.5 - x - side * (half - 1.8)) < 1.9), ramp, 0.5 - 0.14 * side, line=side < 0)


def cauliflower(canvas, foot, x, y, size):
    """Un chou-fleur : ses feuilles ouvertes, sa grosse tête blanche en bosses."""
    for way in (-2.7, -0.45, -2.1, -1.0):
        ribbon(canvas, foot, (x, y + size * 0.6), (x + np.cos(way) * size, y + np.sin(way) * size * 0.4 + 1), (x + np.cos(way) * size * 1.5, y + np.sin(way) * size * 1.2),
               size, LIME, 0.5)
    for dx, dy in ((-0.45, 0.1), (0.45, 0.15), (0, -0.4), (0, 0.35)):
        blob(canvas, foot, x + dx * size, y + dy * size, size * 0.62, size * 0.55, WHITE, 0.66, line=False)


def crates_cauliflower(canvas):
    foot = 60
    for x, y in ((9, 27), (22, 27), (15.5, 24)):
        cauliflower(canvas, foot, x, y, 6.6)
    slatted(canvas, foot, 15, 45, 12, 15)
    slatted(canvas, foot, 17, 59.5, 13, 15, BROWN)
    close(canvas, foot, 16, 14, 2.8)


def crate_empty(canvas):
    """Le cageot renversé : on voit dedans, une feuille de chou en est tombée."""
    foot = 28
    slatted(canvas, foot, 14, 26, 12, 21)
    for tip, bend in (((30, 13), (27, 20)), ((18, 20), (22, 20)), ((31, 25), (28, 24))):
        ribbon(canvas, foot, (24, 27.4), bend, tip, 6.4, LIME, 0.55)
    close(canvas, foot, 16, 14, 2.4)


def basket_leeks(canvas):
    """Le panier de poireaux : trois gros fûts blancs, leurs feuilles larges en éventail, un panier tressé à deux anses."""
    foot = 60
    for x, lean in ((9, -7), (23, 7), (16, 0)):
        for side in (-1, 1, 0):
            ribbon(canvas, foot, (x, 40), (x + lean * 0.5 + side * 3, 28), (x + lean + side * 5.4, 15 + abs(side) * 5), 5.4, DEEP if side else LIME, 0.6, "sword")
        plank(canvas, foot, (x, 48), (x + lean * 0.25, 37), 6.4, WHITE, 0.62)
    for side in (-1, 1):
        rope(canvas, foot, ((16 + side * 11, 48), (16 + side * 19, 40), (16 + side * 13, 52)), 2.6, BROWN)
    body = polygon(canvas, ((3, 45), (29, 45), (26, 59.5), (6, 59.5)))
    lay(canvas, foot, body, TIMBER, 0.72 - 0.018 * (canvas.xs - 6) - 0.22 * (np.mod(canvas.xs // 4 + canvas.ys // 4, 2) == 0))
    plank(canvas, foot, (4, 45.5), (28, 45.5), 4.6, BROWN, 0.66)
    close(canvas, foot, 16, 13, 2.8)


def wheelbarrow(canvas):
    """La brouette : une caisse verte évasée, une roue bien ronde, un tas de terre et une bêche plantée."""
    foot = 60
    plank(canvas, foot, (41, 30), (47, 8), 3.4, TIMBER, 0.6)
    plank(canvas, foot, (42.6, 7), (52, 9), 4, BROWN, 0.66)
    for x, y, rx, ry in ((22, 34, 9, 6), (38, 34, 9, 6), (30, 30, 10, 8)):
        blob(canvas, foot, x, y, rx, ry, BROWN, 0.36, contrast=0.36)
    plank(canvas, foot, (43, 47), (45, 59), 4.4, BROWN, 0.5)
    plank(canvas, foot, (17, 49), (62, 41), 4.4, TIMBER, 0.62)
    tray = polygon(canvas, ((9, 35), (51, 35), (43, 50), (19, 50)))
    lay(canvas, foot, tray, DEEP, 0.7 - 0.026 * (canvas.ys - 34) * 1.6 - 0.2 * (np.abs(canvas.ys - 43) < 0.8))
    plank(canvas, foot, (9, 35.5), (51, 35.5), 4, LIME, 0.6)
    wheel(canvas, foot, 12, 51, 8.6)
    tufts(canvas, foot, ((32, 8), (52, 7)))
    close(canvas, foot, 30, 26, 2.8)


def spade_fork(canvas):
    """La bêche et la fourche, plantées dans une grosse motte."""
    foot = 60
    for x, lean in ((9, -1.5), (23, 1.5)):
        plank(canvas, foot, (x, 44), (x + lean, 18), 3.6, TIMBER, 0.6)
        plank(canvas, foot, (x + lean - 3.6, 16), (x + lean + 3.6, 16), 4.4, RED if lean > 0 else BLUE, 0.6)
    lay(canvas, foot, polygon(canvas, ((4, 40), (14, 40), (14, 52), (9, 57), (4, 52))), STEEL, 0.72 - 0.06 * (canvas.xs - 5))
    plank(canvas, foot, (18, 42), (28.4, 42), 4, STEEL, 0.55)
    for x in (18.2, 23.2, 28.2):
        plank(canvas, foot, (x, 43), (x, 55), 2.8, STEEL, 0.62)
    for x, y, rx, ry in ((7, 56, 6.4, 4.4), (25, 56, 6.4, 4.4), (16, 55, 8, 5.6)):
        blob(canvas, foot, x, y, rx, ry, BROWN, 0.36)
    tufts(canvas, foot, ((30, 8), (2, 7)))
    close(canvas, foot, 16, 14, 2.8)


def seed_frame(canvas):
    """Le châssis à semis : un cadre épais, deux vitres bleu clair à reflet, les plants verts dessous."""
    foot = 28
    lay(canvas, foot, polygon(canvas, ((2, 7), (30, 7), (31, 27), (1, 27))), BROWN, 0.6 - 0.25 * (canvas.ys > 22))
    for left in (4, 17):
        pane = (canvas.xs >= left) & (canvas.xs < left + 11) & (canvas.ys >= 9) & (canvas.ys < 21)
        lay(canvas, foot, pane, BLUE, 0.72, line=False)
        for x, y in ((left + 3, 18), (left + 8, 18.4), (left + 5.6, 14)):
            for side in (-1, 1):
                leaf = ellipse(canvas, x + side * 1.5, y, 2, 1.4, side * -0.5)[0] & pane
                canvas.paint(leaf, LIME[3 if side < 0 else 2])
        streak = pane & (np.abs(canvas.xs + canvas.ys - left - 13) < 1.3)
        canvas.paint(streak, BLUE[4])
    plank(canvas, foot, (3, 23.5), (29, 23.5), 4, TIMBER, 0.6)
    close(canvas, foot, 16, 15, 2.4)


def windrow(canvas):
    """L'andain : un gros boudin de foin en mèches ; bord à bord, il se prolonge."""
    foot = 28
    for y, light, shift_x in ((18, 0.56, 0), (22, 0.5, 4), (26, 0.4, 0)):
        for index in range(-1, 6):
            x = index * 8 + shift_x
            ribbon(canvas, foot, (x - 3, y - 6), (x + 3, y - 4), (x + 8, y + 1), 7.6, GOLD, light + 0.08 * (index % 2))
    for x, y in ((6, 27), (22, 28), (29, 11)):
        ribbon(canvas, foot, (x, y), (x + 2, y - 1), (x + 4, y + 0.6), 1.6, GOLD, 0.8, "stem")
    close(canvas, foot, 16, 15, 2)


# ---------------------------------------------------------------- le pré

def flemish_gate(canvas):
    """La barrière flamande : blanche, un grand Z, des chapeaux bleus aux poteaux."""
    foot = 36
    for y in (12, 21, 30):
        plank(canvas, foot, (4, y), (28, y), 4.4, WHITE, 0.62)
    plank(canvas, foot, (6, 30), (26, 12), 4.2, WHITE, 0.54)
    for x in (3.4, 28.6):
        plank(canvas, foot, (x, 35), (x, 6), 6, WHITE, 0.6)
        blob(canvas, foot, x, 4.6, 3.4, 2.8, BLUE, 0.62)
    tufts(canvas, foot, ((3, 8), (16, 7), (29, 9)))
    close(canvas, foot, 16, 15, 2.4)


def stork_platform(canvas):
    """La cigogne sur son nid : un grand oiseau blanc aux ailes noires, bec et pattes rouges, un nid de grosses branches, un mât."""
    foot = 92
    for side in (-1, 1):
        plank(canvas, foot, (32, 74), (32 + side * 10, 91), 4, BROWN, 0.5)
        plank(canvas, foot, (32, 62), (32 + side * 13, 48), 4, BROWN, 0.5)
    plank(canvas, foot, (32, 91), (32, 48), 8, TIMBER, 0.58)
    blob(canvas, foot, 32, 47, 19, 4.6, BROWN, 0.6)
    for y, half in ((44, 21), (40, 23), (36, 20)):
        for index in range(7):
            x = 32 + (index - 3) / 3 * half * 0.72
            tilt = (index % 3 - 1) * 2.4
            plank(canvas, foot, (x - 6.4, y + tilt), (x + 6.4, y - tilt), 3.4, (BROWN, TIMBER, GOLD)[(index + y // 4) % 3], 0.55)
    for x in (30, 35):
        plank(canvas, foot, (x, 36), (x, 24), 2, RED, 0.6)
    ribbon(canvas, foot, (22, 9), (15, 10), (8, 14), 4.4, RED, 0.6)              # le bec
    blob(canvas, foot, 34, 21, 10.6, 6.6, WHITE, 0.66)
    ribbon(canvas, foot, (28, 21), (21, 17), (24, 8), 6, WHITE, 0.72, "stem")
    for reach, y in ((51, 27), (49, 24), (46, 21)):
        ribbon(canvas, foot, (33, 19), (40, 19), (reach, y), 6, INK, 0.62)
    ribbon(canvas, foot, (28, 18), (36, 13.6), (44, 20), 6.4, WHITE, 0.7)
    blob(canvas, foot, 24, 7.6, 4.4, 4, WHITE, 0.72)
    canvas.paint(ellipse(canvas, 22.8, 7.4, 1, 1.1)[0], INK[0])
    tufts(canvas, foot, ((24, 9), (32, 7), (41, 9)))
    close(canvas, foot, 32, 14, 2.8)


def hand_pump(canvas):
    """La pompe à bras : un gros corps vert, son bras à boule rouge, l'eau qui tombe dans une auge de pierre."""
    foot = 44
    rope(canvas, foot, ((25, 9), (15, 3), (7, 6)), 4, DEEP)
    blob(canvas, foot, 6, 6, 3.4, 3.4, RED, 0.62)
    lay(canvas, foot, polygon(canvas, ((28, 26), (60, 26), (58, 43), (30, 43))), STONE, 0.66 - 0.02 * (canvas.ys - 26) - 0.006 * (canvas.xs - 30))
    blob(canvas, foot, 44, 26, 16, 4.4, STONE, 0.86, contrast=0.16)
    blob(canvas, foot, 44, 26.4, 12.6, 2.9, BLUE, 0.62, contrast=0.2)
    ribbon(canvas, foot, (38, 17), (39, 21), (39, 27), 3.4, BLUE, 0.9, "stem")
    canvas.paint(ellipse(canvas, 39.4, 27, 4, 1.2)[0], WHITE[4])
    rope(canvas, foot, ((24, 15), (34, 11), (38, 18)), 5, DEEP)
    plank(canvas, foot, (23, 42), (23, 10), 10, DEEP, 0.62)
    blob(canvas, foot, 23, 8, 6, 4.6, LIME, 0.6)
    for y in (18, 34):
        plank(canvas, foot, (18.4, y), (27.6, y), 3.4, GOLD, 0.6)
    blob(canvas, foot, 23, 42, 8, 2.6, DEEP, 0.55)
    tufts(canvas, foot, ((13, 8), (61, 8)))
    close(canvas, foot, 36, 25, 2.8)


def willow_faggots(canvas):
    """Les fagots d'osier : trois grosses bottes vues de biais, liées de rouge, les brins qui s'ouvrent au bout."""
    foot = 36
    for x, y, reach in ((12, 28, 36), (18, 19, 36), (22, 10, 30)):
        for index, spread in enumerate((-6, -3, 0, 3, 6)):
            ribbon(canvas, foot, (x + reach - 10, y + spread * 0.4), (x + reach, y + spread * 0.7), (x + reach + 9 - abs(spread) * 0.5, y + spread * 1.2 - 1), 3.6,
                   (LIME, BROWN)[index % 2], 0.5)
        for index, offset in enumerate((4, 1.4, -1.4, -4)):
            plank(canvas, foot, (x, y + offset), (x + reach - 4, y + offset * 0.9), 3.6, (BROWN, TIMBER)[index % 2], 0.4 - 0.05 * offset)
        blob(canvas, foot, x - 1, y, 4, 6, TIMBER, 0.75, contrast=0.2)
        for dy in (-2.6, 0.2, 3):
            canvas.paint(ellipse(canvas, x - 1.4, y + dy, 1.2, 0.8)[0], BROWN[1])
        for at in (0.32, 0.7):
            plank(canvas, foot, (x + reach * at, y - 5), (x + reach * at, y + 5), 3, RED, 0.56)
    tufts(canvas, foot, ((5, 9), (56, 8)))
    close(canvas, foot, 32, 28, 2.6)


def dredge_mound(canvas):
    """Le tas de vase du curage : de grosses mottes sombres et luisantes, des lentilles vertes, une écope."""
    foot = 28
    for x, y, rx, ry in ((12, 23, 11, 5.6), (52, 23, 10, 5.4), (22, 18, 12, 8), (44, 18, 12, 8), (33, 14, 13, 9), (32, 23, 15, 6)):
        blob(canvas, foot, x, y, rx, ry, SOIL, 0.42, contrast=0.4)
    for x, y in ((27, 9), (17, 14), (40, 14)):
        shine(canvas, x, y, 2.4, 0.9, SOIL[4])
    for x, y in ((10, 21), (24, 21), (37, 19), (50, 21), (31, 26), (45, 26), (19, 26)):
        blob(canvas, foot, x, y, 2.4, 1.6, LIME, 0.6)
    plank(canvas, foot, (4, 19), (45, 7), 3.2, TIMBER, 0.62)
    lay(canvas, foot, polygon(canvas, ((44, 2), (57, 1), (59, 8), (48, 11))), STEEL, 0.75 - 0.05 * (canvas.ys - 1))
    close(canvas, foot, 32, 29, 2.4)


# ---------------------------------------------------------------- le village

def handcart(canvas):
    """La charrette à bras : une caisse bleue, deux gros sacs, une grande roue, ses brancards."""
    foot = 60
    for x, ramp in ((31, GOLD), (47, WHITE), (39, TIMBER)):
        blob(canvas, foot, x, 25 if x != 39 else 21, 9, 8, ramp, 0.56)
        blob(canvas, foot, x, 17 if x != 39 else 13, 3.6, 2.4, ramp, 0.7)
    for y in (36, 45):
        plank(canvas, foot, (24, y), (4, y + 8), 3.6, TIMBER, 0.6)
    plank(canvas, foot, (5, 43), (5, 58), 4, BROWN, 0.56)
    body = polygon(canvas, ((19, 29), (59, 29), (57, 47), (21, 47)))
    lay(canvas, foot, body, BLUE, 0.66 - 0.018 * (canvas.ys - 29) - 0.22 * (np.isin(canvas.ys, (35, 41))))
    plank(canvas, foot, (19, 29.5), (59, 29.5), 4.2, BLUE, 0.76)
    for x in (23, 55):
        plank(canvas, foot, (x, 31), (x, 46), 3.4, GOLD, 0.6)
    wheel(canvas, foot, 39, 48, 11.6)
    close(canvas, foot, 36, 25, 2.8)


def bench(canvas):
    """Le banc du village : deux pieds de fonte, des lattes vert vif, le dossier haut."""
    foot = 60
    for x in (5.6, 26.4):
        plank(canvas, foot, (x, 58), (x, 28), 4.6, INK, 0.72)
        blob(canvas, foot, x, 27, 3, 2.8, GOLD, 0.62)
        blob(canvas, foot, x, 58, 4, 2.2, INK, 0.7)
    for y in (32, 38):
        plank(canvas, foot, (3, y), (29, y), 5, LIME, 0.62)
    for y, light in ((46, 0.7), (50.6, 0.5)):
        plank(canvas, foot, (2.6, y), (29.4, y), 5.4, LIME, light)
    for x in (5.6, 26.4):
        for y in (32, 38, 50.6):
            canvas.paint(ellipse(canvas, x, y, 0.9, 0.9)[0], GOLD[3])
    close(canvas, foot, 16, 14, 2.6)


def big_nest(canvas):
    """Le grand nid : une couronne de grosses brindilles, trois œufs bleus tachetés."""
    foot = 28
    blob(canvas, foot, 16, 19, 15, 8.4, BROWN, 0.45)
    blob(canvas, foot, 16, 16, 10.4, 5, SOIL, 0.2, contrast=0.1)
    for x, y in ((10.5, 14), (21.5, 14), (16, 16)):
        blob(canvas, foot, x, y, 4.4, 5.4, BLUE, 0.85, contrast=0.35)
        for dx, dy in ((1.4, -1), (-1, 1.6), (1.6, 2)):
            canvas.paint(ellipse(canvas, x + dx, y + dy, 0.7, 0.7)[0], BLUE[2])
        shine(canvas, x - 1.4, y - 2.4, 0.9, 1.1)
    for index in range(9):
        way = np.pi * (0.02 + index / 8 * 0.96)
        x, y = 16 + np.cos(way) * 13, 19 + np.sin(way) * 5.6
        tilt = (index % 3 - 1) * 2.4
        plank(canvas, foot, (x - 4.4, y + tilt), (x + 4.4, y - tilt), 3, (TIMBER, GOLD, BROWN)[index % 3], 0.56)
    ribbon(canvas, foot, (27, 20), (30, 14), (28, 8), 4.4, WHITE, 0.7)            # une plume
    close(canvas, foot, 16, 14, 2.4)


def upturned_boat(canvas):
    """La barque retournée : une longue coque rouge à clins, ses deux pointes, la quille claire dessus, un aviron contre."""
    foot = 60
    along = (canvas.xs + 0.5 - 32) / 31
    rise = 24 * np.clip(1 - np.abs(along) ** 2.6, 0, 1) ** 0.7                  # la hauteur de la coque, d'une pointe à l'autre
    up = 56 - canvas.ys - 0.5
    hull = (np.abs(along) < 1) & (up > 0) & (up < rise + 3)
    part = up / (rise + 3)
    lay(canvas, foot, hull, RED, 0.32 + 0.55 * part - 0.14 * along, np.stack([along * 0.6, -part * 0.5, np.full(part.shape, 0.7)], -1))
    canvas.paint(hull & ((np.abs(part - 0.45) < 0.03) | (np.abs(part - 0.72) < 0.03)), RED[1])
    lay(canvas, foot, hull & (part < 0.24), WHITE, 0.66 - 0.2 * along)
    plank(canvas, foot, (15, 29.5), (49, 29.5), 4.4, TIMBER, 0.66)
    plank(canvas, foot, (14, 57), (42, 40), 3.2, TIMBER, 0.62)
    paddle = ribbon(canvas, foot, (38, 42.4), (45, 38), (56, 31), 8, TIMBER, 0.66)
    lay(canvas, foot, paddle & (canvas.xs > 48), BLUE, 0.6, line=False)
    tufts(canvas, foot, ((4, 10), (24, 7), (50, 8), (60, 11)))
    close(canvas, foot, 32, 29, 2.8)


PIECES = [
    standing_object("net_drying", 2, 2.5, net_drying), standing_object("oars", 1, 2, oars), standing_object("fish_basket", 1, 1.5, fish_basket),
    standing_object("stop_planks", 2, 1.5, stop_planks), standing_object("decoy_ducks", 1, 1, decoy_ducks), standing_object("mooring_post", 1, 2, mooring_post),
    standing_object("crates_cauliflower", 1, 2, crates_cauliflower), standing_object("crate_empty", 1, 1, crate_empty),
    standing_object("basket_leeks", 1, 2, basket_leeks), standing_object("wheelbarrow", 2, 2, wheelbarrow), standing_object("spade_fork", 1, 2, spade_fork),
    standing_object("seed_frame", 1, 1, seed_frame), standing_object("windrow", 1, 1, windrow), standing_object("flemish_gate", 1, 1.25, flemish_gate),
    standing_object("stork_platform", 2, 3, stork_platform), standing_object("hand_pump", 2, 1.5, hand_pump),
    standing_object("willow_faggots", 2, 1.25, willow_faggots), standing_object("dredge_mound", 2, 1, dredge_mound), standing_object("handcart", 2, 2, handcart),
    standing_object("bench", 1, 2, bench), standing_object("big_nest", 1, 1, big_nest), standing_object("upturned_boat", 2, 2, upturned_boat),
]
