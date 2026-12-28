"""Les personnages du jeu (D16) : le héros et les habitants, peints par art/kit/figure.py dans les poses de
art/kit/gait.py. Une image par direction (s, n, o, e), par animation et par pose, nommée
<personnage>_<direction>_<animation><numéro> (heros_e_walk3) ; le moteur choisit l'image (src/da/figures.js).

Les noms des personnages sont ceux des tenues que les cartes donnent à leurs habitants (`tenue: "pecheur"`) :
ils servent à toutes les cartes du jeu, pas seulement à la Côte d'Opale.
"""
from dataclasses import replace
from kit.charter import CELL
from kit.figure import Body, Outfit, paint_figure
from kit.gait import HERO_POSES, VILLAGER_POSES
from piece_index import FIGURE_VIEWS as VIEWS
from pieces import Piece

IMAGE_W, IMAGE_H, ANCHOR_X, ANCHOR_Y = 2, 2, 1, 1.85      # en cases : le pied du personnage dans son image

CHILD = Body(hip=13.0, shoulder=24.0, head=33.6, head_rx=9.0, head_ry=8.4)
ADULT_MAN = Body(hip=17.5, shoulder=31.0, head=40.0, head_rx=8.2, head_ry=7.6, hip_half=3.4, shoulder_half=7.6, chest_half=8.4,
                 chest_depth=5.4, waist_half=7.6, leg=2.8, arm=2.2, arm_length=13.5, hand=2.1)
ADULT_WOMAN = Body(hip=17.0, shoulder=30.0, head=39.2, head_rx=8.0, head_ry=7.5, hip_half=3.2, shoulder_half=6.8, chest_half=7.2,
                   chest_depth=5.0, waist_half=6.0, leg=2.5, arm=1.9, arm_length=12.8, hand=1.9)
ELDER = replace(ADULT_MAN, hip=16.5, shoulder=29.0, head=37.6, stoop=1.6)
GIRL = replace(CHILD, hip=12.6, shoulder=23.2, head=32.6, head_rx=8.6, head_ry=8.1)
OLD_WOMAN = replace(ADULT_WOMAN, hip=16.0, shoulder=28.4, head=37.0, stoop=1.8)

# Le bout de la canne quand le héros pêche, en cases depuis son pied : le moteur y attache le fil.
ROD_TIPS = {"s": (0.3, 0.12), "n": (0.26, -1.42), "o": (-0.92, -1.0), "e": (0.92, -1.0)}

FIGURES = {
    # Quinquin (D40), d'après l'Histoire V05 : le bob rouge à liseré blanc, le sweat à capuche rouge, le jean à revers, les
    # bottines, le sac de cuir et sa natte roulée, la canne sur le dos.
    "heros": (CHILD, Outfit(top="hoodie_red", bottom="jeans", hat="bucket", hat_ramp="hoodie_red", band="whitewash",
                            hair="hair_chestnut", hair_style="tousled", eyes="eye_blue", plaster=True, hoodie=True, hem=-1.5,
                            shoes="boot_leather", sole="boot_sole", cuff="jeans_cuff", pack=True, pack_ramp="satchel_leather",
                            roll_ramp="bed_roll", rod=True, buttons=False), HERO_POSES, ROD_TIPS),
    "pecheur": (ELDER, Outfit(top="navy_wool", bottom="work_brown", hat="cap", hat_ramp="navy_wool", hair="hair_white",
                              beard="hair_white", hem=-1.5, shoes="felt", buttons=False), VILLAGER_POSES, None),
    "forestier": (ADULT_MAN, Outfit(top="moss_wool", bottom="work_brown", hat="felt", hat_ramp="felt", band="pack_red",
                                    hair="hair_black", beard="hair_black", hem=-4.0, shoes="felt", tall_boots=True), VILLAGER_POSES, None),
    "meuniere": (ADULT_WOMAN, Outfit(top="linen", bottom="boat_blue", skirt=True, apron="linen", hat="straw", hat_ramp="straw",
                                     band="oilskin", hair_style="bun", hem=-1.0, shoes="felt", buttons=False), VILLAGER_POSES, None),
    "guetteuse": (GIRL, Outfit(top="shutter_green", bottom="work_brown", hat="straw", hat_ramp="straw", band="pack_red",
                               hair="hair_black", hair_style="long", hem=-2.5, shoes="felt", buttons=False), VILLAGER_POSES, None),
    # Les gens de la côte : les récupérateurs (bonnet de laine rouge, veste de toile, bottes), le mécanicien de leur
    # atelier (salopette de toile bleue sur la chemise, casquette), la vieille dame (châle, tablier, chignon blanc).
    "recuperateur": (ADULT_MAN, Outfit(top="work_brown", bottom="denim", hat="beanie", hat_ramp="pack_red", hair="hair_brown",
                                       hem=-2.5, tall_boots=True), VILLAGER_POSES, None),
    "mecanicien": (ADULT_MAN, Outfit(top="linen", bottom="denim", apron="denim", hat="cap", hat_ramp="felt", hair="hair_black",
                                     hem=-1.0, shoes="felt", buttons=False), VILLAGER_POSES, None),
    "vieille": (OLD_WOMAN, Outfit(top="navy_wool", bottom="work_brown", skirt=True, apron="linen", hat="none", hat_ramp="felt",
                                  hair="hair_white", hair_style="bun", hem=-1.0, shoes="felt", buttons=False), VILLAGER_POSES, None),
}


def frame(body, outfit, pose, view, rod_tips):
    return lambda canvas: paint_figure(canvas, body, outfit, pose, view, ANCHOR_X * CELL, ANCHOR_Y * CELL,
                                       rod_tips[view] if rod_tips else None)


PIECES = []
for figure_name, (body, outfit, poses, rod_tips) in FIGURES.items():
    if figure_name == "heros":                         # Quinquin a ses propres images (D41, hero_pack.py)
        continue
    counts = {animation: len(frames) for animation, frames in poses.items()}
    for view in VIEWS:
        for animation, frames in poses.items():
            for index, pose in enumerate(frames):
                PIECES.append(Piece(f"{figure_name}_{view}_{animation}{index}", IMAGE_W, IMAGE_H, ANCHOR_X, ANCHOR_Y, False,
                                    frame(body, outfit, pose, view, rod_tips), figure=(figure_name, counts, rod_tips)))
