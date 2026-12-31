"""La flore du marais (lot 4, tâches 19 et 20 ; cahier, « La faune et la flore ») : où pousse chacun des végétaux
dessinés, et les rangs des potagers. Elle s'écrit dans la carte comme une couche de décors à part, une lettre par case
(D22 : `decors`, lue par src/core/carte.js), par-dessus le décor que la légende donne au genre de la case.

Chaque plante pousse là où le tableau du cahier la met, par taches d'un bruit doux (des massifs, jamais un semis
uniforme) : les nénuphars sur les mares calmes, la morène dans les fossés, la sagittaire et le butome au bord de
l'eau ; dans la roselière, des massifs de massettes, d'iris, de rubaniers, de touradons ; sur la berge, les hautes
fleurs et le jonc ; les saules têtards en rang le long des canaux, les aulnes au bois. Une plante qui bloque ne se pose
sur une case praticable que si elle ne coupe aucun passage (can_block du générateur), jamais sur un chemin.
"""
import numpy as np

import shores
import terrain
from terrain import BOARDWALK, CANAL, DEEP, GARDEN, MEADOW, PATH, REEDS, SIZE, STEPS, STREET, TALL_GRASS, WATER, WOOD

# Le rôle de chaque décor (bloquer, flotter, se laisser traverser) est son type dans le jeu de tuiles
# (levels/marsh/tileset.js), et là seulement ; test_generate.test_every_plant_has_its_role le vérifie.
CROPS = ("marsh_carrots", "marsh_cauliflowers", "marsh_leeks", "marsh_lettuces", "marsh_pumpkins", "marsh_beans")
# Là où flottent les nénuphars ; le fossé d'un potager (« marsh_ditch ») reste nu (D24).
CALM_WATERS = ("marsh_pond", "marsh_moat", "marsh_duckweed")
EDGE_WATERS = CALM_WATERS + ("marsh_canal", "marsh_spring")                       # là où poussent sagittaire et butome
# Une lettre par décor posé : les chiffres depuis l'enceinte (lot 5) ; des signes depuis D29 (plus de 62 décors), choisis pour
# passer tels quels dans le JSON de la carte et dans la balise <script> de la page (outils/assembler.py) : ni guillemet,
# ni barre, ni < > &, ni le « . » réservé à la case qui garde le décor de sa légende.
# Depuis le lot 8 (D33, les objets posés), les lettres latines accentuées de À à ÿ, sans × ni ÷ : une seule unité de
# code chacune en JavaScript (src/core/carte.js lit decors.grille[y][x]).
LETTERS = ("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!#$%()*+,-:;=?@[]^_{|}~"
           + "".join(chr(code) for code in range(0xC0, 0x100) if chr(code) not in "×÷"))
PIER_END_HEADINGS = {(0, -1): "n", (0, 1): "s", (1, 0): "e", (-1, 0): "w"}     # le sens d'un ponton de pêche


def near(mask, steps=1):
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


GARDEN_MARGIN = 3                                     # le fossé du potager (2 cases) et sa rive
# Une flore clairsemée (D23 ; avis 3, 8, 17 : « un petit peu plus parsemés », « beaucoup trop d'éléments différents, très
# peu rangés » ; le modèle, (122, 146) : « quelques nénuphars, quelques roseaux »).
SPECIES_SQUARE = 8                                    # la fenêtre (où qu'elle tombe) où se compte le mélange des espèces (D23)
SPECIES_LIMIT = {"terre": 3, "eau": 2}                # au plus, dans une fenêtre : sur la terre (roselière comprise), sur l'eau
LILY_SHARE = 0.045                                    # la part de l'eau calme et libre (open_water) sous les nénuphars
LILIES = ("marsh_white_lily", "marsh_yellow_lily")
LILY_BED = (2, 6)                                     # les cases d'un herbier
REEDBED_SPAN = 7                                      # le côté du carré de roseaux qu'un trou d'eau perce toujours


def open_reedbeds(zone):
    """La roselière s'ouvre (D23 ; avis 17 : en (23, 22), « complètement bloqué par des quantités énormes de
    végétation ») : un chenal d'eau libre le long de chaque platelage, qu'aucun roseau ne touche, et des trous d'eau de
    1 à 4 cases — aucun carré plein de roseaux de REEDBED_SPAN cases de côté. Écrit dans `zone`, avant les sols."""
    rng = np.random.default_rng(93)
    zone[(zone == REEDS) & near(zone == BOARDWALK, 1)] = WATER
    span = REEDBED_SPAN
    total = np.pad((zone == REEDS).cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    full = total[span:, span:] - total[:-span, span:] - total[span:, :-span] + total[:-span, :-span] == span * span
    for top, left in rng.permutation(np.argwhere(full)):
        if not (zone[top:top + span, left:left + span] == REEDS).all():
            continue                                  # un trou voisin l'a déjà percé
        hole = [(top + rng.integers(2, span - 2), left + rng.integers(2, span - 2))]
        for _ in range(rng.integers(1, 4)):
            y, x = hole[rng.integers(len(hole))]
            dy, dx = STEPS[rng.integers(len(STEPS))]
            if 0 <= y + dy < SIZE and 0 <= x + dx < SIZE and zone[y + dy, x + dx] == REEDS:
                hole.append((y + dy, x + dx))
        for cell in hole:
            zone[cell] = WATER


def has_room(names, layers, layer, name, x, y):
    """Toute fenêtre de SPECIES_SQUARE cases de côté qui contient (x, y) accueille-t-elle `name` sans mêler plus de
    SPECIES_LIMIT[layer] espèces de sa couche (`layers` : la couche de chaque plante posée) ? Les fenêtres qui la
    contiennent sont toutes celles du carré de 2 × SPECIES_SQUARE - 1 cases centré sur elle."""
    span = SPECIES_SQUARE
    top, left = max(0, y - span + 1), max(0, x - span + 1)
    box, mine = names[top:y + span, left:x + span], layers[top:y + span, left:x + span] == layer
    species = sorted(set(box[mine].tolist()) | {name})
    if len(species) <= SPECIES_LIMIT[layer]:
        return True                                   # tout le carré tient : chaque fenêtre aussi
    presence = np.array([mine & (box == kind) for kind in species], dtype=int)
    presence[species.index(name), y - top, x - left] = 1
    total = np.pad(presence.cumsum(1).cumsum(2), ((0, 0), (1, 0), (1, 0)))
    rows = np.arange(box.shape[0] - span + 1)[:, None]
    columns = np.arange(box.shape[1] - span + 1)[None, :]
    counts = (total[:, rows + span, columns + span] - total[:, rows, columns + span]
              - total[:, rows + span, columns] + total[:, rows, columns])
    return int((counts > 0).sum(axis=0).max()) <= SPECIES_LIMIT[layer]


def plant(names, layers, layer, name, mask, x=None, y=None):
    """Pose `name` sur les cases libres du masque (ou sur la seule case (x, y)), là où chaque fenêtre a de la place."""
    cells = np.argwhere(mask) if x is None else [(y, x)]
    for cell_y, cell_x in cells:
        if not names[cell_y, cell_x] and has_room(names, layers, layer, name, cell_x, cell_y):
            names[cell_y, cell_x] = name
            layers[cell_y, cell_x] = layer


def lily_beds(afloat, rng, barred):
    """Les herbiers de nénuphars : des groupes de LILY_BED cases sur l'eau calme et libre (`afloat`), qui ne se touchent
    pas (pas même en coin), épars, un peu plus serrés là où le bruit doux les rassemble, jusqu'à en couvrir LILY_SHARE.
    Aucun ne prend une case de `barred` (l'enceinte et ce que couvrent ses images) : sa part de l'eau se reporte sur
    les herbiers suivants. Rend leurs cases, une liste par herbier."""
    taken = np.zeros(afloat.shape, dtype=bool)
    beds, count, target = [], 0, round(LILY_SHARE * afloat.sum())
    afloat = afloat & ~barred
    order = 0.4 * terrain.smooth_noise(9, 51) + rng.random(afloat.shape)
    free = lambda y, x: afloat[y, x] and not taken[max(0, y - 1):y + 2, max(0, x - 1):x + 2].any()
    for y, x in sorted(map(tuple, np.argwhere(afloat)), key=lambda cell: -order[cell]):
        if count >= target or not free(y, x):
            continue
        bed, size = [(y, x)], rng.integers(LILY_BED[0], LILY_BED[1] + 1)
        while len(bed) < min(size, target - count):
            around = [(cell_y + dy, cell_x + dx) for cell_y, cell_x in bed for dy, dx in STEPS
                      if 0 < cell_y + dy < SIZE - 1 and 0 < cell_x + dx < SIZE - 1 and (cell_y + dy, cell_x + dx) not in bed
                      and free(cell_y + dy, cell_x + dx)]
            if not around:
                break
            bed.append(around[rng.integers(len(around))])
        if len(bed) >= LILY_BED[0]:
            for cell in bed:
                taken[cell] = True
            beds.append(bed)
            count += len(bed)
    return beds


def open_water(zone):
    """Les cases d'eau dont les 8 voisines sont de l'eau : un décor posé à plat n'y passe sur aucune terre (D24 : le
    bord d'une terre déborde sur la case d'eau voisine)."""
    wet = np.pad(np.isin(zone, (WATER, DEEP, CANAL)), 1, constant_values=True)
    inside = np.ones(zone.shape, dtype=bool)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            inside &= wet[1 + dy:zone.shape[0] + 1 + dy, 1 + dx:zone.shape[1] + 1 + dx]
    return inside


def count_pieces(mask):
    """Le nombre de morceaux d'un petit masque (4 voisins)."""
    done, pieces = np.zeros_like(mask), 0
    for start in zip(*np.nonzero(mask)):
        if done[start]:
            continue
        pieces += 1
        done[start], stack = True, [start]
        while stack:
            y, x = stack.pop()
            for dy, dx in STEPS:
                if 0 <= y + dy < mask.shape[0] and 0 <= x + dx < mask.shape[1] and mask[y + dy, x + dx] and not done[y + dy, x + dx]:
                    done[y + dy, x + dx] = True
                    stack.append((y + dy, x + dx))
    return pieces


def place_flora(zone, soils, walk, keep_clear, can_block, walls_clear, openings):
    """Le décor de flore de chaque case ("" : celui de la légende). `walk` (les cases praticables, objets posés compris)
    est mis à jour à chaque plante qui bloque ; `keep_clear` : les cases qu'aucune plante ne prend (les chemins des
    lieux, le départ) ; `can_block(walk, x, y)` : la règle du générateur qui garde chaque passage ; `walls_clear` :
    l'emprise de l'enceinte et une case autour, où rien ne flotte non plus (art/maps/ramparts.py, Front.footing) ;
    `openings` : les passages ouverts (D85), où l'arrosoir d'un potager ne se pose pas."""
    names = np.full((SIZE, SIZE), "", dtype=object)
    rng = np.random.default_rng(404)
    chance = rng.random((SIZE, SIZE))
    layers = np.full((SIZE, SIZE), "", dtype=object)  # la couche de chaque plante d'accent posée : « terre », « eau »
    water = np.isin(zone, (WATER, CANAL))
    land = np.isin(zone, terrain.WALKABLE)
    crossing = near(np.isin(zone, (BOARDWALK, STREET, PATH)), 1)        # l'eau sous un ponton, au bord d'un chemin
    open_edge = water & near(land | (zone == REEDS), 1) & ~crossing
    reed_shore = (zone == REEDS) & near(land, 1)
    reed_open = (zone == REEDS) & near(water, 1)
    soil_is = lambda kinds: np.isin(soils, kinds)

    # Sur l'eau : des herbiers de nénuphars épars sur l'eau calme, une pincée de morène à deux cases du bord, sagittaires
    # et butomes çà et là au bord. Les décors posés à plat restent sur l'eau libre (open_water). Chaque espèce ne pousse
    # que là où son carré a de la place (plant) : un coin du marais a sa poignée d'espèces, pas toutes.
    afloat = water & soil_is(CALM_WATERS) & open_water(zone) & ~crossing
    colour = terrain.smooth_noise(25, 52)                 # une couleur d'herbier par grande étendue
    # Rien ne flotte sur l'emprise de l'enceinte : la case du pied d'une tour coupait un herbier en deux (lot 5, tâche 34).
    for bed in lily_beds(afloat, rng, walls_clear):
        name = "marsh_white_lily" if colour[bed[0]] > 0.5 else "marsh_yellow_lily"
        for y, x in bed:
            plant(names, layers, "eau", name, None, x, y)
    lilies = names != ""
    plant(names, layers, "eau", "marsh_frogbit",
          afloat & ~near(lilies, 1) & near(~np.isin(zone, (WATER, DEEP, CANAL)), 2) & (chance < 0.1))
    edge = open_edge & soil_is(EDGE_WATERS)
    # Le long de la berge fauchée d'une grande mare (D23), où l'on se promène, l'eau du bord est plus fournie.
    mown_bank = (soils == "marsh_meadow_mown") & keep_clear & near(np.isin(zone, (WATER, DEEP)), shores.POND_BANK_WIDTH)
    along_bank = near(mown_bank, 1)
    arrowheads, rushes = np.where(along_bank, 0.16, 0.07), np.where(along_bank, 0.26, 0.11)
    plant(names, layers, "eau", "marsh_arrowhead", edge & (chance < arrowheads))
    plant(names, layers, "eau", "marsh_flowering_rush", edge & (chance >= arrowheads) & (chance < rushes))
    # Les espèces de réserve (D53), là où il reste de la place : les massettes fines au bord, les scirpes plus au large,
    # les hottonies le long des canaux et des mares couvertes de lentilles.
    offshore = water & near(open_edge, 1) & ~crossing & ~walls_clear & soil_is(EDGE_WATERS)
    plant(names, layers, "eau", "marsh_water_violet", edge & soil_is(("marsh_canal", "marsh_duckweed")) & (terrain.smooth_noise(3, 66) > 0.6))
    plant(names, layers, "eau", "marsh_narrow_bulrush", edge & (terrain.smooth_noise(3, 64) > 0.66))
    plant(names, layers, "eau", "marsh_club_rush", offshore & (terrain.smooth_noise(3, 65) > 0.66))

    # Les saules têtards d'abord, qui font des rangs (plus bas) ; puis, dans la roselière (des roseaux, par défaut) : des
    # massifs de massettes, les iris sur sa lisière, rubaniers et touradons du côté de l'eau libre.
    reed_species = [("marsh_bulrush", (zone == REEDS) & (terrain.smooth_noise(3, 61) > 0.84)),
                    ("marsh_iris", reed_shore & (terrain.smooth_noise(3, 62) > 0.66)),
                    ("marsh_bur_reed", reed_open & (terrain.smooth_noise(3, 63) > 0.74)),
                    ("marsh_tussock", reed_open & (chance < 0.35))]      # 35 % : les étangs nettoyés (D86) ont moins de lisière

    # Au bois, des aulnes parmi les saules cendrés (le décor du bois, par défaut).
    names[(zone == WOOD) & (terrain.smooth_noise(5, 81) > 0.55)] = "marsh_alder"

    # Sur la berge (à deux cases de l'eau ou des roseaux) : le jonc, qui se traverse, et les massifs de hautes fleurs ;
    # autour d'une grande mare, au-delà de sa berge fauchée (D23), qu'ils bordent du côté de la terre.
    bank = (np.isin(zone, (MEADOW, TALL_GRASS)) & (near(water | (zone == REEDS), 2) | along_bank)
            & ~keep_clear)
    beside_way = near(np.isin(zone, (PATH, BOARDWALK, STREET)), 1)
    species = terrain.smooth_noise(6, 72)
    flowers = bank & ~beside_way & (terrain.smooth_noise(3, 71) > np.where(along_bank, 0.45, 0.62))
    # Les saules têtards : en rang le long des canaux, et du côté de la terre le long du chemin de halage (l'herbe rase
    # gardée libre au bord d'un canal, D23), un toutes les quatre cases ; les premiers posés, pour que le rang tienne.
    towpath = (soils == "marsh_meadow_mown") & keep_clear & near(zone == CANAL, shores.TOWPATH_WIDTH)
    lining = (near(zone == CANAL, 1) & ~near(zone == CANAL, 0)) | (near(towpath, 1) & ~towpath)
    pollards = np.isin(zone, (MEADOW, TALL_GRASS)) & lining & ~beside_way & ~keep_clear

    def plant_blocking(candidates):
        """Une plante qui bloque, case par case : jamais là où elle couperait un passage (can_block)."""
        for name, x, y in candidates:
            if walk[y, x] and not names[y, x] and can_block(walk, x, y) and has_room(names, layers, "terre", name, x, y):
                plant(names, layers, "terre", name, None, x, y)
                walk[y, x] = False

    # Les rangs de saules, puis la berge (le jonc, les hautes fleurs) avant le cœur de la roselière : la berge foisonne
    # (test_banks_teem) dans la poignée d'espèces que chaque fenêtre accepte.
    plant_blocking([("marsh_pollard_willow", x, y) for y, x in np.argwhere(pollards) if (x + 2 * y) % 4 == 0])
    plant(names, layers, "terre", "marsh_soft_rush", bank & (terrain.smooth_noise(2, 73) > 0.74))
    plant(names, layers, "terre", "marsh_water_mint", bank & near(water, 1) & (terrain.smooth_noise(2, 74) > 0.78))      # D53
    plant_blocking([("marsh_loosestrife" if species[y, x] < 0.38 else "marsh_meadowsweet" if species[y, x] < 0.58
                     else "marsh_yellow_loosestrife" if species[y, x] < 0.66 else "marsh_hemp_agrimony", x, y) for y, x in np.argwhere(flowers)])
    for name, mask in reed_species:
        plant(names, layers, "terre", name, mask)
    # Les potagers (tâche 20, D24) : un rang de légumes une rangée sur deux, sur la terre seule (l'allée et le liseré
    # de l'abri sont des pelouses, gardées libres) ; chaque bout de rang de trois cases a son légume. Un légume se
    # traverse (son type, levels/marsh/tileset.js) : on marche dans les rangs, on y cueillera. L'arrosoir, qui bloque,
    # attend au premier bout de rang où le potager et son fossé restent d'un seul tenant (la règle de la case seule,
    # can_block, le refuserait contre le fossé).
    rows = (zone == GARDEN) & ~keep_clear & (np.arange(SIZE)[:, None] % 2 == 0)
    for bed in terrain.islands(zone == GARDEN):
        top, left = (max(0, min(cells) - GARDEN_MARGIN) for cells in zip(*bed))
        bottom, right = (min(SIZE, max(cells) + GARDEN_MARGIN + 1) for cells in zip(*bed))
        box = (slice(top, bottom), slice(left, right))
        pieces = count_pieces(walk[box])
        has_can, stretches = False, {}
        for y, x in sorted(cell for cell in bed if rows[cell]):
            if not walk[y, x] or names[y, x]:
                continue
            if not has_can and not openings[y, x]:
                walk[y, x] = False
                has_can = count_pieces(walk[box]) == pieces
                walk[y, x] = not has_can
                if has_can:
                    names[y, x] = "marsh_watering_can"
                    continue
            stretch = stretches.setdefault((y, x // 3), len(stretches))        # chaque bout de rang, le légume suivant
            names[y, x] = CROPS[stretch % len(CROPS)]
    return names


def board_directions(zone, jetties, bridges):
    """Le sens de chaque planche (BOARDWALK) : True quand on la traverse d'est en ouest (D22). Un platelage va droit
    (D23) : chaque planche suit la plus longue suite de planches qui la traverse, en ligne ou en colonne (au coin d'un
    virage, le tronçon qui continue) ; un pont (`bridges`, ses cases (y, x)) est un seul ouvrage, du sens du plus long
    côté de son cadre (à égalité, celui de la plupart de ses planches) ; un ponton de pêche suit son sens, sa
    plate-forme comprise."""
    boards = zone == BOARDWALK
    east_west = np.zeros(zone.shape, dtype=bool)
    for y, x in np.argwhere(boards):
        runs = []
        for step_x, step_y in ((1, 0), (0, 1)):
            length = 1
            for side in (1, -1):
                distance = 1
                while 0 <= x + step_x * distance * side < SIZE and 0 <= y + step_y * distance * side < SIZE \
                        and boards[y + step_y * distance * side, x + step_x * distance * side]:
                    length, distance = length + 1, distance + 1
            runs.append(length)
        east_west[y, x] = runs[0] > runs[1]
    for cells in bridges:
        rows, cols = {y for y, _ in cells}, {x for _, x in cells}
        majority = sum(east_west[y, x] for y, x in cells) * 2 > len(cells)
        for y, x in cells:
            east_west[y, x] = len(cols) > len(rows) if len(cols) != len(rows) else majority
    for end_x, end_y, step_x, step_y in jetties:
        along = step_x != 0
        distance = 0
        while boards[end_y - step_y * distance, end_x - step_x * distance]:
            east_west[end_y - step_y * distance, end_x - step_x * distance] = along
            distance += 1
        for cell_x, cell_y in terrain.jetty_platform(end_x, end_y, step_x, step_y):      # la plate-forme, en travers
            east_west[cell_y, cell_x] = along
    return east_west


def lay_works(names, zone, bridges, jetties, east_west):
    """Les ouvrages de bois, sur chaque planche (BOARDWALK) : les ponts des canaux et des douves (`bridges`, des listes
    de cases (y, x)), le bout de chaque ponton de pêche (`jetties` : leur bout (x, y, sens)), ailleurs le ponton (le
    fossé d'un potager se passe sur une levée de terre, D24) ; chacun dans son sens (`east_west`, board_directions) :
    « …_eo » d'est en ouest."""
    boards = zone == BOARDWALK
    names[boards] = "marsh_pier"
    for cells in bridges:
        for y, x in cells:
            names[y, x] = "marsh_bridge"
    for y, x in np.argwhere(boards & east_west):
        names[y, x] = names[y, x] + "_eo"
    for end_x, end_y, step_x, step_y in jetties:                # le bout, tourné vers le large : son sens dans son nom
        names[end_y, end_x] = "marsh_pier_end_" + PIER_END_HEADINGS[(step_x, step_y)]


def encode(names):
    """La couche de décors dans la grammaire de la carte (comme les courants, D21) : une lettre par décor, « . » pour
    une case qui garde le décor de sa légende."""
    used = sorted({name for name in names.ravel() if name})
    assert len(used) <= len(LETTERS), used
    letter_of = {name: LETTERS[index] for index, name in enumerate(used)}
    grid = ["".join(letter_of.get(name, ".") for name in row) for row in names]
    return {"legende": {letter: name for name, letter in letter_of.items()}, "grille": grid}


def counts(names):
    """Combien de cases porte chaque décor de la flore."""
    used, number = np.unique(names[names != ""].astype(str), return_counts=True)
    return {str(name): int(count) for name, count in zip(used, number)}
