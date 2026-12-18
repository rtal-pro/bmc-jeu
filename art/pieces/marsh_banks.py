"""Les fleurs des berges et des prairies humides du marais (lot 4, tâche 18 ; cahier, « La faune et la flore ») :
les touches de couleur pure de juin, toutes ouvertes ensemble.

- Semées dans l'herbe, qui se traversent (16 × 16 points, comme les fleurs de la côte, opal_plants.grass_flowers) :
  le populage (des coupes jaune d'or sur des feuilles rondes luisantes), la cardamine des prés (de petites croix
  rose pâle).
- En hautes touffes, qui bloquent (une case sur une case et demie) : la salicaire (des épis fuchsia), la
  reine-des-prés (une écume de fleurs crème), l'eupatoire chanvrine (des têtes plates rose poudré).
- L'herbe haute du marais, qui se traverse (touffes, comme le jonc) : la canche cespiteuse, une touffe de brins fins
  sous un voile de panicules argent violacé.
"""
import numpy as np
from kit.canvas import CELL, to_ramp
from kit.charter import RAMPS
from kit.strokes import bezier, contact_shadow, dome_normal, ellipse, stroke
from pieces import Piece
from pieces.marsh_plants import FENS, RUSH_FOOT, UP, leaf_blade
from pieces.opal_plants import grass_flowers, standing

FORB_FOOT = 1.5 * CELL - 3            # le pied des hautes touffes, en points


def leafy_stem(canvas, rng, x, foot, top, lean):
    """Une tige feuillée : la tige, et des paires de feuilles lancéolées qui s'écartent en montant."""
    stem, _ = stroke(canvas, bezier((x, foot), (x + lean * 0.4, (foot + top) / 2), (x + lean, top)), 1.3)
    canvas.paint(stem, RAMPS["fen"][3], normal=UP, height=standing(canvas, foot))
    for step in range(3):
        at = 0.25 + 0.22 * step
        base_x, base_y = x + lean * at, foot + (top - foot) * at
        for side in (-1, 1):
            leaf, along = stroke(canvas, bezier((base_x, base_y), (base_x + side * 3, base_y - 3), (base_x + side * 6, base_y - 1)), 2.2, 0.6)
            canvas.paint(leaf, to_ramp(0.25 + 0.3 * along + 0.1 * (side < 0) + rng.uniform(0, 0.08), RAMPS["fen_cool"]),
                         normal=UP, height=standing(canvas, foot))


def loosestrife(seed):
    """La salicaire : quatre tiges dressées, chacune terminée par un long épi de fleurs fuchsia, plus pâle en haut."""
    def draw(canvas):
        rng = np.random.default_rng(seed)
        contact_shadow(canvas, ellipse(canvas, 16, FORB_FOOT, 9, 2)[0], alpha=80)
        for x, lean, height in ((11, -3, 40), (16, 0, 44), (21, 3, 38), (14, 1, 33)):
            top = FORB_FOOT - height
            leafy_stem(canvas, rng, x, FORB_FOOT, top + 12, lean * 0.7)
            for step in range(13):                                   # l'épi : des fleurettes de part et d'autre, effilé en haut
                y = top + step * 1.25
                for side in (-1, 1):
                    if rng.random() < 0.2:
                        continue                                     # un trou dans l'épi
                    spread = (0.6 + 1.6 * min(step, 8) / 8) * side + rng.uniform(-0.4, 0.4)
                    bloom, major, minor = ellipse(canvas, x + lean + spread, y, 1.25, 1.05)
                    value = 0.35 + 0.3 * (side < 0) + 0.2 * (step < 3) + 0.15 * rng.random() - 0.2 * (major > 0.3)
                    canvas.paint(bloom, to_ramp(value, RAMPS["ragged_robin"]), normal=dome_normal(major, minor), height=FORB_FOOT - y)
    return draw


def meadowsweet(seed):
    """La reine-des-prés : des tiges rougeâtres, des feuilles découpées, et une écume de petites fleurs crème."""
    def draw(canvas):
        rng = np.random.default_rng(seed)
        contact_shadow(canvas, ellipse(canvas, 16, FORB_FOOT, 9, 2)[0], alpha=80)
        for x, lean, height in ((12, -4, 38), (18, 2, 42), (22, 5, 34)):
            top = FORB_FOOT - height
            leafy_stem(canvas, rng, x, FORB_FOOT, top + 6, lean)
            for _ in range(26):                                      # la mousse de fleurs, en nuage irrégulier
                fx, fy = x + lean + rng.normal(0, 3.2), top + rng.normal(0, 2.2)
                bloom, major, minor = ellipse(canvas, fx, fy, 1.4, 1.2)
                canvas.paint(bloom, to_ramp(0.5 + 0.3 * (major + minor < 0) - 0.25 * (fy > top + 2) + 0.15 * rng.random(), RAMPS["chalk_warm"]),
                             normal=dome_normal(major, minor), height=FORB_FOOT - fy)
    return draw


def hemp_agrimony(seed):
    """L'eupatoire chanvrine : des tiges robustes, de larges feuilles, des têtes plates de fleurs rose poudré."""
    def draw(canvas):
        rng = np.random.default_rng(seed)
        contact_shadow(canvas, ellipse(canvas, 16, FORB_FOOT, 9, 2)[0], alpha=80)
        for _ in range(8):
            leaf_blade(canvas, 16 + rng.uniform(-5, 5), FORB_FOOT, rng.uniform(-10, 10), rng.uniform(10, 18), rng.uniform(-2, 2),
                       3.0, 0.08, rng.uniform(0, 1), FENS)
        for x, lean, height in ((11, -3, 36), (17, 1, 41), (22, 4, 33)):
            top = FORB_FOOT - height
            leafy_stem(canvas, rng, x, FORB_FOOT, top + 3, lean)
            for _ in range(16):                                      # la tête plate : un bouquet de petites houppes
                angle, reach = rng.uniform(0, 2 * np.pi), np.sqrt(rng.uniform(0, 1))
                fx, fy = x + lean + np.cos(angle) * reach * 4.5, top + 1 + np.sin(angle) * reach * 2.2
                tuft_mask, major, minor = ellipse(canvas, fx, fy, 1.2, 1.0)
                ramp = RAMPS["clover_flower"] if rng.random() < 0.7 else RAMPS["thrift"][1:]
                canvas.paint(tuft_mask, to_ramp(0.45 + 0.3 * (np.sin(angle) < 0) - 0.2 * major + 0.1 * rng.random(), ramp),
                             normal=dome_normal(major, minor), height=FORB_FOOT - fy)
    return draw


def hair_grass(seed):
    """La canche cespiteuse : une touffe serrée de brins fins vert foncé, et au-dessus un voile de panicules légères,
    argent et violacées, faites de points épars au bout de rameaux très fins."""
    def draw(canvas):
        rng = np.random.default_rng(seed)
        contact_shadow(canvas, ellipse(canvas, 16, RUSH_FOOT, 8, 2)[0], alpha=70)
        for layer in range(3):
            for _ in range(10):
                leaf_blade(canvas, 16 + rng.uniform(-6, 6), RUSH_FOOT, rng.uniform(-9, 9), rng.uniform(9, 15) - 2 * layer,
                           rng.uniform(-2, 2), 1.1, 0.06 + 0.12 * layer, rng.uniform(0, 1), FENS)
        for _ in range(6):                                           # les tiges fleuries, plus hautes, qui s'écartent
            x = 16 + rng.uniform(-3, 3)
            lean = (x - 16) * 2.2 + rng.uniform(-3, 3)
            height = rng.uniform(19, 26)
            top = (x + lean, RUSH_FOOT - height)
            stem, _ = stroke(canvas, bezier((x, RUSH_FOOT - 8), (x + lean * 0.3, RUSH_FOOT - height * 0.6), top), 0.45)
            canvas.paint(stem, RAMPS["marram"][3], normal=UP, height=standing(canvas, RUSH_FOOT))
            for _ in range(11):                                      # la panicule : des épillets épars en éventail
                spread_x, spread_y = top[0] + rng.normal(0, 3.0), top[1] + abs(rng.normal(0, 3.6))
                spikelet, major, minor = ellipse(canvas, spread_x, spread_y, 0.7, 0.6)
                ramp = RAMPS["felt"] if rng.random() < 0.55 else RAMPS["chalk_cool"]
                canvas.paint(spikelet, to_ramp(0.45 + 0.35 * rng.random() - 0.2 * major, ramp), normal=dome_normal(major, minor),
                             height=RUSH_FOOT - spread_y)
    return draw


PIECES = [
    Piece("marsh_tall_grass_a", 1, 1, 0.5, RUSH_FOOT / CELL, False, hair_grass(661)),
    Piece("marsh_tall_grass_b", 1, 1, 0.5, RUSH_FOOT / CELL, False, hair_grass(662)),
    Piece("marsh_marigold", 0.5, 0.5, 0.25, 0.44, False, grass_flowers(611, "buttercup", "trefoil", 6, 3, 2.6, 6)),
    Piece("marsh_cuckooflower", 0.5, 0.5, 0.25, 0.44, False, grass_flowers(621, "clover_flower", "thrift", 4, 4, 1.8, 4)),
    Piece("marsh_loosestrife_a", 1, 1.5, 0.5, FORB_FOOT / CELL, False, loosestrife(631)),
    Piece("marsh_loosestrife_b", 1, 1.5, 0.5, FORB_FOOT / CELL, False, loosestrife(637)),
    Piece("marsh_meadowsweet_a", 1, 1.5, 0.5, FORB_FOOT / CELL, False, meadowsweet(641)),
    Piece("marsh_meadowsweet_b", 1, 1.5, 0.5, FORB_FOOT / CELL, False, meadowsweet(647)),
    Piece("marsh_hemp_agrimony", 1, 1.5, 0.5, FORB_FOOT / CELL, False, hemp_agrimony(651)),
]
