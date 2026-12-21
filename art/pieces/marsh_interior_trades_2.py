"""Les meubles des métiers du marais (lot 6, D31), deuxième de trois fichiers : la fin de l'atelier du mécanicien
(tonnelets de clous, meule, râtelier à fers) et le chantier des bacôves. Les outils de dessin sont dans
pieces/marsh_interior_trades.py ; mêmes règles.
"""
import numpy as np
from kit.canvas import fbm, noise_2d, outline
from kit.charter import RAMPS
from kit.finish import finish
from kit.furniture import standing, wood
from kit.house_parts import FACADE_NORMAL, UP, box, dot
from pieces import Piece
from pieces.interior_furniture import foot_of, opaque
from pieces.interior_room import wall_hung
from pieces.marsh_interior_trades import bulge, close, coals, curl, ellipse, face, firelight, iron_work, rod, timber, tone


# ---------------------------------------------------------------- l'atelier du mécanicien, suite


def keg(canvas, cx, top, bottom, half_width, seed, foot):
    """Un tonnelet ouvert : les douves bombées, deux cercles de fer, le bord et sa lèvre. Rend son masque et
    celui de son ouverture (où l'on peint le contenu)."""
    xs, ys = canvas.xs, canvas.ys
    rise = np.clip((ys - top) / max(bottom - top, 1), 0, 1)
    half = half_width * (0.8 + 0.2 * np.sin(np.pi * rise))
    across = (xs + 0.5 - cx) / half
    body = (np.abs(across) < 1) & (ys >= top) & (ys <= bottom)
    stave = (np.floor((across + 1) * 3.5) % 2 == 0)
    wood(canvas, body, 0.66 - 0.4 * (across + 1) / 2 + 0.07 * stave - 0.08 * (ys > bottom - 2), seed, bulge(across, 0), standing(canvas, foot), False)
    canvas.paint(body & (np.abs(((across + 1) * 3.5) % 1) < 0.18) & (np.abs(across) < 0.9), tone(0.25, ("oak", "wood"), 0.5))
    for hoop_y in (top + 3, bottom - 3):
        canvas.paint(body & (np.abs(ys - hoop_y) < 1), tone(0.72 - 0.4 * (across + 1) / 2, ("slate", "chalk_cool"), 0.3))
        canvas.paint(body & (ys == hoop_y + 1), tone(0.3, "iron"))
    rim = ellipse(canvas, cx, top, half_width * 0.8, 2.8)
    canvas.paint(rim, tone(0.8 - 0.3 * (xs > cx), ("straw", "oak"), 0.5), normal=UP, height=foot - top)
    mouth = ellipse(canvas, cx, top, half_width * 0.8 - 1.4, 1.8)
    return body | rim, mouth


def nail_barrels(canvas):
    """Deux tonnelets de l'atelier, l'un plein de clous où trempe une pelle à vis, l'autre de boulons et
    d'écrous ; devant, la boîte de vis rouge, ouverte sur ses vis de laiton, et trois clous tombés."""
    foot, xs, ys = foot_of(canvas), canvas.xs, canvas.ys
    back, mouth = keg(canvas, 10.5, 14, foot - 5, 8.5, 980, foot)
    pile = (mouth | (ellipse(canvas, 10.5, 13, 6, 2.6) & (ys < 14)))
    canvas.paint(pile, tone(0.45 + 0.35 * (noise_2d(canvas, 1, 1, 981) > 0.55) - 0.15 * (xs > 12) + 0.12 * ((xs + ys) % 4 == 0), ("slate", "chalk_cool"), 0.35))
    canvas.paint(pile & ((xs * 3 + ys * 5) % 7 == 0), RAMPS["chalk_cool"][5])
    scoop, _ = rod(canvas, 13, 12, 16, 4, 0.8, ("slate", "chalk_cool"), 0.7, foot, 0.5)
    pan = box(canvas, 10, 11, 14, 13)
    canvas.paint(pan, tone(0.75 - 0.3 * (xs > 12), ("slate", "chalk_cool"), 0.5))
    outline(canvas, back | pile | scoop | pan)
    front, mouth = keg(canvas, 22.5, 22, foot, 7.5, 982, foot)
    lumps = noise_2d(canvas, 1.5, 1.5, 983)
    heap = mouth | (ellipse(canvas, 22.5, 21, 5.5, 2.4) & (ys < 22))
    canvas.paint(heap, tone(0.35 + 0.5 * lumps - 0.12 * (xs > 24), ("iron", "slate", "sandstone_rust"), np.clip(lumps * 1.2, 0, 1)))
    canvas.paint(heap & ((xs + 2 * ys) % 5 == 0) & (lumps > 0.5), RAMPS["buttercup"][2])
    outline(canvas, front | heap)
    tin = box(canvas, 2, 31, 11, foot)
    face(canvas, tin, tone(0.62 - 0.3 * (xs - 2) / 9 - 0.15 * (ys > foot - 2), ("shutter_red", "pack_red"), 0.4), foot)
    canvas.paint(box(canvas, 4, 33, 9, 35), tone(0.88 - 0.15 * (xs > 7), "whitewash"))
    canvas.paint(box(canvas, 5, 34, 8, 34), RAMPS["navy_wool"][2])
    screws = box(canvas, 2, 29, 11, 30)
    canvas.paint(screws, tone(0.5 + 0.35 * (noise_2d(canvas, 1, 1, 984) > 0.5) - 0.15 * (xs > 8), ("trefoil", "buttercup"), 0.5), normal=UP, height=foot - 26)
    outline(canvas, tin | screws)
    for nail_x in (15, 19, 27):
        canvas.paint(box(canvas, nail_x, foot, nail_x + 2, foot), RAMPS["slate"][4])
    close(canvas, foot)


def grinding_wheel(canvas):
    """La meule à pédale : la meule de grès sur son auge d'eau, le moyeu de fer et la manivelle, la bielle de bois
    qui descend à la pédale ; une serpe posée sur le bord de l'auge, à affûter."""
    foot, xs, ys = foot_of(canvas), canvas.xs, canvas.ys
    for leg_x0, leg_x1 in ((6, 4), (25, 27)):
        rod(canvas, leg_x0, 30, leg_x1, foot, 1.2, ("oak", "wood"), 0.55 - 0.1 * (leg_x0 > 10), foot, 0.5, shine=0.06, ring=True)
    distance = np.hypot(xs + 0.5 - 16, ys + 0.5 - 17)
    stone = distance < 13
    rings = 0.08 * np.sin(distance * 1.7) + 0.06 * (noise_2d(canvas, 1, 1, 990) - 0.5)
    wet = np.clip((ys - 20) / 10, 0, 1)
    grain = 0.18 * (noise_2d(canvas, 1, 1, 994) - 0.5) + 0.12 * (fbm(canvas, 4, 4, 995) - 0.5)
    canvas.paint(stone, tone(0.55 - 0.24 * (xs - 16) / 13 - 0.24 * (ys - 17) / 13 + 0.4 * rings + grain - 0.18 * wet, ("sandstone_rust", "sandstone", "sandstone_blue"),
                             np.clip(0.3 + 0.6 * wet + 0.4 * (fbm(canvas, 5, 5, 996) - 0.5), 0, 1)), normal=bulge((xs - 16) / 26, (ys - 17) / 26), height=standing(canvas, foot))
    canvas.paint(stone & (distance > 11.6), tone(0.78 - 0.32 * (xs - 3) / 26 - 0.25 * wet + grain, ("sandstone", "chalk_warm"), 0.4))
    canvas.paint(stone & (np.abs(distance - 6.5) < 0.5), tone(0.42 - 0.2 * (xs - 16) / 13, ("sandstone_rust", "sandstone"), 0.5))
    outline(canvas, stone)
    trough = box(canvas, 3, 26, 29, 37)
    timber(canvas, trough, 0.56 - 0.2 * (xs - 3) / 26 - 0.12 * ((ys - 26) % 4 == 3), 991, foot, ring=False)
    water = box(canvas, 4, 24, 28, 26) & ~stone
    canvas.paint(water, tone(0.5 + 0.3 * ((xs + ys) % 5 == 0), ("sea", "glass"), 0.6), normal=UP, height=foot - 24)
    canvas.paint(box(canvas, 3, 26, 29, 26), tone(0.8 - 0.25 * (xs / 29), ("straw", "oak"), 0.5))
    for strap_x in (5, 26):
        canvas.paint(box(canvas, strap_x, 27, strap_x + 1, 37), tone(0.5 - 0.2 * (strap_x > 10), ("iron", "slate"), 0.6))
    outline(canvas, trough | water)
    hub = ellipse(canvas, 16, 17, 2.4, 2.4)
    iron_work(canvas, hub, 0.7 - 0.3 * (xs > 16), 992, foot, rust=0.3, bright=True)
    crank, _ = rod(canvas, 16, 17, 21.5, 21, 1.0, ("iron", "slate"), 0.6, foot, 0.7)
    pitman, _ = rod(canvas, 21.5, 21, 24, 41.5, 1.0, ("straw", "oak"), 0.6, foot, 0.4, shine=0.08)
    pin = ellipse(canvas, 21.5, 21, 1.3, 1.3)
    canvas.paint(pin, RAMPS["chalk_cool"][4])
    outline(canvas, hub | crank | pitman | pin)
    rod(canvas, 8, 43.5, 29, 41.5, 1.4, ("oak", "wood"), 0.62, foot, 0.4, shine=0.06, ring=True)
    for drip_y in (39, 42):
        dot(canvas, 12, drip_y, RAMPS["glass"][4])
    close(canvas, foot)


def metal_rack(canvas):
    """Le râtelier à fers : deux montants et deux traverses de chêne, les barres debout dans leur bac (rondes,
    carrées, plates, une cornière, un tube de cuivre, un fer à béton), leurs bouts sciés qui brillent ; une chaîne
    pend en guirlande d'un montant à l'autre, une autre tombe droit dans le bac."""
    foot, xs, ys = foot_of(canvas), canvas.xs, canvas.ys
    for post_x in (2, 27):
        timber(canvas, box(canvas, post_x, 4, post_x + 2, 56), 0.55 - 0.15 * (xs - post_x) - 0.1 * (post_x > 10), 1000 + post_x, foot, False, ring=False)
    bars = np.zeros(xs.shape, bool)
    specs = ((6, 6, 1.4, "round", ("iron", "slate")), (9, 10, 1.0, "square", ("sandstone_rust", "earth_red")), (12, 3, 1.8, "flat", ("iron", "slate")),
             (15, 8, 1.2, "copper", ("shell_orange", "starfish")), (18, 2, 1.0, "rebar", ("sandstone_rust", "earth_red")), (21, 7, 1.7, "angle", ("slate", "chalk_cool")),
             (24, 11, 1.1, "round", ("sandstone_rust", "ochre")))
    for index, (bar_x, bar_top, half, kind, names) in enumerate(specs):
        lean = 0.8 if index % 2 else -0.4
        mask, along = rod(canvas, bar_x + lean, bar_top, bar_x, 55, half, names, 0.6 - 0.05 * index, foot, 0.45, shine=0.22 if kind in ("round", "copper") else 0.08)
        if kind == "square" or kind == "angle":
            canvas.paint(mask & (xs + 0.5 < bar_x + lean * (1 - along)), tone(0.82 - 0.2 * along, names, 0.3))
        if kind == "rebar":
            canvas.paint(mask & (ys % 3 == 0), tone(0.35, names, 0.6))
        if kind != "copper":
            canvas.paint(mask & (fbm(canvas, 3, 6, 1010 + index) > 0.6), tone(0.5 + 0.2 * noise_2d(canvas, 1, 1, 1020 + index), ("sandstone_rust", "earth_red", "ochre"), 0.5))
        canvas.paint(mask & (ys <= bar_top + 1), tone(0.95, ("slate", "chalk_cool"), 0.6))         # le bout scié, au jour
        outline(canvas, mask)
        bars |= mask
    for rail_y in (8, 30):
        timber(canvas, box(canvas, 1, rail_y, 30, rail_y + 2), 0.7 - 0.25 * (ys - rail_y) / 2 - 0.15 * (xs / 30), 1030 + rail_y, foot)
    # la guirlande de chaîne, maillon par maillon : un de face, un de chant
    links = np.zeros(xs.shape, bool)
    for step in range(13):
        phase = step / 12
        link_x, link_y = 4 + 22 * phase, 13 + 14 * np.sin(np.pi * phase) ** 1.2
        if step % 2 == 0:
            link = ellipse(canvas, link_x, link_y, 1.9, 1.5) & ~ellipse(canvas, link_x, link_y, 0.7, 0.5)
        else:
            link = ellipse(canvas, link_x, link_y, 1.6, 0.7)
        iron_work(canvas, link, 0.8 - 0.3 * (ys > link_y), 1040 + step, foot, rust=0.3, bright=True)
        links |= link
    for step in range(10):
        link_y = 12 + step * 3.6
        link = (ellipse(canvas, 26.5, link_y, 1.4, 2.0) & ~ellipse(canvas, 26.5, link_y, 0.5, 0.9)) if step % 2 == 0 else ellipse(canvas, 26.5, link_y, 0.6, 1.8)
        iron_work(canvas, link, 0.75 - 0.3 * (xs > 26), 1060 + step, foot, rust=0.4, bright=True)
        links |= link
    outline(canvas, links)
    for hook_x in (4, 26):
        dot(canvas, hook_x, 11, RAMPS["chalk_cool"][4])
    bin_top = box(canvas, 1, 52, 30, 56)
    canvas.paint(bin_top & ~box(canvas, 3, 53, 28, 55), tone(0.8 - 0.2 * (xs / 30), ("straw", "oak"), 0.5), normal=UP, height=foot - 52)
    canvas.paint(box(canvas, 3, 53, 28, 55) & ~bars, tone(0.15, "cave_dark"))
    front = box(canvas, 1, 57, 30, foot)
    timber(canvas, front, 0.5 - 0.2 * (xs / 30) - 0.12 * ((ys - 57) % 5 == 4), 1070, foot, ring=False)
    for strap_x in (3, 27):
        canvas.paint(box(canvas, strap_x, 57, strap_x + 1, foot), tone(0.45 - 0.15 * (strap_x > 10), ("iron", "slate"), 0.6))
        dot(canvas, strap_x, 60, RAMPS["chalk_cool"][4])
        dot(canvas, strap_x, 66, RAMPS["chalk_cool"][4])
    outline(canvas, front | bin_top)
    close(canvas, foot)


def puffs(canvas, clouds, names=("whitewash", "chalk_cool")):
    """De la vapeur ou de la fumée, peinte après le cerne et sans lui : des boules claires en haut à gauche, un
    liseré plus sombre en bas à droite."""
    mask = np.zeros(canvas.xs.shape, bool)
    light = np.zeros(canvas.xs.shape)
    for cx, cy, radius in clouds:
        ball = ellipse(canvas, cx, cy, radius, radius * 0.9)
        light = np.where(ball, np.maximum(light, 1 - 0.5 * ((canvas.xs - cx) + (canvas.ys - cy)) / (2 * radius) - 0.3), light)
        mask |= ball
    canvas.paint(mask, tone(0.55 + 0.4 * light, names, 0.3))


# ---------------------------------------------------------------- le chantier des bacôves


def boat_on_trestles(canvas):
    """Une bacôve en construction sur deux tréteaux : le fond plat bordé de long, la pince de l'avant relevée, le
    tableau carré de l'arrière ; les membrures de chêne étuvé dessinent leurs U ; le bordé est à moitié posé (le
    galbord goudronné à l'avant, la virure du haut s'arrête, tenue par un serre-joint rouge) et l'on voit le fond
    entre les membrures nues. Par terre : la prochaine planche, un maillet, une herminette, des copeaux."""
    foot, xs, ys = foot_of(canvas), canvas.xs, canvas.ys
    for trestle_x in (30, 98):                                                # les tréteaux, sous la coque
        parts = np.zeros(xs.shape, bool)
        for leg_end in (-8, 8):
            leg, _ = rod(canvas, trestle_x + 0.5 * np.sign(leg_end), 47, trestle_x + leg_end, foot - 6, 1.3, ("oak", "wood"), 0.5 - 0.1 * (leg_end > 0), foot, 0.5, shine=0.05)
            parts |= leg
        brace, _ = rod(canvas, trestle_x - 5, 57, trestle_x + 5, 57, 0.9, ("oak", "wood"), 0.45, foot, 0.5, shine=0.05)
        top_face, end_face = box(canvas, trestle_x - 3, 37, trestle_x + 3, 45), box(canvas, trestle_x - 3, 46, trestle_x + 3, 49)
        wood(canvas, top_face, 0.72 - 0.2 * (xs - trestle_x + 3) / 6, 1101 + trestle_x, UP, 18, False)
        timber(canvas, end_face, 0.42 - 0.15 * (xs - trestle_x + 3) / 6, 1102 + trestle_x, foot, ring=False)
        outline(canvas, parts | brace | top_face | end_face)
    x = xs + 0.5
    bow, stern = np.clip((34 - x) / 28, 0, 1), np.clip((x - 108) / 14, 0, 1)
    lift = 10 * bow ** 2 + 4 * stern ** 2
    near_d, far_d, side = 14 + 7 * bow ** 1.5 + 2 * stern, 40 - 10 * bow ** 1.5 - 4 * stern, 11 - 3 * bow
    sheer = 2.5 * np.clip(np.abs(x - 66) / 56, 0, 1) ** 2                    # la tonture : le plat-bord remonte aux deux bouts
    keel = foot - 18 - lift
    near_bottom, far_bottom = keel - near_d, keel - far_d
    near_top, far_top = near_bottom - side - sheer, np.maximum(far_bottom - side - sheer, 1)
    hull = (xs >= 6) & (xs <= 121)
    frame = hull & (xs >= 12) & (xs <= 116) & ((xs - 12) % 11 < 2)
    frame_lit = frame & ((xs - 12) % 11 == 0)
    # le bordé du fond, vu de dedans, avec l'ombre de la muraille du nord
    floor = hull & (ys >= far_bottom) & (ys < near_bottom)
    depth = (ys + 0.5 - far_bottom) / np.maximum(near_bottom - far_bottom, 1)
    plank = np.floor(depth * 5)
    wood(canvas, floor, 0.78 + 0.05 * (plank % 2) - 0.32 * (depth < 0.16) - 0.16 * (np.abs(depth * 5 - np.round(depth * 5)) < 0.12), 1110, UP, 19, True, ("straw", "sand"), 0.4)
    canvas.paint(floor & frame, tone(0.34 + 0.3 * frame_lit - 0.15 * (depth < 0.16), ("oak", "wood"), 0.35))
    # la muraille du nord, vue de dedans : ses virures posées, ses membrures
    far_face = hull & (ys >= far_top) & (ys < far_bottom)
    far_strake = np.floor((far_bottom - ys - 0.5) / (side + sheer) * 3)
    far_laid = far_face & ((far_strake <= 0) | ((far_strake == 1) & (xs < 101)) | ((far_strake == 2) & (xs < 72)))
    wood(canvas, far_laid, 0.34 + 0.06 * far_strake - 0.12 * (((far_bottom - ys - 0.5) / (side + sheer) * 3) % 1 > 0.8), 1111, FACADE_NORMAL, np.clip(foot - far_d - ys, 0, 255), True, ("straw", "oak"), 0.5)
    canvas.paint(far_laid & (ys < far_top + 1), tone(0.8, ("straw", "oak"), 0.4))
    far_ribs = far_face & frame
    wood(canvas, far_ribs, 0.22 + 0.22 * frame_lit, 1112, FACADE_NORMAL, np.clip(foot - far_d - ys, 0, 255), False, ("oak", "wood"), 0.4)
    canvas.paint(far_ribs & (ys < far_top + 1), tone(0.75, ("oak", "wood"), 0.4))
    outline(canvas, far_laid | far_ribs)
    # la muraille du sud : les membrures nues là où le bordé manque, puis les virures posées par-dessus
    near_face = hull & (ys >= near_top) & (ys < near_bottom)
    near_level = (near_bottom - ys - 0.5) / (side + sheer) * 3
    near_strake = np.floor(near_level)
    near_laid = near_face & ((near_strake <= 0) | ((near_strake == 1) & (xs < 87)) | ((near_strake == 2) & (xs < 54)))
    ribs = near_face & frame & ~near_laid
    wood(canvas, ribs, 0.3 + 0.3 * frame_lit, 1113, FACADE_NORMAL, np.clip(foot - near_d - ys, 0, 255), False, ("oak", "wood"), 0.4)
    canvas.paint(ribs & (ys < near_top + 1), tone(0.85, ("oak", "straw"), 0.4))
    outline(canvas, ribs)
    wood(canvas, near_laid, 0.52 + 0.06 * near_strake - 0.24 * (near_level % 1 < 0.2) + 0.12 * (near_level % 1 > 0.78), 1114, FACADE_NORMAL,
         np.clip(foot - near_d - ys, 0, 255), True, ("oak", "straw"), 0.45)
    tarred = near_laid & (xs < 42 + 8 * (near_strake <= 0))                      # l'avant déjà goudronné, luisant
    canvas.paint(tarred, tone(0.32 + 0.3 * (near_level % 1 > 0.62) - 0.15 * (near_level % 1 < 0.2) + 0.3 * (np.sin(xs * 0.5 - ys * 1.3) > 0.9), ("tar", "mussel"), 0.55))
    canvas.paint(tarred & (ys < near_top + 2), tone(0.6 + 0.2 * (ys < near_top + 1), ("shutter_green", "boat_green"), 0.5))      # le liseré vert du plat-bord
    canvas.paint(near_laid & frame & (np.abs((near_level % 1) - 0.5) < 0.2) & ~tarred, RAMPS["shell_orange"][3])          # les clous de cuivre
    for end_x in (53, 86):                                                  # le bout des virures qui attendent la suite
        canvas.paint(near_laid & (xs == end_x) & (near_strake == (2 if end_x == 53 else 1)), tone(0.35, ("oak", "wood"), 0.5))
    canvas.paint(near_laid & (ys < near_top + 1) & ~tarred, tone(0.9, ("straw", "oak"), 0.4))
    chine = hull & (ys >= near_bottom) & (ys < near_bottom + 2)
    canvas.paint(chine, tone(0.3 - 0.1 * (ys >= near_bottom + 1) + 0.05 * (x < 44), ("wood", "oak"), 0.4), normal=FACADE_NORMAL, height=17)
    stem = (xs >= 5) & (xs <= 7) & (ys >= far_top - 1) & (ys < near_bottom + 2)
    wood(canvas, stem, 0.72 - 0.15 * (xs - 5), 1115, np.array([-0.7, 0.7, 0.0]), standing(canvas, foot), False, ("oak", "wood"), 0.4)
    transom = (xs >= 119) & (xs <= 121) & (ys >= far_top) & (ys < near_bottom + 2)
    wood(canvas, transom, 0.38 - 0.08 * (xs - 119), 1116, np.array([0.7, 0.7, 0.0]), standing(canvas, foot), False, ("oak", "wood"), 0.5)
    outline(canvas, near_laid | chine | stem | transom)
    # le serre-joint rouge qui tient la virure du haut, un autre sur la muraille du nord
    for clamp_x, jaw_top, jaw_bottom in ((50, 25, 33), (69, 1, 8)):
        clamp = box(canvas, clamp_x, jaw_top, clamp_x + 4, jaw_top + 1) | box(canvas, clamp_x + 4, jaw_top, clamp_x + 5, jaw_bottom) | box(canvas, clamp_x, jaw_bottom - 1, clamp_x + 4, jaw_bottom)
        face(canvas, clamp, tone(0.65 - 0.3 * (xs > clamp_x + 3), ("shutter_red", "pack_red"), 0.4), foot)
        screw, _ = rod(canvas, clamp_x + 1.5, jaw_bottom, clamp_x + 1.5, jaw_bottom + 3, 0.6, ("slate", "chalk_cool"), 0.7, foot, 0.5)
        outline(canvas, clamp | screw)
    # par terre : la prochaine planche, le maillet, l'herminette, les copeaux
    board = box(canvas, 12, 63, 52, 67)
    wood(canvas, board & (ys <= 64), 0.8 - 0.15 * (xs - 12) / 40, 1117, UP, 4, True, ("straw", "oak"), 0.5)
    timber(canvas, board & (ys > 64), 0.52 - 0.12 * (xs - 12) / 40, 1118, foot, True, ("straw", "oak"), 0.5, ring=False)
    canvas.paint(board & (xs <= 13), tone(0.88 - 0.2 * (ys > 64), ("straw", "sand"), 0.5))
    outline(canvas, board)
    head = box(canvas, 60, 59, 66, 64)
    timber(canvas, head, 0.62 - 0.25 * (xs - 60) / 6, 1119, foot, False, ("wood", "oak"), 0.4, ring=False)
    canvas.paint(box(canvas, 60, 59, 66, 59), tone(0.82, ("oak", "straw"), 0.4))
    handle, _ = rod(canvas, 66, 62, 75, 66, 0.9, ("straw", "oak"), 0.62, foot, 0.4)
    outline(canvas, head | handle)
    adze_handle, _ = rod(canvas, 82, 67, 93, 59, 0.9, ("oak", "straw"), 0.6, foot, 0.4)
    blade = (ellipse(canvas, 94, 61.5, 2.2, 3.6) & ~ellipse(canvas, 96, 61.5, 1.6, 3.2)) | box(canvas, 92, 58, 94, 59)
    iron_work(canvas, blade, 0.85 - 0.3 * (ys - 58) / 7, 1120, foot, rust=0.1, bright=True)
    outline(canvas, adze_handle | blade)
    for curl_x, curl_y, radius in ((56, 68, 1.8), (80, 69, 2.0), (106, 66, 1.7), (112, 69, 2.1), (40, 61, 1.6), (25, 60, 1.5)):
        outline(canvas, curl(canvas, curl_x, curl_y, radius, foot))
    close(canvas, foot)


def plank_rack(canvas):
    """Le râtelier à planches : deux montants contre le mur, des bras qui avancent, trois piles de planches de chêne,
    de peuplier, d'orme et de vieux bois gris, séparées par des liteaux ; les bouts sciés montrent leurs cernes ;
    en haut, des lattes et des membrures cintrées qui attendent."""
    foot, xs, ys = foot_of(canvas), canvas.xs, canvas.ys
    for post_x in (9, 49):
        timber(canvas, box(canvas, post_x, 2, post_x + 3, foot), 0.45 - 0.2 * (xs - post_x) / 3, 1130 + post_x, foot, False, ("oak", "wood"), 0.5)
    timbers = (("straw", "oak"), ("beach_pale", "sand"), ("earth_red", "shell"), ("stone", "chalk_warm"), ("oak", "wood"), ("wash_ochre", "straw"))
    rng = np.random.default_rng(1131)
    for stack, (bottom, layers) in enumerate(((27, 3), (51, 3), (foot - 2, 4))):
        for post_x in (9, 49):                                              # les bras sous la pile
            arm = box(canvas, post_x - 1, bottom + 1, post_x + 4, bottom + 3 if stack < 2 else bottom + 1)
            timber(canvas, arm, 0.35, 1132 + stack, foot, True, ("oak", "wood"), 0.5, ring=False)
            canvas.paint(box(canvas, post_x, bottom + 2, post_x + 3, bottom + 2) & arm, RAMPS["iron"][2])
        for layer in range(layers):
            low = bottom - layer * 4
            left, right = int(rng.integers(1, 8)), int(rng.integers(55, 63))
            names = timbers[(stack * 4 + layer * 5 + 1) % len(timbers)]
            face = box(canvas, left, low - 2, right, low)
            timber(canvas, face, 0.55 - 0.12 * (xs - left) / (right - left) + 0.08 * (ys == low - 2), 1140 + stack * 10 + layer, foot, True, names, 0.5, ring=False)
            end = face & (xs <= left + 1)
            canvas.paint(end, tone(0.92 - 0.3 * (np.hypot(xs - left - 4, ys - low - 2) % 2 < 0.8), ("beach_pale", "sand"), 0.4))
            knots = face & (noise_2d(canvas, 1, 1, 1150 + stack * 10 + layer) > 0.965)
            canvas.paint(knots, tone(0.25, names, 0.6))
            outline(canvas, face)
            if layer < layers - 1:
                canvas.paint(box(canvas, left + 1, low - 3, right - 1, low - 3), tone(0.08, "cave_dark"))
                for stick_x in (left + 5, 30, right - 7):
                    canvas.paint(box(canvas, stick_x, low - 3, stick_x + 2, low - 3), tone(0.8, ("straw", "sand"), 0.4))
            else:
                top_face = box(canvas, left, low - 9, right, low - 3)
                wood(canvas, top_face, 0.76 - 0.15 * (xs - left) / (right - left), 1160 + stack, UP, foot - low + 3, True, names, 0.5)
                canvas.paint(top_face & (xs <= left + 1), tone(0.9, names, 0.3))
                outline(canvas, top_face | face)
    for lath_y, left, right in ((10, 4, 58), (8, 7, 61)):                   # les lattes
        timber(canvas, box(canvas, left, lath_y, right, lath_y + 1), 0.7 - 0.2 * (ys - lath_y), 1170 + lath_y, foot, True, ("sand", "path"), 0.5)
    ribs = np.zeros(xs.shape, bool)
    for index, (centre, radius) in enumerate(((22, 9), (40, 8.5))):         # deux membrures cintrées
        distance = np.hypot(xs + 0.5 - centre, (ys + 0.5 - 13) * 1.5)
        bent = (distance > radius - 1.2) & (distance < radius + 0.8) & (ys + 0.5 < 13)
        timber(canvas, bent, 0.62 - 0.25 * (xs > centre) - 0.2 * (distance < radius), 1180 + index, foot, False, ("oak", "wood"), 0.4, ring=False)
        ribs |= bent
    outline(canvas, ribs)
    close(canvas, foot)


def steam_box(canvas):
    """L'étuve à cintrer les planches : un long coffre de planches cerclé de fer sur ses pieds, deux bouts de
    planche qui dépassent de sa porte, la vapeur qui s'échappe ; à côté, le petit poêle de fonte, son feu, sa
    bouilloire de cuivre et le tuyau qui mène la vapeur au coffre ; dessous, le bois de chauffe ; devant, une
    membrure déjà cintrée, posée contre le coffre."""
    foot, xs, ys = foot_of(canvas), canvas.xs, canvas.ys
    for leg_x in (6, 35):
        leg = box(canvas, leg_x, 28, leg_x + 2, foot)
        timber(canvas, leg, 0.45 - 0.15 * (xs - leg_x), 1200 + leg_x, foot, False)
    logs = np.zeros(xs.shape, bool)
    for log_x, log_y in ((13, 41.5), (19.5, 41.5), (26, 41.5), (16.2, 36), (22.8, 36)):
        log = ellipse(canvas, log_x, log_y, 3.2, 2.9)
        distance = np.hypot(xs + 0.5 - log_x, (ys + 0.5 - log_y) * 1.1)
        bark = distance > 2.4
        face(canvas, log, tone(np.where(bark, 0.3 - 0.1 * (xs > log_x), 0.86 - 0.3 * (distance % 1.4 < 0.45) - 0.12 * (xs > log_x)), ("straw", "oak"), 0.3), foot)
        canvas.paint(log & bark, tone(0.4 - 0.15 * (xs > log_x), ("bark", "work_brown"), 0.5))
        outline(canvas, log)
        logs |= log
    top = box(canvas, 2, 11, 42, 16)
    front = box(canvas, 2, 17, 42, 28)
    wood(canvas, top, 0.74 - 0.15 * (xs / 42), 1210, UP, foot - 11, True, ("oak", "wood"), 0.45)
    timber(canvas, front, 0.5 - 0.15 * (xs / 42) - 0.15 * ((ys - 17) % 4 == 3), 1211, foot, True, ("oak", "wood"), 0.45, ring=False)
    for band_x in (10, 24, 36):
        canvas.paint(box(canvas, band_x, 11, band_x + 1, 28), tone(0.65 - 0.3 * (ys > 16) - 0.15 * (xs > band_x), ("slate", "chalk_cool"), 0.4))
        dot(canvas, band_x, 20, RAMPS["chalk_cool"][5])
    door = box(canvas, 2, 12, 4, 28)
    wood(canvas, door, 0.66, 1212, np.array([-0.7, 0.7, 0.0]), standing(canvas, foot), False, ("straw", "oak"), 0.5)
    outline(canvas, top | front | door)
    for plank_y in (19, 23):
        timber(canvas, box(canvas, 0, plank_y, 3, plank_y + 2), 0.8 - 0.2 * (ys - plank_y), 1213 + plank_y, foot, True, ("straw", "sand"), 0.5, ring=False)
    # le poêle : la panse de fonte, sa porte et son feu, les pieds ; la bouilloire de cuivre dessus
    belly = ellipse(canvas, 53, 33, 7, 8) & (ys >= 25)
    iron_work(canvas, belly, 0.55 - 0.3 * (xs - 46) / 14 - 0.1 * (ys - 25) / 16, 1220, foot, normal=bulge((xs - 53) / 7, (ys - 33) / 8), rust=0.15)
    canvas.paint(belly & (np.abs(ys - 29) < 1), tone(0.75 - 0.3 * (xs > 53), ("slate", "chalk_cool"), 0.4))
    for leg_x in (48, 57):
        leg, _ = rod(canvas, leg_x + 0.5, 39, leg_x + (-1 if leg_x < 52 else 2), foot, 0.9, ("iron", "slate"), 0.5, foot, 0.6, ring=True)
    lid = box(canvas, 46, 23, 60, 25)
    iron_work(canvas, lid, 0.7 - 0.35 * (xs - 46) / 14, 1221, foot, normal=UP, height=foot - 23, rust=0.1, bright=True)
    fire_door = box(canvas, 50, 31, 56, 36)
    canvas.paint(fire_door, tone(0.3 + 0.7 * (1 - np.hypot(xs - 53, ys - 35) / 5), ("pack_red", "lamp"), 0.6))
    canvas.paint(fire_door & (xs % 2 == 0) & (ys < 35), RAMPS["iron"][1])
    outline(canvas, belly | lid)
    kettle = ellipse(canvas, 53, 18, 5.5, 4.6) & (ys <= 22)
    face(canvas, kettle, tone(0.78 - 0.4 * (xs - 48) / 11 - 0.15 * (ys - 14) / 8 + 0.2 * (np.hypot(xs - 51, ys - 16) < 1.5), ("shell_orange", "starfish"), 0.4), foot, bulge((xs - 53) / 5.5, (ys - 18) / 4.6))
    knob = box(canvas, 52, 12, 53, 13)
    canvas.paint(knob, RAMPS["oak"][3])
    handle = (np.abs(np.hypot(xs + 0.5 - 53, (ys + 0.5 - 15) * 1.3) - 5) < 0.6) & (ys < 14)
    canvas.paint(handle, tone(0.5, ("iron", "slate"), 0.6))
    pipe, _ = rod(canvas, 49, 15, 44, 8, 1.1, ("shell_orange", "starfish"), 0.6, foot, 0.4)
    elbow, _ = rod(canvas, 44, 8, 40, 11, 1.1, ("shell_orange", "starfish"), 0.55, foot, 0.4)
    outline(canvas, kettle | knob | handle | pipe | elbow)
    glowing = fire_door.copy()
    # la membrure cintrée posée contre le coffre
    distance = np.hypot(xs + 0.5 - 30, (ys + 0.5 - 44) * 0.8)
    timber(canvas, (distance > 12.6) & (distance < 15.4) & (xs < 30) & (ys < 44), 0.82 - 0.3 * (distance < 13.6), 1222, foot, False, ("straw", "oak"), 0.4)
    firelight(canvas, 53, 34, 12, 0.3, glowing)
    close(canvas, foot, glowing)
    puffs(canvas, ((2.5, 16, 2.4), (4, 11, 3.2), (3, 5.5, 2.8), (8, 3, 2.2), (12, 1.8, 1.4), (17, 9, 1.6), (19, 6, 2.0), (22, 3, 1.6),
                   (31, 9.5, 1.4), (33, 7, 1.7), (59, 13, 1.9), (61, 8.5, 2.0), (59, 4, 1.6)))


def rope_coils(canvas):
    """Deux rouleaux de cordage : le gros de chanvre blond, ses spires torsadées vues d'en haut et ses tours
    empilés sur le flanc, le petit goudronné ; une poulie de bois à estrope de fer et son croc, posée sur le gros
    rouleau, le bout de la corde qui en sort."""
    foot, xs, ys = foot_of(canvas), canvas.xs, canvas.ys

    def coil(cx, cy, rx, ry, height, names, seed):
        """Un rouleau de corde : le flanc où l'on compte les tours, et le dessus où la corde tourne en spirale
        jusqu'au trou du milieu, un sillon sombre entre deux spires."""
        across = np.clip((xs + 0.5 - cx) / rx, -1, 1)
        lower = cy + ry * np.sqrt(1 - across ** 2)
        flank = (np.abs(xs + 0.5 - cx) < rx) & (ys + 0.5 > cy) & (ys + 0.5 < lower + height)
        rise = ys + 0.5 - lower
        face(canvas, flank, tone(0.62 - 0.32 * across - 0.3 * (rise % 2.5 < 0.8) + 0.1 * ((xs + ys) % 3 == 0) - 0.1 * (rise > height - 1.5), names, 0.4), foot, bulge(across, 0.3))
        top = ellipse(canvas, cx, cy, rx, ry)
        radius = np.hypot((xs + 0.5 - cx) / rx, (ys + 0.5 - cy) / ry)
        angle = np.arctan2((ys + 0.5 - cy) / ry, (xs + 0.5 - cx) / rx)
        spiral = (radius * 3.2 - angle / (2 * np.pi)) % 1
        crest = 1 - np.abs(2 * spiral - 1)
        canvas.paint(top, tone(0.3 + 0.55 * crest - 0.22 * (xs - cx) / rx - 0.12 * (ys - cy) / ry + 0.08 * (np.floor(angle * 7 + radius * 9) % 2)
                               + 0.05 * (noise_2d(canvas, 1, 1, seed) - 0.5), names, 0.4), normal=UP, height=standing(canvas, foot) + height)
        canvas.paint(top & (spiral < 0.2), tone(0.18 - 0.08 * (xs > cx), names, 0.5))
        canvas.paint(ellipse(canvas, cx, cy, max(rx * 0.2, 1.2), max(ry * 0.2, 0.8)), tone(0.08, ("oak", "wood"), 0.5))
        mask = flank | top
        outline(canvas, mask)
        return mask

    coil(12, 17, 10.5, 6.2, 7, ("straw", "sand"), 1300)
    rod(canvas, 21, 11, 26, 26, 0.9, ("straw", "sand"), 0.6, foot, 0.4, shine=0.06, ring=True)
    coil(23.5, 24.5, 7, 3.8, 3, ("work_brown", "oak"), 1310)
    block = ellipse(canvas, 21, 10, 3.6, 4.6)
    wood(canvas, block, 0.72 - 0.3 * (xs - 18) / 7 - 0.15 * (ys - 6) / 9, 1320, bulge((xs - 21) / 3.6, (ys - 10) / 4.6), standing(canvas, foot), False, ("oak", "wood"), 0.4)
    canvas.paint(block & (np.abs(xs + 0.5 - 21) < 0.8) & (np.abs(ys + 0.5 - 10) < 3.5), RAMPS["wood"][0])
    strap = (np.abs(np.hypot((xs + 0.5 - 21) / 3.6, (ys + 0.5 - 10) / 4.6) - 1) < 0.16)
    canvas.paint(strap, tone(0.6 - 0.3 * (xs > 21), ("slate", "chalk_cool"), 0.4))
    hook = (np.abs(np.hypot(xs + 0.5 - 22.5, ys + 0.5 - 3.5) - 1.8) < 0.65) & ~((xs > 22) & (ys > 3) & (ys < 5))
    canvas.paint(hook | box(canvas, 21, 5, 21, 5), tone(0.75 - 0.3 * (xs > 22), ("slate", "chalk_cool"), 0.4))
    outline(canvas, block | strap | hook)
    close(canvas, foot)


def tar_pot(canvas):
    """Le pot à goudron du calfat : la marmite de fonte pleine de goudron luisant, coulures sur la panse, le
    pinceau planté dedans ; dessous, le brasero à trois pieds, ses barreaux et ses braises ; une fumée bleue."""
    foot, xs, ys = foot_of(canvas), canvas.xs, canvas.ys
    for leg_x0, leg_x1 in ((9, 5), (16, 16), (23, 27)):
        rod(canvas, leg_x0, 30, leg_x1, foot, 0.9, ("iron", "slate"), 0.5, foot, 0.6, ring=True)
    basket = box(canvas, 6, 26, 26, 32) & (np.abs(xs + 0.5 - 16) < 10.5 - 0.6 * (ys - 26))
    glowing = coals(canvas, 16, 29, 9, 3, 1330) & basket
    bars = basket & ((xs % 3 == 0) | (ys == 32) | (ys == 26))
    iron_work(canvas, bars, 0.55 - 0.25 * (xs - 6) / 20, 1331, foot, rust=0.4)
    glowing &= ~bars
    outline(canvas, basket)
    belly = ellipse(canvas, 16, 19, 10, 8) & (ys >= 13)
    iron_work(canvas, belly, 0.5 - 0.28 * (xs - 6) / 20 - 0.15 * (ys - 13) / 14 + 0.2 * (np.hypot(xs - 11, ys - 16) < 2.2), 1332, foot, normal=bulge((xs - 16) / 10, (ys - 19) / 8), rust=0.15)
    drips = belly & (ys < 13 + 5 + 4 * (noise_2d(canvas, 1, 1, 1333) > 0.5)) & ((xs * 7) % 5 < 2)
    canvas.paint(drips, tone(0.3 + 0.3 * (xs < 14), ("tar", "mussel"), 0.5))
    rim = ellipse(canvas, 16, 13, 10, 3)
    canvas.paint(rim, tone(0.65 - 0.3 * (xs > 16), ("slate", "chalk_cool"), 0.35), normal=UP, height=foot - 13)
    surface = ellipse(canvas, 16, 13, 8.4, 2.1)
    canvas.paint(surface, tone(0.3 + 0.12 * np.sin(xs * 0.8) + 0.4 * ellipse(canvas, 12, 12.6, 2.4, 0.6), ("tar", "mussel"), 0.6), normal=UP, height=foot - 13)
    outline(canvas, belly | rim)
    for ear_x in (5, 26):
        ear = box(canvas, ear_x, 15, ear_x + 1, 17)
        canvas.paint(ear, tone(0.5, ("iron", "slate"), 0.6))
    brush, along = rod(canvas, 18, 13, 27, 2, 1.0, ("straw", "oak"), 0.62, foot, 0.4)
    ferrule, _ = rod(canvas, 18, 13, 19.6, 11, 1.3, ("slate", "chalk_cool"), 0.7, foot, 0.4)
    canvas.paint(brush & (along > 0.85), tone(0.5, ("shutter_red", "pack_red"), 0.4))
    outline(canvas, brush | ferrule)
    firelight(canvas, 16, 29, 11, 0.35, glowing)
    close(canvas, foot, glowing)
    puffs(canvas, ((10, 9, 1.8), (8, 5, 2.2), (10, 1.5, 1.5)), ("chalk_cool", "sandstone_blue"))


def oars_rack(canvas):
    """Le râtelier mural du chantier : deux lisses de chêne chevillées, et debout dedans deux rames aux pelles
    peintes, la perche du marais et sa fourche de fer, une gaffe à croc et à pique, une pagaie bleue."""
    foot, xs, ys = canvas.height_px, canvas.xs, canvas.ys
    kit = np.zeros(xs.shape, bool)
    for shaft_x, top, bottom, blade_ramp in ((7, 3, 60, "shutter_green"), (18, 5, 61, "shutter_red")):          # les rames
        shaft, _ = rod(canvas, shaft_x, top + 18, shaft_x, bottom, 1.2, ("straw", "oak"), 0.66, foot, 0.4, shine=0.1)
        grip, _ = rod(canvas, shaft_x, bottom - 6, shaft_x, bottom, 1.5, ("oak", "wood"), 0.55, foot, 0.4)
        blade = (np.abs(xs + 0.5 - shaft_x - 0.5) < 3.4 - 2.2 * np.clip((ys - top - 13) / 8, 0, 1)) & (ys >= top) & (ys <= top + 21)
        blade &= ~((ys < top + 2) & (np.abs(xs + 0.5 - shaft_x - 0.5) > 2.4))
        timber(canvas, blade, 0.72 - 0.35 * (xs - shaft_x + 3) / 7, 1400 + shaft_x, foot + 30, False, ("straw", "oak"), 0.4, ring=False)
        canvas.paint(blade & (ys <= top + 6), tone(0.7 - 0.35 * (xs - shaft_x + 3) / 7, blade_ramp))
        canvas.paint(blade & (ys == top + 7), tone(0.9, "whitewash"))
        kit |= shaft | grip | blade
    pole, _ = rod(canvas, 29, 4, 29, 56, 1.2, ("sand", "path"), 0.66, foot, 0.5, shine=0.1)                   # la perche et sa fourche
    fork = (box(canvas, 27, 56, 31, 57) | box(canvas, 27, 57, 27, 61) | box(canvas, 31, 57, 31, 61) | box(canvas, 28, 55, 30, 57))
    iron_work(canvas, fork, 0.8 - 0.3 * (xs - 27) / 4, 1410, foot + 30, rust=0.3, bright=True)
    kit |= pole | fork
    gaff, _ = rod(canvas, 40, 9, 40, 60, 1.1, ("oak", "straw"), 0.62, foot, 0.5, shine=0.1)                   # la gaffe
    hook = (np.abs(np.hypot(xs + 0.5 - 42.5, ys + 0.5 - 7) - 2.2) < 0.7) & (ys + 0.5 > 6) | box(canvas, 40, 2, 40, 9) | box(canvas, 39, 9, 41, 11)
    iron_work(canvas, hook, 0.8 - 0.3 * (xs - 39) / 5, 1411, foot + 30, rust=0.2, bright=True)
    kit |= gaff | hook
    paddle_shaft, _ = rod(canvas, 52, 6, 52, 40, 1.1, ("straw", "oak"), 0.64, foot, 0.4, shine=0.1)          # la pagaie
    paddle = ellipse(canvas, 52.5, 49, 4.2, 11)
    timber(canvas, paddle, 0.7 - 0.35 * (xs - 48) / 9, 1412, foot + 30, False, ("straw", "oak"), 0.4, ring=False)
    canvas.paint(paddle & (ys > 43), tone(0.72 - 0.38 * (xs - 48) / 9, ("shutter_blue", "boat_blue"), 0.5))
    canvas.paint(paddle & (np.abs(xs + 0.5 - 52.5) < 0.6) & (ys < 58), tone(0.4, ("oak", "wood"), 0.4))
    tee = box(canvas, 49, 4, 55, 6)
    timber(canvas, tee, 0.62, 1413, foot + 30, True, ("oak", "wood"), 0.4, ring=False)
    kit |= paddle_shaft | paddle | tee
    outline(canvas, kit)
    for rail_y in (24, 44):                                                   # les deux lisses et leurs chevilles
        rail = box(canvas, 2, rail_y, 61, rail_y + 3)
        timber(canvas, rail, 0.62 - 0.3 * (ys - rail_y) / 3 - 0.12 * (xs / 61), 1420 + rail_y, foot + 30, True, ("oak", "wood"), 0.45, ring=False)
        canvas.paint(rail & (ys == rail_y), tone(0.85, ("oak", "straw"), 0.4))
        for peg_x in (3, 12, 13, 23, 24, 34, 35, 45, 46, 57, 58):
            dot(canvas, peg_x, rail_y + 1, RAMPS["wood"][1])
        outline(canvas, rail)
    finish(canvas, foot + 2, warmth=0.05, coolness=0.06)
    outline(canvas, opaque(canvas))



PIECES = [
    Piece("nail_barrels", 1, 1.25, 0, 1.19, False, nail_barrels),
    Piece("grinding_wheel", 1, 1.5, 0, 1.44, False, grinding_wheel),
    Piece("metal_rack", 1, 2.25, 0, 2.19, False, metal_rack),
    Piece("boat_on_trestles", 4, 2.25, 0, 2.19, False, boat_on_trestles),
    Piece("plank_rack", 2, 2.5, 0, 2.44, False, plank_rack),
    Piece("steam_box", 2, 1.5, 0, 1.44, False, steam_box),
    Piece("rope_coils", 1, 1, 0, 0.94, False, rope_coils),
    Piece("tar_pot", 1, 1.25, 0, 1.19, False, tar_pot),
    wall_hung("oars_rack", 2, 2, 0.95, oars_rack),
]
