"""Le vieux phare de la Côte d'Opale (lot 3, D15) : une tour ronde badigeonnée sur un socle de pierre, une bande
rouge sous la galerie, un garde-corps de fer, la lanterne vitrée qui éclaire (sa lampe est déclarée au moteur) et
un dôme de cuivre vert-de-gris. Emprise de la carte : 3 × 3 cases ; l'image monte de 4 cases au-dessus.

Vue en trois quarts (charte) : les cercles se voient en ellipses aplaties de FLATTEN. La lumière vient du
nord-ouest : le côté gauche du fût est éclairé, le droit à l'ombre ; la face sud est peinte à la main (charte).
"""
import numpy as np
from kit.canvas import darken, fbm, noise_2d, outline, to_ramp
from kit.charter import CELL, RAMPS
from kit.house_parts import box, dot
from pieces import Piece
from pieces.market import cylinder

WIDTH_CELLS, HEIGHT_CELLS = 3, 7
FLATTEN = 0.42                      # hauteur d'une ellipse au sol / sa largeur
FOOT = HEIGHT_CELLS * CELL - 8      # le pied de l'image, en points
CENTRE = WIDTH_CELLS * CELL / 2
BASE_RADIUS, BASE_TOP = 44, FOOT - 46            # le socle de pierre
TOWER_BOTTOM_RADIUS, TOWER_TOP_RADIUS = 27, 19   # le fût, qui s'affine
GALLERY_Y, GALLERY_RADIUS = 74, 27               # la galerie
LANTERN_TOP, LANTERN_RADIUS = 42, 15             # la lanterne vitrée
LAMP_Y = 57                                      # le cœur de la flamme
DOOR_COLUMN = 1                                  # la porte, sur la colonne du milieu (celle de la carte)


def ellipse_arc(across, centre_y, radius):
    """Le bas d'une ellipse de rayon `radius` centrée en `centre_y`, au point `across` (-1 à 1) de sa largeur."""
    return centre_y + radius * FLATTEN * np.sqrt(np.clip(1 - across ** 2, 0, 1))


def stone_base(canvas):
    """Le socle : un tambour de pierre en assises, son dessus dallé, la porte et ses marches au sud."""
    dx = canvas.xs + 0.5 - CENTRE
    across = np.clip(dx / BASE_RADIUS, -1, 1)
    inside = np.abs(dx) <= BASE_RADIUS
    top_front = ellipse_arc(across, BASE_TOP, BASE_RADIUS)
    bottom_front = ellipse_arc(across, FOOT - BASE_RADIUS * FLATTEN, BASE_RADIUS)
    wall = inside & (canvas.ys >= top_front) & (canvas.ys <= bottom_front)
    cap = inside & (np.abs(canvas.ys - BASE_TOP) <= BASE_RADIUS * FLATTEN * np.sqrt(np.clip(1 - across ** 2, 0, 1)))
    normal, _ = cylinder(canvas, CENTRE, BASE_RADIUS)
    up = bottom_front - canvas.ys
    course = np.floor(up / 7)
    block = np.floor((across * 9 + 0.5 * (course % 2)))
    tone = np.random.default_rng(71).uniform(-0.08, 0.08, (12, 24))[(course % 12).astype(int), (block % 24).astype(int)]
    joint = (up % 7 < 1) | (np.abs((across * 9 + 0.5 * (course % 2)) % 1) < 0.07)
    value = 0.6 - 0.28 * across + tone - 0.22 * joint + 0.06 * (fbm(canvas, 10, 10, 72) - 0.5)
    canvas.paint(wall, to_ramp(value, RAMPS["stone"]), normal=normal, height=np.clip(FOOT - canvas.ys, 0, 255))
    wet = wall & (up < 9 + 6 * fbm(canvas, 7, 3, 73))                                # le pied mouillé, verdi
    canvas.paint(wet & (noise_2d(canvas, 1, 1, 74) > 0.45), to_ramp(0.35 + 0.2 * (noise_2d(canvas, 2, 2, 75)), RAMPS["algae"]))
    slab = np.floor(np.arctan2((canvas.ys - BASE_TOP) / FLATTEN, dx) * 6 / np.pi)
    ring = np.hypot(dx, (canvas.ys - BASE_TOP) / FLATTEN)
    cap_value = 0.72 - 0.15 * across + 0.05 * (slab % 2) - 0.2 * (np.abs(ring - 36) < 1.2) + 0.05 * (fbm(canvas, 8, 8, 76) - 0.5)
    canvas.paint(cap, to_ramp(cap_value, RAMPS["stone"]), normal=np.array([0.0, 0.0, 1.0]), height=FOOT - BASE_TOP)
    # la porte : un arc de pierre, deux vantaux de chêne, trois marches qui avancent sur le sable
    door_centre = DOOR_COLUMN * CELL + CELL // 2
    door_dx = canvas.xs + 0.5 - door_centre
    arch_top = FOOT - 30 - 5 * np.sqrt(np.clip(1 - (door_dx / 9) ** 2, 0, 1))
    frame = (np.abs(door_dx) <= 10) & (canvas.ys >= arch_top - 3) & (canvas.ys <= FOOT - 4)
    leaf = (np.abs(door_dx) <= 7) & (canvas.ys >= arch_top) & (canvas.ys <= FOOT - 4)
    canvas.paint(frame & ~leaf, to_ramp(0.8 - 0.1 * (door_dx > 0), RAMPS["chalk"]))
    plank = ((canvas.xs - door_centre) % 4).astype(int)
    canvas.paint(leaf, to_ramp(0.5 + np.array([-0.18, 0.04, 0.08, 0.0])[plank] - 0.2 * (canvas.ys < arch_top + 3), RAMPS["oak"]))
    canvas.paint(leaf & (np.abs(door_dx) < 0.6), RAMPS["oak"][0])
    for strap_y in (FOOT - 26, FOOT - 11):
        canvas.paint(leaf & (canvas.ys == strap_y) & (np.abs(door_dx) > 1.5), RAMPS["iron"][1])
    dot(canvas, door_centre + 2, FOOT - 17, RAMPS["trefoil"][1])
    for step in range(3):
        stair = box(canvas, door_centre - 11 - step * 2, FOOT - 4 + step * 2, door_centre + 10 + step * 2, FOOT - 3 + step * 2)
        canvas.paint(stair, to_ramp(0.75 - 0.12 * step - 0.15 * (canvas.xs > door_centre), RAMPS["stone"]), normal=np.array([0.0, 0.0, 1.0]), height=4 - step)
    outline(canvas, wall | cap | frame)


def tower(canvas):
    """Le fût badigeonné, ses assises devinées, sa bande rouge, ses deux jours et les coulures de rouille."""
    top, bottom = GALLERY_Y + 2, BASE_TOP
    fraction = np.clip((canvas.ys - top) / (bottom - top), 0, 1)
    radius = TOWER_TOP_RADIUS + (TOWER_BOTTOM_RADIUS - TOWER_TOP_RADIUS) * fraction
    dx = canvas.xs + 0.5 - CENTRE
    across = np.clip(dx / radius, -1, 1)
    shaft = (np.abs(dx) <= radius) & (canvas.ys >= top) & (canvas.ys <= ellipse_arc(across, bottom, radius))
    normal = np.stack([across, np.sqrt(np.clip(1 - across ** 2, 0, 1)), np.full_like(across, 0.12)], -1)
    height = np.clip(FOOT - canvas.ys, 0, 255)
    course = canvas.ys % 9 == 0
    value = 0.66 - 0.32 * across - 0.05 * course + 0.05 * (fbm(canvas, 6, 14, 81) - 0.5)
    canvas.paint(shaft, to_ramp(value, RAMPS["whitewash"]), normal=normal, height=height)
    band_top = GALLERY_Y + round(GALLERY_RADIUS * FLATTEN) + 7                          # sous les corbeaux de la galerie
    band = shaft & (canvas.ys >= band_top) & (canvas.ys < band_top + 14)               # la bande rouge, repeinte
    canvas.paint(band, to_ramp(0.62 - 0.32 * across + 0.04 * (noise_2d(canvas, 3, 3, 82) - 0.5), RAMPS["shutter_red"]), normal=normal, height=height)
    canvas.paint(shaft & (canvas.ys == band_top + 14), RAMPS["shutter_red"][0])
    streak = shaft & ~band & (fbm(canvas, 2, 18, 83) > 0.66) & (canvas.ys > band_top + 15)   # les coulures sous la bande
    darken(canvas, streak, (0.9, 0.86, 0.82))
    for window_x, window_y in ((CENTRE - 7, 112), (CENTRE + 5, 152)):                   # deux jours de l'escalier
        glass = box(canvas, window_x - 2, window_y - 5, window_x + 2, window_y + 5) & ~box(canvas, window_x - 2, window_y - 5, window_x - 2, window_y - 4) & ~box(canvas, window_x + 2, window_y - 5, window_x + 2, window_y - 4)
        canvas.paint(box(canvas, window_x - 3, window_y - 6, window_x + 3, window_y + 6) & shaft, RAMPS["chalk"][6])
        canvas.paint(glass, to_ramp(0.35 + 0.4 * ((canvas.xs + canvas.ys) % 5 == 0), RAMPS["glass"]))
        canvas.paint(box(canvas, window_x - 3, window_y + 6, window_x + 3, window_y + 6), RAMPS["chalk"][4])
        darken(canvas, shaft & box(canvas, window_x - 1, window_y + 7, window_x + 1, window_y + 16) & (noise_2d(canvas, 1, 4, 84) > 0.4), (0.82, 0.76, 0.72))
        outline(canvas, glass)
    outline(canvas, shaft)


def gallery(canvas):
    """La galerie : un plancher de pierre sur corbeaux, le garde-corps de fer dont on voit le devant."""
    dx = canvas.xs + 0.5 - CENTRE
    across = np.clip(dx / GALLERY_RADIUS, -1, 1)
    half_height = GALLERY_RADIUS * FLATTEN * np.sqrt(np.clip(1 - across ** 2, 0, 1))
    deck = (np.abs(dx) <= GALLERY_RADIUS) & (np.abs(canvas.ys - GALLERY_Y) <= half_height)
    rim = (np.abs(dx) <= GALLERY_RADIUS) & (canvas.ys > GALLERY_Y + half_height) & (canvas.ys <= GALLERY_Y + half_height + 4)
    canvas.paint(deck, to_ramp(0.68 - 0.18 * across, RAMPS["stone"]), normal=np.array([0.0, 0.0, 1.0]), height=FOOT - GALLERY_Y)
    canvas.paint(rim, to_ramp(0.5 - 0.25 * across - 0.15 * (canvas.ys > GALLERY_Y + half_height + 2), RAMPS["stone"]))
    corbel = (np.abs(dx) <= GALLERY_RADIUS - 6) & (canvas.ys > GALLERY_Y + half_height + 4) & (canvas.ys <= GALLERY_Y + half_height + 7) & ((canvas.xs % 6) < 3)
    canvas.paint(corbel, to_ramp(0.42 - 0.2 * across, RAMPS["stone"]))
    outline(canvas, deck | rim | corbel)
    return deck, half_height


def railing(canvas, half_height):
    """Le garde-corps : des barreaux de fer fins tous les 4 points sur le devant de la galerie, deux lisses ;
    assez fin pour qu'on voie la galerie au travers, donc sans cerne."""
    dx = canvas.xs + 0.5 - CENTRE
    front_y = GALLERY_Y + half_height
    posts = (np.abs(dx) <= GALLERY_RADIUS - 1) & ((canvas.xs % 4) == 0) & (canvas.ys <= front_y) & (canvas.ys >= front_y - 8)
    rails = (np.abs(dx) <= GALLERY_RADIUS - 1) & (np.abs(canvas.ys - (front_y - 8)) < 1)
    canvas.paint(posts, RAMPS["iron"][1])
    canvas.paint(rails, RAMPS["iron"][2])
    canvas.paint(rails & (dx < -4), RAMPS["slate"][4])                                     # la lisse au soleil


def lantern(canvas):
    """La lanterne : vitres à meneaux de fer, la flamme dorée et son halo, le dôme de cuivre et sa girouette."""
    dx = canvas.xs + 0.5 - CENTRE
    across = np.clip(dx / LANTERN_RADIUS, -1, 1)
    room = (np.abs(dx) <= LANTERN_RADIUS) & (canvas.ys >= LANTERN_TOP) & (canvas.ys <= GALLERY_Y - 2)
    glow = np.exp(-((canvas.xs + 0.5 - CENTRE) ** 2 + ((canvas.ys - LAMP_Y) * 1.3) ** 2) / 60)
    canvas.paint(room, to_ramp(0.3 + 0.75 * glow - 0.15 * across, RAMPS["lamp"]), normal=np.array([0.0, 1.0, 0.0]), height=FOOT - LAMP_Y)
    flame = room & (glow > 0.72)
    canvas.paint(flame, RAMPS["lamp"][4])
    mullions = room & ((np.abs(across * 3) % 1 < 0.12) | (canvas.ys == LANTERN_TOP + 14))
    canvas.paint(mullions, RAMPS["iron"][0])
    canvas.paint(room & (np.abs(across + 0.55) < 0.12) & (canvas.ys < GALLERY_Y - 6), RAMPS["lamp"][4])   # le reflet sur la vitre
    dome = (np.abs(dx) <= LANTERN_RADIUS + 2) & (canvas.ys < LANTERN_TOP) & (
        canvas.ys >= LANTERN_TOP - 16 * np.sqrt(np.clip(1 - (dx / (LANTERN_RADIUS + 2)) ** 2, 0, 1)))
    rib = np.abs((np.arctan2(dx, 6.0) * 4) % 1) < 0.18
    canvas.paint(dome, to_ramp(0.62 - 0.35 * np.clip(dx / (LANTERN_RADIUS + 2), -1, 1) - 0.12 * rib - 0.15 * (canvas.ys > LANTERN_TOP - 3)
                               + 0.05 * (noise_2d(canvas, 2, 2, 91) - 0.5), RAMPS["verdigris"]), normal=np.array([0.0, 0.3, 0.95]), height=FOOT - LANTERN_TOP + 8)
    eave = box(canvas, CENTRE - LANTERN_RADIUS - 3, LANTERN_TOP - 1, CENTRE + LANTERN_RADIUS + 2, LANTERN_TOP + 1)
    canvas.paint(eave, to_ramp(0.4 - 0.2 * np.clip(dx / LANTERN_RADIUS, -1, 1), RAMPS["verdigris"]))
    finial = box(canvas, CENTRE - 1, LANTERN_TOP - 25, CENTRE, LANTERN_TOP - 16)
    canvas.paint(finial, RAMPS["iron"][1])
    canvas.paint(box(canvas, CENTRE - 2, LANTERN_TOP - 19, CENTRE + 1, LANTERN_TOP - 17), RAMPS["trefoil"][1])   # la boule dorée
    canvas.paint(box(canvas, CENTRE - 6, LANTERN_TOP - 26, CENTRE + 4, LANTERN_TOP - 25), RAMPS["iron"][1])     # la girouette
    canvas.paint(box(canvas, CENTRE + 2, LANTERN_TOP - 28, CENTRE + 5, LANTERN_TOP - 26), RAMPS["iron"][2])
    outline(canvas, room | dome | eave | finial)


def draw(canvas):
    stone_base(canvas)
    tower(canvas)
    deck, half_height = gallery(canvas)
    lantern(canvas)
    railing(canvas, half_height)


# Le cœur de la flamme, en cases depuis le bord ouest de l'image et depuis le pied (négatif : au-dessus).
LAMP = (CENTRE / CELL, (LAMP_Y - FOOT) / CELL)
PIECES = [Piece("lighthouse", WIDTH_CELLS, HEIGHT_CELLS, 0, HEIGHT_CELLS - 0.25, False, draw, lamp=LAMP)]
