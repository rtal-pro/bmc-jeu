"""Les habitants du marais (lot 9, D35) : vingt-cinq personnages peints comme ceux de la côte (art/pieces/characters.py,
D16), qui marchent au pas (RESIDENT_POSES). Leurs noms sont les tenues que leur donne la distribution
(levels/marsh/residents.json). Aucun objet tenu : chacun se reconnaît à son habit, ses cheveux et sa barbe.
"""
from dataclasses import replace

from kit.figure import Outfit
from kit.gait import RESIDENT_POSES
from piece_index import FIGURE_VIEWS as VIEWS
from pieces import Piece
from pieces.characters import ADULT_MAN, ADULT_WOMAN, ANCHOR_X, ANCHOR_Y, CHILD, ELDER, GIRL, IMAGE_H, IMAGE_W, OLD_WOMAN, frame

GIRL_TALL = replace(GIRL, hip=14.6, shoulder=26.4, head=35.8)
TEEN = replace(CHILD, hip=15.0, shoulder=27.2, head=36.6)
GIRL_SMALL = replace(GIRL, hip=10.4, shoulder=19.6, head=28.4)
GUARD = dict(top="guard_cloth", bottom="guard_cloth", hat="kepi", hat_ramp="guard_cloth", band="pack_red", hem=-4.0, shoes="rubber")

OUTFITS = {
    # La chapelle : l'abbé Dewitte, en soutane jusqu'aux chevilles, le col blanc.
    "marsh_priest": (ELDER, Outfit(top="cassock", bottom="cassock", skirt=True, skirt_length=0.95, collar="linen", hat="none",
                                   hat_ramp="cassock", hair="hair_white", hem=-2.0, shoes="rubber")),
    # L'école : M. Delattre en blouse grise ; trois élèves en tablier d'écolier.
    "marsh_teacher": (ADULT_MAN, Outfit(top="smock_grey", bottom="navy_wool", hat="none", hat_ramp="smock_grey", hair="hair_brown",
                                        beard="hair_brown", hem=-6.0, shoes="felt")),
    "marsh_pupil_titine": (GIRL, Outfit(top="boat_blue", bottom="navy_wool", skirt=True, hat="none", hat_ramp="boat_blue",
                                        hair="hair_brown", hair_style="long", hem=-3.0, shoes="felt", buttons=False)),
    "marsh_pupil_momo": (CHILD, Outfit(top="smock_grey", bottom="denim", hat="beret", hat_ramp="navy_wool", hair="hair_black",
                                       hem=-3.0, shoes="felt", buttons=False)),
    "marsh_pupil_lulu": (GIRL, Outfit(top="shutter_green", bottom="work_brown", skirt=True, hat="none", hat_ramp="shutter_green",
                                      hair="straw", hair_style="long", hem=-3.0, shoes="felt", buttons=False)),
    # La mairie : M. Wattel, costume sombre, col blanc, écharpe tricolore, moustache grise.
    "marsh_mayor": (ADULT_MAN, Outfit(top="suit_dark", bottom="suit_dark", collar="linen", sash=True, hat="none", hat_ramp="suit_dark",
                                      hair="hair_white", beard="hair_white", beard_style="moustache", hem=-4.0, shoes="rubber")),
    # L'épicerie : Ginette, tablier clair, chignon.
    "marsh_grocer": (ADULT_WOMAN, Outfit(top="navy_wool", bottom="work_brown", skirt=True, apron="linen", hat="none",
                                         hat_ramp="navy_wool", hair="hair_brown", hair_style="bun", hem=-1.0, shoes="felt", buttons=False)),
    # L'atelier : Gaston le charron, tablier de cuir ; Fernand, son apprenti, casquette.
    "marsh_wheelwright": (ADULT_MAN, Outfit(top="linen", bottom="work_brown", apron="oak", hat="cap", hat_ramp="felt",
                                            hair="hair_black", beard="hair_black", hem=-2.0, shoes="felt", buttons=False)),
    "marsh_apprentice": (CHILD, Outfit(top="moss_wool", bottom="denim", hat="cap", hat_ramp="work_brown", hair="hair_brown",
                                       hem=-2.5, shoes="felt", buttons=False)),
    # La boulangerie : Dédé, tout en blanc, la toque.
    "marsh_baker": (ADULT_MAN, Outfit(top="linen", bottom="linen", apron="linen", hat="toque", hat_ramp="linen", hair="hair_brown",
                                      hem=-2.0, shoes="felt", buttons=False)),
    # L'estaminet : Jojo, gilet sombre, long tablier blanc, moustache noire.
    "marsh_innkeeper": (ADULT_MAN, Outfit(top="felt", bottom="suit_dark", apron="linen", hat="none", hat_ramp="felt",
                                          hair="hair_black", beard="hair_black", beard_style="moustache", hem=-2.0, shoes="rubber")),
    # La poste : Raymonde, uniforme bleu, casquette.
    "marsh_postwoman": (ADULT_WOMAN, Outfit(top="boat_blue", bottom="navy_wool", skirt=True, hat="cap", hat_ramp="navy_wool",
                                            hair="hair_brown", hair_style="bun", hem=-2.0, shoes="rubber")),
    # L'herboristerie : Mémère Germaine, châle vert, chignon blanc.
    "marsh_herbalist": (OLD_WOMAN, Outfit(top="moss_wool", bottom="navy_wool", skirt=True, hat="none", hat_ramp="moss_wool",
                                          hair="hair_white", hair_style="bun", hem=-1.0, shoes="felt", buttons=False)),
    # Le fumoir : Roger, tablier sombre, bonnet, barbe blanche.
    "marsh_smoker": (ELDER, Outfit(top="work_brown", bottom="denim", apron="felt", hat="beanie", hat_ramp="navy_wool",
                                   hair="hair_white", beard="hair_white", hem=-2.0, shoes="felt", tall_boots=True, buttons=False)),
    # Le maraîcher : Maurice et Huguette, bottes et chapeaux de paille.
    "marsh_farmer": (ADULT_MAN, Outfit(top="linen", bottom="denim", hat="straw", hat_ramp="straw", hair="hair_brown", hem=-2.0,
                                       tall_boots=True, buttons=False)),
    "marsh_farmer_wife": (ADULT_WOMAN, Outfit(top="shutter_blue", bottom="work_brown", skirt=True, apron="linen", hat="straw",
                                              hat_ramp="straw", hair="hair_black", hair_style="bun", hem=-1.0, tall_boots=True, buttons=False)),
    # La maison de Quinquin : son père, pêcheur du marais, vareuse sombre, casquette, moustache, bottes (D39).
    "marsh_father": (ADULT_MAN, Outfit(top="navy_wool", bottom="denim", hat="cap", hat_ramp="work_brown", hair="hair_brown",
                                       beard="hair_brown", beard_style="moustache", collar="oilskin", hem=-3.0, tall_boots=True)),
    # Le reste de la famille, d'après les portraits de Rodolphe (D62) : la mère, le grand-père, les deux sœurs.
    "marsh_mother": (ADULT_WOMAN, Outfit(top="boat_green", bottom="boat_green", skirt=True, apron="linen", hat="none", hat_ramp="linen",
                                         hair="hair_red", hair_style="bun", hem=-1.0, shoes="felt", buttons=False)),
    "marsh_grandfather": (ELDER, Outfit(top="pack_red", bottom="work_brown", collar="linen", hat="cap", hat_ramp="work_brown", hair="hair_white",
                                        beard="hair_white", beard_style="moustache", hem=-2.0, shoes="felt")),
    "marsh_big_sister": (GIRL_TALL, Outfit(top="plum_wool", bottom="denim", hat="none", hat_ramp="plum_wool", hair="hair_red",
                                           hair_style="long", hem=-2.5, shoes="felt", buttons=False)),
    "marsh_little_sister": (GIRL_SMALL, Outfit(top="thrift", bottom="thrift", skirt=True, hat="none", hat_ramp="thrift", hair="hair_red",
                                               hair_style="bun", hem=-2.0, shoes="felt", buttons=False)),
    # Le Minot, le rival : bob blanc à bord bleu, veste bleue.
    "marsh_minot": (CHILD, Outfit(top="boat_blue", bottom="navy_wool", hat="bucket", hat_ramp="whitewash", band="boat_blue", collar="linen",
                                  hair="hair_brown", hem=-3.0, shoes="rubber")),
    # Les trois pêcheurs des pontons, d'après les portraits de Rodolphe (D63).
    "marsh_fisher_1": (ADULT_MAN, Outfit(top="olive_cloth", bottom="work_brown", collar="linen", hat="bucket", hat_ramp="straw", band="pack_red",
                                         hair="hair_brown", beard="hair_brown", hem=-3.0, tall_boots=True)),
    "marsh_fisher_2": (ADULT_WOMAN, Outfit(top="teal_cloth", bottom="navy_wool", hat="beanie", hat_ramp="plum_wool", skin="skin_tan", hair="hair_black",
                                           hair_style="long", hem=-3.0, tall_boots=True, buttons=False)),
    "marsh_fisher_3": (ADULT_MAN, Outfit(top="oilskin", bottom="work_brown", collar="linen", hat="beanie", hat_ramp="boat_blue", hair="hair_black",
                                         hem=-1.0, tall_boots=True)),
    # Les habitants de ses fiches de quête (D65) : le caïd, en survêtement rouge.
    "marsh_villager_4": (TEEN, Outfit(top="pack_red", bottom="pack_red", hat="none", hat_ramp="pack_red", hair="hair_brown", hair_style="tousled",
                                      collar="linen", hem=-2.0, buttons=False, sole="linen")),
    # Le chantier : Albert, faiseur de bacôves, en bleu de travail.
    "marsh_boatwright": (ADULT_MAN, Outfit(top="denim", bottom="denim", hat="cap", hat_ramp="denim", hair="hair_brown",
                                           hem=-2.5, shoes="felt")),
    # Le refuge : Solange, gilet vert, cheveux longs.
    "marsh_bird_keeper": (ADULT_WOMAN, Outfit(top="shutter_green", bottom="work_brown", hat="none", hat_ramp="shutter_green",
                                              hair="hair_brown", hair_style="long", hem=-2.0, tall_boots=True, buttons=False)),
    # La maison d'habitant : Pépère Marcel, béret, moustache blanche.
    "marsh_old_marcel": (ELDER, Outfit(top="oak", bottom="navy_wool", hat="beret", hat_ramp="navy_wool", hair="hair_white",
                                       beard="hair_white", beard_style="moustache", hem=-2.5, shoes="felt")),
    # La cabane du garde : Léon, garde du marais, veste olive, chapeau de feutre.
    "marsh_keeper": (ADULT_MAN, Outfit(top="olive_cloth", bottom="work_brown", hat="felt", hat_ramp="work_brown", hair="hair_black",
                                       hem=-4.0, tall_boots=True)),
    # Les gardes des quatre portes : le même uniforme, le képi ; l'âge, les cheveux et la barbe les distinguent.
    "marsh_guard_gustave": (ADULT_MAN, Outfit(hair="hair_brown", **GUARD)),
    "marsh_guard_hector": (ADULT_MAN, Outfit(hair="hair_red", beard="hair_red", **GUARD)),
    "marsh_guard_firmin": (ELDER, Outfit(hair="hair_white", beard="hair_white", beard_style="moustache", **GUARD)),
    "marsh_guard_jules": (ADULT_MAN, Outfit(hair="hair_black", **GUARD)),
}

PIECES = []
for figure_name, (body, outfit) in OUTFITS.items():
    counts = {animation: len(frames) for animation, frames in RESIDENT_POSES.items()}
    for view in VIEWS:
        for animation, frames in RESIDENT_POSES.items():
            for index, pose in enumerate(frames):
                PIECES.append(Piece(f"{figure_name}_{view}_{animation}{index}", IMAGE_W, IMAGE_H, ANCHOR_X, ANCHOR_Y, False,
                                    frame(body, outfit, pose, view, None), figure=(figure_name, counts, None)))
