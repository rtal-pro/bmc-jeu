"""Les sols peints du marais (lot 2 ; cahier, « Les nouveaux jeux de tuiles » et « La variété des surfaces
planes ») : le sol de chaque case, tiré de son genre et de sa place. Le genre (terrain.py) dit ce qu'est la case pour
le jeu (eau, chemin, prairie) ; le sol dit comment elle est peinte. Les sols sont ceux de levels/marsh/tileset.js.

- Le genre donne le sol : la prairie fleurie (FLOWERS), le sous-bois de saules (WOOD), la terre du potager (GARDEN).
- La berge : la terre naturelle au bord de l'eau, sur une ou deux cases selon un bruit doux ; le sol de roselière là
  où cette eau porte des roseaux.
- Le talus des remparts : le terre-plein herbu au revers du mur, côté ville (dehors, l'eau des douves touche le mur),
  sur les cases de cour qui le longent.
- La ville : la place (le rectangle du plan), les rues (les chemins du plan prolongés dans l'enceinte), les cours
  (le reste de l'enceinte) ; le pavé herbu, de la mousse dans les joints, au pied des murs et du talus.
- Les humeurs (D20 ; leur sol de base est écrit dans leur pièce, lu dans l'index) : chaque grande surface (prairie,
  chemin, gadoue, cours) est
  partagée entre son sol et ses humeurs par des bruits doux, en plaques de quelques cases de large ; une plaque de
  moins de MIN_PATCH cases rend ses cases au sol de base (une humeur se voit par plaques, pas par miettes).
"""
import pathlib

import numpy as np
import piece_index
from terrain import (CANAL, DEEP, FLOWERS, GARDEN, MEADOW, MUD, PATH, RAMPART, REEDS, STREET, TALL_GRASS, WATER, WOOD,
                     grid_x, grid_y, islands, smooth_noise)

# Les sols de la terre ; ceux de l'eau viennent de waters.py (lot 3, D21).
KIND_SOILS = {MEADOW: "marsh_meadow", TALL_GRASS: "marsh_meadow", WOOD: "marsh_willow_floor",
              FLOWERS: "marsh_meadow_flowers", MUD: "marsh_mud", GARDEN: "marsh_garden_soil", PATH: "marsh_path",
              STREET: "marsh_yard", RAMPART: "opal_rock"}
BANK_KINDS = (MEADOW, TALL_GRASS, MUD)                 # la terre naturelle que l'eau mouille (l'îlot fleuri reste fleuri)
SHORE_WATER = (WATER, DEEP, CANAL, REEDS)
# Chaque humeur et sa graine de bruit ; son sol de base est celui de sa pièce (mood_of), lu dans l'index des pièces.
# Le sol de base a un avantage (BASE_LEAD) : il garde la plus grande part de sa surface.
MOOD_SEEDS = {"marsh_meadow_flowers": 81, "marsh_meadow_mown": 82, "marsh_pasture": 83, "marsh_track": 84,
              "marsh_cracked_mud": 85, "marsh_slabs": 86}
PIECE_INDEX = pathlib.Path(__file__).resolve().parents[2] / "src" / "da" / "pieces_index.js"
# D23 : la ville n'a qu'un pavé (pas de dalles par plaques), et la gadoue craque sur son pourtour sec (lay_mud), pas
# au hasard d'un bruit : ni l'un ni l'autre n'a d'humeur.
CITY_PAVING = "marsh_yard"
WEEDY_PAVING = "marsh_weedy_yard"                               # son humeur au pied des murs (tâche 36)
LIGHT_WEEDY_PAVING = "marsh_weedy_yard_light"                   # et son second rang, plus léger (tâche 41, D29)
WITHOUT_MOODS = (CITY_PAVING, "marsh_mud")
MOODS = {}                                                      # le sol de base → ((humeur, graine), ...)
for mood, base in piece_index.moods(PIECE_INDEX).items():
    if base not in WITHOUT_MOODS and mood.startswith("marsh_"):     # l'index porte aussi les humeurs des autres zones (D130)
        MOODS.setdefault(base, []).append((mood, MOOD_SEEDS[mood]))
MOOD_PERIOD = 9                                                 # une bosse de bruit toutes les 9 cases
BASE_LEAD = 0.12
MIN_PATCH = 9                                                   # la plus petite plaque d'humeur, en cases


def near(mask, radius):
    """Les cases à moins de `radius` cases (en carré) d'une case du masque."""
    grown = mask.copy()
    for dy in range(-radius, radius + 1):
        for dx in range(-radius, radius + 1):
            grown |= np.roll(np.roll(mask, dy, axis=0), dx, axis=1)
    return grown


GATE_FORECOURT = 7                                              # le parvis pavé derrière une porte, en cases


def lay_soils(zone, plan, route_cells, gates, lawns):
    """Le sol de chaque case (un tableau de noms). `gates` : le milieu de chaque porte de l'enceinte ; `lawns` : les
    cases d'herbe rase (le chemin de halage, les abords des constructions ; D23)."""
    soils = np.empty(zone.shape, dtype=object)
    for kind, soil in KIND_SOILS.items():
        soils[zone == kind] = soil
    # La berge brune est celle des canaux et des roseaux (D23) : autour d'une mare seule, la prairie va jusqu'à l'eau
    # (Rodolphe : « autour des mares, qu'il y ait toujours une petite bordure verte »), sans bande brune plus loin
    # (relecture du lot 4 bis, test_brown_banks_follow_canals_and_reeds).
    water = np.isin(zone, (CANAL, REEDS))
    ponds = np.isin(zone, (WATER, DEEP))
    width = smooth_noise(6, 71)                                  # la berge s'élargit et se resserre au fil de l'eau
    # Deux cases au moins, trois où le bruit l'élargit : sur un ruban d'une case, les quatre carreaux de chaque case
    # sont des bords, et ni la parité (D20) ni les détails n'y paraissent (test_narrow_soils_get_full_tiles).
    shore = (near(water, 2) & (width > 0.3)) | (near(water, 3) & (width > 0.72))
    # Là où un canal ou des roseaux bordent aussi une mare, la case qui touche la mare reste verte.
    bank = with_full_corners(np.isin(zone, BANK_KINDS) & shore & ~near_four(ponds, 1) & ~lawns)
    reed_ground = bank & near(zone == REEDS, 2)
    soils[with_full_corners(bank & ~reed_ground)] = "marsh_bank"      # un bout de ruban brun d'une case reste prairie
    soils[reed_ground] = "marsh_reed_ground"
    square_x, square_y, square_w, square_h = plan.SQUARE
    square = ((grid_x >= square_x) & (grid_x < square_x + square_w) & (grid_y >= square_y)
              & (grid_y < square_y + square_h))
    town = zone == STREET                                        # les rues, les ruelles et les cours : CITY_PAVING (D23)
    soils[town & square] = "marsh_square"
    # Le talus longe le mur, mais derrière une porte la rue entre dans la ville sur un parvis pavé (Rodolphe, (104, 80) :
    # « il y a de l'herbe qui coupe le pavé »).
    forecourt = np.zeros(zone.shape, dtype=bool)
    for gate_x, gate_y in gates:
        forecourt |= (np.abs(grid_x - gate_x) <= GATE_FORECOURT) & (np.abs(grid_y - gate_y) <= GATE_FORECOURT)
    talus = town & ~route_cells & ~square & ~forecourt & near(zone == RAMPART, 2)
    soils[without_crumbs(talus)] = "marsh_rampart_bank"
    # L'herbe dans les joints près des murs (tâche 36) : le pavé qui touche le talus ou le mur, puis le rang suivant,
    # plus léger (tâche 41), hors du parvis d'une porte et de la place.
    walls = (soils == "marsh_rampart_bank") | (zone == RAMPART)
    soils[(soils == CITY_PAVING) & near(walls, 1) & ~forecourt & ~square] = WEEDY_PAVING
    soils[(soils == CITY_PAVING) & near(walls, 2) & ~forecourt & ~square] = LIGHT_WEEDY_PAVING   # « deux rangs en dégradé »
    soils[lawns] = "marsh_meadow_mown"                           # avant les humeurs : elles se partagent le reste
    lay_moods(soils)
    lay_mud(zone, soils)
    return soils


def lay_mud(zone, soils):
    """La gadoue a un sens (D23 ; Rodolphe : « à l'intérieur ce qui est humide, une bordure extérieure un peu
    craquelée ») : humide au cœur et au bord de l'eau, craquelée sur les cases à 2 cases au plus d'une terre sèche
    (ni gadoue ni eau) qui ne touchent pas l'eau."""
    mud = zone == MUD
    water = np.isin(zone, SHORE_WATER)
    dry = ~mud & ~water
    cracked = mud & near_four(dry, 2) & ~near_four(water, 1)
    soils[mud] = "marsh_mud"
    soils[cracked] = "marsh_cracked_mud"


def near_four(mask, steps):
    """Les cases à `steps` pas (4 voisins) au plus d'une case du masque, sans repli sur les bords."""
    grown = mask.copy()
    for _ in range(steps):
        step = grown.copy()
        step[1:] |= grown[:-1]
        step[:-1] |= grown[1:]
        step[:, 1:] |= grown[:, :-1]
        step[:, :-1] |= grown[:, 1:]
        grown = step
    return grown


def lay_moods(soils):
    """Partage chaque grande surface entre son sol et ses humeurs (MOODS) : chaque case prend celui dont le bruit doux
    est le plus haut, puis les plaques d'humeur trop petites rendent leurs cases au sol de base."""
    for base, moods in MOODS.items():
        surface = soils == base
        scores = [smooth_noise(MOOD_PERIOD, 80) + BASE_LEAD] + [smooth_noise(MOOD_PERIOD, seed) for _, seed in moods]
        winner = np.argmax(np.stack(scores), axis=0)
        for index, (mood, _) in enumerate(moods, start=1):
            soils[without_crumbs(surface & (winner == index))] = mood


def with_full_corners(mask, passes=2):
    """Le masque sans ses cases qui ne touchent aucun coin entouré de quatre cases du masque : elles n'auraient que
    des carreaux de bord (un bout de ruban d'une case). Deux passes : en retirer en isole d'autres."""
    kept = mask.copy()
    for _ in range(passes):
        full_corner = kept[:-1, :-1] & kept[1:, :-1] & kept[:-1, 1:] & kept[1:, 1:]
        touched = np.zeros_like(kept)
        for dy in (0, 1):
            for dx in (0, 1):
                touched[dy:dy + full_corner.shape[0], dx:dx + full_corner.shape[1]] |= full_corner
        kept &= touched
    return kept


def without_crumbs(mask):
    """Le masque sans ses morceaux de moins de MIN_PATCH cases."""
    kept = mask.copy()
    for cells in islands(mask):
        if len(cells) < MIN_PATCH:
            kept[tuple(np.array(cells).T)] = False
    return kept
