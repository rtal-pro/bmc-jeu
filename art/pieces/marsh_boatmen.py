"""Les bateliers du marais (lot 10, D37) : quatre personnages peints comme les habitants (pieces/marsh_characters.py,
D16), debout à l'arrière des bacôves qu'ils mènent à la perche sur les longs biefs (src/app/boats.js). Ils ne
marchent pas : seulement leurs images de repos et de clignement, comme les personnages de la côte. Aucun habitant de
la ville ne les double : on ne voit pas le même homme au potager et sur l'eau.
"""
from kit.figure import Outfit
from kit.gait import RESIDENT_POSES
from piece_index import FIGURE_VIEWS as VIEWS
from pieces import Piece
from pieces.characters import ADULT_MAN, ADULT_WOMAN, ANCHOR_X, ANCHOR_Y, ELDER, IMAGE_H, IMAGE_W, OLD_WOMAN, frame

OUTFITS = {
    # Désiré, le vieux passeur : sarrau bleu, chapeau de feutre, barbe blanche, bottes.
    "marsh_boatman_desire": (ELDER, Outfit(top="boat_blue", bottom="work_brown", hat="felt", hat_ramp="felt", hair="hair_white",
                                           beard="hair_white", hem=-3.0, tall_boots=True, buttons=False)),
    # Zoé, la maraîchère qui mène ses légumes au marché : tablier, chapeau de paille, chignon roux.
    "marsh_boatwoman_zoe": (ADULT_WOMAN, Outfit(top="linen", bottom="navy_wool", skirt=True, apron="shutter_blue", hat="straw",
                                                hat_ramp="straw", hair="hair_red", hair_style="bun", hem=-1.0, tall_boots=True,
                                                buttons=False)),
    # Baptiste, le pêcheur d'anguilles : vareuse vert mousse, bonnet rouge, barbe noire.
    "marsh_eel_fisher_baptiste": (ADULT_MAN, Outfit(top="moss_wool", bottom="denim", hat="beanie", hat_ramp="pack_red", hair="hair_black",
                                                    beard="hair_black", hem=-2.0, tall_boots=True, buttons=False)),
    # Mémé Rosalie, la vannière qui va couper l'osier : fichu rouge, châle de laine, cheveux blancs en chignon.
    "marsh_basket_maker_rosalie": (OLD_WOMAN, Outfit(top="pack_red", bottom="work_brown", skirt=True, apron="linen", hat="none",
                                                     hat_ramp="pack_red", hair="hair_white", hair_style="bun", hem=-1.0,
                                                     tall_boots=True, buttons=False)),
}
POSES = {animation: RESIDENT_POSES[animation] for animation in ("idle", "blink")}

PIECES = [Piece(f"{figure_name}_{view}_{animation}{index}", IMAGE_W, IMAGE_H, ANCHOR_X, ANCHOR_Y, False,
                frame(body, outfit, pose, view, None), figure=(figure_name, {name: len(frames) for name, frames in POSES.items()}, None))
          for figure_name, (body, outfit) in OUTFITS.items() for view in VIEWS
          for animation, frames in POSES.items() for index, pose in enumerate(frames)]
