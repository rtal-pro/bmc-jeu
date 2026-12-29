"""Les huit eaux du marais et son courant (lot 3, D21 ; cahier, « L'eau, le cœur du marais »). Le genre d'une case
(terrain.py) dit qu'elle est de l'eau ; son sol dit laquelle, et le moteur en tire sa couleur et sa clarté
(levels/marsh/tileset.js, waterSoil). Le courant de chaque case est écrit dans la carte, comme la grille.

- Le sens du marais : l'eau entre au nord-ouest, traverse par les canaux et sort au sud-est. Les canaux coulent, plus
  vite au milieu qu'au bord et sous les ponts ; les fossés des potagers et ceux de la ville tournent lentement autour
  de ce qu'ils entourent ; les mares et l'étang dorment.
- Les ouvrages règlent l'eau : à chaque vanne (marsh_plan.WEIRS), une petite chute qui bouillonne sur le canal ; son
  dessin, une vanne à volant en travers du canal (lot 7, D32), est un décor posé sur l'eau.
"""
import numpy as np
from soils import near, without_crumbs
from terrain import (BOARDWALK, CANAL, DEEP, FOUNTAIN, MUD, REEDS, SIZE, WATER, canal_cells, garden_masks, grid_x,
                     grid_y, smooth_noise)

WET = (WATER, DEEP, CANAL, REEDS, BOARDWALK, FOUNTAIN)
POND, DEEP_POND, CANAL_WATER, DITCH = "marsh_pond", "marsh_deep_pond", "marsh_canal", "marsh_ditch"
DUCKWEED, MUDDY, SPRING, MOAT = "marsh_duckweed", "marsh_muddy_water", "marsh_spring", "marsh_moat"
DUCKWEED_SHARE = 0.70            # le seuil du bruit doux au-dessus duquel une mare se couvre de lentilles
DUCKWEED_PERIOD, DUCKWEED_SEED = 7, 91
MUD_REACH = 3                    # l'eau trouble : à moins de 3 cases de la gadoue,
MUD_POND_REACH = 9               # et toute la mare de Gadoue (le lieu « B »), à 9 cases de son centre
SPRING_REACH = 4                 # la source du lavoir : l'eau à moins de 4 cases du lieu « H »
DITCH_SPEED, MOAT_SPEED = 0.15, 0.12
BRIDGE_RUSH = 1.4                # sous un pont, le canal se serre et court plus vite
SIDE_SLOW = 0.45                 # au bord d'un canal, le courant perd jusqu'à 45 % de sa vitesse
WEIR_BOIL, WEIR_REACH = 0.9, 2   # le remous d'une vanne, sur sa case et les 2 pas suivants
SPRING_BOIL = 0.35
# Les lettres de la grille des courants ; « . » : l'eau dort (ou ce n'est pas de l'eau).
FLOW_LETTERS = [chr(code) for code in range(33, 127) if chr(code) not in '."\\']
DIRECTIONS = 16                  # le sens écrit à 22,5° près ; le moteur lisse le courant d'une case à l'autre
SPEED_STEP, BOIL_STEP = 0.1, 0.1


def lay_waters(zone, plan, soils, canal_trace, moat_water):
    """Le sol de chaque case d'eau, écrit dans `soils` ; rend la source du lavoir (x, y)."""
    wet = np.isin(zone, WET)
    soils[wet] = POND
    soils[zone == DEEP] = DEEP_POND
    still = wet & np.isin(zone, (WATER, REEDS))
    reeds_near = near(zone == REEDS, 1) & ~(zone == REEDS)
    score = smooth_noise(DUCKWEED_PERIOD, DUCKWEED_SEED) + 0.2 * reeds_near
    soils[without_crumbs(still & (score > DUCKWEED_SHARE))] = DUCKWEED
    mud_x, mud_y = place_of(plan, "B")
    mud_pond = np.hypot(grid_x - mud_x, grid_y - mud_y) < MUD_POND_REACH
    soils[wet & (near(zone == MUD, MUD_REACH) | mud_pond) & ~canal_trace] = MUDDY
    for centre in plan.GARDENS:
        ring, _ = garden_masks(centre)
        soils[ring & wet] = DITCH
    soils[moat_water & wet] = MOAT
    soils[canal_trace & wet] = CANAL_WATER
    soils[zone == FOUNTAIN] = SPRING
    spring_x, spring_y = place_of(plan, "H")
    distance = np.hypot(grid_x - spring_x, grid_y - spring_y)
    soils[wet & (distance < SPRING_REACH)] = SPRING
    source = np.unravel_index(np.argmin(np.where(wet, distance, np.inf)), distance.shape)
    return int(source[1]), int(source[0])


def place_of(plan, letter):
    """La case d'un lieu du plan, par sa lettre."""
    return next((x, y) for place_letter, x, y, _, _ in plan.PLACES if place_letter == letter)


def flow_field(zone, plan, soils, source):
    """Le courant de chaque case : un tableau (taille, taille, 3) de (x, y) en cases par seconde et du remous."""
    flow = np.zeros((SIZE, SIZE, 3))
    for canal in plan.CANALS:
        base_x, base_y = canal["flow"]
        speed, sense = float(np.hypot(base_x, base_y)), 1.0 if base_x + base_y >= 0 else -1.0
        for x, y, offset, half, (heading_x, heading_y) in canal_cells(canal):
            if soils[y, x] != CANAL_WATER:
                continue
            local = speed * (1 - SIDE_SLOW * (abs(offset) / (half + 1)) ** 2) * (BRIDGE_RUSH if zone[y, x] == BOARDWALK else 1)
            flow[y, x, :2] = sense * local * heading_x, sense * local * heading_y
    for centre in plan.GARDENS:
        ring = garden_masks(centre)[0] & (soils == DITCH)
        turn(flow, ring, centre, DITCH_SPEED)
    turn(flow, soils == MOAT, plan.MOAT[:2], MOAT_SPEED)
    for weir_x, weir_y in plan.WEIRS:
        canal = canal_of(plan, weir_x, weir_y)
        along = (lambda x, y: x) if canal["axis"] == "we" else (lambda x, y: y)
        start = along(weir_x, weir_y)
        for x, y, _, _, _ in canal_cells(canal):
            if 0 <= along(x, y) - start <= WEIR_REACH and soils[y, x] == CANAL_WATER:
                flow[y, x, 2] = WEIR_BOIL
    source_x, source_y = source
    flow[source_y, source_x, 2] = SPRING_BOIL
    return flow


def canal_of(plan, x, y):
    """Le canal qui passe sur la case (x, y)."""
    return next(canal for canal in plan.CANALS if any(cell[:2] == (x, y) for cell in canal_cells(canal)))


def sluices(plan):
    """Le dessin de chaque vanne (lot 7, D32), posé comme un décor sur l'eau : [(x, y, pièce)]. Sur un canal du nord au
    sud, l'ouvrage court d'ouest en est sur le rang de la vanne, à la case du milieu ; sur un canal d'ouest en est, il
    monte vers le nord depuis la dernière case d'eau au sud, son pied sur elle (le héros de la berge sud passe devant)."""
    placed = []
    for weir_x, weir_y in plan.WEIRS:
        canal = canal_of(plan, weir_x, weir_y)
        if canal["axis"] == "ns":
            placed.append((weir_x, weir_y, plan.SLUICE_PIECES["ns"]))
        else:
            south = max(y for x, y, _, _, _ in canal_cells(canal) if x == weir_x)
            placed.append((weir_x, south, plan.SLUICE_PIECES["we"]))
    return placed


def wreck_cell(zone, plan):
    """La case de l'épave (coin G, lot 7, D32) : l'eau libre la plus proche du coin, au milieu de 5 × 3 cases d'eau de
    mare (ni canal, ni roselière) ; le décor y remplace ce que la flore y avait posé."""
    _, corner_x, corner_y, _, _ = next(place for place in plan.PLACES if place[0] == "G")
    pond = np.isin(zone, (WATER, DEEP))
    best = None
    for y in range(2, SIZE - 2):
        for x in range(3, SIZE - 3):
            if pond[y - 1:y + 2, x - 2:x + 3].all():
                gap = abs(x - corner_x) + abs(y - corner_y)
                if best is None or gap < best[0]:
                    best = (gap, x, y)
    return best[1:] if best else None


def turn(flow, mask, centre, speed):
    """L'eau du masque tourne autour du centre, à vitesse lente : (x, y) → la perpendiculaire au rayon."""
    centre_x, centre_y = centre
    away_x, away_y = grid_x - centre_x, grid_y - centre_y
    radius = np.maximum(np.hypot(away_x, away_y), 1e-6)
    flow[mask, 0] = -speed * (away_y / radius)[mask]
    flow[mask, 1] = speed * (away_x / radius)[mask]


def encode(flow):
    """La grille des courants et sa légende : une lettre par courant arrondi (sens à 22,5°, vitesse à 0,1 case par
    seconde, remous à 0,1), « . » pour l'eau qui dort."""
    legend, letters, rows = {}, iter(FLOW_LETTERS), []
    for y in range(SIZE):
        row = []
        for x in range(SIZE):
            flow_x, flow_y, boil = flow[y, x]
            speed = round(float(np.hypot(flow_x, flow_y)) / SPEED_STEP) * SPEED_STEP
            boil = round(float(boil) / BOIL_STEP) * BOIL_STEP
            if speed == 0 and boil == 0:
                row.append(".")
                continue
            angle = round(float(np.arctan2(flow_y, flow_x)) / (2 * np.pi / DIRECTIONS)) * (2 * np.pi / DIRECTIONS)
            value = (round(speed * np.cos(angle), 3) + 0.0, round(speed * np.sin(angle), 3) + 0.0, round(boil, 2))
            if value not in legend:
                legend[value] = next(letters)
            row.append(legend[value])
        rows.append("".join(row))
    return {"legende": {letter: list(value) for value, letter in legend.items()}, "grille": rows}
