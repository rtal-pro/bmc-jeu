# Le marais, lot 4 bis : ranger la carte — plan

**But.** Corriger ce que Rodolphe a vu en jouant la fin du lot 4 (docs/conception/2026-12-18-marais-avis-lot4.md) :
une ville d'un seul pavé, une gadoue qui a un sens, des berges vertes et un chemin le long du Watergang, des
ouvrages de bois droits et sans corde, une flore clairsemée, des abords de maisons dégagés.

**Autorité.** L'avis de Rodolphe, puis D23 (.claude/DECISIONS.md), puis le cahier du marais. Exécution par moi-même,
inline, registre `.superpowers/marais/progress.md`, un relecteur neuf à la fin, une passe de correction.

**Livraison.** Rodolphe joue pendant le lot : la page servie (`dist/bmc-jeu.html`) est réassemblée après chaque
tâche verte ; il recharge.

## Contraintes de tout le lot

- Tests d'abord, vus rouges (art/maps/test_generate.py, outils/check_works.js, art/test_build.py).
- La côte ne bouge pas (check_relief) ; le rejeu reste sans faute.
- Tout le praticable reste atteint (test_every_walkable_cell_is_reached) ; les 9 lieux aussi.
- Aucun fichier de code au-delà de 600 lignes ; noms D7.

## Tâches

### T23 — Une ville d'un seul pavé (avis 1)

`art/maps/soils.py` : les rues prennent `marsh_yard` comme les cours ; le pavé de la ville n'a plus d'humeur (les
dalles). Test `test_town_has_one_paving` : sur les cases de genre STREET, le sol est `marsh_yard`, `marsh_square` ou
`marsh_rampart_bank`. `test_every_marsh_soil_is_laid` range `marsh_street` et `marsh_slabs` parmi les sols retirés
de la carte par D23.

### T24 — La gadoue a un sens (avis 9)

`soils.py` : sur le genre MUD, craquelé (`marsh_cracked_mud`) sur les cases à 2 cases au plus d'une terre sèche
(ni gadoue ni eau) et à plus d'une case de l'eau ; humide (`marsh_mud`) ailleurs. Le craquelé n'est plus une humeur
au hasard. Test `test_mud_dries_outward` : aucune case craquelée ne touche l'eau ; toute case de gadoue qui touche
une terre sèche est craquelée, sauf si elle touche aussi l'eau.

### T25 — Berges vertes, Watergang, abords des maisons (avis 3, 11, 12)

- Autour des mares (genres WATER, DEEP), plus de berge brune : la prairie touche l'eau. La berge brune reste autour de
  la gadoue et des roseaux.
- Le long des deux grands canaux, une bande de 2 cases d'herbe rase (genre MEADOW, sol `marsh_meadow_mown`) sur les
  cases de terre et de roseaux qui les bordent ; aucune plante haute dessus.
- Autour de chaque maison (constructions du plan), 3 cases sans plante qui bloque, et au pied de ses murs un liseré
  d'herbe (sol de prairie), même sur un potager (avis 16).
- Le nord-ouest (avis 17) : la roselière s'ouvre ; on y marche jusqu'à son observatoire sans mur de végétation.

Tests : `test_ponds_have_green_banks` (au moins 90 % des cases de terre qui touchent une mare portent un sol de
prairie) ; `test_watergang_has_a_walkable_bank` (au moins 70 % de la longueur de chaque grand canal a, d'un côté au
moins, 2 cases où l'on marche) ; `test_houses_stand_in_the_clear` (aucune plante qui bloque à 3 cases d'une
construction).

### T26 — Des ouvrages droits (avis 2, 5, 13, 15)

- `terrain.route_curve` : un tronçon de ponton est horizontal ou vertical, jamais en pente douce.
- Le passage d'un chemin de terre sur un canal devient un pont droit en travers du canal, de la largeur du chemin.
- Un platelage qui continue sur un canal reste un platelage (pas de pont collé à un ponton).
- Les pontons de pêche partent droit de la rive, finissent par une plateforme de 3 × 3, et restent à 2 cases au moins
  de tout autre ouvrage.
- `flora.board_directions` lit le sens dans la forme droite.

Tests : `test_platelages_are_straight` (chaque case de platelage dans un carré de 2 × 2 de platelage, aucun carré de
3 × 3 hors des plateformes, au plus 4 coins rentrants par platelage) ; `test_bridges_cross_square` (chaque pont est
un rectangle plein, son long côté en travers de son canal) ; `test_works_do_not_touch` (aucune case de ponton ne
touche une case de pont ; un ponton de pêche est à 2 cases au moins d'un autre ouvrage).

### T27 — Le bois des ouvrages (avis 2, 6, 10, 15)

- Plus de corde : les motifs de ponton perdent leur rambarde (D23) ; `check_works` : aucune rambarde de ponton sur
  la carte.
- Le plancher d'un seul tenant : la tuile de ponton n'a plus de longerons sur ses côtés ; `pose.js` pose un longeron
  sur chaque bord qui donne dehors (pièces `marsh_pier_edge_*`).
- La passerelle des potagers est le même plancher.
- La plateforme du ponton de pêche porte une bitte d'amarrage et une barque amarrée le long.
- La bacôve redessinée : coque goudronnée, plat-bord clair, plancher, bancs, la perche.
- Le phare provisoire des moulins devient une maisonnette provisoire (les moulins viennent au lot 7).

Tests : `test_pier_deck_has_no_side_beams` (art/test_build.py : les 3 colonnes du bord de la tuile ne sont pas plus
sombres que son milieu) ; check_works « aucune corde » ; check_pieces (couleurs).

### T28 — Une flore clairsemée (avis 3, 7, 8, 12)

- Les nénuphars : 4 à 5 % de l'eau calme, en groupes de 2 à 6 cases, jamais à moins de 2 cases d'un potager ;
  `pose.js` les pose de travers (décalage et miroir tirés de la case).
- Les roseaux et les hautes fleurs : des touffes aux bords défaits (`pose.js` : une touffe au bord d'un massif tombe
  une fois sur deux) ; dans la roselière, des trous d'eau.
- Par carré de 8 × 8 cases, 3 espèces de terre et 2 espèces d'eau au plus.
- La densité de (122, 146) pour modèle.

Tests : `test_lilies_are_sparse` ; `test_flora_is_not_crowded` (sur les écrans de 19 × 13 cases, 95 % ont au plus
30 % de cases plantées) ; `test_no_water_plant_by_a_garden` ; `test_banks_teem` reste (seuil inchangé).

### T29 — Suite complète, relecteur, iPad

Suite complète ; mesures ; un relecteur neuf ; une passe ; captures des endroits de l'avis, avant et après, sur
l'iPad.

### T30 — Le potager, parcelle travaillée (D24 ; avis 19 et 20, reçus pendant T27)

- Générateur : `terrain.garden_edges` (l'allée, la berge), `terrain.garden_causeways` (les levées de terre) ; le fossé
  est rendu nu, la berge dehors devient pré fauché, l'allée et le dessous de l'abri sont des pelouses (lawns).
- Flore : plus rien dans le fossé (`marsh_ditch` hors de CALM_WATERS) ; les décors plats sur l'eau libre seulement
  (`flora.open_water`) ; la morène à deux cases du bord ; les légumes se traversent, un légume par bout de rang.
- Jeu de tuiles : légumes de type `sol` ; plus de passerelle ; la terre du potager posée après les herbes.
- Pièces : la terre bêchée (`earth_drawer(cut=True)` : bord sur la case, lèvre de terre retournée).
- Tests : test_garden_ditch_is_bare_water, test_garden_ditch_has_two_green_banks, test_garden_soil_is_a_clean_bed,
  test_crops_can_be_walked, test_floating_plants_keep_off_the_shore.
