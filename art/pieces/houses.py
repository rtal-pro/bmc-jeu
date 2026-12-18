"""Les maisons peintes par le générateur. L'emprise et la porte de chaque maison sont lues
dans la carte (kit/village_map.py) ; seuls les choix d'aspect sont écrits ici.
"""
from kit.flemish_house import HouseSpec, anchor_y, draw_house, image_cells, lantern_cells
from kit.village_map import buildings
from pieces import Piece


def spec_from_map(name, **looks):
    building = next(building for building in buildings() if building.name == name)
    door_col = building.width // 2 if building.door_x is None else building.door_x   # maison fermée : la porte au milieu, devant l'habitant du seuil
    return HouseSpec(building.width, building.height, door_col, **looks)


HOUSE_SPECS = {
    # l'épicerie, sur la place : pignon à gradins badigeonné, ardoise, devanture verte et sa lanterne
    "house_epicerie": spec_from_map("house_epicerie", front="stepped_gable", roof="slate", wall="whitewash",
                                    shutters="shutter_green", door="shutter_green", flowers="geranium",
                                    shopfront=True, lantern=True, seed=11),
    # la maison rouge, à l'est de la place : maison de pêcheur basse, gouttière sur la rue, brique et tuile flamande
    "house_maison_rouge": spec_from_map("house_maison_rouge", front="eaves", roof="roof_tile", wall="brick",
                                        shutters="shutter_red", door="shutter_red", flowers="thrift", seed=4),
    # Lot 3 : le reste du village, du même générateur. Les maisons alternent pignon à gradins et gouttière sur rue,
    # brique et badigeon, tuile, ardoise et tuile vernissée, pour que deux voisines ne se ressemblent jamais.
    # la maison du chef, la plus grande : brique, ardoise, drapeau et plaque MAIRIE, lanterne
    "house_mairie": spec_from_map("house_mairie", front="stepped_gable", roof="slate", wall="brick",
                                  shutters="shutter_blue", door="shutter_blue", flowers="geranium", lantern=True,
                                  sign="flag", seed=21),
    # la maison jaune : badigeon ocre, gouttière sur rue, tuile flamande
    "house_maison_jaune": spec_from_map("house_maison_jaune", front="eaves", roof="roof_tile", wall="wash_ochre",
                                        shutters="shutter_green", door="shutter_green", flowers="geranium", seed=8),
    # la maison blanche aux volets bleus : pignon à gradins, tuile vernissée sombre
    "house_maison_bleue": spec_from_map("house_maison_bleue", front="stepped_gable", roof="glazed", wall="whitewash",
                                        shutters="shutter_blue", door="shutter_blue", flowers="thrift", seed=15),
    # la maisonnette, la plus petite : petit pignon à gradins blanc, volets rouges
    "house_maisonnette": spec_from_map("house_maisonnette", front="stepped_gable", roof="roof_tile", wall="whitewash",
                                       shutters="shutter_red", door="shutter_red", flowers="geranium", seed=6),
    # l'atelier des récupérateurs : brique, ardoise, grande porte charretière, enseigne à la clé, pas de fleurs
    "house_atelier": spec_from_map("house_atelier", front="eaves", roof="slate", wall="brick",
                                   shutters="shutter_green", door="oak", flowers="", carriage_door=True,
                                   sign="wrench", seed=33),
    # le refuge des bestioles : pignon à gradins blanc, enseigne au phoque, lanterne
    "house_refuge": spec_from_map("house_refuge", front="stepped_gable", roof="roof_tile", wall="whitewash",
                                  shutters="shutter_green", door="shutter_green", flowers="thrift", sign="seal",
                                  seed=12),
    # la maison blanche de l'est : gouttière sur rue, ardoise, volets rouges
    "house_maison_blanche_est": spec_from_map("house_maison_blanche_est", front="eaves", roof="slate", wall="whitewash",
                                              shutters="shutter_red", door="shutter_red", flowers="geranium", seed=27),
    # la maison du sud-est : brique, pignon à gradins, tuile
    "house_maison_sud_est": spec_from_map("house_maison_sud_est", front="stepped_gable", roof="roof_tile", wall="brick",
                                          shutters="shutter_green", door="shutter_green", flowers="geranium", seed=18),
    # la maison du gardien, près du phare : brique, tuile vernissée, volets bleus de marin
    "house_maison_gardien": spec_from_map("house_maison_gardien", front="eaves", roof="glazed", wall="brick",
                                          shutters="shutter_blue", door="shutter_blue", flowers="thrift", seed=3),
}


def house_piece(name, spec):
    width, height = image_cells(spec)
    return Piece(name, width, height, 0, anchor_y(spec), False, lambda canvas: draw_house(canvas, spec),
                 lamp=lantern_cells(spec))


PIECES = [house_piece(name, spec) for name, spec in HOUSE_SPECS.items()]
