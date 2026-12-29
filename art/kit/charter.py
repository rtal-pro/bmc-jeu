"""La charte du village (D12) : échelle, lumière et rampes de couleur. Seule source de ces valeurs.
Une rampe va de l'ombre à la lumière ; ses ombres tirent vers le violet, ses lumières vers le jaune
(décalage de teinte). Les rampes des essais de finesse (essais/finesse/) sont reprises telles quelles.
"""
import numpy as np

CELL = 32                                           # points par case (Pixel HD seul, D12)

# Lumière venant du nord-ouest, au-dessus. Axes : x vers l'est (droite de l'écran), y vers le sud (bas de
# l'écran), z vers le ciel. Une façade sud (normale 0, 1, 0) est donc à contre-jour : sa couleur se peint à
# la main, la normale ne sert qu'aux variations d'heure et de météo (D11).
LIGHT = np.array([-0.55, -0.72, 0.55])
LIGHT = LIGHT / np.linalg.norm(LIGHT)

BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0


# Les couleurs franches (D14, 17/12, Rodolphe : « Cerne + couleurs ») : l'écart de chaque teinte à son canal le
# plus fort est multiplié par VIVIDNESS, ce qui multiplie sa saturation en gardant sa valeur et sa teinte.
# Saturation moyenne mesurée le 17/12 avant ce réglage : épicerie 0,33, maison rouge 0,60 ; l'image de référence
# de Rodolphe (D14) 0,76.
VIVIDNESS = 1.3
# Les tons intermédiaires (D14, Rodolphe le 17/12 : « il faut augmenter le nombre de couleurs ») : une ombre
# peinte avec une rampe (canvas.to_ramp) prend aussi les tons mêlés entre deux tons voisins, RAMP_SUBSTEPS par
# intervalle. Les tons de la rampe restent ses repères : rampe[i] désigne toujours le même ton.
RAMP_SUBSTEPS = 3


def ramp(*codes):
    colours = np.array([tuple(int(code[i:i + 2], 16) for i in (1, 3, 5)) for code in codes], float)
    strongest = colours.max(axis=1, keepdims=True)
    return np.clip(np.round(strongest - (strongest - colours) * VIVIDNESS), 0, 255).astype(np.uint8)


RAMPS = {
    # le paysage (essais de finesse du 17/12/2026)
    "chalk": ramp("#3d3858", "#5a5679", "#7f7c9c", "#a9a6bd", "#cfcbd2", "#ebe5da", "#fffaea"),
    "wet_chalk": ramp("#2c3a52", "#3e5468", "#57727c", "#76958d", "#9cb7a3", "#c3d6c0"),
    "flint": ramp("#1d1b2c", "#302d45", "#4a4763"),
    "stone": ramp("#251f30", "#3b3245", "#574a59", "#776570", "#998481", "#bba48f", "#dcc8a4", "#f3e6c4"),
    "grass": ramp("#1b3a2c", "#285a33", "#3a7a38", "#58973f", "#80b84d", "#b2d76a"),
    "leaf": ramp("#122823", "#1c4130", "#2a5f37", "#3f803d", "#5fa144", "#8cc356", "#c2e27a"),
    "scrub": ramp("#141f22", "#223532", "#355046", "#4e6c5b", "#6f8c74", "#97b095", "#c3d4b5"),
    "fern": ramp("#1d4436", "#2f7448", "#55a85a", "#8fd27a", "#d0f0a0"),
    "sand": ramp("#6e5a50", "#977d65", "#bc9f7b", "#d9c195", "#efdfb2"),
    "wet_sand": ramp("#4d4a52", "#6a635f", "#887c6d"),
    "path": ramp("#6b5547", "#8e745d", "#b19674", "#cdb38b", "#e3cfa4"),
    "bark": ramp("#2a1e26", "#47333a", "#6a4c4a", "#8c6a5c"),
    "thrift": ramp("#7c2f63", "#b8538a", "#e47fae", "#ffc3dc"),
    "trefoil": ramp("#c98a12", "#ffd23f", "#fff0a0"),
    "berry": ramp("#b5461b", "#f28c26", "#ffc457"),
    "gorse": ramp("#c79a1e", "#ffd94a"),
    "fall": ramp("#16506e", "#2479a0", "#43a7c7", "#7fd3e2", "#c4f1f4", "#f4ffff"),
    # la mer : du profond au peu profond, puis les fonds d'algues ; sert de palette au plus proche
    "sea": ramp("#0a1c38", "#0e2a4d", "#123a62", "#174c77", "#1d5f88", "#237496", "#2b8aa2", "#37a0ab",
                "#4db5b2", "#6dc9b8", "#97dcc2", "#c2ecd0", "#2a5e5e", "#3c7a6c", "#5a9479", "#86b394"),
    # le village (lot 0)
    "cobble": ramp("#3a3242", "#574b58", "#776a70", "#968a86", "#b5aa9c", "#d3c9b2", "#ece4cc"),
    "brick": ramp("#3a1d2e", "#5e2a35", "#86393a", "#a9503f", "#c66d4b", "#dc9160", "#efb984"),
    # les remparts du marais (lot 5, cahier) : la courtine en brique jaune-beige des Flandres, les tours en brique
    # orangé-rose ; ombres violettes, lumières jaunes
    "brick_yellow": ramp("#3b2836", "#5a3f45", "#7d5b53", "#a07b61", "#bf9a70", "#d8b886", "#ecd3a1", "#f8ebc6"),
    "brick_rose": ramp("#3d1f31", "#62323d", "#8a4a4a", "#b06555", "#cd8263", "#e3a27a", "#f3c59b"),
    "whitewash": ramp("#4b4a6b", "#6f7092", "#9a9cb6", "#c3c4d2", "#e2ddd8", "#f6efe2", "#fffbf0"),
    # le badigeon ocre de la maison jaune (lot 3) : mêmes sept tons que le blanc, ombres violettes, lumières jaunes
    "wash_ochre": ramp("#55425e", "#7f6262", "#ab885e", "#d2ab5e", "#e9c66a", "#f6dc8e", "#fff0c4"),
    "tar": ramp("#14131f", "#1f1e2e", "#2e2d42", "#45455e"),
    "roof_tile": ramp("#3d1a2c", "#652637", "#913a3a", "#b9533c", "#d8723f", "#ef9a4e", "#ffc46e"),
    "slate": ramp("#1c1f33", "#2b3150", "#3e4a6b", "#566684", "#7686a0", "#9eacbf"),
    "glazed": ramp("#141425", "#22233a", "#343852", "#4c5470", "#7a87a6", "#c0d0e8"),
    "glass": ramp("#141a33", "#1d2b4f", "#2b4570", "#4a6f98", "#86aecb", "#d6f0f6"),
    "wood": ramp("#2a1a24", "#4a2c30", "#6e4237", "#93603f", "#b8844f"),
    "shutter_blue": ramp("#1f2a55", "#2d4a86", "#3f6fb3", "#62a0d6", "#9ccbee"),
    "shutter_green": ramp("#163a35", "#225a45", "#357d52", "#57a463", "#8ccb7f"),
    "shutter_red": ramp("#4a1528", "#7a2333", "#a8343a", "#d0563f", "#ef8a5e"),
    "geranium": ramp("#6e1530", "#b3243a", "#e8473f", "#ff8a6a"),
    "iron": ramp("#151322", "#29263b", "#46425c"),
    # Le jeu de tuiles Côte d'Opale (D15, 17/12) : des rampes longues et décalées en teinte (l'ombre tire vers le
    # bleu, la lumière vers le jaune), et pour chaque matière une voisine plus froide ou plus chaude : un sol
    # mêle les deux par taches, et monte à 60 couleurs et plus (Rodolphe : « au moins 60 couleurs ou 90 »).
    "meadow": ramp("#123f3a", "#1a5c40", "#267a3f", "#3b9640", "#5cb144", "#86c84f", "#b7dd62", "#e2ef8c"),
    "meadow_cool": ramp("#0f3a40", "#16564d", "#1f7350", "#2f8f55", "#4aab5e", "#72c46d", "#a3da86"),
    "meadow_warm": ramp("#2a4a2e", "#3f6a30", "#5c8a33", "#7ea53a", "#a5be4a", "#cad66a", "#ece99a"),
    "beach": ramp("#7c5a5c", "#a27662", "#c79a72", "#e2bb86", "#f2d59f", "#fbe9bf", "#fff7e0"),
    "beach_pale": ramp("#7d6068", "#a9847e", "#ccab98", "#e6cdb2", "#f5e4cd", "#fff6ea"),
    "beach_warm": ramp("#83594f", "#ad7a58", "#d09f68", "#e9c07a", "#f6d894", "#fdecb6"),
    "wet_beach": ramp("#4d4658", "#62596a", "#7a6f78", "#958682", "#b09d8e"),
    "earth": ramp("#4a3238", "#6a4840", "#8c6449", "#ac8256", "#c8a067", "#dfbd82", "#f0d8a4"),
    "earth_red": ramp("#52323a", "#764540", "#9a5f48", "#b97c54", "#d49b67", "#e8bb85"),
    "chalk_warm": ramp("#4a3f52", "#6b5e6c", "#948577", "#b8a88f", "#d8c9a9", "#efe3c4", "#fff6df"),
    "chalk_cool": ramp("#34395a", "#4f5779", "#727b9a", "#9aa2bb", "#c4c9d8", "#e6e8ec", "#fbfbf6"),
    "ochre": ramp("#6b4030", "#93603a", "#b88346", "#d6a75c"),
    "algae": ramp("#1d2e25", "#2c4630", "#43613a", "#5f7d42", "#869c52"),
    "wrack_brown": ramp("#2a2118", "#43341f", "#5e4a28", "#7d6433", "#a08646"),
    "marram": ramp("#1d3b40", "#2c5859", "#457868", "#66987b", "#8db893", "#bbd6ae", "#e4eccd"),
    "straw": ramp("#6b4c2c", "#94703c", "#bc964f", "#dcbd6c", "#f3dd9c"),
    "shell": ramp("#6d4a4f", "#9a6a66", "#c69580", "#e5bd9f", "#f7dfc5", "#fff4e8"),
    "shell_orange": ramp("#7a3a2a", "#b25a32", "#dd8443", "#f4ad62", "#ffd391"),
    "mussel": ramp("#151827", "#22283f", "#33405e", "#4c6487", "#7b9bbf", "#b5d1ea"),
    "starfish": ramp("#5e1f2a", "#932f2f", "#c8502f", "#ec7b3c", "#ffad5c", "#ffd88a"),
    "clover_flower": ramp("#9a7b9a", "#d3bfd4", "#fbf2fb"),
    "teal_cloth": ramp("#123f45", "#1c626a", "#2b8a92", "#55b3b6", "#97dad8"),      # la chemise de la pêcheuse (D63)
    "plum_wool": ramp("#3d2557", "#573779", "#744f9b", "#9670b9", "#b896d4"),      # le pull de la grande sœur (D62)
    "boat_blue": ramp("#142245", "#1f3a73", "#2d5ca6", "#4a86cc", "#7fb4e6", "#bfe0f7"),
    "oak": ramp("#3a2620", "#5c3b2a", "#7f5634", "#a37843", "#c69c5c", "#e3c184"),
    "cave_dark": ramp("#07070f", "#0e0f1e", "#16192d", "#1f263d", "#2a344f"),
    "buttercup": ramp("#6e4a10", "#a8771a", "#dca522", "#f7cf34", "#fff07a", "#fffbd2"),
    "boat_green": ramp("#10302a", "#1a5244", "#287760", "#3f9c7c", "#73c3a0", "#b8e6cc"),
    # le phare (lot 3) : le cuivre vert-de-gris du dôme, la flamme de la lanterne
    "verdigris": ramp("#1d3340", "#28524f", "#357561", "#4f9a7a", "#7cc09a", "#b6e2c2"),
    "lamp": ramp("#9a4a1c", "#d8801f", "#ffbd33", "#ffe274", "#fff8d8"),
    # les personnages (D16) : la peau, les cheveux, les étoffes ; l'ombre de chaque rampe tire vers le violet et la
    # lumière vers le chaud (couleurs chatoyantes, technique de Sea of Stars)
    "skin": ramp("#5a2a3a", "#8a4545", "#bf6f5c", "#e39a78", "#f6c29a", "#ffe2c4"),
    "skin_tan": ramp("#3e1f33", "#6b3438", "#9a5544", "#c27b58", "#e0a477", "#f5cfa3"),
    "hair_brown": ramp("#22152a", "#3d2333", "#5e3539", "#82503f", "#a8714c", "#cf9a64"),
    "hair_black": ramp("#120f1e", "#1f1a2e", "#2f2940", "#433c57", "#5f5874"),
    "hair_white": ramp("#4a4766", "#757391", "#a3a2b9", "#cfcdd8", "#efebe8", "#fffdf4"),
    "oilskin": ramp("#4a2d1f", "#7a4a1c", "#b8771a", "#e6a91e", "#ffd23a", "#fff08a"),
    "denim": ramp("#141a3a", "#1e2b57", "#2b4078", "#3d5a9a", "#5a7fbc", "#86a8d6"),
    "navy_wool": ramp("#13142e", "#1c2045", "#28305e", "#38457a", "#4f6196", "#7086b2"),
    "moss_wool": ramp("#18241f", "#24382a", "#335032", "#4a6b3a", "#6a8a46", "#93ab5e"),
    "linen": ramp("#4f4a62", "#7a768a", "#a8a3ad", "#d2cbc8", "#ede6dc", "#fffbf0"),
    "work_brown": ramp("#25161f", "#3f2429", "#5c3730", "#7d4f3b", "#a06e4c", "#c4935f"),
    "rubber": ramp("#101321", "#1a2033", "#273049", "#384562", "#516282"),
    "pack_red": ramp("#3a1029", "#62182d", "#922736", "#c0403c", "#e26a4c", "#f79b70"),
    "felt": ramp("#1f1620", "#33232b", "#4c3536", "#674b42", "#856450"),
    # les habitants du marais (lot 9, D35) : la soutane noir-violet, la blouse grise du maître, le costume du maire,
    # le drap bleu horizon des gardes des portes, la veste olive du garde du marais, les cheveux roux
    "cassock": ramp("#120f1c", "#1d1828", "#2a2336", "#3a3148", "#4f455e", "#6a5f7a"),
    "smock_grey": ramp("#2a2a3a", "#444457", "#626377", "#848699", "#a8abba", "#cdd0da"),
    "suit_dark": ramp("#15141f", "#232231", "#343345", "#4a495d", "#646378", "#827f94"),
    "guard_cloth": ramp("#232c45", "#36445f", "#4c5f7e", "#66809d", "#86a1bb", "#adc4d8"),
    "olive_cloth": ramp("#25261a", "#3a3c24", "#52552f", "#6d703c", "#8b8d4e", "#adad69"),
    "hair_red": ramp("#3a1418", "#62221e", "#8d3a22", "#b65a2a", "#d8813a", "#efab5e"),
    # Quinquin (D40), relevé sur les images de l'Histoire V05
    "hoodie_red": ramp("#4a0c26", "#80122b", "#b81a2a", "#df2730", "#f4483f", "#ff8468"),
    "hair_chestnut": ramp("#2c1218", "#4a1f1a", "#6e341c", "#944f22", "#ba7230", "#dc9c4e"),
    "jeans": ramp("#16204f", "#1f347c", "#2b50a8", "#3f72cc", "#6799e2", "#a0c4f2"),
    "jeans_cuff": ramp("#5a72b0", "#86a3da", "#b4ccf2", "#dfeaff"),
    "boot_leather": ramp("#2c1518", "#4d2620", "#743c29", "#9b5936", "#c07f4e", "#dfa971"),
    "boot_sole": ramp("#a08468", "#d6bd94", "#f4e4bd", "#fff6dc"),
    "satchel_leather": ramp("#33191a", "#573021", "#82502b", "#a97238", "#cf9a4e", "#edc67c"),
    "bed_roll": ramp("#6e4320", "#a8742f", "#dba845", "#f5cd6a", "#ffeaa3"),
    "plaster": ramp("#c98f52", "#f3cf90", "#fff0c4"),
    "eye_blue": ramp("#170f24", "#1f4fa0", "#3f8fe6"),
    "blush": ramp("#c2455a", "#e0687a"),
    "eye": ramp("#170f24", "#2a1f3d", "#3f3358"),
    "glow": ramp("#1b6b6a", "#2fb5a5", "#7ff0d6", "#d8fff2"),
    # Le marais audomarois (lot 2) : des verts plus sombres et plus gras que ceux de la côte, ombres bleu-vert,
    # lumières jaunes ; la vase brun violacé qui luit du ciel ; le grès des rues, gris-beige à reflets bleus ou rouille.
    "fen": ramp("#0b2630", "#0f3a3a", "#155238", "#1f6a38", "#2f843a", "#4b9f40", "#74bb4c", "#a8d662", "#d6ec8a"),
    "fen_cool": ramp("#0a2234", "#0e3542", "#124c4a", "#18654f", "#227f58", "#369a66", "#58b67a", "#8bd296"),
    "fen_warm": ramp("#22301e", "#334826", "#48622b", "#617e30", "#7f9b37", "#a2b544", "#c8ce5c", "#ebe48a"),
    "rush": ramp("#0c1d24", "#132e30", "#1c4236", "#2a583b", "#3f7040", "#5d8a47"),
    "mud": ramp("#1a1320", "#271c27", "#38292d", "#4c3832", "#614a3a", "#795f45", "#937752", "#ad9163"),
    "mud_sheen": ramp("#3c4658", "#5a687a", "#8597a6", "#b4c6cf", "#dde9ec", "#f6fbfb"),
    "silt": ramp("#262a2a", "#363d36", "#4a5240", "#626a4a", "#7c8356", "#989d68"),
    "fen_earth": ramp("#271d24", "#3a2b2d", "#513c35", "#6a513e", "#84684a", "#9f8259", "#b89c6c", "#d1b885"),
    "sandstone": ramp("#2a2938", "#3f3d4b", "#57545e", "#716c72", "#8c8586", "#a89f99", "#c3b9ad", "#dcd3c2", "#f0e9d8"),
    "sandstone_blue": ramp("#212739", "#303a51", "#424f66", "#58677c", "#728194", "#8e9cac", "#adbbc6"),
    "sandstone_rust": ramp("#352024", "#4e2e2b", "#6a4033", "#87553e", "#a36d4b", "#bc875c", "#d4a272"),
    "forget_me_not": ramp("#1f3f8a", "#3a6cc8", "#73a8ec", "#c6e2ff"),
    "ragged_robin": ramp("#6a1f4a", "#a83a72", "#dc6aa0", "#ffb0d2"),
}

# Les plantes à couper (D53), dans le style des bestioles de combat : des tons francs, déjà saturés (sans VIVIDNESS), posés
# en aplats sans tons mêlés (kit/vivid.py), du trait sombre à l'éclat.
def tones(codes):
    return np.array([[int(code[i:i + 2], 16) for i in (0, 2, 4)] for code in codes.split()], np.uint8)


VIVID = {
    "lime": tones("0c3b33 0f6140 1c8f42 4dbf3b 97e046 dcf77a"),
    "sea_green": tones("0b3340 0e5a5a 178a72 3cb98a 86e0a6 d3f7c4"),
    "deep_green": tones("0a2a30 0d4a3c 14703f 2f9a3e 6cc544 b4e65e"),
    "gold": tones("8a4a08 d98a0c ffc21a ffe445 fffab0"),
    "fuchsia": tones("5c1152 a31a78 e32d92 ff62b4 ffb8e0"),
    "rose": tones("8a3a72 cf5f9c f78fc0 ffc4de fff0f6"),
    "white": tones("5a6a9a 9fb0d6 dbe6f7 ffffff ffffff"),
    "cream": tones("94703e d6b878 fae5ae fffbe2 ffffff"),
    "brown": tones("2e130f 5a2614 8a3f1a bf6428 eb9a4a"),
    "orange": tones("7a2208 c94a0a ff7a12 ffa83a ffdc7a"),
    "lilac": tones("4a2a8a 7a4acb a878f0 d0b0ff f3e8ff"),
    "red": tones("6a0f22 b81a2a f03a32 ff6a48 ffb08a"),
    "plume": tones("4d1f4a 84366a bd5f88 eda0a4 ffdcc0"),
    "soil": tones("2a1622 47262c 6b3b32 8f5638 b57a48"),
    "cinnamon": tones("3d180c 7a3312 b8581c e58a34 ffc070"),
    "willow": tones("10303f 1f5c66 3f9488 7cc9a0 bdeec0 f4fff0"),
    "great_willow": tones("0d3540 125a58 1f8a66 4fbf6e a5e67c eefaa8"),   # la couronne du grand arbre (D58)
    "sallow": tones("14323a 1f5a4e 3c8a52 74b548 b9da5e f1f7b4"),
    # les matières des objets et des ouvrages (D57) : bois clair, bois sombre, métal, bleu peint, noir, pierre
    "timber": tones("34180f 6e3b1c a9642a d9963f f5c669 ffe9a6"),
    "teak": tones("24121c 4a2430 7a3f3a a9603f d68c50"),
    "steel": tones("1c2238 3c4a6e 6b80a8 a3b8d6 dbe6f4 ffffff"),
    "blue": tones("14204a 1f4590 2f7fd0 5cb6f2 b0e4ff"),
    "ink": tones("120f1c 262036 443a58"),
    "stone": tones("33304a 625c78 9a92a0 cdc3b8 f3ead6"),
    "lettuce_red": tones("3d0f2e 74193f ab2a4c dd5a5a ffa07a f7e07a"),
}

COLOURS = {
    "foam": np.array([236, 253, 255], np.uint8),
    "wrack": np.array([61, 74, 46], np.uint8),
}

# Un contour est presque noir (D14 ; jusqu'au 17/12, « jamais noir », à 0,45, 0,42, 0,6) : la couleur voisine,
# assombrie au cinquième et tirée vers le violet. Il cerne la silhouette de chaque pièce et chaque objet d'une
# façade : sans lui, un objet se fond dans ce qui l'entoure (le reproche de Rodolphe aux cagettes de l'épicerie).
OUTLINE_FACTOR = (0.2, 0.18, 0.28)
# Une ombre portée assombrit ce qu'elle couvre, dans le même sens (froide).
SHADOW_FACTOR = (0.6, 0.6, 0.74)
