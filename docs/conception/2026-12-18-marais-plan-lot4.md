# Le marais, lot 4 : la végétation, les potagers, les pontons et les barques — plan d'exécution

> Exécution : superpowers:executing-plans, par moi-même, sans git. Journal : `.superpowers/marais/progress.md`
> (tâches 17 à 22, à la suite du lot 3). Un relecteur neuf à la fin du lot.

**But.** Le marais perd les derniers dessins de la Côte d'Opale qu'il portait en attendant les siens (l'herbe haute,
l'arbre couché par le vent, l'oyat de la roselière, le ponton et la barque). Il reçoit les 19 végétaux dessinés du
cahier (le vingtième, la lentille d'eau, est une eau depuis le lot 3), posés là où ils poussent ; des potagers en
rangs ; ses pontons, ses passerelles, ses ponts et ses barques à fond plat (les bacôves).

**Cahier.** `docs/conception/2026-12-18-marais-audomarois.md` : « La faune et la flore » (le tableau des 20
végétaux, « Le vivide et le chatoyant »), « Les nouveaux jeux de tuiles », lot 4. Faits de botanique :
`projet-l/recherche/2026-12-17-vegetaux-faune-marais-audomarois.md`. Décisions : D15 (pièces peintes), D17 (le moteur
ne nomme rien), D19 (la carte est une donnée du générateur), D20 (variété), D21 (l'eau vient du sol).

## Contraintes de tout le lot

- Le rôle de chaque végétal est celui du tableau du cahier : **sur l'eau** (la case reste de l'eau : type
  `eau_calme`, comme la vasque), **bloque** (type `mur`), **se traverse** (type `herbe_haute`, ou semis du sol).
- Les six règles de jouabilité passent à chaque génération ; aucun végétal qui bloque sur un chemin, une rue, un
  ponton, ni sur le passage d'un lieu (praticable atteint 100 %).
- La Côte d'Opale ne bouge pas : rejeu `5135ec007ed9e0cb`, check_relief, walk_village verts ; ses pièces ne changent
  pas (le marais a les siennes).
- Dessin original par le code (kit `art/kit`), lumière du nord-ouest, couleurs franches de juin : toutes les fleurs
  ouvertes en même temps (cahier). Sea of Stars : technique seulement.
- Un fichier de code au plus 600 lignes ou 50 Ko : les plantes vont dans des fichiers neufs
  (`art/pieces/marsh_plants.py`, `marsh_trees.py`, `marsh_gardens.py`, `marsh_piers.py`) ; `generate.py` (416)
  reçoit la flore par un module neuf `art/maps/flora.py`.
- Une image se calcule en moins de 2 ms en médiane (critère 3).

## Ce que les tests ne couvrent pas et qu'il faut regarder à la relecture

1. Que chaque végétal se reconnaisse à l'œil, à la taille de l'iPad (l'iris jaune, la massette brune, le butome rose).
2. Le foisonnement au bord de l'eau : une berge doit porter plusieurs espèces mêlées, pas une rangée d'une seule.
3. Le vent : le revers argenté du saule, les roseaux qui ondulent, sans que tout bouge du même geste.
4. La lisibilité du chemin : la végétation ne doit pas masquer un passage praticable.
5. Les barques et les pontons à la nuit (reflets, lanternes) et vus depuis le bord.

## Tâche 17 — Les plantes de l'eau et du bord

- `art/pieces/marsh_plants.py` : nénuphar blanc, nénuphar jaune, morène (sur l'eau, plats, 2 variantes chacun) ;
  roseau commun (touffes hautes, 3 variantes, plumeau brun-violet), massette (cigare brun), iris des marais (jaune
  éclatant), rubanier dressé, laîche paniculée (motte) — qui bloquent ; sagittaire (feuille en flèche, fleur
  blanche) et butome en ombelle (parasol rose) — sur l'eau ; jonc épars — se traverse.
- `src/tilesets/marsh.js` : un motif par végétal, de son type ; la roselière (`marsh_reeds`) prend les roseaux.
- Contrôle : `check_pieces` (toutes les pièces dessinées, tailles), un test du jeu de tuiles qui exige les 19
  végétaux et leur type (`art/maps/test_generate.py`, `test_every_plant_has_its_role`), RED d'abord.
- Une **mare témoin** habillée (la mare de l'est du village) envoyée sur l'iPad.

## Tâche 18 — Les plantes des berges et les arbres

- Populage (jaune d'or) et cardamine des prés (points roses) : semés dans la prairie humide et la berge (semis du
  sol, se traversent). Salicaire (épis fuchsia), reine-des-prés (écume blanche), eupatoire chanvrine (rose poudré) :
  touffes hautes qui bloquent.
- `art/pieces/marsh_trees.py` : saule blanc têtard (tronc trapu, couronne de rejets, feuillage vert au revers
  argenté), aulne glutineux (houppier sombre, petits cônes), saule cendré (buisson gris-vert) ; 2 à 3 variantes
  chacun ; ils bloquent et bougent au vent.
- Le revers argenté : une seconde teinte du feuillage que le vent découvre (un drapeau du motif, lu par le moteur
  sans nommer l'arbre, D17).

## Tâche 19 — Le générateur pose la flore

- `art/maps/flora.py` : `place_flora(zone, soils, rng) -> dict` pose chaque végétal là où le tableau le met, par
  taches de bruit (des massifs, pas des semis uniformes) : roselière en roseaux mêlés de massettes, d'iris, de
  rubaniers et de laîches ; nénuphars sur les mares calmes, morène dans les fossés ; sagittaires et butomes au bord
  des canaux et des mares ; fleurs des berges près de l'eau ; saules têtards en rangs le long des canaux, aulnes et
  saules cendrés au bois ; aucun végétal qui bloque sur un passage, ni sur le chemin d'un lieu.
- `generate.py` remplace les décors de la côte (`opal_tall_grass`, `opal_tree`) par ceux du marais.
- Tests (RED d'abord) : chacun des 19 végétaux posé au moins 20 fois ; aucune case de passage bloquée ; praticable
  atteint 100 % ; une berge sur trois au moins porte trois espèces dans un carré de 5 × 5 (foisonnement).
- Le catalogue « Marais » prend un onglet « Plantes » ; check_catalogue et check_water verts.

## Tâche 20 — Les potagers

- `art/pieces/marsh_gardens.py` : rangs de carottes, choux-fleurs, poireaux, salades, potirons ; des tuteurs, un
  arrosoir.
- Le générateur range les planches des six potagers en rangs : un rang de légumes (bloque), une allée de terre (se
  traverse), l'abri du potager atteignable.
- Test : chaque potager a au moins quatre légumes différents et son abri est atteint depuis le départ.

## Tâche 21 — Pontons, passerelles, ponts et barques

- `art/pieces/marsh_piers.py` : le ponton du marais (planches grises, pieux, cordes ; la rambarde), le ponton de
  pêche (son bout, une échelle), la passerelle (planche étroite sans rambarde), le pont du marais (tablier en dos
  d'âne au-dessus des canaux, garde-corps de bois), la bacôve (barque noire à fond plat, 3 × 1 cases, une perche).
- `src/tilesets/marsh.js` : motifs de type `pont` pour le ponton, la passerelle et le pont ; la bacôve remplace la
  barque de la côte.
- Le générateur distingue ponton, passerelle et pont (les ponts de `result["bridges"]` sur les canaux ; les
  passerelles sur les fossés ; le reste en ponton).
- Test : les 13 ponts sont posés en ponts ; les pontons de pêche ont leur bout ; aucune case de la côte dans la carte.

## Tâche 22 — Contrôles, mesures, relecture

- Suite complète (`test_build`, `test_generate`, rejeu, `check_pieces`, `check_relief`, `walk_village`,
  `check_catalogue 2`, `check_hud 2`, `walk_marsh 2`, `check_water`) ; MESURES.md (coût d'une image avant et après,
  poids de la page, page prête) ; un relecteur neuf ; une passe de correction ; captures envoyées sur l'iPad.
