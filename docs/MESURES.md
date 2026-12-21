# Mesures du jeu

Chiffres relevés, jamais estimés : une ligne par relevé, datée. Les mesures d'avant le 17/12/2026 sont dans l'archive
`projet-l/archives-2026-12-17.tar.gz` (`bac-a-sable/art/MESURES.md`).

## Rejeu (`node outils/replay.mjs`)

| Date | Empreinte | Ce qui a changé |
|---|---|---|
| 17/12/2026 | `5135ec007ed9e0cb`, 15 796 relevés, 6 entrées × 2 règles de pêche × 6 000 images, 6 cartes faussées | dépôt propre (D17). Comparé au journal de l'archive limité à la côte : 15 796 relevés des deux côtés, 22 lignes différentes, toutes des cases autour d'un intérieur (sol « cloison » → nul) ; 0 différence une fois ce sol ramené à nul |
| 18/12/2026 | `5135ec007ed9e0cb`, inchangée | lots 0 et 1 du marais (D19) : le rejeu joue la côte seule et relit le marais au vérificateur (accepté, 0 faute) ; `explorer` réécrit en tableaux d'entiers, mêmes trajets |

## Image (`outils/check_relief.js`, page de l'archive contre page du dépôt)

| Date | Scène | Points différents | dont de plus de 8 niveaux | Écart moyen |
|---|---|---|---|---|
| 17/12/2026 | dunes, 10 h | 4 886 sur 967 600 | 84 | 0,0125 |
| 17/12/2026 | dunes, 22 h | 240 | 48 | 0,0017 |
| 17/12/2026 | devant l'épicerie, 17 h | 1 043 | 140 | 0,0063 |
| 17/12/2026 | la place, 13 h | 3 499 | 104 | 0,0090 |
| 17/12/2026 | dans l'épicerie | 0 | 0 | 0 |

Cause prouvée (D17) :
- la planche passe de 640 × 5 368 à 576 × 3 992 points ;
- les 43 pièces posées dehors y changent toutes de place ;
- les 31 immobiles rendent la même image au point près ;
- seules les 12 qui ondulent au vent bougent de quelques points.

Les références du dépôt (`outils/references/relief/`) sont prises sur la page du dépôt : la page refabriquée les rend
au point près (0 point d'écart sur les quatre scènes).

## Pages

| Date | Fichier | Taille | Contenu |
|---|---|---|---|
| 17/12/2026 | `dist/bmc-jeu.html` | 2 771 900 octets, 3 651 lignes | 544 pièces dans la planche (sols peints dépliés), planche 576 × 3 992 points, carte graphique jusqu'à 8 192 |
| 17/12/2026 | `dist/catalogue.html` | 1 601 603 octets | 9 onglets, 332 pièces montrées. Agrandissement à l'écran : de 0,93 (maisons, paysage) à 5,38 (rivage, portrait). Retirée le soir même (D18) |
| 17/12/2026 | `dist/bmc-jeu.html`, avec l'Atelier et le catalogue (D18) | 2 810 051 octets, 3 839 lignes | +38 151 octets : les places du catalogue et son code, aucune image en plus. Mêmes agrandissements que la page retirée, de 0,93 à 5,38. Atelier en paysage : 696 points de contenu pour 744 de place |
| 18/12/2026 | `dist/bmc-jeu.html`, avec le marais (lots 0 et 1, D19) | 2 882 044 octets, 4 286 lignes | +71 993 octets : la carte du marais (JSON), la mini-carte, le sol par carrés, le compteur d'images |
| 18/12/2026 | `dist/bmc-jeu.html`, avec les 20 sols du marais (lot 2, D20) | 7 690 573 octets, 4 399 lignes | +4,81 Mo : 2 080 images de sols du marais (20 sols × 52 carreaux, couleur et relief), 4,60 Mo en base 64, 2,2 Ko par image en moyenne. Planche 576 × 6 332 points pour une limite de 8 192 : **les lots 3 à 8 la feront déborder**, une seconde planche sera à prévoir. Catalogue : 2 biomes, 12 onglets, 1 372 pièces |

## Contrôles dans le navigateur (Chrome 159, Playwright 1.66)

| Date | Contrôle | Résultat | Durée |
|---|---|---|---|
| 17/12/2026 | `check_pieces.js` | 544 pièces, 0 problème, 0 erreur | 2,9 s |
| 17/12/2026 | `check_relief.js` | 4 scènes à 0 point d'écart ; pan est / pan ouest 1,23 le matin et 0,55 le soir ; réverbère +54 au pied, 0 derrière la lanterne, +23 sur la lanterne ; pavé à midi 0,994 du sol plat | 61,3 s |
| 17/12/2026 | `walk_village.js` | 22 étapes sur 22 | 5 min 23 s |
| 17/12/2026 | `check_catalogue.js` | 9 onglets × 2 sens : 0 défilement, 0 déplacement, 0 erreur, le nom de la pièce touchée s'affiche | 2,7 s |
| 17/12/2026 | `check_catalogue.js`, l'Atelier et le catalogue dans la page du jeu (D18) | position dehors (52, 18, 4) et dans l'épicerie ; 9 onglets × 2 sens : 0 défilement, 0 déplacement, 0 erreur ; héros immobile, flèche tenue 0,6 s catalogue ouvert ; s'ouvre sur « Intérieurs » dans l'épicerie | 127,4 s |
| 17/12/2026 | après D18 : `check_pieces.js`, `check_relief.js`, `walk_village.js` | 544 pièces ; 4 scènes à 0 point d'écart, mêmes rapports de lumière ; 22 étapes sur 22 | 4,0 s ; 86,3 s ; 5 min 49 s |
| 17/12/2026 | page du jeu sur iPad, 1 180 × 820 et 820 × 1 180 | 0 défilement, 0 erreur ; seule l'aide du clavier s'efface après usage (cachée sur écran tactile) | — |
| 18/12/2026 | après les lots 0 et 1 : `check_pieces.js`, `check_relief.js`, `walk_village.js` (sur `?carte=opal-coast-village`) | 544 pièces ; 4 scènes à 0 point d'écart ; 22 étapes sur 22 | — |
| 18/12/2026 | `check_hud.js 2` | mini-carte, agrandie (les 9 noms de lieux entiers) puis refermée, cachée dans l'épicerie ; 4 voyages marais ↔ côte ; Atelier à 0 défilement avant et après, aux deux sens ; 0 erreur | — |
| 18/12/2026 | `check_catalogue.js 2` | 0 défilement, 0 déplacement, 0 erreur | — |
| 18/12/2026 | `walk_marsh.js 2` | 16 étapes sur 16 : départ (79, 102) étage 3 ; les 9 lieux atteints ; panneau de la sortie lu ; bord ouest sans vide, aux deux sens ; calcul d'une image sous 2 ms ; 0 erreur | ~10 min |

## La chaîne entière, depuis zéro (`art/out` et `dist` effacés)

| Date | Étape | Durée | Résultat |
|---|---|---|---|
| 17/12/2026 | `art/build.py` | 18,2 s | 544 pièces |
| 17/12/2026 | `art/test_build.py` | 19,5 s | 0 échec |
| 17/12/2026 | `art/kit/test_kit.py` | 0,2 s | 0 échec |
| 17/12/2026 | `outils/assembler.py` | 0,1 s | page du jeu |
| 17/12/2026 | `outils/catalogue.py` | 2,1 s | catalogue (depuis D18 : appelé par l'assembleur, 0,7 s à eux deux) |
| 17/12/2026 | `outils/replay.mjs` | 2,8 s | identique à la référence |
| 17/12/2026 | les quatre contrôles dans le navigateur | 6 min 30 s | tous verts |

Deux passages de suite rendent les mêmes octets : les images des pièces, `src/da/pieces_index.js`,
`src/da/painted_light.js`, `dist/bmc-jeu.html` et `dist/catalogue.html`. Après D18, deux assemblages de suite rendent
la même page (empreinte `b4e2f68625defc3b`).

## Le marais (lots 0 et 1, D19)

| Date | Mesure | Valeur | Lecture |
|---|---|---|---|
| 18/12/2026 | `art/maps/generate.py` | 1,8 s ; `marsh.json` identique d'un passage à l'autre | carte de 200 × 200 cases ; relancé par chaque assemblage |
| 18/12/2026 | `art/maps/test_generate.py` | 11 tests, 0 échec, 2,9 s | dont la carte du disque égale au plan (avant la relecture : 10 tests, et non 11 comme écrit d'abord) |
| 18/12/2026 | parts de la carte | eau 32,8 %, roselières 17,8 %, prairie 17,2 %, bois 13,5 % | cahier : eau 30–40, roseaux 15–25, prairie 12–25 |
| 18/12/2026 | page prête (Chrome, PC) | 2,7 s | du chargement au premier tour de jeu |
| 18/12/2026 | préparation de la carte du marais | 1,8 s | cahier, carte d'essai : 1,2 s |
| 18/12/2026 | calcul d'une image (script : un pas et une image, 300 fois en marchant) | médiane 0,8 ms, pire 5 % 1,6 ms | cahier, critère 3 : sous 2 ms en médiane |
| 18/12/2026 | sol dessiné par image | 7 962 à 12 294 sommets sur 244 284 (3 à 5 %) | le reste est hors de l'écran (sol par carrés de 16 × 16) |
| 18/12/2026 | un toucher : recherche de chemin sur tout le marais | médiane 3,5 ms, 95 % sous 4,2 ms, pire 11,1 ms (120 touchers) ; avant la réécriture : 7,1 / 10,2 / 14,4 ms | une image dure 16,7 ms : un toucher n'en coûte aucune |
| 18/12/2026 | images en marchant (Chrome sans carte graphique) | intervalle médian 83 ms, pire 5 % 100 ms (12 images/s) | rendu logiciel, comme pour la côte (12 à 15) : **non représentatif, à relire sur l'iPad** |
| 18/12/2026 | lot 2 : page prête (Chrome, PC) | 4,0 s en paysage, 4,1 s en portrait (lot 1 : 2,7 à 3,0 s) | +1 s pour 4,8 Mo d'images ; **à relire sur l'iPad** avant d'en fixer le budget |
| 18/12/2026 | lot 2 : préparation de la carte | 2,4 s (lot 1 : 1,8 à 2,0 s) | les couches de sol : 20 sols, et les humeurs portent leur sol de base dessous |
| 18/12/2026 | lot 2 : calcul d'une image | médiane 0,8 ms, pire 5 % 1,3 ms | critère 3 tenu (sous 2 ms) |
| 18/12/2026 | lot 2 : sol dessiné par image | au plus 16 032 sommets sur 462 768 (3,5 %) | le double du lot 1 en tout (les humeurs ajoutent une couche), le même tiers à l'écran |
| 18/12/2026 | lot 2 : un toucher | moyenne 6,2 ms, pire 10,4 ms | inchangé |
| 18/12/2026 | lot 2 : D20 sur la carte | 0 carreau plein identique à son voisin | contrôlé par walk_marsh |
| 18/12/2026 | lot 2 : humeurs | prairie : fleurie 16 %, fauchée 17 %, pâture 23 % ; chemin herbu 33 % ; gadoue craquelée 48 % ; dalles 35 % ; 0 case en miette | test_moods_are_patches : moins de 2 % en miettes, aucune au-delà de 70 % |
| 18/12/2026 | lot 2 : suite complète | test_build 0 échec, test_generate 13 tests 0 échec, rejeu `5135ec007ed9e0cb` identique, check_pieces, check_relief, walk_village, check_catalogue 2, check_hud 2, walk_marsh 2 (19 étapes) : tous verts, 0 erreur | — |
| 18/12/2026 | relecture du lot 2 : contraste répété (image moyenne des pleins au poids de leur fréquence, floutée 7 × 7) | chemin herbu 28,7 → 6,8 ; cour 28,7 → 10,0 ; pâture 16,3 → 7,0 ; talus 10,3 → 4,8 ; sous-bois 9,2 → 8,8 ; tous les sols naturels ≤ 9,6 ; dalles 26,8, planches 16,0, rue 12,9, briques 12,4 (motifs réguliers, sans plafond) | côte : herbe 5,8, place pavée 10,4 ; test_marsh_grounds_hide_the_grid (9 naturel, 12 pavage irrégulier) |
| 18/12/2026 | relecture du lot 2 : sols en ruban | berge 1 207 cases, sol de roselière 1 799, talus 441 ; part des cases qui touchent un coin plein : au moins 70 % (avant : berge 22 %, roselière 2 %, talus 4 %) | test_narrow_soils_get_full_tiles |
| 18/12/2026 | relecture du lot 2 : humeurs | prairie : fleurie 14 %, fauchée 13 %, pâture 21 % ; chemin herbu 33 % ; gadoue craquelée 63 % (sur 168 cases) ; dalles 36 % | la gadoue n'a plus que 168 cases : la berge élargie en a pris |
| 18/12/2026 | relecture du lot 2 : page | 7 682 216 octets ; prête en 3,0 s (Chrome sans écran, PC), lue dans l'Atelier | l'iPad la lira dans l'Atelier, ligne « Page prête en … s » |

## Le marais, lot 3 : l'eau (D21)

| Date | Mesure | Valeur | Lecture |
|---|---|---|---|
| 18/12/2026 | calcul d'une image (300 fois en marchant) | médiane 1,0 ms, pire 5 % 2,2 ms (lot 2 : 0,8 / 1,3 ms) | critère 3 tenu en médiane (sous 2 ms) ; le pire 5 % passe 2 ms : les gouttes de la fontaine et le style des huit eaux |
| 18/12/2026 | coût de l'eau sur la carte graphique | non mesurable ici | Chrome sans écran dessine en logiciel ; **à relire dans l'Atelier sur l'iPad** |
| 18/12/2026 | images en marchant (Chrome sans carte graphique) | intervalle médian 100 ms, pire 5 % 133 ms | rendu logiciel, **non représentatif** |
| 18/12/2026 | page | 7 846 434 octets (lot 2 : 7 682 216, + 164 Ko : la fontaine, le shader de l'eau) | — |
| 18/12/2026 | page prête (Chrome, PC) | 4,1 s en paysage, 4,4 s en portrait (lot 2 : 4,0 / 4,1 s) | à relire sur l'iPad |
| 18/12/2026 | préparation de la carte | 2,45 s (lot 2 : 2,4 s) | — |
| 18/12/2026 | un toucher : recherche de chemin | moyenne 9 ms, pire 25 ms (lot 2 : 6,2 / 10,4 ms) | sous une image (16,7 ms) en moyenne ; le pire coûte une image et demie, à surveiller |
| 18/12/2026 | « eau magnifique » sur la carte | 156 écrans d'iPad paysage avec au moins 25 % d'eau : tous ont un reflet, une chose qui flotte, une qui bouge | check_water, rouge par mutation (41 écrans sans flotte) |
| 18/12/2026 | la fontaine | 129 couleurs (margelle et rosace, 15 × 15 cases), 734 (vasque) ; au moins 40 gouttes et 3 ondes en vie après 60 images | check_water « la grande fontaine jaillit » |
| 18/12/2026 | suite complète | test_build 0 échec, test_generate 0 échec, rejeu `5135ec007ed9e0cb` identique, check_pieces 1 586 pièces, check_relief, walk_village, check_catalogue 2, check_hud 2, walk_marsh 2, check_water 11/11 : tous verts, 0 erreur | — |
| 18/12/2026 | passe de la relecture : ce qui flotte sur une eau à flotte = 0 | 0 point couvert (avant : 11 à 27 points sur 20 × 12 cases, la mer de la côte) | check_water_shader, sur les fonctions mêmes de FS_EAU |
| 18/12/2026 | passe de la relecture : le plus grand saut d'une image à la suivante | ce qui flotte : 0,083 de la couverture (avant : 2,07 à 22,5 s, toute la couche) ; lentilles sur l'eau qui coule : pire 0,060, médiane 0,042 (avant : 0,247, médiane 0) | check_water_shader, seuil 0,1 |
| 18/12/2026 | passe de la relecture : calcul d'une image | médiane 1,2 ms, pire 5 % 3,3 ms (avant : 1,0 / 2,2 ms) | médiane sous 2 ms (critère 3) ; la hausse du pire 5 % n'a pas de cause établie (rendu logiciel, un seul passage) — à relire sur l'iPad ; page 8 003 857 octets (les 42 pièces du lot 4) |

## Le marais, lot 4 : végétation, potagers, pontons, barques (D22)

| Date | Mesure | Valeur | Lecture |
|---|---|---|---|
| 18/12/2026 | calcul d'une image (300 fois en marchant) | médiane 1,1 ms, pire 5 % 2,1 ms (lot 3 : 1,2 / 3,3 ms) | critère 3 tenu en médiane (sous 2 ms) ; rendu logiciel, à relire sur l'iPad |
| 18/12/2026 | images en marchant (Chrome sans carte graphique) | intervalle médian 116 ms, pire 5 % 133,5 ms | rendu logiciel, **non représentatif** |
| 18/12/2026 | page | 8 078 959 octets (lot 3 : 8 003 857) | — |
| 18/12/2026 | page prête (Chrome, PC) | 4,3 s en paysage, 4,3 s en portrait | à relire sur l'iPad |
| 18/12/2026 | un toucher : recherche de chemin | moyenne 7 ms, pire 11,3 ms | sous une image (16,7 ms) |
| 18/12/2026 | la flore posée | nénuphars blancs 1 012, jaunes 1 606 (14 % de l'eau calme) ; ponts 197 cases, pontons 1 337, passerelles 62, bouts de ponton 10 ; 12 à 21 légumes et un arrosoir par potager ; 0,67 des berges voient 3 espèces sur 5 × 5 | Rodolphe en jouant : trop dense, trop mélangé, nénuphars en grille (lot 4 bis) |
| 18/12/2026 | rambardes face à une case praticable | 0 (avant la relecture : 279) | check_works, sur toute la carte |

## Le marais, lot 4 bis : les avis de Rodolphe (D23, D24)

| Date | Mesure | Valeur | Lecture |
|---|---|---|---|
| 18/12/2026 | calcul d'une image (300 fois en marchant) | médiane 0,8 ms, pire 5 % 1,2 ms (lot 4 : 1,1 / 2,1 ms) | critère 3 tenu (sous 2 ms) ; moins de plantes à poser ; rendu logiciel, à relire sur l'iPad |
| 18/12/2026 | images en marchant (Chrome sans carte graphique) | intervalle médian 99,9 ms, pire 5 % 116,8 ms | rendu logiciel, **non représentatif** |
| 18/12/2026 | page | 8 082 400 octets (lot 4 : 8 078 959) | — |
| 18/12/2026 | page prête (Chrome, PC) | 4,2 s en paysage | à relire sur l'iPad |
| 18/12/2026 | un toucher : recherche de chemin | moyenne 7,1 ms, pire 15,8 ms (lot 4 : 7 / 11,3 ms) | sous une image (16,7 ms) |
| 18/12/2026 | la flore posée | plantes d'accent 5,3 % de la carte (lot 4 : 13,6 %) ; 96 % des écrans de 19 × 13 cases en ont au plus 12 % (modèle (122, 146) : 9 %) ; nénuphars 147 cases en 38 herbiers de 2 à 6 (lot 4 : 2 618) ; au plus 3 espèces sur la terre et 2 sur l'eau par carré de 8 × 8 ; 0,34 des berges voient 3 espèces sur 5 × 5 (seuil 1/3) | Rodolphe trouvait le lot 4 trop dense, trop mélangé |
| 18/12/2026 | la roselière | 16,5 % de la carte (lot 4 : 17,0 %) ; aucun carré plein de roseaux de 7 × 7 (avant : 563 coins) ; aucun roseau contre un platelage (avant : 101) | avis 17, le nord-ouest étouffé |
| 18/12/2026 | ouvrages | 11 ponts rectangulaires, 9 pontons de pêche sur l'eau libre, 12 bacôves (une par ponton, une au fossé d'un potager sur deux) ; 0 rambarde de corde ; 0 passerelle (D24) | check_works ; planches de toute la carte sur l'iPad |
| 18/12/2026 | suite complète | test_build 25/25, test_generate 51/51, rejeu `5135ec007ed9e0cb` identique (marais 0 faute), check_works, check_relief, check_water, check_water_shader, check_leaf_underside, check_pieces, walk_village (277 s), check_catalogue 2, check_hud 2, walk_marsh 2 : tous verts | — |
| 18/12/2026 | passe de la relecture (1 critique, 5 importants) | bouts de ponton tournés vers le large dans les 4 sens (avant : 5 pontons sur 9 avec poutre de tête et échelle au milieu de la plate-forme) ; berge brune 150 cases, toutes à 3 cases au plus d'un canal ou d'un roseau (avant : 538, dont 312 plus loin, autour des mares) ; 0 fenêtre de 8 × 8 à plus de 3 espèces sur la terre ou 2 sur l'eau, où qu'elle tombe (avant : 2 990) ; les 3 ponts de porte débarquent sur 2 cases de chemin | test_build 26/26, test_generate 54/54 |
| 18/12/2026 | la flore après la passe | plantes d'accent 5,2 % ; 97,5 % des écrans à 12 % au plus ; nénuphars 147 cases ; berges qui foisonnent : au moins le tiers (seuil de test_banks_teem) | la berge plantée avant le cœur des roselières |
| 18/12/2026 | calcul d'une image après la passe | médiane 1 ms, pire 5 % 1,7 ms ; recherche de chemin moyenne 6,9 ms, pire 12,9 ms ; page 8 087 140 octets, prête en 4,3 s (paysage) et 4,4 s (portrait) | critère 3 tenu ; rendu logiciel, à relire sur l'iPad |
| 18/12/2026 | suite après la passe | test_build 26/26, test_generate 54/54, rejeu `5135ec007ed9e0cb` identique, check_works, check_water, check_pieces, check_relief, check_leaf_underside, check_water_shader, check_catalogue 2, check_hud 2, walk_marsh 2, walk_village (333 s) : 0 échec | — |
| 18/12/2026 | berge des grandes mares (choix de Rodolphe, D23) | 32 mares de plus de 40 cases d'eau, toutes longées sur 80 % au moins de leur bord (sans la berge : 30 sur 32 en dessous, de 22 à 79 %) ; herbe rase 5 391 cases ; roselières 12,6 % de la carte (avant : 16,4 %), prairie 24,6 %, eau 30,9 % ; plantes d'accent 4,9 %, 98,5 % des écrans à 12 % au plus | test_big_ponds_have_a_walkable_bank ; art/maps/shores.py |
| 18/12/2026 | calcul d'une image avec la berge des mares | médiane 0,8 ms, pire 5 % 1,3 ms ; recherche de chemin moyenne 9 ms, pire 13,4 ms ; page prête en 4,1 s (paysage), 4,2 s (portrait) | critère 3 tenu ; sous une image (16,7 ms) |
| 18/12/2026 | vue du héros dézoomée d'un cran (Rodolphe : « dézoomer un petit peu ») | au moins 16 cases de haut en paysage (avant 12,5), 13 de large en portrait (avant 10,5) ; sur l'iPad, un pixel du dessin fait 3 pixels d'écran en paysage (avant 4), 4 en portrait (avant 5) ; calcul d'une image : médiane 1,4 ms (avant 0,8), pire 5 % 4,5 ms (avant 1,3) ; recherche de chemin moyenne 7 ms, pire 9,1 ms ; page prête en 4,4 s (paysage), 4,3 s (portrait) ; check_hud 2, check_catalogue 2, walk_marsh 2 verts | critère 3 tenu (sous 2 ms en médiane) ; plus de cases à l'écran, donc plus de décors à trier : le pire 5 % est à surveiller sur le vrai iPad |
| 18/12/2026 | lot 5, la porte témoin (front sud : 50 colonnes de courtine, 4 tours, la porte, le pont de pierre) | calcul d'une image : médiane 1,4 ms, pire 5 % 4,8 ms (avant le lot 5 : 1,4 / 4,5) ; recherche de chemin moyenne 9,9 ms, pire 18,1 ms ; page prête en 4,6 s (paysage), 4,5 s (portrait) ; page 8,4 Mo ; rejeu 5135ec007ed9e0cb identique ; check_ramparts, walk_marsh 2, walk_village, check_relief, check_works, check_water, check_water_shader, check_pieces, check_leaf_underside, check_hud 2, check_catalogue 2 : 0 échec | critère 3 tenu ; rendu logiciel, à relire sur l'iPad |
| 18/12/2026 | fenêtre des décors élargie pour tous à la hauteur de la plus haute tour (12 cases) | calcul d'une image : médiane 2,2 ms, pire 5 % 7,9 ms : critère 3 en ÉCHEC ; les grands décors rangés à part (D26) : 1,4 / 4,8 ms | mesure qui a décidé de D26 (grands décors) |
| 18/12/2026 | lot 5, tâche 34 : tous les murs (114 dessus, 56 colonnes du dedans, 4 coudes, 8 tours d'angle, 4 tours de redan) | calcul d'une image : médiane 1,6 ms, pire 5 % 5,1 ms (front sud seul : 1,4 / 4,8) ; recherche de chemin moyenne 7,1 ms, pire 8,5 ms ; préparation de la carte 2,4 s ; page prête en 4,8 s (paysage), 4,6 s (portrait) ; page 8,5 Mo, 1 475 pièces ; rejeu 5135ec007ed9e0cb identique ; check_ramparts, walk_marsh 2, walk_village, check_relief, check_works, check_water, check_water_shader, check_pieces, check_leaf_underside, check_hud 2, check_catalogue 2 : 0 échec | critère 3 tenu ; rendu logiciel, à relire sur l'iPad |
| 18/12/2026 | lot 5, tâche 35 : les trois autres portes (8 tours de porte, la porte du nord, le pont de pierre du nord), pied des tours pavé | calcul d'une image : médiane 1,6 ms, pire 5 % 7 ms ; recherche de chemin moyenne 8 ms, pire 13,5 ms ; préparation de la carte 2,6 s ; page prête en 4,6 s (paysage), 5,1 s (portrait) ; page 8,6 Mo, 1 476 pièces ; rejeu 5135ec007ed9e0cb identique ; check_ramparts, walk_marsh 2, walk_village, check_relief, check_works, check_water, check_water_shader, check_pieces, check_leaf_underside, check_hud 2, check_catalogue 2 : 0 échec | critère 3 tenu ; le pire 5 % (5,1 → 7 ms) et la recherche de chemin (8,5 → 13,5 ms) montent, une seule mesure en rendu logiciel : à remesurer avant d'en conclure |
| 18/12/2026 | lot 5, tâche 36 : le pavé herbu au pied des murs (148 cases, 52 carreaux), ses touffes semées (43) | calcul d'une image : médiane 1,6 ms, pire 5 % 3,9 ms ; recherche de chemin moyenne 8,8 ms, pire 14,4 ms ; préparation de la carte 2,7 s ; page prête en 4,9 s (paysage), 5,0 s (portrait) ; page 8,8 Mo, 1 530 pièces ; rejeu 5135ec007ed9e0cb identique ; check_paving, check_ramparts, walk_marsh 2, walk_village, check_relief, check_works, check_water, check_water_shader, check_pieces, check_leaf_underside, check_hud 2, check_catalogue 2 : 0 échec | critère 3 tenu ; le pire 5 % redescend (7 → 3,9 ms) : la mesure de la tâche 35 était du bruit ; la recherche de chemin reste au-dessus de la tâche 34 (8,5 → 14,4 ms au pire), deux mesures de suite : à expliquer |
| 20/12/2026 | lot 5, finition (tâches 37 à 41, D29) et relecture (tâche 42) : une tour par coin (12 tours), toutes rehaussées de 2 cases avec leurs mâchicoulis, le pied sale au fossé, 35 colonnes de lierre sur 130 (26,9 % ; fossé 13 sur 66, ville 22 sur 64), 14 fissures (6 colonnes au moins entre deux d'un rang), pavé herbu sur deux rangs (148 et 136 cases) ; après la relecture, 2 tours au pied sec (porte du nord), 16 dessins pour la face vue de la ville | calcul d'une image : médiane 1,4 ms, pire 5 % 3,6 ms ; recherche de chemin moyenne 9,6 ms, pire 19,6 ms ; préparation de la carte 2,3 s ; page prête en 4,4 s (paysage), 4,2 s (portrait) ; page 9,3 Mo, 1 605 pièces ; index des pièces 20 990 octets (plafond du test 24 000) ; 79 lettres de décor sur 85 ; rejeu 5135ec007ed9e0cb identique ; test_build, test_generate (81 tests), test_kit 0 échec ; check_ramparts, check_paving, walk_marsh 2, walk_village, check_relief, check_works, check_water, check_water_shader, check_pieces, check_leaf_underside, check_hud 2, check_catalogue 2 → 0 échec | critère 3 tenu ; rendu logiciel, à relire sur l'iPad ; mesures de temps prises avant le dernier éclaircissement du rapiéçage (4 images), sans effet sur le calcul |
| 21/12/2026 | lot 5, deuxième finition (D30) : dessus en dalles, parapet crénelé, muret côté ville, patine des tours, toits et portes (1 608 pièces) | page prête en 4,3 s (portrait) ; rejeu 5135ec007ed9e0cb identique ; test_build, test_generate, test_kit 0 échec ; check_ramparts, check_relief, check_paving, check_pieces, check_catalogue, walk_marsh → 0 échec | validation sur captures par Rodolphe |
| 21/12/2026 | lot 6 (D31) : 16 bâtiments, 32 intérieurs, rues, fumée des cheminées (12 bâtiments) ; index des pièces 34 709 octets ; page 11 391 920 octets, 1 778 pièces au catalogue | calcul d'une image : médiane 0,8 ms, pire 5 % 1,4 ms ; recherche de chemin moyenne 8,4 ms, pire 20,4 ms ; page prête en 4,7 s (paysage), 4,4 s (portrait) ; rejeu 5135ec007ed9e0cb identique | walk_marsh ; critère 3 tenu ; la recherche de chemin passe 16,7 ms au pire (une image) : à surveiller |
| 21/12/2026 | lot 7 (D32) : 19 constructions, 2 vannes, une épave ; index des pièces 37 709 octets ; page 12 817 318 octets, 1 812 pièces au catalogue (22 onglets) | calcul d'une image : médiane 0,8 ms, pire 5 % 1,6 ms ; recherche de chemin moyenne 16,6 ms, pire 92 ms, mesurées pendant que cinq peintres et un test tournaient sur la machine : à reprendre machine calme ; page prête en 4,7 s (portrait) |
| 21/12/2026 | lot 8 (D33) : 32 objets posés par scènes puis comblement (365 sur la carte, 0 écran vide aux deux sens), faune animée (18 images : canards, poisson, libellules, papillons) ; index des pièces 41 783 octets ; page 12 972 605 octets, 1 862 pièces au catalogue (24 onglets) | calcul d'une image : médiane 0,9 ms, pire 5 % 1,3 ms ; recherche de chemin moyenne 6 ms, pire 7,3 ms, machine calme (reprise de la mesure du lot 7, prise sous charge) ; page prête en 4,65 s (paysage), 4,76 s (portrait) ; génération de la carte 3,1 s ; rejeu 5135ec007ed9e0cb identique | walk_marsh ; test_no_empty_screen, test_scenes_are_laid
| 21/12/2026 | lot 8 (D33), ce qui bouge sur les bâtiments : 19 mouvements sur 15 maisons (180 images avec l'étendard des portes), lanternes des portes la nuit ; index des pièces 60 765 octets ; page 13 219 276 octets, 2 042 pièces au catalogue | calcul d'une image : médiane 0,9 ms, pire 5 % 1,7 ms puis 2,7 ms sur deux mesures ; recherche de chemin moyenne 6,1 et 6,8 ms, pire 8,5 et 8,9 ms ; page prête en 4,8 s (paysage), 4,9 s (portrait), machine calme (5,6 s quand une capture tournait en même temps) ; rejeu 5135ec007ed9e0cb identique | walk_marsh, deux fois
| 21/12/2026 | D34, la géométrie fixe d'un espace gardée quand on le quitte (plainte de Rodolphe : « quand je sors des bâtiments il y a un gros temps de chargement ») | sortie d'un intérieur vers le marais : pire image 1 950 ms avant (dont 1 849 à 1 878 ms dans definirEspace, trois essais), 100 à 117 ms après (definirEspace 0 ms) ; entrée 19 à 25 ms ; carte reprise identique au pixel à une carte reconstruite (jour, eau, nuit) ; calcul d'une image médiane 1 ms, pire 5 % 1,7 ms ; rejeu 5135ec007ed9e0cb identique | sortie.js, sortie_identique.js (Playwright), walk_marsh |
| 21/12/2026 | lot 9 (D35) : 24 habitants du marais, 85 postes, 153 répliques ; 1 248 images de personnages ; index des pièces 63 190 octets (plafond 64 000) ; page 19 064 063 octets (lot 8 : 13 219 276), 2 330 pièces au catalogue (26 onglets) ; planche commune 1 152 × 7 771 → 2 304 × 6 439 points (deux planches, image et relief : 71,6 → 118,7 Mo) | calcul d'une image : médiane 1,7 ms, pire 5 % 6,9 ms ; recherche de chemin moyenne 7,3 ms, pire 10,5 ms ; page prête en 6,3 s (paysage), 6,1 s (portrait) ; mêmes conditions, page d'avant le lot : 1,5 / 9,3 ms, 8,2 / 15,2 ms, 5,0 / 5,1 s ; rejeu 5135ec007ed9e0cb identique | walk_marsh 2 ; mesures prises pendant que le navigateur de mesure dessinait en logiciel (charge 10 à 14) : comparer aux lignes « mêmes conditions », pas au lot 8 ; +1,2 s au chargement : les images des habitants (la page du lot sans leur moteur : 6,2 / 6,1 s) |
| 21/12/2026 | lot 9, relecture : recherche de chemin d'un toucher avec les 24 habitants | avant la correction 12,4 ms en moyenne, 20,9 ms au pire (sans les habitants : 7,2 / 10,8) ; après (`pnjCells`, les cases des personnages rangées une fois) : 7,3 / 10,5 | la liste des personnages passait de 17 à 41, parcourue à chaque case explorée |
| 21/12/2026 | lot 9, brouillon : deux journées simulées (144 000 images) ; parole ; touchers | 0 faute (case interdite, deux sur une case, loin du poste), 0 changement de poste vu, 0 pièce coupée, `p.alea` touché 0 fois, partie rejouable ; 85 postes sur 85 répondent avec les répliques du moment ; 733 touchers sur 733 menés au bout ouvrent la bonne conversation, 68 sur 68 sur un habitant en marche (avant la relecture : 7 sur 52) ; 0 butée sur un habitant | l9/moteur/journee.mjs, parole24.mjs, touche_rate.mjs, touche_marche.mjs |
| 21/12/2026 | lot 9, check_relief | trois références reprises (dunes 10 h, dunes 22 h, devant l'épicerie 17 h) ; preuve : la page du lot privée des images des habitants et rendue à l'ancienne horloge redonne les écarts de la page d'avant au point près (100, 96, 288 points ; 0,0139, 0,0037, 0,0153) ; après reprise : 0 écart | planche élargie (D16) et horloge plus lente (D35) |
