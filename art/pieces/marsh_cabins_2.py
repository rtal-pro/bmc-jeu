"""Les cinq cabanes de bois du marais (lot 7, D32), chacune racontant son métier : le pêcheur de Flotte, le passeur de
bacôves, le garde, la cabane abandonnée, le ramasseur de gadoue. Deux ne se ressemblent pas : gouttière sur la face sud,
pignon sur la face sud ou toit en croupe ; planches goudronnées, à clins délavées, vert sombre sur brique, grises de
vieillesse, crottées de vase ; pannes rouges, carton bitumé, tuile plate, tuiles moussues et crevées, chaume.
L'emprise (4 × 3 cases), la porte (colonne 2, abordée par le sud) et le pied viennent de pieces/marsh_cabins.py.
"""
import numpy as np
from kit.canvas import darken, fbm, grow, noise_2d, outline, shift, to_ramp
from kit.charter import RAMPS
from kit.house_parts import shutter_panel
from kit.marsh_house import brick_wall
from kit.marsh_house_extras import lantern
from kit.strokes import ellipse
from pieces import marsh_cabins_3 as props
from pieces.marsh_cabins import (CABIN_IMAGE, FACADE, MUD, UP, at_lot, board_wall, box, cabin_window, chimney_stack, clapboard_wall,
                                 construction_piece, eaves_roof, finish, gable_front, hipped_roof, lot_of, mud_cake, plank_door, rod)


def rotated_box(canvas, pivot_x, pivot_y, width, height, angle):
    """Un rectangle accroché par son coin haut gauche (pivot) et tourné de `angle` (radians, sens des aiguilles d'une
    montre à l'écran) : (masque, u, v) où u, v sont les coordonnées du point dans le rectangle, en points."""
    dx, dy = canvas.xs + 0.5 - pivot_x, canvas.ys + 0.5 - pivot_y
    along = dx * np.cos(angle) + dy * np.sin(angle)
    down = -dx * np.sin(angle) + dy * np.cos(angle)
    return (along >= 0) & (along < width) & (down >= 0) & (down < height), along, down


def hanging_door(canvas, centre, foot, width, height, angle, seed):
    """La porte qui pend à son seul gond du haut : l'embrasure noire derrière, le vantail de planches grises de travers,
    une traverse, la penture tordue, le jour qui passe au-dessus."""
    x0, top = centre - width // 2, foot - height
    trim = box(canvas, x0 - 2, top - 3, x0 + width + 1, foot - 1)
    canvas.paint(trim, to_ramp(0.5 - 0.25 * (canvas.xs > centre) + 0.1 * (noise_2d(canvas, 1, 5, seed) - 0.5), RAMPS["sandstone"]), normal=FACADE)
    doorway = box(canvas, x0, top, x0 + width - 1, foot - 1)
    canvas.paint(doorway, to_ramp(0.12 + 0.3 * (canvas.ys - top) / height * (canvas.xs < centre), RAMPS["cave_dark"]))
    outline(canvas, trim)
    leaf, along, down = rotated_box(canvas, x0, top + 1, width, height - 3, angle)
    local = np.floor(along) % 5
    rail = (np.abs(down - 7) <= 1) | (np.abs(down - (height - 12)) <= 1)
    value = 0.58 + 0.12 * (noise_2d(canvas, 1, 7, seed + 1) - 0.5) - 0.22 * ((local == 4) & ~rail) + 0.12 * rail - 0.15 * (along > width * 0.6)
    canvas.paint(leaf, to_ramp(value, RAMPS["sandstone"]), normal=FACADE)
    canvas.paint(leaf & (fbm(canvas, 5, 5, seed + 2) > 0.66), to_ramp(0.5 + 0.2 * (noise_2d(canvas, 1, 1, seed + 3) - 0.5), RAMPS["moss_wool"]))
    canvas.paint(leaf & (np.abs(down - 7) < 0.6) & (along < width * 0.55), RAMPS["sandstone_rust"][2])
    darken(canvas, shift(leaf, 1, 2) & ~leaf & doorway, (0.6, 0.6, 0.72))
    outline(canvas, leaf)
    sill = box(canvas, x0 - 4, foot, x0 + width + 3, foot + 3)
    canvas.paint(sill, to_ramp(0.62 - 0.15 * (canvas.ys - foot), RAMPS["stone"]), normal=UP, height=2)
    canvas.paint(sill & (canvas.xs > centre + 3) & (canvas.ys == foot), RAMPS["moss_wool"][3])
    outline(canvas, sill)


# 1. Le pêcheur de Flotte : planches goudronnées, pannes rouges, le séchoir à filets, les nasses, la rame, le seau.

FISHER_WALL, FISHER_RISE = 50, 28


def draw_cabin_fisher(canvas):
    lot = lot_of("marsh_cabin_fisher", CABIN_IMAGE)
    x0, x1 = lot.west + 44, lot.east - 5
    wall = box(canvas, x0, lot.foot - FISHER_WALL, x1, lot.foot - 1)
    board_wall(canvas, wall, lot.foot, x0, x1, "tar", 722, sheen=0.16, base=0.6)
    eaves_roof(canvas, x0, x1, lot.foot, FISHER_WALL, lot.depth, FISHER_RISE, "roof_tile", 723, wall_mask=wall)
    meshes = props.net_rack(canvas, lot.west + 5, lot.west + 36, lot.foot - 10, lot.foot - 114, 724)
    glass = cabin_window(canvas, x1 - 26, lot.foot - 44, x1 - 12, lot.foot - 30, "whitewash", 725)
    shutter_panel(canvas, x1 - 10, lot.foot - 44, lot.foot - 30, RAMPS["shutter_red"], "right", glass)
    plank_door(canvas, lot.door, lot.foot, 18, 38, "boat_blue", 726)
    props.landing_net(canvas, (x0 + 25, lot.foot + 1), (x0 + 17, lot.foot - 40))
    props.fish_trap(canvas, x0 + 5, lot.foot - 16, 21, 5.6, -1, "oak", 727)
    props.fish_trap(canvas, x0 - 2, lot.foot - 5, 24, 6.4, -1, "ochre", 728)
    props.fish_trap(canvas, x0 + 9, lot.foot + 1, 20, 5.2, -1, "ochre", 729)
    props.bucket(canvas, lot.door + 18, lot.foot + 5, "slate", "eel")
    props.oar(canvas, (x1 + 3, lot.foot + 2), (x1 + 12, lot.foot - 88))
    finish(canvas, [(lot.west + 20, lot.foot - 9, 18, 2), (x0 + 11, lot.foot + 4, 15, 2), (lot.door + 19, lot.foot + 6, 7, 1.5)])
    canvas.rgba[meshes] = 0                                                              # le sol se voit entre les mailles
    canvas.relief[meshes] = False


# 2. Le passeur de bacôves : planches à clins bleu-gris délavé, carton bitumé, la cloche sur sa potence, la ruie, le
# panneau « PASSEUR », la bouée.

FERRY_WALL, FERRY_RISE = 50, 34


def draw_cabin_ferry(canvas):
    lot = lot_of("marsh_cabin_ferry", CABIN_IMAGE)
    rng = np.random.default_rng(731)
    x0, x1 = lot.door - 44, lot.door + 43
    gable_front(canvas, x0, x1, lot.foot, FERRY_WALL, FERRY_RISE, lot.depth, "tarred", 731,
                lambda mask: clapboard_wall(canvas, mask, lot.foot, x0, x1, "sandstone_blue", 732, peel=0.3, bare="sandstone"))
    props.sign_board(canvas, "PASSEUR", lot.door, lot.foot - FERRY_WALL - 14)
    cabin_window(canvas, x0 + 9, lot.foot - 42, x0 + 23, lot.foot - 28, "whitewash", 733, curtain="shutter_blue")
    plank_door(canvas, lot.door, lot.foot, 18, 38, "shutter_red", 734)
    props.lifebuoy(canvas, x1 - 15, lot.foot - 32)
    props.rope_coil(canvas, x1 - 12, lot.foot + 2)                                     # la corde lovée au pied du mur
    props.bell_gallows(canvas, lot.west + 6, lot.foot - 6, lot.foot - 118, 24, 735)
    ruie = rod(canvas, (x1 + 4, lot.foot - 1), (x1 - 1, lot.foot - 160), 2, "wood", 0.72)          # la longue perche, contre la rive
    fork = box(canvas, x1 + 2, lot.foot - 4, x1 + 6, lot.foot) & ((canvas.xs == x1 + 2) | (canvas.xs == x1 + 6) | (canvas.ys == lot.foot - 4))
    canvas.paint(fork, RAMPS["iron"][2])
    outline(canvas, ruie | fork)
    props.weeds(canvas, lot.west + 1, lot.west + 14, lot.foot - 4, rng, "flowers", 6)          # l'herbe de la rive au pied du poteau
    finish(canvas, [(lot.west + 7, lot.foot - 5, 10, 2), (x1 - 12, lot.foot + 3, 8, 1.5)])


# 3. Le garde : soubassement de brique, planches vert sombre, tuile plate, la souche qui fume, la lanterne, le tableau
# d'affichage, les jumelles et les bottes au seuil, le bois du poêle.

KEEPER_WALL, KEEPER_RISE = 54, 28
KEEPER_STACK = (34, 45, 68, 98)           # la souche : x0, x1, son haut, son pied sur le pan sud, en points dans l'image
KEEPER_LANTERN = (114, 172)               # le cœur de la lanterne, en points dans l'image


def draw_cabin_keeper(canvas):
    lot = lot_of("marsh_cabin_keeper", CABIN_IMAGE)
    rng = np.random.default_rng(741)
    x0, x1 = lot.west + 6, lot.east - 6
    wall = box(canvas, x0, lot.foot - KEEPER_WALL, x1, lot.foot - 1)
    board_wall(canvas, wall, lot.foot, x0, x1, "shutter_green", 742, pitch=7, base=0.4)
    plinth = wall & (canvas.ys >= lot.foot - 14)
    brick_wall(canvas, plinth, lot.foot, x0, x1, "brick", 743)
    canvas.paint(wall & (canvas.ys == lot.foot - 15), RAMPS["whitewash"][5], normal=UP)
    canvas.paint(wall & (canvas.ys == lot.foot - 16), RAMPS["shutter_green"][3])
    south, _, _ = eaves_roof(canvas, x0, x1, lot.foot, KEEPER_WALL, lot.depth, KEEPER_RISE, "flat_tile", 744, wall_mask=wall)
    stack_x0, stack_x1, stack_top, stack_foot = KEEPER_STACK
    chimney_stack(canvas, stack_x0, stack_x1, stack_top, stack_foot, 745, "brick", roof=south)
    cabin_window(canvas, x0 + 8, lot.foot - 44, x0 + 25, lot.foot - 28, "whitewash", 746, curtain="shutter_red")
    props.notice_board(canvas, x0 + 34, lot.foot - 48, x0 + 58, lot.foot - 18, rng)
    plank_door(canvas, lot.door, lot.foot, 18, 39, "shutter_green", 747)
    lantern(canvas, *KEEPER_LANTERN)
    props.binoculars(canvas, KEEPER_LANTERN[0] + 8, lot.foot - 40)
    props.log_pile(canvas, x1 - 15, x1 + 2, lot.foot + 1, 3, 748)
    props.boots(canvas, lot.door + 12, lot.foot + 5, "boat_green")
    finish(canvas, [(lot.door + 18, lot.foot + 5, 8, 1.5), (x1 - 6, lot.foot + 2, 11, 2)])


# 4. La cabane abandonnée : faîtage affaissé, toit crevé sur ses chevrons, planches arrachées ou de travers, porte qui
# pend, vitre cassée, lierre qui grimpe jusque sur le toit, orties et fleurs des friches. Une ruine romantique.

RUIN_WALL, RUIN_RISE = 46, 26


def draw_cabin_ruin(canvas):
    lot = lot_of("marsh_cabin_ruin", CABIN_IMAGE)
    rng = np.random.default_rng(751)
    x0, x1 = lot.west + 10, lot.east - 8
    wall = box(canvas, x0, lot.foot - RUIN_WALL, x1, lot.foot - 1)
    board_wall(canvas, wall, lot.foot, x0, x1, "sandstone", 752, pitch=7, battens=False, base=0.62)
    up = lot.foot - 1 - canvas.ys
    canvas.paint(wall & (up < 20) & (fbm(canvas, 6, 5, 753) * 26 > up + 3), to_ramp(0.45 + 0.3 * (noise_2d(canvas, 1, 1, 754) - 0.5), RAMPS["moss_wool"]))
    gaps = wall & (((canvas.xs >= x0 + 14) & (canvas.xs <= x0 + 20) & (up < 31)) | ((canvas.xs >= x1 - 23) & (canvas.xs <= x1 - 10) & (up < 39)))
    canvas.paint(gaps, to_ramp(0.1 + 0.35 * ((canvas.xs + up // 3) % 9 == 0) * (up > 8), RAMPS["cave_dark"]))
    outline(canvas, gaps)
    board, along, down = rotated_box(canvas, x1 - 22, lot.foot - 40, 6, 33, -0.22)             # la planche qui pend à un clou
    canvas.paint(board, to_ramp(0.6 + 0.1 * (noise_2d(canvas, 1, 6, 755) - 0.5) - 0.2 * (along > 4) + 0.12 * (along < 1), RAMPS["sandstone"]), normal=FACADE)
    darken(canvas, shift(board, 1, 2) & ~board & wall, (0.6, 0.6, 0.72))
    outline(canvas, board)
    south, north, ridge = eaves_roof(canvas, x0, x1, lot.foot, RUIN_WALL, lot.depth, RUIN_RISE, "roof_tile", 756, sag=7, wall_mask=wall)
    roof = south | north
    hole_x, hole_y = x0 + 66, lot.foot - RUIN_WALL - 33
    blob = np.hypot((canvas.xs + 0.5 - hole_x) / 22, (canvas.ys + 0.5 - hole_y) / 14) + 0.45 * (fbm(canvas, 4, 4, 760) - 0.5)
    hole = south & (blob < 1)
    rim = grow(hole, 2) & ~hole & south                                                        # le bord : bouts de tuiles cassées
    canvas.paint(rim, to_ramp(0.5 + 0.3 * shift(hole, -2, 0) - 0.3 * shift(hole, 2, 0) + 0.2 * (canvas.xs % 7 < 2), RAMPS["roof_tile"]))
    faded = canvas.rgba[roof, :3].astype(float)                                                # les tuiles fanées par les hivers
    canvas.rgba[roof, :3] = np.clip(faded * 0.62 + faded.mean(axis=1, keepdims=True) * 0.26 + np.array([4, 10, 14]), 0, 255).astype(np.uint8)
    canvas.paint(roof & ~rim & (fbm(canvas, 7, 7, 757) > 0.6), to_ramp(0.45 + 0.4 * (noise_2d(canvas, 1, 1, 758) - 0.5), RAMPS["moss_wool"]))
    canvas.paint(roof & ~rim & (fbm(canvas, 4, 4, 759) > 0.76), RAMPS["gorse"][0])
    down = (canvas.ys - (hole_y - 14)) / 28
    floor_light = (noise_2d(canvas, 4, 12, 761) > 0.45) & (down > 0.45)
    canvas.paint(hole, to_ramp(0.1 + 0.25 * down, RAMPS["cave_dark"]))
    canvas.paint(hole & floor_light, to_ramp(0.2 + 0.4 * (down - 0.45) + 0.1 * (canvas.xs % 3 == 0), RAMPS["fen_earth"]))  # le plancher au soleil
    rafters = hole & (((canvas.xs - x0) % 13) < 3)                                             # les chevrons
    canvas.paint(rafters, to_ramp(0.66 + 0.2 * (((canvas.xs - x0) % 13) == 0) - 0.3 * (((canvas.xs - x0) % 13) == 2)
                                  + 0.1 * (noise_2d(canvas, 1, 6, 762) - 0.5), RAMPS["oak"]), normal=UP, height=lot.foot - canvas.ys)
    laths = hole & (np.abs((canvas.ys % 7) - 1) < 1) & (noise_2d(canvas, 11, 1, 763) > 0.3)    # les liteaux, certains cassés
    canvas.paint(laths, to_ramp(0.7 - 0.35 * (canvas.ys % 7 == 2), RAMPS["wood"]), normal=UP, height=lot.foot - canvas.ys)
    canvas.paint(shift(laths, 2, 1) & hole & ~laths & ~rafters, RAMPS["cave_dark"][0])
    fern = np.zeros(canvas.xs.shape, bool)                                                     # une jeune pousse de sureau dans le trou
    for angle in (-1.0, -0.4, 0.3, 0.9):
        leaf = ellipse(canvas, hole_x + 9 + 6 * np.sin(angle), hole_y + 10 - 5 * np.cos(angle), 2.2, 4.5, angle)[0]
        canvas.paint(leaf, to_ramp(0.62 - 0.2 * angle, RAMPS["leaf"]), normal=UP)
        fern |= leaf
    outline(canvas, fern)
    outline(canvas, hole | rim)
    for slip_x in (x0 + 18, x0 + 30, x1 - 6):                                                  # des tuiles glissées à l'égout
        slipped = ellipse(canvas, slip_x, lot.foot - RUIN_WALL + 3, 3, 1.6, 0.3)[0]
        canvas.paint(slipped, to_ramp(0.75 - 0.3 * (canvas.ys > lot.foot - RUIN_WALL + 3), RAMPS["sandstone_rust"]))
        outline(canvas, slipped)
    cabin_window(canvas, x0 + 26, lot.foot - 40, x0 + 41, lot.foot - 26, "sandstone", 764, broken=True)
    hanging_door(canvas, lot.door, lot.foot, 18, 38, 0.15, 765)
    props.ivy(canvas, wall | roof, x0 + 5, lot.foot, 118, 20, rng, 0.62)
    props.ivy(canvas, wall | roof, x1 - 3, lot.foot, 52, 9, rng, 0.45)
    props.weeds(canvas, x0 - 4, x0 + 30, lot.foot + 3, rng, "nettle", 9)
    props.weeds(canvas, x1 - 36, x1 + 6, lot.foot + 3, rng, "nettle", 6)
    props.weeds(canvas, x0 + 30, x1 - 30, lot.foot + 4, rng, "flowers", 7)
    props.tile_shards(canvas, [(lot.door - 30, lot.foot + 4), (lot.door + 22, lot.foot + 5), (x1 - 4, lot.foot + 3)], rng)
    bird_x = x0 + 22
    props.blackbird(canvas, bird_x, ridge[0, bird_x] - 3)
    finish(canvas)


# 5. Le ramasseur de gadoue : planches brutes crottées de vase grise jusqu'à mi-hauteur, toit de chaume en croupe, la
# brouette pleine de vase, les deux grèpes, les seaux, les bottes.

MUD_WALL, MUD_RISE = 48, 30


def draw_cabin_mud(canvas):
    lot = lot_of("marsh_cabin_mud", CABIN_IMAGE)
    x0, x1 = lot.west + 24, lot.east - 8
    wall = box(canvas, x0, lot.foot - MUD_WALL, x1, lot.foot - 1)
    clapboard_wall(canvas, wall, lot.foot, x0, x1, "wood", 762, pitch=7)
    mud_cake(canvas, wall, lot.foot, 24, 763)
    hipped_roof(canvas, x0, x1, lot.foot, MUD_WALL, lot.depth, MUD_RISE, 34, "thatch", 764, overhang=6, wall_mask=wall)
    cabin_window(canvas, x0 + 8, lot.foot - 42, x0 + 22, lot.foot - 28, "oak", 765)
    leaf = plank_door(canvas, lot.door, lot.foot, 18, 38, "work_brown", 766)
    mud_cake(canvas, leaf, lot.foot, 11, 767)
    props.grepe(canvas, (x1 - 6, lot.foot + 1), (x1 + 4, lot.foot - 106), 768)
    props.grepe(canvas, (x1 + 1, lot.foot + 2), (x1 + 10, lot.foot - 94), 769)
    props.wheelbarrow(canvas, lot.west + 1, lot.foot + 3, 770)
    props.boots(canvas, lot.door - 22, lot.foot + 5, "rubber", mud=True)
    props.bucket(canvas, lot.door + 17, lot.foot + 5, "slate", "mud")
    props.bucket(canvas, lot.door + 29, lot.foot + 6, "oak", "mud", height=9, half_top=5)
    splash = (canvas.ys > lot.foot) & (canvas.ys < lot.foot + 7) & (fbm(canvas, 4, 2, 771) > 0.62) & (canvas.rgba[..., 3] == 0)   # la vase tombée au pied
    canvas.paint(splash & (canvas.xs > x0) & (canvas.xs < x1), to_ramp(0.5 + 0.2 * (noise_2d(canvas, 1, 1, 772) - 0.5), RAMPS[MUD]), normal=UP, height=1)
    finish(canvas, [(lot.west + 22, lot.foot + 3, 18, 2), (lot.door + 23, lot.foot + 6, 12, 1.5)])


KEEPER_LOT = lot_of("marsh_cabin_keeper", CABIN_IMAGE)
PIECES = [
    construction_piece("marsh_cabin_fisher", CABIN_IMAGE, draw_cabin_fisher),
    construction_piece("marsh_cabin_ferry", CABIN_IMAGE, draw_cabin_ferry),
    construction_piece("marsh_cabin_keeper", CABIN_IMAGE, draw_cabin_keeper, lamp=at_lot(KEEPER_LOT, *KEEPER_LANTERN),
                       smoke=(at_lot(KEEPER_LOT, (KEEPER_STACK[0] + KEEPER_STACK[1]) // 2 + 0.5, KEEPER_STACK[2] - 8),)),
    construction_piece("marsh_cabin_ruin", CABIN_IMAGE, draw_cabin_ruin),
    construction_piece("marsh_cabin_mud", CABIN_IMAGE, draw_cabin_mud),
]
