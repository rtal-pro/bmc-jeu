# Le marais, lot 6 : les bâtiments, leurs intérieurs et la ville — conception

Écrit le 21/12/2026, la nuit, sur la demande de Rodolphe : « Je veux que tu fasses solo […] le lot 6, donc celui
où tu crées toutes les maisons. En plus des 8 maisons, enfin des 8 bâtiments, j'en veux 16 en fait […] Tous
différents. En plus, voilà, des 8 qui ont une fonction bien précise et reconnaissable. Avec pour chaque bâtiment un
intérieur très fourni, un escalier fonctionnel et un deuxième étage aussi très fourni. Ce deuxième étage, en
fonction de l'utilisation et de la fonction du bâtiment, sera différent. […] tout ce qui va être décoration, on va
le faire dans le foisonnement des objets. Je veux un joli travail sur les sols, les surfaces, etc., les murs. » ;
« améliorer un petit peu la ville […] ajouter des chemins entre les maisons, faire des rues […] avec des plus ou moins
gros bâtiments » ; puis « Tu fais tout jusqu'au bout. Si tu as fini le lot 6, tu passes au lot 7 ».

Décision : D31 (`.claude/DECISIONS.md`). Cahier du marais : `docs/conception/2026-12-18-marais-audomarois.md`
(lot 6 : « Les 8 bâtiments peints et animés » ; les intérieurs y venaient après le lot 8 : Rodolphe les avance ici).

## Ce que je comprends (à vérifier par Rodolphe)

- **16 bâtiments en tout, tous différents** : les 8 du cahier, chacun à son métier reconnaissable, et 8 de plus,
  qui ont aussi un usage (le premier étage en dépend). Les 16 sont posés dans la ville.
- **Chaque bâtiment a deux intérieurs** : le rez-de-chaussée, où l'on entre par la porte, et l'étage, où mène un
  escalier qu'on prend en marchant dessus. L'étage a un autre usage que le bas, selon le métier.
- **Les meubles qui disent le métier viennent maintenant** (le comptoir, les fruits, les légumes, les jambons de
  l'épicier ; les scies, les tournevis, les clous, la ferraille de l'atelier ; les bureaux et les papiers de la
  mairie). Le reste, la décoration, viendra au lot 8 (le foisonnement).

## Les 16 bâtiments

Porte au sud (charte) ; le pied de la façade est le bas de l'emprise. Les emprises et les colonnes des portes vivent
dans `art/maps/marsh_plan.py` (BUILDINGS), seule source : on ne les recopie pas ici.

| # | Bâtiment | Ce qui le fait reconnaître dehors | Rez-de-chaussée | Étage |
|---|---|---|---|---|
| 1 | Mairie | la plus grande ; beffroi à horloge, drapeau, perron, plaque MAIRIE | accueil, bureaux, casiers | salle du conseil, archives |
| 2 | Épicerie | store rayé, caisses de fruits et légumes à la devanture | comptoir, fruits, légumes, fromages, jambons | réserve (sacs, caisses, saucissons) |
| 3 | Estaminet | enseigne pendue, tonneaux et banc devant, vitres à petits carreaux | comptoir, pompes à bière, tables | chambres à louer |
| 4 | Maison de Quinquin | linge sur un fil, volets verts, pots de fleurs | cuisine et salle | les chambres (Quinquin, sa petite sœur) |
| 5 | Atelier | grande porte charretière, cheminée de forge qui fume, enseigne à la clé | forge, établi, outils, ferraille | réserve de pièces, lit du mécanicien |
| 6 | Refuge | lanterne, pigeonnier, enseigne au phoque | soins des bestioles, paniers, foin | nurserie des petits, chambre de la gardienne |
| 7 | Maison du Minot | moulinet d'enfant à la fenêtre | cuisine | chambre d'enfant, jouets |
| 8 | Maison d'habitant | jardinières fleuries, banc | salle | chambre, couture |
| 9 | Boulangerie | pains à la vitrine, enseigne au pain, cheminée du four | boutique, four, pétrin | sacs de farine, chambre du boulanger |
| 10 | Bureau de poste | boîte aux lettres jaune, plaque POSTES | guichet, casiers de tri | tri des colis, logement du facteur |
| 11 | Herboristerie | la plus étroite ; bocaux en vitrine, herbes séchées | comptoir, bocaux, mortier | séchoir à herbes, alambic |
| 12 | École | longue, préau, cloche, plaque ÉCOLE | la classe | la bibliothèque, logement de l'instituteur |
| 13 | Maison du maraîcher | paniers de choux-fleurs, brouette | cuisine, semences | grenier à oignons et semences |
| 14 | Chantier des bacôves | grand appentis ouvert, une bacôve sur tréteaux | la barque en chantier, planches, étuve | réserve de planches, rames |
| 15 | Chapelle | clocher et sa flèche, vitrail, porte en arc | la nef, les bancs, l'autel | la tribune et la cloche |
| 16 | Fumoir à anguilles | cheminée qui fume, anguilles pendues, nasses | poissonnerie, bac à anguilles | le fumoir, les filets |

Tous différents : pignon à gradins, pignon droit ou gouttière sur la rue ; brique rouge, brique jaune, badigeon
blanc ou ocre ; tuile flamande, ardoise ou tuile vernissée ; volets et portes de couleurs différentes ; et les
détails de chaque métier. Deux étages visibles (rez-de-chaussée et étage), le toit au-dessus.

## La ville

Les rues, pavées (le pavé de la ville, `marsh_yard` ; la place garde le sien), vivent dans `art/maps/marsh_plan.py`
(STREETS) : la rue du Nord, devant le rang du nord ; les rues des quatre portes jusqu'à la place ; la rue du Sud,
devant le rang du milieu ; la rue des Remparts, devant le rang du sud, au pied du mur ; les ruelles de 1 à 2 cases
entre deux voisins, et le seuil de chaque porte (`art/maps/town.py`) ; le tour du rempart, comme au lot 5.

Le reste, entre les maisons : des **jardins** (herbe fauchée), des arbres et des haies basses. Ce n'est plus une
grande cour pavée vide. Les bâtiments font face aux rues : une rangée au nord de chaque rue.

## Les intérieurs

- Chaque bâtiment a deux cartes d'intérieur, `<id>-bas` et `<id>-haut`, fabriquées par `art/maps/marsh_interiors.py`
  et écrites dans `art/out/maps/marsh_interiors.json` (`art/maps/maps.json`) ; la porte de la façade mène au bas.
- **L'escalier** : au bas, un escalier de bois (`stair_up`, 2 × 2) qui monte vers le mur du fond ; à l'étage, la
  trémie et sa rampe (`stair_down`, 2 × 2). Le héros monte en marchant sur la première marche (une `porte` du moteur
  posée sur la rangée du bas de l'escalier, qui le mène à l'autre étage, à côté de l'autre escalier). Aucun ajout au
  moteur.
- **Les murs** : le moteur dessine aussi les murs de côté et le mur de devant, par le dessus (un carreau `_cap` du
  motif du mur), et la face du fond prend la hauteur de sa pièce (1,5 case pour la Côte, 2,5 pour les murs neufs).
- **Les sols neufs** : `herringbone_floor` (point de Hongrie, chêne miel), `checker_floor` (damier noir et blanc),
  `cement_tile_floor` (carreaux de ciment à fleurs), `pine_plank_floor` (larges planches peintes, grenier),
  `brick_floor` (briques sur chant en épi, atelier, four), `hex_tomette_floor` (tomettes hexagonales). Chacun : 4
  carreaux `_a` à `_d` et son seuil `_mat`.
- **Les murs neufs** : `panelled_wall` (lambris vert sous l'enduit), `wallpaper_wall` (papier peint à fleurs sur
  lambris), `ochre_wall` (enduit ocre, cimaise), `tiled_wall` (carreaux blancs et bleus à mi-hauteur),
  `whitebrick_wall` (brique blanchie, poutres), `timber_wall` (colombages de chêne et torchis crème). Chacun : 3
  faces `_a` à `_c` d'une case sur 2,5, et son dessus `_cap`. Les quatre murs de la Côte reçoivent aussi leur `_cap`.

## Les meubles neufs

Nom, emprise (largeur × profondeur en cases), hauteur de l'image en cases. « mural » : accroché au mur du fond,
posé sur la rangée du mur. Chaque fichier est peint par une seule main.

**Boutiques** (`art/pieces/marsh_interior_shops*.py`) — épicerie : `grocer_counter` 4×1 h2.25, `fruit_stand` 2×1 h1.75,
`vegetable_crates` 2×1 h1.5, `potato_sacks` 1×1 h1.25, `cheese_shelf` 2×1 h2.5, `hams_hanging` 2×1 mural ;
boulangerie : `bread_shelves` 2×1 h2.5, `bakery_counter` 3×1 h2, `bread_oven` 2×1 h2.5 (lampe), `kneading_trough`
2×1 h1.5, `flour_sacks` 1×1 h1.25 ; fumoir : `fish_counter` 3×1 h1.75, `eel_tank` 2×1 h1.5, `smoked_eels` 2×1 mural,
`smoking_cabinet` 1×1 h2.5, `fish_baskets` 1×1 h1.25 ; herboristerie : `herb_counter` 3×1 h2, `apothecary_wall` 2×1
h2.5, `drying_herbs` 2×1 mural, `alembic` 1×1 h2 (lampe) ; poste : `post_counter` 3×1 h2.25, `pigeonholes` 2×1 h2.5,
`parcel_pile` 1×1 h1.25, `mail_sacks` 1×1 h1.25, `post_poster` 1×1 mural.

**Métiers** (`art/pieces/marsh_interior_trades*.py`) — atelier : `forge` 2×1 h2.5 (lampe), `tool_bench` 3×1 h2,
`tool_wall` 2×1 mural, `scrap_heap` 2×1 h1.5, `nail_barrels` 1×1 h1.25, `grinding_wheel` 1×1 h1.5, `metal_rack` 1×1
h2.25 ; chantier : `boat_on_trestles` 4×2 h2.25, `plank_rack` 2×1 h2.5, `steam_box` 2×1 h1.5, `rope_coils` 1×1 h1,
`tar_pot` 1×1 h1.25, `oars_rack` 2×1 mural ; maraîcher : `seed_cabinet` 2×1 h2.25, `vegetable_baskets` 2×1 h1.25,
`garden_tools_rack` 1×1 h2, `wheelbarrow` 2×1 h1.25, `onion_braids` 1×1 mural, `seedling_trays` 2×1 h1.25.

**Lieux publics** (`art/pieces/marsh_interior_civic*.py`) — mairie : `reception_desk` 3×1 h2, `office_desk` 2×1 h2
(lampe), `filing_cabinet` 1×1 h2.5, `archive_shelves` 2×1 h2.5, `council_table` 4×2 h2, `flag_stand` 1×1 h2.75,
`mayor_portrait` 1×1 mural, `notice_board` 2×1 mural, `waiting_bench` 2×1 h1.25 ; école : `school_desks` 2×1 h1.5,
`teacher_desk` 2×1 h2, `blackboard` 2×1 mural, `school_map` 1×1 mural, `globe` 1×1 h1.5, `coat_rack` 1×1 h2,
`school_stove` 1×1 h2 (lampe), `library_shelves` 2×1 h2.5 ; chapelle : `pews` 3×1 h1.5, `altar` 3×1 h2.25 (lampe),
`lectern` 1×1 h1.75, `candle_stand` 1×1 h1.75 (lampe), `saint_niche` 1×1 mural, `church_bell` 2×2 h2.75,
`small_organ` 2×1 h2.5, `stained_window` 1×1 mural ; estaminet : `bar_counter` 4×1 h2.25, `bottle_shelf` 2×1 mural,
`pub_table` 2×1 h1.5, `beer_barrels` 2×1 h1.75, `dart_board` 1×1 mural, `estaminet_stove` 1×1 h2 (lampe).

**Maisons, refuge, escaliers** (`art/pieces/marsh_interior_homes*.py`) — `stair_up` 2×2 h3.75, `stair_down` 2×2 h2.5,
`double_bed` 2×2 h2.5, `child_bed` 1×2 h2.25, `cradle` 1×1 h1.25, `wardrobe` 2×1 h2.75, `washstand` 1×1 h2,
`kitchen_range` 2×1 h2.5 (lampe), `stone_sink` 2×1 h2, `kitchen_table` 3×1 h1.75, `rocking_chair` 1×1 h1.75,
`toy_chest` 1×1 h1.5, `rocking_horse` 1×1 h1.5, `sewing_table` 2×1 h1.75, `linen_chest` 2×1 h1.25, `clothes_horse`
1×1 h1.75, `pinwheel_window` 1×1 mural ; refuge : `nest_boxes` 2×1 h2.5, `exam_table` 2×1 h1.75, `feed_bins` 1×1
h1.5, `creature_pen` 2×2 h1.5.

**Sols et murs** (`art/pieces/marsh_interior_room*.py`) : ci-dessus.

Les meubles de la Côte (`interior_furniture.py`, `workshop_furniture.py`, `interior_room.py`) servent aussi.

## La finition

La charte (`art/charte.md`) : 32 points par case, vue de trois quarts, lumière du nord-ouest peinte dans la couleur,
ombres violettes et lumières jaunes, jamais de noir, au moins 60 couleurs par élément. La barre : les remparts du
lot 5 (patine, détails). Chaque meuble dit son métier au premier coup d'œil.

## La validation

Sur captures, par Rodolphe (mémoire `valider-par-captures`). Le moteur garde ses tests : l'escalier et les portes
(une règle du moteur) sont vérifiés en jouant la page (on monte, on redescend, on sort).

## Écarté

- Plus de 2 niveaux, ou un escalier qui change d'étage dans la même carte : une carte par niveau suffit, sans toucher
  au moteur.
- Les meubles décoratifs (bibelots, plantes, tableaux en plus) : lot 8.

## État à la fin de la nuit du 21/12

- Les 16 bâtiments sont posés, chacun avec sa façade, ses deux niveaux meublés et son escalier ; les 32 plans
  d'intérieur ont été densifiés (tapis, meubles de métier), sans meuble inabordable ni case coupée.
- Le rang du sud est peu profond (4 cases, 5 pour la chapelle) : son toit laisse voir la rue du Sud. Une colonne
  libre borde chaque tour de la porte du Marais ; la maison de Quinquin s'arrête au rang 107 ; aucun panneau au pied
  des remparts : le tour de ville au pied des murs n'est coupé nulle part (D31).
- La fumée monte des cheminées de 12 bâtiments (D31).
- Page de validation : `docs/rapports/2026-12-21-marais-lot6-batiments.html`.
